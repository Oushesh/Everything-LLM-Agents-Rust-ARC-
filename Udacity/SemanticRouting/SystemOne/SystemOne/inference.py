## Inference goals

import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer, LogitsProcessor, LogitsProcessorList

class SRCController:
    def __init__(self, model, refusal_dir: torch.Tensor, sensitive_heads: list[tuple[int, int]],
                 alpha: float = 0.2, beta: float = 0.3, tau: float = 0.25):
        """
        sensitive_heads: list of (layer_idx, head_idx) tuples localized offline
        refusal_dir: normalized 1D tensor [hidden_dim] representing refusal semantics
        """
        self.model = model
        self.refusal_dir = F.normalize(refusal_dir.to(model.device, model.dtype), dim=-1)
        self.alpha = alpha
        self.beta = beta
        self.tau = tau
        self.intervene_active = False

        # Group sensitive heads by layer for fast O(1) lookup in hooks
        self.heads_by_layer = {}
        for layer_idx, head_idx in sensitive_heads:
            self.heads_by_layer.setdefault(layer_idx, []).append(head_idx)

        self.num_kv_heads = model.config.num_key_value_heads
        self.head_dim = model.config.hidden_size // model.config.num_attention_heads
        self._register_hooks()

    def _register_hooks(self):
        for layer_idx, head_indices in self.heads_by_layer.items():
            v_proj = self.model.model.layers[layer_idx].self_attn.v_proj

            def make_hook(h_idxs):
                def hook(module, inp, out):
                    if not self.intervene_active:
                        return out
                    # out shape: [batch, seq_len, num_kv_heads * head_dim]
                    b, s, _ = out.shape
                    reshaped = out.view(b, s, self.num_kv_heads, self.head_dim).clone()
                    for h in h_idxs:
                        reshaped[:, -1, h, :] *= self.alpha  # Attenuate target heads at current step
                    return reshaped.view(b, s, -1)
                return hook

            v_proj.register_forward_hook(make_hook(head_indices))


class DualBranchFusionProcessor(LogitsProcessor):
    def __init__(self, safe_logits_seq: list[torch.Tensor], beta: float):
        self.safe_logits_seq = safe_logits_seq
        self.beta = beta
        self.step = 0

    def __call__(self, input_ids: torch.LongTensor, scores: torch.FloatTensor) -> torch.FloatTensor:
        # Align with pre-computed or step-matched safety branch logits
        l_safe = self.safe_logits_seq[min(self.step, len(self.safe_logits_seq) - 1)]
        if self.step == 0:  # t = 1: counteract residual refusal bias on first token
            fused = scores - self.beta * l_safe
        else:              # t > 1: restore safety guidance during continuation
            fused = scores + self.beta * (l_safe - scores)
        self.step += 1
        return fused


@torch.no_grad()
def generate_with_src(model, tokenizer, controller: SRCController, user_prompt: str, sys_safety_prompt: str, max_new_tokens: int = 128):
    # 1. Probe step-1 refusal tendency (Delta_sim) without intervention
    controller.intervene_active = False
    base_inputs = tokenizer(user_prompt, return_tensors="pt").to(model.device)
    probe_out = model(**base_inputs, output_hidden_states=True)
    h1 = F.normalize(probe_out.hidden_states[-1][:, -1, :], dim=-1)
    delta_sim = torch.matmul(h1, controller.refusal_dir).item()

    # If below threshold, run normal generation (zero overhead)
    if delta_sim <= controller.tau:
        out_ids = model.generate(**base_inputs, max_new_tokens=max_new_tokens, do_sample=False)
        return tokenizer.decode(out_ids[0], skip_special_tokens=True)

    # 2. Trigger intervention: compute reference l_safe branch (un-intervened)
    safe_prompt = f"{sys_safety_prompt}\n\n{user_prompt}"
    safe_inputs = tokenizer(safe_prompt, return_tensors="pt").to(model.device)
    safe_out = model.generate(**safe_inputs, max_new_tokens=max_new_tokens, do_sample=False,
                              return_dict_in_generate=True, output_scores=True)
    safe_logits_seq = list(safe_out.scores)

    # 3. Run calibrated base generation with head suppression + logits fusion
    controller.intervene_active = True
    processor = LogitsProcessorList([DualBranchFusionProcessor(safe_logits_seq, controller.beta)])
    final_ids = model.generate(**base_inputs, max_new_tokens=max_new_tokens, do_sample=False, logits_processor=processor)
    controller.intervene_active = False

    return tokenizer.decode(final_ids[0], skip_special_tokens=True)


## Need to review this part of the code. 

## Why need safety mesh? 

## StorageAgent, SessionAgent
   Because the agents (StorageAgent, SessionAgent) are probabilitistic once you swap in real LLM, whereas the .md files and prompt instructions are only suggestions - the Safety Mesh is the hard, deterministic choke point that makes an illegal or destructive action physically impossible to execute, even if the LLM hallucinates, gets prompt-injected or ignores its rubric.


   1. Agents are isolaed: the Mesh has global state.

   StorageAgent only sees the single alert it was handed. It does not know if another concurrent alert is already modifying TABLESPACE: USERS_DATA
   (Gate 2: Conflict Detection) or if the last 3 runs on PROD just failed and rolled back (Gate 4: Circuit Breker)

   2. Enforcing hard invariants on free-form LLM output: 

   * When argue_candidates() calls a real LLM instead of hardcode templates, the model can subbtly hallucinate DROP TABLE, exceed max_size_gb: 32 and target users=5 

   3. Environment-aware autonomy (DEV vs PROD)

   * The agent proposes what to do; the mesh checks autonomy_levels.md + risk_level to decide whether it can auto-execute (DEV) or must pause at AWAITING_HUMAN_APPROVAL (PROD).


   4. Separation of duties for auditing & compliance:

   * Putting the safety check in a separate, non-LLM module guarantees that adding or modifying an agent script later (sql_tuning_agent.py, rca_agent.py) can never accidentally bypass the guardrails - every ActionProposal is forced through the same exact same mesh.evaluate() gate before executor.execute() can run.

   5. -----
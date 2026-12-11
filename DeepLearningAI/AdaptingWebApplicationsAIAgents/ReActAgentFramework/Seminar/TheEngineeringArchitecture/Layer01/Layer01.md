## Architecture and Concept

### Layer 01: Offline Skill Compiler (Video -> Abstract SOP)
   Layer 1: Offline Skill Compiler (Video $\rightarrow$ Abstract SOP)You run this once when teaching the agent from your screen recording.Input: Your demonstration video + synchronized accessibility tree (AXTree) snapshots.Model: A frontier Vision-Language Model (VLM) with long-context video understanding.Output: A parameterized State-Transition Spec (stored as JSON/YAML), not raw coordinates. It defines sub-goals (e.g., State: Select_Outbound_Flight), required variables ({{origin}}, {{depart_date}}), and semantic invariants ("Verify non-stop filter is active if requested").

### Layer 02: Hybrid Perception Engine (AXTree + Selective Vision)
    At runtime on a new airline site, the agent does not read raw HTML or rely purely on pixels:

    Primary Sensor (Accessibility Tree): Extract interactive elements (buttons, inputs, comboboxes) via Playwright/CDP, stripping styling divs. This reduces a 100k-token DOM to ~2k tokens of clean semantic nodes ([42] button "Search flights").


    Fallback Sensor (Set-of-Mark Vision): When a site uses custom canvas widgets or unlabelled icons (common in calendar pickers), overlay numbered bounding boxes onto a screenshot and invoke a fast VLM to pick the element ID.

## Layer 03: Hierarchical Execution Engine (Planner + Tactical Worker)

   Macro-Planner (State Machine): Tracks where the agent is in the compiled SOP (Search $\rightarrow$ Results $\rightarrow$ Passengers $\rightarrow$ Review). If an unexpected modal appears (e.g., "Add car rental?"), it spawns a temporary recovery sub-routine to dismiss it without losing the global goal.Micro-Executor (Action Model): Takes the current state's sub-goal + the pruned AXTree and outputs a single typed browser action (click(id=42), type(id=15, text="MUC")).



## Layer 04: Deterministic Proof-of-Work & Policy Gate
   Before any irreversible action (and at state boundaries), execution pauses and hands control to non-LLM code:

Structured State Extraction: A schema-enforced extractor parses the live checkout summary (flight numbers, timestamps, total price, currency, passenger name).

Policy / Invariant Check: Deterministic code (e.g., Pydantic assertions or a policy engine) verifies extracted.total_price <= user_mandate.max_price and extracted.origin == user_mandate.origin. If violated, the agent is blocked from proceeding.

Evidence Bundle & Approval Gate: The runtime bundles the DOM snapshot, URL, extracted JSON, and a full-page screenshot into an immutable trace, halting execution until a human signs off on the final payment step. 

## 3. Which models do you actually need ? 
      
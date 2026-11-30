[ INCOMING ALERT TEXT ]
                        "tablespace USERS_DATA at 92%"
                                      │
                                      ▼
                    ┌───────────────────────────────────┐
                    │       DETERMINISTIC SUPERVISOR    │
                    │  • Scan routing_rules.md regex    │
                    │  • Extract {'target', 'pct'}      │
                    └─────────────────┬─────────────────┘
                                      │
                       ┌──────────────┴──────────────┐
                       │ (Match found)               │ (No match)
                       ▼                             ▼
        ┌─────────────────────────────┐      [ RAISE ValueError ]
        │      SPECIALIST AGENT       │        (Fail Closed)
        │  e.g., StorageAgent.run()   │
        └──────────────┬──────────────┘
                       │
                       ▼
        ┌─────────────────────────────┐
        │   1. LOAD CONTEXT & RAG     │
        │  • .md Templates & Limits   │
        │  • Verified Syntax Docs     │
        └──────────────┬──────────────┘
                       │
                       ▼
        ┌─────────────────────────────┐
        │   2. ARGUE (LLM / Logic)    │
        │  Generate N Candidates:     │
        │  • Candidate A (+10G)       │
        │  • Candidate B (+24G)       │
        │  (Each has Forward+Rollback)│
        └──────────────┬──────────────┘
                       │
                       ▼
        ┌─────────────────────────────┐
        │   3. SELECT (Hard Filter)   │
        │  • Action in allowlist?     │
        │  • Rollback SQL present?    │
        │  • Pick highest score       │
        └──────────────┬──────────────┘
                       │
                       ▼
        ┌─────────────────────────────┐
        │    LAYER 3: SAFETY MESH     │
        │  Gate 1: Policy Bounds      │
        │  Gate 2: Resource Lock      │
        │  Gate 3: Blast Radius       │
        │  Gate 4: Circuit Breaker    │
        │  Gate 5: Rollback Valid     │
        └──────────────┬──────────────┘
                       │
           ┌───────────┴───────────┐
           │ (All 5 Pass)          │ (Any Gate Fails)
           ▼                       ▼
┌─────────────────────┐    [ STATE: BLOCKED ]
│  ENV AUTONOMY CHECK │     (Log & Increment Failures)
│  DEV vs UAT vs PROD │
└──────────┬──────────┘
           │
     ┌─────┴─────┐
     │ (Auto)    │ (PROD / High Risk)
     ▼           ▼
┌─────────┐   [ STATE: AWAITING_HUMAN_APPROVAL ]
│EXECUTOR │
└────┬────┘
     │
     ▼
┌─────────────────────────────┐
│  1. Lock Resource           │
│  2. Run Forward SQL         │
│  3. Run Validation Query    │
└──────────────┬──────────────┘
               │
         ┌─────┴─────┐
         │ (Pass)    │ (Fail)
         ▼           ▼
  [ RELEASE LOCK ]  [ RUN ROLLBACK SQL ]
  [ EXECUTED_OK  ]  [ STATE: ROLLED_BACK ]
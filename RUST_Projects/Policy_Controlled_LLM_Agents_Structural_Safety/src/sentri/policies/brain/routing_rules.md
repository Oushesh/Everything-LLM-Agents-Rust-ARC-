---
routes: 
    - alert_type: tablespace_full
      agent: storage_agent
    - alert_type: session_blocker
      agent: session_agent

--- 
## Routing Contract
Deterministic regex matching only. No LLM classification permitted in the supervisor layer.


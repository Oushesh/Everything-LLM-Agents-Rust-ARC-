---
agent_name: session_agent
allowed_actions: [KILL_SESSION]
---

## Scoring Criteria
   - Never target sessios owned by `protected_users`
   - Always capture session SQL_ID in the rollback/audit snapshot before termination



   
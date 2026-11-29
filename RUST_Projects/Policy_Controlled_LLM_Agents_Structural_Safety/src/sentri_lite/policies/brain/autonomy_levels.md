---
environments:
    DEV: auto
    UAT: supervised
    PROD: approval_required
max_failures_before_trip:3
---

## RULES
- `DEV`: Execute automatically once all 5 Safety Mesh Gates pass.
- `UAT`: Execute automatically only if 'risk_level is 'LOW'; otherwise escalate.
- `PROD`: Require explicit human approval when 'risk_level' is `MEDIUM` or `HIGH`.


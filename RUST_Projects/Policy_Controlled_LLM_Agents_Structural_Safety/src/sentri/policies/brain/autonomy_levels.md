---
environments:
    DEV: auto
    UAT: supervised
    PROD: approval_required
max_failures_before_trip: 3
---

## Rules
   - `DEV`: Execute automatically once all 5 Safety Mesh gates pass.

   - `UAT`: Execute automatically if `risk_level`is `LOW`; otherwise escale.

   - `PROD`: Require explicit human approval when `risk_level` is `MEDIUM` or `HIGH`

   
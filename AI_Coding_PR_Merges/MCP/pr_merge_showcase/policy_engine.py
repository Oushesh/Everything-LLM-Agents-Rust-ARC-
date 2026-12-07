
from typing import Any 
#
# ---------------------------------------------------------------------------
# Source 5: Deterministic Policy Engine (Cedar-style Merge Authorization)
# ---------------------------------------------------------------------------
def evaluate_merge_policy(actor_role: str, target_branch: str, risk_level: str) -> dict[str, Any]:
    """
    Deterministic security boundary — an LLM never decides permissions on its own:
    - `automation-bot` may only merge `low` risk PRs to `main`.
    - `high` risk PRs to `main` require `staff-approver`.
    - `senior-engineer` may merge `low` or `medium` risk PRs to `main`.
    """
    if target_branch == "main":
        if actor_role == "automation-bot" and risk_level != "low":
            return {
                "allowed": False,
                "policy_id": "forbid-bot-non-low-risk-main",
                "reason": f"Role '{actor_role}' cannot merge '{risk_level}' risk PRs into 'main'.",
            }
        if risk_level == "high" and actor_role != "staff-approver":
            return {
                "allowed": False,
                "policy_id": "require-staff-for-high-risk",
                "reason": "High-risk merges to 'main' require 'staff-approver' role.",
            }

    return {
        "allowed": True,
        "policy_id": "permit-standard-engineering-merge",
        "reason": f"Role '{actor_role}' is permitted to merge '{risk_level}' risk PR into '{target_branch}'.",
    }

## Implementation of a Deterministic POlicy Engine - the most basic one is if and else statement 
## 
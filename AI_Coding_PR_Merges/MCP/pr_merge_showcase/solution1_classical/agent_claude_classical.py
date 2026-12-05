"""
Solution 1 — Model Stack A (Anthropic Claude): Custom Integrations #1 through #5.

In a classical (non-MCP) setup, connecting Claude to 5 internal services requires:
1. 5 Anthropic-specific tool schemas (`name`, `description`, `input_schema`).
2. 5 custom HTTP wrapper functions knowing exact REST paths, GET vs POST, and JSON payloads.
3. A Claude-specific `tool_use` / `tool_result` dispatch table.
"""

from __future__ import annotations

from typing import Any
import httpx

# ===========================================================================
# HANDWRITTEN SCHEMAS #1 - #5 (Anthropic `input_schema` dialect)
# ===========================================================================
CLAUDE_TOOL_SCHEMAS: list[dict[str, Any]] = [
    {
        "name": "github_get_pr",
        "description": "Fetch GitHub PR metadata, SQL migration, linked Jira key, and CI check status.",
        "input_schema": {
            "type": "object",
            "properties": {"pr_id": {"type": "integer"}},
            "required": ["pr_id"],
        },
    },
    {
        "name": "postgres_check_migration",
        "description": "Dry-run a SQL migration against staging DB and flag destructive DDL.",
        "input_schema": {
            "type": "object",
            "properties": {"migration_sql": {"type": "string"}},
            "required": ["migration_sql"],
        },
    },
    {
        "name": "jira_get_issue",
        "description": "Fetch Jira ticket status, acceptance criteria, and rollback plan.",
        "input_schema": {
            "type": "object",
            "properties": {"issue_key": {"type": "string"}},
            "required": ["issue_key"],
        },
    },
    {
        "name": "datadog_get_canary",
        "description": "Fetch Datadog 5xx error rate and p99 latency for the target service.",
        "input_schema": {
            "type": "object",
            "properties": {"service": {"type": "string"}},
            "required": ["service"],
        },
    },
    {
        "name": "policy_authorize_merge",
        "description": "Evaluate deterministic merge authorization policy for actor role, branch, and risk.",
        "input_schema": {
            "type": "object",
            "properties": {
                "actor_role": {"type": "string"},
                "target_branch": {"type": "string"},
                "risk_level": {"type": "string"},
            },
            "required": ["actor_role", "target_branch", "risk_level"],
        },
    },
]


# ===========================================================================
# HANDWRITTEN HTTP CLIENT FUNCTIONS #1 - #5 (Coupled to FastAPI routes)
# ===========================================================================
async def claude_integration_1_github(http: httpx.AsyncClient, pr_id: int) -> dict:
    resp = await http.get(f"/github/pr/{pr_id}")
    resp.raise_for_status()
    return resp.json()


async def claude_integration_2_postgres(http: httpx.AsyncClient, migration_sql: str) -> dict:
    resp = await http.post("/postgres/migration-check", json={"migration_sql": migration_sql})
    resp.raise_for_status()
    return resp.json()


async def claude_integration_3_jira(http: httpx.AsyncClient, issue_key: str) -> dict:
    resp = await http.get(f"/jira/issue/{issue_key}")
    resp.raise_for_status()
    return resp.json()


async def claude_integration_4_datadog(http: httpx.AsyncClient, service: str) -> dict:
    resp = await http.get(f"/datadog/canary/{service}")
    resp.raise_for_status()
    return resp.json()


async def claude_integration_5_policy(
    http: httpx.AsyncClient, actor_role: str, target_branch: str, risk_level: str
) -> dict:
    resp = await http.post(
        "/policy/authorize",
        json={
            "actor_role": actor_role,
            "target_branch": target_branch,
            "risk_level": risk_level,
        },
    )
    resp.raise_for_status()
    return resp.json()


async def dispatch_claude_tool_use(
    http: httpx.AsyncClient, tool_use_block: dict[str, Any]
) -> dict[str, Any]:
    """Anthropic-specific `tool_use` -> `tool_result` router."""
    name = tool_use_block["name"]
    inp = tool_use_block["input"]

    if name == "github_get_pr":
        data = await claude_integration_1_github(http, inp["pr_id"])
    elif name == "postgres_check_migration":
        data = await claude_integration_2_postgres(http, inp["migration_sql"])
    elif name == "jira_get_issue":
        data = await claude_integration_3_jira(http, inp["issue_key"])
    elif name == "datadog_get_canary":
        data = await claude_integration_4_datadog(http, inp["service"])
    elif name == "policy_authorize_merge":
        data = await claude_integration_5_policy(
            http, inp["actor_role"], inp["target_branch"], inp["risk_level"]
        )
    else:
        raise ValueError(f"Unknown Claude tool: {name}")

    return {
        "type": "tool_result",
        "tool_use_id": tool_use_block["id"],
        "content": data,
    }


async def run_claude_classical_gatekeeper(http: httpx.AsyncClient, pr_id: int) -> dict[str, Any]:
    """
    Executes the 5-source PR merge check using Anthropic's `tool_use` message shape.
    """
    # Step 1: Claude emits `tool_use` for GitHub PR
    pr_result = await dispatch_claude_tool_use(
        http, {"type": "tool_use", "id": "toolu_01", "name": "github_get_pr", "input": {"pr_id": pr_id}}
    )
    pr = pr_result["content"]

    # Step 2: Claude emits `tool_use` blocks for the remaining 4 sources
    follow_ups = [
        {"type": "tool_use", "id": "toolu_02", "name": "postgres_check_migration", "input": {"migration_sql": pr["migration_sql"]}},
        {"type": "tool_use", "id": "toolu_03", "name": "jira_get_issue", "input": {"issue_key": pr["jira_key"]}},
        {"type": "tool_use", "id": "toolu_04", "name": "datadog_get_canary", "input": {"service": pr["service"]}},
        {
            "type": "tool_use",
            "id": "toolu_05",
            "name": "policy_authorize_merge",
            "input": {
                "actor_role": pr["author_role"],
                "target_branch": pr["target_branch"],
                "risk_level": pr["risk_level"],
            },
        },
    ]
    results = [await dispatch_claude_tool_use(http, block) for block in follow_ups]
    db_res, jira_res, dd_res, pol_res = [r["content"] for r in results]

    reasons: list[str] = []
    if not pr["ci_checks_passed"]:
        reasons.append("CI checks failing")
    if not db_res["backward_compatible"]:
        reasons.append(f"Destructive SQL migration ({', '.join(db_res['destructive_flags'])})")
    if not jira_res["acceptance_criteria_verified"]:
        reasons.append(f"Jira {pr['jira_key']} status is {jira_res['status']}")
    if not dd_res["slo_healthy"]:
        reasons.append(f"Datadog {pr['service']} 5xx={dd_res['error_rate_5xx_pct']}%")
    if not pol_res["allowed"]:
        reasons.append(pol_res["reason"])

    return {
        "agent": "Claude Classical Agent (Integrations #1-#5)",
        "pr_id": pr_id,
        "approved": len(reasons) == 0,
        "blocking_reasons": reasons or ["All 5 merge gates passed"],
    }

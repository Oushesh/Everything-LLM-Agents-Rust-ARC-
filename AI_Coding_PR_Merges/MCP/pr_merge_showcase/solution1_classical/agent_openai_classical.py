"""
Solution 1 — Model Stack B (OpenAI / Local vLLM): Custom Integrations #6 through #10.

Now your CI team wants to run a local Qwen/Llama model on vLLM (OpenAI-compatible API)
for automated PR triage. Because there is NO MCP layer:
1. You REWRITE all 5 tool schemas in OpenAI's nested `{"type": "function", "function": {"parameters": ...}}` format.
2. You REWRITE or re-bind all 5 REST client calls & JSON string argument parsing (`json.loads(tc["function"]["arguments"])`).
3. Any API route or parameter change in `backend_fastapi.py` now breaks TWO agent codebases!
"""

from __future__ import annotations

import json
from typing import Any
import httpx

# ===========================================================================
# HANDWRITTEN SCHEMAS #6 - #10 (OpenAI / vLLM `function.parameters` dialect)
# ===========================================================================
OPENAI_TOOL_SCHEMAS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "github_get_pr",
            "description": "Fetch GitHub PR metadata, SQL migration, linked Jira key, and CI check status.",
            "parameters": {
                "type": "object",
                "properties": {"pr_id": {"type": "integer"}},
                "required": ["pr_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "postgres_check_migration",
            "description": "Dry-run a SQL migration against staging DB and flag destructive DDL.",
            "parameters": {
                "type": "object",
                "properties": {"migration_sql": {"type": "string"}},
                "required": ["migration_sql"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "jira_get_issue",
            "description": "Fetch Jira ticket status, acceptance criteria, and rollback plan.",
            "parameters": {
                "type": "object",
                "properties": {"issue_key": {"type": "string"}},
                "required": ["issue_key"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "datadog_get_canary",
            "description": "Fetch Datadog 5xx error rate and p99 latency for the target service.",
            "parameters": {
                "type": "object",
                "properties": {"service": {"type": "string"}},
                "required": ["service"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "policy_authorize_merge",
            "description": "Evaluate deterministic merge authorization policy for actor role, branch, and risk.",
            "parameters": {
                "type": "object",
                "properties": {
                    "actor_role": {"type": "string"},
                    "target_branch": {"type": "string"},
                    "risk_level": {"type": "string"},
                },
                "required": ["actor_role", "target_branch", "risk_level"],
            },
        },
    },
]


# ===========================================================================
# HANDWRITTEN HTTP CLIENT FUNCTIONS #6 - #10 (Duplicated for OpenAI/vLLM bot)
# ===========================================================================
async def openai_integration_6_github(http: httpx.AsyncClient, pr_id: int) -> dict:
    return (await http.get(f"/github/pr/{pr_id}")).json()


async def openai_integration_7_postgres(http: httpx.AsyncClient, migration_sql: str) -> dict:
    return (await http.post("/postgres/migration-check", json={"migration_sql": migration_sql})).json()


async def openai_integration_8_jira(http: httpx.AsyncClient, issue_key: str) -> dict:
    return (await http.get(f"/jira/issue/{issue_key}")).json()


async def openai_integration_9_datadog(http: httpx.AsyncClient, service: str) -> dict:
    return (await http.get(f"/datadog/canary/{service}")).json()


async def openai_integration_10_policy(
    http: httpx.AsyncClient, actor_role: str, target_branch: str, risk_level: str
) -> dict:
    return (
        await http.post(
            "/policy/authorize",
            json={
                "actor_role": actor_role,
                "target_branch": target_branch,
                "risk_level": risk_level,
            },
        )
    ).json()


async def dispatch_openai_tool_call(
    http: httpx.AsyncClient, tool_call: dict[str, Any]
) -> dict[str, Any]:
    """OpenAI-specific `tool_calls` (JSON-stringified arguments) -> `role: tool` router."""
    fn_name = tool_call["function"]["name"]
    args = json.loads(tool_call["function"]["arguments"])

    if fn_name == "github_get_pr":
        data = await openai_integration_6_github(http, args["pr_id"])
    elif fn_name == "postgres_check_migration":
        data = await openai_integration_7_postgres(http, args["migration_sql"])
    elif fn_name == "jira_get_issue":
        data = await openai_integration_8_jira(http, args["issue_key"])
    elif fn_name == "datadog_get_canary":
        data = await openai_integration_9_datadog(http, args["service"])
    elif fn_name == "policy_authorize_merge":
        data = await openai_integration_10_policy(
            http, args["actor_role"], args["target_branch"], args["risk_level"]
        )
    else:
        raise ValueError(f"Unknown OpenAI tool: {fn_name}")

    return {
        "role": "tool",
        "tool_call_id": tool_call["id"],
        "content": json.dumps(data),
    }


async def run_openai_classical_gatekeeper(http: httpx.AsyncClient, pr_id: int) -> dict[str, Any]:
    """
    Executes the exact same 5-source PR merge check, but bound to OpenAI/vLLM's
    `tool_calls` + stringified-JSON message dialect.
    """
    pr_msg = await dispatch_openai_tool_call(
        http,
        {
            "id": "call_01",
            "type": "function",
            "function": {"name": "github_get_pr", "arguments": json.dumps({"pr_id": pr_id})},
        },
    )
    pr = json.loads(pr_msg["content"])

    tool_calls = [
        {
            "id": "call_02",
            "type": "function",
            "function": {
                "name": "postgres_check_migration",
                "arguments": json.dumps({"migration_sql": pr["migration_sql"]}),
            },
        },
        {
            "id": "call_03",
            "type": "function",
            "function": {
                "name": "jira_get_issue",
                "arguments": json.dumps({"issue_key": pr["jira_key"]}),
            },
        },
        {
            "id": "call_04",
            "type": "function",
            "function": {
                "name": "datadog_get_canary",
                "arguments": json.dumps({"service": pr["service"]}),
            },
        },
        {
            "id": "call_05",
            "type": "function",
            "function": {
                "name": "policy_authorize_merge",
                "arguments": json.dumps(
                    {
                        "actor_role": pr["author_role"],
                        "target_branch": pr["target_branch"],
                        "risk_level": pr["risk_level"],
                    }
                ),
            },
        },
    ]
    raw_msgs = [await dispatch_openai_tool_call(http, tc) for tc in tool_calls]
    db_res, jira_res, dd_res, pol_res = [json.loads(m["content"]) for m in raw_msgs]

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
        "agent": "OpenAI/vLLM Classical Agent (Integrations #6-#10)",
        "pr_id": pr_id,
        "approved": len(reasons) == 0,
        "blocking_reasons": reasons or ["All 5 merge gates passed"],
    }

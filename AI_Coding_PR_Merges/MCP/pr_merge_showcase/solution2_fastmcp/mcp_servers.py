"""
Solution 2 (FastMCP M+N Architecture): 5 Composable MCP Servers, Defined ONCE.

Compare this file against Solution 1 (`backend_fastapi.py` + `agent_claude_classical.py` + `agent_openai_classical.py`):
- 0 FastAPI URL routes or Pydantic request wrappers
- 0 handwritten Anthropic `input_schema` dictionaries
- 0 handwritten OpenAI `function.parameters` dictionaries
- 0 custom `httpx` client dispatch functions

Each of the 5 sources is an independent FastMCP server that can be deployed standalone
(e.g. `uv run fastmcp run solution2_fastmcp/mcp_servers.py:github_mcp`) OR mounted onto
a unified gateway (`gateway_mcp`).
"""

from __future__ import annotations

import os
from pathlib import Path
import sys
from typing import Any
from fastmcp import FastMCP

PROJECT_ROOT = str(Path(__file__).resolve().parent.parent)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from shared_data import (
    DATADOG_METRICS,
    JIRA_DB,
    PR_DB,
    check_sql_migration,
    evaluate_merge_policy,
)

# 1. GitHub MCP Server
github_mcp = FastMCP("GitHub-Source")


@github_mcp.tool()
def get_pr(pr_id: int) -> dict[str, Any]:
    """Fetch GitHub PR metadata, SQL migration, linked Jira key, and CI check status."""
    if pr_id not in PR_DB:
        raise ValueError(f"PR #{pr_id} not found")
    return PR_DB[pr_id]


# 2. Postgres / Staging DB MCP Server
postgres_mcp = FastMCP("Postgres-Source")


@postgres_mcp.tool()
def check_migration(migration_sql: str) -> dict[str, Any]:
    """Dry-run a SQL migration against staging DB and flag destructive DDL."""
    return check_sql_migration(migration_sql)


# 3. Jira MCP Server
#    JIRA_MODE=mock (default) -> offline fixtures from shared_data.JIRA_DB
#    JIRA_MODE=live           -> Jira Cloud REST API v3
#      Required env: JIRA_BASE_URL, JIRA_EMAIL, JIRA_API_TOKEN
#      Optional env: JIRA_AC_FIELD, JIRA_ROLLBACK_FIELD (site-specific custom field IDs,
#                    discover via GET /rest/api/3/field), JIRA_READY_STATUSES (comma-separated)
jira_mcp = FastMCP("Jira-Source")

JIRA_MODE = os.getenv("JIRA_MODE", "mock").lower()


def _get_issue_mock(issue_key: str) -> dict[str, Any]:
    if issue_key not in JIRA_DB:
        raise ValueError(f"Jira issue {issue_key} not found")
    return JIRA_DB[issue_key]


async def _get_issue_live(issue_key: str) -> dict[str, Any]:
    import httpx

    try:
        base_url = os.environ["JIRA_BASE_URL"].rstrip("/")
        auth = (os.environ["JIRA_EMAIL"], os.environ["JIRA_API_TOKEN"])
    except KeyError as missing:
        raise ValueError(f"JIRA_MODE=live requires env var {missing}") from None

    ac_field = os.getenv("JIRA_AC_FIELD", "")
    rollback_field = os.getenv("JIRA_ROLLBACK_FIELD", "")
    ready_statuses = {
        s.strip().lower()
        for s in os.getenv("JIRA_READY_STATUSES", "Ready for Merge,Ready for Release,Done").split(",")
    }
    fields = ",".join(f for f in ("summary", "status", ac_field, rollback_field) if f)

    async with httpx.AsyncClient(base_url=base_url, auth=auth, timeout=10) as http:
        resp = await http.get(f"/rest/api/3/issue/{issue_key}", params={"fields": fields})
        if resp.status_code == 404:
            raise ValueError(f"Jira issue {issue_key} not found")
        resp.raise_for_status()
        f = resp.json()["fields"]

    status = f["status"]["name"]
    # Fall back to workflow status if the site has no dedicated custom field.
    ac_verified = bool(f.get(ac_field)) if ac_field else status.lower() in ready_statuses
    return {
        "issue_key": issue_key,
        "summary": f.get("summary", ""),
        "status": status,
        "acceptance_criteria_verified": ac_verified,
        "rollback_plan_documented": bool(f.get(rollback_field)) if rollback_field else False,
    }


@jira_mcp.tool()
async def get_issue(issue_key: str) -> dict[str, Any]:
    """Fetch Jira ticket status, acceptance criteria, and rollback plan."""
    if JIRA_MODE == "live":
        return await _get_issue_live(issue_key)
    return _get_issue_mock(issue_key)


# 4. Datadog Canary MCP Server
datadog_mcp = FastMCP("Datadog-Source")


@datadog_mcp.tool()
def get_canary(service: str) -> dict[str, Any]:
    """Fetch Datadog 5xx error rate and p99 latency for the target service."""
    if service not in DATADOG_METRICS:
        raise ValueError(f"Service {service} not found")
    return DATADOG_METRICS[service]


# 5. Deterministic Policy Engine MCP Server
policy_mcp = FastMCP("Policy-Source")


@policy_mcp.tool()
def authorize_merge(actor_role: str, target_branch: str, risk_level: str) -> dict[str, Any]:
    """Evaluate deterministic merge authorization policy for actor role, branch, and risk."""
    return evaluate_merge_policy(
        actor_role=actor_role,
        target_branch=target_branch,
        risk_level=risk_level,
    )


# Unified Gateway composing all 5 MCP servers cleanly under namespaces
mcp = FastMCP("PR-Merge-Gatekeeper")
mcp.mount(github_mcp, namespace="github")
mcp.mount(postgres_mcp, namespace="postgres")
mcp.mount(jira_mcp, namespace="jira")
mcp.mount(datadog_mcp, namespace="datadog")
mcp.mount(policy_mcp, namespace="policy")


if __name__ == "__main__":
    mcp.run()

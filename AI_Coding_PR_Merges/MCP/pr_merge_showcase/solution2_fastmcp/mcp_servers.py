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
jira_mcp = FastMCP("Jira-Source")


@jira_mcp.tool()
def get_issue(issue_key: str) -> dict[str, Any]:
    """Fetch Jira ticket status, acceptance criteria, and rollback plan."""
    if issue_key not in JIRA_DB:
        raise ValueError(f"Jira issue {issue_key} not found")
    return JIRA_DB[issue_key]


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

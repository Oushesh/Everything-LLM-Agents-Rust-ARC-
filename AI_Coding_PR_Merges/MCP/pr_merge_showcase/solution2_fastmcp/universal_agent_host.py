"""
Solution 2 — Universal MCP Agent Host (`M + N` instead of `M × N`).

Run standalone:
    uv run python -m solution2_fastmcp.universal_agent_host

Notice:
- Tool schemas are discovered dynamically at runtime via `await client.list_tools()`.
- Generic ~5-line schema translators project ANY number of MCP tools (5, 50, or 500)
  to Claude, OpenAI/vLLM, or Gemini without writing a single tool-specific integration!
- Tool execution for EVERY model is one line: `await client.call_tool(name, args)`.
"""

from __future__ import annotations

import asyncio
from typing import Any

from fastmcp import Client
from rich.console import Console
from rich.table import Table

from solution2_fastmcp.mcp_servers import mcp


# ===========================================================================
# GENERIC 1-TIME PROTOCOL ADAPTERS (Works for 5 tools or 500 tools!)
# ===========================================================================
def mcp_tools_to_claude(mcp_tools: list[Any]) -> list[dict[str, Any]]:
    """Generic O(1)-code converter from MCP Tool -> Anthropic tool spec."""
    return [
        {"name": t.name, "description": t.description or "", "input_schema": t.input_schema}
        for t in mcp_tools
    ]


def mcp_tools_to_openai(mcp_tools: list[Any]) -> list[dict[str, Any]]:
    """Generic O(1)-code converter from MCP Tool -> OpenAI / vLLM tool spec."""
    return [
        {
            "type": "function",
            "function": {
                "name": t.name,
                "description": t.description or "",
                "parameters": t.input_schema,
            },
        }
        for t in mcp_tools
    ]


def mcp_tools_to_gemini(mcp_tools: list[Any]) -> list[dict[str, Any]]:
    """Generic O(1)-code converter from MCP Tool -> Gemini FunctionDeclaration."""
    return [
        {"name": t.name, "description": t.description or "", "parameters": t.input_schema}
        for t in mcp_tools
    ]


# ===========================================================================
# SINGLE UNIVERSAL HOST LOOP (Shared by Claude, OpenAI/vLLM, and Gemini!)
# ===========================================================================
async def run_universal_mcp_gatekeeper(model_name: str, pr_id: int) -> dict[str, Any]:
    """
    Connects to the FastMCP server, discovers all 5 tools dynamically,
    and executes tool calls through the single `client.call_tool(name, args)` channel.
    """
    async with Client(mcp) as client:
        # 1. Dynamic Discovery — zero hardcoded tool schemas!
        discovered_tools = await client.list_tools()

        # Verify automatic projection to any model family (Claude, OpenAI/vLLM, Gemini)
        if "Claude" in model_name:
            projected_schemas = mcp_tools_to_claude(discovered_tools)
        elif "Gemini" in model_name:
            projected_schemas = mcp_tools_to_gemini(discovered_tools)
        else:
            projected_schemas = mcp_tools_to_openai(discovered_tools)

        # 2. Uniform Execution — NO per-endpoint httpx URLs, NO GET/POST branching!
        pr = (await client.call_tool("github_get_pr", {"pr_id": pr_id})).data

        db_task = client.call_tool("postgres_check_migration", {"migration_sql": pr["migration_sql"]})
        jira_task = client.call_tool("jira_get_issue", {"issue_key": pr["jira_key"]})
        dd_task = client.call_tool("datadog_get_canary", {"service": pr["service"]})
        pol_task = client.call_tool(
            "policy_authorize_merge",
            {
                "actor_role": pr["author_role"],
                "target_branch": pr["target_branch"],
                "risk_level": pr["risk_level"],
            },
        )
        db_res, jira_res, dd_res, pol_res = [
            r.data for r in await asyncio.gather(db_task, jira_task, dd_task, pol_task)
        ]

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
            "agent": f"{model_name} via Universal MCP Host",
            "discovered_tool_count": len(projected_schemas),
            "pr_id": pr_id,
            "approved": len(reasons) == 0,
            "blocking_reasons": reasons or ["All 5 merge gates passed"],
        }


async def main() -> None:
    console = Console()
    console.rule("[bold green]Solution 2: FastMCP Servers + Universal MCP Host (M+N)")

    async with Client(mcp) as client:
        tools = await client.list_tools()
        console.print(
            f"• Auto-discovered MCP tools: [bold cyan]{[t.name for t in tools]}[/bold cyan]\n"
            f"• Handwritten per-model tool schemas: [bold green]0[/bold green]\n"
            f"• Handwritten HTTP client wrappers: [bold green]0[/bold green]\n"
            f"• Bonus: Adding a 3rd model ([bold]Gemini[/bold]) took [bold green]0 new tool integrations![/bold green]\n"
        )

    table = Table(title="FastMCP Universal Host PR Merge Gate Decisions (3 Models × 5 Sources)")
    table.add_column("Model Connected to Host", style="cyan")
    table.add_column("PR #", justify="right")
    table.add_column("Decision", style="bold")
    table.add_column("Findings Across 5 MCP Servers")

    models = ["Claude", "OpenAI / Local vLLM", "Gemini"]
    for pr_id in (142, 143):
        for model in models:
            res = await run_universal_mcp_gatekeeper(model, pr_id)
            badge = "[green]APPROVE[/green]" if res["approved"] else "[red]BLOCK[/red]"
            table.add_row(
                res["agent"],
                str(res["pr_id"]),
                badge,
                "; ".join(res["blocking_reasons"]),
            )

    console.print(table)


if __name__ == "__main__":
    asyncio.run(main())

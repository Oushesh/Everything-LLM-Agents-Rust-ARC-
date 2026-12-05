"""
Single-command interview demo running BOTH Solution 1 (Classical M×N) and
Solution 2 (FastMCP M+N) back-to-back, followed by an architecture scorecard.

Usage (from MCP/pr_merge_showcase):
    uv run python compare_both.py
"""

from __future__ import annotations

import asyncio
from rich.console import Console
from rich.table import Table

from solution1_classical.run_classical_demo import main as run_classical
from solution2_fastmcp.universal_agent_host import main as run_fastmcp


async def main() -> None:
    console = Console()
    await run_classical()
    console.print()
    await run_fastmcp()
    console.print()

    scorecard = Table(title="Interview Architecture Scorecard: Classical REST vs. FastMCP")
    scorecard.add_column("Engineering Metric", style="bold")
    scorecard.add_column("Solution 1: Classical FastAPI (M×N)", style="yellow")
    scorecard.add_column("Solution 2: FastMCP (M+N)", style="green")

    scorecard.add_row("Backend Route / Pydantic Boilerplate", "5 FastAPI routes + request models", "0 (FastMCP infers from type hints)")
    scorecard.add_row("Tool Schemas for 2 Models × 5 Sources", "10 handwritten JSON schemas", "0 handwritten (auto-discovered)")
    scorecard.add_row("Adding a 3rd Model (e.g., Gemini)", "+5 more schemas & wrappers (15 total)", "0 new tool integrations")
    scorecard.add_row("HTTP Client / URL Dispatch Code", "10 custom httpx functions + if/elif routers", "1 call: client.call_tool(name, args)")
    scorecard.add_row("Security Boundary", "Must guard each REST client & agent loop", "Deterministic Policy + Read-Only SQLite inside MCP server")

    console.print(scorecard)


if __name__ == "__main__":
    asyncio.run(main())

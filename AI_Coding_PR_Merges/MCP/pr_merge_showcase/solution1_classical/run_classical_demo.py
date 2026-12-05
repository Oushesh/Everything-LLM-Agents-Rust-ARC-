"""
Run Solution 1 (Classical FastAPI + 10 Per-Model Integrations):
    uv run python -m solution1_classical.run_classical_demo
"""

from __future__ import annotations

import asyncio
import httpx
from rich.console import Console
from rich.table import Table

from solution1_classical.backend_fastapi import app
from solution1_classical.agent_claude_classical import (
    CLAUDE_TOOL_SCHEMAS,
    run_claude_classical_gatekeeper,
)
from solution1_classical.agent_openai_classical import (
    OPENAI_TOOL_SCHEMAS,
    run_openai_classical_gatekeeper,
)


async def main() -> None:
    console = Console()
    console.rule("[bold yellow]Solution 1: Classical FastAPI + M×N Custom Integrations")

    total_schemas = len(CLAUDE_TOOL_SCHEMAS) + len(OPENAI_TOOL_SCHEMAS)
    console.print(
        f"• FastAPI REST Routes maintained: [bold]5[/bold]\n"
        f"• Handwritten Model Tool Schemas + HTTP Wrappers maintained: "
        f"[bold red]{total_schemas} (2 models × 5 sources)[/bold red]\n"
    )

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://classical-fastapi") as http:
        table = Table(title="Classical M×N PR Merge Gate Decisions")
        table.add_column("Agent Stack", style="cyan")
        table.add_column("PR #", justify="right")
        table.add_column("Decision", style="bold")
        table.add_column("Findings Across 5 Sources")

        for pr_id in (142, 143):
            for runner in (run_claude_classical_gatekeeper, run_openai_classical_gatekeeper):
                res = await runner(http, pr_id)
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

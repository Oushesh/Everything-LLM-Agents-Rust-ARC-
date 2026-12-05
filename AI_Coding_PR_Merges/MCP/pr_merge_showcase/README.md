# AI PR Merge Gatekeeper: Classical (`M × N`) vs. FastMCP (`M + N`)

An interview-ready, offline-runnable architecture demo showing **why MCP exists** and how **FastMCP** eliminates `M × N` per-model integration sprawl across 5 production engineering data sources.

> 📐 Full design doc with architecture diagrams: [PR_MERGE_GATE_COMPARISON_PLAN.md](./PR_MERGE_GATE_COMPARISON_PLAN.md)

---

## The Scenario
Before merging a Pull Request to `main`, an **AI Merge Gatekeeper** must verify **5 independent sources**:
1. **GitHub** — PR metadata, diff, CI check status, and SQL migration script
2. **Postgres / SQLite Staging Replica** — Dry-run DDL syntax & destructive migration check (`DROP COLUMN`, etc.)
3. **Jira** — Acceptance criteria verification & rollback plan status
4. **Datadog** — Canary `5xx` error rate & `p99` latency SLO check
5. **Policy Engine (Cedar-style)** — Deterministic role/branch/risk authorization (`automation-bot` vs. `senior-engineer` vs. `staff-approver`)

Two realistic PRs are included in `shared_data.py`:
- **PR `#142` (`APPROVE`):** Additive `currency` column with `'USD'` default, `PROJ-88` ready, healthy canary (`0.02%` 5xx), permitted `senior-engineer` role.
- **PR `#143` (`BLOCK`):** Destructive `DROP COLUMN legacy_card_token`, `PROJ-89` blocked, unhealthy canary (`3.85%` 5xx), `automation-bot` blocked by policy on `high` risk.

---

## Quick Start (Live Interview Commands)

```bash
cd MCP/pr_merge_showcase

# 1. Run BOTH architectures back-to-back with an Architecture Scorecard:
uv run python compare_both.py

# 2. Run only Solution 1 (Classical FastAPI + 10 per-model integrations):
uv run python -m solution1_classical.run_classical_demo

# 3. Optional: Open FastAPI Swagger UI for Solution 1 on http://127.0.0.1:8001/docs
uv run uvicorn solution1_classical.backend_fastapi:app --port 8001 --reload

# 4. Run only Solution 2 (FastMCP 5 composable servers + Universal Host across 3 models):
uv run python -m solution2_fastmcp.universal_agent_host

# 5. Inspect or interactively test the FastMCP server via CLI / Browser UI:
uv run fastmcp inspect solution2_fastmcp/mcp_servers.py
uv run fastmcp call solution2_fastmcp/mcp_servers.py github_get_pr pr_id=142
uv run fastmcp dev inspector solution2_fastmcp/mcp_servers.py
```

---

## Live Jira Mode (Optional)

The Jira MCP tool defaults to offline fixtures (`JIRA_MODE=mock`). To query a real Jira Cloud site instead:

```bash
export JIRA_MODE=live
export JIRA_BASE_URL=https://<your-site>.atlassian.net
export JIRA_EMAIL=you@company.com
export JIRA_API_TOKEN=<token from id.atlassian.com/manage-profile/security/api-tokens>

# Optional: site-specific custom field IDs (find them via GET /rest/api/3/field)
export JIRA_AC_FIELD=customfield_10050        # "Acceptance criteria verified"
export JIRA_ROLLBACK_FIELD=customfield_10051  # "Rollback plan"
# Without JIRA_AC_FIELD, acceptance is inferred from workflow status:
export JIRA_READY_STATUSES="Ready for Merge,Ready for Release,Done"

uv run fastmcp call solution2_fastmcp/mcp_servers.py jira_get_issue issue_key=PROJ-123
```

The live response is normalized to the exact same shape as the mock, so **no agent or host code changes**. That's the MCP decoupling in action.

---

## File-by-File Interview Walkthrough

1. **`shared_data.py`** — Deterministic fixtures + in-memory SQLite DDL dry-runner + deterministic authorization policy.
2. **`solution1_classical/` (`M × N` = 10 custom integrations for 2 models × 5 sources):**
   - `backend_fastapi.py` — 5 REST endpoints (`GET` & `POST`) + Pydantic request models.
   - `agent_claude_classical.py` — **Integrations #1–#5**: 5 handwritten Anthropic `input_schema` dicts + 5 `httpx` wrappers + `tool_use` router.
   - `agent_openai_classical.py` — **Integrations #6–#10**: 5 handwritten OpenAI/vLLM `function.parameters` dicts + 5 `httpx` wrappers + `tool_calls` router.
3. **`solution2_fastmcp/` (`M + N` = 5 MCP tools defined once, 0 per-model tool glue):**
   - `mcp_servers.py` — 5 standalone FastMCP servers (`github_mcp`, `postgres_mcp`, `jira_mcp`, `datadog_mcp`, `policy_mcp`) composed onto one gateway via `mcp.mount(..., namespace=...)`.
   - `universal_agent_host.py` — Discovers schemas dynamically via `await client.list_tools()` and routes every call via `await client.call_tool(name, args)` across **Claude, OpenAI/vLLM, and Gemini** with zero new tool code.

---

## 3 Key Talking Points for Interviews
1. **Decoupling (`M × N` → `M + N`):** Adding a 3rd model (`Gemini`) in Solution 1 requires writing 5 more tool schemas and dispatchers (15 total). In Solution 2 (`universal_agent_host.py`), adding Gemini required **zero** changes to any of the 5 tool servers.
2. **Composability:** Because `mcp_servers.py` defines 5 independent `FastMCP` instances (`github_mcp`, `postgres_mcp`, etc.), teams can deploy each domain as an isolated microservice (`fastmcp run mcp_servers.py:policy_mcp --transport http`) or mount them onto a single gateway (`mcp.mount()`).
3. **Deterministic Security Boundary:** Even if an LLM hallucinates or gets prompt-injected by a malicious PR description, SQLite staging dry-runs and `policy_authorize_merge` execute deterministically inside the MCP server — the LLM never gets raw prod DB credentials or direct merge tokens.

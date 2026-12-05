# AI PR Merge Gatekeeper: Classical (`M × N`) vs. FastMCP (`M + N`)

An interview-ready demo inside `AI_Coding_PR_Merges` that evaluates whether **PR #142** is safe to merge by checking **5 sources** (GitHub, Postgres, Jira, Datadog, Policy Engine) across **2 model stacks** (e.g., Anthropic Claude + OpenAI / local vLLM).

> [!TIP]
> **Why this wins interviews:** Both solutions query the exact same deterministic local dataset (SQLite + mock telemetry for PR `#142`), so you can run the entire demo live in 5 seconds without external SaaS accounts flaking out — while visibly proving how MCP collapses **10 custom model-to-API integrations** into **5 reusable MCP tools + 1 generic client loop**.

---

## 1. Do We Need FastAPI?

| Layer | Solution 1: Classical (`M × N`) | Solution 2: FastMCP (`M + N`) |
|---|---|---|
| **Tool / Source Servers** | **Yes — FastAPI required.** You write REST endpoints, Pydantic request/response models, HTTP status handling, and auth middleware for all 5 sources. | **No FastAPI needed.** `FastMCP` serves HTTP (`/mcp`) or `stdio` directly from plain Python functions and auto-generates schemas from type hints + docstrings. |
| **LLM Tool Schemas** | **Duplicated per model (`2 × 5 = 10`).** Anthropic wants `input_schema`; OpenAI/vLLM wants `type: "function", function: {parameters}`; Gemini wants `FunctionDeclaration`. | **Zero manual schemas.** `await client.list_tools()` fetches standard MCP schemas at runtime and maps them generically in ~5 lines. |
| **Tool Dispatch (`if/elif`)** | **Duplicated per agent.** Every agent maintains its own `httpx` client calls, URL routing, retries, and JSON serialization for each of the 5 endpoints. | **Single line:** `await client.call_tool(tool_name, tool_args)` routes any tool call automatically. |
| **Optional Webhook UI/API** | FastAPI `/review-pr` endpoint | *(Optional)* Only if you want a thin REST webhook to trigger the MCP Host from GitHub Actions or curl. |

---

## 2. Software Flow Comparison

````carousel
```mermaid
flowchart LR
    subgraph Models["2 Agent Stacks (Duplicated Glue)"]
        CA["Claude Agent\n(5 Anthropic Schemas +\n5 httpx wrappers)"]
        OA["OpenAI / vLLM Agent\n(5 OpenAI Schemas +\n5 httpx wrappers)"]
    end

    subgraph FastAPI["FastAPI Backend Services (5 REST APIs)"]
        S1["GET /github/pr/{id}"]
        S2["POST /postgres/check"]
        S3["GET /jira/issue/{key}"]
        S4["GET /datadog/canary"]
        S5["POST /policy/authorize"]
    end

    CA -->|"5 custom integrations"| S1 & S2 & S3 & S4 & S5
    OA -->|"5 custom integrations"| S1 & S2 & S3 & S4 & S5
```
<!-- slide -->
```mermaid
flowchart LR
    subgraph Models["Any Model via 1 Generic MCP Host"]
        M1["Claude"]
        M2["OpenAI / Local vLLM"]
        HOST["Universal MCP Host\n(list_tools + call_tool)"]
        M1 & M2 <--> HOST
    end

    subgraph MCP["FastMCP Servers (Defined Once)"]
        T1["github_mcp\nget_pr_diff"]
        T2["postgres_mcp\ncheck_migration"]
        T3["jira_mcp\nget_ticket"]
        T4["datadog_mcp\nget_canary_health"]
        T5["policy_mcp\nauthorize_merge"]
    end

    HOST <-->|"1 standard protocol (MCP)"| T1 & T2 & T3 & T4 & T5
```
````

---

## 3. Proposed Project Structure

We can scaffold this cleanly under `MCP/pr_merge_showcase/` (or directly evolve `MCP/fast_mcp/`):

```text
MCP/pr_merge_showcase/
├── pyproject.toml                  # uv project: fastapi, uvicorn, httpx, fastmcp
├── shared_data.py                  # Realistic PR #142 fixture + local SQLite schema
├── solution1_classical/
│   ├── backend_fastapi.py          # 5 FastAPI REST endpoints + Pydantic models
│   ├── agent_claude_classical.py   # 5 Anthropic schemas + 5 httpx wrappers (Integration 1..5)
│   └── agent_openai_classical.py   # 5 OpenAI schemas + 5 httpx wrappers    (Integration 6..10)
└── solution2_fastmcp/
    ├── mcp_servers.py              # All 5 sources as FastMCP servers (composable via mount)
    └── universal_agent_host.py     # 1 model-agnostic loop that works with Claude, OpenAI/vLLM, or Mock LLM
```

---

## 4. Draft Code: Solution 1 (Classical FastAPI + 10 Integrations)

### A. `solution1_classical/backend_fastapi.py` (5 REST Endpoints)
```python
from fastapi import FastAPI
from pydantic import BaseModel
from shared_data import PR_DB, JIRA_DB, DATADOG_METRICS, run_readonly_sql, check_cedar_rule

app = FastAPI(title="Classical PR Gatekeeper Backend")

class SqlCheckRequest(BaseModel):
    migration_sql: str

class PolicyRequest(BaseModel):
    actor: str
    branch: str
    risk_level: str

@app.get("/github/pr/{pr_id}")
def get_pr(pr_id: int):
    return PR_DB.get(pr_id, {"error": "PR not found"})

@app.post("/postgres/check")
def check_migration(req: SqlCheckRequest):
    return run_readonly_sql(req.migration_sql)

@app.get("/jira/issue/{issue_key}")
def get_jira_issue(issue_key: str):
    return JIRA_DB.get(issue_key, {"error": "Issue not found"})

@app.get("/datadog/canary/{service}")
def get_canary_health(service: str):
    return DATADOG_METRICS.get(service, {"error": "Unknown service"})

@app.post("/policy/authorize")
def authorize_merge(req: PolicyRequest):
    return {"allowed": check_cedar_rule(req.actor, req.branch, req.risk_level)}
```

### B. The `M × N` Pain: `agent_claude_classical.py` vs. `agent_openai_classical.py`
Every model stack forces you to rewrite **all 5 schemas** and **all 5 HTTP dispatch branches**:

```python
# --- Integration 1..5 in agent_claude_classical.py (Anthropic format: `input_schema`) ---
CLAUDE_TOOLS = [
    {
        "name": "get_pr",
        "description": "Fetch GitHub PR diff, author, and CI checks",
        "input_schema": {
            "type": "object",
            "properties": {"pr_id": {"type": "integer"}},
            "required": ["pr_id"],
        },
    },
    # ... 4 more handwritten Anthropic tool dicts (postgres, jira, datadog, policy) ...
]

# --- Integration 6..10 in agent_openai_classical.py (OpenAI/vLLM format: `function.parameters`) ---
OPENAI_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_pr",
            "description": "Fetch GitHub PR diff, author, and CI checks",
            "parameters": {
                "type": "object",
                "properties": {"pr_id": {"type": "integer"}},
                "required": ["pr_id"],
            },
        },
    },
    # ... 4 more handwritten OpenAI tool dicts ...
]

# PLUS duplicated httpx dispatchers in each agent codebase:
async def dispatch_classical_tool(name: str, args: dict) -> dict:
    async with httpx.AsyncClient(base_url="http://127.0.0.1:8001") as http:
        if name == "get_pr":
            return (await http.get(f"/github/pr/{args['pr_id']}")).json()
        elif name == "check_migration":
            return (await http.post("/postgres/check", json=args)).json()
        elif name == "get_jira_issue":
            return (await http.get(f"/jira/issue/{args['issue_key']}")).json()
        elif name == "get_canary_health":
            return (await http.get(f"/datadog/canary/{args['service']}")).json()
        elif name == "authorize_merge":
            return (await http.post("/policy/authorize", json=args)).json()
        raise ValueError(f"Unknown tool: {name}")
```

---

## 5. Draft Code: Solution 2 (FastMCP — 5 Tools Once, 0 Per-Model Glue)

### A. `solution2_fastmcp/mcp_servers.py`
No FastAPI routes, no Pydantic request wrappers, no manual JSON Schema dicts — each source can live as its own micro-MCP server and compose cleanly onto one gateway (or run independently):

```python
from fastmcp import FastMCP
from shared_data import PR_DB, JIRA_DB, DATADOG_METRICS, run_readonly_sql, check_cedar_rule

mcp = FastMCP("PR-Merge-Gatekeeper")

@mcp.tool()
def get_pr(pr_id: int) -> dict:
    """Fetch GitHub PR diff, linked ticket, and CI status."""
    return PR_DB.get(pr_id, {"error": "PR not found"})

@mcp.tool()
def check_migration(migration_sql: str) -> dict:
    """Validate SQL migration safety against the read-only staging schema."""
    return run_readonly_sql(migration_sql)

@mcp.tool()
def get_jira_issue(issue_key: str) -> dict:
    """Retrieve Jira acceptance criteria and sprint status."""
    return JIRA_DB.get(issue_key, {"error": "Issue not found"})

@mcp.tool()
def get_canary_health(service: str) -> dict:
    """Check Datadog 5xx error rate and p99 latency for a service."""
    return DATADOG_METRICS.get(service, {"error": "Unknown service"})

@mcp.tool()
def authorize_merge(actor: str, branch: str, risk_level: str) -> dict:
    """Evaluate deterministic deploy/merge policy rules."""
    return {"allowed": check_cedar_rule(actor, branch, risk_level)}

if __name__ == "__main__":
    mcp.run()
```

### B. `solution2_fastmcp/universal_agent_host.py`
One single host loop discovers all 5 tools dynamically and executes any tool call — swapping Claude, OpenAI/vLLM, Gemini, or a deterministic demo driver changes **zero** tool integration code:

```python
from fastmcp import Client
from mcp_servers import mcp

async def run_merge_gate(pr_id: int, model_adapter):
    async with Client(mcp) as mcp_client:
        # 1. Dynamic discovery — never hardcode 5 schemas per model again
        mcp_tools = await mcp_client.list_tools()

        # 2. Model decides which tools to call; MCP executes them uniformly
        decision = await model_adapter.run_loop(
            prompt=f"Audit PR #{pr_id} across GitHub, Jira, Postgres, Datadog, and Policy.",
            mcp_tools=mcp_tools,
            call_tool=lambda name, args: mcp_client.call_tool(name, args),
        )
        return decision
```

---

## 6. Execution Steps Once You Approve

1. Create `MCP/pr_merge_showcase/` with `uv` (`fastapi`, `uvicorn`, `httpx`, `fastmcp`).
2. Implement `shared_data.py` with realistic PR `#142` data (e.g., an `ALTER TABLE` migration + Jira `PROJ-88` + Datadog canary metrics + policy check) backed by Python's built-in `sqlite3`.
3. Implement **Solution 1 (`solution1_classical/`)** with FastAPI + both Claude & OpenAI classical tool integrations + runnable demo script.
4. Implement **Solution 2 (`solution2_fastmcp/`)** with 5 modular FastMCP servers + universal MCP Host + runnable comparison script (including a zero-API-key deterministic mock LLM mode **plus** optional real API key support so you can demo offline or live).
5. Add a crisp `README.md` cheat-sheet with interview talking points and exact commands to run both side-by-side.

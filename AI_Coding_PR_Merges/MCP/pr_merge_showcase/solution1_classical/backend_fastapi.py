"""
Solution 1 (Classical Pre-MCP): FastAPI REST Backend for the 5 Data Sources.

Notice the boilerplate required BEFORE any LLM even connects:
- Custom URL routes & HTTP verbs (GET vs POST) per source
- Explicit Pydantic request bodies for POST endpoints
- HTTPException mapping for missing records

Run standalone Swagger UI if desired:
    uv run uvicorn solution1_classical.backend_fastapi:app --port 8001 --reload
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from shared_data import (
    DATADOG_METRICS,
    JIRA_DB,
    PR_DB,
    check_sql_migration,
)
from policy_engine import evaluate_merge_policy

app = FastAPI(
    title="Classical PR Merge Gatekeeper REST API",
    description="5 bespoke REST endpoints that every LLM agent must integrate with manually.",
)


class SqlMigrationRequest(BaseModel):
    migration_sql: str


class PolicyCheckRequest(BaseModel):
    actor_role: str
    target_branch: str
    risk_level: str


# 1. GitHub REST endpoint
@app.get("/github/pr/{pr_id}")
def get_github_pr(pr_id: int) -> dict:
    if pr_id not in PR_DB:
        raise HTTPException(status_code=404, detail=f"PR #{pr_id} not found")
    return PR_DB[pr_id]


# 2. Staging DB Migration REST endpoint you have have any function here
@app.post("/postgres/migration-check")
def post_migration_check(req: SqlMigrationRequest) -> dict:
    return check_sql_migration(req.migration_sql)


# 3. Jira REST endpoint
@app.get("/jira/issue/{issue_key}")
def get_jira_issue(issue_key: str) -> dict:
    if issue_key not in JIRA_DB:
        raise HTTPException(status_code=404, detail=f"Issue {issue_key} not found")
    return JIRA_DB[issue_key]


# 4. Datadog Canary REST endpoint
@app.get("/datadog/canary/{service}")
def get_datadog_canary(service: str) -> dict:
    if service not in DATADOG_METRICS:
        raise HTTPException(status_code=404, detail=f"Service {service} not found")
    return DATADOG_METRICS[service]


# 5. Policy Engine REST endpoint
@app.post("/policy/authorize")
def post_policy_authorize(req: PolicyCheckRequest) -> dict:
    return evaluate_merge_policy(
        actor_role=req.actor_role,
        target_branch=req.target_branch,
        risk_level=req.risk_level,
    )

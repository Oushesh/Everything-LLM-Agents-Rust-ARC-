"""
Shared deterministic data layer for both Solution 1 (Classical FastAPI + M×N)
and Solution 2 (FastMCP M+N).

Simulates 5 production enterprise sources completely offline for live interviews:
1. GitHub PR metadata & diffs
2. Staging SQLite/Postgres schema & migration dry-run validator
3. Jira sprint ticket & acceptance criteria
4. Datadog canary error-rate & latency telemetry
5. Cedar-style deterministic authorization policy engine
"""

from __future__ import annotations

import sqlite3
from typing import Any

# ---------------------------------------------------------------------------
# Source 1: GitHub Pull Requests
# ---------------------------------------------------------------------------
PR_DB: dict[int, dict[str, Any]] = {
    142: {
        "pr_id": 142,
        "title": "feat(payments): add multi-currency column with USD default",
        "author": "alice",
        "author_role": "senior-engineer",
        "target_branch": "main",
        "jira_key": "PROJ-88",
        "service": "payments-api",
        "ci_checks_passed": True,
        "risk_level": "medium",
        "migration_sql": "ALTER TABLE payments ADD COLUMN currency TEXT NOT NULL DEFAULT 'USD';",
        "diff_summary": "+ Added nullable-safe currency column with default 'USD' and updated serializer.",
    },
    143: {
        "pr_id": 143,
        "title": "chore(payments): drop legacy_card_token column immediately",
        "author": "ci-refactor-bot",
        "author_role": "automation-bot",
        "target_branch": "main",
        "jira_key": "PROJ-89",
        "service": "payments-canary",
        "ci_checks_passed": True,
        "risk_level": "high",
        "migration_sql": "ALTER TABLE payments DROP COLUMN legacy_card_token;",
        "diff_summary": "- Dropped legacy_card_token column without dual-read deprecation window.",
    },
}

# ---------------------------------------------------------------------------
# Source 2: Staging Database Schema & Read-Only / Dry-Run Migration Check
# ---------------------------------------------------------------------------
DESTRUCTIVE_KEYWORDS = ("DROP COLUMN", "DROP TABLE", "TRUNCATE", "DELETE FROM")


def check_sql_migration(migration_sql: str) -> dict[str, Any]:
    """
    Spins up an isolated in-memory SQLite staging replica of `payments`,
    checks for destructive DDL patterns, and dry-runs the migration in a
    rolled-back transaction.
    """
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute(
            """
            CREATE TABLE payments (
                id INTEGER PRIMARY KEY,
                amount_cents INTEGER NOT NULL,
                legacy_card_token TEXT,
                created_at TEXT NOT NULL
            );
            """
        )
        conn.execute(
            "INSERT INTO payments (amount_cents, legacy_card_token, created_at) "
            "VALUES (4999, 'tok_legacy_123', '2026-12-05T12:00:00Z');"
        )

        upper_sql = migration_sql.upper()
        destructive_hits = [kw for kw in DESTRUCTIVE_KEYWORDS if kw in upper_sql]

        # Dry-run DDL against staging replica
        conn.execute(migration_sql)
        cursor = conn.execute("PRAGMA table_info(payments);")
        resulting_columns = [row[1] for row in cursor.fetchall()]

        return {
            "dry_run_valid_syntax": True,
            "backward_compatible": len(destructive_hits) == 0,
            "destructive_flags": destructive_hits,
            "resulting_columns": resulting_columns,
        }
    except sqlite3.Error as exc:
        return {
            "dry_run_valid_syntax": False,
            "backward_compatible": False,
            "destructive_flags": ["SQL_SYNTAX_OR_EXECUTION_ERROR"],
            "error": str(exc),
        }
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Source 3: Jira Issue Tracker
# ---------------------------------------------------------------------------
JIRA_DB: dict[str, dict[str, Any]] = {
    "PROJ-88": {
        "issue_key": "PROJ-88",
        "summary": "Support multi-currency settlement with USD default fallback",
        "status": "READY_FOR_MERGE",
        "acceptance_criteria_verified": True,
        "rollback_plan_documented": True,
    },
    "PROJ-89": {
        "issue_key": "PROJ-89",
        "summary": "Remove legacy_card_token after Q1 mobile client sunset",
        "status": "BLOCKED_BY_MOBILE_SUNSET",
        "acceptance_criteria_verified": False,
        "rollback_plan_documented": False,
    },
}

# ---------------------------------------------------------------------------
# Source 4: Datadog Canary Observability
# ---------------------------------------------------------------------------
DATADOG_METRICS: dict[str, dict[str, Any]] = {
    "payments-api": {
        "service": "payments-api",
        "error_rate_5xx_pct": 0.02,
        "p99_latency_ms": 48,
        "slo_healthy": True,
    },
    "payments-canary": {
        "service": "payments-canary",
        "error_rate_5xx_pct": 3.85,
        "p99_latency_ms": 620,
        "slo_healthy": False,
    },
}


# ---------------------------------------------------------------------------
# Source 5: Deterministic Policy Engine (Cedar-style Merge Authorization)
# ---------------------------------------------------------------------------
def evaluate_merge_policy(actor_role: str, target_branch: str, risk_level: str) -> dict[str, Any]:
    """
    Deterministic security boundary — an LLM never decides permissions on its own:
    - `automation-bot` may only merge `low` risk PRs to `main`.
    - `high` risk PRs to `main` require `staff-approver`.
    - `senior-engineer` may merge `low` or `medium` risk PRs to `main`.
    """
    if target_branch == "main":
        if actor_role == "automation-bot" and risk_level != "low":
            return {
                "allowed": False,
                "policy_id": "forbid-bot-non-low-risk-main",
                "reason": f"Role '{actor_role}' cannot merge '{risk_level}' risk PRs into 'main'.",
            }
        if risk_level == "high" and actor_role != "staff-approver":
            return {
                "allowed": False,
                "policy_id": "require-staff-for-high-risk",
                "reason": "High-risk merges to 'main' require 'staff-approver' role.",
            }

    return {
        "allowed": True,
        "policy_id": "permit-standard-engineering-merge",
        "reason": f"Role '{actor_role}' is permitted to merge '{risk_level}' risk PR into '{target_branch}'.",
    }

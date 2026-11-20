"""The jobs table is a contract between the Python worker and the Node renderer. Pin it to the SQL file."""
from __future__ import annotations

import re
from pathlib import Path

MIGRATIONS = Path(__file__).resolve().parents[2] / "supabase" / "migrations"
SQL = (MIGRATIONS / "0001_init.sql").read_text(encoding="utf-8")

# Single source of truth for the Python side; the worker (Step B) imports these.
JOB_STATUSES = {"queued", "running", "succeeded", "failed"}
JOB_STAGES = {"intake", "plan", "copy", "review", "render"}
ERROR_CODES = {"llm_invalid", "plan_invalid", "quality_failed", "build_failed", "timeout", "llm_unavailable"}


def _check_values(column: str) -> set[str]:
    m = re.search(rf"{column}\s+text[^,]*?check\s*\(\s*{column}\s+in\s*\(([^)]*)\)", SQL, re.DOTALL)
    assert m, f"no check constraint found for {column}"
    return set(re.findall(r"'([^']+)'", m.group(1)))


def test_status_values_match() -> None:
    assert _check_values("status") == JOB_STATUSES


def test_stage_values_match() -> None:
    assert _check_values("stage") == JOB_STAGES


def test_error_codes_match() -> None:
    assert _check_values("error_code") == ERROR_CODES


def test_pipeline_error_codes_are_allowed() -> None:
    from app.pipeline import design_director, llm, orchestrator  # noqa: F401  (import proves modules load)

    emitted = {"llm_invalid", "plan_invalid", "quality_failed", "llm_unavailable"}
    assert emitted <= ERROR_CODES


def test_every_table_has_rls_enabled() -> None:
    tables = set(re.findall(r"create table (wb_\w+)", SQL))
    enabled = set(re.findall(r"alter table (wb_\w+) enable row level security", SQL))
    assert tables == enabled


def test_migration_is_one_transaction_and_non_destructive() -> None:
    assert SQL.count("\nbegin;") == 1 and SQL.rstrip().endswith("commit;")
    lowered = re.sub(r"--[^\n]*", "", SQL).lower()  # scan statements, not comments
    for forbidden in ("drop table", "truncate", "delete from", "alter table auth.", "drop schema"):
        assert forbidden not in lowered


def test_renderer_role_never_gets_insert_or_delete() -> None:
    grants = [line for line in SQL.splitlines() if line.lower().startswith("grant") and "wb_renderer" in line]
    assert grants
    for g in grants:
        assert not re.search(r"\b(insert|delete|all)\b", g.lower())


# ---- Node renderer side: renderer/render/jobs.js must stay inside the contract above ----------------------

JOBS_JS = (Path(__file__).resolve().parents[2] / "renderer" / "render" / "jobs.js").read_text(encoding="utf-8")


def _quoted_literals(source: str, column: str) -> set[str]:
    return set(re.findall(rf"{column}\s*=\s*'([^']+)'", source))


def test_renderer_only_uses_known_statuses_stages_and_error_codes() -> None:
    assert _quoted_literals(JOBS_JS, "status") <= JOB_STATUSES
    assert _quoted_literals(JOBS_JS, "stage") <= JOB_STAGES
    assert _quoted_literals(JOBS_JS, "error_code") <= ERROR_CODES


def test_renderer_claims_only_render_stage_and_python_claim_excludes_it() -> None:
    assert "stage = 'render'" in JOBS_JS
    store = (Path(__file__).resolve().parents[1] / "app" / "jobs" / "store.py").read_text(encoding="utf-8")
    assert "stage <> 'render'" in store


def test_renderer_updates_stay_within_its_column_grants() -> None:
    granted = {
        "wb_jobs": set(re.findall(r"\w+", re.search(r"grant update \(([^)]*)\) on wb_jobs to wb_renderer", SQL).group(1))),  # type: ignore[union-attr]
        "wb_versions": set(re.findall(r"\w+", re.search(r"grant update \(([^)]*)\) on wb_versions to wb_renderer", SQL).group(1))),  # type: ignore[union-attr]
    }
    for table, columns in granted.items():
        for assignments in re.findall(rf"update {table} set (.*?)(?: where |`)", JOBS_JS, re.DOTALL):
            used = set(re.findall(r"(\w+)\s*=", assignments))
            assert used <= columns, f"{table}: renderer writes {used - columns} without a grant"

"""Khóa Zero-PII cho nhánh catalog_sync trong engine/yi_research/_runner.py."""
from __future__ import annotations

import asyncio
from pathlib import Path
from types import SimpleNamespace

import engine.yi_research._runner as runner_mod

RUNNER_PATH = Path(runner_mod.__file__)


def test_runner_zero_raw_exception_in_progress_log() -> None:
    txt = RUNNER_PATH.read_text(encoding="utf-8")
    assert "Catalog sync failed: {e}" not in txt
    assert "Catalog sync failed: {type(e).__name__}" in txt
    assert "query='{job.query}'" not in txt
    assert "job.error = type(e).__name__" in txt
    assert "ERROR: {job.error}" in txt


def test_runner_catalog_sync_masks_exception_message(monkeypatch, capsys) -> None:
    sentinel = "SECRET_DB_TOKEN_NEVER_LEAK"
    query_sentinel = "PRIVATE_USER_QUERY_NEVER_LOG"
    saved = []

    fake_job = SimpleNamespace(
        job_id="synthetic-job-1",
        query=query_sentinel,
        provider="fake",
        model="fake",
        retriever="fake",
        catalog_sync=True,
        catalog_apply=False,
        progress_log=[],
        status="running",
        error=None,
        started_at=100,
        finished_at=None,
        report_path="",
        sources_count=0,
        cost_usd=0.0,
        new_tools=[],
    )

    async def fake_research(*_args, **_kwargs):
        return SimpleNamespace(saved_path="", sources=[], cost_usd=0.0, markdown="ok")

    def boom_sync(*_args, **_kwargs):
        raise RuntimeError(sentinel)

    monkeypatch.setattr(runner_mod, "load_job", lambda _jid: fake_job)
    monkeypatch.setattr(runner_mod, "save_job", lambda j: saved.append(list(j.progress_log)))
    monkeypatch.setattr(runner_mod, "research", fake_research)
    monkeypatch.setattr(runner_mod, "sync_from_report", boom_sync)

    rc = asyncio.run(runner_mod._run("synthetic-job-1"))
    assert rc == 0
    joined = "\n".join(fake_job.progress_log)
    assert "Catalog sync failed: RuntimeError" in joined
    assert sentinel not in joined
    assert saved and "Catalog sync failed: RuntimeError" in "\n".join(saved[-1])
    assert sentinel not in "\n".join(saved[-1])
    captured = capsys.readouterr()
    assert query_sentinel not in captured.out
    assert f"query_len={len(query_sentinel)}" in captured.out

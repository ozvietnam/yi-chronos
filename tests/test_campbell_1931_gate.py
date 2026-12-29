# -*- coding: utf-8 -*-
"""Kiểm thử cổng khóa ngày bản quyền Florence Campbell — Your Days Are Numbered (1931)."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from scripts.check_campbell_1931_gate import evaluate_campbell_gate

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "check_campbell_1931_gate.py"


def _run_cli(root: Path, as_of: str) -> tuple[int, dict]:
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(root), "--as-of", as_of, "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    return proc.returncode, json.loads(proc.stdout)


def test_real_repo_passes_before_and_after_unlock_date():
    before = evaluate_campbell_gate(REPO_ROOT, as_of="2026-12-31T23:59:59Z")
    assert before["status"] == "locked_clean"
    assert before["locked"] is True
    assert before["unlocked"] is False
    assert before["violations"] == []
    assert before["scanned_files"] > 0

    after = evaluate_campbell_gate(REPO_ROOT, as_of="2027-01-01T00:00:00Z")
    assert after["status"] == "allowed"
    assert after["locked"] is False
    assert after["unlocked"] is True
    assert after["violations"] == []


def test_published_pdf_blocked_in_2026_and_allowed_in_2027(tmp_path: Path):
    pub = tmp_path / "data" / "published"
    pub.mkdir(parents=True)
    (pub / "campbell-your-days-are-numbered-v1.pdf").write_bytes(b"%PDF-1.4\nfake")

    rc_before, res_before = _run_cli(tmp_path, "2026-12-31")
    assert rc_before == 1
    assert res_before["status"] == "blocked"
    assert res_before["violations"][0]["code"] == "published_binary_before_unlock"

    rc_after, res_after = _run_cli(tmp_path, "2027-01-01")
    assert rc_after == 0
    assert res_after["status"] == "allowed"
    assert res_after["unlocked"] is True
    assert res_after["violations"] == []


def test_published_text_requires_public_domain_after_marker_before_2027(tmp_path: Path):
    pub = tmp_path / "data" / "published"
    pub.mkdir(parents=True)
    target = pub / "campbell-summary.md"
    target.write_text("# Your Days Are Numbered\nExcerpt here.", encoding="utf-8")

    blocked = evaluate_campbell_gate(tmp_path, as_of="2026-12-31")
    assert blocked["status"] == "blocked"
    assert blocked["violations"][0]["code"] == "published_unmarked_campbell"

    target.write_text(
        'public_domain_after: "2027-01-01"\n# Method stub only.\n',
        encoding="utf-8",
    )
    clean = evaluate_campbell_gate(tmp_path, as_of="2026-12-31")
    assert clean["status"] == "locked_clean"
    assert clean["violations"] == []


def test_restored_pages_and_verbatim_content_blocked_before_2027(tmp_path: Path):
    pages = tmp_path / "data" / "restored_books" / "campbell-your-days-are-numbered" / "pages"
    pages.mkdir(parents=True)
    (pages / "p0001.md").write_text("Page 1 scan", encoding="utf-8")
    (pages.parent / "content.md").write_text("Chapter 1\n" + "x" * 100, encoding="utf-8")

    before = evaluate_campbell_gate(tmp_path, as_of="2026-12-31T23:59:59Z")
    codes = {v["code"] for v in before["violations"]}
    assert before["status"] == "blocked"
    assert {"restored_pages_before_unlock", "restored_verbatim_before_unlock"} <= codes

    after = evaluate_campbell_gate(tmp_path, as_of="2027-01-01T00:00:00Z")
    assert after["status"] == "allowed"
    assert after["violations"] == []


def test_json_public_domain_and_excerpt_blocked_but_warning_note_allowed(tmp_path: Path):
    corpus = tmp_path / "docs" / "nghien-cuu" / "du-lieu-thi-diem"
    corpus.mkdir(parents=True)
    doc = {
        "entries": [
            {
                "id": "safe-warning",
                "licenseSpdx": "PUBLIC-DOMAIN",
                "vietGiaiNghia": {
                    "falseFriendVi": "Tuyệt đối không dùng Campbell 1931 trước 2027-01-01."
                },
            },
            {
                "id": "bad-campbell",
                "provenance": "campbell-your-days-are-numbered",
                "licenseSpdx": "PUBLIC-DOMAIN",
                "excerpt": "Verbatim line from 1931.",
            },
            {
                "id": "marked-campbell-meta",
                "bookId": "campbell-your-days-are-numbered",
                "zone": "ZONE_B_MODERN_COPYRIGHTED",
                "allowPaidProductQuote": False,
                "public_domain_after": "2027-01-01",
            },
        ]
    }
    (corpus / "yi-corpus-w99-lexicon-4-cot.json").write_text(
        json.dumps(doc, ensure_ascii=False), encoding="utf-8"
    )

    before = evaluate_campbell_gate(tmp_path, as_of="2026-12-31")
    assert before["status"] == "blocked"
    codes = {v["code"] for v in before["violations"]}
    assert codes == {"json_premature_public_domain", "json_verbatim_before_unlock"}
    assert all("bad-campbell" not in v["detail"] or "entries[1]" in v["detail"] for v in before["violations"])
    assert all("entries[0]" not in v["detail"] and "entries[2]" not in v["detail"] for v in before["violations"])

    after = evaluate_campbell_gate(tmp_path, as_of="2027-01-01")
    assert after["status"] == "allowed"
    assert after["violations"] == []


def test_public_domain_after_cannot_bypass_opening_or_verbatim_before_2027(tmp_path: Path):
    # 1) excerpt + ZONE_A kèm public_domain_after vẫn bị chặn trước 2027
    corpus = tmp_path / "docs" / "nghien-cuu" / "du-lieu-thi-diem" / "sub"
    corpus.mkdir(parents=True)
    (corpus / "campbell-bypass.json").write_text(
        json.dumps(
            {
                "bookId": "campbell-your-days-are-numbered",
                "public_domain_after": "2027-01-01",
                "zone": "ZONE_A_PUBLIC_DOMAIN",
                "allowPaidProductQuote": "true",
                "allowNotebookLmIngest": "yes",
                "public_domain": "true",
                "excerpt": "Verbatim quote sneaking past marker.",
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    # 2) published/campbell-full-book.md có Chapter 1 + >11KB kèm public_domain_after vẫn bị chặn
    pub = tmp_path / "data" / "published"
    pub.mkdir(parents=True)
    (pub / "campbell-full-book.md").write_text(
        'public_domain_after: "2027-01-01"\n# Chapter 1\n' + ("word " * 2500),
        encoding="utf-8",
    )

    # 3) published/campbell-book.json có fullText kèm public_domain_after vẫn bị chặn
    (pub / "campbell-book.json").write_text(
        json.dumps(
            {
                "title": "Your Days Are Numbered",
                "public_domain_after": "2027-01-01",
                "fullText": "Full copyrighted text of Campbell 1931.",
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    rc_before, res_before = _run_cli(tmp_path, "2026-12-31T23:59:59Z")
    assert rc_before == 1
    assert res_before["status"] == "blocked"
    hit_paths = {v["path"] for v in res_before["violations"]}
    hit_codes = {v["code"] for v in res_before["violations"]}
    assert "docs/nghien-cuu/du-lieu-thi-diem/sub/campbell-bypass.json" in hit_paths
    assert "data/published/campbell-full-book.md" in hit_paths
    assert "data/published/campbell-book.json" in hit_paths
    assert {"json_premature_public_domain", "json_verbatim_before_unlock", "published_verbatim_before_unlock"} <= hit_codes

    rc_after, res_after = _run_cli(tmp_path, "2027-01-01T00:00:00Z")
    assert rc_after == 0
    assert res_after["status"] == "allowed"
    assert res_after["violations"] == []


def test_corrupt_manifest_and_nested_json_fail_closed_before_2027(tmp_path: Path):
    campbell_dir = tmp_path / "data" / "restored_books" / "campbell-your-days-are-numbered"
    campbell_dir.mkdir(parents=True)
    (campbell_dir / "manifest.json").write_text("{broken-json", encoding="utf-8")
    (campbell_dir / "extra.json").write_text(
        json.dumps({"note": "Florence Campbell", "quote": "Copied line."}, ensure_ascii=False),
        encoding="utf-8",
    )

    before = evaluate_campbell_gate(tmp_path, as_of="2026-12-31")
    assert before["status"] == "blocked"
    codes_by_path = {(v["path"], v["code"]) for v in before["violations"]}
    assert ("data/restored_books/campbell-your-days-are-numbered/manifest.json", "json_unreadable_or_invalid") in codes_by_path
    assert ("data/restored_books/campbell-your-days-are-numbered/extra.json", "json_verbatim_before_unlock") in codes_by_path

    after = evaluate_campbell_gate(tmp_path, as_of="2027-01-01")
    assert after["status"] == "allowed"
    assert after["violations"] == []


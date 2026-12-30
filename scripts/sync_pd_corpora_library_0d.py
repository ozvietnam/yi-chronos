#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Đồng bộ các sách cổ `PUBLIC-DOMAIN` đã phục chế (`data/restored_books/`) vào kho `corpora` (`0đ`).

Giải quyết điểm nghẽn thống kê `319/17.790` (chỉ đếm bảng PDF scan nội bộ trong SQLite mà bỏ sót
các đầu sách `PUBLIC-DOMAIN` đã phục chế sạch):
- Chỉ nạp & đánh dấu `status='translated'` đối với sách có `public_domain=True` và
  `source_license_spdx == 'PUBLIC-DOMAIN'`.
- Tuyệt đối KHÔNG chạm vào các đầu sách `internal_only` có bản quyền hoặc *Campbell 1931*.
- Hỗ trợ `--dry-run` (mặc định) và `--apply`.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from engine.yi_library.unified_catalog import resolve_subject
from engine.yi_lexicon import store

_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)
_PAGE_MARKER_RE = re.compile(r"<!--\s*page\s+\d+\s*-->")


def collect_pd_restored_books(restored_root: Path | None = None) -> list[dict[str, Any]]:
    """Thu thập toàn bộ đầu sách `PUBLIC-DOMAIN` hợp lệ trong `embedded_data/restored_books/` hoặc `data/restored_books/`."""
    if restored_root is not None:
        root = restored_root
    else:
        embedded = PROJECT_ROOT / "embedded_data" / "restored_books"
        data_dir = PROJECT_ROOT / "data" / "restored_books"
        if embedded.exists() and (any(embedded.glob("*/manifest.json")) or any(embedded.glob("*/content.md"))):
            root = embedded
        else:
            root = data_dir
    if not root.exists():
        return []
    out: list[dict[str, Any]] = []
    for d in sorted(root.iterdir()):
        if not d.is_dir():
            continue
        if _CAMPBELL_RE.search(d.name):
            continue
        content_path = d / "content.md"
        manifest_path = d / "manifest.json"
        if not (content_path.is_file() and manifest_path.is_file()):
            continue
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if manifest.get("public_domain") is not True:
            continue
        if str(manifest.get("source_license_spdx") or "").strip().upper() != "PUBLIC-DOMAIN":
            continue
        content = content_path.read_text(encoding="utf-8")
        pages_raw = manifest.get("pages") or manifest.get("total_pages")
        if isinstance(pages_raw, int) and not isinstance(pages_raw, bool) and pages_raw > 0:
            pages = pages_raw
        else:
            markers = len(_PAGE_MARKER_RE.findall(content))
            pages = markers if markers > 0 else max(1, len(content) // 2500)
        subj = resolve_subject(d.name)
        out.append({
            "book_id": d.name,
            "title": str(manifest.get("title_vi") or d.name),
            "author": str(manifest.get("author") or "Cổ tịch PUBLIC-DOMAIN"),
            "subject_id": subj["subject_id"],
            "school": (subj.get("school_tags") or ["common"])[0],
            "pages": pages,
            "chars": len(content),
            "extractor": str(manifest.get("extractor") or "lop_chu"),
            "restored_dir": str(d),
            "manifest_path": str(manifest_path),
            "source_license_spdx": "PUBLIC-DOMAIN",
        })
    return out


def sync_pd_books_to_corpora(
    *,
    restored_root: Path | None = None,
    dry_run: bool = True,
) -> dict[str, Any]:
    """Đồng bộ danh mục `PUBLIC-DOMAIN` vào SQLite `corpora` mà không đụng sách `internal_only`."""
    pd_books = collect_pd_restored_books(restored_root=restored_root)
    synced: list[dict[str, Any]] = []
    if not dry_run:
        store.bootstrap_db()
        for b in pd_books:
            existing = store.get_corpus(name=b["title"])
            if not existing:
                existing = store.add_corpus(
                    name=b["title"],
                    author=b["author"],
                    school=b["school"],
                    language="vi",
                    file_path=b["restored_dir"],
                    notes=f"Auto-synced PUBLIC-DOMAIN book ({b['book_id']})",
                    status="translated",
                    tier="S",
                    tier_decided_by="manifest",
                    pages_total=b["pages"],
                    schools_tags=[b["school"]],
                )
            updated = store.update_corpus(
                int(existing.corpus_id),
                status="translated",
                pages_total=b["pages"],
                pages_ingested=b["pages"],
                restored_status="done",
                restored_pages=b["pages"],
                restored_path=b["restored_dir"],
                restored_manifest=b["manifest_path"],
                copyright_status="public_domain",
                allow_download=1,
                restore_method="text_layer",
                text_layer_chars_per_page=round(b["chars"] / max(b["pages"], 1), 1),
                bump_last_ingest=True,
                bump_restored_at=True,
            )
            synced.append({"book_id": b["book_id"], "corpus_id": updated.corpus_id if updated else None, "pages": b["pages"]})

    return {
        "dry_run": dry_run,
        "pd_books_count": len(pd_books),
        "pd_pages_total": sum(b["pages"] for b in pd_books),
        "pd_chars_total": sum(b["chars"] for b in pd_books),
        "synced_count": len(synced),
        "books": [{"book_id": b["book_id"], "subject_id": b["subject_id"], "pages": b["pages"], "chars": b["chars"]} for b in pd_books],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Đồng bộ kho sách PUBLIC-DOMAIN đã phục chế vào SQLite corpora.")
    ap.add_argument("--apply", action="store_true", help="Ghi trực tiếp vào lexicon.sqlite3 (mặc định dry-run).")
    args = ap.parse_args()
    report = sync_pd_books_to_corpora(dry_run=not args.apply)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

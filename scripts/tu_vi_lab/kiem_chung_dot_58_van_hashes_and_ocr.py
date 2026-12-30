#!/usr/bin/env python3
"""Đợt 58 — Kiểm toán dấu vân (`van`) trên `nhan_cau_sach.json` & `y_mo_cua.json` + quét lỗi OCR `"cung Phụ Thê"`.

Chỉ đọc `wiki.sqlite3` qua chế độ `?mode=ro` (truyền qua `YI_WIKI_DB` hoặc mặc định `data/yi_wiki/wiki.sqlite3`).
Không chứa đường dẫn máy cá nhân, không dữ liệu đời tư, không mô hình ngôn ngữ.
"""
from __future__ import annotations

import json
import os
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tinh_hoa.loi_de import van_tay
from engine.tu_vi.cross_school import sua_chu_in_sai

OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-58-van-hash-ocr.json"


def _audit_van_table(conn: sqlite3.Connection, rel_path: str, runtime_contract: str) -> dict:
    raw = json.loads((ROOT / rel_path).read_text(encoding="utf-8"))
    yd: dict[str, dict] = raw["y"]
    ids = [int(k) for k in yd]
    found: dict[str, tuple[str, int | None, str, int | None]] = {}
    for i in range(0, len(ids), 500):
        chunk = ids[i : i + 500]
        q = ",".join("?" for _ in chunk)
        sql = (
            "SELECT a.atom_id, a.source_quote, a.founder_verified, c.book_corpus_id, c.page_start "
            "FROM atomic_questions a JOIN chunks_v2 c ON c.chunk_id = a.chunk_id "
            f"WHERE a.atom_id IN ({q})"
        )
        for aid, sq, fv, book, pg in conn.execute(sql, chunk):
            found[str(aid)] = (sq or "", fv, book, pg)

    missing = sorted(int(k) for k in yd if k not in found)
    raw_drifts = []
    post_drifts = []
    fv_counts: Counter[str] = Counter()
    fv_neg1_books: Counter[str] = Counter()
    fv_zero_books: Counter[str] = Counter()
    ve_counts: Counter[str] = Counter()

    for k, rec in sorted(yd.items(), key=lambda kv: int(kv[0])):
        if "ve" in rec:
            ve_counts[str(rec["ve"])] += 1
        if k not in found:
            continue
        sq, fv, book, pg = found[k]
        fv_key = "null" if fv is None else str(fv)
        fv_counts[fv_key] += 1
        if fv == -1:
            fv_neg1_books[book] += 1
        elif fv == 0:
            fv_zero_books[book] += 1
        stored = rec.get("van")
        live_van = van_tay(sq)
        fixed_sq = sua_chu_in_sai({
            "atom_id": int(k),
            "book_corpus_id": book,
            "source_quote": sq,
        })["source_quote"]
        fixed_van = van_tay(fixed_sq)
        if live_van != stored:
            raw_drifts.append({
                "atom_id": int(k),
                "book": book,
                "page": pg,
                "founder_verified": fv,
                "ve": rec.get("ve"),
                "stored_van": stored,
                "raw_live_van": live_van,
                "post_sua_chu_in_sai_van": fixed_van,
                "matches_after_sua_chu_in_sai": (fixed_van == stored),
                "has_nhan_cung": ("nhân cung" in sq.lower()),
            })
        if fixed_van != stored:
            post_drifts.append({
                "atom_id": int(k),
                "book": book,
                "page": pg,
                "founder_verified": fv,
                "ve": rec.get("ve"),
                "stored_van": stored,
                "raw_live_van": live_van,
                "post_sua_chu_in_sai_van": fixed_van,
                "matches_raw": (live_van == stored),
            })

    runtime_mismatch_count = len(post_drifts) if runtime_contract == "post_sua_chu_in_sai" else len(raw_drifts)
    return {
        "file": rel_path,
        "runtime_contract": runtime_contract,
        "total_rows": len(yd),
        "found_in_wiki": len(found),
        "missing_ids": missing,
        "ve_counts": dict(ve_counts.most_common()) if ve_counts else None,
        "founder_verified_counts": dict(sorted(fv_counts.items())),
        "fv_neg1_by_book": dict(fv_neg1_books.most_common()),
        "fv_zero_by_book": dict(fv_zero_books.most_common()),
        "raw_van_mismatch_count": len(raw_drifts),
        "post_sua_chu_in_sai_mismatch_count": len(post_drifts),
        "runtime_van_mismatch_count": runtime_mismatch_count,
        "van_mismatches": raw_drifts,
        "post_sua_chu_in_sai_mismatches": post_drifts,
    }


def _scan_phu_the_ocr() -> dict:
    pat = re.compile(r"cung\s+phụ\s+thê", re.I)
    rb = ROOT / "data" / "restored_books"
    hits = []
    total_occ = 0
    page_occ = 0
    content_occ = 0
    for fp in sorted(rb.rglob("*.md")):
        rel = fp.relative_to(ROOT).as_posix()
        txt = fp.read_text(encoding="utf-8", errors="replace")
        for lineno, line in enumerate(txt.splitlines(), 1):
            found = pat.findall(line)
            if found:
                n = len(found)
                total_occ += n
                if "/pages/" in rel:
                    page_occ += n
                elif rel.endswith("/content.md"):
                    content_occ += n
                hits.append({
                    "path": rel,
                    "line": lineno,
                    "occurrences": n,
                })
    page_hits = [h for h in hits if "/pages/" in h["path"]]
    content_hits = [h for h in hits if h["path"].endswith("/content.md")]
    return {
        "pattern": r"cung\s+phụ\s+thê (re.I)",
        "total_line_hits": len(hits),
        "total_occurrences": total_occ,
        "page_file_line_hits": len(page_hits),
        "page_file_occurrences": page_occ,
        "content_file_line_hits": len(content_hits),
        "content_file_occurrences": content_occ,
        "files": sorted({h["path"] for h in hits}),
        "hits": hits,
    }


def main() -> int:
    wdb_env = os.environ.get("YI_WIKI_DB")
    wdb = Path(wdb_env) if wdb_env else (ROOT / "data" / "yi_wiki" / "wiki.sqlite3")
    van_tables: dict[str, dict] = {}
    if wdb.exists():
        conn = sqlite3.connect(f"file:{wdb}?mode=ro", uri=True)
        try:
            for rel, contract in (
                ("data/tu_vi/nhan_cau_sach.json", "post_sua_chu_in_sai"),
                ("data/tu_vi/y_mo_cua.json", "raw"),
            ):
                van_tables[rel] = _audit_van_table(conn, rel, contract)
        finally:
            conn.close()
    else:
        print(f"SKIP wiki.sqlite3 check (not found: {wdb}); preserving existing van_tables", file=sys.stderr)
        if OUT_JSON.exists():
            prev = json.loads(OUT_JSON.read_text(encoding="utf-8"))
            van_tables = prev.get("van_tables", {})

    report = {
        "dot": 58,
        "van_tables": van_tables,
        "ocr_cung_phu_the": _scan_phu_the_ocr(),
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for rel, info in van_tables.items():
        print(
            f"{rel} [{info['runtime_contract']}]: {info['found_in_wiki']}/{info['total_rows']} "
            f"| raw_mismatch={info['raw_van_mismatch_count']} "
            f"| post_mismatch={info['post_sua_chu_in_sai_mismatch_count']} "
            f"| runtime_mismatch={info['runtime_van_mismatch_count']} "
            f"| fv={info['founder_verified_counts']}"
        )
    ocr = report["ocr_cung_phu_the"]
    print(f"OCR cung Phụ Thê (re.I): {ocr['total_line_hits']} lines ({ocr['total_occurrences']} occ) across {len(ocr['files'])} files: {ocr['files']}")
    try:
        disp = OUT_JSON.relative_to(ROOT)
    except ValueError:
        disp = OUT_JSON
    print(f"Wrote {disp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

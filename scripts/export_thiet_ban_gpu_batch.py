#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Xuất lô JSONL 0-PII cho các câu Thiết Bản Thần Số chưa dịch để giao trạm GPU 0đ.

Chỉ đọc SQLite (`?mode=ro`), không gọi mạng, không gọi LLM, không ghi dữ liệu người dùng.
Đồng thời kiểm tra định dạng cột mốc tuổi (`age_marks_raw`) để đánh dấu các dòng bất thường
trước khi đưa vào dây chuyền dịch.

Ví dụ:
    python3 scripts/export_thiet_ban_gpu_batch.py \
        --db data/yi_wiki/wiki.sqlite3 \
        --out /tmp/thiet_ban_gpu_batch.jsonl \
        --report /tmp/thiet_ban_gpu_report.json
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
from pathlib import Path
from typing import Any
from urllib.parse import quote

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB_PATH = PROJECT_ROOT / "data" / "yi_wiki" / "wiki.sqlite3"
CORPUS = "thiet-ban-than-so"

_AGE_NUM_RE = re.compile(r"\d+")
_SUSPICIOUS_MARK_RE = re.compile(r"[^\d,，、\s\-–—~/;；:.()（）歲岁虛虚實实上下半初十廿卅元百]")
_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)


def audit_age_marks(raw: Any) -> dict[str, Any]:
    """Kiểm nhanh định dạng cột mốc tuổi (`age_marks_raw`) của một điều văn Thiết Bản."""
    text = str(raw or "").strip()
    if not text:
        return {"status": "empty", "ages": [], "issues": []}
    nums = [int(x) for x in _AGE_NUM_RE.findall(text)]
    issues: list[str] = []
    if _SUSPICIOUS_MARK_RE.search(text):
        issues.append("ky_tu_la_trong_moc_tuoi")
    out_of_range = [n for n in nums if n < 1 or n > 120]
    if out_of_range:
        issues.append("tuoi_ngoai_dai_1_120")
    if len(nums) >= 2 and nums != sorted(nums):
        issues.append("thu_tu_tuoi_khong_tang")
    return {
        "status": "anomaly" if issues else "ok",
        "ages": nums,
        "issues": issues,
    }


def export_batch(
    db_path: Path,
    *,
    out_jsonl: Path | None = None,
    report_json: Path | None = None,
    limit: int | None = None,
    corpus: str = CORPUS,
) -> dict[str, Any]:
    """Xuất các câu Thiết Bản chưa dịch (`vi` rỗng) ra JSONL 0-PII và trả báo cáo kiểm tra."""
    target_db = Path(db_path)
    if not target_db.is_file():
        raise FileNotFoundError(f"Không tìm thấy tệp SQLite: {target_db}")

    uri = f"file:{quote(str(target_db.resolve()), safe='/')}?mode=ro"
    conn = sqlite3.connect(uri, uri=True, timeout=5.0)
    conn.row_factory = sqlite3.Row
    try:
        total_rows = int(
            conn.execute(
                "SELECT COUNT(*) FROM tabular_verses WHERE book_corpus_id = ?",
                (corpus,),
            ).fetchone()[0]
        )
        translated_rows = int(
            conn.execute(
                "SELECT COUNT(*) FROM tabular_verses WHERE book_corpus_id = ? AND vi IS NOT NULL AND TRIM(vi) != ''",
                (corpus,),
            ).fetchone()[0]
        )
        sql = (
            "SELECT verse_id, seq_no, volume, page_pdf, zh, age_marks_raw, seq_confidence "
            "FROM tabular_verses "
            "WHERE book_corpus_id = ? AND (vi IS NULL OR TRIM(vi) = '') "
            "AND zh IS NOT NULL AND TRIM(zh) != '' "
            "ORDER BY seq_no, verse_id"
        )
        params: list[Any] = [corpus]
        if limit is not None and limit > 0:
            sql += " LIMIT ?"
            params.append(int(limit))
        rows = conn.execute(sql, params).fetchall()
    finally:
        conn.close()

    records: list[dict[str, Any]] = []
    age_stats = {"ok": 0, "empty": 0, "anomaly": 0}
    issue_counts: dict[str, int] = {}
    anomalies_sample: list[dict[str, Any]] = []

    for r in rows:
        zh = str(r["zh"] or "").strip()
        if any(
            _CAMPBELL_RE.search(str(val or ""))
            for val in (corpus, r["volume"], r["age_marks_raw"], zh)
        ):
            continue
        age_check = audit_age_marks(r["age_marks_raw"])
        age_stats[age_check["status"]] += 1
        for iss in age_check["issues"]:
            issue_counts[iss] = issue_counts.get(iss, 0) + 1
        if age_check["status"] == "anomaly" and len(anomalies_sample) < 30:
            anomalies_sample.append(
                {
                    "seq_no": r["seq_no"],
                    "volume": r["volume"],
                    "age_marks_raw": str(r["age_marks_raw"] or ""),
                    "issues": age_check["issues"],
                }
            )
        records.append(
            {
                "task": "translate_thiet_ban_vi",
                "policy": "0-PII",
                "source_license_spdx": "PUBLIC-DOMAIN",
                "corpus": corpus,
                "verse_id": r["verse_id"],
                "seq_no": r["seq_no"],
                "volume": str(r["volume"] or ""),
                "page_pdf": r["page_pdf"],
                "seq_confidence": str(r["seq_confidence"] or ""),
                "zh": zh,
                "age_marks_raw": str(r["age_marks_raw"] or ""),
                "age_check": age_check["status"],
                "age_issues": age_check["issues"],
            }
        )

    if out_jsonl is not None:
        out_path = Path(out_jsonl)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with out_path.open("w", encoding="utf-8") as fh:
            for rec in records:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    report = {
        "policy": "0-PII",
        "corpus": corpus,
        "total_rows": total_rows,
        "translated_rows": translated_rows,
        "exported_untranslated_rows": len(records),
        "age_check_counts": age_stats,
        "age_issue_counts": issue_counts,
        "anomalies_sample": anomalies_sample,
        "out_jsonl": str(out_jsonl) if out_jsonl is not None else None,
    }
    if report_json is not None:
        rep_path = Path(report_json)
        rep_path.parent.mkdir(parents=True, exist_ok=True)
        rep_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Xuất lô JSONL 0-PII dịch Thiết Bản cho trạm GPU 0đ")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB_PATH, help="Đường dẫn SQLite wiki.sqlite3")
    parser.add_argument("--out", type=Path, default=None, help="Đường dẫn tệp JSONL đầu ra")
    parser.add_argument("--report", type=Path, default=None, help="Đường dẫn báo cáo JSON kiểm bảng tuổi")
    parser.add_argument("--limit", type=int, default=None, help="Giới hạn số dòng xuất thử")
    parser.add_argument("--dry-run", action="store_true", help="Chỉ đếm và kiểm bảng tuổi, không ghi tệp")
    args = parser.parse_args()

    out_path = None if args.dry_run else args.out
    rep_path = None if args.dry_run else args.report
    report = export_batch(args.db, out_jsonl=out_path, report_json=rep_path, limit=args.limit)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

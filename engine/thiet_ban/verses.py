"""Verses — tra cứu điều văn Thiết Bản từ tabular_verses.

Mọi hàm trả dict/list JSON-serializable. Read-only — không ghi DB.
"""
from __future__ import annotations

import re
import sqlite3
import unicodedata
from pathlib import Path

from .ban_dich import ap_dung_ban_dich, clean_display_zh

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "data" / "yi_wiki" / "wiki.sqlite3"
CORPUS = "thiet-ban-than-so"

VOLUMES = ["子集", "丑集", "寅集", "卯集", "辰集", "巳集",
           "午集", "未集", "申集", "酉集", "戌集", "亥集"]
RE_CJK = re.compile(r"[一-鿿]")


def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(f"{Path(DB_PATH).resolve().as_uri()}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def _fts_literal_query(raw: str) -> str:
    """Normalize NFC then quote each Unicode word token as an FTS5 phrase literal."""
    normalized = unicodedata.normalize("NFC", raw)
    tokens = re.findall(r"\w+", normalized, flags=re.UNICODE)
    return " ".join(f'"{tok}"' for tok in tokens if tok)


def _escape_like(raw: str) -> str:
    return raw.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


# Độ tin của từng điều sau lần đánh lại số theo vị trí in (scripts/sua_dieu_van.py, ADR-0013)
DO_TIN = {
    "vi-tri-2": "đã đối chiếu ảnh sách",
    "vi-tri-1": "chữ in mờ, mới chắc một phần",
    "di-ban": "sách để trống số này, chữ lấy từ bản khác",
    "sach-de-trong": "sách để trống số này",
}


def _row_to_dict(r: sqlite3.Row) -> dict:
    return {
        "seq_no": r["seq_no"],
        "volume": r["volume"],
        "zh": clean_display_zh(r["zh"]),
        "vi": ap_dung_ban_dich(r["seq_no"], r["vi"], corpus=CORPUS, zh=r["zh"]),
        "age_marks": r["age_marks_raw"],
        "confidence": r["seq_confidence"],
        "do_tin": DO_TIN.get(r["seq_confidence"], r["seq_confidence"]),
        "page_pdf": r["page_pdf"],
        "ban_in": "dị bản bổ sung" if r["seq_confidence"] == "di-ban" else "bản chính",
    }


def get_verse(seq_no: int) -> dict | None:
    """Tra 1 điều theo số tuyệt đối (1001..12990)."""
    conn = _conn()
    try:
        r = conn.execute(
            """SELECT * FROM tabular_verses
               WHERE book_corpus_id=? AND seq_no=? ORDER BY verse_id LIMIT 1""",
            (CORPUS, seq_no)).fetchone()
    finally:
        conn.close()
    return _row_to_dict(r) if r else None


def get_range(start: int, end: int, limit: int = 50) -> list[dict]:
    """Tra dải điều [start..end] (giới hạn 50/lần)."""
    end = min(end, start + limit - 1)
    conn = _conn()
    try:
        rows = conn.execute(
            """SELECT * FROM tabular_verses
               WHERE book_corpus_id=? AND seq_no BETWEEN ? AND ?
               ORDER BY seq_no""", (CORPUS, start, end)).fetchall()
    finally:
        conn.close()
    return [_row_to_dict(r) for r in rows]


def search(q: str, limit: int = 20) -> dict:
    """Tìm điều văn: chữ Hán → LIKE trên zh (FTS5 unicode61 không tách CJK);
    tiếng Việt → FTS trên vi (bọc từng từ trong ngoặc kép chống lỗi cú pháp FTS5)."""
    q = unicodedata.normalize("NFC", (q or "").strip())
    if not q:
        return {"query": q, "mode": "empty", "results": []}
    is_cjk = bool(RE_CJK.search(q))
    if not is_cjk:
        safe = _fts_literal_query(q)
        if not safe:
            return {"query": q, "mode": "empty", "results": []}
    conn = _conn()
    try:
        if is_cjk:
            mode = "zh-like"
            rows = conn.execute(
                """SELECT * FROM tabular_verses
                   WHERE book_corpus_id=? AND zh LIKE ? ESCAPE '\\'
                   ORDER BY seq_no LIMIT ?""",
                (CORPUS, f"%{_escape_like(q)}%", limit)).fetchall()
        else:
            mode = "vi-fts"
            rows = conn.execute(
                """SELECT tv.* FROM tabular_verses_fts f
                   JOIN tabular_verses tv ON tv.verse_id = f.rowid
                   WHERE tabular_verses_fts MATCH ? AND tv.book_corpus_id=?
                   ORDER BY rank LIMIT ?""",
                (safe, CORPUS, limit)).fetchall()
    finally:
        conn.close()
    return {"query": q, "mode": mode, "results": [_row_to_dict(r) for r in rows]}


def get_volume(tap: str, offset: int = 0, limit: int = 50) -> dict:
    """Liệt kê điều văn 1 tập (子集..亥集), phân trang."""
    conn = _conn()
    try:
        total = conn.execute(
            "SELECT COUNT(*) FROM tabular_verses WHERE book_corpus_id=? AND volume=?",
            (CORPUS, tap)).fetchone()[0]
        rows = conn.execute(
            """SELECT * FROM tabular_verses WHERE book_corpus_id=? AND volume=?
               ORDER BY seq_no LIMIT ? OFFSET ?""",
            (CORPUS, tap, limit, offset)).fetchall()
    finally:
        conn.close()
    return {"volume": tap, "total": total, "offset": offset,
            "results": [_row_to_dict(r) for r in rows]}


def stats() -> dict:
    conn = _conn()
    try:
        total, with_vi = conn.execute(
            """SELECT COUNT(*), SUM(CASE WHEN vi IS NOT NULL AND vi != '' THEN 1 ELSE 0 END)
               FROM tabular_verses WHERE book_corpus_id=?""", (CORPUS,)).fetchone()
        by_conf = dict(conn.execute(
            """SELECT seq_confidence, COUNT(*) FROM tabular_verses
               WHERE book_corpus_id=? GROUP BY 1""", (CORPUS,)).fetchall())
        by_vol = dict(conn.execute(
            """SELECT COALESCE(volume,'?'), COUNT(*) FROM tabular_verses
               WHERE book_corpus_id=? GROUP BY 1 ORDER BY MIN(seq_no)""",
            (CORPUS,)).fetchall())
        lo, hi = conn.execute(
            "SELECT MIN(seq_no), MAX(seq_no) FROM tabular_verses WHERE book_corpus_id=?",
            (CORPUS,)).fetchone()
    finally:
        conn.close()
    return {"total": total, "with_vi": with_vi, "seq_range": [lo, hi],
            "by_confidence": by_conf, "by_volume": by_vol, "volumes": VOLUMES}

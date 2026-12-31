# -*- coding: utf-8 -*-
"""Tìm kiếm Hán tự Giai đoạn 2 (`cjk_search.py`, 0-LLM, chỉ đọc, fail-closed Campbell 1931).

Tìm xuyên 3 nguồn độc lập:
1. Từ điển 4 cột `PUBLIC-DOMAIN` (`engine.yi_wiki.strata12_research.search_lexicon_4col`).
2. Bảng `passages` trong SQLite `data/yi_wiki/wiki.sqlite3` (nếu có DB trên đĩa).
3. Bảng `tabular_verses` (Thiết Bản Thần Số) trong SQLite `wiki.sqlite3` (nếu có DB trên đĩa).

An toàn:
- SQLite mở chế độ chỉ đọc (`?mode=ro`), 100% truy vấn tham số hóa (`?`).
- Chặn mọi dòng có dấu hiệu *Campbell 1931* (`campbell` / `your-days-are-numbered`) trước `2027-01-01`.
- Nếu tệp SQLite không tồn tại (vd: môi trường CI/test sạch) vẫn trả kết quả từ từ điển 4 cột
  và báo rõ `sources_available`. Hỗ trợ tiêm `db_path` hoặc `monkeypatch` biến `DEFAULT_WIKI_DB_PATH`.
"""
from __future__ import annotations

import re
import sqlite3
import unicodedata
from pathlib import Path
from typing import Any
from urllib.parse import quote

from engine.yi_wiki.strata12_research import search_lexicon_4col

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_WIKI_DB_PATH = PROJECT_ROOT / "data" / "yi_wiki" / "wiki.sqlite3"

MAX_QUERY_LEN = 120
MAX_LIMIT = 50
_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)


def _open_ro_db(db_path: Path) -> sqlite3.Connection | None:
    if not db_path.is_file():
        return None
    uri = f"file:{quote(str(db_path.resolve()), safe='/')}?mode=ro"
    conn = sqlite3.connect(uri, uri=True, timeout=5.0)
    conn.row_factory = sqlite3.Row
    return conn


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def _table_exists(conn: sqlite3.Connection, table_name: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=? LIMIT 1",
        (table_name,),
    ).fetchone()
    return row is not None


def _table_columns(conn: sqlite3.Connection, table_name: str) -> set[str]:
    rows = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
    return {str(r[1]) for r in rows}


def _clean_passage_excerpt(text: Any) -> str:
    from engine.yi_wiki.store import clean_public_passage_text

    return clean_public_passage_text(str(text or "").strip())


def _is_blocked_campbell(*values: Any) -> bool:
    return any(_CAMPBELL_RE.search(str(v or "")) for v in values)


def _search_passages(
    conn: sqlite3.Connection,
    query: str,
    *,
    limit: int,
) -> tuple[bool, list[dict[str, Any]]]:
    if not _table_exists(conn, "passages"):
        return False, []
    cols = _table_columns(conn, "passages")
    text_col = next((c for c in ("raw_text", "content", "text", "zh", "body") if c in cols), None)
    if text_col is None:
        return False, []
    id_col = next((c for c in ("passage_id", "id") if c in cols), "rowid")
    book_col = next((c for c in ("book_corpus_id", "book_id", "corpus_id", "source") if c in cols), None)
    page_col = next((c for c in ("page_start", "page_pdf", "page", "page_no") if c in cols), None)
    vi_col = next((c for c in ("vi", "translation_vi", "text_vi") if c in cols), None)

    select_parts = [f"{id_col} AS ref_id", f"{text_col} AS text_raw"]
    select_parts.append(f"{book_col} AS book_ref" if book_col else "'' AS book_ref")
    select_parts.append(f"{page_col} AS page_ref" if page_col else "NULL AS page_ref")
    select_parts.append(f"{vi_col} AS vi_raw" if vi_col else "'' AS vi_raw")

    like = f"%{_escape_like(query)}%"
    if vi_col and vi_col != text_col:
        sql = (
            f"SELECT {', '.join(select_parts)} FROM passages "
            f"WHERE {text_col} LIKE ? ESCAPE '\\' OR {vi_col} LIKE ? ESCAPE '\\' "
            f"LIMIT ?"
        )
        rows = conn.execute(sql, (like, like, limit * 2)).fetchall()
    else:
        sql = (
            f"SELECT {', '.join(select_parts)} FROM passages "
            f"WHERE {text_col} LIKE ? ESCAPE '\\' "
            f"LIMIT ?"
        )
        rows = conn.execute(sql, (like, limit * 2)).fetchall()

    hits: list[dict[str, Any]] = []
    for r in rows:
        if _is_blocked_campbell(r["book_ref"], r["text_raw"], r["vi_raw"]):
            continue
        snippet = _clean_passage_excerpt(r["text_raw"])
        vi_clean = _clean_passage_excerpt(r["vi_raw"])
        if not snippet and not vi_clean:
            continue
        if len(snippet) > 320:
            snippet = snippet[:317] + "…"
        hits.append(
            {
                "source": "passages",
                "id": r["ref_id"],
                "book_corpus_id": str(r["book_ref"] or ""),
                "page_pdf": r["page_ref"],
                "excerpt_zh": snippet,
                "excerpt_vi": vi_clean[:320],
            }
        )
        if len(hits) >= limit:
            break
    return True, hits


def _search_tabular_verses(
    conn: sqlite3.Connection,
    query: str,
    *,
    limit: int,
) -> tuple[bool, list[dict[str, Any]]]:
    if not _table_exists(conn, "tabular_verses"):
        return False, []
    cols = _table_columns(conn, "tabular_verses")
    if "zh" not in cols:
        return False, []
    has_cjk = bool(_CJK_RE.search(query))
    has_vi = "vi" in cols
    like = f"%{_escape_like(query)}%"

    order_col = "seq_no" if "seq_no" in cols else "rowid"
    corpus_expr = "book_corpus_id" if "book_corpus_id" in cols else "''"
    seq_expr = "seq_no" if "seq_no" in cols else "NULL"
    vol_expr = "volume" if "volume" in cols else "''"
    page_expr = "page_pdf" if "page_pdf" in cols else "NULL"
    vi_expr = "vi" if has_vi else "''"

    if has_cjk or not has_vi:
        sql = (
            f"SELECT {corpus_expr} AS book_ref, {seq_expr} AS seq_no, {vol_expr} AS volume, "
            f"{page_expr} AS page_pdf, zh, {vi_expr} AS vi "
            f"FROM tabular_verses WHERE zh LIKE ? ESCAPE '\\' ORDER BY {order_col} LIMIT ?"
        )
        rows = conn.execute(sql, (like, limit * 2)).fetchall()
    else:
        sql = (
            f"SELECT {corpus_expr} AS book_ref, {seq_expr} AS seq_no, {vol_expr} AS volume, "
            f"{page_expr} AS page_pdf, zh, {vi_expr} AS vi "
            f"FROM tabular_verses WHERE vi LIKE ? ESCAPE '\\' OR zh LIKE ? ESCAPE '\\' ORDER BY {order_col} LIMIT ?"
        )
        rows = conn.execute(sql, (like, like, limit * 2)).fetchall()

    hits: list[dict[str, Any]] = []
    for r in rows:
        if _is_blocked_campbell(r["book_ref"], r["zh"], r["vi"]):
            continue
        hits.append(
            {
                "source": "tabular_verses",
                "book_corpus_id": str(r["book_ref"] or ""),
                "seq_no": r["seq_no"],
                "volume": str(r["volume"] or ""),
                "page_pdf": r["page_pdf"],
                "zh": str(r["zh"] or "").strip(),
                "vi": str(r["vi"] or "").strip(),
            }
        )
        if len(hits) >= limit:
            break
    return True, hits


def search_cjk_unified(
    query: str = "",
    *,
    school: str = "",
    limit: int = 20,
    db_path: Path | None = None,
    include_private_passages: bool = False,
) -> dict[str, Any]:
    """Tìm xuyên từ điển 4 cột PUBLIC-DOMAIN; `passages`/`tabular_verses` chỉ mở khi `include_private_passages=True` (fail-closed)."""
    clean_q = unicodedata.normalize("NFC", str(query or "")[:MAX_QUERY_LEN]).strip()
    clean_school = str(school or "").strip().lower()[:40]
    safe_limit = max(1, min(int(limit), MAX_LIMIT))
    target_db = Path(db_path) if db_path is not None else DEFAULT_WIKI_DB_PATH

    if not clean_q:
        return {
            "query": "",
            "school": clean_school,
            "is_cjk": False,
            "sources_available": {
                "lexicon_4col": True,
                "passages": False,
                "tabular_verses": False,
            },
            "counts": {"lexicon_4col": 0, "passages": 0, "tabular_verses": 0, "total": 0},
            "lexicon_items": [],
            "passages": [],
            "tabular_verses": [],
        }

    lex_res = search_lexicon_4col(query=clean_q, school=clean_school, limit=safe_limit, offset=0)
    lex_items = [
        item
        for item in (lex_res.get("items") or [])
        if not _is_blocked_campbell(
            item.get("han_co"),
            item.get("viet_han_viet"),
            item.get("viet_giai_nghia"),
            item.get("false_friend_vi"),
            item.get("false_friend_zh"),
            item.get("modern_bridge_vi"),
            item.get("source_origin"),
            item.get("han_viet"),
            item.get("nghia_viet"),
            item.get("source_note_vi"),
        )
    ]

    passages_avail = False
    verses_avail = False
    passage_hits: list[dict[str, Any]] = []
    verse_hits: list[dict[str, Any]] = []

    if include_private_passages:
        conn = _open_ro_db(target_db)
        if conn is not None:
            try:
                passages_avail, passage_hits = _search_passages(conn, clean_q, limit=safe_limit)
                verses_avail, verse_hits = _search_tabular_verses(conn, clean_q, limit=safe_limit)
            finally:
                conn.close()

    return {
        "query": clean_q,
        "school": clean_school,
        "is_cjk": bool(_CJK_RE.search(clean_q)),
        "sources_available": {
            "lexicon_4col": True,
            "passages": passages_avail,
            "tabular_verses": verses_avail,
        },
        "counts": {
            "lexicon_4col": len(lex_items),
            "passages": len(passage_hits),
            "tabular_verses": len(verse_hits),
            "total": len(lex_items) + len(passage_hits) + len(verse_hits),
        },
        "lexicon_items": lex_items,
        "passages": passage_hits,
        "tabular_verses": verse_hits,
    }

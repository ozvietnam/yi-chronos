# -*- coding: utf-8 -*-
"""Chỉ mục tra nhanh sách phục chế PUBLIC-DOMAIN (`< 300ms`) theo `(book_id, chapter, page)`.

Phục vụ `BookSourceModal`, `RestoredLibrary` và 12 môn (`decisions/0059` & `decisions/0060`):
- Chỉ nạp sách thật sự thuộc phạm vi công cộng khi `public_only=True` (fail-closed ở tầng dựng
  chỉ mục lẫn tầng truy vấn, tuyệt đối không lưu văn bản mật vào cache công cộng).
- Khớp câu trích hoặc từ khóa đối xứng `NFC == NFD`, giữ nguyên `offset` trên văn bản sạch
  `_strip_html_comments(raw_md)` để bảo toàn tương thích ngược hoàn toàn với `/search`.
- Hỗ trợ tra câu trích xuyên qua dấu nhấn `**đậm**` / `*nghiêng*` / xuống dòng (`locate_book_quote`),
  ánh xạ chính xác về `(book_id, chapter, chapter_index, page, line, offset, snippet)` khớp
  cùng quy tắc chia chương `chiaChuongSach.js` của giao diện.
- Kết hợp SQLite FTS5 (`tokenize="trigram"`, đọc chỉ-đọc RO / RAM) và `books_meta` trên `/tmp`
  theo vân tay thư mục giúp mọi worker mới khởi động tra ngay chỉ với `< 20ms` mà không cần đọc
  lại hàng trăm tệp Markdown từ đĩa.
"""
from __future__ import annotations

import bisect
import hashlib
import json
import logging
import os
import re
import sqlite3
import tempfile
import threading
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable
from urllib.parse import quote

from engine.yi_library.unified_catalog import (
    SUBJECT_SCHOOL_TAGS,
    normalize_book_filter_token,
    resolve_book_search_tags,
)

logger = logging.getLogger(__name__)

_CACHE_SCHEMA_VERSION = "6"
_MAX_SECTION_CHARS = 24_000
_VIRTUAL_PAGE_CHARS = 2_500
_MIN_PERSIST_BOOKS = 50
_MAX_QUERY_CHARS = 500
_MAX_RESULTS_CAP = 50

_CHIA_CHUONG_HEADING_RE = re.compile(
    r"^(?:#{1,2}\s+.+|(?:Chương|Quyển|Phần|Tiết|Mục|Hồi)\s+(?:\d+|[IVXLCDM]+)\b.*|(?:CHƯƠNG|QUYỂN|PHẦN)\s+.+)$"
)
_PAGE_TAG_RE = re.compile(r"<!--\s*page\s+(\d{1,6})\s*-->", re.IGNORECASE)
_SOL_HASH_RE = re.compile(r"^[ \t]*#+[ \t]+", re.MULTILINE)
_INLINE_MD_DROP_RE = re.compile(r"\*\*|__|[*`]")
_WORD_PREFILTER_RE = re.compile(r"[^\W_]{2,}", re.UNICODE)
_SEARCH_TOKEN_CHAR_RE = re.compile(r"[^\W_]", re.UNICODE)
_PLAIN_SPACE_RE = re.compile(r"[ \t\r\n]+")


@dataclass(slots=True)
class _BookLocationMap:
    """Ánh xạ `clean_offset -> (chapter_index, chapter, page, line)` tính lười khi sách khớp."""

    section_starts: list[int]
    section_titles: list[str]
    page_starts: list[int]
    page_nums: list[int]
    has_page_tags: bool
    line_starts: list[int]
    line_nums: list[int]


@dataclass(slots=True)
class _IndexedBook:
    doc_idx: int
    book_id: str
    title: str
    title_orig: str
    author: str
    category: str
    subject_id: str
    subject_label: str
    total_pages: int
    public_domain: bool
    source_license_spdx: str | None
    school_tags: tuple[str, ...] = ()
    upgraded_from_doc_gg: bool = False
    raw_text: str | None = None
    clean_text: str | None = None
    clean_lower: str | None = None
    clean_folded: str | None = None
    clean_folded_map: list[int] | None = None
    plain_norm: str | None = None
    plain_map: list[int] | None = None
    plain_folded: str | None = None
    plain_folded_map: list[int] | None = None
    loc_map: _BookLocationMap | None = None


class _CorpusSearchIndex:
    """Ảnh chụp chỉ mục chữ toàn kho cho một chữ ký thư mục `(root, public_only, sig)`."""

    def __init__(
        self,
        *,
        root: Path,
        sig_hash: str,
        public_only: bool,
        entries: tuple[_IndexedBook, ...],
        fts_db_path: Path | None = None,
        fts_conn: sqlite3.Connection | None = None,
        load_markdown_fn: Callable[[str, bool], str | None] | None = None,
    ) -> None:
        self.root = root
        self.sig_hash = sig_hash
        self.public_only = public_only
        self.entries = entries
        self.by_id: dict[str, _IndexedBook] = {e.book_id: e for e in entries}
        self.fts_db_path = fts_db_path
        self.fts_conn = fts_conn
        self.load_markdown_fn = load_markdown_fn
        self.fts_lock = threading.RLock()
        self.loc_lock = threading.RLock()
        self.fts_ready_event = threading.Event()
        if fts_conn is not None:
            self.fts_ready_event.set()
        self.building_fts = False
        self._closed = False

    def close(self) -> None:
        with self.fts_lock:
            self._closed = True
            if self.fts_conn is not None:
                try:
                    self.fts_conn.close()
                except Exception:
                    pass
                self.fts_conn = None


_INDEX_LOCK = threading.Lock()
_INDEX_CACHE: dict[tuple[str, bool], tuple[tuple[Any, ...], _CorpusSearchIndex]] = {}
_FILL_LOCKS: dict[tuple[str, bool], threading.Lock] = {}


def clear_search_index_cache() -> None:
    """Xóa toàn bộ cache chỉ mục trong bộ nhớ tiến trình (dùng khi test hoặc reload dữ liệu)."""
    with _INDEX_LOCK:
        old_entries = list(_INDEX_CACHE.values())
        _INDEX_CACHE.clear()
    for _, idx in old_entries:
        idx.close()


def _get_index_fill_lock(cache_key: tuple[str, bool]) -> threading.Lock:
    with _INDEX_LOCK:
        lock = _FILL_LOCKS.get(cache_key)
        if lock is None:
            lock = threading.Lock()
            _FILL_LOCKS[cache_key] = lock
        return lock


def strip_html_comments_with_page_events(text: str) -> tuple[str, list[tuple[int, int]]]:
    """Loại bỏ chú thích HTML giống `restored_books._strip_html_comments` và ghi lại mốc `<!-- page N -->`."""
    out: list[str] = []
    page_events: list[tuple[int, int]] = []
    clean_len = 0
    pos = 0
    prev_comment_at_sol = False
    n = len(text)
    while True:
        start = text.find("<!--", pos)
        if start == -1:
            tail = text[pos:]
            out.append(tail)
            break
        seg = text[pos:start]
        if seg:
            out.append(seg)
            clean_len += len(seg)
        at_sol = (
            start == 0
            or text[start - 1] == "\n"
            or (start == pos and prev_comment_at_sol)
        )
        end = text.find("-->", start + 4)
        if end == -1:
            comment = text[start:]
            m = _PAGE_TAG_RE.search(comment)
            if m:
                page_events.append((clean_len, int(m.group(1))))
            break
        comment = text[start : end + 3]
        m = _PAGE_TAG_RE.search(comment)
        if m:
            page_events.append((clean_len, int(m.group(1))))
        pos = end + 3
        if at_sol:
            while pos < n and text[pos] in (" ", "\t"):
                pos += 1
        prev_comment_at_sol = at_sol
    return "".join(out), page_events


def _fast_clean_nfc(raw: str) -> str:
    """Chuẩn hóa nhanh văn bản sách không comments -> NFC cho bước lập chỉ mục."""
    clean = strip_html_comments_with_page_events(raw)[0] if "<!--" in raw else raw
    if not unicodedata.is_normalized("NFC", clean):
        clean = unicodedata.normalize("NFC", clean)
    return clean


def _fold_vi(text: str) -> str:
    """Bỏ dấu tiếng Việt (NFD + `đ/Đ` -> `d`) và hạ chữ thường để tra không dấu đối xứng."""
    if not text:
        return ""
    s = text.replace("đ", "d").replace("Đ", "d")
    if not s.isascii():
        s = unicodedata.normalize("NFD", s)
        s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return s.lower()


def _fold_vi_with_map(text: str) -> tuple[str, list[int] | None]:
    """Bỏ dấu tiếng Việt kèm bảng ánh xạ chỉ số ký tự gốc nếu độ dài sau fold bị thay đổi."""
    folded = _fold_vi(text)
    if len(folded) == len(text):
        return folded, None
    out_chars: list[str] = []
    out_map: list[int] = []
    for idx_ch, ch in enumerate(text):
        for sub in _fold_vi(ch):
            out_chars.append(sub)
            out_map.append(idx_ch)
    return "".join(out_chars), out_map


def _get_clean_folded_and_map(idx: _CorpusSearchIndex, entry: _IndexedBook) -> tuple[str, list[int] | None]:
    """Tính lười bản bỏ dấu tiếng Việt của `clean_text` (giữ nguyên `clean_offset` gốc)."""
    if entry.clean_folded is not None:
        return entry.clean_folded, entry.clean_folded_map
    _, clean_text, _ = _ensure_book_texts(idx, entry)
    with idx.loc_lock:
        if entry.clean_folded is None:
            entry.clean_folded, entry.clean_folded_map = _fold_vi_with_map(clean_text)
        return entry.clean_folded, entry.clean_folded_map


def _collapse_for_plain_index(clean_text: str) -> str:
    """Rút gọn đánh dấu Markdown thành văn bản phẳng nhất quán 1-1 với `_get_plain_norm_and_map`."""
    stripped = _SOL_HASH_RE.sub("", clean_text)
    stripped = _INLINE_MD_DROP_RE.sub("", stripped)
    return _PLAIN_SPACE_RE.sub(" ", stripped).strip()


def _ensure_book_texts(idx: _CorpusSearchIndex, entry: _IndexedBook) -> tuple[str, str, str]:
    """Đọc và chuẩn hóa văn bản sách theo yêu cầu (tính một lần và giữ trên `_IndexedBook`)."""
    if entry.raw_text is not None and entry.clean_text is not None and entry.clean_lower is not None:
        return entry.raw_text, entry.clean_text, entry.clean_lower
    raw: str | None = None
    if entry.upgraded_from_doc_gg and idx.load_markdown_fn is not None:
        raw = idx.load_markdown_fn(entry.book_id, True)
    if raw is None:
        content_path = idx.root / entry.book_id / "content.md"
        raw = content_path.read_text(encoding="utf-8") if content_path.is_file() else ""
    clean = _fast_clean_nfc(raw)
    clean_lower = clean.lower()
    with idx.loc_lock:
        if entry.raw_text is None:
            entry.raw_text = raw
            entry.clean_text = clean
            entry.clean_lower = clean_lower
    return entry.raw_text, entry.clean_text, entry.clean_lower  # type: ignore[return-value]


def _clean_heading_like_webapp(line: str) -> str:
    return re.sub(r"^#{1,3}\s+", "", line).replace("**", "").strip()[:72]


def _split_oversized_sections_like_webapp(title: str, content: str) -> list[tuple[str, str]]:
    """Tách đoạn dài > 24.000 ký tự khớp từng nhánh điều kiện với `chiaChuongSach.js`."""
    if len(content) <= _MAX_SECTION_CHARS:
        return [(title, content)]
    blocks = re.split(r"\n{2,}", content)
    parts: list[str] = []
    buf = ""

    def _flush() -> None:
        nonlocal buf
        t = buf.strip()
        if t:
            parts.append(t)
        buf = ""

    for block in blocks:
        sep = "\n\n" if buf else ""
        if len(buf) + len(sep) + len(block) <= _MAX_SECTION_CHARS:
            buf += sep + block
            continue
        _flush()
        if len(block) <= _MAX_SECTION_CHARS:
            buf = block
            continue
        for line in block.split("\n"):
            lsep = "\n" if buf else ""
            if buf and len(buf) + len(lsep) + len(line) > _MAX_SECTION_CHARS:
                _flush()
            buf += ("\n" if buf else "") + line
    _flush()

    if len(parts) <= 1:
        return [(title, content)]
    total = len(parts)
    return [(f"{title} ({idx + 1}/{total})", p) for idx, p in enumerate(parts)]


def _split_chia_chuong_like_webapp(raw_md: str) -> list[tuple[str, str]]:
    """Tách chương & tiết chuẩn 1-1 với `client/webapp/src/lib/chiaChuongSach.js`."""
    if not raw_md.strip():
        return [("Nội dung", "")]
    raw_sections: list[tuple[str, str]] = []
    cur_title = "Mở đầu"
    cur_lines: list[str] = []
    for line in raw_md.split("\n"):
        trimmed = line.strip()
        if trimmed and _CHIA_CHUONG_HEADING_RE.match(trimmed):
            prev_body = "\n".join(cur_lines).strip()
            if prev_body:
                raw_sections.append((cur_title, prev_body))
            cur_title = _clean_heading_like_webapp(trimmed) or "Mục tiếp"
            cur_lines = [line]
        else:
            cur_lines.append(line)
    tail_body = "\n".join(cur_lines).strip()
    if tail_body:
        raw_sections.append((cur_title, tail_body))
    if not raw_sections:
        return [("Nội dung", raw_md)]

    out: list[tuple[str, str]] = []
    for sec_title, sec_body in raw_sections:
        out.extend(_split_oversized_sections_like_webapp(sec_title, sec_body))
    return out or [("Nội dung", raw_md)]


def _build_location_map(idx: _CorpusSearchIndex, entry: _IndexedBook) -> _BookLocationMap:
    """Tính bảng tra `(chapter_index, chapter, page, line)` theo `clean_text` NFC."""
    raw, clean_text, clean_target = _ensure_book_texts(idx, entry)
    clean_stripped, page_events = strip_html_comments_with_page_events(raw)
    is_already_nfc = len(clean_stripped) == len(clean_text)

    sections = _split_chia_chuong_like_webapp(raw)
    section_starts: list[int] = []
    section_titles: list[str] = []
    cursor = 0
    for sec_title, sec_body in sections:
        sec_clean = _fast_clean_nfc(sec_body).strip()
        probe = sec_clean[:120].lower()
        pos = cursor
        if probe:
            found = clean_target.find(probe, cursor)
            if found == -1 and len(probe) > 40:
                found = clean_target.find(probe[:40], cursor)
            if found != -1:
                pos = found
                cursor = found
        section_starts.append(pos)
        section_titles.append(sec_title)
    if not section_starts:
        section_starts = [0]
        section_titles = ["Nội dung"]

    scale = (len(clean_target) / len(clean_stripped)) if (not is_already_nfc and clean_stripped) else 1.0
    page_starts: list[int] = []
    page_nums: list[int] = []
    for c_off, pno in page_events:
        page_starts.append(int(c_off * scale))
        page_nums.append(pno)

    line_starts: list[int] = [0]
    line_nums: list[int] = [1]
    ln_no = 1
    search_from = 0
    while True:
        nl = clean_text.find("\n", search_from)
        if nl == -1:
            break
        ln_no += 1
        search_from = nl + 1
        line_starts.append(search_from)
        line_nums.append(ln_no)

    return _BookLocationMap(
        section_starts=section_starts,
        section_titles=section_titles,
        page_starts=page_starts,
        page_nums=page_nums,
        has_page_tags=bool(page_events),
        line_starts=line_starts,
        line_nums=line_nums,
    )


def _get_location_map(idx: _CorpusSearchIndex, entry: _IndexedBook) -> _BookLocationMap:
    if entry.loc_map is not None:
        return entry.loc_map
    with idx.loc_lock:
        if entry.loc_map is None:
            entry.loc_map = _build_location_map(idx, entry)
        return entry.loc_map


def _resolve_location_at_offset(
    idx: _CorpusSearchIndex,
    entry: _IndexedBook,
    clean_offset: int,
) -> tuple[int, str, int, int]:
    """Trả về `(chapter_index, chapter, page, line)` tại `clean_offset`."""
    lmap = _get_location_map(idx, entry)
    sec_i = max(0, bisect.bisect_right(lmap.section_starts, clean_offset) - 1)
    chapter_title = lmap.section_titles[sec_i]

    if lmap.has_page_tags and lmap.page_starts:
        p_i = bisect.bisect_right(lmap.page_starts, clean_offset) - 1
        page_no = lmap.page_nums[p_i] if p_i >= 0 else lmap.page_nums[0]
    else:
        page_no = max(1, min(max(1, entry.total_pages), (clean_offset // _VIRTUAL_PAGE_CHARS) + 1))

    l_i = max(0, bisect.bisect_right(lmap.line_starts, clean_offset) - 1)
    line_no = lmap.line_nums[l_i]
    return sec_i, chapter_title, page_no, line_no


def _get_plain_norm_and_map(idx: _CorpusSearchIndex, entry: _IndexedBook) -> tuple[str, list[int]]:
    """Tạo lười văn bản phẳng (gỡ `**`, `__`, `` ` ``, `# `, gộp trắng) kèm mảng map về `clean_offset`."""
    if entry.plain_norm is not None and entry.plain_map is not None:
        return entry.plain_norm, entry.plain_map
    _, _, src = _ensure_book_texts(idx, entry)
    with idx.loc_lock:
        if entry.plain_norm is not None and entry.plain_map is not None:
            return entry.plain_norm, entry.plain_map
        chars: list[str] = []
        cmap: list[int] = []
        n = len(src)
        i = 0
        prev_space = True
        at_line_start = True
        while i < n:
            ch = src[i]
            if at_line_start and ch in ("#", " ", "\t"):
                if ch == "#":
                    j = i
                    while j < n and src[j] == "#":
                        j += 1
                    if j < n and src[j] in (" ", "\t"):
                        i = j + 1
                        continue
            if ch in ("*", "_"):
                if i + 1 < n and src[i + 1] == ch:
                    i += 2
                    continue
                if ch == "*":
                    i += 1
                    continue
            if ch == "`":
                i += 1
                continue
            if ch in (" ", "\t", "\n", "\r"):
                if not prev_space:
                    chars.append(" ")
                    cmap.append(i)
                    prev_space = True
                at_line_start = ch == "\n"
                i += 1
                continue
            chars.append(ch)
            cmap.append(i)
            prev_space = False
            at_line_start = False
            i += 1
        entry.plain_norm = "".join(chars)
        entry.plain_map = cmap
        return entry.plain_norm, entry.plain_map


def _get_plain_folded_and_map(idx: _CorpusSearchIndex, entry: _IndexedBook) -> tuple[str, list[int], list[int] | None]:
    """Tính lười văn bản phẳng đã bỏ dấu tiếng Việt kèm ánh xạ về `plain_norm` / `clean_offset`."""
    p_text, p_map = _get_plain_norm_and_map(idx, entry)
    if entry.plain_folded is not None:
        return entry.plain_folded, p_map, entry.plain_folded_map
    with idx.loc_lock:
        if entry.plain_folded is None:
            entry.plain_folded, entry.plain_folded_map = _fold_vi_with_map(p_text)
        return entry.plain_folded, p_map, entry.plain_folded_map


def _sig_digest(sig: tuple[Any, ...], root: Path, public_only: bool) -> str:
    payload = json.dumps(
        {
            "v": _CACHE_SCHEMA_VERSION,
            "root": str(root.resolve()),
            "public_only": bool(public_only),
            "sig": repr(sig),
        },
        ensure_ascii=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:24]


def _temp_fts_path(sig_hash: str) -> Path:
    return Path(tempfile.gettempdir()) / f"yi_restored_search_v{_CACHE_SCHEMA_VERSION}_{sig_hash}.sqlite3"


def _open_ro_sqlite(db_path: Path) -> sqlite3.Connection | None:
    if not db_path.is_file():
        return None
    try:
        uri = f"file:{quote(str(db_path.resolve()), safe='/')}?mode=ro"
        return sqlite3.connect(uri, uri=True, timeout=2.0, check_same_thread=False)
    except sqlite3.Error:
        return None


def _try_attach_existing_disk_fts(
    db_path: Path,
    sig_hash: str,
    *,
    public_only: bool,
) -> tuple[sqlite3.Connection, tuple[_IndexedBook, ...]] | None:
    """Nạp nhanh metadata + kết nối FTS5 từ đĩa RO mà không cần đọc hàng trăm tệp Markdown."""
    conn = _open_ro_sqlite(db_path)
    if conn is None:
        return None
    try:
        meta = dict(conn.execute("SELECT k, v FROM index_meta").fetchall())
        if (
            meta.get("schema_version") != _CACHE_SCHEMA_VERSION
            or meta.get("sig_hash") != sig_hash
            or meta.get("public_only") != ("1" if public_only else "0")
        ):
            conn.close()
            return None
        rows = conn.execute(
            """
            SELECT doc_idx, book_id, title, title_orig, author, category,
                   subject_id, subject_label, total_pages, public_domain,
                   source_license_spdx, upgraded_from_doc_gg, school_tags
            FROM books_meta
            ORDER BY doc_idx
            """
        ).fetchall()
        expected_count = int(meta.get("book_count", "-1"))
        if len(rows) != expected_count:
            conn.close()
            return None
        entries = tuple(
            _IndexedBook(
                doc_idx=int(r[0]),
                book_id=str(r[1]),
                title=str(r[2]),
                title_orig=str(r[3]),
                author=str(r[4]),
                category=str(r[5]),
                subject_id=str(r[6]),
                subject_label=str(r[7]),
                total_pages=int(r[8]),
                public_domain=bool(r[9]),
                source_license_spdx=str(r[10]) if r[10] is not None else None,
                upgraded_from_doc_gg=bool(r[11]),
                school_tags=tuple(t for t in str(r[12] or "").split("|") if t),
            )
            for r in rows
            if not public_only or bool(r[9])
        )
        return conn, entries
    except Exception:
        try:
            conn.close()
        except Exception:
            pass
        return None


def _build_fts_connection_and_persist(
    idx_obj: _CorpusSearchIndex,
    *,
    db_path: Path | None,
) -> sqlite3.Connection | None:
    """Dựng bảng SQLite FTS5 `content=''` 2 cột (`content`, `content_folded`, `tokenize='trigram'`)."""
    entries = idx_obj.entries
    fts_rows: list[tuple[int, str, str]] = []
    meta_rows: list[tuple[Any, ...]] = []
    for e in entries:
        _, clean_text, _ = _ensure_book_texts(idx_obj, e)
        plain_lower = _collapse_for_plain_index(clean_text).lower()
        fts_rows.append((e.doc_idx, plain_lower, _fold_vi(plain_lower)))
        meta_rows.append(
            (
                e.doc_idx,
                e.book_id,
                e.title,
                e.title_orig,
                e.author,
                e.category,
                e.subject_id,
                e.subject_label,
                e.total_pages,
                1 if e.public_domain else 0,
                e.source_license_spdx,
                1 if e.upgraded_from_doc_gg else 0,
                "|".join(e.school_tags),
            )
        )

    if db_path is not None:
        tmp_path: Path | None = None
        try:
            db_path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(
                dir=db_path.parent,
                prefix=f".{db_path.stem}-",
                suffix=".tmp",
                delete=False,
            ) as tf:
                tmp_path = Path(tf.name)
            wconn = sqlite3.connect(tmp_path)
            try:
                wconn.execute("PRAGMA journal_mode=OFF")
                wconn.execute("PRAGMA synchronous=OFF")
                wconn.execute("PRAGMA temp_store=MEMORY")
                wconn.execute("CREATE TABLE index_meta (k TEXT PRIMARY KEY, v TEXT)")
                wconn.execute(
                    """
                    CREATE TABLE books_meta (
                        doc_idx INTEGER PRIMARY KEY,
                        book_id TEXT NOT NULL,
                        title TEXT NOT NULL,
                        title_orig TEXT NOT NULL,
                        author TEXT NOT NULL,
                        category TEXT NOT NULL,
                        subject_id TEXT NOT NULL,
                        subject_label TEXT NOT NULL,
                        total_pages INTEGER NOT NULL,
                        public_domain INTEGER NOT NULL,
                        source_license_spdx TEXT,
                        upgraded_from_doc_gg INTEGER NOT NULL DEFAULT 0,
                        school_tags TEXT NOT NULL DEFAULT ''
                    )
                    """
                )
                wconn.execute(
                    "CREATE VIRTUAL TABLE books_fts USING fts5(content, content_folded, content='', tokenize='trigram')"
                )
                with wconn:
                    wconn.executemany(
                        "INSERT INTO index_meta (k, v) VALUES (?, ?)",
                        [
                            ("schema_version", _CACHE_SCHEMA_VERSION),
                            ("sig_hash", idx_obj.sig_hash),
                            ("public_only", "1" if idx_obj.public_only else "0"),
                            ("book_count", str(len(entries))),
                        ],
                    )
                    wconn.executemany(
                        "INSERT INTO books_meta VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        meta_rows,
                    )
                    wconn.executemany(
                        "INSERT INTO books_fts (rowid, content, content_folded) VALUES (?, ?, ?)",
                        fts_rows,
                    )
            finally:
                wconn.close()
            os.replace(tmp_path, db_path)
            tmp_path = None
            attached = _try_attach_existing_disk_fts(db_path, idx_obj.sig_hash, public_only=idx_obj.public_only)
            if attached is not None:
                return attached[0]
        except OSError as exc:
            logger.debug("Bỏ qua cache FTS trên đĩa (%s), dùng bộ nhớ RAM", type(exc).__name__)
            if tmp_path is not None:
                try:
                    tmp_path.unlink(missing_ok=True)
                except OSError:
                    pass
        except sqlite3.Error as exc:
            logger.debug("Lỗi dựng FTS trên đĩa (%s), chuyển về RAM", type(exc).__name__)
            if tmp_path is not None:
                try:
                    tmp_path.unlink(missing_ok=True)
                except OSError:
                    pass

    mconn = sqlite3.connect(":memory:", check_same_thread=False)
    mconn.execute("CREATE VIRTUAL TABLE books_fts USING fts5(content, content_folded, content='', tokenize='trigram')")
    with mconn:
        mconn.executemany(
            "INSERT INTO books_fts (rowid, content, content_folded) VALUES (?, ?, ?)",
            fts_rows,
        )
    return mconn


def _entries_from_metadata(root: Path, books_meta: list[dict[str, Any]]) -> tuple[_IndexedBook, ...]:
    entries: list[_IndexedBook] = []
    for book in books_meta:
        bid = str(book["book_id"])
        if not (root / bid / "content.md").is_file():
            continue
        raw_tags = book.get("school_tags")
        if isinstance(raw_tags, (list, tuple)) and raw_tags:
            tags = tuple(dict.fromkeys(str(t) for t in raw_tags if isinstance(t, str) and t))
        else:
            sid = str(book.get("subject_id") or "")
            tags = resolve_book_search_tags(
                bid,
                school_hint=book.get("school") if isinstance(book.get("school"), str) else None,
                subject_info={
                    "subject_id": sid,
                    "school_tags": SUBJECT_SCHOOL_TAGS.get(sid, ()),
                },
            )
        entries.append(
            _IndexedBook(
                doc_idx=len(entries),
                book_id=bid,
                title=str(book.get("title") or bid),
                title_orig=str(book.get("title_orig") or ""),
                author=str(book.get("author") or ""),
                category=str(book.get("category") or "Khác"),
                subject_id=str(book.get("subject_id") or ""),
                subject_label=str(book.get("subject_label") or book.get("category") or "Khác"),
                total_pages=int(book.get("total_pages") or 1),
                public_domain=bool(book.get("public_domain")),
                source_license_spdx=book.get("source_license_spdx"),
                school_tags=tags,
                upgraded_from_doc_gg=bool(book.get("upgraded_from_doc_gg")),
            )
        )
    return tuple(entries)


def _ensure_search_index(
    *,
    root: Path,
    sig: tuple[Any, ...],
    public_only: bool,
    list_books_fn: Callable[[bool], list[dict[str, Any]]],
    load_markdown_fn: Callable[[str, bool], str | None] | None = None,
    sync_fts: bool = False,
) -> _CorpusSearchIndex:
    cache_key = (str(root.resolve()), bool(public_only))
    with _INDEX_LOCK:
        cached = _INDEX_CACHE.get(cache_key)
        if cached is not None and cached[0] == sig:
            idx_cached = cached[1]
            with idx_cached.fts_lock:
                fts_ready = idx_cached.fts_conn is not None
                is_building = idx_cached.building_fts
            if not sync_fts or fts_ready or not idx_cached.entries:
                return idx_cached
            if is_building:
                idx_cached.fts_ready_event.wait(timeout=15.0)
                return idx_cached

    fill_lock = _get_index_fill_lock(cache_key)
    with fill_lock:
        with _INDEX_LOCK:
            cached = _INDEX_CACHE.get(cache_key)
            if cached is not None and cached[0] == sig:
                idx_cached = cached[1]
                with idx_cached.fts_lock:
                    fts_ready = idx_cached.fts_conn is not None
                    is_building = idx_cached.building_fts
                if not sync_fts or fts_ready or not idx_cached.entries:
                    return idx_cached
                if is_building:
                    idx_cached.fts_ready_event.wait(timeout=15.0)
                with idx_cached.fts_lock:
                    if idx_cached.fts_conn is None and idx_cached.entries and not idx_cached._closed:
                        idx_cached.fts_conn = _build_fts_connection_and_persist(
                            idx_cached,
                            db_path=idx_cached.fts_db_path,
                        )
                        idx_cached.fts_ready_event.set()
                return idx_cached

        sig_hash = _sig_digest(sig, root, public_only)
        persist_path = _temp_fts_path(sig_hash)

        # Thử mở thẳng cache SQLite FTS5 RO trên đĩa trước khi quét manifest/file (giảm cold worker -> < 15ms)
        attached = _try_attach_existing_disk_fts(persist_path, sig_hash, public_only=public_only)
        if attached is not None:
            ro_conn, disk_entries = attached
            idx_obj = _CorpusSearchIndex(
                root=root,
                sig_hash=sig_hash,
                public_only=public_only,
                entries=disk_entries,
                fts_db_path=persist_path,
                fts_conn=ro_conn,
                load_markdown_fn=load_markdown_fn,
            )
            with _INDEX_LOCK:
                old = _INDEX_CACHE.get(cache_key)
                _INDEX_CACHE[cache_key] = (sig, idx_obj)
            if old is not None and old[1] is not idx_obj:
                old[1].close()
            return idx_obj

        books_meta = list_books_fn(public_only)
        if public_only:
            books_meta = [b for b in books_meta if b.get("public_domain") is True]
        entries = _entries_from_metadata(root, books_meta)
        db_target = persist_path if len(entries) >= _MIN_PERSIST_BOOKS else None

        idx_obj = _CorpusSearchIndex(
            root=root,
            sig_hash=sig_hash,
            public_only=public_only,
            entries=entries,
            fts_db_path=db_target,
            fts_conn=None,
            load_markdown_fn=load_markdown_fn,
        )

        if entries:
            if sync_fts or len(entries) < _MIN_PERSIST_BOOKS:
                built_conn = _build_fts_connection_and_persist(idx_obj, db_path=db_target)
                with idx_obj.fts_lock:
                    if idx_obj._closed and built_conn is not None:
                        built_conn.close()
                    else:
                        idx_obj.fts_conn = built_conn
                    idx_obj.fts_ready_event.set()
            else:
                idx_obj.building_fts = True

                def _bg_build() -> None:
                    try:
                        conn = _build_fts_connection_and_persist(idx_obj, db_path=db_target)
                        with idx_obj.fts_lock:
                            if not idx_obj._closed and idx_obj.fts_conn is None:
                                idx_obj.fts_conn = conn
                            elif conn is not None:
                                conn.close()
                    finally:
                        idx_obj.building_fts = False
                        idx_obj.fts_ready_event.set()

                threading.Thread(
                    target=_bg_build,
                    daemon=True,
                    name=f"yi-fts-build-{'pd' if public_only else 'all'}",
                ).start()

        with _INDEX_LOCK:
            old = _INDEX_CACHE.get(cache_key)
            _INDEX_CACHE[cache_key] = (sig, idx_obj)
        if old is not None and old[1] is not idx_obj:
            old[1].close()
        return idx_obj


def _entry_matches_filters(
    entry: _IndexedBook,
    *,
    subject_filter: str | None,
    school_filter: str | None,
) -> bool:
    if subject_filter is not None:
        if entry.subject_id != subject_filter and subject_filter not in entry.school_tags:
            return False
    if school_filter is not None:
        if school_filter not in entry.school_tags and entry.subject_id != school_filter:
            return False
    return True


def _query_fts_doc_idxs(
    idx: _CorpusSearchIndex,
    column: str,
    query_for_trigram: str,
) -> set[int] | None:
    """Truy vấn FTS5 trên cột `content` hoặc `content_folded`; trả `None` nếu không khả dụng."""
    q_tri = _collapse_for_plain_index(query_for_trigram).lower()
    if len(q_tri) < 3:
        return None
    with idx.fts_lock:
        conn = idx.fts_conn
        if conn is None:
            return None
        escaped_phrase = f'{column}:"' + q_tri.replace('"', '""') + '"'
        try:
            rows = conn.execute(
                "SELECT rowid FROM books_fts WHERE books_fts MATCH ? ORDER BY rowid",
                (escaped_phrase,),
            ).fetchall()
            return {int(r[0]) for r in rows}
        except sqlite3.Error:
            return None


def _query_candidate_entries(
    idx: _CorpusSearchIndex,
    query_for_trigram: str,
    *,
    query_folded_for_trigram: str | None = None,
    book_id: str | None = None,
    subject_id: str | None = None,
    school: str | None = None,
) -> tuple[tuple[_IndexedBook, ...], tuple[_IndexedBook, ...]]:
    """Lọc sách ứng viên `(exact_candidates, folded_candidates)` bằng FTS5 `trigram` 2 cột."""
    if book_id is not None:
        entry = idx.by_id.get(book_id)
        if entry is None:
            return (), ()
        if not _entry_matches_filters(entry, subject_filter=subject_id, school_filter=school):
            return (), ()
        single = (entry,)
        return single, (single if query_folded_for_trigram is not None else ())

    base = idx.entries
    if subject_id is not None or school is not None:
        base = tuple(
            e
            for e in base
            if _entry_matches_filters(e, subject_filter=subject_id, school_filter=school)
        )
    if not base:
        return (), ()

    exact_ids = _query_fts_doc_idxs(idx, "content", query_for_trigram)
    exact_candidates = base if exact_ids is None else tuple(e for e in base if e.doc_idx in exact_ids)
    if query_folded_for_trigram is None:
        return exact_candidates, ()
    folded_ids = _query_fts_doc_idxs(idx, "content_folded", query_folded_for_trigram)
    folded_candidates = base if folded_ids is None else tuple(e for e in base if e.doc_idx in folded_ids)
    return exact_candidates, folded_candidates


def _format_hit(
    idx: _CorpusSearchIndex,
    entry: _IndexedBook,
    *,
    pos: int,
    q_len: int,
    clean_snippet_fn: Callable[[str], str],
    match_kind: str = "exact",
) -> dict[str, Any]:
    _, text, _ = _ensure_book_texts(idx, entry)
    start = max(0, pos - 110)
    end = min(len(text), pos + max(1, q_len) + 170)
    snippet = clean_snippet_fn(text[start:end])
    chap_idx, chapter, page, line = _resolve_location_at_offset(idx, entry, pos)
    return {
        "book_id": entry.book_id,
        "slug": entry.book_id,
        "title": entry.title,
        "title_orig": entry.title_orig,
        "author": entry.author,
        "category": entry.category,
        "subject_id": entry.subject_id,
        "subject_label": entry.subject_label,
        "school_tags": list(entry.school_tags),
        "chapter": chapter,
        "chapter_index": chap_idx,
        "page": page,
        "line": line,
        "snippet": ("..." if start > 0 else "") + snippet + ("..." if end < len(text) else ""),
        "offset": pos,
        "match_kind": match_kind,
        "public_domain": entry.public_domain,
        "source_license_spdx": entry.source_license_spdx,
    }


def _find_exact_positions(
    idx: _CorpusSearchIndex,
    entry: _IndexedBook,
    q_lower: str,
    *,
    per_book_cap: int,
) -> list[int]:
    positions: list[int] = []
    _, _, text_lower = _ensure_book_texts(idx, entry)
    cur = 0
    q_len = len(q_lower)
    while len(positions) < per_book_cap:
        pos = text_lower.find(q_lower, cur)
        if pos < 0:
            break
        positions.append(pos)
        cur = pos + q_len
    return positions


def _find_folded_positions(
    idx: _CorpusSearchIndex,
    entry: _IndexedBook,
    q_folded: str,
    *,
    per_book_cap: int,
    exclude_positions: set[int] | None = None,
) -> list[int]:
    positions: list[int] = []
    text_folded, f_map = _get_clean_folded_and_map(idx, entry)
    cur = 0
    q_len = len(q_folded)
    while len(positions) < per_book_cap:
        pos = text_folded.find(q_folded, cur)
        if pos < 0:
            break
        clean_pos = f_map[pos] if f_map is not None else pos
        if exclude_positions is None or clean_pos not in exclude_positions:
            positions.append(clean_pos)
        cur = pos + q_len
    return positions


def _prepare_search_context(
    raw_query: str,
    *,
    max_results: int,
    public_only: bool,
    book_id: str | None,
    subject_id: str | None,
    school: str | None = None,
    root: Path,
    sig: tuple[Any, ...],
    list_books_fn: Callable[[bool], list[dict[str, Any]]],
    validate_book_id_fn: Callable[[Path, str], Path | None],
    load_markdown_fn: Callable[[str, bool], str | None] | None,
    use_plain_for_trigram: bool,
) -> tuple[str, str, str, str, int, _CorpusSearchIndex, tuple[_IndexedBook, ...], tuple[_IndexedBook, ...]] | None:
    """Chuẩn hóa truy vấn, chặn chuỗi rỗng/chỉ dấu câu, kiểm quyền sách và lọc ứng viên."""
    if not raw_query:
        return None
    q_norm = unicodedata.normalize("NFC", raw_query.replace("\x00", "").strip())[:_MAX_QUERY_CHARS]
    if len(q_norm) < 2:
        return None
    first_tok = _SEARCH_TOKEN_CHAR_RE.search(q_norm)
    if first_tok is None:
        return None

    clean_book_id: str | None = None
    if book_id is not None and str(book_id).strip():
        clean_cand = str(book_id).strip()
        if validate_book_id_fn(root, clean_cand) is None:
            return None
        clean_book_id = clean_cand
    if clean_book_id is None and _SEARCH_TOKEN_CHAR_RE.search(q_norm, first_tok.end()) is None:
        return None

    q_lower = q_norm.lower()
    q_plain = _collapse_for_plain_index(q_lower)
    q_folded = _fold_vi(q_lower)
    q_plain_folded = _fold_vi(q_plain)
    use_folded = q_lower == q_folded
    safe_max = max(1, min(int(max_results), _MAX_RESULTS_CAP))
    clean_subj = normalize_book_filter_token(subject_id) if (subject_id and str(subject_id).strip()) else None
    clean_school = normalize_book_filter_token(school) if (school and str(school).strip()) else None

    idx = _ensure_search_index(
        root=root,
        sig=sig,
        public_only=public_only,
        list_books_fn=list_books_fn,
        load_markdown_fn=load_markdown_fn,
        sync_fts=False,
    )
    tri_exact = (q_plain or q_lower) if use_plain_for_trigram else q_lower
    tri_folded = ((q_plain_folded or q_folded) if use_plain_for_trigram else q_folded) if use_folded else None
    exact_candidates, folded_candidates = _query_candidate_entries(
        idx,
        tri_exact,
        query_folded_for_trigram=tri_folded,
        book_id=clean_book_id,
        subject_id=clean_subj,
        school=clean_school,
    )
    return q_lower, q_plain, q_folded, q_plain_folded, safe_max, idx, exact_candidates, folded_candidates


def search_books_indexed(
    query: str,
    *,
    max_results: int = 50,
    public_only: bool = False,
    book_id: str | None = None,
    subject_id: str | None = None,
    school: str | None = None,
    root: Path,
    sig: tuple[Any, ...],
    list_books_fn: Callable[[bool], list[dict[str, Any]]],
    clean_snippet_fn: Callable[[str], str],
    validate_book_id_fn: Callable[[Path, str], Path | None],
    load_markdown_fn: Callable[[str, bool], str | None] | None = None,
) -> list[dict[str, Any]]:
    """Tra cứu toàn văn tốc độ cao, hỗ trợ không dấu (NFD + `đ->d`) và lọc bản quyền fail-closed."""
    ctx = _prepare_search_context(
        query,
        max_results=max_results,
        public_only=public_only,
        book_id=book_id,
        subject_id=subject_id,
        school=school,
        root=root,
        sig=sig,
        list_books_fn=list_books_fn,
        validate_book_id_fn=validate_book_id_fn,
        load_markdown_fn=load_markdown_fn,
        use_plain_for_trigram=False,
    )
    if ctx is None:
        return []
    q_lower, _, q_folded, _, safe_max, idx, exact_candidates, folded_candidates = ctx

    results: list[dict[str, Any]] = []
    seen_pos: dict[str, set[int]] = {}
    q_len = len(q_lower)
    for entry in exact_candidates:
        if public_only and not entry.public_domain:
            continue
        positions = _find_exact_positions(idx, entry, q_lower, per_book_cap=3)
        if not positions:
            continue
        seen = seen_pos.setdefault(entry.book_id, set())
        for pos in positions:
            seen.add(pos)
            results.append(
                _format_hit(
                    idx,
                    entry,
                    pos=pos,
                    q_len=q_len,
                    clean_snippet_fn=clean_snippet_fn,
                    match_kind="exact",
                )
            )
            if len(results) >= safe_max:
                return results

    if folded_candidates and len(results) < safe_max:
        qf_len = len(q_folded)
        for entry in folded_candidates:
            if public_only and not entry.public_domain:
                continue
            seen = seen_pos.get(entry.book_id)
            remain = 3 - (len(seen) if seen else 0)
            if remain <= 0:
                continue
            for pos in _find_folded_positions(
                idx,
                entry,
                q_folded,
                per_book_cap=remain,
                exclude_positions=seen,
            ):
                seen_pos.setdefault(entry.book_id, set()).add(pos)
                results.append(
                    _format_hit(
                        idx,
                        entry,
                        pos=pos,
                        q_len=qf_len,
                        clean_snippet_fn=clean_snippet_fn,
                        match_kind="folded",
                    )
                )
                if len(results) >= safe_max:
                    return results
    return results


def locate_quote_indexed(
    quote_text: str,
    *,
    book_id: str | None = None,
    subject_id: str | None = None,
    school: str | None = None,
    max_results: int = 10,
    public_only: bool = True,
    root: Path,
    sig: tuple[Any, ...],
    list_books_fn: Callable[[bool], list[dict[str, Any]]],
    clean_snippet_fn: Callable[[str], str],
    validate_book_id_fn: Callable[[Path, str], Path | None],
    load_markdown_fn: Callable[[str, bool], str | None] | None = None,
) -> list[dict[str, Any]]:
    """Tra trực tiếp đoạn trích -> `(book_id, chapter, chapter_index, page, line)`.

    Ưu tiên khớp nguyên văn trước; hỗ trợ băng qua đánh dấu Markdown (`**`, `*`, `` ` ``,
    xuống dòng) và khớp bỏ dấu tiếng Việt (NFD + `đ->d`) khi truy vấn không có dấu.
    """
    ctx = _prepare_search_context(
        quote_text,
        max_results=max_results,
        public_only=public_only,
        book_id=book_id,
        subject_id=subject_id,
        school=school,
        root=root,
        sig=sig,
        list_books_fn=list_books_fn,
        validate_book_id_fn=validate_book_id_fn,
        load_markdown_fn=load_markdown_fn,
        use_plain_for_trigram=True,
    )
    if ctx is None:
        return []
    q_lower, q_plain, q_folded, q_plain_folded, safe_max, idx, exact_candidates, folded_candidates = ctx
    need_exact_prefilter = len(exact_candidates) > 20 and (idx.fts_conn is None or len(q_plain) < 3)
    prefilter_exact = _WORD_PREFILTER_RE.findall(q_plain) if need_exact_prefilter else []

    exact_hits: list[dict[str, Any]] = []
    norm_hits: list[dict[str, Any]] = []
    seen_pos: dict[str, set[int]] = {}
    q_len = len(q_lower)

    for entry in exact_candidates:
        if public_only and not entry.public_domain:
            continue
        exact_positions = _find_exact_positions(idx, entry, q_lower, per_book_cap=2)
        if exact_positions:
            seen = seen_pos.setdefault(entry.book_id, set())
            for pos in exact_positions:
                seen.add(pos)
                exact_hits.append(
                    _format_hit(
                        idx,
                        entry,
                        pos=pos,
                        q_len=q_len,
                        clean_snippet_fn=clean_snippet_fn,
                        match_kind="exact",
                    )
                )
            if len(exact_hits) >= safe_max:
                return exact_hits[:safe_max]
            continue

        if len(q_plain) >= 2 and len(norm_hits) < safe_max:
            if prefilter_exact:
                _, _, text_lower = _ensure_book_texts(idx, entry)
                if not all(w in text_lower for w in prefilter_exact):
                    continue
            p_text, p_map = _get_plain_norm_and_map(idx, entry)
            p_pos = p_text.find(q_plain)
            if p_pos >= 0 and p_pos < len(p_map):
                clean_pos = p_map[p_pos]
                seen_pos.setdefault(entry.book_id, set()).add(clean_pos)
                norm_hits.append(
                    _format_hit(
                        idx,
                        entry,
                        pos=clean_pos,
                        q_len=len(q_plain),
                        clean_snippet_fn=clean_snippet_fn,
                        match_kind="normalized",
                    )
                )

    combined_exact = exact_hits + norm_hits
    if not folded_candidates or len(combined_exact) >= safe_max:
        return combined_exact[:safe_max]

    need_folded_prefilter = len(folded_candidates) > 20 and (idx.fts_conn is None or len(q_plain_folded) < 3)
    prefilter_folded = _WORD_PREFILTER_RE.findall(q_plain_folded) if need_folded_prefilter else []
    folded_hits: list[dict[str, Any]] = []
    norm_folded_hits: list[dict[str, Any]] = []
    qf_len = len(q_folded)

    for entry in folded_candidates:
        if public_only and not entry.public_domain:
            continue
        seen = seen_pos.get(entry.book_id)
        remain = 2 - (len(seen) if seen else 0)
        if remain <= 0:
            continue
        f_positions = _find_folded_positions(
            idx,
            entry,
            q_folded,
            per_book_cap=remain,
            exclude_positions=seen,
        )
        if f_positions:
            seen_b = seen_pos.setdefault(entry.book_id, set())
            for pos in f_positions:
                seen_b.add(pos)
                folded_hits.append(
                    _format_hit(
                        idx,
                        entry,
                        pos=pos,
                        q_len=qf_len,
                        clean_snippet_fn=clean_snippet_fn,
                        match_kind="folded",
                    )
                )
            if len(combined_exact) + len(folded_hits) >= safe_max:
                break
            continue

        if (
            not seen
            and len(q_plain_folded) >= 2
            and len(combined_exact) + len(folded_hits) + len(norm_folded_hits) < safe_max
        ):
            if prefilter_folded:
                text_folded, _ = _get_clean_folded_and_map(idx, entry)
                if not all(w in text_folded for w in prefilter_folded):
                    continue
            pf_text, p_map, pf_map = _get_plain_folded_and_map(idx, entry)
            pf_pos = pf_text.find(q_plain_folded)
            if pf_pos >= 0:
                orig_p_pos = pf_map[pf_pos] if pf_map is not None else pf_pos
                if orig_p_pos < len(p_map):
                    clean_pos = p_map[orig_p_pos]
                    seen_pos.setdefault(entry.book_id, set()).add(clean_pos)
                    norm_folded_hits.append(
                        _format_hit(
                            idx,
                            entry,
                            pos=clean_pos,
                            q_len=len(q_plain_folded),
                            clean_snippet_fn=clean_snippet_fn,
                            match_kind="normalized_folded",
                        )
                    )

    return (combined_exact + folded_hits + norm_folded_hits)[:safe_max]


def warm_search_index_corpus(
    *,
    root: Path,
    sig: tuple[Any, ...],
    public_only: bool = True,
    list_books_fn: Callable[[bool], list[dict[str, Any]]],
    load_markdown_fn: Callable[[str, bool], str | None] | None = None,
) -> int:
    """Làm nóng đồng bộ chỉ mục FTS5 ngay lúc khởi động máy chủ (`_lam_nong`)."""
    idx = _ensure_search_index(
        root=root,
        sig=sig,
        public_only=public_only,
        list_books_fn=list_books_fn,
        load_markdown_fn=load_markdown_fn,
        sync_fts=True,
    )
    return len(idx.entries)

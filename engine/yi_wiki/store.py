"""YI-Wiki SQLite store — schema + CRUD.

Tables:
- authors       lineage hierarchy (Master + 5 tiers)
- works         books/treatises mapped to corpus_books
- passages      intact text excerpts (NOT fragments)
- methods       procedural how-to (Mai Hoa pp bốc, etc.)
- case_studies  historical applications by Master
- predictions   real divinations anh gieo qua wiki (tâm-aware)
- concept_index reverse lookup concept → passages
"""
from __future__ import annotations

import json
import re
import sqlite3
import time
import unicodedata
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator, Optional

from engine.yi_wiki.models import (
    Author,
    ConceptIndex,
    Method,
    Passage,
    Work,
)

_DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "yi_wiki" / "wiki.sqlite3"


_SCHEMA = """
CREATE TABLE IF NOT EXISTS authors (
    author_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name_vi TEXT NOT NULL,
    name_zh TEXT,
    tier_in_lineage INTEGER NOT NULL,
    era TEXT,
    birth_year INTEGER,
    death_year INTEGER,
    worldview_school TEXT,
    foundational_axioms TEXT,
    hermeneutic_style TEXT,
    works TEXT,
    bio_summary TEXT,
    teachers TEXT,
    disciples TEXT,
    created_at INTEGER NOT NULL,
    UNIQUE(name_vi, name_zh, tier_in_lineage)
);

CREATE TABLE IF NOT EXISTS works (
    work_id INTEGER PRIMARY KEY AUTOINCREMENT,
    author_id INTEGER NOT NULL,
    title_vi TEXT NOT NULL,
    title_zh TEXT,
    year_composed INTEGER,
    role TEXT,
    corpus_id TEXT,
    is_canonical INTEGER NOT NULL DEFAULT 1,
    notes TEXT,
    created_at INTEGER NOT NULL,
    FOREIGN KEY (author_id) REFERENCES authors(author_id)
);
CREATE INDEX IF NOT EXISTS idx_works_author ON works(author_id);
CREATE INDEX IF NOT EXISTS idx_works_corpus ON works(corpus_id);

CREATE TABLE IF NOT EXISTS passages (
    passage_id INTEGER PRIMARY KEY AUTOINCREMENT,
    author_id INTEGER NOT NULL,
    corpus_id TEXT NOT NULL,
    page_start INTEGER NOT NULL,
    page_end INTEGER NOT NULL,
    raw_text TEXT NOT NULL,
    topic TEXT,
    summary_50w TEXT,
    concepts_mentioned TEXT,
    related_passages TEXT,
    is_canonical INTEGER NOT NULL DEFAULT 1,
    created_at INTEGER NOT NULL,
    FOREIGN KEY (author_id) REFERENCES authors(author_id)
);
CREATE INDEX IF NOT EXISTS idx_passages_author ON passages(author_id);
CREATE INDEX IF NOT EXISTS idx_passages_corpus ON passages(corpus_id);

CREATE TABLE IF NOT EXISTS methods (
    method_id INTEGER PRIMARY KEY AUTOINCREMENT,
    author_id INTEGER NOT NULL,
    name_vi TEXT NOT NULL,
    name_zh TEXT,
    domain TEXT,
    inputs_required TEXT,
    procedure_steps TEXT,
    output_format TEXT,
    source_passages TEXT,
    derived_from TEXT,
    case_studies TEXT,
    confidence_baseline REAL DEFAULT 0,
    notes TEXT,
    created_at INTEGER NOT NULL,
    FOREIGN KEY (author_id) REFERENCES authors(author_id),
    UNIQUE(name_zh, author_id)
);
CREATE INDEX IF NOT EXISTS idx_methods_author ON methods(author_id);

CREATE TABLE IF NOT EXISTS case_studies (
    case_id INTEGER PRIMARY KEY AUTOINCREMENT,
    method_id INTEGER NOT NULL,
    historical_event TEXT,
    inputs_recorded TEXT,
    output_predicted TEXT,
    output_actual TEXT,
    accuracy_score REAL DEFAULT 0,
    source_book TEXT,
    created_at INTEGER NOT NULL,
    FOREIGN KEY (method_id) REFERENCES methods(method_id)
);

CREATE TABLE IF NOT EXISTS predictions (
    pred_id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp INTEGER NOT NULL,
    user_intent TEXT,
    user_context TEXT,
    interaction_log TEXT,
    tam_note TEXT,
    method_chain TEXT,
    consultants_invoked TEXT,
    predicted_outcome TEXT,
    predicted_timing TEXT,
    review_reminder_at INTEGER,
    actual_outcome TEXT,
    learning_notes TEXT,
    created_at INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_predictions_ts ON predictions(timestamp);

CREATE TABLE IF NOT EXISTS concept_index (
    concept_id INTEGER PRIMARY KEY AUTOINCREMENT,
    canonical_vi TEXT NOT NULL,
    canonical_zh TEXT,
    aliases TEXT,
    mentioned_in_passages TEXT,
    short_note TEXT,
    first_seen_corpus TEXT,
    first_seen_page INTEGER,
    category TEXT,
    corpora TEXT,
    school TEXT,
    created_at INTEGER NOT NULL,
    UNIQUE(canonical_zh, canonical_vi)
);
CREATE INDEX IF NOT EXISTS idx_concept_vi ON concept_index(canonical_vi);
CREATE INDEX IF NOT EXISTS idx_concept_zh ON concept_index(canonical_zh);

CREATE TABLE IF NOT EXISTS _meta (key TEXT PRIMARY KEY, value TEXT);

-- FTS5 full-text search (#18 Phase 1): un-deads the `passages` corpus + upgrades
-- concept search from LIKE → ranked bm25. External-content tables mirror the base
-- tables; kept in sync by triggers below + backfilled in _migrate for existing DBs.
CREATE VIRTUAL TABLE IF NOT EXISTS passages_fts USING fts5(
    raw_text, topic, summary_50w, concepts_mentioned,
    content='passages', content_rowid='passage_id', tokenize='unicode61'
);
CREATE TRIGGER IF NOT EXISTS passages_ai AFTER INSERT ON passages BEGIN
  INSERT INTO passages_fts(rowid, raw_text, topic, summary_50w, concepts_mentioned)
    VALUES (new.passage_id, new.raw_text, new.topic, new.summary_50w, new.concepts_mentioned);
END;
CREATE TRIGGER IF NOT EXISTS passages_ad AFTER DELETE ON passages BEGIN
  INSERT INTO passages_fts(passages_fts, rowid, raw_text, topic, summary_50w, concepts_mentioned)
    VALUES ('delete', old.passage_id, old.raw_text, old.topic, old.summary_50w, old.concepts_mentioned);
END;
CREATE TRIGGER IF NOT EXISTS passages_au AFTER UPDATE ON passages BEGIN
  INSERT INTO passages_fts(passages_fts, rowid, raw_text, topic, summary_50w, concepts_mentioned)
    VALUES ('delete', old.passage_id, old.raw_text, old.topic, old.summary_50w, old.concepts_mentioned);
  INSERT INTO passages_fts(rowid, raw_text, topic, summary_50w, concepts_mentioned)
    VALUES (new.passage_id, new.raw_text, new.topic, new.summary_50w, new.concepts_mentioned);
END;

CREATE VIRTUAL TABLE IF NOT EXISTS concept_fts USING fts5(
    canonical_vi, canonical_zh, aliases, short_note,
    content='concept_index', content_rowid='concept_id', tokenize='unicode61'
);
CREATE TRIGGER IF NOT EXISTS concept_ai AFTER INSERT ON concept_index BEGIN
  INSERT INTO concept_fts(rowid, canonical_vi, canonical_zh, aliases, short_note)
    VALUES (new.concept_id, new.canonical_vi, new.canonical_zh, new.aliases, new.short_note);
END;
CREATE TRIGGER IF NOT EXISTS concept_ad AFTER DELETE ON concept_index BEGIN
  INSERT INTO concept_fts(concept_fts, rowid, canonical_vi, canonical_zh, aliases, short_note)
    VALUES ('delete', old.concept_id, old.canonical_vi, old.canonical_zh, old.aliases, old.short_note);
END;
CREATE TRIGGER IF NOT EXISTS concept_au AFTER UPDATE ON concept_index BEGIN
  INSERT INTO concept_fts(concept_fts, rowid, canonical_vi, canonical_zh, aliases, short_note)
    VALUES ('delete', old.concept_id, old.canonical_vi, old.canonical_zh, old.aliases, old.short_note);
  INSERT INTO concept_fts(rowid, canonical_vi, canonical_zh, aliases, short_note)
    VALUES (new.concept_id, new.canonical_vi, new.canonical_zh, new.aliases, new.short_note);
END;
"""


def _now() -> int:
    return int(time.time())


def _enc(obj):
    """Encode list/dict → JSON string for SQLite."""
    if obj is None:
        return None
    if isinstance(obj, (list, dict)):
        return json.dumps(obj, ensure_ascii=False)
    return obj


def _dec(s, default=None):
    if not s:
        return default
    try:
        return json.loads(s)
    except (json.JSONDecodeError, TypeError):
        return default


_STRICT_DEV_TRIGGERS = (
    "iron rule",
    "bookflow",
    "master-apprentice",
    "q3 v1.12",
    "not-final",
    "cross-link",
    "commit message",
    "founder_",
    "engine/",
    "engine v1",
    "engine v2",
    "engine v3",
    "engine sage",
    "engine `",
    "engine:",
    "engine flag",
    "engine đánh dấu",
    "wired vào engine",
    "wiki_connect_v1",
    "safety_check.py",
    "ho_warning",
    "yi_lexicon",
    "qwen-vl",
    "ocr-nghi",
    "nhập liệu/ocr",
    "yi-chronos",
    "chủ đề catalog",
    "project lexicon",
    "paradigm",
    "deepseek v4 pro",
    "q4 phê mệnh",
    "q4 features",
    "q3 wiki",
    "pr approved",
    "ticket linked",
    "over-engineer",
    "privacy audit",
    "privacy fix",
    "privacy by design",
    "di ngôn",
    "đêm lạng sơn",
)
# Các từ/cụm chỉ lọc ở đường `passages` (tránh cắt nhầm bảng `concept_index` / `authors` / `works`,
# ví dụ "Viên Thiên Cương — đồng tác giả Thôi Bối Đồ", "trolley problem", "Phase 1/12." Vòng Trường Sinh).
_PASSAGE_ONLY_DEV_RE = re.compile(
    r"(?:"
    r"interpret\.py|safety_check\.py|\bengine\b|\bapi\b|/api/|"
    r"deepseek|em\s*\(claude\)|claude\)|"
    r"\brefactor\b|\bsoul\b|\bcase_studies\.json\b|"
    r"\bllm\b|\bprompt\b|\buser\b|\buserbadge\b|ceo@ngantin\.vn|@ngantin\.vn|"
    r"em\s+chỉnh\s+tone|anh\s*\+\s*em|em\s+đại\s+đồng|"
    r"anh\s+chọn\s+em|em\s+báo\s+\+\s*fix|em\s*\+\s*anh|anh-em|"
    r"em\s+đã\s+(?:encode|thay\s+đổi|\"chinh\")|em\s+xác\s+nhận|em\s+vá|em\s+\"nuôi\"|em\s+\"quan\s+vật\"|"
    r"em\s+đọc|em\s+nịnh\s+anh|em\s+xưng|em\s+báo\s+thật|giúp\s+anh\s+phiên\s+này|"
    r"chỉ\s+cầu\s+thân\s+không\s+nóng|thói\s+quen\s+ẩu\s+của\s+em|"
    r"\borchestrator\b|\bhermes\s+agent\b|\bencryption\b|access\s+control|"
    r"strip\s+phần|anh\s+strip|strip\s+sạch|\brebuild\b|trace\s+ip|over-logging|"
    r"force-push|session-by-session|research\s+first|own\s+data|\bpredict\b|"
    r"\bscope\b|\boutput\b|profile\s+excessive|dùng\s+tool\s+có\s+sẵn|"
    r"\bprivacy\b|\bincident\b|\bdeploy\b|\bdebug\b|\baudit\b|"
    r"\bpatch\b|\bwire\b|\blegacy\b|\bbug\b|\bsage\b|\bengineer\b|"
    r"code\s+review|postmortem|bịa\s+code|hot-fix|hot\s+feature|"
    r"cưỡng\s+cầu\s+fix|retry-loop|fix\s+root\s+cause|đổi\s+ui|"
    r"external_omen|phe_menh_sau|task\s+#\d+|gitignore|pre-prod|double-test|cross-check|"
    r"bị\s+troll|key\s*\(user|multi-sage|key-on-call|\bpager\b|"
    r"mỗi\s+phiên\s+múc\s+nước|q3\s+tr\.186|q4\s+phase\s+a|q4\s+12\s+engines|"
    r"phase\s+a\b|canonical\s+trình\s+di|session\s*=|feature\s+mới|"
    r"open-source|open\s+source|bureaucracy|portfolio|peter\s+principle|"
    r"project\s+dài\s+hơi|v4\s+pro|v4\s+luận|v1\.12|v3\.0|v0\.14|kept_all|"
    r"output\s+llm|output\s+tiểu\s+quá|output\s+cái\s+user|output\s+đẹp|"
    r"output\s+có\s+chất|output\s+có\s+vui|output\s+filter|"
    r"log\s+mọi\s+action|input\s+không\s+chính|hallucination|"
    r"đồng\s+tác\s+giả\"\s*2026|tập\s+như\s+giác|nịnh\s+sếp|"
    r"database\s+tụ|không\s+cần\s+marketing|không\s+marketing|"
    r"multi-school\s+respect|conflict\s+mappings|psychological\s+safety|"
    r"chống\s+spam|không\s+retry|founder\b|advisor\s+đồng\s+ý|"
    r"bớt\s+data\s+thu\s+thập|bớt\s+llm|nhảy\s+phase|"
    r"thông\s+báo\s+ngay\s+cho\s+user|học\s+trò\s+thiệu\s+khang\s+tiết|"
    r"kẻ\s+cắt\s+cỏ\s+kiếm\s+củi|feedback\s+user|"
    r"\bskim\b|em\s+đọc\s+64\s+quẻ|"
    r"không\s+bỏ\s+project|project\s+này|nhảy\s+version|newfeature|\bfeatures?\b|"
    r"hanh-trinh-nhap-dao\.md|tham\s+scope|monitoring\s*\+\s*alert|"
    r"phase\s+1\s*→|\bcommit\s+cũ\b|\bab167d0\b|em\s*\(học\s+trò\)|"
    r"q3\s+v1\.0|\brewrite\b|stub\s*→\s*deep|đẩy\s+thành\s+final|"
    r"áp\s+dụng\s+modern|áp\s+dụng\s+engineering|"
    r"đầu\s+tư\s+(?:mạnh\s+ở\s+)?core|promote\b|code\s+rác|code\s+cũ"
    r")",
    re.IGNORECASE,
)
_PAREN_IRON_RULE_RE = re.compile(r"\(\s*Iron\s+Rule[^()]*\)", re.IGNORECASE)
_CROSS_REF_LABEL_RE = re.compile(r"\bCross-ref\b", re.IGNORECASE)
_PHASE_12_RE = re.compile(r"\bPhase\s+(\d+/12)\.", re.IGNORECASE)
_DAY_MASTER_RE = re.compile(r"\bDay\s+Master\b", re.IGNORECASE)
_DM_PAREN_DAY_MASTER_RE = re.compile(r"\bDM\s*\(\s*Day\s+Master\s*\)", re.IGNORECASE)
_DAY_MASTER_PAREN_NHAT_CHU_RE = re.compile(r"\bDay\s+Master\s*\(\s*Nhật\s+chủ\s*\)", re.IGNORECASE)
_POLARITY_RE = re.compile(r"\bpolarity\b", re.IGNORECASE)
_VN_SPECIFIC_RE = re.compile(r"\bvn-specific\b", re.IGNORECASE)
_PY_FILE_RE = re.compile(r"\b[a-z_][a-z0-9_]*\.py\b", re.IGNORECASE)
_TRAILING_ENGINE_CLAUSE_RE = re.compile(
    r"nối[ \t]+(?:thẳng[ \t]+)?engine[ \t]+[a-z0-9_/`]+(?:\.[a-z0-9_]+)*$",
    re.IGNORECASE,
)
_TRAILING_ENGINE_SOURCE_RE = re.compile(
    r"nguồn[ \t]+chính[ \t]+cho[ \t]+engine[ \t]+[^.!?;\n]{1,60}[ \t]+trong[ \t]+YI(?:-CHRONOS)?$",
    re.IGNORECASE,
)
_MD_HEADING_PREFIX_RE = re.compile(r"(?m)^[ \t]{0,3}#{1,6}[ \t]+(?:🎓[ \t]*)?")
_SEASON_KEY_MAP = {
    "xuan_phan": "Xuân Phân",
    "ha_chi": "Hạ Chí",
    "thu_phan": "Thu Phân",
    "dong_chi": "Đông Chí",
}
_SEASON_KEY_RE = re.compile(r"\b(?:xuan_phan|ha_chi|thu_phan|dong_chi)\b", re.IGNORECASE)
_CONCEPT_JARGON_REPLACEMENTS: tuple[tuple[re.Pattern[str], str, str], ...] = (
    (re.compile(r"\bsystem design\b", re.IGNORECASE), "thiết kế hệ thống", "Thiết kế hệ thống"),
    (re.compile(r"\bdebug edge case\b", re.IGNORECASE), "xử lý tình huống biên", "Xử lý tình huống biên"),
    (re.compile(r"\btrade-off\b", re.IGNORECASE), "đánh đổi", "Đánh đổi"),
    (re.compile(r"\bconflict of interest\b", re.IGNORECASE), "xung đột lợi ích", "Xung đột lợi ích"),
    (re.compile(r"\bstress test phỏng vấn\b", re.IGNORECASE), "tình huống áp lực khi trao đổi", "Tình huống áp lực khi trao đổi"),
    (re.compile(r"\bscenario khó\b", re.IGNORECASE), "tình huống khó", "Tình huống khó"),
    (re.compile(r"\boffer hấp dẫn\b", re.IGNORECASE), "đề nghị hấp dẫn", "Đề nghị hấp dẫn"),
    (re.compile(r"\bdeadline\b", re.IGNORECASE), "hạn chót", "Hạn chót"),
    (re.compile(r"\bcasual hangout\b", re.IGNORECASE), "trò chuyện đời thường", "Trò chuyện đời thường"),
)
_CONCEPT_JARGON_TRIGGERS = (
    "system design",
    "debug edge case",
    "trade-off",
    "conflict of interest",
    "stress test phỏng vấn",
    "scenario khó",
    "offer hấp dẫn",
    "deadline",
    "casual hangout",
)
_SCORE_SENTENCE_RE = re.compile(r"\s*Điểm\s+[+-]?\d+\.?", re.IGNORECASE)
_SPACE_BEFORE_PUNCT_RE = re.compile(r"[ \t]+([.,!?;:])")
_PAREN_KEY_DOC_BANG_RE = re.compile(r"\(\s*key\s+đọc\s+bảng\s*\)", re.IGNORECASE)
_COMMENTATOR_PARADIGM_RE = re.compile(
    r"([—–-]\s*(?:Trình Di|Chu Hy|Vương Bật|Thiệu Ung)(?:\s*\+\s*(?:Trình Di|Chu Hy|Vương Bật|Thiệu Ung))?)\s+paradigms?\b",
    re.IGNORECASE,
)
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")
_TRAILING_DANGLING_WORDS = frozenset({"theo", "của", "cho", "với", "tại", "như", "và", "hoặc", "("})
_TRAILING_SEPS = " \t,:;—–-"


def _strip_trailing_dangling_linear(text: str) -> str:
    """Cắt bỏ liên từ/giới từ treo ở cuối dòng theo thời gian tuyến tính O(n)."""
    s = text.rstrip(_TRAILING_SEPS)
    while s:
        if s.endswith("("):
            s = s[:-1].rstrip(_TRAILING_SEPS)
            continue
        idx = len(s)
        while idx > 0 and s[idx - 1] not in _TRAILING_SEPS:
            idx -= 1
        last_word = s[idx:].lower()
        if idx > 0 and last_word in _TRAILING_DANGLING_WORDS:
            s = s[:idx].rstrip(_TRAILING_SEPS)
            continue
        break
    return s


def _has_dev_trigger(text: str) -> bool:
    low = text.lower()
    if any(tok in low for tok in _STRICT_DEV_TRIGGERS):
        return True
    return ".py" in low and bool(_PY_FILE_RE.search(low))


def _unwrap_paired_md_bold_linear(text: str) -> str:
    """Gỡ cặp dấu Markdown `**...**` theo từng dòng ở thời gian tuyến tính O(n)."""
    if "**" not in text:
        return text
    out_lines: list[str] = []
    for line in text.splitlines(keepends=True):
        cnt = line.count("**")
        if cnt >= 2 and cnt % 2 == 0:
            out_lines.append(line.replace("**", ""))
        else:
            out_lines.append(line)
    return "".join(out_lines)


def _strip_key_doc_bang_paren(title: str) -> str:
    """Gỡ cụm '(key đọc bảng)' theo O(n), không dùng regex \\s* đầu chuỗi."""
    if "(" not in title or "key" not in title.lower():
        return title
    parts: list[str] = []
    pos = 0
    for m in _PAREN_KEY_DOC_BANG_RE.finditer(title):
        left = title[pos : m.start()].rstrip(" \t")
        parts.append(left)
        pos = m.end()
    parts.append(title[pos:])
    return "".join(parts)


def _strip_dataset_title_suffix(title: str) -> str:
    """Cắt hậu tố ' dataset' cuối tiêu đề theo O(n), không dùng regex khoảng trắng đầu chuỗi."""
    s = title.rstrip(" \t")
    if len(s) > 7 and s[-7:].lower() == "dataset" and s[-8] in " \t":
        return s[:-7].rstrip(" \t").strip()
    return s.strip()


def _strip_trailing_engine_clause_linear(text: str) -> str:
    """Cắt mệnh đề nối/nguồn engine cuối câu theo O(n), giữ nguyên dấu kết câu."""
    out_lines: list[str] = []
    for line in text.splitlines(keepends=True):
        if "engine" not in line.lower():
            out_lines.append(line)
            continue
        nl = ""
        body = line
        if body.endswith("\r\n"):
            nl, body = "\r\n", body[:-2]
        elif body.endswith(("\n", "\r")):
            nl, body = body[-1], body[:-1]
        parts = _SENTENCE_SPLIT_RE.split(body)
        changed = False
        kept_parts: list[str] = []
        for sent in parts:
            if "engine" not in sent.lower():
                kept_parts.append(sent)
                continue
            core = sent.rstrip(" \t")
            punct_start = len(core)
            while punct_start > 0 and core[punct_start - 1] in ".!?":
                punct_start -= 1
            punct = core[punct_start:]
            core = core[:punct_start].rstrip(" \t")
            m = _TRAILING_ENGINE_CLAUSE_RE.search(core) or _TRAILING_ENGINE_SOURCE_RE.search(core)
            if m is None:
                kept_parts.append(sent)
                continue
            changed = True
            prefix = core[: m.start()].rstrip(" \t")
            if prefix and prefix[-1] in "—–-":
                prefix = prefix[:-1].rstrip(" \t")
            if prefix:
                kept_parts.append(f"{prefix}{punct}")
        if changed:
            out_lines.append(" ".join(kept_parts) + nl)
        else:
            out_lines.append(line)
    return "".join(out_lines)


_CONCEPT_QUYEN_RE = re.compile(r"\bQ\.\s*([1-9]\d?)\b")
_CONCEPT_PAGE_P_RE = re.compile(r"(^|[\s(])p([1-9]\d{0,3}(?:[-–][1-9]\d{0,3})?)(?=[)\s.,;]|$)")


def _normalize_public_concept_text(raw: str) -> str:
    """Việt hóa thuật ngữ dev/Markdown thô trong ghi chú khái niệm theo O(n), giữ nguyên nghĩa học thuật."""
    s = raw
    if "engine" in s.lower():
        s = _strip_trailing_engine_clause_linear(s)
    if "#" in s:
        s = _MD_HEADING_PREFIX_RE.sub("", s)
    if "**" in s:
        s = _unwrap_paired_md_bold_linear(s)
    if "_" in s:
        s = _SEASON_KEY_RE.sub(lambda m: _SEASON_KEY_MAP[m.group(0).lower()], s)
    low = s.lower()
    if "day master" in low:
        s = _DM_PAREN_DAY_MASTER_RE.sub("Nhật Chủ", s)
        s = _DAY_MASTER_PAREN_NHAT_CHU_RE.sub("Nhật Chủ", s)
        s = _DAY_MASTER_RE.sub("Nhật Chủ", s)
    if "polarity" in low:
        s = _POLARITY_RE.sub(
            lambda m: "Tính chất" if m.group(0)[0].isupper() else "tính chất",
            s,
        )
    if "vn-specific" in low:
        s = _VN_SPECIFIC_RE.sub("đặc thù Việt Nam", s)
    if "hoàng tuấn" in low:
        s = s.replace("Hoàng Tuấn trích để nhấn:", "Ý chính:")
        s = s.replace("Hoàng Tuấn trích p37:", "trích cổ văn:")
        s = s.replace("mà Hoàng Tuấn dùng khi tính quẻ Hà Lạc:", "dùng trong phép tính quẻ Hà Lạc:")
        s = s.replace("— Hoàng Tuấn trích", "").replace("— Hoàng Tuấn p37", "").replace("— Hoàng Tuấn", "")
        s = s.replace("Hoàng Tuấn", "tư liệu tham khảo")
    if any(tok in low for tok in _CONCEPT_JARGON_TRIGGERS):
        for pat, rep_lo, rep_hi in _CONCEPT_JARGON_REPLACEMENTS:
            s = pat.sub(lambda m, lo=rep_lo, hi=rep_hi: hi if m.group(0)[0].isupper() else lo, s)
    if "source:" in low:
        s = s.replace("Source:", "Nguồn:")
    if "tvdstt" in low:
        s = s.replace("TVDSTT", "Tử Vi Đẩu Số Toàn Thư")
    if "combination" in low:
        s = s.replace("tùy combination.", "tùy tổ hợp sao.")
    if "Nguồn:" in s:
        head, sep, tail = s.partition("Nguồn:")
        tail = _CONCEPT_QUYEN_RE.sub(r"Quyển \1", tail)
        tail = _CONCEPT_PAGE_P_RE.sub(r"\1tr. \2", tail)
        s = head + sep + tail
    return s


_AUTHOR_ERA_YEAR_BODY_RE = re.compile(r"20\d{2}(?:\s*[-–]\s*20\d{2})?")
_AUTHOR_INTERNAL_BIO_SENT_RE = re.compile(
    r"(?:đưa\s+vào\s+hệ\s+chọn\s+lọc|tách\s+school\s+riêng|ứng\s+viên\s+engine|attribution\s+rõ)",
    re.IGNORECASE,
)
_AUTHOR_ZERO_JARGON_RE = re.compile(
    r"['\"]?zero\s+kinh\s+dịch,\s*zero\s+cổ\s+văn['\"]?",
    re.IGNORECASE,
)
_AUTHOR_INTERNAL_HERM_WARN_RE = re.compile(r"CẢNH\s+BÁO:", re.IGNORECASE)
_AUTHOR_EMPTY_BIO_FALLBACKS: dict[str, str] = {
    "lê văn sửu": "Học giả nghiên cứu lý luận Âm Dương và Ngũ Hành hiện đại tại Việt Nam.",
}
_WORK_AUTHOR_OVERRIDES_BY_CORPUS: dict[str, tuple[str, str]] = {
    "bat-tu-ha-lac-va-quy-dao-doi-nguoi": ("Xuân Cang", "Hà Lạc — Xuân Cang"),
}
_WORK_AUTHOR_OVERRIDES_BY_TITLE: dict[str, tuple[str, str]] = {
    "bát tự hà lạc và quỹ đạo đời người": ("Xuân Cang", "Hà Lạc — Xuân Cang"),
}


def clean_public_author_era(era: str | None) -> str:
    """Chuẩn hóa niên đại tác giả hiển thị công khai, bỏ năm cứng kiểu '(2026)' (tuyến tính O(n))."""
    s = str(era or "").strip()
    if not s or not s.endswith(")"):
        return s
    lidx = s.rfind("(")
    if lidx == -1:
        return s
    inner = s[lidx + 1 : -1].strip()
    if _AUTHOR_ERA_YEAR_BODY_RE.fullmatch(inner):
        return s[:lidx].rstrip()
    return s


def clean_public_author_bio(
    bio: str | None,
    *,
    name_vi: str = "",
    era: str = "",
) -> str:
    """Làm sạch tiểu sử tác giả công khai, giữ ngữ nghĩa học thuật và tránh chuỗi rỗng."""
    s = clean_public_concept_note(bio)
    if s:
        s = _AUTHOR_ZERO_JARGON_RE.sub("người mới chưa biết Kinh Dịch hay cổ văn", s)
        kept: list[str] = []
        for line in s.splitlines():
            if not _AUTHOR_INTERNAL_BIO_SENT_RE.search(line):
                kept.append(line)
                continue
            sents = [sent for sent in _SENTENCE_SPLIT_RE.split(line) if sent.strip() and not _AUTHOR_INTERNAL_BIO_SENT_RE.search(sent)]
            if sents:
                kept.append(" ".join(sents))
        s = "\n".join(kept).strip()
        s = re.sub(r"[ \t]{2,}", " ", s)
    if s:
        return s
    key = unicodedata.normalize("NFC", str(name_vi or "")).strip().lower()
    if key in _AUTHOR_EMPTY_BIO_FALLBACKS:
        return _AUTHOR_EMPTY_BIO_FALLBACKS[key]
    clean_era = clean_public_author_era(era)
    if clean_era:
        return f"Tác giả, học giả ({clean_era})."
    return "Tác giả trong kho tư liệu Đông phương học."


def clean_public_author_hermeneutic(text: str | None) -> str:
    """Làm sạch mô tả phương pháp luận tác giả công khai, gỡ ghi chú cảnh báo nội bộ (O(n))."""
    s = clean_public_concept_note(text)
    if not s:
        return ""
    if "cảnh" in s.lower():
        m = _AUTHOR_INTERNAL_HERM_WARN_RE.search(s)
        if m is not None:
            s = s[: m.start()].rstrip()
    return re.sub(r"[ \t]{2,}", " ", s).strip()


def _normalize_work_key(text: object) -> str:
    return " ".join(unicodedata.normalize("NFC", str(text or "")).strip().lower().split())


def normalize_work_row(
    row: dict,
    *,
    author_ids_by_name: dict[str, int] | None = None,
) -> dict:
    """Sửa gán nhầm tác giả cho các đầu sách đã xác định rõ (vd. bat-tu-ha-lac-va-quy-dao-doi-nguoi)."""
    out = dict(row)
    corpus = _normalize_work_key(out.get("corpus_id"))
    override = _WORK_AUTHOR_OVERRIDES_BY_CORPUS.get(corpus)
    if override is None:
        title_key = _normalize_work_key(out.get("title_vi"))
        notes_low = _normalize_work_key(out.get("notes"))
        if title_key in _WORK_AUTHOR_OVERRIDES_BY_TITLE and (
            "thiệu vĩ hoa" in notes_low or "tu_binh_ba_tu" in notes_low
        ):
            override = _WORK_AUTHOR_OVERRIDES_BY_TITLE[title_key]
    if override is None:
        return out
    target_name, clean_note = override
    if author_ids_by_name:
        target_id = author_ids_by_name.get(_normalize_work_key(target_name))
        if isinstance(target_id, int):
            out["author_id"] = target_id
    notes_low = _normalize_work_key(out.get("notes"))
    if not notes_low or "thiệu vĩ hoa" in notes_low or "tu_binh_ba_tu" in notes_low:
        out["notes"] = clean_note
    return out


_EMPTY_ACTUAL_VALUES = frozenset({
    "",
    "không ghi",
    "không ghi rõ",
    "không ghi kết quả cụ thể",
    "không ghi rõ kết quả cụ thể",
    "không ghi kết quả thực tế",
    "không ghi rõ kết quả thực tế",
    "không rõ",
    "không rõ kết quả cụ thể",
    "không rõ kết quả thực tế",
    "chưa ghi",
    "chưa rõ",
})


def _norm_case_inputs(inputs: object) -> str:
    if isinstance(inputs, (dict, list)):
        return json.dumps(inputs, ensure_ascii=False, sort_keys=True, default=str)
    if isinstance(inputs, str) and inputs.strip().startswith(("{", "[")):
        try:
            return json.dumps(json.loads(inputs), ensure_ascii=False, sort_keys=True, default=str)
        except (json.JSONDecodeError, TypeError):
            return inputs.strip()
    return "" if inputs is None else str(inputs).strip()


def _norm_case_event(event: object) -> str:
    text = unicodedata.normalize("NFC", str(event or "")).lower()
    return " ".join(text.split())


def _is_meaningful_case_actual(val: object) -> bool:
    s = _norm_case_event(val).rstrip(".,;:!?… ")
    return s not in _EMPTY_ACTUAL_VALUES


def _case_meaning_tokens(row: dict) -> set[str]:
    pred = _norm_case_event(row.get("output_predicted"))
    act_raw = _norm_case_event(row.get("output_actual"))
    act = act_raw if act_raw.rstrip(".,;:!?… ") not in _EMPTY_ACTUAL_VALUES else ""
    return set(re.findall(r"\w+", f"{pred} {act}"))


def _shares_case_meaning(row_a: dict, row_b: dict) -> bool:
    pred_a = _norm_case_event(row_a.get("output_predicted"))
    pred_b = _norm_case_event(row_b.get("output_predicted"))
    if pred_a and pred_a == pred_b:
        return True
    ta = _case_meaning_tokens(row_a)
    tb = _case_meaning_tokens(row_b)
    if not ta or not tb:
        return False
    overlap = len(ta & tb)
    return overlap >= 2 and overlap * 5 >= 2 * min(len(ta), len(tb))


def _case_richness_key(row: dict) -> tuple[bool, int, int]:
    pred = str(row.get("output_predicted") or "").strip()
    act = str(row.get("output_actual") or "").strip()
    meaningful = _is_meaningful_case_actual(act)
    cid = row.get("case_id")
    cid_rank = -cid if isinstance(cid, int) and not isinstance(cid, bool) else -(10**18)
    return (meaningful, len(pred) + (len(act) if meaningful else 0), cid_rank)


def dedupe_case_studies(rows: list[dict]) -> list[dict]:
    """Khử trùng case_studies giống hệt và trùng sự kiện gần giống khi source_book rỗng.

    Bước 1: khử trùng giống hệt mọi trường nội dung (giữ bản đầu tiên / case_id nhỏ nhất).
    Bước 2: khi source_book rỗng và historical_event không rỗng, gom các bản cùng
    (method_id, historical_event chuẩn hóa, inputs_recorded, accuracy_score, source_book)
    chỉ khi cùng nghĩa (_shares_case_meaning) và giữ bản đầy đủ nhất tại vị trí đầu tiên.
    """
    out: list[dict] = []
    seen: set[tuple] = set()
    near_slots: dict[tuple, list[int]] = {}
    for raw in rows:
        row = dict(raw)
        inputs_norm = _norm_case_inputs(row.get("inputs_recorded"))
        event_raw = str(row.get("historical_event") or "").strip()
        source_book_norm = str(row.get("source_book") or "").strip()
        key = (
            row.get("method_id"),
            event_raw,
            inputs_norm,
            str(row.get("output_predicted") or "").strip(),
            str(row.get("output_actual") or "").strip(),
            row.get("accuracy_score"),
            source_book_norm,
        )
        if key in seen:
            continue
        seen.add(key)
        event_norm = _norm_case_event(event_raw)
        if event_norm and source_book_norm == "":
            near_key = (
                row.get("method_id"),
                event_norm,
                inputs_norm,
                row.get("accuracy_score"),
                source_book_norm,
            )
            slots = near_slots.setdefault(near_key, [])
            matched_slot = next(
                (slot for slot in slots if _shares_case_meaning(out[slot], row)),
                None,
            )
            if matched_slot is not None:
                if _case_richness_key(row) > _case_richness_key(out[matched_slot]):
                    out[matched_slot] = row
                continue
            slots.append(len(out))
        out.append(row)
    return out


_DROP_ALIAS_EXACT = frozenset({"day master"})
_DROP_TAG_EXACT = frozenset({"dataset", "hoang-tuan"})

_PUBLIC_CONCEPT_TITLE_ALIASES: dict[str, str] = {
    "Khổng Minh 7 cách phối hợp đánh giá người": "Khổng Minh 7 cách phối hợp đánh giá người — Hoàng Tuấn trích",
    "Cụm từ biểu tượng Hà Lạc": "Cụm từ biểu tượng Hà Lạc — Hoàng Tuấn dataset",
    "Số Mùa cụ thể (Xuân Phân/Hạ Chí/Thu Phân/Đông Chí)": "Số Mùa cụ thể — Hoàng Tuấn (Xuân Phân/Hạ Chí/Thu Phân/Đông Chí)",
    "ĐỨC NĂNG THẮNG SỐ": "ĐỨC NĂNG THẮNG SỐ — Hoàng Tuấn p37",
}


def resolve_public_concept_name(name: str) -> str:
    """Ánh xạ ngược tên hiển thị công khai đã chuẩn hóa về `canonical_vi` gốc trong SQLite."""
    return _PUBLIC_CONCEPT_TITLE_ALIASES.get(name.strip(), name)


def _strip_hoang_tuan_title_suffix(title: str) -> str:
    """Bỏ tên tác giả hiện đại '— Hoàng Tuấn...' khỏi tiêu đề khái niệm công khai (O(n))."""
    if "hoàng tuấn" not in title.lower():
        return title
    out = title
    for suf in (" — Hoàng Tuấn trích", " — Hoàng Tuấn p37", " — Hoàng Tuấn"):
        if suf in out:
            out = out.replace(suf, "")
    return re.sub(r"[ \t]{2,}", " ", out).strip()


def _should_drop_list_item(val: object, drop_exact: frozenset[str]) -> bool:
    if not isinstance(val, str):
        return False
    return _has_dev_trigger(val) or (bool(drop_exact) and val.strip().lower() in drop_exact)


def _clean_json_str_list(raw: object, *, drop_exact: frozenset[str] = frozenset()) -> object:
    if raw is None:
        return raw
    if isinstance(raw, list):
        return [x for x in raw if not _should_drop_list_item(x, drop_exact)]
    if isinstance(raw, str) and raw.startswith("["):
        try:
            parsed = json.loads(raw)
        except json.JSONDecodeError:
            return raw
        if isinstance(parsed, list):
            kept = [x for x in parsed if not _should_drop_list_item(x, drop_exact)]
            return json.dumps(kept, ensure_ascii=False)
    if isinstance(raw, str) and (
        _has_dev_trigger(raw) or (bool(drop_exact) and any(tok in raw.lower() for tok in drop_exact))
    ):
        if "," in raw or (bool(drop_exact) and raw.strip().lower() in drop_exact):
            kept = [p.strip() for p in raw.split(",") if p.strip() and not _should_drop_list_item(p, drop_exact)]
            return ", ".join(kept)
    return raw


_PRIVATE_FOUNDER_TOKENS = ("di ngôn", "đêm lạng sơn")


def is_public_wiki_concept(item: dict) -> bool:
    """Loại bỏ các mục ghi chú nội bộ/dev khỏi API công khai (giữ nguyên dữ liệu gốc trong DB)."""
    title = str(item.get("canonical_vi") or item.get("vi") or "")
    corpus = str(item.get("first_seen_corpus") or "")
    if _has_dev_trigger(title):
        return False
    note_blob = f"{item.get('short_note') or ''}\n{item.get('note') or ''}".lower()
    if any(tok in note_blob for tok in _PRIVATE_FOUNDER_TOKENS):
        return False
    if corpus.startswith("catalog-"):
        return False
    return True


def _has_passage_dev_trigger(text: str) -> bool:
    # Thu gọn khoảng trắng liên tiếp (O(n) ở tầng C) để regex nhiều nhánh không quét lặp 40k+ khoảng trắng.
    norm = " ".join(text.split())
    return _has_dev_trigger(norm) or bool(_PASSAGE_ONLY_DEV_RE.search(norm))


def _clean_mutated_line(line: str, trigger_fn=None) -> str:
    check = trigger_fn or _has_dev_trigger
    # Gỡ ghi chú ngoặc đơn (Iron Rule ...) theo thời gian tuyến tính trước khi tách câu
    s = _PAREN_IRON_RULE_RE.sub("", line)
    if check(s):
        kept_sents: list[str] = []
        for sent in _SENTENCE_SPLIT_RE.split(s):
            if not check(sent):
                kept_sents.append(sent)
                continue
            if ";" in sent:
                kept_parts = [p.strip() for p in sent.split(";") if p.strip() and not check(p)]
                if kept_parts:
                    joined = "; ".join(kept_parts)
                    if not joined.endswith((".", "!", "?")):
                        joined += "."
                    kept_sents.append(joined)
        s = " ".join(kept_sents).strip()
    if not s:
        return ""
    s = _strip_trailing_dangling_linear(s).strip(" -–—;,")
    # Cân bằng markdown ** nếu bị cắt dở
    if s.count("**") % 2 == 1:
        s = s.replace("**", "")
    # Cân bằng ngoặc đơn nếu còn dư '(' cuối câu hoặc ')' mồ côi
    if s.count("(") > s.count(")"):
        diff = s.count("(") - s.count(")")
        for _ in range(diff):
            idx = s.rfind("(")
            if idx != -1:
                s = (s[:idx] + s[idx + 1 :]).strip()
    s = re.sub(r"[ \t]{2,}", " ", s)
    s = _SPACE_BEFORE_PUNCT_RE.sub(r"\1", s)
    return s.strip()


def clean_public_concept_note(note: str | None, *, _trigger_fn=None) -> str:
    """Làm sạch ghi chú khái niệm theo thời gian tuyến tính O(n); giữ nguyên tuyệt đối các mục sạch."""
    if not note:
        return ""
    check = _trigger_fn or _has_dev_trigger
    raw = str(note)
    if _CROSS_REF_LABEL_RE.search(raw):
        raw = _CROSS_REF_LABEL_RE.sub(
            lambda m: "Tham chiếu" if m.group(0)[0].isupper() else "tham chiếu",
            raw,
        )
    if _PHASE_12_RE.search(raw) and _DAY_MASTER_RE.search(raw):
        raw = _PHASE_12_RE.sub(r"Giai đoạn \1.", raw)
        raw = _DAY_MASTER_RE.sub("Nhật Chủ", raw)
        raw = _SCORE_SENTENCE_RE.sub("", raw)
    if _trigger_fn is None:
        raw = _normalize_public_concept_text(raw)
    if not check(raw):
        return raw
    kept_lines: list[str] = []
    for line in raw.splitlines():
        if not check(line):
            kept_lines.append(line)
            continue
        cleaned = _clean_mutated_line(line, trigger_fn=check)
        if cleaned:
            kept_lines.append(cleaned)
    out = "\n".join(kept_lines)
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out.strip()


def clean_public_passage_text(text: str | None) -> str:
    """Làm sạch vết nội bộ trong đoạn trích sách trước khi trả ra đường công khai."""
    if not text:
        return ""
    s = _COMMENTATOR_PARADIGM_RE.sub(r"\1", str(text))
    return clean_public_concept_note(s, _trigger_fn=_has_passage_dev_trigger)


def _clean_public_passage_rows(rows: list[dict], limit: int) -> list[dict]:
    if limit <= 0:
        return []
    out: list[dict] = []
    seen_ids: set[object] = set()
    for raw_row in rows:
        pid = raw_row.get("passage_id")
        if pid is not None:
            if pid in seen_ids:
                continue
            seen_ids.add(pid)
        row = dict(raw_row)
        raw_text = row.get("raw_text")
        if raw_text is None:
            continue
        if isinstance(raw_text, str):
            row["raw_text"] = clean_public_passage_text(raw_text)
            if not row["raw_text"].strip():
                continue
        if isinstance(row.get("topic"), str) and _has_passage_dev_trigger(row["topic"]):
            row["topic"] = clean_public_passage_text(row["topic"])
        if isinstance(row.get("summary_50w"), str) and _has_passage_dev_trigger(row["summary_50w"]):
            row["summary_50w"] = clean_public_passage_text(row["summary_50w"])
        if row.get("concepts_mentioned") is not None:
            row["concepts_mentioned"] = _clean_json_str_list(row["concepts_mentioned"])
        out.append(row)
        if len(out) >= limit:
            break
    return out


def filter_public_concepts(items: list[dict]) -> list[dict]:
    out: list[dict] = []
    for item in items:
        if not is_public_wiki_concept(item):
            continue
        copy = dict(item)
        for title_field in ("canonical_vi", "vi"):
            if title_field in copy and isinstance(copy[title_field], str):
                cleaned_title = _strip_key_doc_bang_paren(copy[title_field])
                cleaned_title = _strip_dataset_title_suffix(cleaned_title)
                copy[title_field] = _strip_hoang_tuan_title_suffix(cleaned_title)
        had_primary = False
        cleaned_empty = False
        for field in ("short_note", "note"):
            if field in copy and isinstance(copy[field], str) and copy[field].strip():
                had_primary = True
                copy[field] = clean_public_concept_note(copy[field])
                if not copy[field].strip():
                    cleaned_empty = True
        if had_primary and cleaned_empty:
            continue
        for field in ("thuan_viet_giai", "han_viet_giai"):
            if field in copy and isinstance(copy[field], str):
                copy[field] = clean_public_concept_note(copy[field])
        if "paradigm" in str(copy.get("category") or "").lower():
            copy["category"] = "nguyên lý"
        elif isinstance(copy.get("category"), str) and copy["category"].lower().startswith("dataset-"):
            copy["category"] = copy["category"][len("dataset-"):]
        if "tags_json" in copy:
            copy["tags_json"] = _clean_json_str_list(copy["tags_json"], drop_exact=_DROP_TAG_EXACT)
        if "aliases" in copy:
            copy["aliases"] = _clean_json_str_list(copy["aliases"], drop_exact=_DROP_ALIAS_EXACT)
        if str(copy.get("school") or "").strip().lower() == "ha-lac-xuan-cang":
            continue
        blob_all = f"{copy.get('canonical_vi') or ''}\n{copy.get('vi') or ''}\n{copy.get('aliases') or ''}\n{copy.get('short_note') or ''}\n{copy.get('note') or ''}".lower()
        if (
            re.search(r"\bpbc\b", blob_all)
            or "xuân cang" in blob_all
            or any(
                bad in blob_all
                for bad in (
                    "tâm pháp/routing key",
                    "biên soạn bản tq hiện đại",
                    "sách số 2 của thầy",
                    "bản hiện đại thang hành dịch",
                )
            )
        ):
            continue
        copy.pop("corpora", None)
        copy.pop("first_seen_corpus", None)
        copy.pop("mentioned_in_passages", None)
        out.append(copy)
    return out


class WikiStore:
    def __init__(self, db_path: Path | str = _DB_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _init_schema(self):
        with self._conn() as conn:
            conn.executescript(_SCHEMA)
            self._migrate(conn)
            conn.commit()

    def _migrate(self, conn) -> None:
        """Idempotent migrations — keep store.py the single source of truth for
        schema and bring older DBs up to date (issue #19: category/corpora/school
        were used by extractors + queries but missing from the canonical schema)."""
        try:
            cols = {r[1] for r in conn.execute("PRAGMA table_info(concept_index)").fetchall()}
        except sqlite3.Error:
            return
        for col, col_def in (("category", "TEXT"), ("corpora", "TEXT"), ("school", "TEXT")):
            if col not in cols:
                try:
                    conn.execute(f"ALTER TABLE concept_index ADD COLUMN {col} {col_def}")
                except sqlite3.Error:
                    pass  # already added by a parallel run

        # FTS5 backfill (#18) — index rows that existed BEFORE the FTS tables were
        # added (triggers only catch new writes). External-content FTS5 must be
        # backfilled with the 'rebuild' command, and `count(*) FROM fts` reflects the
        # CONTENT table (never 0 when it has rows) — so guard with a one-time _meta flag.
        try:
            done = conn.execute(
                "SELECT value FROM _meta WHERE key='fts_backfilled_v1'"
            ).fetchone()
            if not done:
                for fts in ("passages_fts", "concept_fts"):
                    try:
                        conn.execute(f"INSERT INTO {fts}({fts}) VALUES('rebuild')")
                    except sqlite3.Error:
                        pass
                conn.execute(
                    "INSERT OR REPLACE INTO _meta(key, value) VALUES('fts_backfilled_v1', '1')"
                )
        except sqlite3.Error:
            pass

    @contextmanager
    def _conn(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        # Load sqlite-vec if present (#18 vector search). Optional: hosts without it
        # (e.g. prod) just use FTS5 — the vector path is only taken when both the
        # extension AND an embedder are available.
        try:
            import sqlite_vec

            conn.enable_load_extension(True)
            sqlite_vec.load(conn)
        except Exception:
            pass
        finally:
            try:
                conn.enable_load_extension(False)
            except Exception:
                pass
        try:
            yield conn
        finally:
            conn.close()

    # ─── Authors ───────────────────────────────────────────────────────────
    def upsert_author(self, a: Author) -> int:
        a.created_at = a.created_at or _now()
        with self._conn() as conn:
            cur = conn.execute(
                """INSERT INTO authors
                (name_vi, name_zh, tier_in_lineage, era, birth_year, death_year,
                 worldview_school, foundational_axioms, hermeneutic_style, works,
                 bio_summary, teachers, disciples, created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(name_vi, name_zh, tier_in_lineage) DO UPDATE SET
                    name_vi=excluded.name_vi,
                    era=excluded.era,
                    birth_year=excluded.birth_year,
                    death_year=excluded.death_year,
                    worldview_school=excluded.worldview_school,
                    foundational_axioms=excluded.foundational_axioms,
                    hermeneutic_style=excluded.hermeneutic_style,
                    bio_summary=excluded.bio_summary
                RETURNING author_id""",
                (
                    a.name_vi, a.name_zh, a.tier_in_lineage, a.era,
                    a.birth_year, a.death_year, a.worldview_school,
                    _enc(a.foundational_axioms), a.hermeneutic_style,
                    _enc(a.works), a.bio_summary,
                    _enc(a.teachers), _enc(a.disciples), a.created_at,
                ),
            )
            aid = cur.fetchone()[0]
            conn.commit()
            return aid

    def get_author(self, author_id: int) -> Optional[Author]:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT * FROM authors WHERE author_id=?", (author_id,)
            ).fetchone()
        if not row:
            return None
        return Author(
            author_id=row["author_id"],
            name_vi=row["name_vi"],
            name_zh=row["name_zh"] or "",
            tier_in_lineage=row["tier_in_lineage"],
            era=row["era"] or "",
            birth_year=row["birth_year"],
            death_year=row["death_year"],
            worldview_school=row["worldview_school"] or "",
            foundational_axioms=_dec(row["foundational_axioms"], []),
            hermeneutic_style=row["hermeneutic_style"] or "",
            works=_dec(row["works"], []),
            bio_summary=row["bio_summary"] or "",
            teachers=_dec(row["teachers"], []),
            disciples=_dec(row["disciples"], []),
            created_at=row["created_at"],
        )

    def list_authors(self) -> list[Author]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM authors ORDER BY tier_in_lineage, birth_year"
            ).fetchall()
        return [self.get_author(r["author_id"]) for r in rows]

    # ─── Works ─────────────────────────────────────────────────────────────
    def upsert_work(self, w: Work) -> int:
        w.created_at = w.created_at or _now()
        with self._conn() as conn:
            cur = conn.execute(
                """INSERT INTO works
                (author_id, title_vi, title_zh, year_composed, role, corpus_id,
                 is_canonical, notes, created_at)
                VALUES (?,?,?,?,?,?,?,?,?)
                RETURNING work_id""",
                (w.author_id, w.title_vi, w.title_zh, w.year_composed, w.role,
                 w.corpus_id, int(w.is_canonical), w.notes, w.created_at),
            )
            wid = cur.fetchone()[0]
            conn.commit()
            return wid

    def list_works(self, author_id: Optional[int] = None) -> list[dict]:
        target_names = sorted({
            _normalize_work_key(name)
            for name, _note in _WORK_AUTHOR_OVERRIDES_BY_CORPUS.values()
        })
        with self._conn() as conn:
            rows = conn.execute("SELECT * FROM works ORDER BY work_id").fetchall()
            author_ids_by_name: dict[str, int] = {}
            if target_names:
                for arow in conn.execute("SELECT author_id, name_vi FROM authors").fetchall():
                    key = _normalize_work_key(arow["name_vi"])
                    if key in target_names and key not in author_ids_by_name:
                        author_ids_by_name[key] = arow["author_id"]
        normalized = [
            normalize_work_row(dict(r), author_ids_by_name=author_ids_by_name)
            for r in rows
        ]
        if author_id is not None:
            return [w for w in normalized if w.get("author_id") == author_id]
        return normalized

    def list_case_studies(self) -> list[dict]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM case_studies ORDER BY case_id"
            ).fetchall()
        return dedupe_case_studies([dict(r) for r in rows])

    # ─── Methods ───────────────────────────────────────────────────────────
    def upsert_method(self, m: Method) -> int:
        m.created_at = m.created_at or _now()
        with self._conn() as conn:
            cur = conn.execute(
                """INSERT INTO methods
                (author_id, name_vi, name_zh, domain, inputs_required,
                 procedure_steps, output_format, source_passages, derived_from,
                 case_studies, confidence_baseline, notes, created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
                ON CONFLICT(name_zh, author_id) DO UPDATE SET
                    name_vi=excluded.name_vi,
                    domain=excluded.domain,
                    inputs_required=excluded.inputs_required,
                    procedure_steps=excluded.procedure_steps,
                    notes=excluded.notes
                RETURNING method_id""",
                (m.author_id, m.name_vi, m.name_zh, m.domain,
                 _enc(m.inputs_required), _enc(m.procedure_steps),
                 m.output_format, _enc(m.source_passages),
                 _enc(m.derived_from), _enc(m.case_studies),
                 m.confidence_baseline, m.notes, m.created_at),
            )
            mid = cur.fetchone()[0]
            conn.commit()
            return mid

    def list_methods(self, author_id: Optional[int] = None) -> list[dict]:
        sql = "SELECT * FROM methods"
        params: tuple = ()
        if author_id:
            sql += " WHERE author_id=?"
            params = (author_id,)
        with self._conn() as conn:
            rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]

    # ─── Passages ──────────────────────────────────────────────────────────
    def insert_passage(self, p: Passage) -> int:
        p.created_at = p.created_at or _now()
        with self._conn() as conn:
            cur = conn.execute(
                """INSERT INTO passages
                (author_id, corpus_id, page_start, page_end, raw_text, topic,
                 summary_50w, concepts_mentioned, related_passages, is_canonical,
                 created_at)
                VALUES (?,?,?,?,?,?,?,?,?,?,?)
                RETURNING passage_id""",
                (p.author_id, p.corpus_id, p.page_start, p.page_end, p.raw_text,
                 p.topic, p.summary_50w, _enc(p.concepts_mentioned),
                 _enc(p.related_passages), int(p.is_canonical), p.created_at),
            )
            pid = cur.fetchone()[0]
            conn.commit()
            return pid

    def list_passages(self, author_id: Optional[int] = None,
                      corpus_id: Optional[str] = None) -> list[dict]:
        sql = "SELECT * FROM passages WHERE 1=1"
        params: list = []
        if author_id:
            sql += " AND author_id=?"
            params.append(author_id)
        if corpus_id:
            sql += " AND corpus_id=?"
            params.append(corpus_id)
        sql += " ORDER BY corpus_id, page_start"
        with self._conn() as conn:
            rows = conn.execute(sql, tuple(params)).fetchall()
        return [dict(r) for r in rows]

    # ─── Full-text search (FTS5 — #18 Phase 1) ──────────────────────────────
    @staticmethod
    def _fts_query(text: str) -> str:
        """Turn free text into a safe FTS5 OR-query (quote each token, drop FTS
        operators) so user input never triggers a syntax error."""
        toks = re.findall(r"\w+", unicodedata.normalize("NFC", text or ""), flags=re.UNICODE)
        return " OR ".join(f'"{t}"' for t in toks if len(t) > 1)

    def search_passages(self, query: str, limit: int = 8,
                        corpus_id: Optional[str] = None) -> list[dict]:
        """Rank passages by FTS5 bm25 (un-deads the restored-book corpus). Returns
        the matched passage rows (best first). Empty query → []."""
        limit = int(limit)
        if limit <= 0:
            return []
        match = self._fts_query(query)
        if not match:
            return []
        sql = (
            "SELECT p.* FROM passages p "
            "JOIN passages_fts f ON p.passage_id = f.rowid "
            "WHERE passages_fts MATCH ?"
        )
        params: list = [match]
        if corpus_id:
            sql += " AND p.corpus_id = ?"
            params.append(corpus_id)
        sql += " ORDER BY rank LIMIT ?"
        params.append(limit)
        with self._conn() as conn:
            try:
                rows = conn.execute(sql, tuple(params)).fetchall()
            except sqlite3.OperationalError:
                like = f"%{unicodedata.normalize('NFC', query or '')}%"
                fb_sql = "SELECT * FROM passages WHERE (raw_text LIKE ? OR topic LIKE ?)"
                fb_params: list = [like, like]
                if corpus_id:
                    fb_sql += " AND corpus_id = ?"
                    fb_params.append(corpus_id)
                fb_sql += " LIMIT ?"
                fb_params.append(limit)
                rows = conn.execute(fb_sql, tuple(fb_params)).fetchall()
        return [dict(r) for r in rows]

    def search_concepts(self, query: str, limit: int = 20) -> list[dict]:
        """Rank concepts by FTS5 bm25 (replaces LIKE substring search)."""
        limit = int(limit)
        if limit <= 0:
            return []
        match = self._fts_query(query)
        if not match:
            return []
        with self._conn() as conn:
            try:
                rows = conn.execute(
                    "SELECT c.* FROM concept_index c "
                    "JOIN concept_fts f ON c.concept_id = f.rowid "
                    "WHERE concept_fts MATCH ? ORDER BY rank LIMIT ?",
                    (match, limit),
                ).fetchall()
            except sqlite3.OperationalError:
                like = f"%{unicodedata.normalize('NFC', query or '')}%"
                rows = conn.execute(
                    "SELECT * FROM concept_index WHERE canonical_vi LIKE ? "
                    "OR aliases LIKE ? OR short_note LIKE ? LIMIT ?",
                    (like, like, like, limit),
                ).fetchall()
        return [dict(r) for r in rows]

    # ─── Vector search (sqlite-vec + LM Studio embeddings — #18 Phase 2) ─────
    @staticmethod
    def _vec_available(conn) -> bool:
        try:
            conn.execute("SELECT vec_version()").fetchone()
            return True
        except sqlite3.Error:
            return False

    def ensure_vec_table(self, conn) -> bool:
        """Create the passages_vec vec0 table if sqlite-vec is loaded. Returns
        True if the vector table is usable."""
        if not self._vec_available(conn):
            return False
        from .embeddings import EMBED_DIM
        try:
            conn.execute(
                f"CREATE VIRTUAL TABLE IF NOT EXISTS passages_vec "
                f"USING vec0(passage_id INTEGER PRIMARY KEY, embedding FLOAT[{EMBED_DIM}])"
            )
            return True
        except sqlite3.Error:
            return False

    def backfill_embeddings(self, batch: int = 64, limit: int | None = None) -> dict:
        """Embed passages that lack a vector (via the configured embedder) and store
        them in passages_vec. One-time/local op (needs an embedder, e.g. LM Studio).
        Idempotent: only embeds passages not already in passages_vec."""
        from .embeddings import embed_texts, is_available
        if not is_available():
            return {"status": "no_embedder", "embedded": 0}
        with self._conn() as conn:
            if not self.ensure_vec_table(conn):
                return {"status": "no_sqlite_vec", "embedded": 0}
            sql = (
                "SELECT p.passage_id, p.raw_text FROM passages p "
                "LEFT JOIN passages_vec v ON v.passage_id = p.passage_id "
                "WHERE v.passage_id IS NULL AND p.raw_text != '' ORDER BY p.passage_id"
            )
            if limit:
                sql += f" LIMIT {int(limit)}"
            todo = conn.execute(sql).fetchall()
            done = 0
            for i in range(0, len(todo), batch):
                chunk = todo[i:i + batch]
                vecs = embed_texts([r["raw_text"][:2000] for r in chunk])
                if not vecs:
                    break
                for row, vec in zip(chunk, vecs):
                    conn.execute(
                        "INSERT OR REPLACE INTO passages_vec(passage_id, embedding) VALUES (?, ?)",
                        (row["passage_id"], json.dumps(vec)),
                    )
                conn.commit()
                done += len(chunk)
        return {"status": "ok", "embedded": done, "remaining": len(todo) - done}

    def search_passages_hybrid(self, query: str, limit: int = 8,
                               corpus_id: Optional[str] = None, k_rrf: int = 60) -> list[dict]:
        """Hybrid retrieval: FTS5 (bm25) + vector KNN fused with Reciprocal Rank
        Fusion. Falls back to FTS5-only when no embedder / no sqlite-vec / no
        vectors (e.g. on the prod VPS)."""
        if limit <= 0:
            return []
        fts_hits = self.search_passages(query, limit=limit * 2, corpus_id=corpus_id)
        # Vector leg — only if embedder + sqlite-vec + vectors are all present.
        vec_ids: list[int] = []
        try:
            from .embeddings import embed_one
            qvec = embed_one(query)
            if qvec is not None:
                with self._conn() as conn:
                    if self._vec_available(conn):
                        rows = conn.execute(
                            "SELECT passage_id FROM passages_vec "
                            "WHERE embedding MATCH ? ORDER BY distance LIMIT ?",
                            (json.dumps(qvec), limit * 2),
                        ).fetchall()
                        vec_ids = [r["passage_id"] for r in rows]
        except sqlite3.Error:
            vec_ids = []
        except Exception:
            vec_ids = []
        if not vec_ids:
            return _clean_public_passage_rows(fts_hits, limit)
        # RRF fuse: score = Σ 1/(k + rank) across both rankings.
        scores: dict[int, float] = {}
        fts_ids = [h["passage_id"] for h in fts_hits]
        for rank, pid in enumerate(fts_ids):
            scores[pid] = scores.get(pid, 0.0) + 1.0 / (k_rrf + rank + 1)
        for rank, pid in enumerate(vec_ids):
            scores[pid] = scores.get(pid, 0.0) + 1.0 / (k_rrf + rank + 1)
        top_ids = sorted(scores, key=lambda p: scores[p], reverse=True)
        by_id = {h["passage_id"]: h for h in fts_hits}
        missing = [pid for pid in top_ids if pid not in by_id]
        if missing:
            with self._conn() as conn:
                qs = ",".join("?" * len(missing))
                for r in conn.execute(
                    f"SELECT * FROM passages WHERE passage_id IN ({qs})", tuple(missing)
                ).fetchall():
                    by_id[r["passage_id"]] = dict(r)
        return _clean_public_passage_rows(
            [by_id[pid] for pid in top_ids if pid in by_id], limit
        )

    # ─── Concept index ─────────────────────────────────────────────────────
    def upsert_concept(self, c: ConceptIndex) -> int:
        c.created_at = c.created_at or _now()
        with self._conn() as conn:
            # Dedup by canonical_vi (a concept is identified by its Vietnamese name),
            # NOT by the (canonical_zh, canonical_vi) pair — otherwise the auto-extractor
            # stub ("", "Cự Môn") and a later manual ("巨門", "Cự Môn") become 2 rows (#19).
            existing = conn.execute(
                "SELECT concept_id, canonical_zh FROM concept_index WHERE canonical_vi=?",
                (c.canonical_vi,),
            ).fetchone()
            if existing:
                cid = existing["concept_id"]
                new_zh = c.canonical_zh or existing["canonical_zh"] or ""
                try:
                    conn.execute(
                        """UPDATE concept_index
                           SET canonical_zh=?, aliases=?,
                               short_note=COALESCE(?, short_note)
                           WHERE concept_id=?""",
                        (new_zh, _enc(c.aliases), c.short_note, cid),
                    )
                    conn.commit()
                except sqlite3.IntegrityError:
                    # A row with the enriched (zh, vi) pair already exists — keep the
                    # existing match rather than creating/duplicating.
                    pass
                return cid
            cur = conn.execute(
                """INSERT INTO concept_index
                (canonical_vi, canonical_zh, aliases, mentioned_in_passages,
                 short_note, first_seen_corpus, first_seen_page, created_at)
                VALUES (?,?,?,?,?,?,?,?)
                RETURNING concept_id""",
                (c.canonical_vi, c.canonical_zh, _enc(c.aliases),
                 _enc(c.mentioned_in_passages), c.short_note,
                 c.first_seen_corpus, c.first_seen_page, c.created_at),
            )
            cid = cur.fetchone()[0]
            conn.commit()
            return cid

    def list_concepts(self, *, public_only: bool = False) -> list[dict]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM concept_index ORDER BY canonical_vi"
            ).fetchall()
        items = [dict(r) for r in rows]
        if not public_only:
            return items
        return filter_public_concepts(items)

    def append_concept_passage(self, concept_id: int, passage_id: int):
        """Append passage_id to concept's mentioned_in_passages list."""
        with self._conn() as conn:
            row = conn.execute(
                "SELECT mentioned_in_passages FROM concept_index WHERE concept_id=?",
                (concept_id,),
            ).fetchone()
            if not row:
                return
            current = _dec(row["mentioned_in_passages"], [])
            if passage_id not in current:
                current.append(passage_id)
                conn.execute(
                    "UPDATE concept_index SET mentioned_in_passages=? WHERE concept_id=?",
                    (_enc(current), concept_id),
                )
                conn.commit()

    # ─── Stats ─────────────────────────────────────────────────────────────
    def stats(self) -> dict:
        with self._conn() as conn:
            return {
                "authors": conn.execute("SELECT COUNT(*) FROM authors").fetchone()[0],
                "works": conn.execute("SELECT COUNT(*) FROM works").fetchone()[0],
                "passages": conn.execute("SELECT COUNT(*) FROM passages").fetchone()[0],
                "methods": conn.execute("SELECT COUNT(*) FROM methods").fetchone()[0],
                "case_studies": conn.execute("SELECT COUNT(*) FROM case_studies").fetchone()[0],
                "predictions": conn.execute("SELECT COUNT(*) FROM predictions").fetchone()[0],
                "concepts": conn.execute("SELECT COUNT(*) FROM concept_index").fetchone()[0],
            }


_store: Optional[WikiStore] = None


def get_store() -> WikiStore:
    global _store
    if _store is None:
        _store = WikiStore()
    return _store

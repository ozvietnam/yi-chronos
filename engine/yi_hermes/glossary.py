"""YI-Hermes Glossary — Vietnamese terminology dictionary across 7 modules.

Source: data/yi_hermes/glossary_seed.json (hand-curated, ~50 canonical terms).
Auto-extraction (Phase 1.5) will scan code + Persona prompts for additional terms.

Storage: SQLite for fast indexed search + user edits.
Default content loaded from seed JSON on first call.
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import asdict, dataclass
from pathlib import Path
from threading import Lock


_DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "yi_hermes" / "glossary.sqlite3"
_SEED_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "yi_hermes" / "glossary_seed.json"


@dataclass(frozen=True)
class GlossaryTerm:
    term_vi: str
    term_zh: str
    module: str
    short_def: str
    long_def: str
    example: str = ""
    see_also: list[str] | None = None

    def to_dict(self) -> dict:
        d = asdict(self)
        if d["see_also"] is None:
            d["see_also"] = []
        return d


_lock = Lock()


def _ensure_db() -> None:
    _DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(_DB_PATH) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS terms (
                term_vi TEXT PRIMARY KEY,
                term_zh TEXT,
                module TEXT,
                short_def TEXT NOT NULL,
                long_def TEXT NOT NULL,
                example TEXT,
                see_also TEXT,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )"""
        )
        # Index for fuzzy substring search.
        conn.execute("CREATE INDEX IF NOT EXISTS idx_terms_module ON terms(module)")


def _seed_if_empty() -> int:
    """Load seed JSON into DB if empty. Returns count of seeded terms."""
    _ensure_db()
    with sqlite3.connect(_DB_PATH) as conn:
        existing = conn.execute("SELECT COUNT(*) FROM terms").fetchone()[0]
        if existing > 0:
            return 0

    if not _SEED_PATH.exists():
        return 0

    seed = json.loads(_SEED_PATH.read_text(encoding="utf-8"))
    count = 0
    with _lock, sqlite3.connect(_DB_PATH) as conn:
        for t in seed.get("terms", []):
            try:
                conn.execute(
                    """INSERT INTO terms
                    (term_vi, term_zh, module, short_def, long_def, example, see_also)
                    VALUES (?, ?, ?, ?, ?, ?, ?)""",
                    (
                        t["term_vi"],
                        t.get("term_zh", ""),
                        t["module"],
                        t["short_def"],
                        t["long_def"],
                        t.get("example", ""),
                        json.dumps(t.get("see_also", []), ensure_ascii=False),
                    ),
                )
                count += 1
            except sqlite3.IntegrityError:
                # Duplicate term_vi — skip.
                continue
    return count


def _row_to_term(row: tuple) -> GlossaryTerm:
    see_also_raw = row[6] or "[]"
    try:
        see_also = json.loads(see_also_raw)
    except json.JSONDecodeError:
        see_also = []
    return GlossaryTerm(
        term_vi=row[0],
        term_zh=row[1] or "",
        module=row[2],
        short_def=row[3],
        long_def=row[4],
        example=row[5] or "",
        see_also=see_also,
    )


class GlossaryStore:
    """Public CRUD + search interface."""

    def __init__(self):
        _ensure_db()
        _seed_if_empty()

    def list_all(self, module: str | None = None) -> list[GlossaryTerm]:
        with sqlite3.connect(_DB_PATH) as conn:
            if module:
                rows = conn.execute(
                    "SELECT term_vi, term_zh, module, short_def, long_def, example, see_also "
                    "FROM terms WHERE module=? ORDER BY term_vi",
                    (module,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT term_vi, term_zh, module, short_def, long_def, example, see_also "
                    "FROM terms ORDER BY module, term_vi"
                ).fetchall()
        return [_row_to_term(r) for r in rows]

    def get(self, term_vi: str) -> GlossaryTerm | None:
        with sqlite3.connect(_DB_PATH) as conn:
            row = conn.execute(
                "SELECT term_vi, term_zh, module, short_def, long_def, example, see_also "
                "FROM terms WHERE term_vi=?",
                (term_vi,),
            ).fetchone()
        return _row_to_term(row) if row else None

    def search(self, query: str, limit: int = 30) -> list[GlossaryTerm]:
        """Fuzzy search by Vietnamese name or short_def (LIKE %query%)."""
        q = f"%{query}%"
        with sqlite3.connect(_DB_PATH) as conn:
            rows = conn.execute(
                """SELECT term_vi, term_zh, module, short_def, long_def, example, see_also
                   FROM terms
                   WHERE term_vi LIKE ? OR short_def LIKE ? OR long_def LIKE ?
                   ORDER BY
                     CASE WHEN term_vi LIKE ? THEN 0 ELSE 1 END,
                     term_vi
                   LIMIT ?""",
                (q, q, q, q, limit),
            ).fetchall()
        return [_row_to_term(r) for r in rows]

    def upsert(self, term: GlossaryTerm) -> None:
        """Insert or update."""
        with _lock, sqlite3.connect(_DB_PATH) as conn:
            conn.execute(
                """INSERT INTO terms
                (term_vi, term_zh, module, short_def, long_def, example, see_also)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(term_vi) DO UPDATE SET
                  term_zh=excluded.term_zh,
                  module=excluded.module,
                  short_def=excluded.short_def,
                  long_def=excluded.long_def,
                  example=excluded.example,
                  see_also=excluded.see_also,
                  updated_at=CURRENT_TIMESTAMP""",
                (
                    term.term_vi, term.term_zh, term.module,
                    term.short_def, term.long_def, term.example,
                    json.dumps(term.see_also or [], ensure_ascii=False),
                ),
            )

    def delete(self, term_vi: str) -> bool:
        with _lock, sqlite3.connect(_DB_PATH) as conn:
            cur = conn.execute("DELETE FROM terms WHERE term_vi=?", (term_vi,))
            return cur.rowcount > 0

    def count(self) -> int:
        with sqlite3.connect(_DB_PATH) as conn:
            return conn.execute("SELECT COUNT(*) FROM terms").fetchone()[0]

    def modules_summary(self) -> dict[str, int]:
        with sqlite3.connect(_DB_PATH) as conn:
            rows = conn.execute(
                "SELECT module, COUNT(*) FROM terms GROUP BY module ORDER BY 2 DESC"
            ).fetchall()
        return {r[0]: r[1] for r in rows}


_PUBLIC_GLOSSARY_REPLACEMENTS: tuple[tuple[str, str], ...] = (
    ("Pattern / khuôn cách của lá số", "Khuôn cách của lá số"),
    ("Pattern lá số", "Khuôn cách lá số"),
    (" (còn gọi Day Master)", ""),
    ("Day Master ", "Nhật chủ "),
    ("đỉnh phase / điểm uốn", "giai đoạn then chốt / điểm uốn"),
    ("Một đơn vị phase trong chuỗi Liên Hoa", "Một đơn vị chặng thời gian trong chuỗi Liên Hoa"),
    ("là 1 phase,", "là 1 chặng,"),
    ("6 đơn quái tagged lục thân", "6 đơn quái gắn nhãn lục thân"),
    ("framework Tượng-Số-Lý-Chiêm", "khung Tượng–Số–Lý–Chiêm"),
    ("là layer 'bản chất tinh thần'", "là tầng 'bản chất tinh thần'"),
    ("overlay lên natal chart", "chồng lên lá số gốc"),
    ("vào natal chart", "vào lá số gốc"),
    ("transit (real-time astronomy)", "hành tinh quá cảnh (thiên văn thời gian thực)"),
    (
        "Transit từ Saturn/Uranus/Neptune/Pluto là 'major life events'",
        "Hành tinh quá cảnh từ Thổ/Thiên Vương/Hải Vương/Diêm Vương thường gắn với những bước ngoặt lớn",
    ),
    ("(real-time)", "(thời gian thực)"),
    ("tạo aspect với vị trí natal", "tạo góc chiếu với vị trí gốc"),
    ("tác động lên natal", "tác động lên lá số gốc"),
    ("5 aspect chính:", "5 góc chiếu chính:"),
    ("Aspects định tâm lý", "Các góc chiếu phác họa tâm lý"),
    ("Day stem", "Can ngày"),
    ("Secondary progressions:", "Tiến vận thứ cấp:"),
    ("progressions là ", "tiến vận là "),
    ("Conjunction (0°", "Hội hợp (0°"),
    ("Sextile (60°", "Lục hợp (60°"),
    ("Square (90°", "Vuông góc (90°"),
    ("Trine (120°", "Tam hợp (120°"),
    ("Opposition (180°", "Đối xung (180°"),
    ("Saturn return", "Chu kỳ Thổ Tinh quay lại"),
    ("Uranus opposition", "Thiên Vương đối xung"),
    ("Sun trine Jupiter", "Mặt Trời tam hợp Mộc Tinh"),
    ("Sun square Saturn", "Mặt Trời vuông góc Thổ Tinh"),
)
_PUBLIC_TERM_LABELS_VI: dict[str, str] = {
    "Aspect": "Góc chiếu",
    "Progressions": "Tiến vận",
    "Transit": "Quá cảnh",
    "Natal chart": "Lá số gốc",
    "Solar return": "Hồi quy Mặt Trời",
}
_PUBLIC_TERM_LABELS_RAW: dict[str, str] = {
    vi.casefold(): raw for raw, vi in _PUBLIC_TERM_LABELS_VI.items()
}


def public_term_label(term_vi: str) -> str:
    """Trả nhãn tiếng Việt công khai cho `term_vi` / `see_also`."""
    return _PUBLIC_TERM_LABELS_VI.get(term_vi, term_vi)


def resolve_public_glossary_key(term_vi: str) -> str:
    """Ánh xạ ngược nhãn tiếng Việt công khai (không phân biệt hoa/thường) về khóa gốc trong SQLite."""
    return _PUBLIC_TERM_LABELS_RAW.get(term_vi.strip().casefold(), term_vi)


def expand_public_glossary_queries(query: str) -> list[str]:
    """Trả danh sách truy vấn gồm `query` gốc và các khóa gốc SQLite có nhãn Việt khớp chuỗi con."""
    q_clean = query.strip()
    if not q_clean:
        return []
    q_cf = q_clean.casefold()
    out = [q_clean]
    if len(q_cf) < 2:
        return out
    for raw, vi in _PUBLIC_TERM_LABELS_VI.items():
        if q_cf in vi.casefold() and raw not in out:
            out.append(raw)
    return out


def _clean_public_glossary_text(text: str) -> str:
    out = text
    for old, new in _PUBLIC_GLOSSARY_REPLACEMENTS:
        if old in out:
            out = out.replace(old, new)
    return out


def clean_public_glossary_dict(entry: dict) -> dict:
    """Làm sạch thuật ngữ tiếng Anh kỹ thuật ở bản đọc công khai (không sửa DB gốc)."""
    cleaned = dict(entry)
    tv = cleaned.get("term_vi")
    if isinstance(tv, str):
        cleaned["term_vi"] = public_term_label(tv)
    sa = cleaned.get("see_also")
    if isinstance(sa, list):
        cleaned["see_also"] = [public_term_label(x) if isinstance(x, str) else x for x in sa]
    for field in ("short_def", "long_def", "example"):
        val = cleaned.get(field)
        if isinstance(val, str):
            cleaned[field] = _clean_public_glossary_text(val)
    return cleaned


_store: GlossaryStore | None = None


def get_glossary_store() -> GlossaryStore:
    global _store
    if _store is None:
        _store = GlossaryStore()
    return _store

"""API endpoints cho atomization — PIKE-RAG inspired.

Endpoints:
- POST /api/atomization/decompose — Algorithm 1 wrap engine v3/v4
- GET  /api/atomization/atom/search — FTS5 search atomic_questions
- GET  /api/atomization/atom/{atom_id} — fetch full atom + chunk
- GET  /api/atomization/stats — DB stats (chunks, atoms, classifications)
- POST /api/atomization/verify/{atom_id} — founder verify atom (1=correct, -1=wrong)
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Body, Depends, HTTPException, Path as FPath, Query
from pydantic import BaseModel, Field, StrictInt

from api.auth import require_owner

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data" / "yi_wiki" / "wiki.sqlite3"

# OWNER-ONLY: workbench atomization + verify atoms sửa wiki (founder_verified +
# confidence). Trước đây CHƯA gate → ai cũng đổi/đọc được. Gate cả router (frontend
# chưa dùng namespace này nên không vỡ gì). 2026-06-26.
router = APIRouter(prefix="/api/atomization", tags=["atomization"],
                   dependencies=[Depends(require_owner)])


# ─── Schemas ─────────────────────────────────────────────────────
class DecomposeRequest(BaseModel):
    query: str
    la_so: dict[str, Any] | None = None
    school: str | None = None
    max_iter: int = Field(default=5, ge=1, le=10)


class DecomposeResponse(BaseModel):
    query: str
    answer: str | None
    rationale: str | None
    citations: list[dict]
    n_atoms_chosen: int
    trajectory: list[dict]
    duration_sec: float
    total_tokens: int
    error: str | None = None


class AtomSummary(BaseModel):
    atom_id: int
    question: str
    source_book: str
    page_start: int
    page_end: int
    from_category: str | None
    subject_identifiers: dict
    confidence: float
    founder_verified: int


class StatsResponse(BaseModel):
    n_chunks: int
    n_classifications: int
    n_atomic_questions: int
    n_extraction_runs: int
    by_book: dict[str, int]
    by_archetype: dict[str, int]
    by_format: dict[str, int]
    founder_verified_count: int
    founder_rejected_count: int


# ─── Helpers ─────────────────────────────────────────────────────
def _open_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ─── Endpoints ───────────────────────────────────────────────────
@router.post("/decompose", response_model=DecomposeResponse)
def decompose(req: DecomposeRequest) -> DecomposeResponse:
    """Algorithm 1 — wrap engine v3/v4 via retriever + LLM orchestration."""
    # Lazy import to avoid startup overhead
    from engine.atomization.decomposer import KnowledgeAwareDecomposer

    decomposer = KnowledgeAwareDecomposer(max_iter=req.max_iter)
    result = decomposer.decompose(
        user_query=req.query, la_so=req.la_so, school=req.school,
    )
    return DecomposeResponse(
        query=result.user_query,
        answer=result.answer,
        rationale=result.rationale,
        citations=result.citations,
        n_atoms_chosen=len(result.chosen_atoms),
        trajectory=result.trajectory,
        duration_sec=result.duration_sec,
        total_tokens=result.total_tokens,
        error=result.error,
    )


@router.get("/atom/search", response_model=list[AtomSummary])
def atom_search(
    q: str = Query(..., description="search query"),
    limit: int = Query(default=20, ge=1, le=100),
    school: str | None = Query(default=None, description="filter by book/school"),
) -> list[AtomSummary]:
    """FTS5 search atomic_questions."""
    from engine.atomization.retriever import ChunkAtomRetriever

    retriever = ChunkAtomRetriever()
    hits = retriever.search_atom_fts(q, limit=limit, school=school)
    return [
        AtomSummary(
            atom_id=h.atom_id,
            question=h.atom_question,
            source_book=h.source_book,
            page_start=h.page_start,
            page_end=h.page_end,
            from_category=h.from_category,
            subject_identifiers=h.subject_identifiers,
            confidence=h.confidence,
            founder_verified=h.founder_verified,
        )
        for h in hits
    ]


@router.get("/atom/{atom_id}")
def atom_detail(atom_id: int) -> dict:
    """Fetch full atom + linked chunk + classification."""
    conn = _open_db()
    try:
        row = conn.execute(
            """SELECT aq.*, c.text as chunk_text, c.book_corpus_id, c.page_start, c.page_end,
                      cc.is_chu_the, cc.is_cong_thuc, cc.is_luan_giai, cc.is_to_hop, cc.is_kinh_nghiem,
                      cc.format_style, cc.knowledge_categories_json
               FROM atomic_questions aq
               JOIN chunks_v2 c ON c.chunk_id = aq.chunk_id
               LEFT JOIN chunk_classifications cc ON cc.cc_id = aq.cc_id
               WHERE aq.atom_id = ?""",
            (atom_id,),
        ).fetchone()
        if not row:
            raise HTTPException(404, f"Atom {atom_id} not found")
        d = dict(row)
        # Parse JSON fields
        for k in ("subject_identifiers", "knowledge_categories_json"):
            if d.get(k):
                try:
                    d[k] = json.loads(d[k])
                except json.JSONDecodeError:
                    pass
        return d
    finally:
        conn.close()


@router.get("/stats", response_model=StatsResponse)
def stats() -> StatsResponse:
    """DB stats for atomization tables."""
    conn = _open_db()
    try:
        n_chunks = conn.execute("SELECT COUNT(*) FROM chunks_v2").fetchone()[0]
        n_cc = conn.execute("SELECT COUNT(*) FROM chunk_classifications").fetchone()[0]
        n_atoms = conn.execute("SELECT COUNT(*) FROM atomic_questions").fetchone()[0]
        n_runs = conn.execute("SELECT COUNT(*) FROM extraction_runs").fetchone()[0]

        by_book = dict(conn.execute(
            "SELECT book_corpus_id, COUNT(*) FROM chunks_v2 GROUP BY book_corpus_id"
        ).fetchall())
        by_archetype = {
            "chu_the": conn.execute("SELECT COUNT(*) FROM chunk_classifications WHERE is_chu_the=1").fetchone()[0],
            "cong_thuc": conn.execute("SELECT COUNT(*) FROM chunk_classifications WHERE is_cong_thuc=1").fetchone()[0],
            "luan_giai": conn.execute("SELECT COUNT(*) FROM chunk_classifications WHERE is_luan_giai=1").fetchone()[0],
            "to_hop": conn.execute("SELECT COUNT(*) FROM chunk_classifications WHERE is_to_hop=1").fetchone()[0],
            "kinh_nghiem": conn.execute("SELECT COUNT(*) FROM chunk_classifications WHERE is_kinh_nghiem=1").fetchone()[0],
        }
        by_format = dict(conn.execute(
            "SELECT COALESCE(format_style, '(unknown)'), COUNT(*) FROM chunk_classifications GROUP BY format_style"
        ).fetchall())
        n_verified = conn.execute("SELECT COUNT(*) FROM atomic_questions WHERE founder_verified=1").fetchone()[0]
        n_rejected = conn.execute("SELECT COUNT(*) FROM atomic_questions WHERE founder_verified=-1").fetchone()[0]

        return StatsResponse(
            n_chunks=n_chunks,
            n_classifications=n_cc,
            n_atomic_questions=n_atoms,
            n_extraction_runs=n_runs,
            by_book=by_book,
            by_archetype=by_archetype,
            by_format=by_format,
            founder_verified_count=n_verified,
            founder_rejected_count=n_rejected,
        )
    finally:
        conn.close()


_SQLITE_INT64_MAX = (1 << 63) - 1
_VERIFY_BULK_MAX = 500


@router.post("/verify/{atom_id}")
def verify_atom(
    atom_id: int = FPath(..., ge=1, le=_SQLITE_INT64_MAX),
    verdict: int = Query(..., ge=-1, le=1),
) -> dict:
    """Founder verify atom. verdict: 1=correct, -1=wrong, 0=reset."""
    conn = _open_db()
    try:
        cur = conn.execute(
            "UPDATE atomic_questions SET founder_verified=?, confidence=? WHERE atom_id=?",
            (verdict, 0.98 if verdict == 1 else (0.0 if verdict == -1 else 0.85), atom_id),
        )
        if cur.rowcount == 0:
            raise HTTPException(404, f"Atom {atom_id} not found")
        conn.commit()
        return {"atom_id": atom_id, "verdict": verdict, "updated": True}
    finally:
        conn.close()


# ═══════════════════════════════════════════════════════════════════
# WORKBENCH endpoints — section-aware research project
# Theo nguyên tắc anh đặt 2026-06-09: từng section, không nhảy
# ═══════════════════════════════════════════════════════════════════

class SectionSummary(BaseModel):
    id: str
    title: str
    page_start: int
    page_end: int
    n_pages: int
    stars: list[str] = []
    palaces: list[str] = []
    # Progress
    n_chunks: int = 0
    n_classifications: int = 0
    n_atoms: int = 0
    n_commentaries: int = 0
    n_verified: int = 0
    n_rejected: int = 0
    n_disputed: int = 0
    status: str = "todo"  # 'todo' | 'in_progress' | 'done' | 'verified'


_PAGE_BUCKET_PREFIX = "__pages_"
_PAGE_BUCKET_SIZE = 20
_DISPUTED_GHIM_SET = ("khong_thay", "mat_neo", "rong")
_DISPUTED_GHIM_SQL = "(" + ", ".join(f"'{g}'" for g in _DISPUTED_GHIM_SET) + ")"
_SAFE_PAGE_SQL = "CASE WHEN COALESCE(c.page_start, 0) < 1 THEN 1 ELSE c.page_start END"
_BUCKET_START_SQL = f"(({_SAFE_PAGE_SQL} - 1) / ?) * ? + 1"


def _safe_book_dir(book: str) -> Path | None:
    if not book or "/" in book or "\\" in book or "\x00" in book or book in (".", ".."):
        return None
    base = (PROJECT_ROOT / "data" / "restored_books").resolve()
    cand = (base / book).resolve()
    if not cand.is_relative_to(base):
        return None
    return cand


def _table_exists(conn: sqlite3.Connection, table_name: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table_name,)
    ).fetchone()
    return row is not None


def _parse_json_manifest(book: str) -> dict | None:
    bdir = _safe_book_dir(book)
    if bdir is None:
        return None
    path = bdir / "manifest.json"
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, json.JSONDecodeError):
        return None


def _classify_license_scope(json_meta: dict | None) -> tuple[str, bool]:
    """Tách vách bản quyền: PUBLIC-DOMAIN (có SPDX rõ ràng) vs NOI-BO (mặc định fail-closed)."""
    if json_meta:
        spdx = str(json_meta.get("source_license_spdx") or "").strip().upper()
        if json_meta.get("public_domain") is True and spdx == "PUBLIC-DOMAIN":
            return "PUBLIC-DOMAIN", True
    return "NOI-BO", False


def _parse_page_bucket(section_id: str) -> tuple[int, int] | None:
    if not section_id.startswith(_PAGE_BUCKET_PREFIX):
        return None
    parts = section_id[len(_PAGE_BUCKET_PREFIX):].split("_")
    if len(parts) != 2 or not parts[0].isdigit() or not parts[1].isdigit():
        return None
    return int(parts[0]), int(parts[1])


def _parse_manifest(book: str) -> list[dict]:
    """Inline parser cho manifest.yaml."""
    import re
    bdir = _safe_book_dir(book)
    if bdir is None:
        return []
    path = bdir / "manifest.yaml"
    if not path.exists():
        return []
    RE_ID = re.compile(r'^\s*-\s*id:\s*"([^"]+)"\s*$')
    RE_FIELD = re.compile(r'^\s*(\w+):\s*(.*)$')

    sections = []
    current: dict = {}
    in_sec = False
    for line in path.read_text(encoding="utf-8").split("\n"):
        if line.strip() == "sections:":
            in_sec = True
            continue
        if not in_sec:
            continue
        m_id = RE_ID.match(line)
        if m_id:
            if current:
                sections.append(current)
            current = {"id": m_id.group(1)}
            continue
        if not current:
            continue
        m = RE_FIELD.match(line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if key == "id":
                continue
            if val.startswith('"') and val.endswith('"'):
                val = val[1:-1]
            elif val.startswith("[") and val.endswith("]"):
                val = re.findall(r'"([^"]*)"', val)
            elif val.isdigit():
                val = int(val)
            current[key] = val
    if current:
        sections.append(current)
    return sections


def _orphan_section_sql(known_ids: set[str], col: str = "aq.section_id") -> tuple[str, list[str]]:
    if not known_ids:
        return "1=1", []
    # Lưu ý: các id hợp lệ trong manifest.yaml đều có thể chứa khoảng trắng/chữ/số -> dùng ? bind params
    ordered = sorted(known_ids)
    ph = ", ".join("?" for _ in ordered)
    return f"({col} IS NULL OR {col} = '' OR {col} NOT IN ({ph}))", ordered


@router.get("/books")
def list_books(include_pd_catalog: bool = Query(default=True)) -> list[dict]:
    """Liệt kê trọn 23+ nguồn trong DB (gồm cả nguồn chưa có manifest.yaml) + sách PD manifest.json."""
    base = PROJECT_ROOT / "data" / "restored_books"
    db_counts: dict[str, dict] = {}
    conn = _open_db()
    try:
        for row in conn.execute("""
            SELECT c.book_corpus_id AS book,
                   COUNT(DISTINCT c.chunk_id) AS n_chunks,
                   COUNT(DISTINCT aq.atom_id) AS n_atoms,
                   COUNT(DISTINCT CASE WHEN aq.founder_verified = 1 THEN aq.atom_id END) AS n_verified,
                   COUNT(DISTINCT CASE WHEN aq.founder_verified = -1 THEN aq.atom_id END) AS n_rejected,
                   COUNT(DISTINCT CASE WHEN c.section_id IS NULL OR c.section_id = '' THEN c.chunk_id END) AS n_unassigned_chunks
            FROM chunks_v2 c
            LEFT JOIN atomic_questions aq ON aq.chunk_id = c.chunk_id
            GROUP BY c.book_corpus_id
        """).fetchall():
            db_counts[row["book"]] = dict(row)
        has_ghim = _table_exists(conn, "atom_ghim")
        disputed_by_book: dict[str, int] = {}
        if has_ghim:
            for row in conn.execute(f"""
                SELECT c.book_corpus_id AS book, COUNT(DISTINCT aq.atom_id) AS n_disp
                FROM atomic_questions aq
                JOIN chunks_v2 c ON c.chunk_id = aq.chunk_id
                LEFT JOIN atom_ghim g ON g.atom_id = aq.atom_id
                WHERE aq.founder_verified = -1 OR g.ghim IN {_DISPUTED_GHIM_SQL}
                GROUP BY c.book_corpus_id
            """).fetchall():
                disputed_by_book[row["book"]] = int(row["n_disp"])

        all_ids = set(db_counts.keys())
        if base.exists():
            for book_dir in base.iterdir():
                if not book_dir.is_dir():
                    continue
                if (book_dir / "manifest.yaml").exists():
                    all_ids.add(book_dir.name)
                elif include_pd_catalog and (book_dir / "manifest.json").exists():
                    meta = _parse_json_manifest(book_dir.name)
                    scope, _ = _classify_license_scope(meta)
                    if scope == "PUBLIC-DOMAIN":
                        all_ids.add(book_dir.name)

        out = []
        for book_id in sorted(
            all_ids,
            key=lambda bid: (-int(db_counts.get(bid, {}).get("n_atoms", 0)), bid),
        ):
            stats_row = db_counts.get(book_id, {})
            yaml_sections = _parse_manifest(book_id)
            known_ids = {s["id"] for s in yaml_sections if s.get("id")}
            n_buckets = 0
            if stats_row.get("n_chunks", 0) > 0:
                aq_cond, aq_params = _orphan_section_sql(known_ids, "aq.section_id")
                ch_cond, ch_params = _orphan_section_sql(known_ids, "c.section_id")
                n_buckets = int(conn.execute(
                    f"""SELECT COUNT(DISTINCT (({_SAFE_PAGE_SQL} - 1) / ?))
                        FROM chunks_v2 c
                        LEFT JOIN atomic_questions aq ON aq.chunk_id = c.chunk_id
                        WHERE c.book_corpus_id = ?
                          AND ((aq.atom_id IS NOT NULL AND {aq_cond})
                               OR (aq.atom_id IS NULL AND {ch_cond}))""",
                    [_PAGE_BUCKET_SIZE, book_id, *aq_params, *ch_params],
                ).fetchone()[0] or 0)
            json_meta = _parse_json_manifest(book_id)
            scope, public_safe = _classify_license_scope(json_meta)
            has_yaml = bool(yaml_sections)
            has_json = json_meta is not None
            manifest_kind = "yaml" if has_yaml else ("json" if has_json else "db_only")
            n_sections = len(yaml_sections) + n_buckets
            title_vi = ""
            if json_meta:
                title_vi = str(json_meta.get("title_vi") or json_meta.get("title") or "").strip()
            n_disp = disputed_by_book.get(book_id, int(stats_row.get("n_rejected", 0)))
            out.append({
                "book": book_id,
                "title_vi": title_vi,
                "manifest_kind": manifest_kind,
                "license_scope": scope,
                "public_safe": public_safe,
                "n_sections": n_sections,
                "n_chunks": int(stats_row.get("n_chunks", 0)),
                "n_atoms": int(stats_row.get("n_atoms", 0)),
                "n_verified": int(stats_row.get("n_verified", 0)),
                "n_rejected": int(stats_row.get("n_rejected", 0)),
                "n_disputed": n_disp,
                "n_unassigned_chunks": int(stats_row.get("n_unassigned_chunks", 0)),
            })
        return out
    finally:
        conn.close()


@router.get("/books/{book}/sections", response_model=list[SectionSummary])
def list_sections(book: str) -> list[SectionSummary]:
    """Liệt kê mục từ manifest.yaml + gom tự động các chunk section_id IS NULL theo dải 20 trang."""
    sections = _parse_manifest(book)
    conn = _open_db()
    try:
        has_ghim = _table_exists(conn, "atom_ghim")
        disp_sql = (
            f"COUNT(DISTINCT CASE WHEN aq.founder_verified = -1 OR g.ghim IN {_DISPUTED_GHIM_SQL} THEN aq.atom_id END)"
            if has_ghim
            else "COUNT(DISTINCT CASE WHEN aq.founder_verified = -1 THEN aq.atom_id END)"
        )
        ghim_join = "LEFT JOIN atom_ghim g ON g.atom_id = aq.atom_id" if has_ghim else ""

        out: list[SectionSummary] = []
        for s in sections:
            sid = s["id"]
            n_chunks = conn.execute(
                "SELECT COUNT(*) FROM chunks_v2 WHERE book_corpus_id=? AND section_id=?",
                (book, sid),
            ).fetchone()[0]
            n_cls = conn.execute(
                "SELECT COUNT(*) FROM chunk_classifications cc "
                "JOIN chunks_v2 c ON c.chunk_id=cc.chunk_id "
                "WHERE c.book_corpus_id=? AND c.section_id=?",
                (book, sid),
            ).fetchone()[0]
            agg = conn.execute(
                f"""SELECT COUNT(DISTINCT aq.atom_id) AS n_atoms,
                           COUNT(DISTINCT ac.atom_id) AS n_commentaries,
                           COUNT(DISTINCT CASE WHEN aq.founder_verified=1 THEN aq.atom_id END) AS n_verified,
                           COUNT(DISTINCT CASE WHEN aq.founder_verified=-1 THEN aq.atom_id END) AS n_rejected,
                           {disp_sql} AS n_disputed
                    FROM atomic_questions aq
                    JOIN chunks_v2 c ON c.chunk_id = aq.chunk_id
                    LEFT JOIN atom_commentaries ac ON ac.atom_id = aq.atom_id
                    {ghim_join}
                    WHERE aq.section_id=? AND c.book_corpus_id=?""",
                (sid, book),
            ).fetchone()
            n_atoms = int(agg["n_atoms"] or 0)
            n_verified = int(agg["n_verified"] or 0)
            n_rejected = int(agg["n_rejected"] or 0)
            if n_chunks == 0:
                status = "todo"
            elif n_cls < n_chunks:
                status = "in_progress"
            elif n_verified > 0 and n_verified + n_rejected >= n_atoms * 0.8:
                status = "verified"
            else:
                status = "done"

            out.append(SectionSummary(
                id=sid,
                title=s.get("title", ""),
                page_start=int(s.get("page_start", 0)),
                page_end=int(s.get("page_end", 0)),
                n_pages=int(s.get("n_pages", 0)),
                stars=s.get("stars", []) if isinstance(s.get("stars"), list) else [],
                palaces=s.get("palaces", []) if isinstance(s.get("palaces"), list) else [],
                n_chunks=n_chunks,
                n_classifications=n_cls,
                n_atoms=n_atoms,
                n_commentaries=int(agg["n_commentaries"] or 0),
                n_verified=n_verified,
                n_rejected=n_rejected,
                n_disputed=int(agg["n_disputed"] or 0),
                status=status,
            ))

        # Gom tự động atom/chunk chưa gắn mục hoặc mang section_id mồ côi không có trong manifest.yaml
        known_ids = {s["id"] for s in sections if s.get("id")}
        aq_cond, aq_params = _orphan_section_sql(known_ids, "aq.section_id")
        ch_cond, ch_params = _orphan_section_sql(known_ids, "c.section_id")
        unassigned_rows = conn.execute(
            f"""SELECT {_BUCKET_START_SQL} AS bucket_start,
                       COUNT(DISTINCT c.chunk_id) AS n_chunks,
                       COUNT(DISTINCT cc.cc_id) AS n_cls,
                       COUNT(DISTINCT aq.atom_id) AS n_atoms,
                       COUNT(DISTINCT ac.atom_id) AS n_commentaries,
                       COUNT(DISTINCT CASE WHEN aq.founder_verified=1 THEN aq.atom_id END) AS n_verified,
                       COUNT(DISTINCT CASE WHEN aq.founder_verified=-1 THEN aq.atom_id END) AS n_rejected,
                       {disp_sql} AS n_disputed
                FROM chunks_v2 c
                LEFT JOIN chunk_classifications cc ON cc.chunk_id = c.chunk_id
                LEFT JOIN atomic_questions aq ON aq.chunk_id = c.chunk_id
                LEFT JOIN atom_commentaries ac ON ac.atom_id = aq.atom_id
                {ghim_join}
                WHERE c.book_corpus_id = ?
                  AND ((aq.atom_id IS NOT NULL AND {aq_cond})
                       OR (aq.atom_id IS NULL AND {ch_cond}))
                GROUP BY bucket_start
                ORDER BY bucket_start""",
            [_PAGE_BUCKET_SIZE, _PAGE_BUCKET_SIZE, book, *aq_params, *ch_params],
        ).fetchall()
        for r in unassigned_rows:
            b_start = max(1, int(r["bucket_start"] or 1))
            b_end = b_start + _PAGE_BUCKET_SIZE - 1
            n_atoms = int(r["n_atoms"] or 0)
            n_verified = int(r["n_verified"] or 0)
            n_rejected = int(r["n_rejected"] or 0)
            n_chunks = int(r["n_chunks"] or 0)
            if n_chunks == 0:
                status = "todo"
            elif n_verified > 0 and n_verified + n_rejected >= max(1, n_atoms) * 0.8:
                status = "verified"
            elif n_atoms > 0:
                status = "done"
            else:
                status = "in_progress"
            label_suffix = " (chưa gắn mục)" if sections else ""
            out.append(SectionSummary(
                id=f"{_PAGE_BUCKET_PREFIX}{b_start}_{b_end}",
                title=f"Trang {b_start}–{b_end}{label_suffix}",
                page_start=b_start,
                page_end=b_end,
                n_pages=_PAGE_BUCKET_SIZE,
                n_chunks=n_chunks,
                n_classifications=int(r["n_cls"] or 0),
                n_atoms=n_atoms,
                n_commentaries=int(r["n_commentaries"] or 0),
                n_verified=n_verified,
                n_rejected=n_rejected,
                n_disputed=int(r["n_disputed"] or 0),
                status=status,
            ))

        if not out:
            bdir = _safe_book_dir(book)
            has_yaml_file = bdir is not None and (bdir / "manifest.yaml").exists()
            meta = _parse_json_manifest(book)
            scope, _ = _classify_license_scope(meta)
            if has_yaml_file or scope == "PUBLIC-DOMAIN":
                return []
            raise HTTPException(404, f"Book {book} not found or no chunks/manifest")
        return out
    finally:
        conn.close()


@router.get("/books/{book}/sections/{section_id}/atoms")
def section_atoms(
    book: str,
    section_id: str,
    include_chunk: bool = False,
    disputed_only: bool = Query(default=False),
    limit: int = Query(default=500, ge=1, le=500),
) -> list[dict]:
    """Liệt kê atoms theo section hoặc dải 20 trang, kèm nhãn `atom_ghim` & bộ lọc tranh biện."""
    conn = _open_db()
    try:
        has_ghim = _table_exists(conn, "atom_ghim")
        ghim_select = "g.ghim AS atom_ghim_loai, g.diem AS atom_ghim_diem," if has_ghim else "NULL AS atom_ghim_loai, NULL AS atom_ghim_diem,"
        ghim_join = "LEFT JOIN atom_ghim g ON g.atom_id = aq.atom_id" if has_ghim else ""
        bucket = _parse_page_bucket(section_id)
        params: list[Any] = []
        if bucket is not None:
            b_start, b_end = bucket
            known_ids = {s["id"] for s in _parse_manifest(book) if s.get("id")}
            aq_cond, aq_params = _orphan_section_sql(known_ids, "aq.section_id")
            where_clause = (
                f"c.book_corpus_id = ? AND ({_SAFE_PAGE_SQL}) BETWEEN ? AND ? "
                f"AND {aq_cond}"
            )
            params.extend([book, b_start, b_end, *aq_params])
        else:
            where_clause = "aq.section_id = ? AND c.book_corpus_id = ?"
            params.extend([section_id, book])

        if disputed_only:
            if has_ghim:
                where_clause += f" AND (aq.founder_verified = -1 OR g.ghim IN {_DISPUTED_GHIM_SQL})"
            else:
                where_clause += " AND aq.founder_verified = -1"

        params.append(limit)
        rows = conn.execute(f"""
            SELECT aq.atom_id, aq.question_text, aq.from_category, aq.from_template,
                   aq.subject_identifiers, aq.source_quote,
                   aq.confidence, aq.founder_verified,
                   {ghim_select}
                   c.page_start, c.text as chunk_text, c.chunk_id,
                   cc.format_style, cc.is_chu_the, cc.is_cong_thuc,
                   cc.is_luan_giai, cc.is_to_hop, cc.is_kinh_nghiem,
                   ac.viet_thuan, ac.vi_du_doi_song, ac.iron_rule_warning,
                   ac.nguyen_ly, ac.cross_school_notes, ac.han_viet_explain,
                   ac.meta_note, ac.dang_son_applied, ac.confidence AS comment_confidence
            FROM atomic_questions aq
            JOIN chunks_v2 c ON c.chunk_id = aq.chunk_id
            LEFT JOIN chunk_classifications cc ON cc.cc_id = aq.cc_id
            LEFT JOIN atom_commentaries ac ON ac.atom_id = aq.atom_id
            {ghim_join}
            WHERE {where_clause}
            ORDER BY c.page_start, aq.atom_id
            LIMIT ?
        """, params).fetchall()

        out = []
        for r in rows:
            d = dict(r)
            try:
                d["subject_identifiers"] = json.loads(d["subject_identifiers"] or "{}")
            except json.JSONDecodeError:
                pass
            if not include_chunk:
                d["chunk_text"] = (d["chunk_text"] or "")[:300] + "..." if len(d["chunk_text"] or "") > 300 else d["chunk_text"]
            out.append(d)
        return out
    finally:
        conn.close()


@router.post("/verify-bulk")
def verify_bulk(
    atom_ids: list[StrictInt] = Body(..., max_length=_VERIFY_BULK_MAX),
    verdict: int = Query(..., ge=-1, le=1),
) -> dict:
    """Bulk verify. atom_ids: list tối đa 500 số nguyên dương (int64). verdict: 1=correct, -1=wrong, 0=reset."""
    if not atom_ids:
        return {"updated": 0, "verdict": verdict}
    if any(isinstance(aid, bool) or aid < 1 or aid > _SQLITE_INT64_MAX for aid in atom_ids):
        raise HTTPException(422, "Danh sách atom_id phải gồm số nguyên dương hợp lệ.")
    unique_ids = list(dict.fromkeys(atom_ids))
    conn = _open_db()
    try:
        conf = 0.98 if verdict == 1 else (0.0 if verdict == -1 else 0.85)
        placeholders = ",".join("?" * len(unique_ids))
        cur = conn.execute(
            f"UPDATE atomic_questions SET founder_verified=?, confidence=? WHERE atom_id IN ({placeholders})",
            [verdict, conf] + unique_ids,
        )
        conn.commit()
        return {"updated": cur.rowcount, "verdict": verdict}
    finally:
        conn.close()


@router.get("/output/template-stats")
def output_template_stats() -> dict:
    """Stats về output template — anh xem 824 fields breakdown."""
    from engine.atomization.output_template import build_full_template, CUNG_12, CHINH_TINH_14
    fields = build_full_template()
    by_cung = {}
    by_sao = {}
    by_aspect = {}
    for f in fields:
        by_cung[f.cung] = by_cung.get(f.cung, 0) + 1
        sao_key = f.sao_chinh or "(vô chính diệu)"
        by_sao[sao_key] = by_sao.get(sao_key, 0) + 1
        by_aspect[f.aspect] = by_aspect.get(f.aspect, 0) + 1
    return {
        "total_fields": len(fields),
        "by_cung": by_cung,
        "by_sao": by_sao,
        "by_aspect": by_aspect,
        "n_cung": len(CUNG_12),
        "n_sao": len(CHINH_TINH_14),
    }


@router.get("/output/preview")
def output_preview(
    cung: str = Query(..., description="vd Mệnh"),
    sao: str = Query(..., description="vd Tử Vi"),
    aspect: str = Query("tong_quan"),
    top_k: int = Query(5, ge=1, le=20),
) -> dict:
    """Preview 3-layer output cho 1 field cụ thể.

    Use case: anh test 1 cấu hình (cung + sao + aspect) xem output 3-layer ra sao.
    """
    from dataclasses import asdict
    from engine.atomization.output_template import OutputField, build_atomic_keywords
    from engine.atomization.output_filler import OutputFiller

    field = OutputField(
        field_id=f"{cung}.{sao}.{aspect}",
        cung=cung,
        sao_chinh=sao,
        variant=f"{sao} tại {cung}",
        aspect=aspect,
        description_vi=f"{aspect} cho mệnh tạo {sao} tại {cung}",
        atomic_q_keywords=build_atomic_keywords(sao, cung, aspect),
        section_priority={},
    )
    filler = OutputFiller(top_k_atoms=top_k)
    result = filler.fill_field(field)
    return asdict(result)


@router.get("/quota")
def quota_status() -> dict:
    """Check LLM provider quota status (from recent extraction_runs)."""
    conn = _open_db()
    try:
        # Recent token usage by provider
        rows = conn.execute("""
            SELECT llm_provider, llm_model,
                   SUM(prompt_tokens) as prompt_tok,
                   SUM(completion_tokens) as completion_tok,
                   COUNT(*) as n_calls,
                   MAX(started_at) as last_call
            FROM extraction_runs
            WHERE started_at > strftime('%s','now') - 18000  -- 5h window
            GROUP BY llm_provider, llm_model
        """).fetchall()
        # Recent fails
        n_fail_429 = conn.execute("""
            SELECT COUNT(*) FROM extraction_runs
            WHERE status='failed' AND error_message LIKE '%429%'
              AND started_at > strftime('%s','now') - 3600
        """).fetchone()[0]
        return {
            "providers_5h_window": [dict(r) for r in rows],
            "recent_429_fails_1h": n_fail_429,
        }
    finally:
        conn.close()

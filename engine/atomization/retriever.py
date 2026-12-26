"""ChunkAtomRetriever — Port PIKE-RAG architecture sang SQLite + sqlite-vec.

2-store architecture:
- chunks_v2 + chunks_vec_v2 (chunk text + embedding)
- atomic_questions + atom_vec (atomic Q + embedding)

4 retrieval methods (PIKE-RAG paradigm):
- retrieve_atom_info_through_atom(queries) — atomic Q semantic search
- retrieve_atom_info_through_chunk(query) — chunk semantic, best-hit atom
- retrieve_contents_by_query(query) — combine both paths, dedup
- search_atom_fts(query) — FTS5 fallback nếu vec không có embedding

Embedding: dùng provider có sẵn. MVP: text-embedding-3-small ($0.02/1M).
Fallback: nếu không có OpenAI key → BM25-like FTS5 only.
"""

from __future__ import annotations

import json
import re
import sqlite3
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

DB_PATH = PROJECT_ROOT / "data" / "yi_wiki" / "wiki.sqlite3"

from engine.atomization.ghim import sql_ghim, thong_tin_ghim  # noqa: E402

# Ý tách từ bản PHIÊN ÂM Hán Việt của Toàn Thư (chưa dịch, nhiều câu hiểu ngược). CEO duyệt 23/12/2026: hạ về "cần soát lại", và khi
# tìm thì xếp sau mọi sách khác. Bản dịch từ chữ Hán của cùng bộ sách là cuốn `tu-vi-toan-thu-han`.
SACH_PHIEN_AM = ("tuvidauso-zh-q1q3q4",)
SACH_BAN_HAN = "tu-vi-toan-thu-han"
_XEP_SAU = "(c.book_corpus_id IN (" + ",".join(f"'{b}'" for b in SACH_PHIEN_AM) + "))"

# Chuyện đang hỏi → chữ sách hay dùng. Trước 23/12 phần tìm chỉ nhìn tên sao: hỏi tính cách hay hỏi tiền bạc đều ra cùng một bộ câu.
CHU_DE = {
    "menh": ("cung Mệnh", "thủ Mệnh", "ở Mệnh", "tính cách", "tính tình"),
    "quan_loc": ("Quan Lộc", "sự nghiệp", "công danh", "nghề nghiệp", "công việc", "đổi việc", "thăng chức"),
    # 26/12/2026: "giàu", "nghèo", "cưới" đứng một mình. Trước chỉ nhận "giàu có", nên câu "Bao giờ thì tôi giàu" không thuộc chuyện nào và
    # phần tìm trả về lời video hoặc câu phú của một thế sao riêng ("Trai làm tôi tớ… nghèo đến già") thay cho câu sách về đúng cung.
    "tai_bach": ("Tài Bạch", "tiền bạc", "tiền tài", "tài lộc", "làm ăn", "kinh doanh", "giàu", "nghèo"),
    "phu_the": ("Phu Thê", "hôn nhân", "vợ chồng", "tình duyên", "kết hôn", "lấy vợ", "lấy chồng", "cưới"),
    "tu_tuc": ("Tử Tức", "Tử Nữ", "con cái", "sinh con"),
    "tat_ach": ("Tật Ách", "sức khỏe", "bệnh tật"),
    "thien_di": ("Thiên Di", "đi xa", "xuất ngoại", "ra ngoài", "xa quê", "nước ngoài"),
    "no_boc": ("Nô Bộc", "Giao Hữu", "bạn bè", "cấp dưới", "đồng nghiệp"),
    "dien_trach": ("Điền Trạch", "nhà cửa", "nhà đất", "mua nhà", "đất đai"),
    "phuc_duc": ("Phúc Đức", "phúc phần"),
    "phu_mau": ("Phụ Mẫu", "cha mẹ", "bố mẹ"),
    "huynh_de": ("Huynh Đệ", "anh em", "chị em"),
}


def chu_de_cua(query: str) -> list[str]:
    """Các chữ để tìm theo chuyện đang hỏi; [] khi câu hỏi không nêu chuyện nào."""
    q = f" {query.lower()} "
    return [t for ds in CHU_DE.values() if any(re.search(rf"(?<!\w){re.escape(t.lower())}(?!\w)", q) for t in ds) for t in ds]


def _cum(terms) -> str:
    return " OR ".join(f'"{c}"' for t in terms if (c := t.replace('"', " ").strip()))


def _truong_ghim(r) -> dict[str, Any]:
    """Trường ghim từ một dòng (có hoặc không có cột ghim — DB chưa ghim thì để None)."""
    keys = r.keys()
    if "ghim" not in keys:
        return {}
    info = thong_tin_ghim(r["ghim"], r["ghim_van"], r["source_quote"])
    return {"ghim": info["ghim"], "la_loi_sach": info["la_loi_sach"], "nguyen_van": info["nguyen_van"]}


@dataclass
class AtomRetrievalInfo:
    """Match PIKE-RAG paradigm + yi-chronos specifics."""
    atom_id: int
    atom_query: str                  # query gốc của user
    atom_question: str               # atomic Q matched
    chunk_id: int
    chunk_text: str                  # ENTIRE chunk, KHÔNG nén
    source_book: str
    page_start: int
    page_end: int
    retrieval_score: float
    # Tử Vi specific
    subject_identifiers: dict[str, Any] = field(default_factory=dict)
    from_category: str | None = None
    source_quote: str | None = None
    confidence: float = 0.85
    founder_verified: int = 0
    archetype: dict[str, int] = field(default_factory=dict)
    format_style: str | None = None
    # GAP-1: luận giải SÂU (atom_commentaries) — chỉ điền khi atom CÓ commentary
    # founder_verified != -1 (Anh chưa bác). None nếu atom không có / bị bác.
    commentary: dict[str, Any] | None = None
    # ADR-0004 ghim nguồn: ghim = trạng thái (engine/atomization/ghim.py); la_loi_sach =
    # True được trình bày là lời nguồn / False diễn giải / None DB chưa ghim (hành vi cũ);
    # nguyen_van = chữ cắt từ nguồn theo toạ độ (chỉ khi ghim được).
    ghim: str | None = None
    la_loi_sach: bool | None = None
    nguyen_van: str | None = None


def _open_db(db_path: Path | str = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    # Try load vec extension
    try:
        import sqlite_vec
        conn.enable_load_extension(True)
        sqlite_vec.load(conn)
    except (ImportError, sqlite3.OperationalError):
        pass
    conn.row_factory = sqlite3.Row
    return conn


class ChunkAtomRetriever:
    """yi-chronos equivalent of PIKE-RAG ChunkAtomRetriever.

    NOTE: MVP version dùng FTS5 + denormalized atom_q_str. Vec embedding sẽ
    add sau khi có embedding provider configured.
    """

    def __init__(
        self,
        db_path: Path = DB_PATH,
        embedder: Callable[[str], list[float]] | None = None,
        retrieve_k: int = 16,
        atom_retrieve_k: int = 8,
        threshold_chunk: float = 0.2,
        threshold_atom: float = 0.5,
    ):
        self.db_path = db_path
        self.embedder = embedder
        self.retrieve_k = retrieve_k
        self.atom_retrieve_k = atom_retrieve_k
        self.threshold_chunk = threshold_chunk
        self.threshold_atom = threshold_atom

    # ─────────────────────────────────────────────────────────────
    # FTS5 retrieval (MVP baseline, không cần embedding)
    # ─────────────────────────────────────────────────────────────
    def search_atom_fts(
        self,
        query: str,
        limit: int | None = None,
        school: str | None = None,
        require_commentary: bool = False,
    ) -> list[AtomRetrievalInfo]:
        """FTS5 keyword search trên atomic_questions_fts.

        Dùng cho MVP khi chưa có embedding. Khi có embedding → swap với atom_vec.
        require_commentary: chỉ trả atom CÓ luận giải sâu (atom_commentaries) —
        dùng cho pass-2 quota của expert_context (commentary chỉ phủ ~10% kho
        nên top-k thường không dính, phải fetch chủ đích).
        """
        k = limit or self.atom_retrieve_k
        # "Một fact nhiều tên gọi" (Anh chốt 2026-06-11): expand biệt danh qua wiki
        # → tìm SONG SONG mọi tên gọi (Đế tinh OR Tử Vi OR Đế tọa...) ra hết kết quả.
        try:
            from engine.tu_vi.star_aliases import expand_search_terms
            terms = expand_search_terms(query)
        except Exception:
            terms = [query]
        # Mỗi term là 1 phrase (giữ nguyên cụm "Đế tinh"); câu không nhắc sao nào thì tìm theo từng chữ.
        rong = _cum(terms[:12]) if len(terms) > 1 else self._sanitize_fts_query(query)
        chu_de = chu_de_cua(query) if len(terms) > 1 or "vi" in (school or "") else []
        if not chu_de:
            return self._tim_fts(rong, query, k, school, require_commentary)
        # Đúng sao và đúng chuyện đang hỏi trước; thiếu mới lấy thêm câu chỉ đúng sao.
        hep = f"({_cum(terms[1:12])}) AND ({_cum(chu_de)})" if len(terms) > 1 else _cum(chu_de)
        ra = self._tim_fts(hep, query, k, school, require_commentary)
        if sum(a.source_book not in SACH_PHIEN_AM for a in ra) < k:
            co = {a.atom_id for a in ra}
            ra += [a for a in self._tim_fts(rong, query, k + len(ra), school, require_commentary) if a.atom_id not in co]
            ra.sort(key=lambda a: a.source_book in SACH_PHIEN_AM)
        return ra[:k]

    def tim_ban_han(self, query: str, limit: int = 1) -> list[AtomRetrievalInfo]:
        """Đoạn của bản dịch từ chữ Hán nói đúng sao và đúng chuyện đang hỏi; không có thì trả rỗng, không lấy đoạn gần đúng thế vào.

        Nhận khi: là lời sách đã ghim được, trong câu có chữ của chuyện đang hỏi, và câu gọi tên sao ấy. Câu không gọi tên chính tinh
        nào ("ở Phu Thê thì chủ cách trở") thì câu hỏi đi kèm phải gọi tên đúng một mình sao ấy. Bỏ câu chỉ liệt kê tên các cung."""
        try:
            from engine.tu_vi.cross_school import co_benh_nang
            from engine.tu_vi.star_aliases import _VI_TO_CANON
        except Exception:
            return []
        co = lambda ds, van: any(re.search(rf"(?<!\w){re.escape(t.lower())}(?!\w)", van.lower()) for t in ds)  # noqa: E731
        # Chỉ dùng tên chính của sao: biệt danh như "sát tinh", "phúc tinh" còn chỉ nhiều sao khác.
        chinh = list(_VI_TO_CANON)[:14]
        ten = [t for t in _VI_TO_CANON if co([t], query)]
        khac = [t for t in chinh if t not in ten]
        chu_de = chu_de_cua(query)
        if not ten or not chu_de:
            return []
        ra, da = [], set()
        for a in self._tim_fts(f"({_cum(ten)}) AND ({_cum(chu_de)})", query, 40, SACH_BAN_HAN, False):
            cau = (a.nguyen_van or "").strip()
            if not a.la_loi_sach or not cau or cau in da or not co(chu_de, cau) or sum(co([d[0]], cau) for d in CHU_DE.values()) > 4:
                continue
            if co_benh_nang(cau) or (co(khac, a.atom_question) and not co(ten, a.atom_question)):
                continue            # câu bệnh nặng không đứng đầu; câu nói về sao khác, chỉ nhắc ghé sao này, thì thôi
            if co(ten, cau) or (co(ten, a.atom_question) and not co(khac, cau + " " + a.atom_question)):
                da.add(cau)
                ra.append(a)
        # Câu gọi thẳng tên cung đang hỏi thì hơn câu chỉ nhắc chuyện ấy.
        cung = [t for ds in CHU_DE.values() if ds[0] in chu_de for t in ds[:1]]
        return sorted(ra, key=lambda a: not co(cung + ["Mệnh"] * ("cung Mệnh" in cung), a.nguyen_van))[:limit]

    def _tim_fts(self, match: str, query: str, k: int, school: str | None, require_commentary: bool) -> list[AtomRetrievalInfo]:
        """Một lượt FTS5. Bản phiên âm luôn xếp sau các sách khác."""
        sql = """
            SELECT
                aq.atom_id, aq.question_text, aq.chunk_id,
                aq.subject_identifiers, aq.from_category, aq.source_quote,
                aq.confidence, aq.founder_verified,
                c.text AS chunk_text, c.book_corpus_id, c.page_start, c.page_end,
                cc.is_chu_the, cc.is_cong_thuc, cc.is_luan_giai,
                cc.is_to_hop, cc.is_kinh_nghiem, cc.format_style,
                -- GAP-1: luận giải SÂU. LOẠI commentary Anh đã bác (-1) ngay trong JOIN
                -- → atom vẫn ra (source_quote thô), chỉ commentary bị bác mới NULL.
                ac.han_viet_explain, ac.viet_thuan, ac.nguyen_ly,
                ac.vi_du_doi_song, ac.cross_school_notes, ac.iron_rule_warning,
                bm25(atomic_questions_fts) AS score{ghim_cot}
            FROM atomic_questions_fts
            JOIN atomic_questions aq ON aq.atom_id = atomic_questions_fts.rowid
            JOIN chunks_v2 c ON c.chunk_id = aq.chunk_id
            LEFT JOIN chunk_classifications cc ON cc.cc_id = aq.cc_id
            LEFT JOIN atom_commentaries ac
                   ON ac.atom_id = aq.atom_id AND ac.founder_verified >= 0{ghim_join}
            WHERE atomic_questions_fts MATCH ?
              -- Iron #9 / M0-C: LOẠI atom Anh đã bác (founder_verified = -1) khỏi
              -- retrieval → council/sage KHÔNG dẫn tri thức đã bị bác. Giữ 0 (chưa
              -- duyệt) + 1 (duyệt dương) vì hiện 0 atom duyệt dương → require dương = rỗng.
              AND aq.founder_verified >= 0
        """
        params: list[Any] = [match]
        if school:
            sql += " AND c.book_corpus_id LIKE ?"
            params.append(f"%{school}%")
        if require_commentary:
            # viet_thuan là field lõi (6.456/6.458 commentary có) → proxy "có luận sâu"
            sql += " AND ac.viet_thuan IS NOT NULL"
        sql += f" ORDER BY {_XEP_SAU}, score LIMIT ?"
        params.append(k)

        conn = _open_db(self.db_path)
        try:
            ghim_cot, ghim_join = sql_ghim(conn)
            sql = sql.replace("{ghim_cot}", ghim_cot).replace("{ghim_join}", ghim_join)
            rows = conn.execute(sql, params).fetchall()
        except sqlite3.OperationalError as e:
            # FTS query syntax error — fallback empty
            print(f"  ⚠ FTS query error: {e}")
            return []
        finally:
            conn.close()

        # bm25 âm → flip dương (score cao = liên quan hơn)
        return [self._map_row(r, query, -float(r["score"])) for r in rows]

    # Cột + join DÙNG CHUNG cho FTS / vector KNN / lan-cạnh → cùng shape _map_row.
    _ATOM_COLS = """
        aq.atom_id, aq.question_text, aq.chunk_id,
        aq.subject_identifiers, aq.from_category, aq.source_quote,
        aq.confidence, aq.founder_verified,
        c.text AS chunk_text, c.book_corpus_id, c.page_start, c.page_end,
        cc.is_chu_the, cc.is_cong_thuc, cc.is_luan_giai,
        cc.is_to_hop, cc.is_kinh_nghiem, cc.format_style,
        ac.han_viet_explain, ac.viet_thuan, ac.nguyen_ly,
        ac.vi_du_doi_song, ac.cross_school_notes, ac.iron_rule_warning
    """
    _ATOM_JOINS = """
        FROM atomic_questions aq
        JOIN chunks_v2 c ON c.chunk_id = aq.chunk_id
        LEFT JOIN chunk_classifications cc ON cc.cc_id = aq.cc_id
        LEFT JOIN atom_commentaries ac
               ON ac.atom_id = aq.atom_id AND ac.founder_verified >= 0
    """

    @staticmethod
    def _map_row(r, query: str, score: float) -> AtomRetrievalInfo:
        """Row (đủ _ATOM_COLS) → AtomRetrievalInfo. Dùng cho MỌI đường truy xuất."""
        try:
            ids = json.loads(r["subject_identifiers"] or "{}")
        except (json.JSONDecodeError, TypeError):
            ids = {}
        archetype = {
            "is_chu_the": r["is_chu_the"] or 0,
            "is_cong_thuc": r["is_cong_thuc"] or 0,
            "is_luan_giai": r["is_luan_giai"] or 0,
            "is_to_hop": r["is_to_hop"] or 0,
            "is_kinh_nghiem": r["is_kinh_nghiem"] or 0,
        }
        # GAP-1: gom luận giải sâu (chỉ field có nội dung thật).
        comm: dict[str, Any] = {}
        for fld in ("han_viet_explain", "viet_thuan", "nguyen_ly",
                    "vi_du_doi_song", "iron_rule_warning"):
            val = (r[fld] or "").strip() if r[fld] else ""
            if val:
                comm[fld] = val
        csn_raw = (r["cross_school_notes"] or "").strip() if r["cross_school_notes"] else ""
        if csn_raw:
            try:
                parsed = json.loads(csn_raw)
                comm["cross_school_notes"] = parsed if parsed else None
            except (json.JSONDecodeError, TypeError):
                comm["cross_school_notes"] = csn_raw
            if not comm.get("cross_school_notes"):
                comm.pop("cross_school_notes", None)
        return AtomRetrievalInfo(
            atom_id=r["atom_id"],
            atom_query=query,
            atom_question=r["question_text"],
            chunk_id=r["chunk_id"],
            chunk_text=r["chunk_text"],
            source_book=r["book_corpus_id"],
            page_start=r["page_start"],
            page_end=r["page_end"],
            retrieval_score=score,
            subject_identifiers=ids,
            from_category=r["from_category"],
            source_quote=r["source_quote"],
            confidence=r["confidence"] or 0.85,
            founder_verified=r["founder_verified"] or 0,
            archetype=archetype,
            format_style=r["format_style"],
            commentary=comm or None,
            **_truong_ghim(r),
        )

    def search_chunk_fts(
        self,
        query: str,
        limit: int | None = None,
    ) -> list[AtomRetrievalInfo]:
        """FTS5 trên chunks_v2_fts — fallback path."""
        k = limit or self.retrieve_k
        safe_query = self._sanitize_fts_query(query)
        sql = """
            SELECT
                c.chunk_id, c.text, c.book_corpus_id, c.page_start, c.page_end,
                c.atom_q_str,
                bm25(chunks_v2_fts) AS score
            FROM chunks_v2_fts
            JOIN chunks_v2 c ON c.chunk_id = chunks_v2_fts.rowid
            WHERE chunks_v2_fts MATCH ?
            ORDER BY score LIMIT ?
        """
        conn = _open_db(self.db_path)
        try:
            rows = conn.execute(sql, (safe_query, k)).fetchall()
        except sqlite3.OperationalError as e:
            print(f"  ⚠ Chunk FTS error: {e}")
            return []
        finally:
            conn.close()

        results = []
        for r in rows:
            # Build pseudo AtomRetrievalInfo (no specific atom matched, chunk-level)
            atom_str = r["atom_q_str"] or ""
            best_atom = atom_str.split("\n")[0] if atom_str else "(no atom)"
            results.append(AtomRetrievalInfo(
                atom_id=-1,  # no atom
                atom_query=query,
                atom_question=best_atom,
                chunk_id=r["chunk_id"],
                chunk_text=r["text"],
                source_book=r["book_corpus_id"],
                page_start=r["page_start"],
                page_end=r["page_end"],
                retrieval_score=-float(r["score"]),
            ))
        return results

    @staticmethod
    def _sanitize_fts_query(q: str) -> str:
        """FTS5 syntax-safe: phrase query với each word."""
        # Strip dangerous chars, keep VI chars
        words = [w.strip() for w in q.split() if len(w.strip()) >= 2]
        # Quote each word to avoid FTS5 operator interpretation
        quoted = [f'"{w}"' for w in words if all(c.isalnum() or c in "àáảãạăắằẳẵặâấầẩẫậèéẻẽẹêếềểễệìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵđÀÁẢÃẠĂẮẰẲẴẶÂẤẦẨẪẬÈÉẺẼẸÊẾỀỂỄỆÌÍỈĨỊÒÓỎÕỌÔỐỒỔỖỘƠỚỜỞỠỢÙÚỦŨỤƯỨỪỬỮỰỲÝỶỸỴĐ" for c in w)]
        if not quoted:
            return '""'
        # OR-join → match any
        return " OR ".join(quoted)

    # ─────────────────────────────────────────────────────────────
    # P6 (issue #61): Vector KNN + Hybrid RRF + lan-cạnh (atom_relations)
    # Biến 66k vector + 107k cạnh nằm chết thành giá trị truy xuất cho Council.
    # ─────────────────────────────────────────────────────────────
    # Cạnh MẠNH có ngữ nghĩa — BỎ 'nói-về' (92.677 = 87% nhiễu chủ-đề-lỏng, issue #61).
    _STRONG_RELS = (
        "làm-rõ-sao", "thuộc-về", "làm-rõ", "giải-thích-bằng", "là-loại-của",
        "cho-ví-dụ", "là-mảnh-của", "đồng-nghĩa-phái-khác", "dẫn-chứng", "mở-rộng",
        # Cạnh PHẢN-BIỆN/CẢNH-BÁO (Iron Rule #3 tôn trọng đa phái) — để council thấy
        # counterpoint "phái X cảnh báo/đối lập", không chỉ bằng chứng đồng thuận.
        # Tên lấy TỪ DB THẬT (SELECT DISTINCT relation_type), KHÔNG theo trí nhớ: bản
        # trước khai "trai_nghia" (ASCII, gạch dưới) → 0 dòng, hụt ~160 cạnh có thật.
        "cảnh-báo", "cảnh-báo-tại",
        "đối-lập", "đối-lập-với", "đối-lập-phái-khác", "đối-nghịch",
        "đối-nghĩa", "đối-nghĩa-cặp", "đối-nghĩa-với", "trái-nghĩa",
        "tương-phản", "tương-phản-với", "đồng-cấp-tương-phản",
        "đối-cực-với", "đối-cặp-với", "cặp-đối", "xung-với",
        # Hai loại dưới nhìn tên tưởng trung tính nhưng rationale THẬT là mâu thuẫn:
        # đối-chiếu = "cùng xét mà KẾT LUẬN KHÁC"; đối-sánh-với = đối lập liên-phái.
        "đối-chiếu", "đối-sánh-với", "đối-với",
        "tương-ứng-phái-khác",
        # CỐ Ý LOẠI (cấu trúc, không phải phản-biện): đối-xứng-với (ghép thượng/hạ thể),
        # đối-ngẫu (Càn-Khôn làm cha mẹ), đối-cung-với (Hỷ-Loan cùng chủ), đối-tượng(-của).
    )

    def _embed_query(self, query: str):
        """Embed query bge-m3 1024. None nếu embedder/LM Studio không sẵn (prod) → caller rớt FTS."""
        if self.embedder is not None:
            try:
                return self.embedder(query)
            except Exception:
                return None
        try:
            from engine.yi_wiki.embeddings import embed_one
            return embed_one(query)
        except Exception:
            return None

    def _fetch_by_ids(self, atom_ids, query, scores=None, school=None):
        """Lấy đầy đủ info cho list atom_id (GIỮ thứ tự input — KNN/relation đã rank)."""
        ids = [i for i in atom_ids if i and i > 0]
        if not ids:
            return []
        ph = ",".join("?" * len(ids))
        conn = _open_db(self.db_path)
        ghim_cot, ghim_join = sql_ghim(conn)
        sql = (f"SELECT {self._ATOM_COLS}{ghim_cot} {self._ATOM_JOINS}{ghim_join}"
               f" WHERE aq.atom_id IN ({ph}) AND aq.founder_verified >= 0")
        params: list[Any] = list(ids)
        if school:
            sql += " AND c.book_corpus_id LIKE ?"
            params.append(school)
        try:
            rows = conn.execute(sql, params).fetchall()
        except sqlite3.OperationalError as e:
            print(f"  ⚠ fetch_by_ids error: {e}")
            return []
        finally:
            conn.close()
        by_id = {r["atom_id"]: r for r in rows}
        scores = scores or {}
        out = []
        for aid in ids:
            r = by_id.get(aid)
            if r is not None:
                out.append(self._map_row(r, query, scores.get(aid, 0.0)))
        return out

    def search_atom_vec(self, query, limit=None, school=None):
        """KNN ngữ nghĩa trên atom_vec (bge-m3 1024). [] nếu embed không sẵn (→ hybrid rớt FTS)."""
        vec = self._embed_query(query)
        if not vec:
            return []
        k = limit or self.atom_retrieve_k
        conn = _open_db(self.db_path)
        try:
            import sqlite_vec
            qv = sqlite_vec.serialize_float32(vec)
            rows = conn.execute(
                "SELECT atom_id, distance FROM atom_vec WHERE embedding MATCH ? AND k = ? ORDER BY distance",
                (qv, k * 4),  # lấy dư để lọc phái/founder sau
            ).fetchall()
        except Exception as e:
            print(f"  ⚠ vec KNN error: {str(e)[:80]}")
            return []
        finally:
            conn.close()
        scores = {r["atom_id"]: 1.0 / (1.0 + float(r["distance"])) for r in rows}  # gần→điểm cao
        infos = self._fetch_by_ids([r["atom_id"] for r in rows], query, scores, school=school)
        return sorted(infos, key=lambda a: a.source_book in SACH_PHIEN_AM)[:k]      # sorted giữ nguyên thứ tự gần xa trong mỗi nhóm

    def expand_via_relations(self, seed_atom_ids, query, limit=4, school=None):
        """Từ ý gốc lan sang ý khác cùng gắn với một KHÁI NIỆM bằng cạnh MẠNH.

        `atom_relations.to_atom_id` ghi số của khái niệm (bằng `to_concept_id`), không phải số của ý; `from_atom_id` là ý chỉ khi
        `from_concept_id` trống. Bản cũ đọc thẳng hai cột ấy như số của ý nên lấy nhầm ý không liên quan."""
        seeds = [i for i in seed_atom_ids if i and i > 0][:12]
        if not seeds:
            return []
        sph, rph = ",".join("?" * len(seeds)), ",".join("?" * len(self._STRONG_RELS))
        sql = (f"SELECT b.from_atom_id AS nb, COUNT(DISTINCT b.to_concept_id) AS chung FROM atom_relations a "
               f"JOIN atom_relations b ON b.to_concept_id = a.to_concept_id AND b.from_concept_id IS NULL AND b.relation_type IN ({rph}) "
               f"WHERE a.from_concept_id IS NULL AND a.from_atom_id IN ({sph}) AND a.relation_type IN ({rph}) "
               f"GROUP BY nb ORDER BY chung DESC, nb")
        conn = _open_db(self.db_path)
        try:
            rows = conn.execute(sql, [*self._STRONG_RELS, *seeds, *self._STRONG_RELS]).fetchall()
        except sqlite3.OperationalError as e:
            print(f"  ⚠ expand error: {e}")
            return []
        finally:
            conn.close()
        nb_ids = [r["nb"] for r in rows if r["nb"] not in set(seeds)][: limit * 3]
        ra = self._fetch_by_ids(nb_ids, query, school=school)
        return sorted(ra, key=lambda a: a.source_book in SACH_PHIEN_AM)[:limit]

    def search_atom_hybrid(self, query, limit=None, school=None, expand=True):
        """FTS + vector KNN hợp nhất (RRF) + lan-cạnh. RỚT về FTS nếu vector không sẵn (prod)."""
        k = limit or self.atom_retrieve_k
        fts = self.search_atom_fts(query, limit=k * 2, school=school)
        vec = self.search_atom_vec(query, limit=k * 2, school=school)
        if not vec:
            # prod (không có embedder → không vector): VẪN lan-cạnh trên seed FTS.
            # atom_relations KHÔNG cần embedder, nên 107k cạnh vẫn có giá trị trên live.
            return self._expand_neighbors(fts[:k], query, k, school, expand)
        # Reciprocal Rank Fusion: score = Σ 1/(C+rank) qua 2 danh sách (C=60 chuẩn)
        C = 60
        rrf: dict[int, float] = {}
        info_by_id: dict[int, AtomRetrievalInfo] = {}
        for lst in (fts, vec):
            for rank, a in enumerate(lst):
                if a.atom_id <= 0:
                    continue
                rrf[a.atom_id] = rrf.get(a.atom_id, 0.0) + 1.0 / (C + rank)
                info_by_id.setdefault(a.atom_id, a)
        ranked = sorted(rrf, key=lambda i: (info_by_id[i].source_book in SACH_PHIEN_AM, -rrf[i]))
        fused = []
        for i in ranked:
            a = info_by_id[i]
            a.retrieval_score = rrf[i]
            fused.append(a)
        top = fused[:k]
        return self._expand_neighbors(top, query, k, school, expand)

    def _expand_neighbors(self, top, query, k, school, expand):
        """Lan-cạnh (atom_relations) từ seed → thêm hàng xóm quan hệ MẠNH (bỏ 'nói-về').
        Tách riêng để DÙNG CHUNG cho cả đường có vector lẫn đường degrade FTS (prod):
        expand_via_relations chỉ tra bảng cạnh, KHÔNG cần embedder → chạy được trên live."""
        if not (expand and top):
            return top
        have = {a.atom_id for a in top}
        extra = [a for a in self.expand_via_relations(
                    [a.atom_id for a in top[:6]], query, limit=max(2, k // 4), school=school)
                 if a.atom_id not in have]
        return top + extra

    # ─────────────────────────────────────────────────────────────
    # Combined retrieval (3-level fallback PIKE-RAG)
    # ─────────────────────────────────────────────────────────────
    def retrieve_atoms(
        self,
        atomic_queries: list[str],
        original_query: str,
        chosen_chunk_ids: set[int] | None = None,
    ) -> list[AtomRetrievalInfo]:
        """3-level fallback PIKE-RAG:
        1. atomic_queries → atom_store (FTS or vec)
        2. original_query → atom_store
        3. original_query → chunk_store
        Filter dup chunks.
        """
        chosen = chosen_chunk_ids or set()

        # Level 1: atomic queries via atoms
        results = []
        for q in atomic_queries:
            results.extend(self.search_atom_fts(q))
        results = [r for r in results if r.chunk_id not in chosen]
        if results:
            return self._dedup_by_atom_id(results)

        # Level 2: original query via atoms
        results = self.search_atom_fts(original_query)
        results = [r for r in results if r.chunk_id not in chosen]
        if results:
            return self._dedup_by_atom_id(results)

        # Level 3: original query via chunks
        results = self.search_chunk_fts(original_query)
        results = [r for r in results if r.chunk_id not in chosen]
        return self._dedup_by_atom_id(results)

    @staticmethod
    def _dedup_by_atom_id(results: list[AtomRetrievalInfo]) -> list[AtomRetrievalInfo]:
        seen = set()
        out = []
        for r in results:
            key = r.atom_id if r.atom_id > 0 else r.chunk_id
            if key in seen:
                continue
            seen.add(key)
            out.append(r)
        return out


if __name__ == "__main__":
    # Smoke test
    r = ChunkAtomRetriever()
    print("🔍 Test search_atom_fts với 'Vũ Khúc Phá Quân':")
    hits = r.search_atom_fts("Vũ Khúc Phá Quân", limit=5)
    for h in hits[:5]:
        print(f"  • {h.atom_question[:80]}")
        print(f"    chunk_id={h.chunk_id} · p{h.page_start} · score={h.retrieval_score:.2f}")
        print(f"    cat: {h.from_category}")
        print()

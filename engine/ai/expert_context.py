"""RAG grounding cho council — sage trả lời CHUYÊN GIA bám sách, không chung chung.

Gốc vấn đề (founder 2026-06-24): council "chung chung, chưa chuyên gia" vì run_agent chỉ
đưa persona + chart, KHÔNG truy xuất kho sâu (17k atoms trích sách thật trong wiki.sqlite3).
→ Mỗi sage, với câu hỏi, lấy top atoms (FTS5) bơm vào prompt → sage DẪN nguyên văn sách.

Mỗi sage chỉ tra sách của môn mình; môn không có kệ sách riêng trong kho thì không tra. Best-effort tuyệt đối: thiếu DB / lỗi / rỗng → "" (KHÔNG chặn council).
"""
from __future__ import annotations

import logging
from functools import lru_cache

logger = logging.getLogger("yi.expert_context")

# Sage → pattern LIKE book_corpus_id (FTS5 wiki.sqlite3). Môn không có kệ FTS5 riêng thì bỏ qua lớp FTS5 (ADR-0044).
_CORPUS_BY_AGENT = {
    "tu_vi": "%tu%vi%",
    "chieu_dom": "%tu%vi%",      # Bắc phái 18 Phi Tinh = nhánh Tử Vi
    "hoang_cuc": "%hoang-cuc%",
    "thiet_ban": "%thiet-ban%",
}

# Ánh xạ trường phái Tháp 12 Tầng (`SCHOOL_PROJECTION_REGISTRY`) + bí danh agent hội đồng.
# Tôn trọng ADR-0044 & ADR-0048:24: `mai_hoa` KHÔNG tự động bơm vào hội đồng (chỉ gieo khi khách chủ động chọn môn).
_STRATA12_SCHOOL_BY_AGENT = {
    "bat_tu": "bat_tu",
    "tu_vi": "tu_vi",
    "chieu_dom": "tu_vi",
    "ha_lac": "ha_lac",
    "thiet_ban": "thiet_ban",
    "chu_dich": "chu_dich",
    "kinh_dich": "chu_dich",
    "luc_hao": "luc_hao",
    "ky_mon": "ky_mon",
    "hoang_cuc": "hoang_cuc",
    "phong_thuy": "phong_thuy",
    "dong_y_van_khi": "dong_y_van_khi",
    "dong_y": "dong_y_van_khi",
    "nhan_tuong_hoc": "nhan_tuong_hoc",
    "nhan_tuong": "nhan_tuong_hoc",
}

# Các môn chưa có kệ FTS5 riêng trong wiki.sqlite3 → đọc căn cứ sách sạch qua Tháp 12 Tầng (Chặng 2, ADR-0048).
# Giữ `mai_hoa` ngoài danh sách này: hội đồng chỉ gieo & đọc Mai Hoa khi khách chủ động chọn môn (ADR-0044).
_STRATA12_AGENTS = frozenset({
    "bat_tu",
    "luc_hao",
    "ky_mon",
    "ha_lac",
    "chu_dich",
    "phong_thuy",
    "dong_y_van_khi",
    "nhan_tuong_hoc",
})

_WIKI_DB = "data/yi_wiki/wiki.sqlite3"


@lru_cache(maxsize=1)
def _retriever():
    """Singleton retriever (tránh mở DB mỗi lượt). None nếu thiếu DB / init lỗi (cache None)."""
    try:
        from pathlib import Path

        from engine.atomization.retriever import ChunkAtomRetriever
        p = Path(_WIKI_DB)
        if not p.exists():
            return None
        return ChunkAtomRetriever(p)
    except Exception as e:
        logger.info("expert_context: retriever init lỗi → tắt RAG: %s", type(e).__name__)
        return None


def _fmt_commentary(comm: dict) -> str:
    """GAP-1: dựng khối luận giải SÂU từ atom_commentaries (đã lọc -1 ở SQL).
    Mỗi lớp 1 dòng có nhãn → council luận SÂU thay vì trích thô. '' nếu rỗng."""
    if not comm:
        return ""
    lines = []
    viet = (comm.get("viet_thuan") or "").strip()
    if viet:
        lines.append(f"    • Việt thuần: {viet[:360]}")
    ngly = (comm.get("nguyen_ly") or "").strip()
    if ngly:
        lines.append(f"    • Nguyên lý: {ngly[:360]}")
    hv = (comm.get("han_viet_explain") or "").strip()
    if hv:
        lines.append(f"    • Hán-Việt cốt: {hv[:240]}")
    vd = (comm.get("vi_du_doi_song") or "").strip()
    if vd:
        lines.append(f"    • Ví dụ đời sống: {vd[:240]}")
    csn = comm.get("cross_school_notes")
    if csn:
        if isinstance(csn, list):
            notes = []
            for it in csn[:2]:
                if isinstance(it, dict):
                    sch = (it.get("school") or "").strip()
                    note = (it.get("note") or "").strip()
                    notes.append(f"[{sch}] {note}" if sch else note)
                elif it:
                    notes.append(str(it).strip())
            csn_txt = " · ".join(n for n in notes if n)
        else:
            csn_txt = str(csn).strip()
        if csn_txt:
            lines.append(f"    • Đối chiếu phái: {csn_txt[:300]}")
    irw = (comm.get("iron_rule_warning") or "").strip()
    if irw:
        lines.append(f"    • ⚠ Paradigm (Iron #6 — không đoán cứng): {irw[:240]}")
    return "\n".join(lines)


def _fmt(atoms, limit: int) -> str:
    out, seen = [], set()
    for a in atoms:
        # dataclass AtomRetrievalInfo đặt tên field là atom_question (bug cũ đọc
        # question_text → q luôn rỗng, block mất dòng câu hỏi dẫn đầu)
        q = (getattr(a, "atom_question", "") or "").strip()
        src = (getattr(a, "source_quote", None) or getattr(a, "chunk_text", "") or "").strip()
        # ADR-0004: ghim được → đưa CHỮ CẮT TỪ NGUỒN (không đưa câu AI chép lại);
        # không ghim được → vẫn cho đọc nhưng gắn nhãn diễn giải, cấm trích như lời sách.
        la_loi_sach = getattr(a, "la_loi_sach", None)
        if la_loi_sach and getattr(a, "nguyen_van", None):
            src = a.nguyen_van.strip()
        deep = _fmt_commentary(getattr(a, "commentary", None) or {})
        # Bỏ atom rỗng hoàn toàn (không trích, không luận giải)
        if not src and not deep:
            continue
        src = src[:280]
        # Dedup theo trích nguồn; nếu không có trích thì theo câu hỏi + luận giải
        dedup_key = src or (q + deep)[:280]
        if dedup_key in seen:        # bỏ trích trùng (FTS có thể trả atom lặp)
            continue
        seen.add(dedup_key)
        head = f"- {q}" if q else "-"
        block = [head]
        if src:
            if la_loi_sach is False:
                block.append(f"  ~ (diễn giải, KHÔNG phải nguyên văn sách) {src}")
            else:
                block.append(f"  > {src}")
        if deep:
            block.append(deep)
        out.append("\n".join(block))
        if len(out) >= limit:
            break
    return "\n".join(out)


# Commentary chỉ phủ ~10% kho → tối thiểu 2/limit slot dành cho atom CÓ luận sâu
_MIN_COMMENTARY_SLOTS = 2
# Hard-cap block (chart đã chiếm ~6k trong prompt sage; block phình quá → loãng/timeout)
_MAX_BLOCK_CHARS = 6000


def build_expert_context(
    question: str,
    agent_id: str,
    *,
    limit: int = 4,
    chart_data: dict | None = None,
) -> str:
    """Block 'TRI THỨC SÂU TỪ SÁCH' cho 1 sage trả lời câu hỏi này. '' nếu không có gì.

    Kết hợp 2 lớp độc lập, đều cô lập đúng trường phái (`0%` rò chéo, `ADR-0044`):
    1. Tháp 12 Tầng (`build_strata12_grounding_block` → `route_progressive_reading`) cho đủ 12/12 trường phái.
    2. Kho FTS5 `wiki.sqlite3` (quota 2-pass giữ slot luận sâu) cho 4 môn có kệ FTS5 riêng.
    """
    if not question or not question.strip():
        return ""
    if agent_id in _STRATA12_AGENTS:
        try:
            from engine.yi_wiki.strata12_grounding import build_strata12_grounding_block
            return build_strata12_grounding_block(question, agent_id, chart_data=chart_data, limit=limit)
        except Exception as e:
            logger.info("expert_context strata12 skip (%s): %s", agent_id, type(e).__name__)
            return ""

    strata_school = _STRATA12_SCHOOL_BY_AGENT.get(agent_id)
    corpus = _CORPUS_BY_AGENT.get(agent_id)
    if not strata_school and not corpus:
        return ""

    fts_block = ""
    if corpus:
        try:
            r = _retriever()
            if r is not None:
                fetch = limit * 3
                atoms = r.search_atom_hybrid(question, limit=fetch, school=corpus)

                n_comm_top = sum(1 for a in atoms[:limit] if getattr(a, "commentary", None))
                if n_comm_top < _MIN_COMMENTARY_SLOTS:
                    try:
                        extra = r.search_atom_fts(question, limit=_MIN_COMMENTARY_SLOTS * 2,
                                                  school=corpus, require_commentary=True)
                        seen_ids = {getattr(a, "atom_id", None) for a in atoms[:limit]}
                        extra = [a for a in extra if getattr(a, "atom_id", None) not in seen_ids]
                        if extra:
                            need = _MIN_COMMENTARY_SLOTS - n_comm_top
                            atoms = atoms[:max(limit - need, 0)] + extra[:need] + atoms[max(limit - need, 0):]
                    except Exception:
                        pass

                if corpus == _CORPUS_BY_AGENT["tu_vi"]:
                    try:
                        han = r.tim_ban_han(question)
                        co = {a.atom_id for a in han}
                        atoms = han + [a for a in atoms if a.atom_id not in co]
                    except Exception as e:
                        logger.info("expert_context: bỏ qua bản chữ Hán: %s", type(e).__name__)

                body = _fmt(atoms, limit)
                if body:
                    fts_block = (
                        "## TRI THỨC SÂU TỪ SÁCH (trích nguyên văn + LUẬN GIẢI SÂU đã thẩm — "
                        "luận BÁM vào đây, DẪN tên cách/sao/nguyên lý cụ thể, vận dụng phần "
                        "'Việt thuần / Nguyên lý / Đối chiếu phái', KHÔNG nói chung chung. "
                        "Dòng '>' = nguyên văn nguồn đã máy kiểm, được trích trong ngoặc kép; "
                        "dòng '~' = diễn giải, CHỈ được kể lại ý, KHÔNG đặt trong ngoặc kép, "
                        "KHÔNG gọi là lời sách)\n" + body
                    )
        except Exception as e:
            logger.info("expert_context skip (%s): %s", agent_id, type(e).__name__)

    s12_block = ""
    if strata_school:
        try:
            from engine.yi_wiki.strata12_grounding import build_strata12_grounding_block
            s12_block = build_strata12_grounding_block(
                question,
                strata_school,
                chart_data=chart_data,
                limit=min(2, max(1, limit)) if fts_block else limit,
            )
        except Exception as e:
            logger.info("expert_context strata12 skip (%s): %s", agent_id, type(e).__name__)

    # Ưu tiên giữ trọn khối FTS5 (đúng ngân sách 6.000 ký tự của 4 môn cũ), chỉ ghép s12 nếu còn chỗ — tránh cắt giữa dòng.
    if fts_block and s12_block:
        if len(fts_block) + 2 + len(s12_block) <= _MAX_BLOCK_CHARS:
            return f"{fts_block}\n\n{s12_block}"
        return fts_block[:_MAX_BLOCK_CHARS]
    combined = fts_block or s12_block
    if not combined:
        return ""
    if len(combined) > _MAX_BLOCK_CHARS:
        cut = combined[:_MAX_BLOCK_CHARS]
        combined = cut.rsplit("\n", 1)[0] if "\n" in cut else cut
    return combined

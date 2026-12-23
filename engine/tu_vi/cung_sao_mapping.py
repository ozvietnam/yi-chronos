"""CUNG_SAO_TO_SECTION mapping — autogen từ DB atoms tags.

Pull atoms từ atomic_questions, parse `subject_identifiers` JSON (mapping
sao/palace từ tag), group by (sao, palace, school) → return list atom_ids.

Used by OutputFiller v2 để pull atoms relevant cho (sao × cung) trong lá số.

Built 2026-06-10 Phase A2.
"""
from __future__ import annotations

import json
import re
import sqlite3
import unicodedata
from collections import defaultdict
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "data" / "yi_wiki" / "wiki.sqlite3"

# Canonical name mappings (Vietnamese → canonical kebab)
PALACE_CANON = {
    "menh": "menh", "thân": "than", "than": "than",
    "phu_mau": "phu_mau", "phụ_mẫu": "phu_mau",
    "phuc_duc": "phuc_duc", "phúc_đức": "phuc_duc",
    "dien_trach": "dien_trach", "điền_trạch": "dien_trach",
    "quan_loc": "quan_loc", "quan_lộc": "quan_loc",
    "no_boc": "no_boc",
    "thien_di": "thien_di", "thiên_di": "thien_di",
    "tat_ach": "tat_ach", "tật_ách": "tat_ach",
    "tai_bach": "tai_bach", "tài_bạch": "tai_bach",
    "tu_tuc": "tu_tuc",
    "phu_the": "phu_the", "phu_thê": "phu_the",
    "huynh_de": "huynh_de", "huynh_đệ": "huynh_de",
}

STAR_CANON_PREFIX = "star:"
PALACE_CANON_PREFIX = "palace:"


def parse_tags(subject_json: str | None) -> dict:
    if not subject_json:
        return {}
    try:
        return json.loads(subject_json)
    except (json.JSONDecodeError, TypeError):
        return {}


def normalize_palace(p: str) -> str:
    p_norm = p.lower().strip().replace(" ", "_").replace("-", "_")
    return PALACE_CANON.get(p_norm, p_norm)


def normalize_star(s: str) -> str:
    return s.lower().strip().replace(" ", "_").replace("-", "_")


# Cache module-level — mapping gọi ~50 lần/request (mỗi sao × cung 1 lần),
# query DB 1 lần là đủ. Re-ingest atoms thì restart API (hoặc gọi invalidate).
_MAPPING_CACHE: tuple | None = None


def invalidate_mapping_cache():
    global _MAPPING_CACHE
    _MAPPING_CACHE = None


CORPUS_CU_THIEN_LUONG = "tu-vi-nghiem-ly-toan-thu-thien-luong"
_TEN_CU = re.compile(r"(?:cụ|ông|thầy|tác giả|học phái|phái|theo)\s+Thiên Lương|Thiên Lương\s+tiên sinh", re.I)


def nhac_sao_thien_luong(chu: str | None) -> bool:
    """Câu có nhắc sao Thiên Lương không (bỏ các chỗ gọi tên cụ Thiên Lương). "Cơ Lương", "Dương Lương" vẫn tính."""
    return "Lương" in _TEN_CU.sub("", unicodedata.normalize("NFC", chu or ""))


Y_MO_CUA = PROJECT_ROOT / "data" / "tu_vi" / "y_mo_cua.json"


def y_mo_cua() -> dict[int, dict]:
    """{mã ý: thẻ} các ý ĐÃ DUYỆT được mở cửa thêm, thẻ sao × cung lấy theo mục sách (ADR-0022)."""
    try:
        return {int(k): v for k, v in json.loads(Y_MO_CUA.read_text(encoding="utf-8"))["y"].items()}
    except (OSError, KeyError, ValueError):
        return {}


def _them_y_mo_cua(conn: sqlite3.Connection, mapping: dict) -> None:
    """Thêm sau các ý cũ. Câu gốc đã đổi (lệch dấu vân) hoặc không còn dấu duyệt thì bỏ qua."""
    from engine.tinh_hoa.loi_de import van_tay
    the = y_mo_cua()
    ma = sorted(the)
    for k in range(0, len(ma), 800):
        lo = ma[k:k + 800]
        for r in conn.execute(f"""
            SELECT a.atom_id, a.section_id, a.confidence, a.founder_verified, a.source_quote, c.book_corpus_id AS school
              FROM atomic_questions a JOIN chunks_v2 c ON c.chunk_id = a.chunk_id
             WHERE a.founder_verified = 1 AND a.atom_id IN ({",".join("?" * len(lo))}) ORDER BY a.atom_id""", lo):
            t = the[r["atom_id"]]
            if van_tay(r["source_quote"] or "") != t["van"]:
                continue
            # Mỗi cặp sao sách nêu là một lối vào riêng: lá phải có ĐỦ cặp ấy trong cùng cung.
            for sao, can in [(s, c) for s in t["sao"] for c in t.get("cap") or [t["sao"] if len(t["sao"]) > 1 else None]]:
                mapping[(sao, t["cung"])].append({
                    "atom_id": r["atom_id"], "section_id": r["section_id"], "school": r["school"], "confidence": r["confidence"],
                    "founder_verified": 1, "is_case_study": 0, "gender": None, "menh_chi_ref": None, "is_weak": 0,
                    "combo_need": can, "combo_scope": "same", "pos_chi": t.get("chi"), "phu_only": 0})


def build_mapping() -> dict:
    """Build mapping: (star, palace) → list[(school, atom_id, section_id, confidence)].

    Returns dict[tuple[star, palace], list[dict]]. Cached module-level.
    """
    global _MAPPING_CACHE
    if _MAPPING_CACHE is not None:
        return _MAPPING_CACHE
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    rows = conn.execute("""
        SELECT
            a.atom_id, a.section_id, a.subject_identifiers, a.confidence, a.founder_verified, a.source_quote,
            c.book_corpus_id as school
        FROM atomic_questions a
        JOIN chunks_v2 c ON c.chunk_id = a.chunk_id
        WHERE c.book_corpus_id IN (
            'trung-chau-tu-vi-dau-so-2',
            'tu-vi-dau-so-toan-thu-vu-tai-luc',
            'tu-vi-nghiem-ly-toan-thu-thien-luong',
            'tu-vi-ham-so',
            'tu-vi-dau-so-toan-thu-zh',
            'tuvi-bon-ba-tiktok',
            'tu-vi-huy-tuan-tiktok',
            'nguyet-do-so-menh-tiktok'
        )
        AND (a.extracted_by LIKE 'sub-agent%' OR a.extracted_by = 'legacy-q1q3-ingest')
        AND a.founder_verified >= 0  -- ý đã loại thì không vào bài (ADR-0022)
        -- Kênh #2 Huy Tuấn: LOẠI vùng lá chắn đạo đức (anti_paradigm) + quan điểm chưa kiểm chứng
        -- khỏi luận sao×cung tích cực — chúng chỉ là ví dụ-để-TRÁNH cho sage, không phải tri thức luận.
        AND a.subject_identifiers NOT LIKE '%"anti_paradigm"%'
        AND a.subject_identifiers NOT LIKE '%"quan_diem"%'
    """).fetchall()

    mapping: dict[tuple[str, str], list[dict]] = defaultdict(list)
    untagged = 0

    for r in rows:
        subj = parse_tags(r["subject_identifiers"])
        # PRECISION (2026-06-13): khóa mapping theo SAO CHỦ NGỮ (star_primary).
        # primary có → atom MẠNH (sao đứng chủ đề câu). primary rỗng → dùng star
        # broad nhưng đánh dấu YẾU (chỉ dùng khi cung thiếu atom mạnh).
        primary = subj.get("star_primary")
        if primary:
            stars, is_weak = primary, 0
        else:
            stars, is_weak = (subj.get("star", []) or subj.get("sao", [])), 1
        palaces = subj.get("palace", []) or subj.get("cung", [])

        # Cụ Thiên Lương (tác giả) trùng tên sao Thiên Lương: máy gắn thẻ sao cho câu chỉ nhắc tên cụ.
        if r["school"] == CORPUS_CU_THIEN_LUONG and "thien_luong" in stars and not nhac_sao_thien_luong(r["source_quote"]):
            stars = [x for x in stars if x != "thien_luong"]
            primary = [x for x in (primary or []) if x != "thien_luong"]

        if not stars or not palaces:
            untagged += 1
            continue

        is_case = subj.get("is_case_study", 0) or subj.get("is_boilerplate", 0)
        gender = subj.get("gender")  # "F" | "M" | None
        menh_ref = subj.get("menh_chi_ref")  # mệnh người khác ở chi này
        # Lỗ #6: combo nhiều sao chỉ khớp khi lá số đủ sao (same/tuchinh)
        combo_need = [normalize_star(x) for x in primary] if (primary and len(primary) >= 2) else None
        combo_scope = subj.get("combo_scope")
        pos_chi = subj.get("pos_chi")  # atom neo vị trí chi cụ thể
        phu_only = subj.get("primary_phu_only", 0)  # chủ-thể toàn phụ tinh
        for star in stars:
            for palace in palaces:
                s = normalize_star(star)
                p = normalize_palace(palace)
                mapping[(s, p)].append({
                    "atom_id": r["atom_id"],
                    "section_id": r["section_id"],
                    "school": r["school"],
                    "confidence": r["confidence"],
                    "founder_verified": r["founder_verified"],
                    "is_case_study": is_case,
                    "gender": gender,
                    "menh_chi_ref": menh_ref,
                    "is_weak": is_weak,
                    "combo_need": combo_need,
                    "combo_scope": combo_scope,
                    "pos_chi": pos_chi,
                    "phu_only": phu_only,
                })

    _them_y_mo_cua(conn, mapping)
    conn.close()
    _MAPPING_CACHE = (dict(mapping), untagged)
    return _MAPPING_CACHE


def get_atoms_for(star: str, palace: str) -> list[dict]:
    """Get atoms for (star, palace) combo, sorted by founder_verified desc + confidence desc."""
    s = normalize_star(star)
    p = normalize_palace(palace)
    mapping, _ = build_mapping()  # cached in production
    items = mapping.get((s, p), [])
    return sorted(items, key=lambda x: (-x["founder_verified"], -x["confidence"]))


if __name__ == "__main__":
    # Generate full mapping + summary
    mapping, untagged = build_mapping()
    print(f"Total mappings: {len(mapping)}")
    print(f"Atoms untagged (no star/palace tag): {untagged}")
    print()
    print("Top 20 (star, palace) combos by atom count:")
    sorted_combos = sorted(mapping.items(), key=lambda x: -len(x[1]))[:20]
    for (s, p), atoms in sorted_combos:
        schools = set(a["school"] for a in atoms)
        print(f"  {s:20s} × {p:15s} = {len(atoms):3d} atoms ({len(schools)} schools)")

    # Save mapping JSON for OutputFiller v2
    out_path = PROJECT_ROOT / "data" / "tu_vi_cung_sao_mapping.json"
    save_data = {
        f"{s}__{p}": atoms
        for (s, p), atoms in mapping.items()
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({
            "mappings": save_data,
            "stats": {
                "total_combos": len(mapping),
                "untagged_atoms": untagged,
                "total_atoms_mapped": sum(len(v) for v in mapping.values()),
            }
        }, f, ensure_ascii=False, indent=2)
    print()
    print(f"✅ Saved mapping to {out_path}")

"""Hồi quy Đợt 129 (QA Ca 303b — YITUVI-STARPROF-P1): lọc sạch khóa bộ nhớ nội bộ, đường dẫn mã, và nhãn quy tắc ở star-profiles."""

from __future__ import annotations

import re
from pathlib import Path

from api.tu_vi_routes import tu_vi_star_profiles
from engine.tu_vi.ngu_hanh_nen import vong_sinh_khac
from engine.tu_vi.ngu_uan import sanitize_public_obj, sanitize_public_text

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN = re.compile(
    r"founder|source_quote|cross-ref|Iron\s*(?:Rule|#|\d{4}|chốt)|\bparadigm\b|\bengine\b|engine/|engine\.|data/|docs/|scratchpad/|CLAUDE\.md|GOAL-THU-THU|task\s+[a-z0-9]{6,}\b|result\.[a-z0-9_]+|wiki\.sqlite3|tuvibonba_ngu_uan\.json|kinh_duong\.json|CONFLICT MAPPING|conflict đa-nguồn|first_page|occurrences|\batoms?\b|atom_id|\bpredict\b|field mieu_ham|phải em suy diễn|suy đoán của em|suy diễn(?:\s+nhất quán)?\s+của em|em nêu\s+(?:cả hai|đúng)|Anh giao|WHERE sao_vi=|\blop=|đã grep|\bBash\b|\bverbatim\b|\bclaim\b|\bpassages\b|NAP_AM_MAP|ATTRIBUTION|\bposition\b|sao_noi_dung|atomic_questions|concept_dict",
    re.I,
)


def _walk_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _walk_strings(v)
    elif isinstance(obj, list):
        for x in obj:
            yield from _walk_strings(x)


def test_sanitize_public_text_strips_real_leak_templates() -> None:
    samples = [
        "Đây là lý do paradigm bắt buộc (cross-ref memory founder_mo_hinh_hinh_thanh_con_nguoi).",
        "kẻo lại thành bói sai như Iron Rule #4 vẫn nhắc",
        "Nhưng nhớ Iron #4/#6: miếu vượng KHÔNG có nghĩa số sướng",
        "Theo NL2 của Đằng Sơn — engine/yi_lexicon/dang_son_toolkit.md: ngũ hành là mô hình XẤP XỈ",
        "concept_dict — engine.tu_vi.concept_dict.lookup('Cự Môn') = 'Sao thị phi', first_page 51, occurrences 22.",
        "CONFLICT MAPPING giữa hai phái (Iron Rule #3 — đa trường phái độc lập, không ép về 1 phái)",
        "Bảng độ sáng (engine/tu_vi/mieu_vuong_ham.py — data/tu_vi/mieu_vuong_ham.json) trả None (Bash 2026-07-03).",
        "Tổng hợp từ 50 atoms từ data/yi_wiki/wiki.sqlite3 bảng sao_noi_dung, 'first_page': 17, 'occurrences': 15.",
        "Không phải em suy diễn — xem cross-ref engine ngu_hanh_nen và atomic_questions.",
        "sao_noi_dung_synth",
        "Xem wiki.sqlite3, tuvibonba_ngu_uan.json, docs/design/lo-trinh-nghien-cuu-tu-vi-ngu-uan.md dòng 43, founder_verified>=0, source_quote, atom_id=12, WHERE sao_vi='Tử Vi', lop=def, đã grep, không phải suy đoán của em, em nêu cả hai, Anh giao.",
        "Lấy (task wxb3uwgct, result.portraits[0]), (task whu50klyl, result.tuvi), ([[GOAL-THU-THU]]), (GOAL-THU-THU), CLAUDE.md, (mẫu chuẩn scratchpad/phu_tinh_ngu_uan/kinh_duong.json), kinh_duong.json, đã founder duyệt, KHÔNG claim trích verbatim, passages có Thiên Phủ, conflict đa-nguồn hợp lệ.",
    ]
    for raw in samples:
        cleaned = sanitize_public_text(raw)
        assert not FORBIDDEN.search(cleaned), f"Vẫn còn rò: {raw!r} -> {cleaned!r}"
        assert sanitize_public_text(cleaned) == cleaned, f"Không idempotent: {cleaned!r}"
    # Bảo toàn URL, danh từ tiếng Anh 'iron', chữ hoa đầu câu, không lặp cụm từ
    assert sanitize_public_text("https://example.com/data/tu-vi/guide.html") == "https://example.com/data/tu-vi/guide.html"
    assert "iron" in sanitize_public_text("giàu iron để khỏe")
    assert sanitize_public_text("Atoms luận từ sách").startswith("Mục tư liệu luận")
    dup_cd = sanitize_public_text("concept_dict — engine.tu_vi.concept_dict.lookup('Tử Vi')")
    assert dup_cd == "từ điển khái niệm"
    dup_ds = sanitize_public_text("(engine.tu_vi.mieu_vuong_ham.level_at, data/tu_vi/mieu_vuong_ham.json)")
    assert dup_ds == "(bảng độ sáng)"
    assert sanitize_public_text("A / ... B") == "A / ... B"
    # Giữ nguyên số/bool/khóa dict
    obj = {"built_from_atoms": 50, "text": "Iron Rule #3 — 50 atoms"}
    res = sanitize_public_obj(obj)
    assert res["built_from_atoms"] == 50
    assert not FORBIDDEN.search(res["text"])


def test_star_profiles_and_ngu_hanh_nen_clean() -> None:
    from fastapi import Request, Response

    assert not [s for s in _walk_strings(vong_sinh_khac()) if FORBIDDEN.search(s)]
    data = tu_vi_star_profiles(Request(scope={"type": "http", "headers": []}), Response())
    hits = [s for s in _walk_strings(data) if FORBIDDEN.search(s)]
    assert not hits, f"star-profiles còn rò: {hits[:5]}"


def test_chinh_tinh_library_panel_replaces_atoms_label() -> None:
    vue = (ROOT / "client/webapp/src/components/ChinhTinhLibraryPanel.vue").read_text(encoding="utf-8")
    assert "built_from_atoms }} atoms" not in vue
    assert "built_from_atoms }} mục tư liệu" in vue

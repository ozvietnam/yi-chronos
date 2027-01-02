# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 59: toàn bộ từ điển `engine.bat_tu.concept_glossary` sạch tiếng Anh kỹ thuật
và không rò mã nội bộ (`Iron Rule`, `Engine ... .py`, `Day Master`, `DM`, `Paradigm`, `case `)
ra giao diện người dùng.
"""
from __future__ import annotations

import re

from engine.bat_tu.concept_glossary import (
    GLOSSARY,
    auto_highlight_text,
    glossary_explain,
    render_concept_markdown,
)

_FORBIDDEN_RE = re.compile(
    r"(Day Master|\bDM\b|Iron Rule|\bEngine\b|\.py\b|\bwire\b|\bdominant\b|\bconfirm\b|\bparadigm\b|\bcase\s+\d+)",
    re.IGNORECASE,
)


def test_glossary_clean_vietnamese_for_all_entries() -> None:
    assert len(GLOSSARY) >= 30
    leaks: list[str] = []
    for key, cd in GLOSSARY.items():
        fields = [
            cd.ten_han_viet,
            cd.nghia_co_ban,
            cd.han_viet_explained,
            cd.iron_rule_link,
            render_concept_markdown(key),
        ]
        for ts in cd.trich_sach:
            fields.append(ts.get("sach", ""))
            fields.append(ts.get("noi_dung", ""))
        for txt in fields:
            m = _FORBIDDEN_RE.search(txt or "")
            if m:
                leaks.append(f"{key}: {m.group(0)!r} in {txt[:100]!r}")
    assert not leaks, "\n".join(leaks)


def test_glossary_lookup_and_highlight_still_work() -> None:
    tip = glossary_explain("nhật_chủ", depth="tooltip")
    assert tip is not None and "Nhật Chủ" in tip["ten"]
    hits = auto_highlight_text("Lá này xét Nhật Chủ và Tòng Cách để chọn Dụng Thần.")
    keys = {h["key"] for h in hits}
    assert {"nhật_chủ", "tòng_cách", "dụng_thần"}.issubset(keys)
    # Không tự trỏ chính nó trong **Liên quan:**
    md = render_concept_markdown("nhật_chủ")
    assert "**Liên quan:**" in md
    rel_line = next(ln for ln in md.splitlines() if ln.startswith("**Liên quan:**"))
    assert "Nhật Chủ" not in rel_line, rel_line
    assert "Tứ Trụ" in rel_line, rel_line


def test_p3_polish_tz_cache_short_query_and_delete_auth() -> None:
    from fastapi.testclient import TestClient
    import api.main as main_mod
    from engine.yi_hermes.glossary import expand_public_glossary_queries
    from engine.tu_vi.ngu_hanh_nen import sinh_khac_che_hoa_payload
    from engine.tu_vi.do_hinh_co import do_hinh_payload

    assert isinstance(main_mod._AVAILABLE_TIMEZONES, frozenset)
    assert "Asia/Ho_Chi_Minh" in main_mod._AVAILABLE_TIMEZONES
    assert expand_public_glossary_queries("i") == ["i"]
    assert "Aspect" in expand_public_glossary_queries("góc")
    assert "p108-110" not in sinh_khac_che_hoa_payload()["nguon"]
    assert "tr. 108–110" in sinh_khac_che_hoa_payload()["nguon"]
    assert "tr.66" not in repr(do_hinh_payload())
    r_del = TestClient(main_mod.app).delete("/api/yi-hermes/glossary/term/Aspect")
    assert r_del.status_code == 401, (r_del.status_code, r_del.text)


def test_public_concept_dict_attaches_16_plain_dual_entries_cleanly() -> None:
    from engine.bat_tu.concept_glossary import _GLOSSARY_PLAIN_MAP, public_concept_dict
    from engine.bat_tu.public_sanitize import clean_bat_tu_public_text

    assert len(_GLOSSARY_PLAIN_MAP) == 16
    for key in _GLOSSARY_PLAIN_MAP:
        assert key in GLOSSARY, f"Khóa {key} không có trong GLOSSARY"
        pub = public_concept_dict(GLOSSARY[key])
        assert "case_diengiai_fn" not in pub and "iron_rule_link" not in pub
        pd = pub.get("plain_dual")
        assert isinstance(pd, dict), key
        assert pd.get("plain_label"), key
        assert pd.get("tuong_thien_nhien"), key
        assert pd.get("tuong_doi_song_hien_dai"), key
        for v in pd.values():
            if isinstance(v, str):
                assert not _FORBIDDEN_RE.search(v), (key, v)
                assert clean_bat_tu_public_text(v) == v, (key, v)
    # Khóa nhóm không có ánh xạ 1:1 thì không ép gắn sai
    assert "plain_dual" not in public_concept_dict(GLOSSARY["ấn_tỷ"])


def test_glossary_tier1_definitions_remove_feudal_stigma() -> None:
    feudal_terms = (
        "vợ lẽ", "vợ chính", "MẸ KẾ", "MẸ ĐẺ", "chim cú", "cướp ăn của con",
        "hợp lễ", "kẻ cường", "lên chức", "như vua", "SUY BỆNH", "Phải tránh",
        "Vận xấu", "phản đồ", "Mẹ + Anh em", "đắc phú quý", "vẫn cát", "thì cát", "dễ vỡ",
    )
    for key in (
        "chính_ấn", "thiên_ấn", "kiếp_tài", "quan_sát", "tài",
        "lâm_quan", "đế_vượng", "bệnh", "hỉ_thần", "kỵ_thần",
        "tòng_tài", "tòng_sát", "tòng_cường", "trung_hòa", "bệnh_thuốc", "nguyên_lưu", "hư_phù",
    ):
        cd = GLOSSARY[key]
        text = f"{cd.nghia_co_ban} {cd.han_viet_explained}"
        for bad in feudal_terms:
            assert bad not in text, (key, bad, text)
    assert "không phải chẩn đoán bệnh lý y khoa" in GLOSSARY["bệnh"].nghia_co_ban
    assert "không phải chẩn đoán y khoa" in GLOSSARY["bệnh_thuốc"].nghia_co_ban


def test_glossary_uses_traditional_chinese_no_18_simplified_variants() -> None:
    forbidden_simplified = "临从伤关杀枭气药虚财长颠极损胜数余强"
    hits: list[str] = []
    for key, cd in GLOSSARY.items():
        for field_name, val in (
            ("chu_han", cd.chu_han),
            ("han_viet_explained", cd.han_viet_explained),
        ):
            bad = [ch for ch in forbidden_simplified if ch in (val or "")]
            if bad:
                hits.append(f"{key}.{field_name}: {bad} in {val!r}")
    assert not hits, "\n".join(hits)

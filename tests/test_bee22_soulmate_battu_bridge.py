# -*- coding: utf-8 -*-
"""Kiểm thử Bee 22 — Cầu nối Hồ sơ Bạn Tri Kỷ Sống (decisions/0060 + 0061)."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import pytest

from engine.cross_paradigm.soulmate_battu_bridge import (
    ACTIVE_DILEMMAS,
    CAREER_ROLES,
    CAREER_SECTORS,
    DISCIPLINES,
    ELEMENTS,
    analyze_career_dung_than,
    analyze_name_numerology_bridge,
    build_soulmate_battu_context,
    resolve_life_stage_gender_lens,
    route_active_dilemma,
)
from engine.hermes_guard import paradigm_violations

ROOT = Path(__file__).resolve().parents[1]
RESTORED_BOOKS = ROOT / "data" / "restored_books"

_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_SCARE_RE = re.compile(
    r"đại\s+hung|phá\s+sản|chết\s+chóc|sẽ\s+gặp\s+họa|sẽ\s+gặp\s+hoạ|chắc\s+chắn|"
    r"cô\s+độc|tuyệt\s+tự|đứt\s+gân|họa\s+bất\s+ngờ|hoạ\s+bất\s+ngờ|tai\s+họa|tai\s+hoạ|"
    r"tàn\s+tật|hiểm\s+họa|đổ\s+vỡ|tuyệt\s+mệnh|đoản\s+mệnh|khắc\s+vợ|khắc\s+chồng|"
    r"sát\s+phu|sát\s+thê|tái\s+giá|nữ\s+mệnh|nam\s+mệnh|cô\s+quả|đàn\s+bà|đàn\s+ông|"
    r"phái\s+yếu|phái\s+mạnh",
    re.IGNORECASE,
)


def _walk_strings(obj: Any):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _walk_strings(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from _walk_strings(v)


def _assert_clean_payload(payload: dict[str, Any]) -> None:
    dumped = json.dumps(payload, ensure_ascii=False)
    assert "public-domain" not in dumped.lower(), "Rò chuỗi PUBLIC-DOMAIN thô"
    for text in _walk_strings(payload):
        assert not _CJK_RE.search(text), f"Chứa chữ Hán (CJK): {text!r}"
        hit = _SCARE_RE.search(text)
        assert not hit, f"Chứa từ hù dọa/định kiến giới {hit.group(0)!r}: {text!r}"
        assert not paradigm_violations(text), f"Vi phạm paradigm_violations: {text!r}"


def _ngrams4(text: str) -> set[tuple[str, ...]]:
    tokens = re.findall(r"\w+", text.lower())
    return {tuple(tokens[i : i + 4]) for i in range(max(0, len(tokens) - 3))}


def _extract_narrative(ctx: dict[str, Any]) -> str:
    """Rút toàn bộ câu diễn giải đời thường của một hồ sơ để đo trùng lặp 4-gram."""
    parts: list[str] = []
    lens = ctx["life_stage_gender_lens"]
    parts.extend([
        lens["headline"],
        lens["focus_note"],
        *lens["top_priorities"],
    ])
    car = ctx["career_context"]
    if car["valid"]:
        parts.extend([car["summary"], car["reflection_2027"], car["safeguard"]])
    num = ctx["name_numerology"]
    if num["available"]:
        parts.extend([
            num["chaldean"]["note"],
            num["soul_vs_personality"]["interpretation"],
            num["personal_year_bridge"]["interpretation"],
        ])
        comp = num.get("current_name_compensation")
        if comp:
            parts.append(comp["interpretation"])
    dil = ctx["dilemma_routing"]
    if dil["active"]:
        parts.extend([dil["routing_reason"], dil["weekly_action"]])
    return " ".join(parts)


def test_life_stage_gender_lens_4x2_and_under_18() -> None:
    cases = [
        ("2006-03-10", "nam", "khoi_lap", False, 100),   # 21
        ("2003-08-20", "nữ", "khoi_lap", False, 100),    # 24
        ("1995-05-12", "nam", "but_pha", False, 100),    # 32
        ("1989-11-04", "nữ", "but_pha", False, 100),     # 38
        ("1980-02-15", "nam", "giu_co_nghiep", False, 100),  # 47
        ("1974-09-30", "nữ", "giu_co_nghiep", False, 100),   # 53
        ("1970-06-15", "nam", "an_hoa", True, 115),      # 57
        ("1965-12-01", "nữ", "an_hoa", True, 115),       # 62
    ]
    seen_pairs = set()
    for bdate, gender, expected_stage, auto_large, scale_pct in cases:
        res = resolve_life_stage_gender_lens(bdate, gender, reference_year=2027)
        assert res["valid"] is True
        assert res["stage"] == expected_stage
        assert res["gender"] == gender
        assert res["auto_large_text"] is auto_large
        assert res["font_scale_pct"] == scale_pct
        assert res["bias_guard_active"] is True
        seen_pairs.add((res["stage"], res["gender"]))
        _assert_clean_payload(res)
    assert len(seen_pairs) == 8

    # Kiểm nhánh tuổi < 18 dịu dàng & tôn trọng
    young = resolve_life_stage_gender_lens("2012-07-07", "nữ", reference_year=2027)
    assert young["valid"] is True
    assert young["stage"] == "nen_tang"
    assert young["pronoun_vi"] == "bạn"
    assert young["auto_large_text"] is False
    assert young["font_scale_pct"] == 100
    _assert_clean_payload(young)


def test_career_matrix_all_36_combinations() -> None:
    wealth_roles_seen = set()
    relations_seen = set()
    count = 0
    for r_idx, role in enumerate(CAREER_ROLES):
        for s_idx, sector in enumerate(CAREER_SECTORS):
            dung_than = ELEMENTS[(r_idx + s_idx) % len(ELEMENTS)]
            hy = [ELEMENTS[(r_idx + s_idx + 1) % len(ELEMENTS)]]
            ky = [ELEMENTS[(r_idx + s_idx + 3) % len(ELEMENTS)]]
            out = analyze_career_dung_than(
                role, sector, dung_than, hy_than_elements=hy, ky_than_elements=ky, reference_year=2027
            )
            assert out["valid"] is True
            assert out["relation"] in ("ho_tro", "bo_tro", "tiet_che")
            assert out["wealth_role"] in ("nguoi_mo_duong", "nguoi_giu_kho", "co_van_chuyen_mon")
            assert out["reflection_2027"]
            assert "2027" in out["reflection_2027"]
            wealth_roles_seen.add(out["wealth_role"])
            relations_seen.add(out["relation"])
            _assert_clean_payload(out)
            count += 1
    assert count == 36
    assert wealth_roles_seen == {"nguoi_mo_duong", "nguoi_giu_kho", "co_van_chuyen_mon"}
    assert relations_seen == {"ho_tro", "bo_tro", "tiet_che"}


def test_name_numerology_pythagoras_chaldean_and_zero_pii() -> None:
    birth_name = "Nguyễn Minh An"
    curr_name = "An"
    out = analyze_name_numerology_bridge(
        birth_name,
        current_name=curr_name,
        birth_date_iso="1990-05-15",
        dung_than_element="Mộc",
        reference_year=2027,
    )
    assert out["available"] is True
    assert out["has_full_birth_name"] is True
    assert out["has_current_name"] is True
    assert out["zero_pii_applied"] is True
    assert out["pythagorean"]["life_path"] > 0
    assert out["pythagorean"]["expression"] > 0
    assert out["pythagorean"]["soul_urge"] > 0
    assert out["pythagorean"]["personality"] > 0
    assert out["pythagorean"]["minor"] is not None
    assert out["chaldean"]["expression"] > 0
    assert out["chaldean"]["compound_raw"] > 0
    assert out["soul_vs_personality"]["bridge_gap"] >= 0
    assert out["current_name_compensation"]["checked"] is True
    assert out["personal_year_bridge"]["personal_year"] in range(1, 10)
    assert out["personal_year_bridge"]["nien_can_chi"] == "Đinh Mùi"

    # Zero-PII: tuyệt đối không rò tên gốc, tên không dấu, hay ngày sinh thô
    dumped = json.dumps(out, ensure_ascii=False)
    for forbidden_pii in (
        birth_name,
        birth_name.lower(),
        "Nguyen Minh An",
        "NGUYEN MINH AN",
        "Nguyễn",
        "Minh",
        "1990-05-15",
    ):
        assert forbidden_pii not in dumped, f"Rò PII: {forbidden_pii!r}"
    # Tên ngắn "An" kiểm theo ranh từ để không đụng tiếng Việt "an tâm"/"an hòa"
    assert not re.search(r"\bAn\b", dumped), "Rò tên gọi thường dùng 'An'"
    _assert_clean_payload(out)

    # Kiểm chứng bù chữ số khuyết ngày sinh: "1990-05-15" thiếu {2, 3, 4, 6, 7, 8}; "Cường" có C=3, U=3, O=6, N=5, G=7
    comp = analyze_name_numerology_bridge(
        "Trần Gia Bảo",
        current_name="Cường",
        birth_date_iso="1990-05-15",
        dung_than_element="Thủy",
        reference_year=2027,
    )
    assert comp["current_name_compensation"]["fills_any_missing_birth_digit"] is True
    assert 3 in comp["current_name_compensation"]["filled_birth_date_digits"]
    assert 6 in comp["current_name_compensation"]["filled_birth_date_digits"]
    assert 7 in comp["current_name_compensation"]["filled_birth_date_digits"]
    dumped2 = json.dumps(comp, ensure_ascii=False)
    assert "Trần" not in dumped2 and "Cường" not in dumped2 and "Bảo" not in dumped2
    _assert_clean_payload(comp)

    # Chỉ có current_name, thiếu full_birth_name vẫn chạy an toàn và không rò tên
    only_curr = analyze_name_numerology_bridge(
        "",
        current_name="Minh",
        birth_date_iso="1994-03-11",
        dung_than_element="Hỏa",
        reference_year=2027,
    )
    assert only_curr["available"] is True
    assert only_curr["has_full_birth_name"] is False
    assert only_curr["has_current_name"] is True
    assert only_curr["source_basis"] == "current_name_only"
    assert "Minh" not in json.dumps(only_curr, ensure_ascii=False)
    _assert_clean_payload(only_curr)


def test_active_dilemma_routes_all_6_and_real_pd_books() -> None:
    assert len(ACTIVE_DILEMMAS) == 6
    for key in ACTIVE_DILEMMAS:
        out = route_active_dilemma(
            key, life_stage="but_pha", dung_than_element="Hỏa", career_role="quan_ly"
        )
        assert out["active"] is True
        assert out["valid"] is True
        assert out["dilemma_key"] == key
        assert out["primary_discipline"] in DISCIPLINES
        assert out["cross_check_discipline"] in DISCIPLINES
        assert out["primary_discipline"] != out["cross_check_discipline"]
        assert out["weekly_action"]
        assert ". (" not in out["weekly_action"]
        assert len(out["source_books"]) == 2
        for book in out["source_books"]:
            assert book["is_public_domain"] is True
            assert book["book_dir_exists"] is True
            assert (RESTORED_BOOKS / book["book_id"]).is_dir(), (
                f"Không tìm thấy sách gốc PD: {book['book_id']}"
            )
        _assert_clean_payload(out)


def test_fail_closed_invalid_inputs() -> None:
    for bad in (None, "", "   ", True, False, 12345, "invalid-enum"):
        lens = resolve_life_stage_gender_lens(bad, bad, reference_year=2027)  # type: ignore[arg-type]
        assert lens["valid"] is False
        assert lens["auto_large_text"] is False
        assert lens["gender"] is None
        _assert_clean_payload(lens)

        car = analyze_career_dung_than(bad, bad, bad)  # type: ignore[arg-type]
        assert car["valid"] is False
        assert car["relation"] is None
        _assert_clean_payload(car)

        num = analyze_name_numerology_bridge(bad, current_name=bad, birth_date_iso=bad)  # type: ignore[arg-type]
        assert num["available"] is False
        _assert_clean_payload(num)

        dil = route_active_dilemma(bad)  # type: ignore[arg-type]
        assert dil["active"] is False
        assert dil["source_books"] == []
        _assert_clean_payload(dil)

    # Tên toàn ký tự lạ/số không làm văng ngoại lệ
    weird = analyze_name_numerology_bridge("!!! 123 @@@", current_name="?", birth_date_iso="1992-04-12")
    assert weird["available"] is False
    assert "full_birth_name" in weird["invalid_inputs"]
    assert "current_name" in weird["invalid_inputs"]


def test_understanding_pct_monotonic_and_next_missing_prompt() -> None:
    empty = build_soulmate_battu_context()
    assert empty["understanding_pct"] == 0
    assert empty["next_missing_prompt"]["field"] == "birth_date_iso"

    s1 = build_soulmate_battu_context(birth_date_iso="1991-06-20")
    s2 = build_soulmate_battu_context(birth_date_iso="1991-06-20", dung_than_element="Thổ")
    s3 = build_soulmate_battu_context(
        birth_date_iso="1991-06-20",
        dung_than_element="Thổ",
        active_dilemma="ky_hop_dong",
    )
    s4 = build_soulmate_battu_context(
        birth_date_iso="1991-06-20",
        dung_than_element="Thổ",
        active_dilemma="ky_hop_dong",
        career_role="chu_dn",
        career_sector="thuong_mai_xnk",
    )
    full = build_soulmate_battu_context(
        birth_date_iso="1991-06-20",
        gender="nam",
        dung_than_element="Thổ",
        hy_than_elements=["Hỏa"],
        ky_than_elements=["Mộc"],
        career_role="chu_dn",
        career_sector="thuong_mai_xnk",
        full_birth_name="Lê Quang Huy",
        current_name="Huy",
        active_dilemma="ky_hop_dong",
    )
    assert s1["understanding_pct"] < s2["understanding_pct"] < s3["understanding_pct"] < s4["understanding_pct"] < full["understanding_pct"]
    assert full["understanding_pct"] == 100
    assert full["next_missing_prompt"] is None
    assert s1["next_missing_prompt"]["field"] == "dung_than_element"
    assert s2["next_missing_prompt"]["field"] == "active_dilemma"
    _assert_clean_payload(full)


def test_eight_diverse_profiles_max_jaccard4_below_035() -> None:
    profiles = [
        dict(
            birth_date_iso="2005-02-14",
            gender="nữ",
            dung_than_element="Mộc",
            hy_than_elements=["Thủy"],
            ky_than_elements=["Kim"],
            career_role="sinh_vien",
            career_sector="y_duoc_giao_duc",
            full_birth_name="Phạm Ngọc Lan",
            current_name="Lan",
            active_dilemma="doi_viec",
        ),
        dict(
            birth_date_iso="1998-07-23",
            gender="nam",
            dung_than_element="Hỏa",
            hy_than_elements=["Mộc"],
            ky_than_elements=["Thủy"],
            career_role="tu_do",
            career_sector="nghe_thuat_truyen_thong",
            full_birth_name="Trần Đức Khải",
            current_name="Khải",
            active_dilemma="tinh_cam",
        ),
        dict(
            birth_date_iso="1992-11-08",
            gender="nữ",
            dung_than_element="Kim",
            hy_than_elements=["Thổ"],
            ky_than_elements=["Hỏa"],
            career_role="chuyen_gia",
            career_sector="cong_nghe_san_xuat",
            full_birth_name="Vũ Thanh Hà",
            current_name="Hà",
            active_dilemma="ky_hop_dong",
        ),
        dict(
            birth_date_iso="1988-04-19",
            gender="nam",
            dung_than_element="Thủy",
            hy_than_elements=["Kim"],
            ky_than_elements=["Thổ"],
            career_role="chu_dn",
            career_sector="thuong_mai_xnk",
            full_birth_name="Đỗ Hoàng Nam",
            current_name="Nam",
            active_dilemma="hun_von",
        ),
        dict(
            birth_date_iso="1982-09-03",
            gender="nữ",
            dung_than_element="Thổ",
            hy_than_elements=["Hỏa"],
            ky_than_elements=["Mộc"],
            career_role="quan_ly",
            career_sector="tai_chinh_bds",
            full_birth_name="Bùi Mai Phương",
            current_name="Phương",
            active_dilemma="mua_nha",
        ),
        dict(
            birth_date_iso="1976-01-27",
            gender="nam",
            dung_than_element="Mộc",
            hy_than_elements=["Thủy"],
            ky_than_elements=["Thổ"],
            career_role="nhan_vien_vp",
            career_sector="dich_vu_doi_song",
            full_birth_name="Hoàng Văn Bình",
            current_name="Bình",
            active_dilemma="can_pin",
        ),
        dict(
            birth_date_iso="1969-10-12",
            gender="nữ",
            dung_than_element="Hỏa",
            hy_than_elements=["Mộc"],
            ky_than_elements=["Kim"],
            career_role="chu_dn",
            career_sector="dich_vu_doi_song",
            full_birth_name="Đặng Thị Thu",
            current_name="Thu",
            active_dilemma="hun_von",
        ),
        dict(
            birth_date_iso="1961-05-05",
            gender="nam",
            dung_than_element="Kim",
            hy_than_elements=["Thổ"],
            ky_than_elements=["Hỏa"],
            career_role="chuyen_gia",
            career_sector="tai_chinh_bds",
            full_birth_name="Ngô Trọng Tín",
            current_name="Tín",
            active_dilemma="can_pin",
        ),
    ]
    narratives: list[str] = []
    full_jsons: list[str] = []
    for prof in profiles:
        ctx = build_soulmate_battu_context(**prof, reference_year=2027)
        assert ctx["understanding_pct"] == 100
        _assert_clean_payload(ctx)
        # Kiểm Zero-PII cho mọi hồ sơ
        dumped = json.dumps(ctx, ensure_ascii=False)
        assert prof["full_birth_name"] not in dumped
        assert prof["birth_date_iso"] not in dumped
        narratives.append(_extract_narrative(ctx))
        full_jsons.append(dumped)

    for label, bucket in (("narrative", narratives), ("full_json", full_jsons)):
        sets = [_ngrams4(t) for t in bucket]
        max_j = 0.0
        worst_pair: tuple[int, int] = (-1, -1)
        for i in range(len(sets)):
            for j in range(i + 1, len(sets)):
                union = sets[i] | sets[j]
                if union:
                    score = len(sets[i] & sets[j]) / len(union)
                    if score > max_j:
                        max_j = score
                        worst_pair = (i, j)
        assert max_j < 0.35, f"{label} maxJaccard4={max_j:.4f} quá cao ở cặp {worst_pair}"


def test_dynamic_reference_year_sexagenary_and_solar_term_note() -> None:
    expected = (
        (2026, "Bính Ngọ", "đồng hành Hỏa"),
        (2027, "Đinh Mùi", "Hỏa sinh Thổ"),
        (2028, "Mậu Thân", "Thổ sinh Kim"),
        (2030, "Canh Tuất", "Thổ sinh Kim"),
    )
    for ref_year, can_chi, expected_rel in expected:
        ctx = build_soulmate_battu_context(
            birth_date_iso="1990-05-15",
            dung_than_element="Mộc",
            career_role="quan_ly",
            career_sector="thuong_mai_xnk",
            full_birth_name="Nguyễn Minh An",
            reference_year=ref_year,
        )
        dumped = json.dumps(ctx, ensure_ascii=False)
        assert can_chi in dumped, f"Năm {ref_year} thiếu Can-Chi {can_chi}"
        assert "nhịp vận năm" not in dumped
        if ref_year != 2027:
            assert "Đinh Mùi" not in dumped, f"Năm {ref_year} rò 'Đinh Mùi'"
            assert "2027" not in ctx["career_context"]["reflection_2027"]
            assert "2027" not in ctx["next_missing_prompt"]["benefit_now"]
        assert expected_rel in ctx["name_numerology"]["personal_year_bridge"]["interpretation"]
        assert ctx["name_numerology"]["personal_year_bridge"]["nien_can_chi"] == can_chi
        assert ctx["name_numerology"]["personal_year_bridge"]["personal_year_basis"] == "duong_lich_tu_01_01"
        note = ctx["name_numerology"]["personal_year_bridge"]["solar_term_boundary_note"]
        assert f"01/01/{ref_year}" in note and "Lập Xuân" in note
        if ref_year == 2027:
            assert "04/02/2027" in note
        _assert_clean_payload(ctx)

    # Prompt thiếu dung_than_element cũng phải format động năm 2030 (Canh Tuất)
    only_bdate = build_soulmate_battu_context(birth_date_iso="1990-05-15", reference_year=2030)
    assert only_bdate["next_missing_prompt"]["field"] == "dung_than_element"
    assert "Canh Tuất 2030" in only_bdate["next_missing_prompt"]["benefit_now"]
    assert "Đinh Mùi" not in only_bdate["next_missing_prompt"]["benefit_now"]

    # Fail-closed cho helper đọc manifest.json thật (P3)
    from engine.cross_paradigm.soulmate_battu_bridge import _read_book_public_domain
    assert _read_book_public_domain(RESTORED_BOOKS / "khong-ton-tai-pd") is False
    assert _read_book_public_domain(RESTORED_BOOKS / "bat-tu-cung-thong-bao-giam-lan-giang-vong-pd") is True


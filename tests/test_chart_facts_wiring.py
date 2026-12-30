# -*- coding: utf-8 -*-
"""Kiểm thử đấu nối Mốc 2: `chart_facts_tnow.py`, `strata12_grounding.py`, và `pack_bat_tu.json`."""
from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from engine.ai.expert_context import _STRATA12_AGENTS
from engine.bat_tu import cast_bat_tu
from engine.hoang_cuc.cast import cast_hoang_cuc
from engine.tu_vi.an_sao import cast_la_so
from engine.yi_wiki.chart_facts_tnow import (
    TNOW_DIAMOND_EXTRA_FLAGS,
    TNOW_PACK_AST_FLAGS,
    TNOW_SCHOOLS,
    extract_tnow_facts,
)
from engine.yi_wiki.strata12_grounding import (
    _extract_facts_from_chart,
    build_strata12_grounding_block,
)

_PACKS_DIR = Path(__file__).resolve().parents[1] / "engine" / "yi_wiki" / "packs"
_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+")


def _collect_ast_fields(node) -> set[str]:
    if not isinstance(node, dict):
        return set()
    out: set[str] = set()
    field = node.get("field")
    if isinstance(field, str) and field != "school_active":
        out.add(field)
    for val in node.values():
        if isinstance(val, dict):
            out |= _collect_ast_fields(val)
        elif isinstance(val, list):
            for item in val:
                out |= _collect_ast_fields(item)
    return out


def test_tnow_allowlist_matches_pack_hien_truong_100_pct():
    data = json.loads((_PACKS_DIR / "pack_hien_truong_tnow.json").read_text(encoding="utf-8"))
    found_by_school: dict[str, set[str]] = {}
    for card in data["rule_cards"]:
        sch = card["school"]
        found_by_school.setdefault(sch, set())
        found_by_school[sch] |= _collect_ast_fields(card.get("when_ast"))
        found_by_school[sch] |= _collect_ast_fields(card.get("unless_reversal_ast"))

    assert set(found_by_school.keys()) == TNOW_SCHOOLS
    for sch in sorted(TNOW_SCHOOLS):
        expected = found_by_school[sch]
        actual = set(TNOW_PACK_AST_FLAGS[sch])
        unmatched = sorted(expected - actual)
        extra = sorted(actual - expected)
        assert unmatched == [] and extra == [], f"{sch}: unmatched={unmatched}, extra={extra}"

        # Mọi cờ AST trong pack + diamond đều phải được chấp nhận khi truyền bool=True tường minh.
        for flag in sorted(actual | set(TNOW_DIAMOND_EXTRA_FLAGS.get(sch, frozenset()))):
            got = extract_tnow_facts(sch, {sch: {flag: True}})
            assert got.get(flag) is True, f"Flag dropped: {sch}.{flag}"

    # Mọi cờ T_now trong gói bổ sung W4 đều phải được chấp nhận qua TNOW_DIAMOND_EXTRA_FLAGS
    w4_pack = json.loads((_PACKS_DIR / "pack_w4_rule_cards_full_12_schools.json").read_text(encoding="utf-8"))
    for card in w4_pack["rule_cards"]:
        sch = card["school"]
        if sch not in TNOW_SCHOOLS:
            continue
        for flag in _collect_ast_fields(card.get("when_ast")) | _collect_ast_fields(card.get("unless_reversal_ast")):
            got = extract_tnow_facts(sch, {sch: {flag: True}})
            assert got.get(flag) is True, f"Flag W4 dropped: {card['card_id']} {sch}.{flag}"
        for vi_key in ("primary_statement_vi", "reversed_statement_vi", "why_root_vi"):
            assert not _CJK_RE.search(str(card.get(vi_key) or "")), f"CJK rò tại {card['card_id']}.{vi_key}"


def test_tnow_fail_closed_and_no_fabricated_flags():
    for sch in TNOW_SCHOOLS:
        assert extract_tnow_facts(sch, None) == {}
        assert extract_tnow_facts(sch, {}) == {}
        assert extract_tnow_facts(sch, {sch: "not-a-dict"}) == {}
        assert extract_tnow_facts(sch, {sch: 123}) == {}
        assert extract_tnow_facts(sch, {sch: {"unexpected_pii_field": True}}) == {}

    # Không dùng cho môn ngoài trục t_now
    assert extract_tnow_facts("bat_tu", {"bat_tu": {"mua_xuan_sinh_khi": True}}) == {}
    assert extract_tnow_facts("tu_vi", {"tu_vi": {"bit_kin_thieu_doi_luu": True}}) == {}

    # Từ chối kiểu không phải bool cho cờ hành vi / y khoa / sinh trắc / mặt bằng
    assert extract_tnow_facts(
        "dong_y_van_khi",
        {
            "dong_y_van_khi": {
                "di_nguoc_nhip_xuan": "yes",
                "dung_van_khi_thay_chan_doan": 1,
                "dat_dao_vi_duoi_lan_tren": None,
                "year": float("nan"),
                "month": True,
                "solar_month": 13,
                "nam": 1899,
            }
        },
    ) == {}
    assert extract_tnow_facts(
        "dong_y_van_khi",
        {"dong_y_van_khi": {"year": 2101, "nam": 2026.0, "month": 0, "date": "bad-date"}},
    ) == {}
    # Không tự suy cờ y khoa khi có năm/mùa hợp lệ
    dy_clean = extract_tnow_facts("dong_y_van_khi", {"dong_y_van_khi": {"date": "2026-04-10"}})
    assert dy_clean == {
        "mua_xuan_sinh_khi": True,
        "xet_nam_van_khi": True,
        "tham_chieu_van_khi_nam": True,
    }
    # Không suy sinh trắc nhân tướng từ ngày sinh / năm sinh
    assert extract_tnow_facts(
        "nhan_tuong_hoc",
        {"nhan_tuong_hoc": {"birth_date": "1990-05-15", "than_khi_on_dinh": "ổn"}},
    ) == {}
    # Không bịa hiện trạng mặt bằng phong thủy từ tọa độ hay năm sinh
    assert extract_tnow_facts(
        "phong_thuy",
        {"phong_thuy": {"birth_year": 1990, "bit_kin_thieu_doi_luu": 1}},
    ) == {}

    # Tương thích ngược top-level `than_khi_on_dinh` cho nhân tướng
    assert extract_tnow_facts("nhan_tuong_hoc", {"than_khi_on_dinh": True}) == {
        "than_khi_on_dinh": True
    }
    assert extract_tnow_facts(
        "nhan_tuong_hoc",
        {"than_khi_on_dinh": False, "nhan_tuong_hoc": {"than_khi_on_dinh": True}},
    ) == {"than_khi_on_dinh": True}

    # Cờ HAS_KEY when_ast truyền bool=False phải vắng mặt để không kích hoạt thẻ nhầm
    assert extract_tnow_facts(
        "dong_y_van_khi",
        {"dong_y_van_khi": {"tin_hieu_moi_som": False, "date": "2026-03-15", "mua_xuan_sinh_khi": False}},
    ) == {"xet_nam_van_khi": True, "tham_chieu_van_khi_nam": True}
    assert extract_tnow_facts(
        "nhan_tuong_hoc",
        {"nhan_tuong_hoc": {"ngoai_hinh_khac_biet": False, "co_phuong_phap_ren_luyen": False}},
    ) == {"co_phuong_phap_ren_luyen": False}


@pytest.mark.parametrize(
    "payload,expected_flag",
    [
        ({"month": 2}, "mua_xuan_sinh_khi"),
        ({"solar_month": 6}, "mua_ha_nang_luong_cao"),
        ({"month": 9}, "mua_thu_chuyen_se"),
        ({"solar_month": 12}, "mua_dong_sang_ngan"),
        ({"tiet_khi": "Lập xuân"}, "mua_xuan_sinh_khi"),
        ({"tiet_khi": "Hạ chí"}, "mua_ha_nang_luong_cao"),
        ({"tiet_khi": "Thu phân"}, "mua_thu_chuyen_se"),
        ({"tiet_khi": "Đông chí"}, "mua_dong_sang_ngan"),
        ({"date": "2026-02-01"}, "mua_dong_sang_ngan"),  # trước Lập Xuân 2026 → Đông thật
        ({"date": "2026-03-15"}, "mua_xuan_sinh_khi"),
        ({"date": "2026-06-15"}, "mua_ha_nang_luong_cao"),
        ({"date": "2026-09-15"}, "mua_thu_chuyen_se"),
        ({"date": "2026-12-15"}, "mua_dong_sang_ngan"),
        ({"season": "mua ha"}, "mua_ha_nang_luong_cao"),
    ],
)
def test_dong_y_season_derivation_from_real_calendar(payload, expected_flag):
    got = extract_tnow_facts("dong_y_van_khi", {"dong_y_van_khi": payload})
    assert got.get(expected_flag) is True
    other_seasons = {
        "mua_xuan_sinh_khi",
        "mua_ha_nang_luong_cao",
        "mua_thu_chuyen_se",
        "mua_dong_sang_ngan",
    } - {expected_flag}
    assert not (other_seasons & set(got.keys()))


def test_dong_y_year_bounds():
    for y in (1900, 2026, 2100):
        got = extract_tnow_facts("dong_y_van_khi", {"dong_y_van_khi": {"year": y}})
        assert got == {"xet_nam_van_khi": True, "tham_chieu_van_khi_nam": True}
    for y in (1899, 2101, True, False, "2026", 2026.5, float("inf")):
        assert extract_tnow_facts("dong_y_van_khi", {"dong_y_van_khi": {"nam": y}}) == {}


def test_end_to_end_grounding_wiring_and_zero_cjk():
    # ADR-0044: mai_hoa phải tiếp tục nằm ngoài _STRATA12_AGENTS
    assert "mai_hoa" not in _STRATA12_AGENTS

    # 1. Bát Tự lá thật + lá lịch sử miền Nam 1965 kích hoạt đảo chiều TN1-TN11
    bt_real = cast_bat_tu(birth_datetime_local="1990-05-15T10:30", gender="nam")
    f_bt = _extract_facts_from_chart("bat_tu", {"bat_tu": bt_real})
    assert f_bt["school_active"] is True
    assert f_bt["audit_tn1_tn11_context"] is True
    assert "self_party_pct" in f_bt
    blk_bt = build_strata12_grounding_block(
        "Cấu trúc lá số Bát Tự này nên đọc thế nào?",
        "bat_tu",
        chart_data={"bat_tu": bt_real},
    )
    assert blk_bt and not _CJK_RE.search(blk_bt)

    bt_1965 = cast_bat_tu(birth_datetime_local="1965-06-15T12:30", gender="nam", birth_mien="nam")
    f_bt_1965 = _extract_facts_from_chart("bat_tu", {"bat_tu": bt_1965})
    assert f_bt_1965["birth_tz_1943_1975_south_or_shift_2h"] is True

    # 2. Tử Vi lá thật
    tv_real = cast_la_so(
        lunar_month=3,
        lunar_day=14,
        hour_branch="Thìn",
        year_stem="Canh",
        year_branch="Ngọ",
        gender="nam",
    )
    f_tv = _extract_facts_from_chart("tu_vi", {"tu_vi": tv_real})
    assert f_tv["school_active"] is True
    assert isinstance(f_tv["hoa_ky_xung"], bool)
    assert isinstance(f_tv["vo_chinh_dieu"], bool)
    blk_tv = build_strata12_grounding_block(
        "Lá số Tử Vi cung Mệnh và tam phương tứ chính đọc sao?",
        "tu_vi",
        chart_data={"tu_vi": tv_real},
    )
    assert blk_tv and not _CJK_RE.search(blk_tv)

    # 3. Hoàng Cực 2026 thật
    hc_real = cast_hoang_cuc(2026, with_atoms=False)
    f_hc = _extract_facts_from_chart("hoang_cuc", {"hoang_cuc": hc_real})
    assert f_hc["school_active"] is True
    assert f_hc["year"] == 2026
    blk_hc = build_strata12_grounding_block(
        "Hoàng Cực năm 2026 thịnh suy thế nào?",
        "hoang_cuc",
        chart_data={"hoang_cuc": hc_real},
    )
    assert blk_hc and not _CJK_RE.search(blk_hc)

    # 4. Đông Y Vận Khí theo mùa thật & explicit bool đảo chiều
    dy_chart = {"dong_y_van_khi": {"date": "2026-03-15", "di_nguoc_nhip_xuan": True}}
    f_dy = _extract_facts_from_chart("dong_y_van_khi", dy_chart)
    assert f_dy["mua_xuan_sinh_khi"] is True and f_dy["di_nguoc_nhip_xuan"] is True
    blk_dy = build_strata12_grounding_block(
        "Vận khí mùa xuân theo tiết khí nên sinh hoạt thế nào?",
        "dong_y_van_khi",
        chart_data=dy_chart,
        limit=10,
    )
    assert blk_dy and "Đảo chiều phi tuyến" in blk_dy and not _CJK_RE.search(blk_dy)

    # 5. Phong Thủy & Nhân Tướng Học qua explicit bool
    pt_chart = {"phong_thuy": {"bit_kin_thieu_doi_luu": True}}
    f_pt = _extract_facts_from_chart("phong_thuy", pt_chart)
    assert f_pt["bit_kin_thieu_doi_luu"] is True
    blk_pt = build_strata12_grounding_block(
        "Phong thủy nhà ở tàng phong tụ khí đọc sao?",
        "phong_thuy",
        chart_data=pt_chart,
        limit=20,
    )
    assert blk_pt and "Đảo chiều phi tuyến" in blk_pt and not _CJK_RE.search(blk_pt)

    nt_chart = {"nhan_tuong_hoc": {"than_khi_on_dinh": True}}
    f_nt = _extract_facts_from_chart("nhan_tuong_hoc", nt_chart)
    assert f_nt["than_khi_on_dinh"] is True
    blk_nt = build_strata12_grounding_block(
        "Nhân tướng học đọc thần khí thế nào?",
        "nhan_tuong_hoc",
        chart_data=nt_chart,
        limit=20,
    )
    assert blk_nt and "Đảo chiều phi tuyến" in blk_nt and not _CJK_RE.search(blk_nt)


def test_pack_bat_tu_has_no_truncated_20_char_roles():
    data = json.loads((_PACKS_DIR / "pack_bat_tu.json").read_text(encoding="utf-8"))
    for mono in data["monographs"]:
        schema = mono.get("image_schema") or {}
        for idx, node in enumerate(schema.get("nodes") or []):
            role = str(node.get("role") or "")
            assert role.strip(), f"{mono['slug']} node[{idx}] role rỗng"
            assert len(role) != 20, f"{mono['slug']} node[{idx}] nghi cắt cụt 20 ký tự: {role!r}"
            assert len(role) <= 26, f"{mono['slug']} node[{idx}] quá dài ({len(role)}): {role!r}"
            assert not _CJK_RE.search(role), f"{mono['slug']} node[{idx}] chứa CJK: {role!r}"


def test_pack_w4_clean_customer_copy():
    import re
    data = json.loads(
        (_PACKS_DIR / "pack_w4_rule_cards_full_12_schools.json").read_text(encoding="utf-8")
    )
    bad_re = re.compile(
        r"revid=|UTF-16|\b[a-z]+_[a-z0-9_]+\b|\(\s*,|Python|holdout|\bD_4\b"
        r"|giao diện|mô-đun|trạng thái chưa xác minh|thông báo thẳng cho người dùng"
        r"|dữ liệu giữ ngoài|hàm băm|toán tử logic|bộ sinh quái|hàm bước nhảy",
        re.IGNORECASE,
    )
    cards = data.get("rule_cards") or []
    assert len(cards) >= 48, f"Số thẻ W4 quá ít: {len(cards)}"
    for card in cards:
        cid = card.get("card_id", "")
        ps = str(card.get("primary_statement_vi") or "").strip()
        assert ps.endswith((".", "!", "?", "”")), f"{cid}.primary_statement_vi thiếu dấu chấm cuối câu: {ps!r}"
        fields = [
            ("primary_statement_vi", card.get("primary_statement_vi") or ""),
            ("reversed_statement_vi", card.get("reversed_statement_vi") or ""),
            ("why_root_vi", card.get("why_root_vi") or ""),
        ]
        for idx, scen in enumerate(card.get("demo_scenarios") or []):
            fields.append((f"demo_scenarios[{idx}].label_vi", scen.get("label_vi") or ""))
        for fname, text in fields:
            assert not bad_re.search(text), f"{cid}.{fname} lộ từ khóa nội bộ/lỗi chữ: {text!r}"
            assert not _CJK_RE.search(text), f"{cid}.{fname} chứa CJK: {text!r}"

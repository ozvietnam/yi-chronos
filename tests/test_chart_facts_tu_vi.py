# -*- coding: utf-8 -*-
"""Kiểm thử đầu nối `engine.yi_wiki.chart_facts_tu_vi` cho 15 thẻ `pack_tu_vi.json`."""
from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi.an_sao import BRANCHES_TVI, cast_la_so
from engine.yi_wiki.chart_facts_tu_vi import (
    TU_VI_AST_FIELDS,
    TU_VI_FIELD_SOURCE,
    USER_CONTEXT_ONLY_FIELDS,
    extract_tu_vi_facts,
)
from engine.yi_wiki.strata12 import route_progressive_reading
from engine.yi_wiki.strata12_packs import load_all_published_cards

_STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
_SIX_MALEFICS = ("Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh", "Địa Không", "Địa Kiếp")


def _sample_charts(limit: int = 360) -> list[dict]:
    charts: list[dict] = []
    # Duyệt đều cả 60 cặp Can-Chi hợp lệ (bước 2 → 30 năm Can-Chi × 12 giờ = 360 lá).
    for i in range(0, 60, 2):
        ys = _STEMS[i % 10]
        yb = BRANCHES_TVI[i % 12]
        for h in range(12):
            m = ((i + h) % 12) + 1
            d = 1 + ((i * 3 + h * 5) % 28)
            la = cast_la_so(
                lunar_month=m,
                lunar_day=d,
                hour_branch=BRANCHES_TVI[h],
                year_stem=ys,
                year_branch=yb,
                gender="nam" if (i + h) % 2 == 0 else "nữ",
            )
            charts.append(la)
            if len(charts) >= limit:
                return charts
    return charts


def test_metadata_covers_all_31_pack_tu_vi_ast_fields():
    pack_path = Path("engine/yi_wiki/packs/pack_tu_vi.json")
    pack = json.loads(pack_path.read_text(encoding="utf-8"))
    found: set[str] = set()

    def walk(node):
        if isinstance(node, dict):
            if "field" in node:
                found.add(node["field"])
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for x in node:
                walk(x)

    for card in pack["rule_cards"]:
        walk(card["when_ast"])
        walk(card["unless_reversal_ast"])

    assert found == set(TU_VI_AST_FIELDS)
    assert len(TU_VI_AST_FIELDS) == 34
    assert set(TU_VI_FIELD_SOURCE.keys()) == found


def test_malformed_and_backward_compat_inputs():
    assert extract_tu_vi_facts(None) == {"school_active": True}
    assert extract_tu_vi_facts({}) == {"school_active": True}
    assert extract_tu_vi_facts({"tu_vi": "khong-phai-dict"}) == {"school_active": True}
    assert extract_tu_vi_facts({"tu_vi": {"menh_index": True}}) == {"school_active": True}

    compat = extract_tu_vi_facts(
        {"tu_vi": {"hoa_ky_xung": True, "co_cat_tinh_giai": False}}
    )
    assert compat == {
        "school_active": True,
        "hoa_ky_xung": True,
        "co_cat_tinh_giai": False,
    }


def test_accepts_wrapped_and_direct_cast_la_so_equally():
    la = cast_la_so(
        lunar_month=5,
        lunar_day=15,
        hour_branch="Ngọ",
        year_stem="Canh",
        year_branch="Ngọ",
        gender="nam",
    )
    assert extract_tu_vi_facts({"tu_vi": la}) == extract_tu_vi_facts(la)


def test_never_fabricates_user_context_or_missing_van_han_fields():
    la = cast_la_so(
        lunar_month=5,
        lunar_day=15,
        hour_branch="Ngọ",
        year_stem="Canh",
        year_branch="Ngọ",
        gender="nam",
    )
    facts = extract_tu_vi_facts({"tu_vi": la})
    for ufield in USER_CONTEXT_ONLY_FIELDS:
        assert ufield not in facts
    for vfield in ("dao_han_sat", "van_han_nang_do", "menh_va_van_deu_thieu_cat", "van_han_bap_benh"):
        assert vfield not in facts

    # Bỏ qua giá trị không phải bool cho trường hành vi con người
    bad_ctx = extract_tu_vi_facts(
        {"tu_vi": la, "kiem_soat_dong_tien": "co", "chu_dong_tu_dieu_chinh": 1}
    )
    assert "kiem_soat_dong_tien" not in bad_ctx
    assert "chu_dong_tu_dieu_chinh" not in bad_ctx

    # Chấp nhận bool tường minh
    ok_ctx = extract_tu_vi_facts(
        {"tu_vi": la, "kiem_soat_dong_tien": True, "doi_moi_truong_lap_nghiep": False}
    )
    assert ok_ctx["kiem_soat_dong_tien"] is True
    assert ok_ctx["doi_moi_truong_lap_nghiep"] is False


def test_respects_bo_hoa_la_strict_tu_hoa_matching():
    la = cast_la_so(
        lunar_month=5,
        lunar_day=15,
        hour_branch="Ngọ",
        year_stem="Canh",
        year_branch="Ngọ",
        gender="nam",
    )
    poisoned = dict(la)
    # Tên sao dính câu ghi chú hoặc không tồn tại trong lá số phải bị loại bỏ.
    poisoned["tu_hoa"] = {
        "Lộc": "Thái Dương (gặp Hóa Kỵ)",
        "Quyền": "Sao Không Tồn Tại",
        "Khoa": 123,
        "Kỵ": "Thiên Đồng tại Tý",
    }
    facts = extract_tu_vi_facts({"tu_vi": poisoned})
    assert facts["hoa_ky_xung"] is False


def test_strict_sat_tinh_dong_cung_not_polluted_by_tam_phuong():
    charts = _sample_charts(120)
    saw_aspected_only = False
    for la in charts:
        mi = la["menh_index"]
        tptc = {mi, (mi + 6) % 12, (mi + 4) % 12, (mi + 8) % 12}
        in_menh = any(la["sat_tinh"][s] == mi for s in _SIX_MALEFICS)
        in_tptc = any(la["sat_tinh"][s] in tptc for s in _SIX_MALEFICS)
        facts = extract_tu_vi_facts({"tu_vi": la})
        assert facts["sat_tinh_dong_cung"] is in_menh
        if in_tptc and not in_menh:
            saw_aspected_only = True
    assert saw_aspected_only, "Cần có ít nhất 1 lá có sát tinh hội chiếu nhưng KHÔNG đồng cung."


def test_van_han_layer_activates_when_age_or_luu_nien_supplied():
    la = cast_la_so(
        lunar_month=5,
        lunar_day=15,
        hour_branch="Ngọ",
        year_stem="Canh",
        year_branch="Ngọ",
        gender="nam",
    )
    la_with_age = dict(la, current_age=30, luu_nien_branch_idx=6)
    facts = extract_tu_vi_facts({"tu_vi": la_with_age})
    for vfield in ("dao_han_sat", "van_han_nang_do", "menh_va_van_deu_thieu_cat", "van_han_bap_benh"):
        assert isinstance(facts[vfield], bool)


def test_integration_with_route_progressive_reading_and_legacy_atom_retirement():
    cards = load_all_published_cards(school="tu_vi")
    assert len(cards) >= 35

    unconditional_ids = {
        c["card_id"] for c in cards if c.get("when_ast") == {"op": "HAS_KEY", "field": "school_active"}
    }
    assert len(unconditional_ids) >= 31

    charts = _sample_charts(360)
    reversed_seen: dict[str, int] = {}
    primary_seen: dict[str, int] = {}
    retired_all: set = set()
    for la in charts:
        # Gắn thêm tầng vận tuổi 30 để kiểm cả nhóm thẻ vận hạn.
        facts = extract_tu_vi_facts({"tu_vi": dict(la, current_age=30, luu_nien_branch_idx=la["menh_index"])})
        routed = route_progressive_reading("tu_vi", facts, cards, is_paid_reading=True)
        assert routed["tier"] == "TIER_1_12STRATA"
        routed_ids = {c["card_id"] for c in routed["tier1_cards"]}
        assert unconditional_ids.issubset(routed_ids)
        assert len(routed["tier1_cards"]) >= len(unconditional_ids)
        retired_all.update(routed["retired_atom_ids"])
        for c in routed["tier1_cards"]:
            cid = c["card_id"]
            if c["is_reversed"]:
                reversed_seen[cid] = reversed_seen.get(cid, 0) + 1
            else:
                primary_seen[cid] = primary_seen.get(cid, 0) + 1

    # Kiểm xác suất đảo chiều có thực chất trên toàn bộ 12 thẻ tự động (3 thẻ còn lại cần USER_CONTEXT_ONLY_FIELDS)
    for cid in (
        "card-tu-vi-dac-vien-01",
        "card-tu-vi-mieu-vuong-01",
        "card-tu-vi-che-phuc-sat-01",
        "card-tu-vi-dao-han-01",
        "card-tu-vi-tam-phuong-01",
        "card-tu-vi-giap-cung-01",
        "card-tu-vi-chu-khach-01",
        "card-tu-vi-co-quan-01",
        "card-tu-vi-menh-van-01",
        "card-tu-vi-that-sat-01",
        "card-tu-vi-khong-vong-01",
        "card-tu-vi-tuyet-xu-01",
    ):
        assert primary_seen.get(cid, 0) > 0, f"{cid} không bao giờ vào nhánh chính"
        assert reversed_seen.get(cid, 0) > 0, f"{cid} không bao giờ vào nhánh đảo chiều"

    # Kiểm chứng thu hồi atom cũ có thật từ Toàn Thư công cộng (14/15 thẻ, 0 tu_vi_tianji)
    expected_retired = {
        "legacy-tuvi-dosang-chung-01",
        9582, 9583, 9586, 9587, 9588, 9597, 9616,
        10100, 10534, 1085017, 1085051, 1085052, 1085088,
        1085103, 1085105, 1085107, 1085195, 1085203,
        1086014, 1086464, 1086466, 1086549,
    }
    assert expected_retired.issubset(retired_all)

    # Kiểm tra an toàn: không sinh token chết của 26 luật Tân Biên Đèn Đỏ
    raw = json.dumps(extract_tu_vi_facts({"tu_vi": charts[0]}), ensure_ascii=False)
    for forbidden in ("tuan_khong", "triet_khong", "benh_nang", "loi_che", "tu_vi_tianji"):
        assert forbidden not in raw

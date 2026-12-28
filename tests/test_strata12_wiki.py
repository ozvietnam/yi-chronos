# -*- coding: utf-8 -*-
"""Kiểm thử toàn diện Tháp Đồng Nguyên 12 Tầng × Vòng 12 Góc (ADR-0048).

Chạy 100% trên SQLite `:memory:` — 0 skip, 0 phụ thuộc `wiki.sqlite3` hay mạng.
"""
from __future__ import annotations

import sqlite3

import pytest

from engine.ai import expert_context as X
from engine.yi_wiki.strata12 import (
    COSMOLOGY_ROOT_SEEDS,
    IMAGE_SCHEMA_TYPES,
    ROOT_RELATIONS,
    SCHOOL_PROJECTION_REGISTRY,
    TWELVE_REFERENCE_ANGLES,
    evaluate_rule_ast,
    init_strata12_schema,
    is_commercial_clean_license,
    load_published_rule_cards,
    project_root_relation,
    render_image_schema_svg,
    route_progressive_reading,
    seed_cosmology_roots,
    verify_monotonic_ratchet,
)
from engine.yi_wiki.strata12_grounding import build_strata12_grounding_block
from engine.yi_wiki.strata12_seeds import (
    GOLDEN_MONOGRAPHS,
    GOLDEN_RULE_CARDS,
    seed_golden_pilot,
)


def _mem_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    init_strata12_schema(conn)
    return conn


def test_vong_12_goc_du_3_truc_x_4_phai():
    assert len(TWELVE_REFERENCE_ANGLES) == 3
    all_schools = [s for axis in TWELVE_REFERENCE_ANGLES for s in axis["schools"]]
    assert len(all_schools) == 12
    assert len(set(all_schools)) == 12
    assert set(all_schools) == set(SCHOOL_PROJECTION_REGISTRY.keys())
    assert "nhan_tuong_hoc" in TWELVE_REFERENCE_ANGLES[2]["schools"]
    nt = SCHOOL_PROJECTION_REGISTRY["nhan_tuong_hoc"]
    assert nt["mode"] == "NHAN_TUONG_HIEN_TRUONG"
    assert "Hình < Khí < Thần < Tâm" in nt["isolation_rule"]
    assert "PII" in nt["isolation_rule"]


def test_chieu_5_quan_he_goc_xuyen_12_phai():
    for rel in ROOT_RELATIONS:
        proj = project_root_relation(rel)
        assert len(proj) == 12
        assert proj["luc_hao"]["term"]
        assert proj["bat_tu"]["term"]
        assert proj["nhan_tuong_hoc"]["term"]
    with pytest.raises(ValueError):
        project_root_relation("QUAN_HE_LA")
    with pytest.raises(ValueError):
        project_root_relation("DONG_DANG", schools=["mon_khong_ton_tai"])


def test_khoi_tao_6_bang_sqlite_va_nap_hat_giong_12_phai():
    conn = _mem_db()
    try:
        tables = {
            row[0]
            for row in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            ).fetchall()
        }
        expected = {
            "cosmology_roots",
            "wiki_monographs",
            "discourse_claims",
            "discourse_edges",
            "image_schemas",
            "compiled_rule_cards",
        }
        assert expected <= tables
        counts = seed_golden_pilot(conn, now=1766930000)
        assert counts == {"roots": 7, "monographs": 12, "rule_cards": 12}
        # Idempotent lần 2
        counts2 = seed_golden_pilot(conn, now=1766930001)
        assert counts2 == {"roots": 7, "monographs": 12, "rule_cards": 12}
        assert conn.execute("SELECT COUNT(*) FROM cosmology_roots").fetchone()[0] == 7
        assert conn.execute("SELECT COUNT(*) FROM wiki_monographs").fetchone()[0] == 12
        cards = load_published_rule_cards(conn)
        assert len(cards) == 12
        assert {c["school"] for c in cards} == set(SCHOOL_PROJECTION_REGISTRY.keys())
        assert all(is_commercial_clean_license(c["source_license_spdx"]) for c in cards)
        # Kiểm ràng buộc khóa ngoại thực sự bật
        with pytest.raises(sqlite3.IntegrityError):
            conn.execute(
                "INSERT INTO compiled_rule_cards VALUES "
                "('bad', 9999, 'bat_tu', 'u', 'NO_ROOT', NULL, NULL, 'TIER_C_HERITAGE_CONSENSUS', "
                "'{}', NULL, 'a', NULL, 'b', '[]', 'PUBLIC-DOMAIN', 1, 'published', 1)"
            )
    finally:
        conn.close()


def test_goc_vu_tru_tach_bach_tier_a_va_tier_d():
    assert seed_cosmology_roots(_mem_db()) == len(COSMOLOGY_ROOT_SEEDS) == 7
    tier_a = [r for r in COSMOLOGY_ROOT_SEEDS if r["epistemic_tier"] == "TIER_A_DERIVABLE"]
    tier_d = [r for r in COSMOLOGY_ROOT_SEEDS if r["epistemic_tier"] == "TIER_D_AXIOM_UNPROVEN"]
    assert len(tier_a) == 6
    assert len(tier_d) == 1 and tier_d[0]["root_id"] == "AXIOM_ISOMORPHISM"


@pytest.mark.parametrize(
    "spdx,ok",
    [
        ("PUBLIC-DOMAIN", True),
        (" CC0-1.0 ", True),
        ("Apache-2.0", True),
        ("MIT", True),
        ("CC-BY-NC-4.0", False),
        ("ZONE_B", False),
        ("INTERNAL-VERIFY-BEFORE-PAID", False),
        ("", False),
        (None, False),
    ],
)
def test_cong_ban_quyen_fail_closed(spdx, ok):
    assert is_commercial_clean_license(spdx) is ok


def test_bo_giai_ast_fail_closed_edge_cases():
    facts = {"pct": 82, "flag": True, "tags": ["a", "b"], "nested": {"x": 5}}
    assert evaluate_rule_ast({"op": "GTE", "field": "pct", "value": 80}, facts) is True
    assert evaluate_rule_ast({"op": "GTE", "field": "pct", "value": float("nan")}, facts) is False
    assert evaluate_rule_ast({"op": "GTE", "field": "flag", "value": 1}, facts) is False
    assert evaluate_rule_ast({"op": "EQ", "field": "flag", "value": 1}, facts) is False
    assert evaluate_rule_ast({"op": "EQ", "field": "nested.x", "value": 5}, facts) is True
    assert evaluate_rule_ast({"op": "CONTAINS_ALL", "field": "tags", "values": ["a", "b"]}, facts) is True
    assert evaluate_rule_ast({"op": "CONTAINS_ANY", "field": "tags", "values": ["z", "b"]}, facts) is True
    assert evaluate_rule_ast({"op": "IN", "field": "nested.x", "values": [4, 5]}, facts) is True
    assert evaluate_rule_ast({"op": "ALL", "args": []}, facts) is False
    assert evaluate_rule_ast({"op": "ANY", "args": []}, facts) is False
    assert evaluate_rule_ast({"op": "UNKNOWN_OP", "field": "pct"}, facts) is False
    assert evaluate_rule_ast({"op": "EQ", "field": "pct", "value": 82}, facts, depth=-1) is False
    assert evaluate_rule_ast({"op": "EQ", "field": "pct", "value": 82}, facts, depth=17) is False
    # Đệ quy vượt max_depth
    deep = {"op": "EQ", "field": "pct", "value": 82}
    for _ in range(18):
        deep = {"op": "ALL", "args": [deep]}
    assert evaluate_rule_ast(deep, facts) is False
    # P1 audit fixes: NEQ/IN/NOT/CONTAINS_* fail-closed
    assert evaluate_rule_ast({"op": "NEQ", "field": "x", "value": 80}, {"x": float("nan")}) is False
    assert evaluate_rule_ast({"op": "IN", "field": "x", "values": [float("inf")]}, {"x": float("inf")}) is False
    assert evaluate_rule_ast({"op": "NOT", "arg": {"op": "UNKNOWN_OP"}}, facts) is False
    assert evaluate_rule_ast({"op": "NOT", "arg": {"op": "GTE", "field": "x", "value": 80}}, {"x": float("nan")}) is False
    assert evaluate_rule_ast({"op": "CONTAINS_ALL", "field": "tags", "values": [1]}, {"tags": [True]}) is False
    assert evaluate_rule_ast({"op": "CONTAINS_ANY", "field": "tags", "values": [1]}, {"tags": [{"k": 1}]}) is False
    assert evaluate_rule_ast({"op": "ALL", "args": [{"op": "EQ", "field": "pct", "value": 82}, {"op": "UNKNOWN_OP"}]}, facts) is False
    assert evaluate_rule_ast({"op": "NOT", "arg": {"op": "EQ", "field": "pct", "value": 99}}, facts) is True
    # Không short-circuit che nhánh lỗi hoặc NaN trong IN/CONTAINS_* trước khi NOT lật
    assert evaluate_rule_ast({"op": "NOT", "arg": {"op": "IN", "field": "pct", "values": [float("nan")]}}, facts) is False
    assert evaluate_rule_ast({"op": "NOT", "arg": {"op": "CONTAINS_ANY", "field": "tags", "values": [float("nan")]}}, facts) is False
    assert evaluate_rule_ast({"op": "NOT", "arg": {"op": "ALL", "args": [{"op": "EQ", "field": "pct", "value": 99}, {"op": "UNKNOWN_OP"}]}}, facts) is False


def test_bat_tu_dao_chieu_80_va_khong_tu_doi_dung_than():
    normal = route_progressive_reading(
        "bat_tu", {"school_active": True, "self_party_pct": 55}, GOLDEN_RULE_CARDS
    )
    assert normal["tier"] == "TIER_1_12STRATA"
    assert normal["tier1_cards"][0]["is_reversed"] is False
    assert "Trung Hòa" in normal["tier1_cards"][0]["active_statement_vi"]

    extreme = route_progressive_reading(
        "bat_tu", {"school_active": True, "self_party_pct": 84}, GOLDEN_RULE_CARDS
    )
    assert extreme["tier"] == "TIER_1_12STRATA"
    card = extreme["tier1_cards"][0]
    assert card["is_reversed"] is True
    assert "80%" in card["active_statement_vi"]
    assert "KHÔNG tự ý đổi dụng thần" in card["active_statement_vi"]


def test_nhan_tuong_hoc_dao_chieu_than_che_hinh():
    base = route_progressive_reading(
        "nhan_tuong_hoc", {"school_active": True, "than_khi_on_dinh": False}, GOLDEN_RULE_CARDS
    )
    assert base["tier1_cards"][0]["is_reversed"] is False
    assert "Hình < Khí < Thần < Tâm" in base["tier1_cards"][0]["active_statement_vi"]

    rev = route_progressive_reading(
        "nhan_tuong_hoc", {"school_active": True, "than_khi_on_dinh": True}, GOLDEN_RULE_CARDS
    )
    assert rev["tier1_cards"][0]["is_reversed"] is True
    assert "Thần chế Hình" in rev["tier1_cards"][0]["active_statement_vi"]


def test_router_3_bac_thay_loi_1_vao_1_nghi_va_chan_ban_quyen():
    card_replace = {
        **GOLDEN_RULE_CARDS[0],
        "card_id": "card-replace-demo",
        "replaces_legacy_atom_ids": [101],
    }
    legacy = [
        {"atom_id": 101, "school": "bat_tu", "pinned": True, "source_license_spdx": "PUBLIC-DOMAIN"},
        {"atom_id": 102, "school": "bat_tu", "pinned": True, "source_license_spdx": "PUBLIC-DOMAIN"},
        {"atom_id": 103, "school": "bat_tu", "pinned": False, "source_license_spdx": "PUBLIC-DOMAIN"},
        {"atom_id": 104, "school": "tu_vi", "pinned": True, "source_license_spdx": "PUBLIC-DOMAIN"},
    ]
    res = route_progressive_reading("bat_tu", {"school_active": True}, [card_replace], legacy)
    assert res["tier"] == "TIER_1_12STRATA"
    assert res["retired_atom_ids"] == [101]
    assert [a["atom_id"] for a in res["tier2_legacy_atoms"]] == [102]

    # Rơi xuống Bậc 2 khi Bậc 1 không khớp
    t2 = route_progressive_reading("bat_tu", {}, [card_replace], legacy)
    assert t2["tier"] == "TIER_2_LEGACY_PINNED"
    assert [a["atom_id"] for a in t2["tier2_legacy_atoms"]] == [101, 102]

    # Rơi xuống Bậc 3 im lặng khi thẻ dính CC-BY-NC
    nc_card = {**card_replace, "source_license_spdx": "CC-BY-NC-4.0"}
    t3 = route_progressive_reading("bat_tu", {"school_active": True}, [nc_card], [], is_paid_reading=True)
    assert t3["tier"] == "TIER_3_SILENCE"
    assert t3["silence_reason"] == "commercial_license_blocked"


def test_verify_monotonic_ratchet():
    before = {"pinned_coverage_pct": 10.66, "unpinned_leak_pct": 12.0, "cross_school_leak_pct": 2.0, "grounded_schools_count": 4}
    good = {"pinned_coverage_pct": 22.0, "unpinned_leak_pct": 8.0, "cross_school_leak_pct": 0.0, "grounded_schools_count": 12}
    assert verify_monotonic_ratchet(before, good)["ok"] is True

    bad = {**good, "grounded_schools_count": 3}
    r_bad = verify_monotonic_ratchet(before, bad)
    assert r_bad["ok"] is False and r_bad["violations"]

    nan_case = {**good, "pinned_coverage_pct": float("nan")}
    assert verify_monotonic_ratchet(before, nan_case)["ok"] is False


def test_render_image_schema_svg_chong_xss_va_khong_tim_ai():
    svg = render_image_schema_svg(
        {
            "schema_type": "FORCE_VECTOR_FIELD",
            "title_vi": 'Tiêu đề <script>alert(1)</script> & "nháy"',
            "source_image_vi": "Thể–Dụng",
            "nodes": [{"label_vi": "Thể", "role": "chủ"}, {"label_vi": "Dụng", "role": "<b>động</b>"}],
        }
    )
    assert "<script>" not in svg and "&lt;script&gt;" in svg
    assert "<b>" not in svg and "&lt;b&gt;" in svg
    assert "#FAF6EE" in svg and "#8C2D19" in svg
    for purple in ("#6366f1", "#8b5cf6", "#a855f7", "#7c3aed"):
        assert purple not in svg.lower()
    with pytest.raises(ValueError):
        render_image_schema_svg({"schema_type": "KHONG_HOP_LE"})
    assert len(IMAGE_SCHEMA_TYPES) == 6
    # P1 audit fix: cắt trước html.escape để XML/SVG luôn hợp lệ dù thực thể nằm ở ranh giới cắt
    import xml.etree.ElementTree as ET
    boundary_svg = render_image_schema_svg(
        {
            "schema_type": "FORCE_VECTOR_FIELD",
            "title_vi": "Biên cắt thực thể",
            "nodes": [{"label_vi": "A" * 16 + "<x>", "role": "B" * 18 + "&y"}],
        }
    )
    ET.fromstring(boundary_svg)


def test_expert_context_mo_khoa_8_mon_sach_cjk_va_0_ro_cheo_tu_vi():
    import re
    cjk_re = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")

    for agent_id, q in (
        ("bat_tu", "Bát Tự Nhật Chủ quá vượng cần xét Trung Hòa thế nào?"),
        ("luc_hao", "Lục Hào xem Nguyên thần và Kỵ thần ra sao?"),
        ("ky_mon", "Kỳ Môn Độn Giáp bố trí Lục nghi thế nào?"),
        ("nhan_tuong_hoc", "Nhân tướng học đọc thần khí và tâm tướng ra sao?"),
        ("phong_thuy", "Phong thủy hình thế và lý khí khác nhau thế nào?"),
        ("dong_y_van_khi", "Nhịp vận khí theo tiết khí ảnh hưởng sinh hoạt ra sao?"),
        ("ha_lac", "Hà Lạc phân biệt số vãng tri lai thế nào?"),
        ("chu_dich", "Chu Dịch giải nghĩa trinh thắng ra sao?"),
    ):
        block = X.build_expert_context(q, agent_id, limit=3)
        assert block, f"{agent_id} phải được mở khóa căn cứ 12 tầng"
        assert cjk_re.search(block) is None, f"{agent_id}: cấm chèn chữ Hán thô vào prompt hội đồng (ADR-0044)"

    # Câu hỏi chỉ chứa sao/cung Tử Vi gọi sang môn khác → tuyệt đối trả rỗng
    tuvi_q = "Cự Môn ở cung Phu Thê nói gì về hôn nhân?"
    for other in ("mai_hoa", "luc_hao", "bat_tu", "ky_mon", "phong_thuy", "dong_y_van_khi", "nhan_tuong_hoc"):
        assert X.build_expert_context(tuvi_q, other, limit=3) == "", f"rò câu Tử Vi sang {other}"

    # Câu hỏi lạc đề không khớp từ khóa môn hay chart_data → trả rỗng (P2 audit fix)
    for other in ("bat_tu", "luc_hao", "ky_mon", "phong_thuy", "nhan_tuong_hoc"):
        assert X.build_expert_context("Hôm nay ăn phở ở đâu cho ngon?", other, limit=3) == ""

    # Bát Tự cực biên >= 80% qua build_expert_context(chart_data=...)
    bt_block = X.build_expert_context(
        "Cấu trúc lá số Bát Tự này nên đọc theo hướng nào?",
        "bat_tu",
        chart_data={"self_party_pct": 85},
    )
    assert "80%" in bt_block and "Đảo chiều phi tuyến" in bt_block

    # Tương thích trực tiếp hàm grounding
    assert build_strata12_grounding_block("", "bat_tu") == ""
    assert build_strata12_grounding_block("Hỏi chung", "mon_khong_co") == ""
    assert all(m["source_license_spdx"] == "PUBLIC-DOMAIN" for m in GOLDEN_MONOGRAPHS)

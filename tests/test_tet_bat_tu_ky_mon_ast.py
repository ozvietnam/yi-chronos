# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 4 — Thẻ AST Bát Tự / Kỳ Môn chuyển vận Lập Xuân & tương thích CHECK/FK SQLite."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from engine.yi_wiki.strata12 import init_strata12_schema, route_progressive_reading
from engine.yi_wiki.strata12_packs import sync_all_to_sqlite
from engine.yi_wiki.strata12_ratchet import audit_strata12_packs

ROOT = Path(__file__).resolve().parents[1]
PACK_PATH = ROOT / "engine" / "yi_wiki" / "packs" / "pack_tet_bat_tu_ky_mon_ast.json"
REF_PACKS = (
    ROOT / "engine" / "yi_wiki" / "packs" / "pack_bat_tu.json",
    ROOT / "engine" / "yi_wiki" / "packs" / "pack_bien_chung_chiem_su_mo_rong.json",
)


def test_tet_bat_tu_ky_mon_pack_schema_quotes_and_adr0042():
    data = json.loads(PACK_PATH.read_text(encoding="utf-8"))
    cards = data["rule_cards"]
    assert len(cards) == 4
    ref_triples = {
        (rc.get("cts_urn"), rc.get("source_quote_zh"), rc.get("primary_source_url"))
        for p in REF_PACKS
        for rc in json.loads(p.read_text(encoding="utf-8")).get("rule_cards", [])
    }
    valid_vec = {"HOI_TU", "PHAT_TAN", "XUNG_KICH", "KIM_GIU", "CHUYEN_HOA"}
    valid_rel = {"DONG_DANG", "SINH_TA", "TA_SINH", "KHAC_TA", "TA_KHAC"}
    for c in cards:
        assert c["source_license_spdx"] == "PUBLIC-DOMAIN"
        assert c["exact_span_verified"] is True
        assert c["status"] == "published"
        assert c["khi_vector"] in valid_vec
        assert c["root_relation"] in valid_rel
        # Bảo đảm bộ ba (CTS URN, trích dẫn nguyên văn, URL) tồn tại đồng thời trên cùng 1 thẻ đã xác minh
        triple = (c["cts_urn"], c["source_quote_zh"], c["primary_source_url"])
        assert triple in ref_triples, f"Bộ ba trích dẫn chưa xác minh đồng thời: {triple}"
        if c["school"] == "bat_tu":
            assert "KHÔNG tự ý đổi dụng thần" in c["reversed_statement_vi"]


def test_tet_pack_syncs_to_sqlite_passes_ratchet_and_no_generic_double_fire():
    ratchet = audit_strata12_packs()
    assert ratchet["ok"] is True, ratchet.get("violations")
    conn = sqlite3.connect(":memory:")
    try:
        init_strata12_schema(conn)
        counts = sync_all_to_sqlite(conn, now=1767100000)
        assert counts["rule_cards"] >= 254

        # Lấy danh sách thẻ biên dịch từ tất cả pack đã nạp (không bắn trùng trên lá số thường)
        from engine.yi_wiki.strata12_packs import load_all_published_cards
        compiled_cards = load_all_published_cards()

        bt_generic = route_progressive_reading(
            "bat_tu",
            {"tmth_balance_check": True, "has_branch_clash_pair": True, "self_party_pct": 52},
            compiled_cards,
        )
        bt_generic_ids = {r["card_id"] for r in bt_generic["tier1_cards"]}
        assert not any(cid.startswith("card-tet27-") for cid in bt_generic_ids)

        km_generic = route_progressive_reading(
            "ky_mon",
            {"duong_am": "Dương Cục", "has_tuan_khong": True, "cach_cuc_count": 1},
            compiled_cards,
        )
        km_generic_ids = {r["card_id"] for r in km_generic["tier1_cards"]}
        assert not any(cid.startswith("card-tet27-") for cid in km_generic_ids)

        # Bắn đúng khi có cờ ngữ cảnh Tết 2027 (cả nền lẫn đảo chiều)
        bt_tet = route_progressive_reading(
            "bat_tu",
            {
                "tmth_balance_check": True,
                "tet_2027_lap_xuan_context": True,
                "self_party_pct": 84,
                "has_branch_clash_pair": True,
                "tet_2027_dinh_mui_context": True,
                "clash_same_pillar_root": True,
            },
            compiled_cards,
        )
        bt_tet_map = {r["card_id"]: r["is_reversed"] for r in bt_tet["tier1_cards"]}
        assert bt_tet_map["card-tet27-bt-lap-xuan-tiet-khi"] is True
        assert bt_tet_map["card-tet27-bt-xung-nhat-nguyet-khai-van"] is True

        km_tet = route_progressive_reading(
            "ky_mon",
            {
                "duong_am": "Dương Cục",
                "has_tuan_khong": True,
                "tet_2027_xuat_hanh_context": True,
                "cach_cuc_count": 1,
                "tet_2027_khai_truong_context": True,
                "chi_ra_soat_du_kien": False,
                "mon_vo_khi_hoac_buc": True,
            },
            compiled_cards,
        )
        km_tet_map = {r["card_id"]: r["is_reversed"] for r in km_tet["tier1_cards"]}
        assert km_tet_map["card-tet27-km-khong-vong-xuat-hanh"] is False
        assert km_tet_map["card-tet27-km-tam-cat-cua-xuat-hanh"] is True
    finally:
        conn.close()

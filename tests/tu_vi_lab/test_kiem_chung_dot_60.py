"""Kiểm thử Đợt 60: khóa snapshot kiểm toán `6` bảng lõi trong `data/tu_vi/`."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-60-6-bang-loi.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "32-KIEM-TOAN-6-BANG-LOI-SO-LUAT-GOC-CACH-CUC-NAMED-THU-VIEN.md"


def test_dot60_six_core_tables_snapshot() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))

    slg = d["so_luat_goc"]
    assert slg["total_rules"] == 86
    assert slg["total_ham_refs"] == 98
    assert slg["missing_ham_refs"] == []
    assert slg["bad_source_codes"] == []
    assert slg["missing_nguon"] == 0
    assert slg["missing_phep"] == 0
    assert slg["dup_ten"] == []
    assert slg["with_classical_han_chu"] == 28
    assert slg["with_school_variants_khac"] == 23

    ccn = d["cach_cuc_named"]
    assert ccn["total_items"] == 40
    assert ccn["declared_condition_types"] == 23
    assert ccn["used_condition_types"] == 21
    assert ccn["bad_condition_types"] == []
    assert ccn["dup_slugs"] == []
    assert ccn["in_theo_sach_count"] == 17
    assert ccn["missing_nguon_count"] == 17
    assert ccn["missing_nguon_and_not_theo_sach"] == []
    assert ccn["unused_condition_types"] == ["hoa_all_in_tu_chinh_of_star", "tuan_triet_at_chi"]
    assert ccn["null_match_rules"] == [
        "loc_trung_diep", "nguong_dien_trieu_dau", "phong_luu_thai_truong", "tu_ma",
    ]

    tv = d["thu_vien"]
    assert tv["total_entries"] == 59
    assert tv["dup_ma"] == []
    assert len(tv["non_positive_or_null_trang"]) == 4
    assert tv["with_bo_y"] == 12
    assert tv["with_ban_chep"] == 9
    assert tv["with_trang_hong"] == 5

    b10 = d["10_buoc_luan"]
    assert b10["total_steps"] == 10
    assert b10["all_have_zh_and_vi"] is True
    assert b10["all_have_engine_module"] is True
    assert b10["steps_with_source_detail"] == [1]

    ct = d["chinh_tinh"]
    assert ct["total_stars"] == 14 and ct["unique_ids"] == 14

    sao = d["sao_dinh_nghia_co_nguon"]
    assert sao["sao_chi_tiet_count"] == 3
    assert sao["registry_14_count"] == 14
    assert sao["chan_ly_pho_quat_count"] == 6
    assert sao["registry_all_nonempty_str"] is True


def test_dot60_monograph_tokens() -> None:
    md = MD_PATH.read_text(encoding="utf-8")
    for tok in (
        "86", "98 / 98", "40", "17 / 17", "hoa_all_in_tu_chinh_of_star", "tuan_triet_at_chi",
        "59", "tu_vi_tianji", "10 / 10", "14 / 14", "Lộc Tồn", "Thiên Phủ", "Thiên Tướng",
    ):
        assert tok in md, f"Missing token {tok!r}"

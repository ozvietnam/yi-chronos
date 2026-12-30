"""Khóa tái lập Đợt 74: vét cạn `518.400` lá số cho `20` cách cục đặt tên & `6` cách cục *Chiếu Đởm Kinh*."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-74-named-cdk-518k.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "38-XAC-SUAT-THAT-20-CACH-CUC-DAT-TEN-VA-6-CDK.md"


def test_dot74_json_invariants() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert d["total_charts"] == 518400
    assert d["cross_check"] == {"random_charts": 300, "rule_checks": 6000, "mismatches": 0}

    ncc = d["named_cach_cuc"]
    assert ncc["total_in_file"] == 40
    assert ncc["theo_sach_count"] == 17
    assert ncc["direct_swept_count"] == 20
    assert ncc["null_rules"] == ["loc_trung_diep", "nguong_dien_trieu_dau", "tu_ma"]
    assert ncc["dead_mac_dinh"] == []
    assert ncc["tu_hoa_varies_count"] == 2

    by_slug = {x["slug"]: x["counts"] for x in ncc["patterns"]}
    assert by_slug["toai_quan_luong_pha"]["mac_dinh"] == 288
    assert by_slug["tai_am_giap_an"]["mac_dinh"] == 109152
    assert by_slug["tam_hoa_lien_chau"] == {"mac_dinh": 13656, "trung_chau": 12204, "toan_thu_gian_the": 31428}
    assert by_slug["hinh_ky_giap_an"] == {"mac_dinh": 18024, "trung_chau": 18024, "toan_thu_gian_the": 14520}

    cdk = d["cdk_cach_cuc"]
    assert cdk["unique_cdk_charts"] == 17280
    assert cdk["total_charts"] == 518400
    c_map = {x["id"]: x["so_la"] for x in cdk["patterns"]}
    assert c_map == {
        "than_nich_giang_ho": 61800,
        "tu_dau_la_vong": 172800,
        "than_nhap_ban_dan": 43200,
        "ma_chuc_vi_menh": 43200,
        "menh_toa_phu_mon": 600,
        "xa_nhap_long_cung": 3600,
    }


def test_dot74_monograph_matches_key_numbers() -> None:
    md = MD_PATH.read_text(encoding="utf-8")
    for tok in (
        "518.400", "0 / 6.000", "17.280", "288", "0,0556%", "109.152", "21,0556%",
        "86.400", "16,6667%", "57.600", "11,1111%", "13.656", "12.204", "31.428",
        "2,58×", "18.024", "14.520", "172.800", "33,3333%", "61.800", "600", "3.600",
    ):
        assert tok in md, f"Missing token {tok!r}"

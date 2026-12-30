"""Khóa tái lập Đợt 74: vét cạn `518.400` lá số cho `20` cách cục đặt tên (`5` bảng Tứ Hóa + `THEO_KHOP_LA`) & `6` cách cục *Chiếu Đởm Kinh*."""
from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi import an_sao as an
from engine.tu_vi.cach_cuc_named import match_named_cach_cucs
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.tu_hoa_phai import PHAI, bang_tu_hoa

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-74-named-cdk-518k.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "38-XAC-SUAT-THAT-20-CACH-CUC-DAT-TEN-VA-6-CDK.md"


def test_dot74_json_invariants() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert d["total_charts"] == 518400
    assert d["schools_swept"] == list(PHAI.keys())
    assert len(d["schools_swept"]) == 5
    assert d["hoa_loc_identical_all_5_schools"] is True
    assert d["cross_check"] == {
        "target": "match_named_cach_cucs(inp, sach=[])",
        "random_charts": 300,
        "rule_checks": 6000,
        "mismatches": 0,
    }

    ncc = d["named_cach_cuc"]
    assert ncc["total_in_file"] == 40
    assert ncc["theo_sach_count"] == 17
    assert ncc["theo_khop_la_slugs"] == ["hinh_ky_giap_an", "tai_am_giap_an"]
    assert ncc["direct_swept_count"] == 20
    assert ncc["null_rules"] == ["loc_trung_diep", "nguong_dien_trieu_dau", "tu_ma"]
    assert ncc["dead_mac_dinh"] == []
    assert ncc["tu_hoa_varies_count"] == 2

    by_slug = {x["slug"]: x for x in ncc["patterns"]}
    assert by_slug["toai_quan_luong_pha"]["counts"]["mac_dinh"] == 288
    assert by_slug["tai_am_giap_an"]["engine_source"] == "THEO_KHOP_LA"
    assert by_slug["hinh_ky_giap_an"]["engine_source"] == "THEO_KHOP_LA"
    assert set(by_slug["tai_am_giap_an"]["counts"].values()) == {154368}
    assert by_slug["hinh_ky_giap_an"]["counts"] == {
        "mac_dinh": 157596,
        "toan_thu_gian_the": 143796,
        "toan_thu_ban_dich": 157596,
        "trung_chau": 157596,
        "thien_luong": 143796,
    }
    assert by_slug["tam_hoa_lien_chau"]["counts"] == {
        "mac_dinh": 13656,
        "toan_thu_gian_the": 31428,
        "toan_thu_ban_dich": 12300,
        "trung_chau": 12204,
        "thien_luong": 32784,
    }

    cmp_d = ncc["theo_khop_la_vs_bypassed_match_rule"]
    assert cmp_d["tai_am_giap_an"]["mac_dinh"] == {
        "live": 154368, "bypassed_rule": 109152, "both": 80928, "live_only": 73440, "rule_only": 28224,
    }
    assert cmp_d["hinh_ky_giap_an"]["mac_dinh"] == {
        "live": 157596, "bypassed_rule": 18024, "both": 18024, "live_only": 139572, "rule_only": 0,
    }
    assert cmp_d["hinh_ky_giap_an"]["toan_thu_gian_the"] == {
        "live": 143796, "bypassed_rule": 14520, "both": 14520, "live_only": 129276, "rule_only": 0,
    }

    cdk = d["cdk_cach_cuc"]
    assert cdk["unique_cdk_charts"] == 17280
    assert cdk["total_charts"] == 518400
    assert cdk["menh_toa_phu_mon_combos"] == [
        {"year_branch": "Dậu", "lunar_month": 7, "hour_branch": "Dậu", "star_matched": "Hư"},
        {"year_branch": "Sửu", "lunar_month": 7, "hour_branch": "Dậu", "star_matched": "Không"},
    ]
    c_map = {x["id"]: x["so_la"] for x in cdk["patterns"]}
    assert c_map == {
        "than_nich_giang_ho": 61800,
        "tu_dau_la_vong": 172800,
        "than_nhap_ban_dan": 43200,
        "ma_chuc_vi_menh": 43200,
        "menh_toa_phu_mon": 600,
        "xa_nhap_long_cung": 3600,
    }


def test_dot74_live_hoa_loc_invariant_and_monograph_tokens() -> None:
    stems = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
    assert len({tuple(bang_tu_hoa(p)[s]["Lộc"] for s in stems) for p in PHAI}) == 1

    # Smoke-check live dispatch match_named_cach_cucs includes THEO_KHOP_LA
    found = set()
    for d_num in (1, 5, 10, 15, 20, 25):
        ls = an.cast_la_so(lunar_month=4, lunar_day=d_num, hour_branch="Tý", year_stem="Giáp", year_branch="Tý", gender="nam")
        inp = build_la_so_input(ls, "nam", 1984, 42)
        found.update(x["slug"] for x in match_named_cach_cucs(inp, sach=[]))
    assert "tai_am_giap_an" in found or "hinh_ky_giap_an" in found

    md = MD_PATH.read_text(encoding="utf-8")
    for tok in (
        "518.400", "0 / 6.000", "THEO_KHOP_LA", "17.280", "288", "0,0556%",
        "154.368", "29,7778%", "157.596", "30,4005%", "143.796", "27,7384%",
        "109.152", "101.664", "139.572", "129.276", "8,74×", "9,90×",
        "13.656", "12.204", "12.300", "31.428", "32.784", "2,69×", "2,58×",
        "172.800", "33,3333%", "61.800", "600", "3.600", "Hư", "Không",
    ):
        assert tok in md, f"Missing token {tok!r}"

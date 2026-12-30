"""Khóa tái lập Đợt 85: vét cạn `518.400` lá *Lưu Niên & Vận 12 Tháng Tết `2027` (Đinh Mùi)*."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-85-tet-2027-luu-nien-518k.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "43-LUU-NIEN-12-THANG-TET-2027-DINH-MUI-518K.md"


def test_dot85_json_invariants() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert d["year_am_lich"] == 2027
    assert d["can_chi_nam"] == "Đinh Mùi"
    assert d["tet_solar_date"] == "2027-02-06"
    assert d["leap_month"] is None
    assert len(d["month_can_chi"]) == 12
    assert d["month_can_chi"][0] == "Nhâm Dần"
    assert d["total_charts"] == 518400
    assert d["cross_check"] == {"synthetic_profiles": 12, "months_checked": 144, "mismatches": 0}
    assert d["thang_gieng_menh_hits"] == 0
    assert d["thang_gieng_palaces"] == {
        "Huynh Đệ": 86400, "Nô Bộc": 86400, "Phụ Mẫu": 86400,
        "Tật Ách": 86400, "Tử Tức": 86400, "Điền Trạch": 86400,
    }
    assert d["ky_diff_months_across_5_schools"] == []
    sc = d["schools"]
    assert len(sc) == 5
    for p in sc:
        assert sc[p]["loc_ge1_count"] == 345600
        assert sc[p]["loc_ge1_pct"] == 66.6667
    assert sc["mac_dinh"]["ky_ge1_count"] == 353832
    assert sc["trung_chau"]["ky_ge1_count"] == 353832
    assert sc["toan_thu_ban_dich"]["ky_ge1_count"] == 353832
    assert sc["toan_thu_gian_the"]["ky_ge1_count"] == 353904
    assert sc["thien_luong"]["ky_ge1_count"] == 353904
    j = d["jaccard_36_synthetic"]
    assert j["n_profiles"] == 36 and j["n_pairs"] == 630 and j["mean_jaccard"] == 0.062
    assert j["min_jaccard"] == 0.0 and j["max_jaccard"] == 0.9024
    assert d["annual_tu_hoa_invariant_all_5"] == {
        "Lộc": "Thái Âm", "Quyền": "Thiên Đồng", "Khoa": "Thiên Cơ", "Kỵ": "Cự Môn",
    }
    assert d["elapsed_sec"] == 0.37


def test_dot85_monograph_tokens() -> None:
    md = MD_PATH.read_text(encoding="utf-8")
    for tok in (
        "2027-02-06", "Nhâm Dần", "518.400", "86.400", "0 / 144", "0,37 s",
        "7` can bất biến", "345.600", "66,6667%", "353.832", "68,2546%",
        "353.904", "68,2685%", "ky_diff_months_across_5_schools",
        "0,062", "0,9024", "630", "72", "Canh Tuất",
    ):
        assert tok in md, f"Missing token {tok!r}"

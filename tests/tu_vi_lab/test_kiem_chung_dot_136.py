"""Hồi quy Đợt 136 (Chuyên khảo 60): khóa đại số Song Lá Giờ Dạ Tý & chuyển pha giờ mặt trời thật 6 tỉnh/thành VN."""

from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.song_la_gio_ty import dung_song_la_da_ty

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-136.json"
DOC_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "60-DAI-SO-SONG-LA-DA-TY-VA-GIO-MAT-TROI-6-TINH-VN.md"
STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]


def test_dot136_frozen_metrics_and_doc_clean() -> None:
    raw = JSON_PATH.read_text(encoding="utf-8")
    assert "founder_" not in raw
    assert "/Users/" not in raw
    data = json.loads(raw)
    assert data["batch"] == "dot_136"

    cb = data["da_ty_combinatorics"]
    assert cb["within_month_pairs"] == 3480
    assert cb["within_month_same_14_stars"] == 336
    assert cb["within_month_same_pct"] == 9.6552
    assert cb["by_cuc"]["2"]["same"] == 336
    assert cb["by_cuc"]["2"]["total"] == 696
    assert all(cb["by_cuc"][str(c)]["same"] == 0 for c in (3, 4, 5, 6))
    assert cb["month_boundary_same_cuc"] == 60
    assert cb["month_boundary_same_menh"] == 0

    sites = {s["city"]: s for s in data["vietnam_23h_true_solar_2026"]}
    assert sites["Điện Biên"]["flip_hoi_pct"] == 15.22
    assert sites["Đà Nẵng"]["flip_next_day_pct"] == 21.51
    assert sites["Đà Nẵng"]["leave_23h_pct"] == 21.7
    assert sites["Hà Nội"]["leave_23h_pct"] == 12.54
    assert sites["TP.HCM"]["leave_23h_pct"] == 14.76

    api = data["song_la_api_2026"]
    assert api["khong_can_phan_biet_days"] == 28
    assert api["cuc2_total_days"] == 59
    assert api["cuc2_khong_can_days"] == 28
    assert api["empty_questions_when_needed"] == 0

    doc = DOC_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in doc
    assert "founder_" not in doc
    for tok in ("336 / 696", "48,2759%", "9,6552%", "54,5455%", "15,22%", "21,51%", "21,70%", "12,54%", "14,76%", "28 / 365"):
        assert tok in doc, f"Thiếu số liệu {tok} trong chuyên khảo 60"


def test_dot136_live_cuc2_da_ty_and_da_nang_tst_boundary() -> None:
    # Kiểm sống toàn bộ bất biến Cục 2 trên cặp ngày chẵn -> lẻ (2->3, ..., 28->29, giờ Tý)
    cuc2_even_same = 0
    for m in range(1, 13):
        for i in range(10):
            b = cast_la_so(
                lunar_month=m, lunar_day=2, hour_branch="Tý",
                year_stem=STEMS[i], year_branch=BRANCHES[i], gender="nam",
            )
            a = cast_la_so(
                lunar_month=m, lunar_day=3, hour_branch="Tý",
                year_stem=STEMS[i], year_branch=BRANCHES[i], gender="nam",
            )
            if int(b["cuc"]) == 2:
                assert a["chinh_tinh"]["Tử Vi"] == b["chinh_tinh"]["Tử Vi"]
                cuc2_even_same += 1
            else:
                assert a["chinh_tinh"]["Tử Vi"] != b["chinh_tinh"]["Tử Vi"]
    assert cuc2_even_same == 24

    # Ngày tổng hợp 2026-11-01 23:50 tại Đà Nẵng (108,2°E) vượt mốc 00:00 sang Tảo Tý
    r_dn = dung_song_la_da_ty(birth_datetime_local="2026-11-01T23:50:00", gender="nam", birth_longitude=108.2)
    assert r_dn["trong_khung_da_ty"] is False
    assert r_dn["la_a"]["ngay_am"] == r_dn["la_b"]["ngay_am"]

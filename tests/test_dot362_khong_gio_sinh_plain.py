"""Kiểm thử gắn Cặp Hình Tượng Kép (`chi_gio_plain`, `nap_am_plain`) vào `khong_gio_sinh.py` (Đợt 362)."""

from __future__ import annotations

from engine.bat_tu.khong_gio_sinh import danh_gia_khong_gio_sinh


def test_khong_gio_sinh_attaches_chi_gio_and_nap_am_plain_duals() -> None:
    res = danh_gia_khong_gio_sinh("1990-08-20", gender="nam", include_ha_lac=False)
    inv = res["invariant_pillars"]
    assert inv["year_nap_am_hanh_plain"]
    assert inv["day_nap_am_hanh_plain"]
    for item in inv["year_nap_am_hanh_plain"] + inv["day_nap_am_hanh_plain"]:
        assert item["plain_role"]
        assert item["tuong_doi_song_hien_dai"]

    details = res["hourly_details"]
    assert len(details) == 12
    for row in details:
        cp = row["chi_gio_plain"]
        assert cp["branch"] == row["chi_gio"]
        assert cp["clock_range"]
        assert cp["tuong_doi_song_hien_dai"]
        assert "không thay thế chẩn đoán hay điều trị y khoa" in cp["medical_disclaimer_vi"].lower()


def test_khong_gio_sinh_late_ty_slot_also_maps_chi_gio_plain() -> None:
    res = danh_gia_khong_gio_sinh(
        "1990-08-20",
        gender="nữ",
        include_late_ty_2330=True,
        include_ha_lac=False,
    )
    assert len(res["hourly_details"]) == 13
    for r in res["hourly_details"]:
        expected_branch = "Tý" if r["chi_gio"] == "Tý_đêm" else r["chi_gio"]
        assert r["chi_gio_plain"]["branch"] == expected_branch

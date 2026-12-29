# -*- coding: utf-8 -*-
"""Kiểm thử Đấu trường Tử Vi ↔ iztro@2.7.1 & Song Lá Giờ Dạ Tý (23:00–00:00)."""
from __future__ import annotations

from pathlib import Path

import pytest

from engine.tu_vi.song_la_gio_ty import (
    QUY_UOC_A,
    QUY_UOC_B,
    cham_diem_hieu_chuan,
    dung_song_la_da_ty,
    la_khung_da_ty,
)
from scripts.benchmark_arena.tuvi_iztro_arena import run_arena

ROOT = Path(__file__).resolve().parents[1]
EXCLUSIVE_FILES = (
    ROOT / "scripts/benchmark_arena/tuvi_iztro_arena.py",
    ROOT / "engine/tu_vi/song_la_gio_ty.py",
    ROOT / "client/webapp/src/components/SongLaGioTyCard.vue",
    ROOT / "client/webapp/src/components/SongLaGioTyCard.test.js",
    ROOT / "tests/test_tuvi_external_benchmark.py",
)


def test_arena_iztro_structural_parity_and_intentional_diffs():
    rep = run_arena()
    assert rep["iztro_version"] == "2.7.1"

    # 15/15 ca chuẩn (dayDivide=forward, yearDivide=normal, fixLeap=true) khớp 100%
    p = rep["placement_summary"]
    assert p["total_cases"] == 15
    assert p["matched_cases"] == 15
    assert p["hoa_linh_trung_chau_matched"] == 15

    # Ca biên Dạ Tý 23:30 (nhãn Zero-PII: case_early_zi_mang_chung_1988)
    ez = rep["early_zi_arena"]
    assert ez["case_id"] == "case_early_zi_mang_chung_1988"
    assert ez["phe_a_forward"]["tu_vi"] == "Mão"
    assert ez["phe_a_forward"]["cuc"] == "Thổ Ngũ Cục"
    assert ez["phe_a_forward"]["matches_iztro_forward_14_of_14"] is True
    assert ez["phe_b_current"]["tu_vi"] == "Tuất"
    assert ez["phe_b_current"]["matches_iztro_current_14_of_14"] is True
    assert ez["overlap_a_vs_b_chinh_tinh"] == 0
    assert ez["phe_c_gio_hoi"]["cuc"] == "Hỏa Lục Cục"
    assert ez["phe_c_gio_hoi"]["menh"] == "Ngọ"

    # Tứ Hóa đa phái
    th = rep["tu_hoa_matrix"]
    assert th["mac_dinh"]["matched"] == 40
    assert th["toan_thu_gian_the"]["matched"] == 37
    assert th["toan_thu_ban_dich"]["matched"] == 39
    assert th["trung_chau"]["matched"] == 37
    assert th["thien_luong"]["matched"] == 38

    # Độ sáng 3 sách cổ vs iztro@2.7.1
    bm = rep["brightness_matrix"]
    assert bm["tan_bien"]["exact"] == 55 and bm["tan_bien"]["total"] == 168
    assert bm["toan_thu_zh"]["exact"] == 140 and bm["toan_thu_zh"]["total"] == 161
    assert bm["trung_chau"]["exact"] == 107 and bm["trung_chau"]["total"] == 168

    # Lập Xuân ↔ Tết & Nửa sau tháng nhuận
    cs = rep["calendar_splits"]
    assert cs["pre_tet_lap_xuan_1988"]["yi_matches_iztro_normal"] is True
    assert cs["pre_tet_lap_xuan_1988"]["iztro_exact_differs_cuc"] is True
    assert cs["leap_second_half_2023"]["yi_matches_iztro_fix_leap_true"] is True
    assert cs["leap_second_half_2023"]["iztro_fix_leap_false_differs_menh"] is True


def test_song_la_gio_ty_va_3_cau_hieu_chuan():
    assert la_khung_da_ty("1988-06-05T23:30:00", "Asia/Ho_Chi_Minh") is True
    assert la_khung_da_ty("1988-06-06T00:30:00", "Asia/Ho_Chi_Minh") is False
    assert la_khung_da_ty("1988-06-05T22:15:00", "Asia/Ho_Chi_Minh") is False

    res = dung_song_la_da_ty(birth_datetime_local="1988-06-05T23:30:00", gender="nam", timezone="Asia/Ho_Chi_Minh")
    assert res["trong_khung_da_ty"] is True
    assert res["la_a"]["tu_vi_branch"] == "Mão"
    assert res["la_b"]["tu_vi_branch"] == "Tuất"
    assert res["so_sanh"]["chinh_tinh_trung_nhau"] == 0
    assert res["so_sanh"]["chinh_tinh_tong"] == 14
    assert res["phe_c_tham_chieu"]["doi_cuc_so_voi_a"] is True
    assert len(res["cau_hoi_hieu_chuan"]) == 3
    for q in res["cau_hoi_hieu_chuan"]:
        assert q["goi_y_a"] != q["goi_y_b"]
        assert "không phải phán định số phận" in q["nhan_kiem_chung"]

    s_a = cham_diem_hieu_chuan(["A", "A", "B"])
    assert s_a["khuyen_nghi"] == QUY_UOC_A and s_a["diem_a"] == 2 and s_a["diem_b"] == 1
    s_b = cham_diem_hieu_chuan({"q1_su_nghiep": "B", "q2_gia_dinh_doi_tac": "B", "q3_diem_nong_tu_hoa": "khong_ro"})
    assert s_b["khuyen_nghi"] == QUY_UOC_B and s_b["diem_b"] == 2
    s_tie = cham_diem_hieu_chuan(["A", "B", "khong_ro"])
    assert s_tie["khuyen_nghi"] == "chua_du_bang_chung"

    with pytest.raises(ValueError):
        cham_diem_hieu_chuan(["X", "A", "B"])


def test_zero_pii_va_khong_tim_ai():
    banned_tokens = ("founder", "thang@", "nguyen van", "192.168.")
    for p in EXCLUSIVE_FILES:
        txt = p.read_text(encoding="utf-8").lower()
        if p.name != "test_tuvi_external_benchmark.py":
            for tok in banned_tokens:
                assert tok not in txt, f"PII/banned token {tok!r} in {p.name}"

# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 1 Đón Tết: Lưu Niên & Vận 12 Tháng Âm Lịch (trích nguồn, tháng nhuận, chống Barnum)."""
from __future__ import annotations

from engine.tu_vi.luu_nien_12_thang import (
    measure_jaccard_diversity,
    tinh_luu_nien_12_thang_tet,
)


def test_dinh_mui_2027_structure_citations_and_no_leap():
    res = tinh_luu_nien_12_thang_tet(
        birth_datetime_local="1990-05-15T08:30:00",
        gender="nam",
        nam_am_lich=2027,
    )
    assert res["zero_llm"] is True and res["zero_pii"] is True
    assert res["can_chi_nam"] == "Đinh Mùi"
    assert res["co_thang_nhuan"] is False
    assert res["phuong_an_nhuan"] is None
    assert res["tet_solar_date"] == "2027-02-06"
    assert len(res["van_12_thang"]) == 12
    assert [m["thang_am"] for m in res["van_12_thang"]] == list(range(1, 13))
    # Ngũ Hổ Độn năm Đinh (Đinh/Nhâm -> Nhâm Dần cho tháng Giêng)
    assert res["van_12_thang"][0]["can_chi_thang"] == "Nhâm Dần"
    assert res["van_12_thang"][1]["can_chi_thang"] == "Quý Mão"
    # Tỷ lệ nền & trích nguồn đầy đủ
    assert res["base_rate"]["cung_luu_nguyet_pct"] == 8.33
    assert len(res["citations"]) >= 4
    assert "không phải phán định số phận" in res["epistemic_note_vi"]


def test_at_ty_2025_leap_month_6_dual_option():
    res = tinh_luu_nien_12_thang_tet(
        birth_datetime_local="1992-08-20T14:15:00",
        gender="nữ",
        nam_am_lich=2025,
    )
    assert res["can_chi_nam"] == "Ất Tỵ"
    assert res["co_thang_nhuan"] is True
    assert res["thang_nhuan"] == 6
    pa = res["phuong_an_nhuan"]
    assert pa is not None
    assert pa["gan_thang_truoc"]["thang_am"] == 6
    assert pa["gan_thang_sau"]["thang_am"] == 7
    assert "Đằng Sơn" in pa["nguon_vi"]


def test_tu_hoa_phai_switch_mau_year_2028():
    # Năm Mậu Thân 2028: phái mặc định vs Trung Châu khác Hóa Khoa (Hữu Bật vs Thái Dương)
    d_def = tinh_luu_nien_12_thang_tet(
        birth_datetime_local="1990-05-15T08:30:00",
        gender="nam",
        nam_am_lich=2028,
    )
    d_tc = tinh_luu_nien_12_thang_tet(
        birth_datetime_local="1990-05-15T08:30:00",
        gender="nam",
        nam_am_lich=2028,
        tu_hoa_phai="trung_chau",
    )
    assert d_def["can_chi_nam"] == "Mậu Thân"
    assert d_def["luu_nien"]["tu_hoa_luu_nien"]["Khoa"]["star"] == "Hữu Bật"
    assert d_tc["luu_nien"]["tu_hoa_luu_nien"]["Khoa"]["star"] == "Thái Dương"


def test_anti_barnum_jaccard_24_profiles_low_overlap():
    profiles = [
        (
            f"{1980 + i}-{1 + (i % 12):02d}-{1 + (i * 5) % 26:02d}T{(i * 7) % 24:02d}:15:00",
            "nam" if i % 2 == 0 else "nữ",
        )
        for i in range(24)
    ]
    stats = measure_jaccard_diversity(profiles, nam_am_lich=2027)
    assert stats["n_profiles"] == 24
    assert stats["n_pairs"] == 276
    assert stats["mean_jaccard"] < 0.15, stats
    assert stats["min_jaccard"] == 0.0, stats


def test_dinh_mui_2027_ba_tang_doi_thuong_va_sach_no_boc():
    res = tinh_luu_nien_12_thang_tet(
        birth_datetime_local="1990-05-15T10:00:00",
        gender="nam",
        nam_am_lich=2027,
    )
    ln = res["luu_nien"]
    assert "Nô Bộc" not in ln["goi_y_dau_nam_vi"]
    bt_nam = ln["ba_tang_nam"]
    assert set(bt_nam) == {"tang_1_doi_thuong", "tang_2_thuc_hanh", "tang_3_nguon_co_hoc"}
    assert "Nô Bộc" not in bt_nam["tang_1_doi_thuong"]
    assert "Nô Bộc" not in bt_nam["tang_3_nguon_co_hoc"]
    assert "Cộng Sự" in bt_nam["tang_3_nguon_co_hoc"]
    for bad in ("Hóa Lộc", "Hóa Kỵ", "Lưu Thái Tuế", "sẽ ", "chắc chắn"):
        assert bad not in bt_nam["tang_1_doi_thuong"], bad

    for m in res["van_12_thang"]:
        assert "Nô Bộc" not in m["goi_y_chu_dong_vi"]
        bt = m["ba_tang_thang"]
        assert set(bt) == {"tang_1_doi_thuong", "tang_2_thuc_hanh", "tang_3_nguon_co_hoc"}
        assert "Nô Bộc" not in bt["tang_1_doi_thuong"]
        assert "Nô Bộc" not in bt["tang_3_nguon_co_hoc"]
        assert "sẽ " not in bt["tang_1_doi_thuong"]
        assert "((" not in bt["tang_3_nguon_co_hoc"]


def test_p3_polish_2031_loc_ky_same_palace_and_no_double_paren():
    from engine.tu_vi.luu_nien_12_thang import _build_ba_tang_nam

    res_2031 = tinh_luu_nien_12_thang_tet(
        birth_datetime_local="1990-05-15T10:00:00",
        gender="nam",
        nam_am_lich=2031,
    )
    bt_nam = res_2031["luu_nien"]["ba_tang_nam"]
    ln_th = res_2031["luu_nien"]["tu_hoa_luu_nien"]
    assert ln_th["Lộc"]["palace"] == ln_th["Kỵ"]["palace"]
    assert "cùng dồn về mảng" in bt_nam["tang_1_doi_thuong"]
    assert "còn phần nên rà kỹ nằm ở" not in bt_nam["tang_1_doi_thuong"]
    assert "((" not in bt_nam["tang_3_nguon_co_hoc"]
    assert "ở mảng việc đi lại" not in bt_nam["tang_1_doi_thuong"]
    # Synthetic missing-star palace fallback must not render double parentheses
    fake_th = {
        k: {"star": f"S_{k}", "branch": None, "palace": "(ngoài bảng chính/phụ tinh)"}
        for k in ("Lộc", "Quyền", "Khoa", "Kỵ")
    }
    syn = _build_ba_tang_nam(2027, "Đinh", "Mùi", "Mệnh", fake_th, "Toàn Thư")
    assert "((" not in syn["tang_3_nguon_co_hoc"]
    assert "))" not in syn["tang_3_nguon_co_hoc"]


def test_api_get_luu_nien_12_thang_happy_and_errors(monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    from api import tu_vi_routes
    from engine.tu_vi import from_birth

    app = FastAPI()
    app.include_router(tu_vi_routes.router)
    client = TestClient(app)

    r = client.get(
        "/api/tu-vi/luu-nien-12-thang",
        params={"at": "1990-05-15T10:00:00", "gender": "nữ", "year": 2027},
    )
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["schema_version"] == "tu_vi_luu_nien_12_thang.v1"
    assert d["can_chi_nam"] == "Đinh Mùi"
    assert d["zero_llm"] is True and d["zero_pii"] is True
    assert len(d["van_12_thang"]) == 12
    assert "ba_tang_nam" in d["luu_nien"]
    assert "Nô Bộc" not in d["luu_nien"]["ba_tang_nam"]["tang_1_doi_thuong"]
    assert "Nô Bộc" not in d["luu_nien"]["ba_tang_nam"]["tang_3_nguon_co_hoc"]

    # Default year resolves to nam_am_lich_hien_tai()
    monkeypatch.setattr(from_birth, "nam_am_lich_hien_tai", lambda: 2029)
    r_def = client.get("/api/tu-vi/luu-nien-12-thang", params={"at": "1990-05-15T10:00:00"})
    assert r_def.status_code == 200
    assert r_def.json()["nam_am_lich"] == 2029
    assert r_def.json()["can_chi_nam"] == "Kỷ Dậu"

    # Bad gender / bad year / bad datetime / bad tz return clean 422 without leaking details
    assert client.get("/api/tu-vi/luu-nien-12-thang", params={"at": "1990-05-15T10:00", "gender": "khac"}).status_code == 422
    assert client.get("/api/tu-vi/luu-nien-12-thang", params={"at": "1990-05-15T10:00", "year": 1800}).status_code == 422
    assert client.get("/api/tu-vi/luu-nien-12-thang", params={"at": "not-a-date"}).status_code == 422
    assert client.get("/api/tu-vi/luu-nien-12-thang", params={"at": "1990-05-15"}).status_code == 422
    r_tz = client.get("/api/tu-vi/luu-nien-12-thang", params={"at": "1990-05-15T10:00", "tz": "Invalid/No_Such_Zone"})
    assert r_tz.status_code == 422
    assert "Invalid/No_Such_Zone" not in r_tz.text
    r_tz_long = client.get("/api/tu-vi/luu-nien-12-thang", params={"at": "1990-05-15T10:00", "tz": "A" * 300})
    assert r_tz_long.status_code == 422
    assert "AAAA" not in r_tz_long.text
    r_phai = client.get(
        "/api/tu-vi/luu-nien-12-thang",
        params={"at": "1990-05-15T10:00", "tu_hoa_phai": "phai_khong_ton_tai"},
    )
    assert r_phai.status_code == 422
    assert "Phái Tứ Hóa không hợp lệ." in r_phai.text
    # NFD macOS Unicode gender "nữ" must succeed
    r_nfd = client.get(
        "/api/tu-vi/luu-nien-12-thang",
        params={"at": "1990-05-15T10:00:00", "gender": "n\u01b0\u0303", "year": 2027},
    )
    assert r_nfd.status_code == 200
    # Ensure ADR-0040 VN 1965 birth matches direct engine call (no double shift!)
    r_65 = client.get("/api/tu-vi/luu-nien-12-thang", params={"at": "1965-05-15T10:00:00", "year": 2027})
    assert r_65.status_code == 200
    direct_65 = tinh_luu_nien_12_thang_tet(
        birth_datetime_local="1965-05-15T10:00:00",
        gender="nam",
        nam_am_lich=2027,
    )
    assert r_65.json()["la_so_goc"] == direct_65["la_so_goc"]

"""Kiểm thử Đấu trường đối sánh Bát Tự ↔ JPL DE440s/sxtwl & Bản Đồ Hội Tụ 1 Trang (`0` pytest.skip).

Zero-PII: chỉ dùng nhãn `case_early_zi_mang_chung_1988` (`1988-06-05T23:30:00`, nam).
"""
from __future__ import annotations

from engine.cross_paradigm.ban_hoi_tu_1_trang import build_ban_hoi_tu_1_trang
from scripts.benchmark_arena.battu_astronomy_arena import (
    CASE_GENDER,
    CASE_ID,
    CASE_ISO,
    benchmark_early_zi_conventions,
    benchmark_jpl_de440s_vs_sxtwl,
    measure_specificity_vs_barnum,
)


def test_jpl_de440s_matches_core_tiet_khi_sub_arcsecond():
    res = benchmark_jpl_de440s_vs_sxtwl(1988)
    if res["available"]:
        assert res["max_abs_error_arcsec"] < 1.0
        mc = [r for r in res["samples"] if r["so_tiet"] == 11][0]
        assert mc["local_vn_iso"].startswith("1988-06-05T18:14:")
        assert abs(mc["jpl_de440s_lon_deg"] - 75.0) < 0.001
    else:
        assert "de440s.bsp" in res["reason"]


def test_early_zi_mang_chung_1988_conventions_and_cross_engine_sync():
    res = benchmark_early_zi_conventions()
    assert res["case_id"] == CASE_ID
    yc = res["conventions"]["yi_chronos_sxtwl_zao_zi"]
    assert yc["pillars"] == {
        "year": "Mậu Thìn",
        "month": "Mậu Ngọ",
        "day": "Nhâm Thìn",
        "hour": "Canh Tý",
    }
    assert yc["matches_sxtwl_next_day"] is True
    assert yc["matches_ngu_thu_don"] is True
    assert res["conventions"]["thi_truong_cong_kep_plus_24h"]["pillars"]["day"] == "Quý Tỵ"
    assert res["conventions"]["thi_truong_cong_kep_plus_24h"]["pillars"]["hour"] == "Nhâm Tý"
    assert res["bat_tu_day_synced_with_luc_hao"] is True
    assert res["bat_tu_month_synced_with_luc_hao"] is True
    assert res["bat_tu_all_4_synced_with_ky_mon"] is True
    assert res["cross_engine_pillars"]["ky_mon_tiet_khi"] == "Mang Chủng"


def test_specificity_score_beats_barnum_generic_baseline():
    res = measure_specificity_vs_barnum(n_random=100, seed=20270301)
    assert res["barnum_generic_score"] == 0.0
    assert res["case_specificity_score"] > 30.0
    assert res["specificity_gain_over_barnum"] > 30.0
    assert res["mean_jaccard_distance_vs_random_100"] > 0.6
    assert "cach_cuc:Chính Tài cách (正財格)" in res["case_features"]


def test_ban_hoi_tu_1_trang_three_blocks_and_paradigm_clean():
    out = build_ban_hoi_tu_1_trang(
        case_label=CASE_ID,
        birth_datetime_local=CASE_ISO,
        gender=CASE_GENDER,
    )
    assert out["zero_pii"] is True
    assert out["paradigm_ok"] is True
    assert out["paradigm_flags"] == []
    assert out["schools_included"] == ["Bát Tự", "Tử Vi"]
    assert len(out["hanh_dong_thuc_te"]) == 3
    assert len(out["diem_dong_thuan"]) + len(out["khac_biet_va_ly_do"]) >= 2
    assert all(a["viec_nen_lam"] and a["viec_nen_tranh"] for a in out["hanh_dong_thuc_te"])
    # Khóa hồi quy 2 lỗi P1: đọc đúng menh_index (Thiên Tướng) và không đếm nhầm Lộc Tồn là Lục Sát
    blob = " ".join(
        [x["noi_dung"] for x in out["diem_dong_thuan"]]
        + [x["goc_nhin_b"] for x in out["khac_biet_va_ly_do"]]
    )
    assert "Thiên Tướng" in blob
    assert "Vô Chính Diệu" not in blob
    assert "không có Lục Sát" in blob
    assert "1 sát tinh" not in blob

    # Khi chỉ có 1 trường phái: không đẩy vào diem_dong_thuan
    from engine.bat_tu import cast_bat_tu

    bt_only = cast_bat_tu(birth_datetime_local=CASE_ISO, timezone="Asia/Ho_Chi_Minh", gender=CASE_GENDER)
    single = build_ban_hoi_tu_1_trang(case_label=CASE_ID, bat_tu_state=bt_only)
    assert single["diem_dong_thuan"] == []
    assert len(single["khac_biet_va_ly_do"]) == 1
    assert single["khac_biet_va_ly_do"][0]["muc_do"] == "một_phía"

# -*- coding: utf-8 -*-
"""Kiểm thử Thước Tự Soi Chuyển Hóa 4 Nấc (Hình → Khí → Thần → Tâm) — decisions/0053 Vòng 2."""
from __future__ import annotations

import itertools
import json

import pytest

from engine.cross_paradigm.trang_hoi_tu import build_trang_hoi_tu
from engine.nhan_tuong.schemas import NhanTuongRequest, T0ProfileRef
from engine.nhan_tuong.service import phan_tich_nhan_tuong
from engine.nhan_tuong.thuoc_chuyen_hoa_4_nac import build_thuoc_chuyen_hoa_4_nac

FORBIDDEN_0053 = (
    "t_now",
    "t_0",
    "Nhật chủ",
    "Dụng thần",
    "Kiêu Thần",
    "Thực Thần",
    "Tam hợp",
    "Miếu Vượng",
    "Tứ Hóa",
    "Khôi Việt",
    "Cương–Nhu",
    "Băng Giám",
    "máy chủ",
    "self_party_pct",
    "Iron Rule",
    "Zero-Storage",
    "PII",
    "ADR-",
    "card-nt-",
    "FACS",
    "RAM",
    "A/L/W",
    "Cheirognomy",
    "Cheiromancy",
    "ngũ hành",
    "điển tịch",
    "phù ức",
    "cực vượng",
)


def _assert_clean_ruler(ruler: dict) -> None:
    assert ruler["an_toan_khong_du_lieu_rieng"] is True
    steps = ruler["bon_nac"]
    assert [s["ma_nac"] for s in steps] == ["hinh", "khi", "than", "tam"]
    assert [s["trong_so_pct"] for s in steps] == [10, 20, 30, 40]
    assert sum(s["trong_so_pct"] for s in steps) == 100
    assert ruler["huong_chuyen_hoa_vi"] in {"lam_trong", "can_lang_lai", "chua_du_dau_hieu"}
    assert ruler["nac_can_cham_nhat"] in {"hinh", "khi", "than", "tam"}
    assert len(ruler["ket_luan_15s_vi"].split()) <= 28
    ht = ruler.get("hinh_tuong_de_lien_tuong")
    assert isinstance(ht, dict)
    for k in ("thien_nhien_vi", "doi_song_2027_vi", "luc_thuan_vi", "luc_qua_tai_vi", "cach_cam_lai_vi"):
        assert isinstance(ht.get(k), str) and len(ht[k].strip()) >= 12
    blob = json.dumps(ruler, ensure_ascii=False)
    for bad in FORBIDDEN_0053 + ("hàn nho", "tể phụ", "bách quan", "thê thiếp", "quan phủ", "triều đình", "vương hầu"):
        assert bad not in blob, f"Rò từ cấm 0053/0054 ({bad!r}) trong {blob}"


def test_thuoc_4_nac_empty_does_not_fabricate_score():
    r = build_thuoc_chuyen_hoa_4_nac({})
    assert r["diem_tong_trong_so"] is None
    assert r["so_nac_da_ghi"] == 0
    assert r["huong_chuyen_hoa_vi"] == "chua_du_dau_hieu"
    assert r["nac_can_cham_nhat"] == "tam"
    _assert_clean_ruler(r)


def test_thuoc_4_nac_high_vs_low_and_tie_priority():
    strong = build_thuoc_chuyen_hoa_4_nac(
        {
            "self_reported_state": "on_dinh",
            "gaze_steadiness": "vung",
            "posture": "ngay_ngan",
            "voice_rhythm": "deu_am",
            "hanh_vi_nhat_quan": True,
            "co_ky_luat_chu_mat": True,
        },
        birth_element="Mộc",
        birth_balance="can_bang",
    )
    assert strong["diem_tong_trong_so"] == 100
    assert strong["huong_chuyen_hoa_vi"] == "lam_trong"
    assert "căng đầu" in strong["nut_that_goc_vi"]
    _assert_clean_ruler(strong)

    strained = build_thuoc_chuyen_hoa_4_nac(
        {
            "self_reported_state": "thieu_ngu",
            "gaze_steadiness": "phan_tan",
            "voice_rhythm": "khan_tam_thoi",
            "capture_distance_cm": 28,
        },
        birth_element="Hỏa",
        birth_balance="can_tiet_giam",
    )
    assert strained["diem_tong_trong_so"] == 33
    assert strained["huong_chuyen_hoa_vi"] == "can_lang_lai"
    # Cả 4 nấc đều điểm 1 -> ưu tiên nấc trọng số cao nhất ('tam')
    assert strained["nac_can_cham_nhat"] == "tam"
    assert "bốc nóng" in strained["nut_that_goc_vi"]
    _assert_clean_ruler(strained)


@pytest.mark.parametrize("el", ["mộc", "hỏa", "thổ", "kim", "thủy", ""])
@pytest.mark.parametrize("bal", ["vượng", "trung_hòa", "nhược", "can_bang", "can_boi_duong", "can_tiet_giam", ""])
def test_thuoc_4_nac_element_balance_matrix_clean(el: str, bal: str):
    r = build_thuoc_chuyen_hoa_4_nac(
        {"self_reported_state": "cang_thang", "voice_rhythm": "hut_hoi"},
        birth_element=el,
        birth_balance=bal,
    )
    _assert_clean_ruler(r)


def test_thuoc_4_nac_exhaustive_small_grid_zero_jargon():
    states = ["", "on_dinh", "thieu_ngu", "cang_thang"]
    lights = ["", "tot", "nguoc_sang"]
    gazes = ["", "vung", "phan_tan"]
    voices = ["", "deu_am", "hut_hoi", "gap", "khan_tam_thoi"]
    postures = ["", "ngay_ngan"]
    for st, lg, gz, vc, po in itertools.product(states, lights, gazes, voices, postures):
        r = build_thuoc_chuyen_hoa_4_nac(
            {
                "self_reported_state": st,
                "lighting_quality": lg,
                "gaze_steadiness": gz,
                "voice_rhythm": vc,
                "posture": po,
            },
            birth_element="thủy",
            birth_balance="can_boi_duong",
        )
        assert r["an_toan_khong_du_lieu_rieng"] is True
        assert len(r["ket_luan_15s_vi"].split()) <= 28


def test_thuoc_4_nac_wired_in_service_and_trang_hoi_tu_zero_pii():
    rep = phan_tich_nhan_tuong(
        NhanTuongRequest(
            t0_profile=T0ProfileRef(source_school="bat_tu", nhat_chu_hanh="kim", vuong_nhuoc="trung_hòa")
        )
    )
    ruler = rep.cross_ref_t0_tnow["thuoc_chuyen_hoa_4_nac"]
    assert isinstance(ruler, dict)
    assert "tự gò mình" in ruler["nut_that_goc_vi"]
    _assert_clean_ruler(ruler)

    ht = build_trang_hoi_tu(
        birth_datetime_local="1990-05-15T08:30:00",
        gender="nam",
        birth_province="Hà Nội",
        as_of_datetime_local="2027-02-10T09:00:00",
        nhan_tuong_profile={
            "self_reported_state": "on_dinh",
            "gaze_steadiness": "vung",
            "posture": "ngay_ngan",
            "voice_rhythm": "deu_am",
        },
    )
    ht_ruler = ht["overview"]["nhan_tuong_thuoc_4_nac"]
    assert isinstance(ht_ruler, dict)
    assert ht_ruler == ht["school_details"]["nhan_tuong_hoc"]["thuoc_chuyen_hoa_4_nac"]
    _assert_clean_ruler(ht_ruler)
    blob = json.dumps(ht_ruler, ensure_ascii=False)
    for pii in ("1990-05-15", "08:30", "Hà Nội", "2027-02-10"):
        assert pii not in blob

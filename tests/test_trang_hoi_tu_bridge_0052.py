# -*- coding: utf-8 -*-
"""Kiểm thử cầu nối đời thường 15 giây t_now ↔ t_0 trên Trang Hội Tụ (decisions/0052)."""
from __future__ import annotations

import json

import pytest

from engine.cross_paradigm.trang_hoi_tu import build_trang_hoi_tu
from engine.nhan_tuong.cross_ref import build_cross_ref_t0_tnow, build_everyday_t0_bridge_15s
from engine.nhan_tuong.service import phan_tich_nhan_tuong
from engine.nhan_tuong.schemas import NhanTuongRequest, T0ProfileRef

FORBIDDEN_0052_TOKENS = (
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


def _assert_clean_0052(bridge: dict) -> None:
    assert bridge["an_toan_khong_du_lieu_rieng"] is True
    assert bridge["trang_thai_lam_trong_hay_duc"] in {
        "dang_lam_trong",
        "can_nghi_hoi_suc",
        "dang_trung_tinh",
        "tam_nhieu_anh_sang",
    }
    sentence = bridge["mot_cau_doi_chieu_15s"]
    assert 6 <= len(sentence.split()) <= 32, f"Câu 15 giây quá dài/ngắn ({len(sentence.split())} từ): {sentence}"
    blob = json.dumps(bridge, ensure_ascii=False)
    for bad in FORBIDDEN_0052_TOKENS:
        assert bad not in blob, f"Rò từ cấm decisions/0052 ({bad!r}) trong {blob}"


@pytest.mark.parametrize(
    "element,expected_phrase",
    [
        ("Mộc", "vươn lên"),
        ("Hỏa", "nhiệt huyết"),
        ("Thổ", "vững vàng"),
        ("Kim", "rành mạch"),
        ("Thủy", "uyển chuyển"),
        ("wood", "vươn lên"),
        ("water", "uyển chuyển"),
        ("", "hạt giống tính cách riêng"),
    ],
)
def test_everyday_bridge_covers_all_elements_and_zero_jargon(element: str, expected_phrase: str):
    bridge = build_everyday_t0_bridge_15s(
        {
            "self_reported_state": "on_dinh",
            "gaze_steadiness": "vung",
            "posture": "ngay_ngan",
            "voice_rhythm": "deu_am",
        },
        birth_element=element,
        birth_balance="can_bang",
    )
    assert bridge["trang_thai_lam_trong_hay_duc"] == "dang_lam_trong"
    assert expected_phrase in bridge["hat_giong_luc_sinh_vi"]
    _assert_clean_0052(bridge)


def test_everyday_bridge_status_transitions_and_optical_guards():
    tired = build_everyday_t0_bridge_15s(
        {"self_reported_state": "thieu_ngu", "lighting_quality": "nguoc_sang"},
        birth_element="Hỏa",
        birth_balance="can_tiet_giam",
    )
    assert tired["trang_thai_lam_trong_hay_duc"] == "can_nghi_hoi_suc"
    assert "lệch sáng" in tired["hom_nay_3_dau_hieu"]["khi_sac"]
    _assert_clean_0052(tired)

    bad_light = build_everyday_t0_bridge_15s(
        {"lighting_quality": "toi", "capture_distance_cm": 25},
        birth_element="Thủy",
        birth_balance="can_boi_duong",
    )
    assert bad_light["trang_thai_lam_trong_hay_duc"] == "tam_nhieu_anh_sang"
    assert "quá gần" in bad_light["hom_nay_3_dau_hieu"]["than_thai"]
    _assert_clean_0052(bad_light)

    neutral = build_everyday_t0_bridge_15s({}, birth_element="Kim")
    assert neutral["trang_thai_lam_trong_hay_duc"] == "dang_trung_tinh"
    _assert_clean_0052(neutral)

    for bad_dist in (0, -10, float("nan"), float("inf")):
        b = build_everyday_t0_bridge_15s({"capture_distance_cm": bad_dist})
        assert "quá gần" not in b["hom_nay_3_dau_hieu"]["than_thai"]
        _assert_clean_0052(b)


def test_trang_hoi_tu_wires_bridge_15s_with_zero_pii_and_zero_jargon():
    out_none = build_trang_hoi_tu(
        birth_datetime_local="1990-05-15T08:30:00",
        gender="nam",
        birth_province="Hà Nội",
        as_of_datetime_local="2027-02-10T09:00:00",
    )
    assert out_none["overview"]["nhan_tuong_status"] == "opt_in_required"
    assert out_none["overview"]["nhan_tuong_doi_chieu_15s"] is None
    assert "15 giây" in out_none["overview"]["nhan_tuong_note_vi"]

    out_with = build_trang_hoi_tu(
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
    bridge = out_with["overview"]["nhan_tuong_doi_chieu_15s"]
    assert isinstance(bridge, dict)
    assert bridge == out_with["school_details"]["nhan_tuong_hoc"]["doi_chieu_doi_thuong_15s"]
    assert bridge["trang_thai_lam_trong_hay_duc"] == "dang_lam_trong"
    _assert_clean_0052(bridge)
    # Zero PII leaked from birth inputs into the 15s bridge
    blob = json.dumps(bridge, ensure_ascii=False)
    for pii in ("1990-05-15", "08:30", "Hà Nội", "2027-02-10"):
        assert pii not in blob


def test_cross_ref_and_phan_tich_service_expose_bridge_15s():
    rep = phan_tich_nhan_tuong(
        NhanTuongRequest(
            t0_profile=T0ProfileRef(
                source_school="bat_tu",
                nhat_chu_hanh="hỏa",
                vuong_nhuoc="vượng",
                self_party_pct=70.0,
            )
        )
    )
    bridge = rep.cross_ref_t0_tnow["doi_chieu_doi_thuong_15s"]
    assert isinstance(bridge, dict)
    assert "nhiệt huyết" in bridge["hat_giong_luc_sinh_vi"]
    assert "dễ quá sức" in bridge["hat_giong_luc_sinh_vi"]
    _assert_clean_0052(bridge)

    # Also works cleanly when t0 uses schema enum 'trung_hòa' (with underscore)
    rep_mid = phan_tich_nhan_tuong(
        NhanTuongRequest(
            t0_profile=T0ProfileRef(
                source_school="bat_tu",
                nhat_chu_hanh="thổ",
                vuong_nhuoc="trung_hòa",
            )
        )
    )
    mid_bridge = rep_mid.cross_ref_t0_tnow["doi_chieu_doi_thuong_15s"]
    assert "dễ giữ thế cân bằng" in mid_bridge["hat_giong_luc_sinh_vi"]
    _assert_clean_0052(mid_bridge)

    # Also works cleanly when t0 is None
    empty_xref = build_cross_ref_t0_tnow(
        None,
        {
            "derived_flags": {"thieu_ngu": True, "chi_la_thoi_thai": False, "than_khi_on_dinh": False},
            "thanh_am": {"code": "chua_ro"},
        },
        {"anh_sang_kem": False, "selfie_distortion_warning": {"detected": False}},
    )
    assert empty_xref["doi_chieu_doi_thuong_15s"]["trang_thai_lam_trong_hay_duc"] == "can_nghi_hoi_suc"
    _assert_clean_0052(empty_xref["doi_chieu_doi_thuong_15s"])

    # Schema voice codes mapped cleanly from demeanor_channel
    voice_fast = build_cross_ref_t0_tnow(
        None,
        {
            "derived_flags": {"thieu_ngu": False, "chi_la_thoi_thai": False, "than_khi_on_dinh": False},
            "thanh_am": {"code": "nhanh_gap"},
            "am_du_am": "chua_ro",
        },
        {"anh_sang_kem": False, "selfie_distortion_warning": {"detected": False}},
    )["doi_chieu_doi_thuong_15s"]
    assert voice_fast["trang_thai_lam_trong_hay_duc"] == "can_nghi_hoi_suc"
    assert "hơi gấp" in voice_fast["hom_nay_3_dau_hieu"]["giong_noi"]
    _assert_clean_0052(voice_fast)

    voice_clear = build_cross_ref_t0_tnow(
        None,
        {
            "derived_flags": {"thieu_ngu": False, "chi_la_thoi_thai": False, "than_khi_on_dinh": False},
            "thanh_am": {"code": "trong_vang"},
            "am_du_am": "thu_gon_deu",
        },
        {"anh_sang_kem": False, "selfie_distortion_warning": {"detected": False}},
    )["doi_chieu_doi_thuong_15s"]
    assert voice_clear["trang_thai_lam_trong_hay_duc"] == "dang_lam_trong"
    assert "Giọng đều" in voice_clear["hom_nay_3_dau_hieu"]["giong_noi"]
    _assert_clean_0052(voice_clear)

    voice_hoarse = build_cross_ref_t0_tnow(
        None,
        {
            "derived_flags": {"thieu_ngu": False, "chi_la_thoi_thai": False, "than_khi_on_dinh": False},
            "thanh_am": {"code": "khan_tam_thoi"},
            "am_du_am": "chua_ro",
        },
        {"anh_sang_kem": False, "selfie_distortion_warning": {"detected": False}},
    )["doi_chieu_doi_thuong_15s"]
    assert voice_hoarse["trang_thai_lam_trong_hay_duc"] == "can_nghi_hoi_suc"
    assert "khàn tạm thời" in voice_hoarse["hom_nay_3_dau_hieu"]["giong_noi"]
    assert "Giọng đang khàn tạm thời" in voice_hoarse["mot_cau_doi_chieu_15s"]
    _assert_clean_0052(voice_hoarse)

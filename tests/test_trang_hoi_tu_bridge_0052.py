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


def test_decisions_0069_nhan_tuong_6d_validation_and_synthesis(monkeypatch):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from pydantic import ValidationError

    from api.trang_hoi_tu_routes import router as trang_hoi_tu_router
    from engine.cross_paradigm.nhan_tuong_6d import (
        NhanTuong6dPayload,
        build_nhan_tuong_6d_synthesis,
    )

    # 1. Chặn bool, NaN, inf, số nguyên quá lớn (OverflowError), extra field, base64, từ miệt thị
    bad_payloads = [
        {"nhan_than_4d": {"dinh_quang_pct": True}},
        {"nhan_than_4d": {"tang_than_pct": float("nan")}},
        {"nhan_than_4d": {"thanh_minh_pct": float("inf")}},
        {"nhan_than_4d": {"hoa_khi_pct": 10**400}},
        {"nhan_than_4d": {"dinh_quang_pct": 101}},
        {"nhan_than_4d": {"dinh_quang_pct": -1}},
        {"image_b64": "abc"},
        {"cot_cach_3d": "data:image/jpeg;base64,AAAA"},
        {"cot_cach_3d": "data:application/octet-stream,AAAA"},
        {"cot_cach_3d": "ba\u200bse64 secret"},
        {"cot_cach_3d": "ｂａｓｅ６４"},
        {"cot_cach_3d": "Tam\x00Đình"},
        {"cot_cach_3d": "Tam\x07Đình"},
        {"cot_cach_3d": "Tam\x85Đình"},
        {"cot_cach_3d": "Tam\u202eĐình"},
        {"khi_sac_tiet_khi": {"solar_term": "\ufeffTiểu Hàn"}},
        {"menh_tuong_anchor": "embedding-vec-123"},
        {"duong_than_focus": "tránh tiểu nhân đoán vận"},
        {"duong_than_focus": "tiểu\u0000 nhân"},
        {"duong_than_focus": "chẩn đoán ung thư"},
        {"duong_than_focus": "bệnh lý nặng"},
        {"duong_than_focus": "tư vấn y khoa"},
        {"tay_am_3d": {"voice_tone_band": "voiceprint_secret"}},
        {"khi_sac_tiet_khi": {"solar_term": "x" * 60}},
    ]
    for bad in bad_payloads:
        with pytest.raises(ValidationError):
            NhanTuong6dPayload.model_validate(bad)

    # 2. Khóa trần 65% cho single_image_static (đồng bộ sang khi_sac_tiet_khi & tắt rppg_calm_pct), giữ 100% cho multi_frame_dynamic, {} -> None
    static_model = NhanTuong6dPayload.model_validate({
        "nhan_than_4d": {
            "dinh_quang_pct": 92,
            "tang_than_pct": 48,
            "input_mode": "single_image_static",
        },
        "khi_sac_tiet_khi": {
            "an_duong_bright_pct": 88,
            "solar_term": "Tiểu Hàn",
            "rppg_calm_pct": 67,
        },
    })
    assert static_model.nhan_than_4d.dinh_quang_pct == 65.0
    assert static_model.nhan_than_4d.tang_than_pct == 48.0
    assert static_model.khi_sac_tiet_khi.an_duong_bright_pct == 65.0
    assert static_model.khi_sac_tiet_khi.rppg_calm_pct is None

    static_rppg_only = build_nhan_tuong_6d_synthesis({
        "nhan_than_4d": {"dinh_quang_pct": 50, "input_mode": "single_image_static"},
        "khi_sac_tiet_khi": {"rppg_calm_pct": 70},
    })
    ks_static_only = next(d for d in static_rppg_only["dimensions"] if d["id"] == "khi_sac_tiet_khi")
    assert ks_static_only["has_signal"] is False
    assert "tắt đo nhịp quang học" in ks_static_only["reading_vi"].lower()

    dyn_model = NhanTuong6dPayload.model_validate({
        "nhan_than_4d": {
            "dinh_quang_pct": 88,
            "input_mode": "multi_frame_dynamic",
        },
        "khi_sac_tiet_khi": {
            "an_duong_bright_pct": 74,
            "rppg_calm_pct": 68,
        },
    })
    assert dyn_model.nhan_than_4d.dinh_quang_pct == 88.0
    assert dyn_model.khi_sac_tiet_khi.an_duong_bright_pct == 74.0
    assert dyn_model.khi_sac_tiet_khi.rppg_calm_pct == 68.0
    assert build_nhan_tuong_6d_synthesis({}) is None

    # 3. Nối đầy đủ 6 chiều trong build_trang_hoi_tu & endpoint POST /trang-hoi-tu (0 ảnh, 0 LLM, 0 PII)
    sample_6d = {
        "cot_cach_3d": "Tam Đình cân đối 33–34–33%",
        "nhan_than_4d": {
            "dinh_quang_pct": 90,
            "tang_than_pct": 44,
            "thanh_minh_pct": 58,
            "hoa_khi_pct": 63,
            "input_mode": "single_image_static",
        },
        "khi_sac_tiet_khi": {
            "an_duong_bright_pct": 74,
            "solar_term": "Tiểu Hàn",
            "rppg_calm_pct": 46,
        },
        "tay_am_3d": {
            "hand_mode": "vuông vức",
            "finger_ratio_band": "cân bằng",
            "voice_tone_band": "ấm đều",
        },
        "menh_tuong_anchor": "Lấy nếp ngủ đều làm gốc giữ sáng nét ban đầu",
        "duong_than_focus": "Bồi trụ Tàng Thần qua giấc ngủ sâu",
    }
    monkeypatch.setenv("YI_TRANG_HOI_TU_API_ENABLED", "1")
    app = FastAPI()
    app.include_router(trang_hoi_tu_router)
    client = TestClient(app)

    r_bad = client.post(
        "/api/cross-paradigm/trang-hoi-tu",
        json={
            "birth_datetime_local": "1990-05-15T08:30:00",
            "gender": "nam",
            "as_of_datetime_local": "2027-02-10T09:00:00",
            "nhan_tuong_6d": {"nhan_than_4d": {"dinh_quang_pct": True}},
        },
    )
    assert r_bad.status_code == 422

    r_ok = client.post(
        "/api/cross-paradigm/trang-hoi-tu",
        json={
            "birth_datetime_local": "1990-05-15T08:30:00",
            "gender": "nam",
            "birth_province": "Hà Nội",
            "as_of_datetime_local": "2027-02-10T09:00:00",
            "nhan_tuong_6d": sample_6d,
        },
    )
    assert r_ok.status_code == 200
    body = r_ok.json()
    assert body["overview"]["nhan_tuong_status"] == "included"
    assert body["overview"]["nhan_tuong_note_vi"] is None
    assert body["paradigm_ok"] is True, body["paradigm_flags"]
    s6 = body["overview"]["nhan_tuong_6d_synthesis"]
    assert s6["schema"] == "nhan-tuong-6d-v1"
    assert s6["zero_media"] is True and s6["zero_llm"] is True
    assert s6["dimensions_count"] == 6
    assert s6["confidence_cap_pct"] == 65
    assert s6["lowest_pillar_key"] == "tang_than"
    assert [d["id"] for d in s6["dimensions"]] == [
        "cot_cach_3d",
        "nhan_than_4d",
        "khi_sac_tiet_khi",
        "tay_am_3d",
        "menh_tuong_anchor",
        "duong_than_focus",
    ]
    nt4_dim = s6["dimensions"][1]
    assert {p["key"]: p["pct"] for p in nt4_dim["pillars"]} == {
        "dinh_quang": 65.0,
        "tang_than": 44.0,
        "thanh_minh": 58.0,
        "hoa_khi": 63.0,
    }
    ks_dim = s6["dimensions"][2]
    assert "65%" in ks_dim["reading_vi"]
    assert "tắt đo nhịp quang học" in ks_dim["reading_vi"].lower()
    assert "46%" not in ks_dim["reading_vi"]

    blob = json.dumps(s6, ensure_ascii=False)
    for bad in ("1990-05-15", "08:30", "hà nội", "base64", "landmark", "embedding", "tiểu nhân", "đoán vận", "phán bệnh", "máy chủ", "adr-"):
        assert bad not in blob.lower(), f"Rò chuỗi cấm {bad!r} trong {blob}"

    # 4. Đảm bảo bypass precomputed cache khi có nhan_tuong_6d & ghép đủ Tử Vi × Bát Tự × Thần Số
    from zoneinfo import ZoneInfo
    from api.trang_hoi_tu_routes import TrangHoiTuRequest, _try_read_precomputed_cache

    req_with_6d = TrangHoiTuRequest(
        birth_datetime_local="1990-05-15T08:30:00",
        gender="nam",
        person_key="self",
        nhan_tuong_6d=sample_6d,
    )
    assert _try_read_precomputed_cache(
        uid="1",
        req=req_with_6d,
        gender_norm="nam",
        tz_info=ZoneInfo("Asia/Ho_Chi_Minh"),
    ) is None
    assert body["from_precomputed_cache"] is False
    assert "Tử Vi" in s6["tong_hop_6d_vi"]
    assert "Bát Tự" in s6["tong_hop_6d_vi"]
    assert "Thần Số" in s6["tong_hop_6d_vi"]


def test_decisions_0069_fail_closed_when_nhan_than_4d_missing():
    from engine.cross_paradigm.nhan_tuong_6d import (
        NhanTuong6dPayload,
        build_nhan_tuong_6d_synthesis,
    )

    # 1. Thiếu, null, hoặc multi_frame_dynamic rỗng 0 trụ % -> kẹp sáng <= 65% và bỏ rppg_calm_pct
    for raw in (
        {"khi_sac_tiet_khi": {"an_duong_bright_pct": 90, "rppg_calm_pct": 80}},
        {"nhan_than_4d": None, "khi_sac_tiet_khi": {"an_duong_bright_pct": 90, "rppg_calm_pct": 80}},
        {
            "nhan_than_4d": {"input_mode": "multi_frame_dynamic"},
            "khi_sac_tiet_khi": {"an_duong_bright_pct": 90, "rppg_calm_pct": 80},
        },
    ):
        model = NhanTuong6dPayload.model_validate(raw)
        assert model.khi_sac_tiet_khi.an_duong_bright_pct == 65.0
        assert model.khi_sac_tiet_khi.rppg_calm_pct is None

        syn = build_nhan_tuong_6d_synthesis(raw)
        ks_dim = next(d for d in syn["dimensions"] if d["id"] == "khi_sac_tiet_khi")
        assert ks_dim["badge_vi"] == "Phi y tế · Khóa trần 65%"
        assert "65%" in ks_dim["reading_vi"]
        assert "90%" not in ks_dim["reading_vi"]
        assert "80%" not in ks_dim["reading_vi"]
        assert "khi chưa xác nhận đa khung động" in ks_dim["reading_vi"].lower()
        assert "trên ảnh tĩnh một khung" not in ks_dim["reading_vi"].lower()

    # 2. Chỉ có solar_term (không có an_duong_bright_pct lẫn rppg_calm_pct) -> không ghi thừa khóa trần 65%
    solar_only_syn = build_nhan_tuong_6d_synthesis({"khi_sac_tiet_khi": {"solar_term": "Tiểu Hàn"}})
    ks_solar = next(d for d in solar_only_syn["dimensions"] if d["id"] == "khi_sac_tiet_khi")
    assert ks_solar["badge_vi"] == "Phi y tế"
    assert "65%" not in ks_solar["reading_vi"]
    assert "khi chưa xác nhận đa khung động" in ks_solar["reading_vi"].lower()

    assert build_nhan_tuong_6d_synthesis({"khi_sac_tiet_khi": {"rppg_calm_pct": 80}}) is None

    rppg_with_cot = build_nhan_tuong_6d_synthesis({
        "cot_cach_3d": "Tam Đình cân đối",
        "khi_sac_tiet_khi": {"rppg_calm_pct": 80},
    })
    ks_rppg_only = next(d for d in rppg_with_cot["dimensions"] if d["id"] == "khi_sac_tiet_khi")
    assert ks_rppg_only["has_signal"] is False
    assert "khi chưa xác nhận đa khung động" in ks_rppg_only["reading_vi"].lower()
    assert "trên ảnh tĩnh một khung" not in ks_rppg_only["reading_vi"].lower()

    # 3. Xác nhận rõ multi_frame_dynamic kèm trụ % -> giữ nguyên an_duong_bright_pct=90 và rppg_calm_pct=80
    dyn_raw = {
        "nhan_than_4d": {"input_mode": "multi_frame_dynamic", "dinh_quang_pct": 82},
        "khi_sac_tiet_khi": {"an_duong_bright_pct": 90, "rppg_calm_pct": 80},
    }
    dyn_model = NhanTuong6dPayload.model_validate(dyn_raw)
    assert dyn_model.khi_sac_tiet_khi.an_duong_bright_pct == 90.0
    assert dyn_model.khi_sac_tiet_khi.rppg_calm_pct == 80.0

    dyn_syn = build_nhan_tuong_6d_synthesis(dyn_raw)
    dyn_ks = next(d for d in dyn_syn["dimensions"] if d["id"] == "khi_sac_tiet_khi")
    assert dyn_ks["badge_vi"] == "Phi y tế"
    assert "90%" in dyn_ks["reading_vi"]
    assert "80%" in dyn_ks["reading_vi"]

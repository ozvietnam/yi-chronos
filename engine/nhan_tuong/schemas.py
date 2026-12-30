# -*- coding: utf-8 -*-
"""Lược đồ dữ liệu chuẩn (Pydantic) cho Viện Nhân Tướng Thực Chứng (4 kênh + Zero-Storage)."""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

FingerprintPattern = Literal["arch", "loop", "whorl", "unknown", "chua_du_chat_luong"]
HandType = Literal["elementary", "square", "spatulate", "philosophic", "conic", "psychic", "mixed", "chua_ro"]
LineQuality = Literal["dai_ro", "trung_binh", "ngan", "dut_quang", "phan_nhanh", "chua_ro"]
FingerKey = Literal["L1", "L2", "L3", "L4", "L5", "R1", "R2", "R3", "R4", "R5"]


class FaceInput(BaseModel):
    mode: Literal["svg", "client_geometry", "image_ram"] = "svg"
    camera_distance_cm: float | None = Field(None, ge=5, le=500)
    fov_deg: float | None = Field(None, ge=15, le=140)
    face_box_height_ratio: float | None = Field(None, ge=0.05, le=1.0)
    # Tỷ lệ Tam Đình do người dùng chọn qua SVG hoặc trình duyệt tính cục bộ (không ảnh)
    thuong_dinh_ratio: float | None = Field(None, ge=0.1, le=0.7)
    trung_dinh_ratio: float | None = Field(None, ge=0.1, le=0.7)
    ha_dinh_ratio: float | None = Field(None, ge=0.1, le=0.7)
    symmetry_score: float | None = Field(None, ge=0.0, le=1.0)
    # Ngũ quan chọn tay (mô tả trung tính, không nhãn đẹp/xấu; tối đa 32 khóa)
    ngu_quan_notes: dict[str, str] = Field(default_factory=dict, max_length=32)
    # Biểu cảm FACS (AU1, AU4, AU6, AU12, AU15, AU20)
    facs_aus: list[str] = Field(default_factory=list, max_length=20)
    # Chất lượng hiện trường t_now
    anh_sang_kem: bool = False
    thieu_ngu: bool = False
    tu_the_vung: bool = True


class PalmInput(BaseModel):
    mode: Literal["svg", "client_geometry", "image_ram"] = "svg"
    hand_side: Literal["right", "left", "both"] = "right"
    hand_type: HandType = "chua_ro"
    digit_2d_length: float | None = Field(None, gt=0, le=300)
    digit_4d_length: float | None = Field(None, gt=0, le=300)
    self_measured_2d4d: bool = True
    tam_dao: LineQuality = "chua_ro"
    tri_dao: LineQuality = "chua_ro"
    sinh_dao: LineQuality = "chua_ro"
    lo_au_chi_tay: bool = False


class FingerprintInput(BaseModel):
    mode: Literal["svg", "image_ram"] = "svg"
    fingers: dict[FingerKey, FingerprintPattern] = Field(default_factory=dict)
    doi_suy_dien_van_menh: bool = False


class DemeanorInput(BaseModel):
    thanh_am: Literal["trong_vang", "tram_am", "nhanh_gap", "nho_nhe", "khan_tam_thoi", "chua_ro"] = "chua_ro"
    am_du_am: Literal["thu_gon_deu", "hut_hoi", "chua_ro"] = "chua_ro"
    tinh_thai: Literal["nhuoc_chan_thanh", "cuong_boc_truc", "so_lan_tu_nhien", "chu_toan_vung", "thoi_thai_cang", "chua_ro"] = "chua_ro"
    than_mat: Literal["dinh_tinh_sang", "binh_thuong", "met_moi_tam", "chua_ro"] = "chua_ro"
    tu_the: Literal["ngay_ngan_tu_nhien", "khom_met", "cang_cung", "chua_ro"] = "chua_ro"
    gio_ngu_dem_qua: float | None = Field(None, ge=0, le=24)
    muc_cang_thang_1_5: int | None = Field(None, ge=1, le=5)
    van_dong_tuan_nay: Literal["deu", "it", "chua_ro"] = "chua_ro"
    chi_la_thoi_thai: bool = False
    co_ky_luat_chu_mat: bool = False
    hanh_vi_nhat_quan: bool = False
    xet_hanh_vi_thuc: bool = True
    xet_nang_luc_thuc: bool = True


class T0ProfileRef(BaseModel):
    """Tóm tắt không định danh từ hồ sơ Tử Vi / Bát Tự (tùy chọn đối chiếu t_0 ↔ t_now)."""
    source_school: Literal["bat_tu", "tu_vi", "both"] = "bat_tu"
    nhat_chu_hanh: Literal["mộc", "hỏa", "thổ", "kim", "thủy"] | None = None
    vuong_nhuoc: Literal["vượng", "trung_hòa", "nhược"] | None = None
    menh_chinh_tinh: list[str] = Field(default_factory=list, max_length=4)
    van_hien_tai_ghi_chu: str | None = Field(None, max_length=240)
    self_party_pct: float | None = Field(None, ge=0, le=100)


class NhanTuongRequest(BaseModel):
    face: FaceInput = Field(default_factory=FaceInput)
    palm: PalmInput = Field(default_factory=PalmInput)
    fingerprint: FingerprintInput = Field(default_factory=FingerprintInput)
    demeanor: DemeanorInput = Field(default_factory=DemeanorInput)
    t0_profile: T0ProfileRef | None = None
    muc_tieu_tu_quan_sat: str | None = Field(None, max_length=300)


class ZeroStorageReceipt(BaseModel):
    bytes_received: int = 0
    bytes_zeroized: bool = True
    mime_detected: str = "none"
    storage_persisted: bool = False
    biometric_vector_persisted: bool = False
    ephemeral_mode: str = "NO_IMAGE_SENT_CLIENT_ONLY"
    channels_processed_in_ram: list[str] = Field(default_factory=list)


class NhanTuongReport(BaseModel):
    schema_version: str = "1.0.0"
    hierarchy_order: str = "Hình < Khí < Thần < Tâm"
    channels: dict[str, Any]
    cross_ref_t0_tnow: dict[str, Any]
    strata12_cards_matched: list[dict[str, Any]]
    zero_storage_receipt: ZeroStorageReceipt
    ethics_and_limits: list[str]
    practice_suggestions_vi: list[str]
    portrait_synthesis: dict[str, Any] = Field(default_factory=dict)

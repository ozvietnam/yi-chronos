# -*- coding: utf-8 -*-
"""Dịch vụ hợp nhất 4 kênh Nhân Tướng Thực Chứng (RAM tạm, 0 ghi đĩa/DB, 0 PII)."""
from __future__ import annotations

from typing import Any

from engine.nhan_tuong.cross_ref import (
    ETHICS_AND_LIMITS,
    build_cross_ref_t0_tnow,
    build_portrait_synthesis,
    build_practice_suggestions,
    evaluate_strata12_cards,
)
from engine.nhan_tuong.demeanor_channel import analyze_demeanor
from engine.nhan_tuong.face_channel import analyze_face
from engine.nhan_tuong.fingerprint_channel import analyze_fingerprint
from engine.nhan_tuong.palm_channel import analyze_palm
from engine.nhan_tuong.privacy import empty_zero_storage_receipt, ephemeral_image_buffer
from engine.nhan_tuong.schemas import NhanTuongReport, NhanTuongRequest, ZeroStorageReceipt


def phan_tich_nhan_tuong(
    req: NhanTuongRequest,
    *,
    face_image_bytes: bytes | None = None,
    palm_image_bytes: bytes | None = None,
    fingerprint_image_bytes: bytes | None = None,
) -> NhanTuongReport:
    """Chạy đầy đủ 4 kênh Nhân Tướng (a/b/c/d) và xóa sạch mọi byte ảnh trước khi trả kết quả."""
    receipt_data = empty_zero_storage_receipt()
    total_bytes = 0
    zeroized_all = True
    processed_channels: list[str] = []
    mimes: list[str] = []

    demeanor_res = analyze_demeanor(req.demeanor)
    dm_flags = demeanor_res["derived_flags"]

    if face_image_bytes is not None:
        with ephemeral_image_buffer(face_image_bytes) as (img, rc):
            face_res = analyze_face(
                req.face,
                image=img,
                demeanor_thieu_ngu=bool(dm_flags["thieu_ngu"]),
                demeanor_tu_the=req.demeanor.tu_the,
            )
            total_bytes += rc["bytes_received"]
            mimes.append(f"face:{rc['mime_detected']}")
            processed_channels.append("face")
        zeroized_all = zeroized_all and rc["bytes_zeroized"]
    else:
        face_res = analyze_face(
            req.face,
            image=None,
            demeanor_thieu_ngu=bool(dm_flags["thieu_ngu"]),
            demeanor_tu_the=req.demeanor.tu_the,
        )

    if palm_image_bytes is not None:
        with ephemeral_image_buffer(palm_image_bytes) as (img, rc):
            palm_res = analyze_palm(req.palm, image=img)
            total_bytes += rc["bytes_received"]
            mimes.append(f"palm:{rc['mime_detected']}")
            processed_channels.append("palm")
        zeroized_all = zeroized_all and rc["bytes_zeroized"]
    else:
        palm_res = analyze_palm(req.palm, image=None)

    if fingerprint_image_bytes is not None:
        with ephemeral_image_buffer(fingerprint_image_bytes) as (img, rc):
            fp_res = analyze_fingerprint(req.fingerprint, image=img)
            total_bytes += rc["bytes_received"]
            mimes.append(f"fingerprint:{rc['mime_detected']}")
            processed_channels.append("fingerprint")
        zeroized_all = zeroized_all and rc["bytes_zeroized"]
    else:
        fp_res = analyze_fingerprint(req.fingerprint, image=None)

    if processed_channels:
        receipt_data = {
            "bytes_received": total_bytes,
            "bytes_zeroized": zeroized_all,
            "mime_detected": ",".join(mimes),
            "storage_persisted": False,
            "biometric_vector_persisted": False,
            "ephemeral_mode": "RAM_ONLY_DISCARDED",
            "channels_processed_in_ram": processed_channels,
        }

    ma_facts = face_res.pop("multi_angle_ast_facts", None)
    ast_facts: dict[str, Any] = {
        "anh_sang_kem": bool(face_res["anh_sang_kem"]),
        "thieu_ngu": bool(face_res["thieu_ngu"] or dm_flags["thieu_ngu"]),
        "tu_the_vung": bool(face_res["tu_the_vung"] and dm_flags["tu_the_vung"]),
        "than_khi_on_dinh": bool(dm_flags["than_khi_on_dinh"]),
        "khan_tieng_tam_thoi": bool(dm_flags["khan_tieng_tam_thoi"]),
        "chi_la_thoi_thai": bool(dm_flags["chi_la_thoi_thai"]),
        "co_ky_luat_chu_mat": bool(dm_flags["co_ky_luat_chu_mat"]),
        "hanh_vi_nhat_quan": bool(dm_flags["hanh_vi_nhat_quan"]),
        "xet_hanh_vi_thuc": bool(dm_flags["xet_hanh_vi_thuc"]),
        "xet_nang_luc_thuc": bool(dm_flags["xet_nang_luc_thuc"]),
        "lo_au_chi_tay": bool(palm_res["lo_au_chi_tay"]),
        "doi_suy_dien_van_menh": bool(fp_res["doi_suy_dien_van_menh"]),
    }
    if ma_facts:
        ast_facts.update(ma_facts)

    matched_cards = evaluate_strata12_cards(ast_facts)
    cross_ref = build_cross_ref_t0_tnow(req.t0_profile, demeanor_res, face_res)
    tips = build_practice_suggestions(face_res, palm_res, fp_res, demeanor_res)
    synthesis = build_portrait_synthesis(face_res, palm_res, fp_res, demeanor_res, matched_cards)

    return NhanTuongReport(
        channels={
            "face": face_res,
            "palm": palm_res,
            "fingerprint": fp_res,
            "demeanor": demeanor_res,
        },
        cross_ref_t0_tnow=cross_ref,
        strata12_cards_matched=matched_cards,
        zero_storage_receipt=ZeroStorageReceipt(**receipt_data),
        ethics_and_limits=list(ETHICS_AND_LIMITS),
        practice_suggestions_vi=tips,
        portrait_synthesis=synthesis,
    )

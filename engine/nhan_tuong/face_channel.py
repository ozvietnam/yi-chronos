# -*- coding: utf-8 -*-
"""Kênh (a): Khuôn mặt & Khí sắc (Tam Đình, Ngũ Quan, đối xứng, cảnh báo selfie Ward 2018, FACS).

Hoàn toàn dùng `numpy` + `PIL` trong RAM tạm (0 phụ thuộc ngoài `requirements.lock`, 0 lưu PII).
"""
from __future__ import annotations

from typing import Any

import numpy as np
from PIL import Image

from engine.nhan_tuong.schemas import FaceInput

FACS_CATALOG: dict[str, dict[str, str]] = {
    "AU1": {"ten": "Nâng đầu lông mày", "mo_ta": "Thường gặp khi băn khoăn, chú ý hoặc trăn trở tại t_now."},
    "AU4": {"ten": "Cau mày / hạ mày", "mo_ta": "Dấu hiệu tập trung cao, căng mắt hoặc suy tư nhất thời."},
    "AU6": {"ten": "Nâng gò má (cười quanh mắt)", "mo_ta": "Vận động cơ vòng mắt thường đi kèm biểu cảm ấm áp, thư giãn."},
    "AU12": {"ten": "Kéo khóe miệng (cười)", "mo_ta": "Cử động khóe môi biểu đạt thiện chí hoặc giao tiếp xã hội."},
    "AU15": {"ten": "Hạ khóe miệng", "mo_ta": "Biểu hiện lắng xuống, mệt mỏi hoặc nghiêm nghị thoáng qua."},
    "AU20": {"ten": "Căng ngang môi", "mo_ta": "Có thể liên hệ sự hồi hộp hoặc áp lực giao tiếp ngắn hạn."},
}


def _check_selfie_distortion(
    camera_distance_cm: float | None,
    fov_deg: float | None,
    face_box_height_ratio: float | None,
) -> dict[str, Any]:
    """Cảnh báo méo phối cảnh góc gần (Ward, Ward, Fried & Paskhover, 2018, JAMA Facial Plast. Surg.)."""
    reasons: list[str] = []
    if camera_distance_cm is not None and camera_distance_cm <= 50:
        reasons.append(f"Cự ly chụp ước tính {camera_distance_cm:.0f} cm (gần kiểu selfie ~30 cm).")
    if fov_deg is not None and fov_deg >= 68:
        reasons.append(f"Góc ống kính rộng ({fov_deg:.0f}°), dễ phóng đại phần mũi/giữa mặt.")
    if camera_distance_cm is None and face_box_height_ratio is not None and face_box_height_ratio >= 0.62:
        reasons.append("Khuôn mặt chiếm >= 62% chiều cao khung hình, gợi ý máy đặt quá gần.")

    triggered = bool(reasons)
    return {
        "detected": triggered,
        "reasons": reasons,
        "estimated_nasal_breadth_inflation_pct": 30.0 if (camera_distance_cm is not None and camera_distance_cm <= 35) else (18.0 if triggered else 0.0),
        "reference": "Ward, Ward, Fried & Paskhover (2018), JAMA Facial Plastic Surgery: chụp 30 cm làm mũi cảm nhận rộng hơn ~29–30% so với chuẩn 1,5 m.",
        "action_vi": (
            "Đang bật cảnh báo méo góc selfie: hệ thống KHÔNG dùng tỷ lệ mũi/khuôn mặt tĩnh để nhận xét; "
            "khuyến nghị đứng cách máy ~1,5 m ngang tầm mắt hoặc dùng chế độ chọn SVG."
            if triggered
            else "Chưa phát hiện dấu hiệu méo góc chụp cận (khuyến nghị giữ cự ly chuẩn ~1,5 m)."
        ),
    }


def _extract_image_metrics(img: Image.Image) -> dict[str, Any]:
    arr = np.asarray(img, dtype=np.float32)
    h, w, _ = arr.shape
    r = g = b = y = cb = cr = roi_y = roi_cb = roi_cr = gy = None
    try:
        # Chuyển đổi luminance và sắc độ YCbCr chuẩn BT.601
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
        y = 0.299 * r + 0.587 * g + 0.114 * b
        cb = 128.0 - 0.168736 * r - 0.331264 * g + 0.5 * b
        cr = 128.0 + 0.5 * r - 0.418688 * g - 0.081312 * b

        # Vùng ROI trung tâm khuôn mặt (khớp khung căn trong UI)
        y0, y1 = int(h * 0.12), int(h * 0.88)
        x0, x1 = int(w * 0.20), int(w * 0.80)
        roi_y = y[y0:y1, x0:x1]
        roi_cb = cb[y0:y1, x0:x1]
        roi_cr = cr[y0:y1, x0:x1]

        mean_lum = float(np.mean(roi_y))
        p5, p95 = np.percentile(roi_y, [5, 95])
        dyn_range = float(p95 - p5)

        # Kiểm tra ngược sáng: rìa ảnh sáng hơn vùng giữa rõ rệt
        border_mask = np.ones((h, w), dtype=bool)
        border_mask[y0:y1, x0:x1] = False
        border_lum = float(np.mean(y[border_mask])) if np.any(border_mask) else mean_lum
        backlight_delta = border_lum - mean_lum

        # Kiểm tra ám màu ánh sáng phòng
        mean_cb = float(np.mean(roi_cb))
        mean_cr = float(np.mean(roi_cr))
        lighting_issues: list[str] = []
        if mean_lum < 58:
            lighting_issues.append("Ánh sáng vùng mặt quá tối.")
        if mean_lum > 225:
            lighting_issues.append("Ảnh bị lóa/cháy sáng vùng mặt.")
        if backlight_delta > 55:
            lighting_issues.append("Ngược sáng (nền sáng hơn mặt đáng kể).")
        if dyn_range < 35:
            lighting_issues.append("Độ tương phản quá phẳng, khó tách đường nét.")
        if abs(mean_cb - 120.0) > 28 or abs(mean_cr - 140.0) > 30:
            lighting_issues.append("Nghiêng ám màu đèn môi trường, làm lệch sắc thái da.")

        # Độ đối xứng hai nửa vùng mặt (có lưu ý chịu ảnh hưởng nghiêng đầu & đèn lệch)
        rh, rw = roi_y.shape
        half = rw // 2
        if half >= 8:
            left = roi_y[:, :half]
            right_flipped = np.fliplr(roi_y[:, rw - half : rw])
            symmetry = float(1.0 - np.mean(np.abs(left - right_flipped)) / 255.0)
            lr_light_diff = float(abs(np.mean(left) - np.mean(right_flipped)))
            if lr_light_diff > 28:
                lighting_issues.append("Ánh sáng hai bên mặt chênh lệch mạnh (ảnh hưởng độ đối xứng pixel).")
        else:
            symmetry = None

        # Ước lượng năng lượng cạnh theo dải Tam Đình (ước lượng khung chuẩn khi không có landmark)
        gy = np.abs(np.diff(roi_y, axis=0, prepend=roi_y[:1, :]))
        t1 = int(rh / 3)
        t2 = int(2 * rh / 3)
        e_top = float(np.mean(gy[:t1, :])) + 1e-6
        e_mid = float(np.mean(gy[t1:t2, :])) + 1e-6
        e_bot = float(np.mean(gy[t2:, :])) + 1e-6
        e_sum = e_top + e_mid + e_bot
        tam_dinh_proxy = {
            "thuong_dinh": round(e_top / e_sum, 3),
            "trung_dinh": round(e_mid / e_sum, 3),
            "ha_dinh": round(e_bot / e_sum, 3),
            "provenance": "uoc_luong_khung_chuan_khong_landmark",
        }

        # Đánh giá khí sắc quang học mô tả (KHÔNG suy đoán bệnh hay vận hạn)
        chroma_std = float(0.5 * (np.std(roi_cb) + np.std(roi_cr)))
        if lighting_issues:
            khi_sac_note = "Chất lượng ánh sáng chưa đạt để đọc khí sắc quang học; tạm hoãn nhận xét màu sắc t_now (Băng Giám ch.7)."
        elif chroma_std < 18:
            khi_sac_note = "Tông sắc vùng mặt khá đồng đều trong khung hình hiện tại (chỉ phản ánh quang học t_now)."
        else:
            khi_sac_note = "Sắc độ vùng mặt có chênh sáng–ấm giữa các mảng (dễ chịu tác động của giấc ngủ, nhiệt độ phòng, mỹ phẩm)."

        return {
            "provenance": "ram_numpy_pillow_ephemeral",
            "frame_size_working": [w, h],
            "mean_luminance": round(mean_lum, 1),
            "dynamic_range": round(dyn_range, 1),
            "backlight_delta": round(backlight_delta, 1),
            "lighting_quality_ok": len(lighting_issues) == 0,
            "lighting_issues": lighting_issues,
            "symmetry_pixel_index": round(symmetry, 3) if symmetry is not None else None,
            "tam_dinh_proxy": tam_dinh_proxy,
            "khi_sac_ycbcr_chroma_std": round(chroma_std, 2),
            "khi_sac_note_vi": khi_sac_note,
        }
    finally:
        for buf in (arr, y, cb, cr, gy):
            if buf is not None:
                buf.fill(0.0)


def analyze_face(face_in: FaceInput, image: Image.Image | None = None) -> dict[str, Any]:
    """Phân tích kênh (a) Khuôn mặt & Khí sắc theo chuẩn Hình < Khí < Thần < Tâm."""
    selfie = _check_selfie_distortion(
        face_in.camera_distance_cm,
        face_in.fov_deg,
        face_in.face_box_height_ratio,
    )

    img_metrics = _extract_image_metrics(image) if image is not None else None
    anh_sang_kem = bool(face_in.anh_sang_kem or (img_metrics is not None and not img_metrics["lighting_quality_ok"]))

    # Tam Đình từ dữ liệu người chọn / trình duyệt (ưu tiên khi không bị méo selfie)
    tam_dinh: dict[str, Any] = {"source": "chua_nhap"}
    ratios = (face_in.thuong_dinh_ratio, face_in.trung_dinh_ratio, face_in.ha_dinh_ratio)
    if all(v is not None for v in ratios):
        s = sum(v for v in ratios if v is not None)
        if s > 0:
            norm = [round((v or 0.0) / s, 3) for v in ratios]
            dev = max(abs(x - 1 / 3) for x in norm)
            tam_dinh = {
                "source": face_in.mode,
                "thuong_dinh": norm[0],
                "trung_dinh": norm[1],
                "ha_dinh": norm[2],
                "balance_note_vi": (
                    "Tạm không diễn giải tỷ lệ Tam Đình do cảnh báo méo góc selfie."
                    if selfie["detected"]
                    else (
                        "Ba phần Tam Đình khá cân đối quanh mức 1/3–1/3–1/3 (mô tả hình học, không định đoạt sang hèn)."
                        if dev <= 0.06
                        else "Có độ chênh tự nhiên giữa ba phần Tam Đình — Tuân Tử nhắc hình thể khác biệt không quyết định cát hung."
                    )
                ),
            }
    elif img_metrics is not None:
        if selfie["detected"]:
            tam_dinh = {
                "source": "image_ram_proxy_blocked_selfie",
                "balance_note_vi": "Tạm không diễn giải tỷ lệ Tam Đình do cảnh báo méo góc selfie (Ward et al., 2018).",
            }
        else:
            tam_dinh = {"source": "image_ram_proxy", **img_metrics["tam_dinh_proxy"]}

    # FACS Action Units (mô tả cơ mặt t_now, không đọc tâm hay nói dối)
    aus_valid = []
    for raw in face_in.facs_aus:
        key = raw.strip().upper()
        if key in FACS_CATALOG and key not in {x["au"] for x in aus_valid}:
            aus_valid.append({"au": key, **FACS_CATALOG[key]})

    symmetry_val = face_in.symmetry_score
    if symmetry_val is None and img_metrics is not None:
        symmetry_val = img_metrics["symmetry_pixel_index"]

    return {
        "channel": "face_and_khi_sac",
        "adapter": "numpy-pillow-face-v1" if image is not None else f"mode-{face_in.mode}",
        "tam_dinh": tam_dinh,
        "ngu_quan_notes": face_in.ngu_quan_notes,
        "symmetry_index": symmetry_val,
        "selfie_distortion_warning": selfie,
        "anh_sang_kem": anh_sang_kem,
        "thieu_ngu": face_in.thieu_ngu,
        "tu_the_vung": face_in.tu_the_vung,
        "image_metrics": img_metrics,
        "facs_observation": {
            "action_units": aus_valid,
            "note_vi": (
                "FACS (Ekman & Friesen, 1978) chỉ mô tả chuyển động cơ mặt tại t_now. "
                "Tâm Tướng Thiên cũng nhắc rõ '喜怒不形于色... 奸亦有之' nên không suy diễn đạo đức hay phát hiện dối trá từ biểu cảm tĩnh."
            ),
        },
        "source_refs": [
            "Băng Giám ch.1 (Thần Cốt) & ch.7 (Khí Sắc) — zh.wikisource.org rev=2604930",
            "Tâm Tướng Thiên — zh.wikisource.org rev=207991",
            "Tuân Tử Phi Tướng Thiên — zh.wikisource.org rev=382201",
            "Ward et al. (2018), JAMA Facial Plastic Surgery",
            "Ekman & Friesen (1978), FACS",
        ],
    }

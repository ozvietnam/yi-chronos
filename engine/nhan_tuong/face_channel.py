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
    "AU1": {"ten": "Nâng đầu lông mày", "mo_ta": "Thường gặp khi băn khoăn, chú ý hoặc trăn trở hiện tại."},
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
    skin_mask = border_mask = ys = xs = row_dark = row_edge = profile = None
    try:
        # Chuyển đổi luminance và sắc độ YCbCr chuẩn BT.601
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
        y = 0.299 * r + 0.587 * g + 0.114 * b
        cb = 128.0 - 0.168736 * r - 0.331264 * g + 0.5 * b
        cr = 128.0 + 0.5 * r - 0.418688 * g - 0.081312 * b

        # Tự định vị hộp vùng da mặt theo sắc độ YCbCr (lọc nhiễu biên bằng phân vị 5%–95%)
        skin_mask = (y >= 40.0) & (cb >= 77.0) & (cb <= 132.0) & (cr >= 130.0) & (cr <= 178.0)
        skin_coverage = float(np.mean(skin_mask))
        skin_detected = skin_coverage >= 0.06
        if skin_detected:
            ys, xs = np.nonzero(skin_mask)
            y0 = max(0, int(np.percentile(ys, 5)))
            y1 = min(h, max(y0 + 16, int(np.percentile(ys, 95))))
            x0 = max(0, int(np.percentile(xs, 5)))
            x1 = min(w, max(x0 + 16, int(np.percentile(xs, 95))))
            roi_mode = "image_ram_skin_roi"
        else:
            y0, y1 = int(h * 0.12), int(h * 0.88)
            x0, x1 = int(w * 0.20), int(w * 0.80)
            roi_mode = "image_ram_proxy"

        skin_box_height_ratio = round(float(y1 - y0) / max(float(h), 1.0), 3)
        skin_roi_box = {
            "x0": x0,
            "y0": y0,
            "x1": x1,
            "y1": y1,
            "width_ratio": round(float(x1 - x0) / max(float(w), 1.0), 3),
            "height_ratio": skin_box_height_ratio,
            "skin_coverage": round(skin_coverage, 3),
            "detected_by_skin_mask": skin_detected,
        }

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

        # Tìm 2 mốc giải phẫu ngang tự nhiên (dải mày–mắt và dải chân mũi–miệng) trên hộp mặt
        gy = np.abs(np.diff(roi_y, axis=0, prepend=roi_y[:1, :]))
        if rh >= 36:
            # Mày/mắt/miệng tối hơn da và có biên ngang mạnh hơn nền da phẳng
            row_dark = 255.0 - np.percentile(roi_y, 25, axis=1)
            row_edge = np.mean(gy, axis=1)
            profile = row_dark * 0.55 + row_edge * 1.4
            b0, b1 = int(rh * 0.20), max(int(rh * 0.20) + 1, int(rh * 0.45))
            n0, n1 = int(rh * 0.52), max(int(rh * 0.52) + 1, int(rh * 0.78))
            brow_idx = b0 + int(np.argmax(profile[b0:b1]))
            nose_idx = n0 + int(np.argmax(profile[n0:n1]))
            t_raw = max(1, brow_idx)
            m_raw = max(1, nose_idx - brow_idx)
            h_raw = max(1, rh - nose_idx)
            s_raw = float(t_raw + m_raw + h_raw)
            td_vals = [t_raw / s_raw, m_raw / s_raw, h_raw / s_raw]
            dev_td = max(abs(v - 1.0 / 3.0) for v in td_vals)
            tam_dinh_proxy = {
                "thuong_dinh": round(td_vals[0], 3),
                "trung_dinh": round(td_vals[1], 3),
                "ha_dinh": round(td_vals[2], 3),
                "provenance": roi_mode,
                "balance_note_vi": (
                    "Tỷ lệ ba phần khuôn mặt đo sơ bộ từ ảnh khá cân đối quanh mức 1/3–1/3–1/3."
                    if dev_td <= 0.08
                    else "Có độ chênh tự nhiên giữa ba phần khuôn mặt (đo sơ bộ từ vùng da mặt — nên kết hợp đối chiếu thần thái)."
                ),
            }
        else:
            tam_dinh_proxy = {
                "thuong_dinh": 0.333,
                "trung_dinh": 0.334,
                "ha_dinh": 0.333,
                "provenance": "uoc_luong_khung_chuan_khong_landmark",
                "balance_note_vi": "Ảnh mặt hơi nhỏ để tách dải mày và chân mũi tự động; dùng khung tham chiếu đều.",
            }

        # Đánh giá khí sắc quang học mô tả (KHÔNG suy đoán bệnh hay vận hạn)
        chroma_std = float(0.5 * (np.std(roi_cb) + np.std(roi_cr)))
        if lighting_issues:
            khi_sac_note = "Chất lượng ánh sáng chưa đạt để đọc sắc mặt quang học; tạm hoãn nhận xét màu da hôm nay."
        elif chroma_std < 18:
            khi_sac_note = "Tông sắc vùng mặt khá đồng đều trong khung hình hiện tại (chịu ảnh hưởng ánh sáng và nghỉ ngơi)."
        else:
            khi_sac_note = "Sắc độ vùng mặt có chênh sáng–ấm giữa các mảng (dễ thay đổi theo giấc ngủ, nhiệt độ phòng và ánh đèn)."

        return {
            "provenance": "ram_numpy_pillow_ephemeral",
            "frame_size_working": [w, h],
            "skin_roi_box": skin_roi_box,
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
        for buf in (arr, y, cb, cr, gy, row_dark, row_edge, profile):
            if buf is not None:
                buf.fill(0.0)
        for mask_buf in (skin_mask, border_mask):
            if mask_buf is not None:
                mask_buf.fill(False)
        for idx_buf in (ys, xs):
            if idx_buf is not None:
                idx_buf.fill(0)


_MULTI_ANGLE_SHARPNESS_MIN = 18.0


def analyze_multi_angle_with_facts(
    face_in: FaceInput,
    selfie: dict[str, Any],
    *,
    thieu_ngu_extra: bool = False,
    tu_the_demeanor: str = "chua_ro",
) -> tuple[dict[str, Any] | None, dict[str, bool]]:
    """Tính đồng thời tóm tắt Ngũ Nhạc 3D / Thần khí động và bộ cờ AST (không trùng lặp điều kiện)."""
    scan = face_in.multi_angle
    if scan is None:
        return None, {}

    skipped = list(dict.fromkeys(scan.skipped_angles))
    angles_completed = int(scan.angles_completed)
    has_front = ("front" not in skipped) and (
        angles_completed >= 1 or scan.brightness_avg is not None or scan.sharpness_avg is not None
    )
    has_left = ("left" not in skipped) and (scan.yaw_left is not None and scan.yaw_left <= -0.14)
    has_right = ("right" not in skipped) and (scan.yaw_right is not None and scan.yaw_right >= 0.14)
    has_up = ("up" not in skipped) and (scan.pitch_up is not None and scan.pitch_up >= 0.09)
    sym = scan.symmetry_score if scan.symmetry_score is not None else face_in.symmetry_score
    sym_pct = round(sym * 100.0, 1) if sym is not None else None
    sharp = scan.sharpness_avg
    bright = scan.brightness_avg

    brightness_ok = bright is not None and 70.0 <= bright <= 215.0
    anh_sang_da_goc_kem = bool(face_in.anh_sang_kem or (bright is not None and not brightness_ok))
    do_net_thap = bool(sharp is not None and sharp < _MULTI_ANGLE_SHARPNESS_MIN)
    sharp_ok = sharp is not None and sharp >= _MULTI_ANGLE_SHARPNESS_MIN
    effective_thieu_ngu = bool(face_in.thieu_ngu or thieu_ngu_extra)
    tu_the_da_goc_khong_vung = bool((not face_in.tu_the_vung) or tu_the_demeanor in ("khom_met", "cang_cung"))
    selfie_detected = bool(selfie["detected"])
    full_four_clean = bool(angles_completed >= 4 and not skipped and has_front and has_left and has_right and has_up)

    flags: dict[str, bool] = {
        "quet_da_goc": True,
        "ngu_nhac_du_5_goc": bool(angles_completed >= 3),
        "co_chinh_dien_da_khung": bool(has_front or ("front" in skipped and angles_completed >= 1)),
        "co_goc_chinh_dien": has_front,
        "co_goc_quay_trai": has_left,
        "co_goc_quay_phai": has_right,
        "co_du_lieu_hai_go_ma": bool(
            (has_left and has_right) or (angles_completed >= 2 and ("left" in skipped or "right" in skipped))
        ),
        "co_goc_ngang_len": has_up or ("up" in skipped and angles_completed >= 3),
        "bo_qua_goc_quay": bool(len(skipped) > 0),
        "bo_qua_goc_ngang": bool("up" in skipped or not has_up),
        "thieu_goc_quay": bool(angles_completed < 4 or len(skipped) > 0),
        "can_xung_da_goc_on_dinh": bool(angles_completed >= 2 and sym is not None),
        "chenh_lech_can_xung_cao": bool(sym is not None and sym < 0.62),
        "meo_goc_can_canh": selfie_detected,
        "anh_sang_da_goc_dat": bool(bright is not None or face_in.anh_sang_kem),
        "anh_sang_da_goc_kem": anh_sang_da_goc_kem,
        "do_net_da_khung_thap": do_net_thap,
        "do_net_anh_nhin_dat": bool(angles_completed >= 2 and sharp is not None),
        "chuyen_dong_tu_nhien_deu": bool(angles_completed >= 2),
        "chi_so_goc_on_dinh": bool(angles_completed >= 2),
        "than_khi_dong_on_dinh": bool(angles_completed >= 3),
        "tu_the_da_goc_khong_vung": tu_the_da_goc_khong_vung,
    }

    if selfie_detected:
        ngu_nhac_note = (
            "Đang bật cảnh báo méo góc cận cảnh nên tạm không kết luận độ nhô Trung Nhạc hay độ cân xứng hai bên gò má."
        )
    elif full_four_clean:
        sym_txt = f", cân xứng {sym_pct}%" if sym_pct is not None else ""
        ngu_nhac_note = (
            f"Đã thu đủ bốn góc quét Ngũ Nhạc (nhìn thẳng, quay trái, quay phải, ngẩng nhẹ{sym_txt}) "
            "theo mạch Ma Y Thần Tướng — vẫn xếp sau khí sắc, thần thái và tâm hành."
        )
    else:
        skip_txt = f" (bỏ qua {len(skipped)} góc)" if skipped else ""
        ngu_nhac_note = (
            f"Đã ghi nhận {angles_completed}/4 góc quét Ngũ Nhạc{skip_txt}; "
            "nên quét lại đủ bốn hướng trong ánh sáng đều nếu muốn đối chiếu trọn vẹn."
        )

    if effective_thieu_ngu:
        than_khi_note = (
            "Đêm qua ngủ chưa đủ nên ánh mắt và thần thái dễ trầm xuống tạm thời — ưu tiên nghỉ ngơi trước khi tự soi."
        )
    elif anh_sang_da_goc_kem:
        than_khi_note = (
            "Ánh sáng đa góc chưa ổn định (quá tối hoặc lóa sáng), tạm hoãn nhận xét thần thái và khí sắc theo Băng Giám."
        )
    elif full_four_clean and sharp_ok and (bright is not None) and not tu_the_da_goc_khong_vung:
        than_khi_note = (
            f"Chuyển động xoay đầu đều đặn (độ nét trung bình {sharp:.1f}), "
            "giữ đúng phép Nhất Động Nhất Tĩnh và sự liên tục tinh thần của Băng Giám."
        )
    else:
        than_khi_note = (
            "Độ nét đa khung hoặc nhịp giữ góc chưa thật ổn định — ngồi thẳng vai, thả lỏng cổ và xoay chậm theo vòng dẫn hướng."
        )

    summary = {
        "angles_completed": angles_completed,
        "skipped_angles": skipped,
        "symmetry_pct": sym_pct,
        "sharpness_avg": round(sharp, 1) if sharp is not None else None,
        "brightness_avg": round(bright, 1) if bright is not None else None,
        "lighting_ok": not anh_sang_da_goc_kem,
        "sharpness_ok": sharp_ok,
        "ngu_nhac_3d": {
            "trung_nhac_mui": (
                "Tạm hoãn đối chiếu Trung Nhạc do cảnh báo méo góc cận cảnh"
                if selfie_detected
                else (
                    "Đã khóa trục nhìn thẳng nối mũi và Ấn Đường"
                    if has_front
                    else "Chưa đủ khung nhìn thẳng"
                )
            ),
            "dong_tay_nhac_go_ma": (
                "Đã đối chiếu đủ góc quay trái và quay phải cho hai gò má"
                if (has_left and has_right)
                else "Cần đủ góc xoay trái và phải để nhìn rõ hai gò má"
            ),
            "nam_bac_nhac_tran_cam": (
                "Đã mở trục dọc trán và cằm qua góc ngẩng nhẹ"
                if has_up
                else "Chưa hoàn tất góc ngẩng nhẹ cho trục trán – cằm"
            ),
        },
        "ngu_nhac_summary_vi": ngu_nhac_note,
        "than_khi_dong_summary_vi": than_khi_note,
        "zero_bytes_retained": True,
    }
    return summary, flags


def compute_multi_angle_ast_facts(
    face_in: FaceInput,
    *,
    selfie_detected: bool = False,
    thieu_ngu_extra: bool = False,
    tu_the_demeanor: str = "chua_ro",
) -> dict[str, bool]:
    """Chuyển các đại lượng vô hướng từ vòng quét 4 góc thành cờ AST cho Ma Y & Băng Giám."""
    _, flags = analyze_multi_angle_with_facts(
        face_in,
        {"detected": selfie_detected},
        thieu_ngu_extra=thieu_ngu_extra,
        tu_the_demeanor=tu_the_demeanor,
    )
    return flags


def analyze_face(
    face_in: FaceInput,
    image: Image.Image | None = None,
    *,
    demeanor_thieu_ngu: bool = False,
    demeanor_tu_the: str = "chua_ro",
) -> dict[str, Any]:
    """Phân tích kênh (a) Khuôn mặt & Khí sắc theo chuẩn Hình < Khí < Thần < Tâm."""
    img_metrics = _extract_image_metrics(image) if image is not None else None
    effective_box_ratio = face_in.face_box_height_ratio
    if (
        face_in.camera_distance_cm is None
        and effective_box_ratio is None
        and img_metrics is not None
        and img_metrics["skin_roi_box"]["detected_by_skin_mask"]
        and img_metrics["skin_roi_box"]["skin_coverage"] >= 0.38
        and img_metrics["skin_roi_box"]["height_ratio"] >= 0.78
    ):
        effective_box_ratio = img_metrics["skin_roi_box"]["height_ratio"]

    selfie = _check_selfie_distortion(
        face_in.camera_distance_cm,
        face_in.fov_deg,
        effective_box_ratio,
    )

    ma_res, ma_flags = analyze_multi_angle_with_facts(
        face_in,
        selfie,
        thieu_ngu_extra=demeanor_thieu_ngu,
        tu_the_demeanor=demeanor_tu_the,
    )
    ma_lighting_bad = bool(ma_res is not None and not ma_res["lighting_ok"])
    anh_sang_kem = bool(
        face_in.anh_sang_kem
        or ma_lighting_bad
        or (img_metrics is not None and not img_metrics["lighting_quality_ok"])
    )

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
            proxy = dict(img_metrics["tam_dinh_proxy"])
            src_name = proxy.pop("provenance", "image_ram_proxy")
            tam_dinh = {"source": src_name, **proxy}

    # FACS Action Units (mô tả cơ mặt lúc hiện tại, không đọc tâm hay nói dối)
    aus_valid = []
    for raw in face_in.facs_aus:
        key = raw.strip().upper()
        if key in FACS_CATALOG and key not in {x["au"] for x in aus_valid}:
            aus_valid.append({"au": key, **FACS_CATALOG[key]})

    symmetry_val = face_in.symmetry_score
    if symmetry_val is None and face_in.multi_angle is not None:
        symmetry_val = face_in.multi_angle.symmetry_score
    if symmetry_val is None and img_metrics is not None:
        symmetry_val = img_metrics["symmetry_pixel_index"]

    return {
        "channel": "face_and_khi_sac",
        "adapter": "numpy-pillow-face-v2" if image is not None else f"mode-{face_in.mode}",
        "tam_dinh": tam_dinh,
        "ngu_quan_notes": face_in.ngu_quan_notes,
        "symmetry_index": symmetry_val,
        "selfie_distortion_warning": selfie,
        "anh_sang_kem": anh_sang_kem,
        "thieu_ngu": face_in.thieu_ngu,
        "tu_the_vung": face_in.tu_the_vung,
        "multi_angle": ma_res,
        "multi_angle_ast_facts": ma_flags,
        "image_metrics": img_metrics,
        "facs_observation": {
            "action_units": aus_valid,
            "note_vi": (
                "Biểu cảm cơ mặt (theo hệ thống mã hóa biểu cảm cơ mặt của Ekman & Friesen, 1978) chỉ phản ánh trạng thái tại thời điểm chụp. "
                "Tâm Tướng Thiên nhắc: 'Vui giận không lộ ra sắc mặt... người khéo che cũng có thể giữ vẻ điềm tĩnh', vì vậy không suy diễn đạo đức hay lòng người từ một tấm ảnh."
            ),
        },
        "source_refs": [
            "Băng Giám ch.1 (Thần Cốt) & ch.7 (Khí Sắc) — zh.wikisource.org rev=2604930",
            "Tâm Tướng Thiên — zh.wikisource.org rev=207991",
            "Tuân Tử Phi Tướng Thiên — zh.wikisource.org rev=382201",
            "Ward et al. (2018), JAMA Facial Plastic Surgery",
            "Ekman & Friesen (1978), hệ thống mã hóa biểu cảm cơ mặt",
        ],
    }

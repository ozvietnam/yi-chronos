# -*- coding: utf-8 -*-
"""Kênh (c): Dấu vân tay theo Francis Galton (1892, Gutenberg #36979).

- Phân loại 3 họ hình thái Arch (Vân cung) / Loop (Vân móc) / Whorl (Vân xoáy) từ ảnh cận cảnh
  trong RAM tạm bằng tensor cấu trúc Sobel + chỉ số Poincaré (góc ridge theo modulo pi!).
- Hoặc từ bảng chọn 10 ngón SVG không cần ảnh.
- Đối chiếu phân bố chuẩn Galton 1892 (N = 5.000 ngón): Arch 6,5% · Loop 67,5% · Whorl 26,0%.
- Không lưu ảnh hay vector vân tay; tuyệt đối không suy diễn tính cách/năng lực/vận mệnh.
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np
from PIL import Image

from engine.nhan_tuong.schemas import FingerprintInput

GALTON_BASELINE_PCT: dict[str, float] = {
    "arch": 6.5,
    "loop": 67.5,
    "whorl": 26.0,
}

PATTERN_LABELS_VI: dict[str, str] = {
    "arch": "Arch (Vân cung / Núi)",
    "loop": "Loop (Vân móc / Đẩu)",
    "whorl": "Whorl (Vân xoáy / Hoa tay)",
    "unknown": "Chưa rõ",
    "chua_du_chat_luong": "Ảnh chưa đủ chất lượng",
}


def _sobel_gradients(gray: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    p = np.pad(gray, ((1, 1), (1, 1)), mode="edge")
    gx = (
        -p[:-2, :-2] + p[:-2, 2:]
        - 2.0 * p[1:-1, :-2] + 2.0 * p[1:-1, 2:]
        - p[2:, :-2] + p[2:, 2:]
    )
    gy = (
        -p[:-2, :-2] - 2.0 * p[:-2, 1:-1] - p[:-2, 2:]
        + p[2:, :-2] + 2.0 * p[2:, 1:-1] + p[2:, 2:]
    )
    return gx, gy


def _block_orientation_and_coherence(
    gray: np.ndarray,
    block_size: int = 12,
) -> tuple[np.ndarray, np.ndarray]:
    """Tính trường hướng vân (rad trong [-pi/2, pi/2)) và độ đồng hướng (coherence 0..1)."""
    gx, gy = _sobel_gradients(gray)
    gxx = gyy = gxy = c2 = s2 = pad_c = pad_s = sm_c = sm_s = None
    try:
        gxx = gx * gx
        gyy = gy * gy
        gxy = gx * gy

        h, w = gray.shape
        bh = h // block_size
        bw = w // block_size
        ori = np.zeros((bh, bw), dtype=np.float64)
        coh = np.zeros((bh, bw), dtype=np.float64)

        for i in range(bh):
            y0, y1 = i * block_size, (i + 1) * block_size
            for j in range(bw):
                x0, x1 = j * block_size, (j + 1) * block_size
                jxx = float(np.sum(gxx[y0:y1, x0:x1]))
                jyy = float(np.sum(gyy[y0:y1, x0:x1]))
                jxy = float(np.sum(gxy[y0:y1, x0:x1]))
                denom = jxx + jyy
                if denom < 1e-6:
                    continue
                # Vector pháp tuyến của ridge = hướng gradient; tiếp tuyến ridge = xoay pi/2
                theta_grad = 0.5 * math.atan2(2.0 * jxy, jxx - jyy)
                theta_ridge = theta_grad + (math.pi / 2.0)
                # Chuẩn hóa về [0, pi)
                theta_ridge = theta_ridge % math.pi
                ori[i, j] = theta_ridge
                coh[i, j] = math.sqrt((jxx - jyy) ** 2 + 4.0 * jxy * jxy) / (denom + 1e-9)

        # Làm mượt trường hướng bằng biểu diễn góc nhân đôi (cos 2θ, sin 2θ)
        c2 = np.cos(2.0 * ori)
        s2 = np.sin(2.0 * ori)
        pad_c = np.pad(c2, ((1, 1), (1, 1)), mode="edge")
        pad_s = np.pad(s2, ((1, 1), (1, 1)), mode="edge")
        sm_c = np.zeros_like(c2)
        sm_s = np.zeros_like(s2)
        for dy in range(3):
            for dx in range(3):
                sm_c += pad_c[dy : dy + bh, dx : dx + bw]
                sm_s += pad_s[dy : dy + bh, dx : dx + bw]
        smooth_ori = (0.5 * np.arctan2(sm_s, sm_c)) % math.pi
        return smooth_ori, coh
    finally:
        for buf in (gx, gy, gxx, gyy, gxy, c2, s2, pad_c, pad_s, sm_c, sm_s):
            if buf is not None:
                buf.fill(0.0)


def _wrap_ridge_diff(a: float, b: float) -> float:
    """Chênh lệch góc ridge modulo pi, đưa về [-pi/2, pi/2]."""
    d = b - a
    while d <= -math.pi / 2.0:
        d += math.pi
    while d > math.pi / 2.0:
        d -= math.pi
    return d


def classify_orientation_map(ori: np.ndarray, coh: np.ndarray, min_coherence: float = 0.35) -> dict[str, Any]:
    """Đếm số Core / Delta qua chỉ số Poincaré trên vòng 8 láng giềng 3x3."""
    bh, bw = ori.shape
    if bh < 4 or bw < 4:
        return {"pattern": "chua_du_chat_luong", "cores": 0, "deltas": 0, "whorl_cores": 0, "mean_coherence": 0.0}

    # Xét vùng lõi trung tâm để giảm nhiễu viền ngoài khung
    mean_coh = float(np.mean(coh[1:-1, 1:-1]))
    if mean_coh < min_coherence:
        return {
            "pattern": "chua_du_chat_luong",
            "cores": 0,
            "deltas": 0,
            "whorl_cores": 0,
            "mean_coherence": round(mean_coh, 3),
        }

    # Vòng 8 điểm theo chiều kim đồng hồ (trong tọa độ màn hình y hướng xuống)
    ring = [(-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1)]
    cores_raw: list[tuple[int, int]] = []
    deltas_raw: list[tuple[int, int]] = []
    whorl_raw: list[tuple[int, int]] = []

    for i in range(1, bh - 1):
        for j in range(1, bw - 1):
            if coh[i, j] < 0.25:
                continue
            angles = [float(ori[i + dy, j + dx]) for dy, dx in ring]
            total = 0.0
            for k in range(8):
                total += _wrap_ridge_diff(angles[k], angles[(k + 1) % 8])
            deg = math.degrees(total)
            # Trên hệ tọa độ y xuống: vòng theo chiều kim đồng hồ cho ±180° / ±360°
            adeg = abs(deg)
            if 135.0 <= adeg <= 225.0:
                if deg > 0:
                    cores_raw.append((i, j))
                else:
                    deltas_raw.append((i, j))
            elif 315.0 <= adeg <= 405.0:
                whorl_raw.append((i, j))

    def _cluster_count(pts: list[tuple[int, int]], radius: int = 2) -> int:
        used: set[int] = set()
        groups = 0
        for idx, (y, x) in enumerate(pts):
            if idx in used:
                continue
            groups += 1
            used.add(idx)
            for idx2, (y2, x2) in enumerate(pts):
                if idx2 not in used and abs(y - y2) <= radius and abs(x - x2) <= radius:
                    used.add(idx2)
        return groups

    n_cores = _cluster_count(cores_raw)
    n_deltas = _cluster_count(deltas_raw)
    n_whorl_cores = _cluster_count(whorl_raw)

    # Đối xứng dấu (±) có thể đổi nếu ảnh lật hoặc hướng vòng đảo -> lấy max/min an toàn
    if n_whorl_cores >= 1 or (n_cores >= 2 and n_deltas >= 2):
        pattern = "whorl"
    elif (n_cores >= 1 and n_deltas >= 1) or (n_cores == 1 and n_deltas == 0) or (n_cores == 0 and n_deltas == 1):
        # Lưu ý: loop chuẩn có 1 core + 1 delta; đôi khi 1 cực nằm sát mép khung
        pattern = "loop"
    else:
        pattern = "arch"

    return {
        "pattern": pattern,
        "cores": n_cores + n_whorl_cores,
        "deltas": n_deltas,
        "whorl_cores": n_whorl_cores,
        "mean_coherence": round(mean_coh, 3),
    }


def classify_fingerprint_image_ram(img: Image.Image) -> dict[str, Any]:
    """Phân loại 1 ảnh cận cảnh đầu ngón trong RAM tạm (không lưu ảnh hay vector)."""
    rgb = np.asarray(img, dtype=np.float32)
    gray = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    ori = coh = None
    try:
        std_val = float(np.std(gray))
        if std_val < 12.0 or min(gray.shape) < 48:
            return {
                "pattern": "chua_du_chat_luong",
                "label_vi": PATTERN_LABELS_VI["chua_du_chat_luong"],
                "reason_vi": "Ảnh quá mờ, độ tương phản thấp hoặc kích thước quá nhỏ để đọc vân tay.",
                "mean_coherence": 0.0,
            }
        # Cắt vùng trung tâm 80% tránh nền ngón
        h, w = gray.shape
        crop = gray[int(h * 0.1) : int(h * 0.9), int(w * 0.1) : int(w * 0.9)]
        bsize = max(8, min(crop.shape) // 16)
        ori, coh = _block_orientation_and_coherence(crop, block_size=bsize)
        res = classify_orientation_map(ori, coh)
        res["label_vi"] = PATTERN_LABELS_VI[res["pattern"]]
        res["block_size"] = bsize
        res["contrast_std"] = round(std_val, 2)
        if res["pattern"] == "chua_du_chat_luong":
            res["reason_vi"] = "Độ đồng hướng đường vân thấp (ảnh rung/mờ hoặc ánh sáng đều quá mạnh); hãy chọn trực tiếp bằng bảng SVG."
        return res
    finally:
        for buf in (rgb, gray, ori, coh):
            if buf is not None:
                buf.fill(0.0)


def analyze_fingerprint(fp_in: FingerprintInput, image: Image.Image | None = None) -> dict[str, Any]:
    """Phân tích kênh (c) Dấu vân tay (từ bảng chọn 10 ngón SVG và/hoặc ảnh cận cảnh RAM tạm)."""
    counts = {"arch": 0, "loop": 0, "whorl": 0}
    unknown_count = 0
    for pat in fp_in.fingers.values():
        if pat in counts:
            counts[pat] += 1
        else:
            unknown_count += 1

    image_classification = classify_fingerprint_image_ram(image) if image is not None else None
    if image_classification is not None and not fp_in.fingers and image_classification["pattern"] in counts:
        counts[image_classification["pattern"]] += 1

    total_known = sum(counts.values())
    if total_known > 0:
        user_pct = {k: round(100.0 * v / total_known, 1) for k, v in counts.items()}
    else:
        user_pct = {"arch": 0.0, "loop": 0.0, "whorl": 0.0}

    return {
        "channel": "fingerprints_galton_alw",
        "adapter": "numpy-pillow-poincare-v1" if image is not None else f"mode-{fp_in.mode}",
        "fingers_selected_count": len(fp_in.fingers),
        "total_classified": total_known,
        "unknown_count": unknown_count,
        "counts": counts,
        "distribution_pct": user_pct,
        "galton_1892_baseline_pct": GALTON_BASELINE_PCT,
        "image_classification": image_classification,
        "doi_suy_dien_van_menh": fp_in.doi_suy_dien_van_menh,
        "empirical_disclaimer_vi": (
            "Francis Galton (Finger Prints, 1892, N = 5.000 ngón): 'Không tìm thấy dấu hiệu tính khí, nhân cách hay năng lực "
            "trong hoa tay' (nguyên bản tiếng Anh: 'No indications of temperament, character, or ability are to be found in finger marks'). "
            "Hệ thống chỉ mô tả hình thái Núi / Móc / Xoáy và không suy diễn tính cách, năng lực hay số phận."
        ),
        "source_refs": [
            "Francis Galton, Finger Prints (1892) — Project Gutenberg #36979 (HTTP 200 PUBLIC-DOMAIN)",
        ],
    }

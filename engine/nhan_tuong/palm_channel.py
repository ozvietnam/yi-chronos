# -*- coding: utf-8 -*-
"""Kênh (b): Bàn tay & Chỉ tay (tỷ lệ 2D:4D + 3 đường chính Tâm–Trí–Sinh đạo + Cheiro 7 dáng).

Thuần `numpy` + `PIL` trong RAM tạm. Giữ trung thực khoa học:
- Cheiro (1894/1900, archive.org/cheiroslanguageo00hamo): khung văn hóa 7 dáng & 3 đường chính.
- Galton (1892, Gutenberg #36979): nếp gấp chỉ tay chỉ là nếp co duỗi cơ học, KHÔNG đo tuổi thọ.
- Hönekopp & Watson (2010): 2D:4D tay phải rõ hơn; tự đo chỉ đạt ~46% độ tin cậy so với đo chuẩn.
"""
from __future__ import annotations

from typing import Any

import numpy as np
from PIL import Image

from engine.nhan_tuong.schemas import PalmInput

CHEIRO_HAND_TYPES: dict[str, dict[str, str]] = {
    "elementary": {"ten": "Bàn tay Thực tiễn / Sơ bản (Elementary)", "mo_ta": "Lòng rộng, ngón ngắn khỏe — truyền thống gắn với thao tác trực tiếp, thực dụng."},
    "square": {"ten": "Bàn tay Vuông (Square)", "mo_ta": "Lòng và đầu ngón vuông vức — truyền thống gắn với trật tự, quy chuẩn, kiên nhẫn."},
    "spatulate": {"ten": "Bàn tay Mái chèo (Spatulate)", "mo_ta": "Đầu ngón hoặc gốc tay nở — truyền thống gắn với vận động, khám phá, sáng tạo thực nghiệm."},
    "philosophic": {"ten": "Bàn tay Triết lý (Philosophic)", "mo_ta": "Ngón dài rõ khớp — truyền thống gắn với phân tích, chiêm nghiệm, hỏi nguyên lý."},
    "conic": {"ten": "Bàn tay Thon (Conic)", "mo_ta": "Ngón thuôn mềm — truyền thống gắn với trực giác, thẩm mỹ, cảm xúc linh hoạt."},
    "psychic": {"ten": "Bàn tay Mảnh (Psychic)", "mo_ta": "Dáng rất mảnh, thuôn dài — truyền thống gắn với nhạy cảm nghệ thuật."},
    "mixed": {"ten": "Bàn tay Hỗn hợp (Mixed)", "mo_ta": "Kết hợp nhiều dáng ngón — truyền thống gắn với tính đa năng, thích nghi."},
    "chua_ro": {"ten": "Chưa chọn dáng tay", "mo_ta": "Chọn dáng tay theo sơ đồ SVG hoặc bỏ qua nếu không xét hình thái."},
}

LINE_LABELS_VI: dict[str, str] = {
    "dai_ro": "Dài, rõ nét",
    "trung_binh": "Trung bình",
    "ngan": "Ngắn",
    "dut_quang": "Có đoạn ngắt quãng",
    "phan_nhanh": "Có nhánh rẽ",
    "chua_ro": "Chưa chọn",
}


def _box_mean(gray: np.ndarray, k: int = 15) -> np.ndarray:
    """Làm mờ trung bình cục bộ bằng tổng tích lũy (thuần NumPy, O(HW)), tự xóa mảng đệm."""
    pad = k // 2
    padded = np.pad(gray, ((pad, pad), (pad, pad)), mode="edge")
    cs = None
    cs_pad = None
    try:
        cs = np.cumsum(np.cumsum(padded, axis=0), axis=1)
        cs_pad = np.pad(cs, ((1, 0), (1, 0)), mode="constant", constant_values=0.0)
        h, w = gray.shape
        total = cs_pad[k : k + h, k : k + w] - cs_pad[:h, k : k + w] - cs_pad[k : k + h, :w] + cs_pad[:h, :w]
        return total / float(k * k)
    finally:
        for buf in (padded, cs, cs_pad):
            if buf is not None:
                buf.fill(0.0)


def _extract_palm_creases_ram(img: Image.Image) -> dict[str, Any]:
    """Đo mật độ nếp gấp tối (dark-crease contrast) theo 3 dải Tâm/Trí/Sinh đạo bằng NumPy."""
    rgb = np.asarray(img, dtype=np.float32)
    gray = 0.299 * rgb[:, :, 0] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 2]
    crease = gx = gy = mask = None
    try:
        h, w = gray.shape
        # Vùng lòng bàn tay trung tâm
        p = gray[int(h * 0.25) : int(h * 0.88), int(w * 0.18) : int(w * 0.82)]
        ph, pw = p.shape
        std_val = float(np.std(p))
        if ph < 24 or pw < 24 or std_val < 8.0:
            return {
                "quality": "chua_du_chat_luong",
                "reason_vi": "Ảnh lòng bàn tay quá phẳng, mờ hoặc thiếu tương phản để tách nếp gấp.",
                "bands": {},
            }

        # Nếp gấp tối = local mean trừ giá trị pixel hiện tại (> 0 ở rãnh tối)
        k = max(7, (min(ph, pw) // 12) | 1)
        crease = np.clip(_box_mean(p, k=k) - p, 0.0, None)
        thr = float(np.percentile(crease, 88))
        mask = crease >= max(thr, 6.0)

        gx = np.diff(p, axis=1, prepend=p[:, :1])
        gy = np.diff(p, axis=0, prepend=p[:1, :])

        def _band_stats(sub_mask: np.ndarray, sub_gx: np.ndarray, sub_gy: np.ndarray) -> dict[str, Any]:
            density = float(np.mean(sub_mask))
            if np.any(sub_mask):
                # Độ dốc trung bình để ước lượng phương chính (ngang vs chéo/dọc)
                mx = float(np.mean(np.abs(sub_gx[sub_mask])))
                my = float(np.mean(np.abs(sub_gy[sub_mask])))
                orient = "ngang_uu_the" if my >= mx else "doc_cheo_uu_the"
            else:
                orient = "khong_ro"
            return {
                "crease_density": round(density, 4),
                "dominant_axis": orient,
            }

        b_tam = _band_stats(mask[: int(ph * 0.36), :], gx[: int(ph * 0.36), :], gy[: int(ph * 0.36), :])
        b_tri = _band_stats(mask[int(ph * 0.28) : int(ph * 0.62), :], gx[int(ph * 0.28) : int(ph * 0.62), :], gy[int(ph * 0.28) : int(ph * 0.62), :])
        b_sinh = _band_stats(mask[int(ph * 0.38) :, : int(pw * 0.55)], gx[int(ph * 0.38) :, : int(pw * 0.55)], gy[int(ph * 0.38) :, : int(pw * 0.55)])

        def _density_word(d: float) -> str:
            if d >= 0.16:
                return "nét rõ"
            if d >= 0.09:
                return "mức vừa"
            return "mảnh/mờ"

        crease_summary_vi = (
            f"Ảnh lòng bàn tay đủ tương phản để đọc sơ bộ 3 vùng: "
            f"Tâm đạo ({_density_word(b_tam['crease_density'])}), "
            f"Trí đạo ({_density_word(b_tri['crease_density'])}), "
            f"Sinh đạo ({_density_word(b_sinh['crease_density'])}). "
            "Lưu ý đây chỉ là mật độ nếp gấp co duỗi da, không dự báo tuổi thọ."
        )

        return {
            "quality": "dat_tham_chieu_thap",
            "contrast_std": round(std_val, 2),
            "bands": {
                "tam_dao_band": b_tam,
                "tri_dao_band": b_tri,
                "sinh_dao_band": b_sinh,
            },
            "crease_summary_vi": crease_summary_vi,
            "note_vi": "Mật độ nếp tối đo sơ bộ trong bộ nhớ tạm; nên chọn kết hợp trên sơ đồ bàn tay để đối chiếu đầy đủ hơn.",
        }
    finally:
        for buf in (rgb, gray, crease, gx, gy):
            if buf is not None:
                buf.fill(0.0)
        if mask is not None:
            mask.fill(False)


def analyze_palm(palm_in: PalmInput, image: Image.Image | None = None) -> dict[str, Any]:
    """Phân tích kênh (b) Bàn tay & Chỉ tay kèm giới hạn thực chứng."""
    ratio_2d4d: dict[str, Any] = {"available": False}
    if palm_in.digit_2d_length is not None and palm_in.digit_4d_length is not None:
        r = palm_in.digit_2d_length / palm_in.digit_4d_length
        warnings: list[str] = []
        if palm_in.self_measured_2d4d:
            warnings.append("Tự đo 2D:4D chỉ đạt ~46% độ tin cậy so với đo chuẩn (Hönekopp & Watson, 2010).")
        if palm_in.hand_side == "left":
            warnings.append("Khác biệt 2D:4D thường rõ hơn ở tay phải so với tay trái (Hönekopp & Watson, 2010).")
        if r < 0.80 or r > 1.15:
            warnings.append(f"Tỷ lệ {r:.3f} nằm ngoài khoảng phổ biến [0.80, 1.15] — kiểm tra lại điểm đo gốc ngón.")
        ratio_2d4d = {
            "available": True,
            "ratio": round(r, 3),
            "hand_side": palm_in.hand_side,
            "self_measured": palm_in.self_measured_2d4d,
            "band_note_vi": (
                "Ngón trỏ ngắn hơn ngón áp út (2D:4D < 0.98)." if r < 0.98
                else ("Hai ngón gần bằng nhau (0.98–1.02)." if r <= 1.02 else "Ngón trỏ dài hơn ngón áp út (2D:4D > 1.02).")
            ),
            "warnings": warnings,
            "scientific_caveat": "Không dùng 2D:4D để suy đoán tính cách cá nhân, năng lực hay số phận.",
        }

    ram_metrics = _extract_palm_creases_ram(image) if image is not None else None

    line_notes = {
        "tam_dao": {
            "value": palm_in.tam_dao,
            "label_vi": LINE_LABELS_VI[palm_in.tam_dao],
            "symbol_vi": "Tâm đạo (theo truyền thống xem tay phương Tây): biểu trưng văn hóa về cách bộc lộ tình cảm & gắn kết.",
        },
        "tri_dao": {
            "value": palm_in.tri_dao,
            "label_vi": LINE_LABELS_VI[palm_in.tri_dao],
            "symbol_vi": "Trí đạo (theo truyền thống xem tay phương Tây): biểu trưng văn hóa về phong cách chú ý & suy nghĩ.",
        },
        "sinh_dao": {
            "value": palm_in.sinh_dao,
            "label_vi": LINE_LABELS_VI[palm_in.sinh_dao],
            "symbol_vi": (
                "Sinh đạo (theo truyền thống xem tay phương Tây): tuyệt đối không đo tuổi thọ hay bệnh tật. "
                "Galton (1892) nhấn mạnh nếp gấp tay chỉ phản ánh tần suất co duỗi cơ học."
            ),
        },
    }

    hand_info = CHEIRO_HAND_TYPES.get(palm_in.hand_type, CHEIRO_HAND_TYPES["chua_ro"])

    return {
        "channel": "palm_and_creases",
        "adapter": "numpy-pillow-palm-crease-v1" if image is not None else f"mode-{palm_in.mode}",
        "hand_type": {"code": palm_in.hand_type, **hand_info},
        "ratio_2d4d": ratio_2d4d,
        "principal_lines": line_notes,
        "lo_au_chi_tay": palm_in.lo_au_chi_tay,
        "image_metrics": ram_metrics,
        "empirical_disclaimer_vi": (
            "Galton (1892): nếp gấp lòng bàn tay là dấu vết co duỗi da lặp đi lặp lại, không dự báo biến cố hay tuổi thọ."
        ),
        "source_refs": [
            "Cheiro's Language of the Hand (1894/1900) — archive.org/cheiroslanguageo00hamo",
            "Nhân Luân Đại Thống Phú Quyển Hạ — zh.wikisource.org rev=2514842",
            "Francis Galton, Finger Prints (1892) — Gutenberg #36979",
            "Hönekopp & Watson (2010), Am. J. Hum. Biol.",
        ],
    }

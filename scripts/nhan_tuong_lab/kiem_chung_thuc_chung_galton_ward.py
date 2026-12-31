#!/usr/bin/env python3
"""Kiểm chứng thực chứng lặp lại cho Viện Nhân Tướng Thực Chứng (Đợt 83):

1. Thống kê nhị thức Galton (1892, N = 5.000 ngón): khoảng tin cậy Wilson 95% cho tỷ lệ
   Núi (6,5%) / Móc (67,5%) / Xoáy (26,0%) và phân bố xác suất số hoa tay (k = 0..10)
   trên 10 ngón tay giả định độc lập đồng phân bố (i.i.d. — biên dưới phương sai thực tế).
2. Bảng quang học lỗ kim Ward và cộng sự (2018) hiệu chuẩn 1 điểm (delta = 81,22 mm,
   mức chuẩn 150 cm -> +29,70% ở 30 cm).
3. Kiểm toán liên môn trên 4 mẫu giả lập không định danh (Bát Tự 5 hành + Tử Vi cung Mệnh)
   qua `phan_tich_nhan_tuong`: xác nhận thứ bậc Hình < Khí < Thần < Tâm, không lưu dữ liệu,
   không rò thuật ngữ kỹ thuật ra văn bản người đọc.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from engine.nhan_tuong.fingerprint_channel import GALTON_BASELINE_PCT  # noqa: E402
from engine.nhan_tuong.schemas import (  # noqa: E402
    DemeanorInput,
    FaceInput,
    NhanTuongRequest,
    T0ProfileRef,
)
from engine.nhan_tuong.service import phan_tich_nhan_tuong  # noqa: E402

GALTON_N = 5000
NOSE_OFFSET_CM = 8.122
REF_DIST_CM = 150.0


def wilson_ci_95(p: float, n: int) -> tuple[float, float]:
    """Khoảng tin cậy Wilson 95% (z = 1.959964) cho tỷ lệ nhị thức."""
    z = 1.959963984540054
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * n)) / n) / denom
    return round(100.0 * (center - half), 2), round(100.0 * (center + half), 2)


def binomial_pmf(n: int, k: int, p: float) -> float:
    return math.comb(n, k) * (p**k) * ((1.0 - p) ** (n - k))


def nasal_inflation_pct(distance_cm: float) -> float:
    ref_ratio = REF_DIST_CM / (REF_DIST_CM - NOSE_OFFSET_CM)
    ratio = distance_cm / (distance_cm - NOSE_OFFSET_CM)
    return round(((ratio / ref_ratio) - 1.0) * 100.0, 2)


def run_benchmark() -> dict[str, Any]:
    # 1. Galton 1892 (N = 5.000 ngón)
    galton_ci = {
        k: {
            "pct": pct,
            "count_est": round(GALTON_N * pct / 100.0),
            "wilson_95_pct": list(wilson_ci_95(pct / 100.0, GALTON_N)),
        }
        for k, pct in GALTON_BASELINE_PCT.items()
    }
    p_whorl = GALTON_BASELINE_PCT["whorl"] / 100.0
    whorl_dist = {str(k): round(100.0 * binomial_pmf(10, k, p_whorl), 2) for k in range(11)}
    mean_w = round(10.0 * p_whorl, 2)
    sd_w = round(math.sqrt(10.0 * p_whorl * (1.0 - p_whorl)), 2)

    # 2. Ward 2018 (hiệu chuẩn 1 điểm: delta = 8,122 cm, ref = 150 cm)
    ward_curve = [
        {
            "distance_cm": d,
            "inflation_pct": nasal_inflation_pct(float(d)),
            "blocked_by_50cm_gate": d <= 50,
        }
        for d in (30, 40, 50, 75, 100, 125, 150, 200)
    ]

    # 3. Đối chiếu liên môn trên 4 hồ sơ giả lập không định danh
    demo_cases = [
        (
            "moc_tuvi_steady",
            NhanTuongRequest(
                face=FaceInput(camera_distance_cm=150, thieu_ngu=False, tu_the_vung=True),
                demeanor=DemeanorInput(
                    thanh_am="trong_vang",
                    am_du_am="thu_gon_deu",
                    tinh_thai="chu_toan_vung",
                    than_mat="dinh_tinh_sang",
                    tu_the="ngay_ngan_tu_nhien",
                    gio_ngu_dem_qua=8,
                    co_ky_luat_chu_mat=True,
                    hanh_vi_nhat_quan=True,
                ),
                t0_profile=T0ProfileRef(
                    source_school="both",
                    nhat_chu_hanh="mộc",
                    vuong_nhuoc="vượng",
                    menh_chinh_tinh=["Tử Vi", "Thiên Phủ"],
                ),
            ),
        ),
        (
            "hoa_tired_selfie",
            NhanTuongRequest(
                face=FaceInput(camera_distance_cm=30, thieu_ngu=True, anh_sang_kem=True, tu_the_vung=False),
                demeanor=DemeanorInput(
                    thanh_am="khan_tam_thoi",
                    am_du_am="hut_hoi",
                    tinh_thai="thoi_thai_cang",
                    than_mat="met_moi_tam",
                    gio_ngu_dem_qua=4,
                    muc_cang_thang_1_5=4,
                ),
                t0_profile=T0ProfileRef(
                    source_school="bat_tu",
                    nhat_chu_hanh="hỏa",
                    vuong_nhuoc="nhược",
                ),
            ),
        ),
        (
            "thuy_calm_balanced",
            NhanTuongRequest(
                face=FaceInput(camera_distance_cm=150),
                demeanor=DemeanorInput(
                    thanh_am="tram_am",
                    am_du_am="thu_gon_deu",
                    than_mat="binh_thuong",
                    gio_ngu_dem_qua=7,
                    hanh_vi_nhat_quan=True,
                ),
                t0_profile=T0ProfileRef(
                    source_school="tu_vi",
                    menh_chinh_tinh=["Thiên Đồng"],
                ),
            ),
        ),
        (
            "kim_no_t0",
            NhanTuongRequest(
                face=FaceInput(camera_distance_cm=120),
                demeanor=DemeanorInput(thanh_am="chua_ro", gio_ngu_dem_qua=7),
                t0_profile=None,
            ),
        ),
    ]

    forbidden = (
        "t_now",
        "t_0",
        "Iron Rule",
        "Zero-Storage",
        "PII",
        "A/L/W",
        "FACS",
        "Arch 6,5%",
        "Loop 67,5%",
        "Whorl 26,0%",
        "Cheirognomy",
        "Cheiromancy",
        "PUBLIC-DOMAIN",
    )

    cross_school_rows = []
    for label, req in demo_cases:
        rep = phan_tich_nhan_tuong(req)
        cr = rep.cross_ref_t0_tnow
        reader_blob = " || ".join(
            [
                cr.get("note_vi") or "",
                " ".join(cr.get("bridges") or ()),
                " ".join(rep.ethics_and_limits or ()),
                " ".join(rep.practice_suggestions_vi or ()),
                str(rep.portrait_synthesis.get("headline_vi") or ""),
            ]
        )
        leaks = [tok for tok in forbidden if tok in reader_blob]
        cross_school_rows.append(
            {
                "case": label,
                "t0_provided": bool(cr["provided"]),
                "bridges_count": len(cr.get("bridges") or ()),
                "selfie_blocked": bool(rep.channels["face"]["selfie_distortion_warning"]["detected"]),
                "storage_persisted": bool(rep.zero_storage_receipt.storage_persisted),
                "biometric_vector_persisted": bool(rep.zero_storage_receipt.biometric_vector_persisted),
                "hierarchy_order": rep.hierarchy_order,
                "leaks": leaks,
            }
        )

    return {
        "galton_1892": {
            "n_fingers": GALTON_N,
            "rates_wilson_95": galton_ci,
            "whorl_10_finger_iid_mean": mean_w,
            "whorl_10_finger_iid_sd": sd_w,
            "whorl_10_finger_iid_pmf_pct": whorl_dist,
            "note_vi": "Giả định độc lập đồng phân bố (i.i.d.) chỉ dùng để minh họa biên dưới của độ phân tán; trên thực tế các ngón tay cùng một người còn có tương quan di truyền.",
        },
        "ward_2018_pinhole": {
            "calibration_note_vi": "Hiệu chuẩn 1 điểm theo mức +29,7% ở 30 cm so với 150 cm (delta = 81,22 mm); không thay thế phép đo đa điểm thực nghiệm.",
            "curve": ward_curve,
        },
        "cross_school_audit": cross_school_rows,
    }


def main() -> int:
    print(json.dumps(run_benchmark(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

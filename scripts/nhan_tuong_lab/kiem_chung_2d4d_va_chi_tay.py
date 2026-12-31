#!/usr/bin/env python3
"""Kiểm chứng thực chứng lặp lại được cho tỷ lệ ngón 2D:4D & chỉ tay cơ học (Đợt 86).

Bao gồm:
1. Mô phỏng chuẩn lý thuyết (normal approximation) cho độ chồng lấp hai phân phối
   `OVL = 2 * Phi(-|d| / 2)` và `AUC = Phi(d / sqrt(2))` ứng với dải kích thước hiệu ứng
   `d ∈ {0.35, 0.40, 0.46}` (tham chiếu dải thường gặp trong phân tích gộp 2D:4D của
   Hönekopp & Watson, 2010 — ghi rõ đây là minh họa phân phối chuẩn lý thuyết, không
   tự chế cỡ mẫu N hay trung bình chưa đối chiếu).
2. Suy giảm tương quan do sai số tự đo (`ICC ≈ 0.46` theo cảnh báo hiện hành của động cơ):
   `r_obs = r_true * sqrt(rel_x * rel_y)` khi giả sử chỉ đo 2D:4D bị nhiễu (`rel_x = 0.46, rel_y = 1.0`).
3. Chạy 4 hồ sơ tổng hợp (0 PII) qua `phan_tich_nhan_tuong()` thực tế để khóa các cảnh báo
   đo tay trái, tự đo, ngoài khoảng `[0.80, 1.15]` và sạch hoàn toàn thuật ngữ máy ở các trường hiển thị.
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from engine.nhan_tuong.schemas import NhanTuongRequest, PalmInput  # noqa: E402
from engine.nhan_tuong.service import phan_tich_nhan_tuong  # noqa: E402

FORBIDDEN_RENDERED_RE = re.compile(
    r"t_now|t_0|card-nt-|card-nhan-tuong|Iron Rule|Zero-Storage|Cheirognomy|"
    r"Cheiromancy|\bFACS\b|\bPII\b|ADR-|PUBLIC-DOMAIN|TIER_",
    re.I,
)


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def effect_overlap_table(ds: tuple[float, ...] = (0.35, 0.40, 0.46)) -> list[dict[str, float]]:
    rows = []
    for d in ds:
        ovl = 2.0 * norm_cdf(-abs(d) / 2.0)
        auc = norm_cdf(abs(d) / math.sqrt(2.0))
        rows.append({
            "cohen_d": d,
            "overlap_pct": round(ovl * 100.0, 2),
            "auc_pct": round(auc * 100.0, 2),
        })
    return rows


def attenuation_table(
    reliability_x: float = 0.46,
    true_rs: tuple[float, ...] = (0.10, 0.15, 0.20),
) -> list[dict[str, float]]:
    factor = math.sqrt(reliability_x)
    out = []
    for r in true_rs:
        r_obs = r * factor
        out.append({
            "r_true": r,
            "reliability_x": reliability_x,
            "attenuation_factor": round(factor, 4),
            "r_obs": round(r_obs, 4),
            "r2_obs_pct": round((r_obs ** 2) * 100.0, 3),
        })
    return out


def audit_synthetic_palm_cases() -> list[dict[str, object]]:
    cases = [
        ("right_self_measured", {"hand_side": "right", "hand_type": "square", "digit_2d_length": 70.0, "digit_4d_length": 72.0, "self_measured_2d4d": True, "tam_dao": "dai_ro", "tri_dao": "trung_binh", "sinh_dao": "dai_ro"}),
        ("left_self_measured", {"hand_side": "left", "hand_type": "philosophic", "digit_2d_length": 71.0, "digit_4d_length": 70.5, "self_measured_2d4d": True, "tam_dao": "trung_binh", "tri_dao": "dai_ro", "sinh_dao": "trung_binh"}),
        ("right_calibrated_band", {"hand_side": "right", "hand_type": "conic", "digit_2d_length": 74.0, "digit_4d_length": 71.0, "self_measured_2d4d": False, "tam_dao": "phan_nhanh", "tri_dao": "ngan", "sinh_dao": "dut_quang"}),
        ("outlier_ratio", {"hand_side": "right", "hand_type": "mixed", "digit_2d_length": 90.0, "digit_4d_length": 70.0, "self_measured_2d4d": True}),
    ]
    results = []
    for label, palm_payload in cases:
        req = NhanTuongRequest(palm=PalmInput(**palm_payload))
        rep = phan_tich_nhan_tuong(req).model_dump()
        palm = rep["channels"]["palm"]
        r24 = palm["ratio_2d4d"]
        rendered_chunks = [
            palm.get("empirical_disclaimer_vi", ""),
            r24.get("band_note_vi", ""),
            *r24.get("warnings", []),
            *[str(c.get("title_vi", "")) for c in rep.get("strata12_cards_matched", [])],
            *[str(c.get("active_statement_vi", "")) for c in rep.get("strata12_cards_matched", [])],
            *rep.get("practice_suggestions_vi", []),
            *rep.get("ethics_and_limits", []),
        ]
        leaks = sorted({m.group(0) for chunk in rendered_chunks for m in FORBIDDEN_RENDERED_RE.finditer(chunk)})
        results.append({
            "case": label,
            "ratio": r24["ratio"],
            "warning_count": len(r24.get("warnings", [])),
            "warnings": r24.get("warnings", []),
            "leaks": leaks,
            "storage_persisted": rep["zero_storage_receipt"]["storage_persisted"],
            "hierarchy_order": rep["hierarchy_order"],
        })
    return results


def build_report() -> dict[str, object]:
    return {
        "schema": "nhan-tuong-empirical-2d4d-v1",
        "method_note": (
            "Minh họa phân phối chuẩn lý thuyết dựa trên dải kích thước hiệu ứng d={0.35, 0.40, 0.46} "
            "và hệ số tin cậy tự đo ~0.46 (Hönekopp & Watson, 2010), kết hợp kiểm toán 4 hồ sơ tổng hợp 0 PII."
        ),
        "overlap_normal_approx": effect_overlap_table(),
        "attenuation_self_measured": attenuation_table(),
        "synthetic_palm_audits": audit_synthetic_palm_cases(),
    }


def main() -> int:
    print(json.dumps(build_report(), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

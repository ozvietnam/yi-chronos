#!/usr/bin/env python3
"""Đợt 6 (decisions/0051): Phòng thí nghiệm kiểm định bất biến ánh sáng × cự ly
cho Ngũ Nhạc / Tam Đình trên `engine.nhan_tuong.face_channel.analyze_face()`.

- Hoàn toàn tổng hợp (Zero-PII): vẽ khuôn mặt hình học tham số trong bộ nhớ.
- Ma trận 5 điều kiện ánh sáng × 4 cự ly (`30, 50, 100, 180 cm`) = 20 phép đo thật.
- Mô hình phép chiếu lỗ kim (pinhole) hiệu chuẩn theo Ward et al. (2018),
  *JAMA Facial Plastic Surgery*: ở 30 cm độ rộng mũi biểu kiến tăng ~29,7% so với chuẩn 1,5 m.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.nhan_tuong.face_channel import analyze_face  # noqa: E402
from engine.nhan_tuong.schemas import FaceInput  # noqa: E402

DISTANCES_CM = (30, 50, 100, 180)
LIGHTINGS = (
    "daylight_even",
    "dim_indoor",
    "harsh_backlight",
    "strong_warm_cast",
    "flat_low_contrast",
)

# Giải chính xác độ lệch mặt phẳng đầu mũi Δz (mét) theo mô hình pinhole để
# tại d=0,30 m tỷ lệ phóng đại mũi/má đạt đúng +29,7% so với chuẩn d_ref=1,50 m (Ward 2018).
_D_NEAR = 0.30
_D_REF = 1.50
_TARGET_RATIO = 1.297
# (d_near/(d_near - dz)) / (d_ref/(d_ref - dz)) = _TARGET_RATIO
# => _D_NEAR*(d_ref - dz) = _TARGET_RATIO*_D_REF*(d_near - dz)
_DELTA_Z_M = (_TARGET_RATIO * _D_REF * _D_NEAR - _D_NEAR * _D_REF) / (_TARGET_RATIO * _D_REF - _D_NEAR)


def _pinhole_nasal_inflation_pct(distance_cm: float) -> float:
    d_m = distance_cm / 100.0
    mag_d = d_m / max(d_m - _DELTA_Z_M, 0.05)
    mag_ref = _D_REF / (_D_REF - _DELTA_Z_M)
    return round((mag_d / mag_ref - 1.0) * 100.0, 2)


def _render_synthetic_face(distance_cm: int, lighting: str, size: int = 360) -> Image.Image:
    """Dựng ảnh chân dung hình học tổng hợp 360×360 (không chứa dữ liệu người thật)."""
    arr = np.full((size, size, 3), (205.0, 208.0, 210.0), dtype=np.float32)
    yy, xx = np.mgrid[0:size, 0:size]
    cx, cy = size * 0.5, size * 0.5

    # Tỷ lệ hộp mặt thay đổi theo cự ly: 30cm chiếm ~78% khung, 180cm chiếm ~40% khung.
    scale_map = {30: 0.78, 50: 0.64, 100: 0.48, 180: 0.40}
    box_h = size * scale_map[distance_cm]
    rx = box_h * 0.36
    ry = box_h * 0.50

    face_mask = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0
    # Tông da trung tính nằm gọn trong vùng YCbCr da người (R=206, G=162, B=134)
    arr[face_mask] = (206.0, 162.0, 134.0)

    # Thêm độ nhấn tối cho lông mày / mắt / bóng mũi / môi để bộ đo Tam Đình nhận cấu trúc thật
    def _band(y_rel: float, x_half_rel: float, h_rel: float, color: tuple[float, float, float]) -> None:
        m = (
            face_mask
            & (np.abs(yy - (cy + y_rel * ry)) <= ry * h_rel)
            & (np.abs(xx - cx) <= rx * x_half_rel)
        )
        arr[m] = color

    # Ngũ Nhạc / Ngũ Quan tối giản: chân mày, hai mắt, chân mũi (bề rộng biến thiên theo pinhole), môi
    nasal_mult = 1.0 + _pinhole_nasal_inflation_pct(distance_cm) / 100.0
    _band(-0.34, 0.55, 0.04, (92.0, 72.0, 62.0))   # đường mày (Thượng–Trung Đình)
    _band(-0.20, 0.48, 0.045, (74.0, 60.0, 52.0))  # mắt
    _band(0.16, min(0.28 * nasal_mult, 0.46), 0.045, (148.0, 108.0, 86.0))  # cánh mũi
    _band(0.42, 0.30, 0.045, (162.0, 96.0, 88.0))  # miệng

    # Biến đổi ánh sáng chuẩn hóa
    if lighting == "dim_indoor":
        arr *= 0.25
    elif lighting == "harsh_backlight":
        arr[face_mask] *= 0.48
        arr[~face_mask] = (248.0, 248.0, 248.0)
    elif lighting == "strong_warm_cast":
        arr[:, :, 0] *= 1.38
        arr[:, :, 1] *= 0.98
        arr[:, :, 2] *= 0.40
    elif lighting == "flat_low_contrast":
        arr = 0.20 * arr + 0.80 * 145.0

    arr = np.clip(arr, 0, 255).astype(np.uint8)
    return Image.fromarray(arr, mode="RGB")


def run_lab() -> dict:
    rows = []
    ref_sym = None
    for d in DISTANCES_CM:
        for light in LIGHTINGS:
            img = _render_synthetic_face(d, light)
            face_in = FaceInput(
                mode="image_ram",
                camera_distance_cm=float(d),
                fov_deg=72.0 if d <= 30 else (58.0 if d <= 50 else 46.0),
            )
            res = analyze_face(face_in, image=img)
            # Đo kiểm đối chứng nhánh ảnh thuần (không truyền metadata cự ly / góc nhìn)
            res_img_only = analyze_face(FaceInput(mode="image_ram"), image=img)
            im = res["image_metrics"] or {}
            sym = res["symmetry_index"]
            if d == 180 and light == "daylight_even":
                ref_sym = sym
            rows.append({
                "distance_cm": d,
                "lighting": light,
                "pinhole_nasal_inflation_pct": _pinhole_nasal_inflation_pct(d),
                "selfie_gate_triggered": bool(res["selfie_distortion_warning"]["detected"]),
                "selfie_gate_triggered_image_only": bool(res_img_only["selfie_distortion_warning"]["detected"]),
                "engine_nasal_inflation_pct": res["selfie_distortion_warning"]["estimated_nasal_breadth_inflation_pct"],
                "lighting_blocked": bool(res["anh_sang_kem"]),
                "lighting_issues": im.get("lighting_issues") or [],
                "mean_luminance": im.get("mean_luminance"),
                "skin_coverage": (im.get("skin_roi_box") or {}).get("skin_coverage"),
                "tam_dinh_source": res["tam_dinh"].get("source"),
                "symmetry_index": sym,
            })

    # Tóm tắt độ chính xác các cổng bảo vệ
    near_rows = [r for r in rows if r["distance_cm"] <= 50]
    far_rows = [r for r in rows if r["distance_cm"] >= 100]
    bad_light_rows = [r for r in rows if r["lighting"] != "daylight_even"]
    even_rows = [r for r in rows if r["lighting"] == "daylight_even"]

    summary = {
        "total_cases": len(rows),
        "calibrated_delta_z_mm": round(_DELTA_Z_M * 1000.0, 2),
        "calibration_note_vi": (
            "Hiệu chuẩn 1 điểm theo Ward et al. (2018): giải Δz duy nhất để tại d=30 cm "
            "so với d_ref=150 cm đạt đúng +29,7% phóng đại bề rộng mũi."
        ),
        "near_selfie_gate_recall": f"{sum(r['selfie_gate_triggered'] for r in near_rows)}/{len(near_rows)}",
        "near_selfie_gate_recall_scope": "metadata_camera_distance_cm_and_fov_deg",
        "near_selfie_gate_recall_image_only": f"{sum(r['selfie_gate_triggered_image_only'] for r in near_rows)}/{len(near_rows)}",
        "far_portrait_false_positive": f"{sum(r['selfie_gate_triggered'] for r in far_rows)}/{len(far_rows)}",
        "far_portrait_false_positive_image_only": f"{sum(r['selfie_gate_triggered_image_only'] for r in far_rows)}/{len(far_rows)}",
        "bad_lighting_gate_recall": f"{sum(r['lighting_blocked'] for r in bad_light_rows)}/{len(bad_light_rows)}",
        "daylight_even_false_positive": f"{sum(r['lighting_blocked'] for r in even_rows)}/{len(even_rows)}",
        "reference_symmetry_180cm": ref_sym,
        "recommended_capture_distance_cm": 150,
    }
    return {
        "schema": "nt-dot6-invariance-v1",
        "synthetic": True,
        "metadata_only_selfie_gate": True,
        "zero_pii": True,
        "reference_paper": "Ward, Ward, Fried & Paskhover (2018), JAMA Facial Plastic Surgery",
        "summary": summary,
        "matrix": rows,
    }


def _write_report(payload: dict, out_md: Path) -> None:
    s = payload["summary"]
    lines = [
        "# 08 — Đợt 6: Kiểm định bất biến ánh sáng & cự ly (`Ngũ Nhạc · Tam Đình`)",
        "",
        "> **Dữ liệu hoàn toàn tổng hợp (không chứa ảnh/dữ liệu người thật).** Tái lập bằng `scripts/nhan_tuong_lab/dot6_invariance_lab.py`.",
        "",
        "## 1. Tóm tắt kết quả đo thật",
        "",
        f"- Tổng ma trận thử nghiệm: **{s['total_cases']} cấu hình** (5 mức ánh sáng × 4 cự ly `30–180 cm`).",
        f"- Độ lệch mặt phẳng đầu mũi hiệu chuẩn theo mô hình lỗ kim Ward (2018): **`{s['calibrated_delta_z_mm']} mm`** (**hiệu chuẩn 1 điểm** khớp mức phóng đại mũi `+29,7%` ở `30 cm` so với chuẩn `150 cm`; không phải phép đo đa điểm thực nghiệm).",
        f"- Cổng khóa méo góc chụp gần (`<= 50 cm`, **nhánh metadata `camera_distance_cm` / `fov_deg`** — `metadata_only_selfie_gate: true`): bắt trúng **`{s['near_selfie_gate_recall']}`**, báo nhầm ở `>= 100 cm`: **`{s['far_portrait_false_positive']}`**.",
        f"- **Kiểm chứng giới hạn ảnh thuần (không truyền metadata):** khi bỏ `camera_distance_cm`/`fov_deg`, ảnh tổng hợp `30/50 cm` trả **`{s['near_selfie_gate_recall_image_only']}`** (báo nhầm `>= 100 cm`: **`{s['far_portrait_false_positive_image_only']}`**) vì tỷ lệ phủ vùng da tối đa chỉ `0.344`, thấp hơn ngưỡng dự phòng `0.38` trong `face_channel.py`. Do đó **không được diễn giải `10/10` là khả năng nhận diện cự ly từ ảnh thuần**.",
        f"- Cổng khóa ánh sáng kém (tối, ngược sáng, ám vàng gắt, tương phản phẳng): bắt trúng **`{s['bad_lighting_gate_recall']}`**, báo nhầm ở ánh sáng tự nhiên đều: **`{s['daylight_even_false_positive']}`**.",
        f"- Chỉ số đối xứng ảnh chuẩn (`180 cm`, ánh sáng tự nhiên): **`{s['reference_symmetry_180cm']}`**.",
        f"- Cờ dữ liệu trong JSON: `synthetic: true`, `metadata_only_selfie_gate: true`, `zero_pii: true`.",
        "",
        "## 2. Bảng chi tiết 20 phép đo",
        "",
        "| Cự ly (cm) | Điều kiện sáng | Phóng đại mũi lý thuyết (%) | Khóa selfie (metadata) | Khóa selfie (chỉ ảnh) | Khóa sáng kém | Nguồn Tam Đình |",
        "|---:|---|---:|:---:|:---:|:---:|---|",
    ]
    for r in payload["matrix"]:
        lines.append(
            f"| {r['distance_cm']} | `{r['lighting']}` | {r['pinhole_nasal_inflation_pct']:+.2f}% "
            f"| {'Có' if r['selfie_gate_triggered'] else 'Không'} "
            f"| {'Có' if r['selfie_gate_triggered_image_only'] else 'Không'} "
            f"| {'Có' if r['lighting_blocked'] else 'Không'} "
            f"| `{r['tam_dinh_source']}` |"
        )
    lines.extend([
        "",
        "## 3. Khuyến nghị sản phẩm",
        "- Giữ nguyên ngưỡng khóa góc chụp gần ở `<= 50 cm` và hướng dẫn người dùng đứng cách máy **`~1,5 m`** dưới ánh sáng ban ngày đều hai bên.",
        "- Khi người dùng chụp ngược sáng hoặc ám đèn vàng gắt, tự động tạm gác nhận xét sắc mặt quang học thay vì đoán bừa.",
        "- Mọi nhận định tuân thủ thứ bậc `Hình < Khí < Thần < Tâm`, không đánh giá sang hèn hay chẩn đoán bệnh lý từ ảnh.",
        "",
    ])
    out_md.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    payload = run_lab()
    out_json = ROOT / "data" / "nhan_tuong" / "dot6_ngu_nhac_invariance.json"
    out_md = ROOT / "docs" / "nghien-cuu-nhan-tuong" / "08-DOT6-BAT-BIEN-ANH-SANG-CU-LY.md"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _write_report(payload, out_md)
    print(json.dumps(payload["summary"], ensure_ascii=False))


if __name__ == "__main__":
    main()

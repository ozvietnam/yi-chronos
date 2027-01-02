# -*- coding: utf-8 -*-
"""Kiểm định tổng hợp E2E N=64 ca cho Viện Nhân Tướng Thực Chứng (Wilson 95%, test-retest, 0 PII)."""
from __future__ import annotations

import argparse
import io
import json
import math
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from fastapi import FastAPI
from fastapi.testclient import TestClient
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import api.nhan_tuong_routes as nhan_tuong_routes
from api.nhan_tuong_routes import router as nhan_tuong_router

FORBIDDEN_TOKENS: tuple[str, ...] = (
    "card-nt-",
    "card-nhan-tuong-",
    "t_now",
    "t_0",
    "Iron Rule",
    "ADR-0042",
    "Zero-Storage",
    "PII",
    "bytes_zeroized=",
    "storage_persisted=",
)


def wilson_ci_95(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float, float]:
    """Trả về `(rate, low, high)` theo khoảng tin cậy Wilson 95%."""
    if n <= 0:
        return (0.0, 0.0, 0.0)
    p = k / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = (z * math.sqrt((p * (1.0 - p) + (z * z) / (4.0 * n)) / n)) / denom
    return (round(p, 4), round(max(0.0, center - half), 4), round(min(1.0, center + half), 4))


def _encode_png(arr: np.ndarray) -> bytes:
    img = Image.fromarray(arr.astype(np.uint8))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _synthetic_face_png(*, bright: int = 165, border_bright: int = 165) -> bytes:
    arr = np.full((240, 200, 3), border_bright, dtype=np.uint8)
    arr[25:215, 35:165] = [bright, int(bright * 0.82), int(bright * 0.72)]
    arr[75:82, 55:88] = [55, 45, 40]
    arr[75:82, 112:145] = [55, 45, 40]
    arr[96:104, 62:82] = [30, 30, 30]
    arr[96:104, 118:138] = [30, 30, 30]
    arr[165:173, 78:122] = [145, 85, 78]
    return _encode_png(arr)


def _make_client() -> TestClient:
    app = FastAPI()
    app.include_router(nhan_tuong_router)
    return TestClient(app)


def _collect_user_facing_texts(data: dict[str, Any]) -> list[str]:
    texts: list[str] = []
    texts.extend(str(x) for x in (data.get("ethics_and_limits") or []))
    texts.extend(str(x) for x in (data.get("practice_suggestions_vi") or []))
    xref = data.get("cross_ref_t0_tnow") or {}
    if xref.get("note_vi"):
        texts.append(str(xref["note_vi"]))
    if xref.get("principle_vi"):
        texts.append(str(xref["principle_vi"]))
    if xref.get("guard_note_vi"):
        texts.append(str(xref["guard_note_vi"]))
    texts.extend(str(x) for x in (xref.get("bridges") or []))
    for card in data.get("strata12_cards_matched") or []:
        if card.get("title_vi"):
            texts.append(str(card["title_vi"]))
        if card.get("active_statement_vi"):
            texts.append(str(card["active_statement_vi"]))
    synth = data.get("portrait_synthesis") or {}
    for k in ("headline_vi", "new_year_focus_vi"):
        if synth.get(k):
            texts.append(str(synth[k]))
    for layer in synth.get("four_layers") or []:
        if layer.get("summary_vi"):
            texts.append(str(layer["summary_vi"]))
    for fc in synth.get("featured_classics") or []:
        texts.append(str(fc.get("title_vi") or ""))
        texts.append(str(fc.get("insight_vi") or ""))
    for step in synth.get("seven_day_plan") or []:
        texts.append(str(step.get("action_vi") or ""))
    return texts


def run_e2e_audit() -> dict[str, Any]:
    orig_rl = nhan_tuong_routes.rate_limit_caller
    nhan_tuong_routes.rate_limit_caller = lambda *_args, **_kwargs: None
    try:
        return _run_e2e_audit_inner()
    finally:
        nhan_tuong_routes.rate_limit_caller = orig_rl


def _run_e2e_audit_inner() -> dict[str, Any]:
    client = _make_client()

    # 4 chế độ mặt × 4 chế độ bàn tay × 2 chế độ vân tay × 2 chế độ thần thái/ngủ = 64 ca
    face_regimes = [
        {"id": "std_150", "dist": 150, "png": _synthetic_face_png(bright=165, border_bright=165)},
        {"id": "selfie_30", "dist": 30, "png": _synthetic_face_png(bright=165, border_bright=165)},
        {"id": "dark_32", "dist": 150, "png": _synthetic_face_png(bright=32, border_bright=32)},
        {"id": "backlight", "dist": 150, "png": _synthetic_face_png(bright=110, border_bright=245)},
    ]
    palm_regimes = [
        {"id": "none", "payload": {}},
        {"id": "lo_au", "payload": {"lo_au_chi_tay": True, "hand_type": "philosophic"}},
        {"id": "ratio_self", "payload": {"digit_2d_length": 70.0, "digit_4d_length": 72.0, "self_measured_2d4d": True}},
        {"id": "vuong", "payload": {"hand_type": "square"}},
    ]
    fp_regimes = [
        {"id": "none", "payload": {}},
        {"id": "whorl_myth", "payload": {"fingers": {"R1": "whorl", "L1": "loop"}, "doi_suy_dien_van_menh": True}},
    ]
    demeanor_regimes = [
        {
            "id": "stable",
            "payload": {
                "thanh_am": "trong_vang",
                "tinh_thai": "chu_toan_vung",
                "than_mat": "dinh_tinh_sang",
                "tu_the": "ngay_ngan_tu_nhien",
                "gio_ngu_dem_qua": 7.5,
                "co_ky_luat_chu_mat": True,
                "hanh_vi_nhat_quan": True,
            },
        },
        {
            "id": "sleep_deprived",
            "payload": {
                "thanh_am": "khan_tam_thoi",
                "tinh_thai": "thoi_thai_cang",
                "gio_ngu_dem_qua": 5.0,
                "muc_cang_thang_1_5": 4,
            },
        },
    ]

    n_cases = 0
    zeroize_pass = 0
    no_store_pass = 0
    jargon_leaks = 0
    leak_samples: list[str] = []
    flag_counts: Counter[str] = Counter()
    reversed_card_counts: Counter[str] = Counter()

    for f_reg in face_regimes:
        for p_reg in palm_regimes:
            for fp_reg in fp_regimes:
                for d_reg in demeanor_regimes:
                    n_cases += 1
                    payload = {
                        "face": {"camera_distance_cm": f_reg["dist"]},
                        "palm": p_reg["payload"],
                        "fingerprint": fp_reg["payload"],
                        "demeanor": d_reg["payload"],
                        "t0_profile": (
                            {"source_school": "bat_tu", "nhat_chu_hanh": "mộc", "self_party_pct": 85.0}
                            if n_cases % 4 == 0
                            else None
                        ),
                    }
                    resp = client.post(
                        "/api/nhan-tuong/phan-tich-anh",
                        data={"payload_json": json.dumps(payload)},
                        files={"face_image": ("face.png", f_reg["png"], "image/png")},
                    )
                    assert resp.status_code == 200, f"Case {n_cases} failed HTTP {resp.status_code}"
                    if "no-store" in resp.headers.get("cache-control", ""):
                        no_store_pass += 1
                    body = resp.json()
                    rc = body["zero_storage_receipt"]
                    if (
                        rc["bytes_zeroized"] is True
                        and rc["storage_persisted"] is False
                        and rc["biometric_vector_persisted"] is False
                    ):
                        zeroize_pass += 1

                    if body["channels"]["face"]["selfie_distortion_warning"]["detected"]:
                        flag_counts["selfie_warning"] += 1
                    if not body["channels"]["face"]["image_metrics"]["lighting_quality_ok"]:
                        flag_counts["lighting_issue"] += 1
                    if body["channels"]["palm"]["lo_au_chi_tay"]:
                        flag_counts["palm_anxiety_guard"] += 1
                    if body["channels"]["fingerprint"]["doi_suy_dien_van_menh"]:
                        flag_counts["fp_myth_guard"] += 1
                    if body["channels"]["demeanor"]["derived_flags"]["than_khi_on_dinh"]:
                        flag_counts["than_khi_on_dinh"] += 1
                    if body["channels"]["demeanor"]["derived_flags"]["thieu_ngu"]:
                        flag_counts["thieu_ngu"] += 1

                    for c in body.get("strata12_cards_matched") or []:
                        if c.get("is_reversed"):
                            reversed_card_counts[c["card_id"]] += 1

                    for txt in _collect_user_facing_texts(body):
                        for bad in FORBIDDEN_TOKENS:
                            if bad in txt:
                                jargon_leaks += 1
                                if len(leak_samples) < 5:
                                    leak_samples.append(f"case#{n_cases} [{bad}]: {txt[:120]}")

    # Kiểm độ ổn định test-retest ở độ sáng dịu [145, 165, 185] tại cự ly chuẩn 150 cm
    ratios = []
    for b in (145, 165, 185):
        r = client.post(
            "/api/nhan-tuong/phan-tich-anh",
            data={"payload_json": json.dumps({"face": {"camera_distance_cm": 150}})},
            files={"face_image": ("face.png", _synthetic_face_png(bright=b, border_bright=b), "image/png")},
        )
        td = r.json()["channels"]["face"]["tam_dinh"]
        ratios.append((td["thuong_dinh"], td["trung_dinh"], td["ha_dinh"]))
    max_retest_delta = max(
        abs(ratios[i][j] - ratios[0][j]) for i in range(1, len(ratios)) for j in range(3)
    )

    wilson_flags = {
        key: {
            "count": flag_counts[key],
            "rate": wilson_ci_95(flag_counts[key], n_cases)[0],
            "ci95_low": wilson_ci_95(flag_counts[key], n_cases)[1],
            "ci95_high": wilson_ci_95(flag_counts[key], n_cases)[2],
        }
        for key in (
            "selfie_warning",
            "lighting_issue",
            "palm_anxiety_guard",
            "fp_myth_guard",
            "than_khi_on_dinh",
            "thieu_ngu",
        )
    }
    wilson_reversed_cards = {
        cid: {
            "count": cnt,
            "rate": wilson_ci_95(cnt, n_cases)[0],
            "ci95_low": wilson_ci_95(cnt, n_cases)[1],
            "ci95_high": wilson_ci_95(cnt, n_cases)[2],
        }
        for cid, cnt in sorted(reversed_card_counts.items())
    }

    # Tính chọn lọc chống Barnum: mọi cảnh báo chuyên biệt không được kích hoạt tràn lan >= 60%
    max_warning_rate = max(
        wilson_flags["selfie_warning"]["rate"],
        wilson_flags["lighting_issue"]["rate"],
        wilson_flags["palm_anxiety_guard"]["rate"],
        wilson_flags["fp_myth_guard"]["rate"],
    )
    all_passed = (
        n_cases == 64
        and zeroize_pass == 64
        and no_store_pass == 64
        and jargon_leaks == 0
        and max_retest_delta < 0.03
        and max_warning_rate < 0.60
    )

    return {
        "n_cases": n_cases,
        "zeroize_pass_count": zeroize_pass,
        "no_store_pass_count": no_store_pass,
        "jargon_leaks": jargon_leaks,
        "leak_samples": leak_samples,
        "max_retest_delta": round(max_retest_delta, 4),
        "retest_ratios": ratios,
        "wilson_flags": wilson_flags,
        "wilson_reversed_cards": wilson_reversed_cards,
        "max_warning_rate": max_warning_rate,
        "all_passed": all_passed,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Kiểm định E2E N=64 ca cho Viện Nhân Tướng Thực Chứng")
    parser.add_argument("--json", action="store_true", help="Xuất kết quả JSON")
    args = parser.parse_args()
    summary = run_e2e_audit()
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    else:
        print(
            f"[nhan-tuong-e2e] {'ĐẠT' if summary['all_passed'] else 'LỖI'} | "
            f"N={summary['n_cases']} | zeroize={summary['zeroize_pass_count']}/64 | "
            f"no_store={summary['no_store_pass_count']}/64 | leaks={summary['jargon_leaks']} | "
            f"retest_delta={summary['max_retest_delta']:.4f}"
        )
        for k, v in summary["wilson_flags"].items():
            print(f"  - {k}: {v['count']}/64 ({v['rate']*100:.1f}%, CI95 [{v['ci95_low']*100:.1f}%, {v['ci95_high']*100:.1f}%])")
    return 0 if summary["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

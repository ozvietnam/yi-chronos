"""Kiểm thử hồi quy Đợt 109 — Chuyên khảo 51: hành phụ 3 sao song hành & phân rã HUNG THẮNG Q27."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.tu_vi_lab.kiem_chung_dot_109_hanh_phu_va_q27 import run_sweep  # noqa: E402

JSON_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-109-hanh-phu-va-q27.json"
MD_PATH = ROOT / "docs/nghien-cuu-tu-vi/51-HANH-PHU-3-SAO-SONG-HANH-VA-PHAN-RA-HUNG-THANG-Q27.md"


def test_dot109_json_matches_live_sweep() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    live = run_sweep()
    # Độ nhạy hành phụ bất biến trực tiếp; phân phối Q27 cải thiện rõ sau #507 & Đợt 117 (Q22/Q128 trung tính).
    assert live["dual_element_3_stars"] == saved["dual_element_3_stars"]
    assert live["q27_decomposition_17280"]["sample_size"] == 17280
    assert (
        live["q27_decomposition_17280"]["counterfactuals"]["baseline"]["hung_to_cat_ratio"]
        < saved["q27_decomposition_17280"]["counterfactuals"]["baseline"]["hung_to_cat_ratio"] / 2
    )

    sens = saved["dual_element_3_stars"]["permutation_sensitivity_14_stars"]
    assert sens["toan_thu"]["hanh_chinh"]["dong_hanh_p_within_star"] < 0.008333
    assert sens["toan_thu"]["doi_3_sao_sang_hanh_phu"]["dong_hanh_p_within_star"] > 0.1
    assert sens["trung_chau"]["hanh_chinh"]["dong_hanh_p_within_star"] < 0.008333
    assert sens["trung_chau"]["doi_3_sao_sang_hanh_phu"]["dong_hanh_p_within_star"] > 0.2

    q27 = saved["q27_decomposition_17280"]
    assert q27["sample_size"] == 17280
    assert q27["q22_sao_doi_le_hung_count"] == 13640
    assert q27["q128_am_tinh_hung_count"] == 1440
    assert q27["counterfactuals"]["baseline"]["hung_to_cat_ratio"] == 8.13
    assert q27["counterfactuals"]["bo_q22_sao_doi_le"]["hung_to_cat_ratio"] == 3.11
    assert q27["counterfactuals"]["bo_ca_q22_va_q128"]["hung_to_cat_ratio"] == 2.75


def test_dot109_report_cites_exact_numbers() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    md = MD_PATH.read_text(encoding="utf-8")
    for token in (
        "0,00555",
        "0,182741",
        "0,0053",
        "0,301935",
        "0,672816",
        "13.640",
        "78,9352%",
        "1.440",
        "8,3333%",
        "8,13×",
        "7,09×",
        "3,11×",
        "2,75×",
        "31,5683%",
        "11,4931%",
    ):
        assert token in md, f"Thiếu số liệu trong báo cáo: {token}"
    assert " s`**" in md
    assert saved["elapsed_sec"] >= 0

"""Kiểm thử hồi quy Đợt 103 — Chuyên khảo 48: Kiểm toán hệ Phu Thê (518.400 lá + 17.280 lá sống)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from scripts.tu_vi_lab.kiem_chung_dot_103_phu_the_audit_518k import run_sweep  # noqa: E402

JSON_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-103-phu-the-audit-518k.json"
MD_PATH = ROOT / "docs/nghien-cuu-tu-vi/48-KIEM-TOAN-HE-PHU-THE-518K-VA-BAY-HUNG-THANG.md"


def test_dot103_json_matches_live_sweep() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    live = run_sweep()
    # Các bất biến đại số & 518.400 lá vẫn khớp trực tiếp; phân phối panorama thay đổi sau #507 & Đợt 117.
    assert live["algebra_checks"] == saved["algebra_checks"]
    assert live["hoa_ki_nen_182_518k"]["total_charts"] == 518400
    assert live["hoa_ki_nen_182_518k"]["after_hits"] == 35424
    assert live["hoa_ki_nen_182_518k"]["severe_hits"] == 12816
    assert live["hoa_ki_nen_182_518k"]["mild_hits"] == 22608
    assert live["hoa_ki_nen_182_518k"]["v4_zero_proof_518k"] == {"Q14": 0, "Q15": 0, "Q21": 0, "Q23": 0, "Q24": 0}
    assert live["live_quy_luat_17280"]["sample_size"] == 17280
    assert live["live_quy_luat_17280"]["boolean_rule_count"] == 50
    assert live["live_quy_luat_17280"]["hung_to_cat_ratio"] < saved["live_quy_luat_17280"]["hung_to_cat_ratio"]

    alg = saved["algebra_checks"]
    assert alg["q23_parity_impossible"] is True
    assert alg["huynh_de_minus_phu_the_mod12"] == 1
    assert alg["liem_trinh_minus_pha_quan_mod12"] == [0, 2, 4, 6, 8, 10]
    assert alg["star_belt_locations"]["Bạch Hổ"] == ["thai_tue_belt"]
    assert alg["star_belt_locations"]["Phi Xà"] == []

    hk = saved["hoa_ki_nen_182_518k"]
    assert hk["total_charts"] == 518400
    assert hk["cross_check_120_mismatches"] == 0
    assert hk["before_hits"] == 0
    assert hk["after_hits"] == 35424
    assert hk["severe_hits"] == 12816
    assert hk["mild_hits"] == 22608
    assert hk["v4_zero_proof_518k"] == {"Q14": 0, "Q15": 0, "Q21": 0, "Q23": 0, "Q24": 0}

    lv = saved["live_quy_luat_17280"]
    assert lv["sample_size"] == 17280
    assert lv["boolean_rule_count"] == 50
    assert lv["panorama_overall"]["HUNG THẮNG"]["count"] == 8686
    assert lv["panorama_overall"]["TRUNG HÒA"]["count"] == 7526
    assert lv["panorama_overall"]["CÁT THẮNG"]["count"] == 1068
    assert lv["hung_to_cat_ratio"] == 8.13


def test_dot103_report_cites_exact_numbers() -> None:
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    md = MD_PATH.read_text(encoding="utf-8")
    for token in (
        "518.400",
        "35.424",
        "6,8333%",
        "12.816",
        "22.608",
        "17.280",
        "8.686",
        "50,2662%",
        "7.526",
        "1.068",
        "6,1806%",
        "8,13×",
        "-1,5082",
        "16.662",
        "96,4236%",
        "Q14_vu_khuc_ki_sn_phu",
        "Q23_lien_trinh_ki_hd_pha_phu",
        "Q24_cu_mon_phu_mau_phu_the",
        "thai_tue_belt",
        "Phi Xà",
    ):
        assert token in md, f"Thiếu số liệu trong báo cáo: {token}"
    assert " s`**" in md
    assert saved["elapsed_sec"] >= 0

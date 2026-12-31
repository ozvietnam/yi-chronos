"""Kiểm thử khóa hồi quy Đợt 182: 216.000 bộ ba Xông Đất & giải phẫu năm Đinh Mùi 2027."""
from __future__ import annotations

import json
import re
from pathlib import Path

from engine.phong_thuy.xong_dat import evaluate_xong_dat_pair
from scripts.phong_thuy_lab.kiem_chung_xong_dat_216k import run_all

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "docs/nghien-cuu-tet-2027/so-lieu-xong-dat-216k.json"
DOC_PATH = ROOT / "docs/nghien-cuu-tet-2027/06-GIAI-PHAU-216000-BO-BA-XONG-DAT-VA-DINH-MUI-2027.md"


def test_xong_dat_216k_artifact_matches_live():
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    live = run_all(write=False)
    assert saved == live

    u = live["universe_60x60x60"]
    assert u["total_triples"] == 216000
    assert u["unique_no_clash_per_year"] == [3025]
    assert u["total_uu_tien_cao"] == 31888
    assert u["uu_tien_per_year_min"] == 482
    assert u["uu_tien_per_year_max"] == 568

    y = live["year_2027_dinh_mui"]
    assert y["band_counts"] == {
        "kha_hoa": 1417,
        "nen_tranh_xung": 575,
        "trung_binh_hoac_luu_y": 1060,
        "uu_tien_cao": 548,
    }
    assert y["component_breakdown"]["chi"]["abs_share_pct"] == 46.47
    assert y["component_breakdown"]["nap_am"]["abs_share_pct"] == 43.24
    assert y["component_breakdown"]["can"]["abs_share_pct"] == 10.29
    assert y["symmetry_host_guest_1770_unordered_pairs"]["asymmetric_pairs"] == 1440
    assert y["symmetry_host_guest_1770_unordered_pairs"]["diff_gt_1"] == 0
    assert y["uu_tien_cao_hidden_flags"]["khach_tuat_hinh_mui"] == 38
    assert y["uu_tien_cao_hidden_flags"]["tam_hinh_du_3_suu_mui_tuat"] == 3
    assert y["uu_tien_cao_hidden_flags"]["khach_pham_truc_thai_tue_mui"] == 21
    assert y["top_10_guests_by_host_coverage"][0] == {
        "can_chi": "Nhâm Ngọ",
        "hosts_uu_tien_cao": 48,
        "pct_of_60": 80.0,
    }
    assert y["zero_uu_tien_guests_count"] == 18

    # Kiểm độc lập trung bình mọi 60 chủ nhà năm 2027 đều bằng 58/60
    for hy in range(1964, 2024):
        s = sum(evaluate_xong_dat_pair(hy, gy, target_year=2027)["total_score"] for gy in range(1964, 2024))
        assert s == 58


def test_xong_dat_216k_doc_clean():
    txt = DOC_PATH.read_text(encoding="utf-8")
    assert "$" not in txt
    assert "***" not in txt
    assert "dân số" not in txt.lower()
    # Không có * lồng trong **...**
    for ln in txt.splitlines():
        if "**" in ln:
            bolds = re.findall(r"\*\*([^*]+)\*\*", ln)
            for b in bolds:
                assert "*" not in b, f"Nested star in: {ln}"
    assert txt.endswith("\n") and not txt.endswith("\n\n")

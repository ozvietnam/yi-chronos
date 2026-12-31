"""Kiểm thử khóa hồi quy Đợt 187: 64 quẻ Kinh Phòng × 60 Nhật Thần & 4.096 cặp biến quẻ."""
from __future__ import annotations

import json
import re
from pathlib import Path

from scripts.luc_hao_lab.kiem_chung_luc_hao_64x60 import run_all

ROOT = Path(__file__).resolve().parents[1]
JSON_PATH = ROOT / "docs/nghien-cuu-luc-hao-mai-hoa-lien-hoa/so-lieu-luc-hao-64x60.json"
DOC_PATH = ROOT / "docs/nghien-cuu-luc-hao-mai-hoa-lien-hoa/02-GIAI-PHAU-64-QUE-KINH-PHONG-3840-BAN-VA-TUAN-KHONG.md"
README_PATH = ROOT / "docs/nghien-cuu-luc-hao-mai-hoa-lien-hoa/README.md"


def test_luc_hao_64x60_artifact_matches_live():
    saved = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    live = run_all(write=False)
    assert saved == live

    h = live["hexagrams_64"]
    assert h["branch_chi2_df11"] == 0.0
    assert h["shih_equals_ying_count"] == 0
    assert h["luc_than_counts_384"] == {
        "Huynh Đệ": 92,
        "Phụ Mẫu": 82,
        "Tử Tôn": 58,
        "Thê Tài": 74,
        "Quan Quỷ": 78,
    }

    p = live["phuc_than_completeness"]
    assert p["full_5_of_5_visible"] == 20
    assert p["missing_1_or_more"] == 44
    assert p["two_missing_count"] == 12
    assert p["pure_hexagrams_missing_count"] == 0
    assert p["after_phuc_than_full_5_of_5"] == 64
    assert p["still_missing_after_phuc_count"] == 0

    t = live["tuan_khong_64x60"]
    assert t["total_charts"] == 3840
    assert t["shih_void_count"] == 640
    assert t["ying_void_count"] == 640
    assert t["both_shih_ying_void_count"] == 80
    assert t["any_line_void_count"] == 3060
    assert t["void_lines_per_chart_hist"] == {"0": 780, "1": 2280, "2": 780}

    tr = live["transition_64x64_exact"]
    assert tr["total_pairs"] == 4096
    assert tr["prob_mass_sum"] == 1.0
    assert tr["expected_moving_lines"] == 1.5


def test_luc_hao_docs_clean_and_links_valid():
    for path in (DOC_PATH, README_PATH):
        txt = path.read_text(encoding="utf-8")
        assert "$" not in txt
        assert "***" not in txt
        assert "dân số" not in txt.lower()
        for bold in re.findall(r"\*\*([^*]+)\*\*", txt):
            assert "*" not in bold, bold
        for m in re.findall(r"\]\(([^)]+)\)", txt):
            assert (path.parent / m).resolve().exists(), (path, m)
        assert txt.endswith("\n") and not txt.endswith("\n\n")

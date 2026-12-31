"""Kiểm thử Đợt 194: tái lập trọn vẹn số liệu Liên Hoa Độn Pháp 192/384."""

from __future__ import annotations

import json
import re
from pathlib import Path

from scripts.luc_hao_lab.kiem_chung_lien_hoa_192 import OUT_JSON, run_all

ROOT = Path(__file__).resolve().parents[1]
DOC_PATH = ROOT / "docs" / "nghien-cuu-luc-hao-mai-hoa-lien-hoa" / "04-GIAI-PHAU-LIEN-HOA-DON-PHAP-192-VA-384-CHUOI-KTS.md"


def test_lien_hoa_192_json_matches_live_engine() -> None:
    saved = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    live = run_all(write=False)
    assert saved == live

    assert live["scope"]["reachable_seeds"] == 192
    assert live["scope"]["math_triples_8x8x6"] == 384
    assert live["scope"]["parity_holds_all_192"] is True
    assert live["completion"]["reachable_192"] == {"true": 192}
    assert live["completion"]["math_384_by_dot"] == {"true_dot_1": 128, "true_dot_2": 128, "true_dot_3": 128}
    assert live["menh_cung_ho_quai"]["both_ta_192"] == 0
    assert live["menh_cung_ho_quai"]["both_ta_384"] == 0
    assert live["menh_cung_ho_quai"]["tq_over_pc_ratio_192"] == 6.2
    assert live["menh_cung_ho_quai"]["tq_over_pc_ratio_384"] == 5.0
    assert live["dead_branches"]["marriage_doc_than_tu_hanh_count_192"] == 0
    assert live["domain_base_rates_192"]["all_domains_gender_identical"] is True
    assert live["domain_base_rates_192"]["nam"]["ls.marriage"]["Bất thành / bất thường"] == 101


def test_lien_hoa_192_doc_clean_and_links_valid() -> None:
    text = DOC_PATH.read_text(encoding="utf-8")
    assert "$" not in text
    assert "***" not in text
    assert "dân số" not in text.lower()
    for idx, line in enumerate(text.splitlines(), 1):
        assert line.count("`") % 2 == 0, f"L{idx}: odd backticks"
        assert line.count("**") % 2 == 0, f"L{idx}: odd **"
    for m in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", text):
        rel = m.group(1)
        if not rel.startswith("http"):
            assert (DOC_PATH.parent / rel).resolve().exists(), f"Broken link: {rel}"
    for m in re.finditer(r"`((?:engine|scripts|tests)/[^`:\s]+)(?::\d+(?:-\d+)?)?`", text):
        assert (ROOT / m.group(1)).exists(), f"Missing path: {m.group(1)}"

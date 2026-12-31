"""Kiểm thử Đợt 204: tái lập số liệu va chạm/Tam Truyền Đại Lục Nhâm 720 & Thái Ất 360 năm."""

from __future__ import annotations

import json
import re
from pathlib import Path

from scripts.tam_thuc_lab.kiem_chung_tam_thuc_dot2 import OUT_JSON, run_all

ROOT = Path(__file__).resolve().parents[1]
DOC_PATH = ROOT / "docs" / "nghien-cuu-tam-thuc" / "02-GIAI-PHAU-THAI-AT-360-NAM-VA-DAI-LUC-NHAM-720-SO-TRUYEN.md"


def test_tam_thuc_dot2_json_matches_live_engine() -> None:
    saved = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    live = run_all(write=False)
    assert saved == live

    dln = live["dai_luc_nham_720"]
    assert dln["unique_signatures"] == 623
    assert dln["signature_multiplicity"] == {"1": 526, "2": 97}
    assert dln["so_truyen_invariant_all_12_nguyet_tuong"] is True
    assert dln["so_truyen"]["max"] == {"chi": "Tỵ", "count": 84, "pct": 11.67}
    assert dln["so_truyen"]["min"] == {"chi": "Mùi", "count": 46, "pct": 6.39}
    assert dln["trung_truyen"]["ratio"] == 3.4
    assert dln["mat_truyen"]["ratio"] == 2.5

    ta = live["thai_at_360"]
    assert ta["exact_5x_72"] is True
    assert ta["tuong_quan_360"]["Chủ > Khách"] == 180
    assert ta["tuong_quan_360"]["Khách > Chủ"] == 155
    assert ta["tuong_quan_360"]["Chủ = Khách (hòa)"] == 25
    assert ta["snapshot_2027"]["cuc_72"] == 56
    assert ta["snapshot_2027"]["dinh_toan"] == 22


def test_tam_thuc_dot2_doc_and_readme_clean() -> None:
    for path in (DOC_PATH, DOC_PATH.parent / "README.md"):
        text = path.read_text(encoding="utf-8")
        assert "$" not in text
        assert "***" not in text
        assert "dân số" not in text.lower()
        for idx, line in enumerate(text.splitlines(), 1):
            s = re.sub(r"`[^`]*`", "", line)
            parts = s.split("**")
            assert len(parts) % 2 == 1, f"{path.name}:{idx}: odd **"
            for j in range(1, len(parts), 2):
                assert "*" not in parts[j], f"{path.name}:{idx}: nested * in {parts[j]!r}"
            assert line.count("`") % 2 == 0, f"{path.name}:{idx}: odd backtick"
        for m in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", text):
            rel = m.group(1)
            if not rel.startswith("http"):
                assert (path.parent / rel).resolve().exists(), f"{path.name}: broken {rel}"
        for m in re.finditer(r"`((?:engine|scripts|tests)/[^`:\s]+)`", text):
            assert (ROOT / m.group(1)).exists(), f"{path.name}: missing {m.group(1)}"

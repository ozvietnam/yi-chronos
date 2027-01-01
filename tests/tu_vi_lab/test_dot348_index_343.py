"""Kiểm thử Đợt 348: Tổng Mục Lục Mục 24 (Mốc `343` PR, Chống Đoạn kiến `80/91`, `GIU = {}`)."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INDEX_PATH = ROOT / "docs/nghien-cuu-tu-vi/00-TONG-MUC-LUC-30-DOT.md"


def test_master_index_section_24_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    marker = "## 24. Mốc `343` PR"
    assert marker in txt
    sec24 = txt[txt.index(marker):]

    for tok in (
        "#1659", "babe06f7c",
        "#1662", "9edcd2f2d",
        "#1669", "2de66bb4d",
        "#1671", "ed1fa9d83",
        "#1672", "61941d633",
        "#1673", "bec64ac52",
        "#1675", "63ab60948",
        "#1680", "48cf25aa0",
        "#1681", "6b719d740",
        "#1684", "3df129e31",
        "#1685", "34d24d034",
        "#1686", "321f69e51",
        "#1697", "27578a4d7",
        "#1698", "bafceb2dc",
        "#1701", "b0b345cd3",
        "80/91 (87.9%)",
        "chua_ro=15", "nguoc=31", "so_dem=19", "di_kem=11",
    ):
        assert tok in sec24, f"Thiếu mốc trong Mục 24: {tok}"

    for num in ("343", "328", "15", "85", "47", "831", "235", "35", "63", "31"):
        assert re.search(rf"(?<![0-9a-f]){num}(?![0-9a-f])", sec24), f"Thiếu số {num} trong Mục 24"

    gk = json.loads((ROOT / "data/tu_vi/goc_khi.json").read_text(encoding="utf-8"))
    khong_dan = gk["khong_dan"]["so"]
    assert len(khong_dan) == 76
    assert sum(1 for x in khong_dan if x["vi"] == "chua_ro") == 15
    assert (ROOT / "engine/tu_vi/holistic_verifier.py").exists()
    assert (ROOT / "client/webapp/src/components/HolisticTuViPanel.vue").exists()
    assert (ROOT / "scripts/tu_vi_lab/do_holistic_cohort_100.py").exists()

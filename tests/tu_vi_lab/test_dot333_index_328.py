"""Kiểm thử Đợt 333: Tổng Mục Lục Mục 23 (Mốc `328` PR, `85` chuyên khảo, `63/63` Định Lý Gốc, `235` PDF Docker)."""
from __future__ import annotations

import collections
import importlib.util
import json
import re
from pathlib import Path

from engine.tinh_hoa.dinh_ly_goc import doc_dinh_ly_goc
from engine.tinh_hoa.hinh_tuong_hien_dai import doc_hinh_tuong_hien_dai

ROOT = Path(__file__).resolve().parents[2]
INDEX_PATH = ROOT / "docs/nghien-cuu-tu-vi/00-TONG-MUC-LUC-30-DOT.md"


def _load_embedded_helper():
    spec = importlib.util.spec_from_file_location(
        "test_published_pdf_embedded",
        ROOT / "tests/test_published_pdf_embedded.py",
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_master_index_section_23_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    marker = "## 23. Mốc `328` PR"
    assert marker in txt
    sec23_start = txt.index(marker)
    sec23_end = txt.index("## 24.", sec23_start) if "## 24." in txt[sec23_start:] else len(txt)
    sec23 = txt[sec23_start:sec23_end]

    for tok in (
        "#1635", "0b022f4bc",
        "#1638", "118399803",
        "#1644", "9508a6f4d",
        "#1645", "7aab32fbc",
        "#1646", "85e831c8b",
        "#1648", "3537f6bd0",
        "17.852.458 B",
        "63/63", "31/31",
        "chua_ro=15", "nguoc=31", "so_dem=19", "di_kem=11",
    ):
        assert tok in sec23, f"Thiếu mốc trong Mục 23: {tok}"

    for num in ("328", "85", "47", "831", "235", "35", "24", "39", "14", "76"):
        assert re.search(rf"(?<![0-9a-f]){num}(?![0-9a-f])", sec23), f"Thiếu số nguyên độc lập {num} trong Mục 23"

    chuyen_khao = sorted(
        p.name for p in (ROOT / "docs/nghien-cuu-tu-vi").glob("[0-9]*-*.md")
        if re.match(r"^(?!00-)[0-9]{2,3}-", p.name)
    )
    assert len(chuyen_khao) >= 85

    ds = doc_dinh_ly_goc()
    assert len(ds) >= 63
    cnt = collections.Counter(d.get("mon") or "Tử Vi" for d in ds)
    assert len(cnt) >= 14 and min(cnt.values()) >= 3, cnt
    assert cnt["Tử Vi"] >= 24
    assert len(ds) - cnt["Tử Vi"] >= 39

    ht = doc_hinh_tuong_hien_dai()
    assert len(ht["chinh_tinh"]) == 14
    assert len(ht["phu_tinh_bien_so"]) == 13
    assert len(ht["cap_truc"]) == 4

    gk = json.loads((ROOT / "data/tu_vi/goc_khi.json").read_text(encoding="utf-8"))
    khong_dan = gk["khong_dan"]["so"]
    assert len(khong_dan) <= 76
    assert sum(1 for x in khong_dan if x["vi"] == "chua_ro") <= 15
    assert sum(1 for x in khong_dan if x["vi"] == "nguoc") == 31
    assert sum(1 for x in khong_dan if x["vi"] == "so_dem") == 19
    assert sum(1 for x in khong_dan if x["vi"] == "di_kem") == 11

    mod = _load_embedded_helper()
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert len(mod._extract_embedded_pdf_copies(dockerfile)) >= 235
    assert mod._count_stage2_layers(dockerfile) <= 50

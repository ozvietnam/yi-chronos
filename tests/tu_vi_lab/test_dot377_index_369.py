"""Kiểm thử Đợt 377: Tổng Mục Lục Mục 27 (Mốc `369` PR, `269` PDF Docker, `GIU = {}`)."""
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


def test_master_index_section_27_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    assert "chờ ci" not in txt.lower()
    marker = "## 27. Mốc `369` PR"
    assert marker in txt
    sec27_start = txt.index(marker)
    sec27_end = txt.index("## 28.", sec27_start) if "## 28." in txt[sec27_start:] else len(txt)
    sec27 = txt[sec27_start:sec27_end]

    for tok in (
        "#1778", "a832d9abf",
        "#1780", "4ba15be56",
        "#1782", "c2e8d0b29",
        "#1783", "9d4457fd1",
        "#1786", "7c2f12998",
        "#1797", "715ed9770",
        "#1799", "f42fd55d6",
        "#1800", "7c496ce2c",
        "#1802", "2203e0a50",
        "63/63", "31/31", "17.852.458", "GIU = {}",
        "chua_ro=15", "nguoc=31", "so_dem=19", "di_kem=11",
    ):
        assert tok in sec27, f"Thiếu mốc trong Mục 27: {tok}"

    for num in ("369", "360", "9", "85", "47", "831", "269", "35"):
        assert re.search(rf"(?<![0-9a-f]){num}(?![0-9a-f])", sec27), f"Thiếu số {num} trong Mục 27"

    chuyen_khao = sorted(
        p.name for p in (ROOT / "docs/nghien-cuu-tu-vi").glob("[0-9]*-*.md")
        if re.match(r"^(?!00-)[0-9]{2,3}-", p.name)
    )
    assert len(chuyen_khao) >= 85

    ds = doc_dinh_ly_goc()
    assert len(ds) >= 63
    cnt = collections.Counter(d.get("mon") or "Tử Vi" for d in ds)
    assert len(cnt) >= 14 and min(cnt.values()) >= 3, cnt

    ht = doc_hinh_tuong_hien_dai()
    assert len(ht["chinh_tinh"]) == 14
    assert len(ht["phu_tinh_bien_so"]) == 13
    assert len(ht["cap_truc"]) == 4

    gk = json.loads((ROOT / "data/tu_vi/goc_khi.json").read_text(encoding="utf-8"))
    khong_dan = gk["khong_dan"]["so"]
    assert len(khong_dan) == 76
    assert sum(1 for x in khong_dan if x["vi"] == "chua_ro") == 15
    assert sum(1 for x in khong_dan if x["vi"] == "nguoc") == 31
    assert sum(1 for x in khong_dan if x["vi"] == "so_dem") == 19
    assert sum(1 for x in khong_dan if x["vi"] == "di_kem") == 11

    mod = _load_embedded_helper()
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert len(mod._extract_embedded_pdf_copies(dockerfile)) >= 269
    assert mod._count_stage2_layers(dockerfile) <= 50

    giu_spec = importlib.util.spec_from_file_location(
        "test_cong_tu_vi_co_nguoi_goi",
        ROOT / "tests/test_cong_tu_vi_co_nguoi_goi.py",
    )
    assert giu_spec and giu_spec.loader
    giu_mod = importlib.util.module_from_spec(giu_spec)
    giu_spec.loader.exec_module(giu_mod)
    assert giu_mod.GIU == {}

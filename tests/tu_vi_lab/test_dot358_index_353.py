"""Kiểm thử Đợt 358: Tổng Mục Lục Mục 25 (Mốc `353` PR, `257` PDF Docker, nền `n=1000`, `GIU = {}`)."""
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


def test_master_index_section_25_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    assert "chờ ci" not in txt.lower()
    marker = "## 25. Mốc `353` PR"
    assert marker in txt
    sec25_start = txt.index(marker)
    sec25_end = txt.index("## 26.", sec25_start) if "## 26." in txt[sec25_start:] else len(txt)
    sec25 = txt[sec25_start:sec25_end]

    for tok in (
        "#1713", "59d03bf15",
        "#1715", "bd780c74b",
        "#1721", "d7e422318",
        "#1728", "581a4217e",
        "#1734", "d165412f4",
        "#1737", "65f8294c6",
        "#1742", "5211e4f26",
        "#1743", "2fb0bef20",
        "#1744", "ff11e7d84",
        "#1747", "dbf01e922",
        "default_none_for_cast_105.85E_display",
        "mean_thanh_ratio=0.5929",
        "counterbalance_pct=90.8%",
        "chua_ro=15", "nguoc=31", "so_dem=19", "di_kem=11",
    ):
        assert tok in sec25, f"Thiếu mốc trong Mục 25: {tok}"

    for num in ("353", "343", "10", "85", "47", "831", "257", "35", "63", "31", "1000"):
        assert re.search(rf"(?<![0-9a-f]){num}(?![0-9a-f])", sec25), f"Thiếu số {num} trong Mục 25"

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
    assert len(khong_dan) <= 76
    assert sum(1 for x in khong_dan if x["vi"] == "chua_ro") <= 15
    assert sum(1 for x in khong_dan if x["vi"] == "nguoc") == 31
    assert sum(1 for x in khong_dan if x["vi"] == "so_dem") == 19
    assert sum(1 for x in khong_dan if x["vi"] == "di_kem") == 11

    mod = _load_embedded_helper()
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert len(mod._extract_embedded_pdf_copies(dockerfile)) >= 257
    assert mod._count_stage2_layers(dockerfile) <= 50

    giu_spec = importlib.util.spec_from_file_location(
        "test_cong_tu_vi_co_nguoi_goi",
        ROOT / "tests/test_cong_tu_vi_co_nguoi_goi.py",
    )
    assert giu_spec and giu_spec.loader
    giu_mod = importlib.util.module_from_spec(giu_spec)
    giu_spec.loader.exec_module(giu_mod)
    assert giu_mod.GIU == {}

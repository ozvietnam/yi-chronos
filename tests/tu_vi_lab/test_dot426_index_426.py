"""Kiểm thử Mục 32 Tổng Mục Lục (Mốc `426` PR, `goc_khi.json` `76→71`, `chua_ro` `15→10`)."""
from __future__ import annotations

import collections
import importlib.util
import json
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


def test_master_index_section_32_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    assert "chờ ci" not in txt.lower()
    marker = "## 32. Mốc `426` PR"
    assert txt.count(marker) == 1
    sec32_start = txt.index(marker)
    sec32_end = txt.index("## 33.", sec32_start) if "## 33." in txt[sec32_start:] else len(txt)
    sec32 = txt[sec32_start:sec32_end]

    for tok in (
        "#1915", "1baee2d74",
        "#1916", "470709592",
        "#1918", "5e59055c3",
        "#1919", "b27036a81",
        "#1920", "e5608b9a6",
        "#1924", "3597ece06",
        "#1927", "2fabb9ad1",
        "#1928", "9a38e12e9",
        "#1929", "0725a1592",
        "#1933", "cfa1112e8",
        "chua_ro=10",
        "`71`",
    ):
        assert tok in sec32, f"Missing token {tok!r} in Section 32"

    pe = _load_embedded_helper()
    df_txt = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert len(pe._extract_embedded_pdf_copies(df_txt)) >= 291
    assert pe._count_stage2_layers(df_txt) <= 50

    theorems = doc_dinh_ly_goc()
    assert len(theorems) >= 63
    cnt = collections.Counter(d.get("mon") or "Tử Vi" for d in theorems)
    assert len(cnt) >= 14 and min(cnt.values()) >= 3, cnt

    modern = doc_hinh_tuong_hien_dai()
    assert len(modern["chinh_tinh"]) == 14
    assert len(modern["phu_tinh_bien_so"]) == 13
    assert len(modern["cap_truc"]) == 4

    gk = json.loads((ROOT / "data/tu_vi/goc_khi.json").read_text(encoding="utf-8"))
    khong_dan = gk["khong_dan"]["so"]
    assert len(khong_dan) <= 71
    assert sum(1 for x in khong_dan if x["vi"] == "chua_ro") <= 10
    assert sum(1 for x in khong_dan if x["vi"] == "nguoc") == 31
    assert sum(1 for x in khong_dan if x["vi"] == "so_dem") == 19
    assert sum(1 for x in khong_dan if x["vi"] == "di_kem") == 11

    giu_spec = importlib.util.spec_from_file_location(
        "test_cong_tu_vi_co_nguoi_goi",
        ROOT / "tests/test_cong_tu_vi_co_nguoi_goi.py",
    )
    assert giu_spec and giu_spec.loader
    giu_mod = importlib.util.module_from_spec(giu_spec)
    giu_spec.loader.exec_module(giu_mod)
    assert giu_mod.GIU == {}

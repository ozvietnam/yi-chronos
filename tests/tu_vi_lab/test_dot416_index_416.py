"""Kiểm thử Mục 31 Tổng Mục Lục (Mốc `416` PR, `291` PDF Docker, `0` `.exception()` & `0` `traceback.*`)."""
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


def test_master_index_section_31_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    assert "chờ ci" not in txt.lower()
    marker = "## 31. Mốc `416` PR"
    assert txt.count(marker) == 1
    sec31_start = txt.index(marker)
    sec31_end = txt.index("## 32.", sec31_start) if "## 32." in txt[sec31_start:] else len(txt)
    sec31 = txt[sec31_start:sec31_end]

    for tok in (
        "#1876", "8a7668ec8",
        "#1882", "97c56b8a2",
        "#1884", "0064a9012",
        "#1885", "2c886f30f",
        "#1888", "a7145c04b",
        "#1890", "4e334b41b",
        "#1896", "4cf08dcd5",
        "#1897", "d60a698ea",
        "#1898", "801f2bb38",
        "#1899", "0b32cdcf1",
        "#1901", "33898ee58",
        "#1905", "2f3562651",
        "#1907", "6de8c27f0",
        "#1908", "405261990",
        "#1909", "b82c07386",
        "#1911", "9311acf7a",
        "`291` PDF công cộng",
        "`35` layer Stage 2",
        "test_repo_zero_exception_logging.py",
        "test_repo_zero_traceback.py",
    ):
        assert tok in sec31, f"Missing token {tok!r} in Section 31"

    pe = _load_embedded_helper()
    df_txt = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert len(pe._extract_embedded_pdf_copies(df_txt)) >= 291
    assert pe._count_stage2_layers(df_txt) <= 50

    theorems = doc_dinh_ly_goc()
    assert len(theorems) >= 63
    cnt = collections.Counter(d.get("mon") or "Tử Vi" for d in theorems)
    assert len(cnt) >= 14 and min(cnt.values()) >= 3, cnt
    with_parens = [t["id"] for t in theorems if "(" in t["ten"] or ")" in t["ten"]]
    assert with_parens == ["tu_hoa_tong_khong"]

    modern = doc_hinh_tuong_hien_dai()
    assert len(modern["chinh_tinh"]) == 14
    assert len(modern["phu_tinh_bien_so"]) == 13
    assert len(modern["cap_truc"]) == 4

    gk = json.loads((ROOT / "data/tu_vi/goc_khi.json").read_text(encoding="utf-8"))
    khong_dan = gk["khong_dan"]["so"]
    assert len(khong_dan) == 76
    assert sum(1 for x in khong_dan if x["vi"] == "chua_ro") == 15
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

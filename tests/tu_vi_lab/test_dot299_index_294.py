"""Kiểm thử Đợt 299: Tổng Mục Lục Mục 18 (`294` PR, `211` PDF Docker, khóa kín race/`!res.ok` toàn bộ màn hình Tử Vi)."""
from __future__ import annotations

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


def test_master_index_section_18_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    marker = "## 18. Mốc `294` PR"
    assert marker in txt
    sec18_start = txt.index(marker)
    sec18_end = txt.index("## 19.", sec18_start) if "## 19." in txt[sec18_start:] else len(txt)
    sec18 = txt[sec18_start:sec18_end]
    for tok in (
        "294", "85", "47", "831", "17.852.458 B", "211", "35",
        "#1506", "430bf7b12",
        "#1522", "5def3b253",
        "#1529", "bcd8ed149",
        "#1535", "7976d7dc7",
        "#1536", "9ca055724",
        "#1537", "9dc9d5d70",
        "#1538", "401c45a8e",
        "#1540", "256574a74",
        "42/42", "31/31",
    ):
        assert tok in sec18, f"Thiếu mốc trong Mục 18: {tok}"

    ds = doc_dinh_ly_goc()
    assert len(ds) >= 42
    ht = doc_hinh_tuong_hien_dai()
    assert len(ht["chinh_tinh"]) + len(ht["phu_tinh_bien_so"]) + len(ht["cap_truc"]) == 31

    gk = json.loads((ROOT / "data/tu_vi/goc_khi.json").read_text(encoding="utf-8"))
    khong_dan = gk["khong_dan"]["so"]
    assert len(khong_dan) <= 76
    assert sum(1 for x in khong_dan if x["vi"] == "chua_ro") <= 15

    mod = _load_embedded_helper()
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert len(mod._extract_embedded_pdf_copies(dockerfile)) >= 211
    assert mod._count_stage2_layers(dockerfile) <= 50

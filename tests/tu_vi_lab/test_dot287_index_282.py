"""Kiểm thử Đợt 287: Tổng Mục Lục Mục 16 (`282` PR, `42` Định Lý Gốc, `189` PDF Docker)."""
from __future__ import annotations

import importlib.util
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


def test_master_index_section_16_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    marker = "## 16. Mốc `282` PR"
    assert marker in txt
    sec16_start = txt.index(marker)
    sec16_end = txt.index("## 17.", sec16_start) if "## 17." in txt[sec16_start:] else len(txt)
    sec16 = txt[sec16_start:sec16_end]
    for tok in (
        "282", "85", "47", "831", "17.852.458 B", "189", "35",
        "#1429", "bff98a483",
        "#1423", "4956c42ac",
        "#1437", "c20a91476",
        "#1447", "0b57bb0d0",
        "#1455", "ea22d3e35",
        "#1458", "c60d029f6",
        "42", "31/31",
    ):
        assert tok in sec16, f"Thiếu mốc trong Mục 16: {tok}"

    assert len(doc_dinh_ly_goc()) == 42
    ht = doc_hinh_tuong_hien_dai()
    assert len(ht["chinh_tinh"]) + len(ht["phu_tinh_bien_so"]) + len(ht["cap_truc"]) == 31

    mod = _load_embedded_helper()
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert len(mod._extract_embedded_pdf_copies(dockerfile)) >= 189
    assert mod._count_stage2_layers(dockerfile) <= 50

"""Kiểm thử Đợt 307: Tổng Mục Lục Mục 19 (Mốc `302` PR, `50/50` Định Lý Gốc `14` môn `>= 2`, `217` PDF Docker)."""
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


def test_master_index_section_19_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    marker = "## 19. Mốc `302` PR"
    assert marker in txt
    sec19_start = txt.index(marker)
    sec19_end = txt.index("## 20.", sec19_start) if "## 20." in txt[sec19_start:] else len(txt)
    sec19 = txt[sec19_start:sec19_end]
    for tok in (
        "302", "85", "47", "831", "17.852.458 B", "217", "35",
        "#1549", "e0b76a7d5",
        "#1550", "78ed26c3a",
        "#1552", "52e1d9bed",
        "#1553", "e5c7f0ea0",
        "#1557", "a35be4282",
        "#1563", "fad92d3a2",
        "#1564", "d28ad8b76",
        "#1565", "24c1e808a",
        "50/50", "31/31",
    ):
        assert tok in sec19, f"Thiếu mốc trong Mục 19: {tok}"

    ds = doc_dinh_ly_goc()
    assert len(ds) >= 50
    cnt = collections.Counter(d.get("mon") or "Tử Vi" for d in ds)
    assert len(cnt) == 14 and min(cnt.values()) >= 2, cnt

    ht = doc_hinh_tuong_hien_dai()
    assert len(ht["chinh_tinh"]) + len(ht["phu_tinh_bien_so"]) + len(ht["cap_truc"]) == 31

    gk = json.loads((ROOT / "data/tu_vi/goc_khi.json").read_text(encoding="utf-8"))
    khong_dan = gk["khong_dan"]["so"]
    assert len(khong_dan) == 76
    assert sum(1 for x in khong_dan if x["vi"] == "chua_ro") == 15
    assert sum(1 for x in khong_dan if x["vi"] == "nguoc") == 31
    assert sum(1 for x in khong_dan if x["vi"] == "so_dem") == 19
    assert sum(1 for x in khong_dan if x["vi"] == "di_kem") == 11

    mod = _load_embedded_helper()
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert len(mod._extract_embedded_pdf_copies(dockerfile)) >= 217
    assert mod._count_stage2_layers(dockerfile) <= 50

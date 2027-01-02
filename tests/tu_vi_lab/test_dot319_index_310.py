"""Kiểm thử Đợt 319: Tổng Mục Lục Mục 20 (Mốc `310` PR, `85` chuyên khảo, `219` PDF Docker)."""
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


def test_master_index_section_20_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    marker = "## 20. Mốc `310` PR"
    assert marker in txt
    sec20_start = txt.index(marker)
    sec20_end = txt.index("## 21.", sec20_start) if "## 21." in txt[sec20_start:] else len(txt)
    sec20 = txt[sec20_start:sec20_end]
    for tok in (
        "310", "85", "47", "831", "17.852.458 B", "219", "35",
        "#1577", "4569116a4",
        "#1578", "99f429982",
        "#1580", "671d050a4",
        "#1582", "cc37b3321",
        "#1584", "8190e28f1",
        "#1588", "ebaf37571",
        "#1589", "dbae7a93c",
        "#1596", "542e23b59",
        "50/50", "31/31",
        "24", "26", "chua_ro=15", "nguoc=31", "so_dem=19", "di_kem=11",
    ):
        assert tok in sec20, f"Thiếu mốc trong Mục 20: {tok}"

    chuyen_khao = sorted(
        p.name for p in (ROOT / "docs/nghien-cuu-tu-vi").glob("[0-9][0-9]-*.md")
        if re.match(r"^(?:0[1-9]|[1-8][0-9])-", p.name)
    )
    assert len(chuyen_khao) >= 85

    ds = doc_dinh_ly_goc()
    assert len(ds) >= 50
    cnt = collections.Counter(d.get("mon") or "Tử Vi" for d in ds)
    assert len(cnt) >= 14 and min(cnt.values()) >= 2, cnt
    assert cnt["Tử Vi"] >= 24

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
    assert len(mod._extract_embedded_pdf_copies(dockerfile)) >= 219
    assert mod._count_stage2_layers(dockerfile) <= 50

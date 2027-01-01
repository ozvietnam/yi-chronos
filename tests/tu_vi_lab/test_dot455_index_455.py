"""Kiểm thử Mục 36 Tổng Mục Lục (Mốc `455` PR, sống `kinhdich.online`, `AtomVerifyPanel` & OpenAPI)."""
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


def test_master_index_section_36_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    assert "chờ ci" not in txt.lower()
    marker = "## 36. Mốc `455` PR"
    assert txt.count(marker) == 1
    sec36_start = txt.index(marker)
    sec36_end = txt.index("## 37.", sec36_start) if "## 37." in txt[sec36_start:] else len(txt)
    sec36 = txt[sec36_start:sec36_end]

    for tok in (
        "#2005", "4e51dcff9",
        "#2011", "7e680b9d4",
        "#2017", "e6c1da0fc",
        "#2029", "a817b1a0b",
        "#2035", "bdefbeefd",
        "#1981", "e8d186f85",
        "#1985", "a04234f2d",
        "#1980", "35a819962",
        "#2036", "ad5800cfa",
        "EXPECTED_FILES=534",
        "299", "35 layer Stage 2",
        "Vũ Tài Lục",
        "test_dot78_openapi_zero_leaks_full.py",
        "index-D_fccbcR.js",
        "ln27-bt-months=1",
    ):
        assert tok in sec36, f"Missing token {tok!r} in Section 36"

    monographs = [
        p for p in (ROOT / "docs/nghien-cuu-tu-vi").glob("[0-9][0-9]-*.md")
        if not p.name.startswith("00-")
    ]
    assert len(monographs) >= 86

    gate_txt = (ROOT / "scripts/ci/gate.sh").read_text(encoding="utf-8")
    m_gate = re.search(r"^EXPECTED_FILES=(\d+)$", gate_txt, flags=re.MULTILINE)
    assert m_gate is not None and int(m_gate.group(1)) >= 534, gate_txt[:400]

    pe = _load_embedded_helper()
    df_txt = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert len(pe._extract_embedded_pdf_copies(df_txt)) >= 299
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
    by_vi = collections.Counter(x["vi"] for x in khong_dan)
    assert len(khong_dan) <= 71
    assert by_vi["chua_ro"] <= 10
    assert by_vi["nguoc"] <= 31
    assert by_vi["so_dem"] <= 19
    assert by_vi["di_kem"] <= 11

    giu_spec = importlib.util.spec_from_file_location(
        "test_cong_tu_vi_co_nguoi_goi",
        ROOT / "tests/test_cong_tu_vi_co_nguoi_goi.py",
    )
    assert giu_spec and giu_spec.loader
    giu_mod = importlib.util.module_from_spec(giu_spec)
    giu_spec.loader.exec_module(giu_mod)
    assert giu_mod.GIU == {}

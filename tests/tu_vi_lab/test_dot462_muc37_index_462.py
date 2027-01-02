# -*- coding: utf-8 -*-
"""Kiểm thử Mục 37 Tổng Mục Lục (Mốc `462` PR, 13/13 cổ thư PD, 128 Định Lý Gốc & đồng bộ 635 thẻ)."""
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
BASE_RATE_PATH = ROOT / "engine/yi_wiki/base_rate_empirical.json"


def _load_embedded_helper():
    spec = importlib.util.spec_from_file_location(
        "test_published_pdf_embedded",
        ROOT / "tests/test_published_pdf_embedded.py",
    )
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_master_index_section_37_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    assert "chờ ci" not in txt.lower()
    marker = "## 37. Mốc `462` PR"
    assert txt.count(marker) == 1
    sec37_start = txt.index(marker)
    sec37_end = txt.index("## 38.", sec37_start) if "## 38." in txt[sec37_start:] else len(txt)
    sec37 = txt[sec37_start:sec37_end]

    for tok in (
        "#2039", "82c37dfa9",
        "#2040", "05d37995e",
        "#2041", "68ad1ad19",
        "#2049", "1dd648d0e",
        "#2078", "7fb427d14",
        "#2080", "5fa280b2c",
        "#2099", "fb8babd0c",
        "#2097", "d1d962c9f",
        "EXPECTED_FILES=539",
        "299", "35 layer Stage 2",
        "13/13",
        "Đợt Trước W210",
        "tu-vi-truong-qua-tinh-tong-trinh-do-tinh-an-q584-585-pd",
        "#2042", "853583e81",
        "#2051", "76e378c36",
        "#2057", "3ac1ba395",
        "#2062", "11eb6861c",
        "#2082", "50f9948f9",
        "635/635",
        "335/335",
        "128/128",
        "chua_ro=5",
        "星學大成",
    ):
        assert tok in sec37, f"Missing token {tok!r} in Section 37"

    monographs = [
        p for p in (ROOT / "docs/nghien-cuu-tu-vi").glob("[0-9][0-9]-*.md")
        if not p.name.startswith("00-")
    ]
    assert len(monographs) >= 86

    gate_txt = (ROOT / "scripts/ci/gate.sh").read_text(encoding="utf-8")
    m_gate = re.search(r"^EXPECTED_FILES=(\d+)$", gate_txt, flags=re.MULTILINE)
    assert m_gate is not None and int(m_gate.group(1)) >= 539

    pe = _load_embedded_helper()
    df_txt = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert len(pe._extract_embedded_pdf_copies(df_txt)) >= 299
    assert pe._count_stage2_layers(df_txt) <= 50

    theorems = doc_dinh_ly_goc()
    assert len(theorems) >= 128
    cnt = collections.Counter(d.get("mon") or "Tử Vi" for d in theorems)
    assert len(cnt) >= 14 and min(cnt.values()) >= 8, cnt

    modern = doc_hinh_tuong_hien_dai()
    assert len(modern["chinh_tinh"]) == 14
    assert len(modern["phu_tinh_bien_so"]) == 13
    assert len(modern["cap_truc"]) == 4

    gk = json.loads((ROOT / "data/tu_vi/goc_khi.json").read_text(encoding="utf-8"))
    khong_dan = gk["khong_dan"]["so"]
    by_vi = collections.Counter(x["vi"] for x in khong_dan)
    assert len(khong_dan) <= 66
    assert by_vi["chua_ro"] <= 5
    assert by_vi["nguoc"] <= 31
    assert by_vi["so_dem"] <= 19
    assert by_vi["di_kem"] <= 11

    br = json.loads(BASE_RATE_PATH.read_text(encoding="utf-8"))
    s = br["summary"]
    assert s["total_monographs"] >= 335
    assert s["measured_monographs"] == s["total_monographs"]
    assert s["total_cards"] >= 635
    assert s["measured_cards"] == s["total_cards"]
    assert s["by_band"]["chua_do"] == 0
    assert s["by_school"]["tu_vi"]["total"] >= 79
    tu_vi_pack_cards = sum(
        len(json.loads(p.read_text(encoding="utf-8")).get("rule_cards", []))
        for p in sorted((ROOT / "engine/yi_wiki/packs").glob("pack_tu_vi*.json"))
    )
    assert tu_vi_pack_cards >= 103

    giu_spec = importlib.util.spec_from_file_location(
        "test_cong_tu_vi_co_nguoi_goi",
        ROOT / "tests/test_cong_tu_vi_co_nguoi_goi.py",
    )
    assert giu_spec and giu_spec.loader
    giu_mod = importlib.util.module_from_spec(giu_spec)
    giu_spec.loader.exec_module(giu_mod)
    assert giu_mod.GIU == {}

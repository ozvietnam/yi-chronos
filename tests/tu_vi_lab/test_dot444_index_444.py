"""Kiểm thử Mục 34 Tổng Mục Lục (Mốc `444` PR, `86` chuyên khảo, khép 4 trụ `decisions/0057`)."""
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


def test_master_index_section_34_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    assert "chờ ci" not in txt.lower()
    marker = "## 34. Mốc `444` PR"
    assert txt.count(marker) == 1
    sec34_start = txt.index(marker)
    sec34_end = txt.index("## 35.", sec34_start) if "## 35." in txt[sec34_start:] else len(txt)
    sec34 = txt[sec34_start:sec34_end]

    for tok in (
        "#1961", "fbf843fb2",
        "#1973", "221bedab6",
        "#1976", "657d09697",
        "#1977", "1265c8db1",
        "#1978", "a0d919102",
        "#1979", "0a711c912",
        "#1982", "d814184a8",
        "#1983", "ca9338b88",
        "#1984", "2060f4ee0",
        "EXPECTED_FILES=393",
        "#1957", "3711caadc",
        "#1886", "db41baaf5",
        "#1889", "1e5a468da",
        "#1895", "bd1618151",
        "#1906", "9a74a0627",
        "#491", "daa2801e1",
        "299", "35",
        "0,6754 → 0,4432",
        "16/600 → 103/600",
        "2,1206 → 2,2896",
        "3,773% → 0,163%",
        "namAmLich.js",
        "438/438",
        "0057",
    ):
        assert tok in sec34, f"Missing token {tok!r} in Section 34"

    monographs = [
        p for p in (ROOT / "docs/nghien-cuu-tu-vi").glob("[0-9][0-9]-*.md")
        if not p.name.startswith("00-")
    ]
    assert len(monographs) >= 86
    assert (ROOT / "docs/nghien-cuu-tu-vi/86-KIEM-DINH-DA-BIEN-HOLISTIC-N600-WIKIDATA.md").is_file()
    assert (ROOT / "client/webapp/src/lib/namAmLich.js").is_file()

    gate_txt = (ROOT / "scripts/ci/gate.sh").read_text(encoding="utf-8")
    m_gate = re.search(r"^EXPECTED_FILES=(\d+)$", gate_txt, flags=re.MULTILINE)
    assert m_gate is not None and int(m_gate.group(1)) >= 393, gate_txt[:400]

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

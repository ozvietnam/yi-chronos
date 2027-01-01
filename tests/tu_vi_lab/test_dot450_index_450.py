"""Kiểm thử Mục 35 Tổng Mục Lục (Mốc `450` PR, đồng bộ Đằng Sơn · Đại Vận · Lưu Nguyệt 2027 & Cộng sự)."""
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


def test_master_index_section_35_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    assert "chờ ci" not in txt.lower()
    marker = "## 35. Mốc `450` PR"
    assert txt.count(marker) == 1
    sec35_start = txt.index(marker)
    sec35_end = txt.index("## 36.", sec35_start) if "## 36." in txt[sec35_start:] else len(txt)
    sec35 = txt[sec35_start:sec35_end]

    for tok in (
        "#1992", "a0d09f4ab",
        "#1993", "bea403eda",
        "#1994", "487cc93d2",
        "#1996", "a3e208212",
        "#2001", "facca0e68",
        "#2002", "1fb69b0bd",
        "#1986", "792d0d807",
        "#1968", "96694c97b",
        "#1974", "6751253bf",
        "#1997", "5847f3626",
        "EXPECTED_FILES=474",
        "299", "35",
        "getNatalUniverse()",
        "baTangDangTaiCho",
    ):
        assert tok in sec35, f"Missing token {tok!r} in Section 35"

    monographs = [
        p for p in (ROOT / "docs/nghien-cuu-tu-vi").glob("[0-9][0-9]-*.md")
        if not p.name.startswith("00-")
    ]
    assert len(monographs) >= 86

    gate_txt = (ROOT / "scripts/ci/gate.sh").read_text(encoding="utf-8")
    m_gate = re.search(r"^EXPECTED_FILES=(\d+)$", gate_txt, flags=re.MULTILINE)
    assert m_gate is not None and int(m_gate.group(1)) >= 474, gate_txt[:400]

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

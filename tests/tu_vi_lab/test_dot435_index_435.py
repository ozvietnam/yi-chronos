"""Kiểm thử Mục 33 Tổng Mục Lục (Mốc `435` PR, `86` chuyên khảo, cổng CI `361 → 363`)."""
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


def test_master_index_section_33_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    assert "chờ ci" not in txt.lower()
    marker = "## 33. Mốc `435` PR"
    assert txt.count(marker) == 1
    sec33_start = txt.index(marker)
    sec33_end = txt.index("## 34.", sec33_start) if "## 34." in txt[sec33_start:] else len(txt)
    sec33 = txt[sec33_start:sec33_end]

    for tok in (
        "#1931", "f0ba75f3e",
        "#1942", "1cf7caa9d",
        "#1949", "df67621ba",
        "#1950", "98aad8b02",
        "#1951", "7ab822b11",
        "#1956", "c86fc8936",
        "#1962", "0d94429cd",
        "#1964", "9b9f6612f",
        "#1967", "f02fdbc17",
        "86-KIEM-DINH-DA-BIEN-HOLISTIC-N600-WIKIDATA.md",
        "EXPECTED_FILES=363",
        "0,6754",
        "16/600",
    ):
        assert tok in sec33, f"Missing token {tok!r} in Section 33"

    import re

    assert (ROOT / "docs/nghien-cuu-tu-vi/86-KIEM-DINH-DA-BIEN-HOLISTIC-N600-WIKIDATA.md").is_file()
    gate_txt = (ROOT / "scripts/ci/gate.sh").read_text(encoding="utf-8")
    m_gate = re.search(r"^EXPECTED_FILES=(\d+)$", gate_txt, flags=re.MULTILINE)
    assert m_gate is not None and int(m_gate.group(1)) >= 363, gate_txt[:400]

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

    giu_spec = importlib.util.spec_from_file_location(
        "test_cong_tu_vi_co_nguoi_goi",
        ROOT / "tests/test_cong_tu_vi_co_nguoi_goi.py",
    )
    assert giu_spec and giu_spec.loader
    giu_mod = importlib.util.module_from_spec(giu_spec)
    giu_spec.loader.exec_module(giu_mod)
    assert giu_mod.GIU == {}

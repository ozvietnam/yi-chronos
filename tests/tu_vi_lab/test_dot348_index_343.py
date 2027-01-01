"""Kiểm thử Đợt 348: Tổng Mục Lục Mục 24 (Mốc `343` PR, Chống Đoạn kiến `80/91`, `243` PDF Docker, `GIU = {}`)."""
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


def test_master_index_section_24_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    marker = "## 24. Mốc `343` PR"
    assert marker in txt
    sec24_start = txt.index(marker)
    sec24_end = txt.index("## 25.", sec24_start) if "## 25." in txt[sec24_start:] else len(txt)
    sec24 = txt[sec24_start:sec24_end]

    for tok in (
        "#1659", "babe06f7c",
        "#1662", "9edcd2f2d",
        "#1669", "2de66bb4d",
        "#1671", "ed1fa9d83",
        "#1672", "61941d633",
        "#1673", "bec64ac52",
        "#1675", "63ab60948",
        "#1680", "48cf25aa0",
        "#1681", "6b719d740",
        "#1684", "3df129e31",
        "#1685", "34d24d034",
        "#1686", "321f69e51",
        "#1697", "27578a4d7",
        "#1698", "bafceb2dc",
        "#1701", "b0b345cd3",
        "80/91 (87.9%)",
        "chua_ro=15", "nguoc=31", "so_dem=19", "di_kem=11",
    ):
        assert tok in sec24, f"Thiếu mốc trong Mục 24: {tok}"

    for num in ("343", "328", "15", "85", "47", "831", "243", "35", "63", "31"):
        assert re.search(rf"(?<![0-9a-f]){num}(?![0-9a-f])", sec24), f"Thiếu số {num} trong Mục 24"

    chuyen_khao = sorted(
        p.name for p in (ROOT / "docs/nghien-cuu-tu-vi").glob("[0-9]*-*.md")
        if re.match(r"^(?!00-)[0-9]{2,3}-", p.name)
    )
    assert len(chuyen_khao) >= 85

    ds = doc_dinh_ly_goc()
    assert len(ds) >= 63
    cnt = collections.Counter(d.get("mon") or "Tử Vi" for d in ds)
    assert len(cnt) >= 14 and min(cnt.values()) >= 3, cnt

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
    assert len(mod._extract_embedded_pdf_copies(dockerfile)) >= 243
    assert mod._count_stage2_layers(dockerfile) <= 50

    giu_spec = importlib.util.spec_from_file_location(
        "test_cong_tu_vi_co_nguoi_goi",
        ROOT / "tests/test_cong_tu_vi_co_nguoi_goi.py",
    )
    assert giu_spec and giu_spec.loader
    giu_mod = importlib.util.module_from_spec(giu_spec)
    giu_spec.loader.exec_module(giu_mod)
    assert giu_mod.GIU == {}

    assert (ROOT / "engine/tu_vi/holistic_verifier.py").exists()
    assert (ROOT / "client/webapp/src/components/HolisticTuViPanel.vue").exists()
    assert (ROOT / "scripts/tu_vi_lab/do_holistic_cohort_100.py").exists()

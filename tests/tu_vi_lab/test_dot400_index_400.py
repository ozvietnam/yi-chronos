"""Kiểm thử Mục 30 Tổng Mục Lục (Mốc `400` PR, `285` PDF Docker, `GIU = {}`)."""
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


def test_master_index_section_30_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    assert "chờ ci" not in txt.lower()
    marker = "## 30. Mốc `400` PR"
    assert marker in txt
    sec30_start = txt.index(marker)
    sec30_end = txt.index("## 31.", sec30_start) if "## 31." in txt[sec30_start:] else len(txt)
    sec30 = txt[sec30_start:sec30_end]

    for tok in (
        "#1854", "76f2b9742",
        "#1855", "2eecdc634",
        "#1856", "c4ef47697",
        "#1857", "ba69fe550",
        "#1858", "f5163f46e",
        "#1864", "258cc7a65",
        "#1865", "30faa36d8",
        "#1866", "99383db14",
        "#1867", "b35b066f1",
        "#1868", "a681cf289",
        "#1873", "2454f9579",
        "#1874", "f8b76e336",
        "kinhdich.online",
        "tuoi_mu: 37", "tuoi_mu: 38",
        "63/63", "31/31", "17.852.458", "GIU = {}",
        "chua_ro=15", "nguoc=31", "so_dem=19", "di_kem=11",
    ):
        assert tok in sec30, f"Thiếu mốc trong Mục 30: {tok}"

    for num in ("400", "388", "12", "85", "47", "831", "285", "35"):
        assert re.search(rf"(?<![0-9a-f]){num}(?![0-9a-f])", sec30), f"Thiếu số {num} trong Mục 30"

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
    assert len(khong_dan) == 76
    assert sum(1 for x in khong_dan if x["vi"] == "chua_ro") == 15
    assert sum(1 for x in khong_dan if x["vi"] == "nguoc") == 31
    assert sum(1 for x in khong_dan if x["vi"] == "so_dem") == 19
    assert sum(1 for x in khong_dan if x["vi"] == "di_kem") == 11

    mod = _load_embedded_helper()
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert len(mod._extract_embedded_pdf_copies(dockerfile)) >= 285
    assert mod._count_stage2_layers(dockerfile) <= 50

    giu_spec = importlib.util.spec_from_file_location(
        "test_cong_tu_vi_co_nguoi_goi",
        ROOT / "tests/test_cong_tu_vi_co_nguoi_goi.py",
    )
    assert giu_spec and giu_spec.loader
    giu_mod = importlib.util.module_from_spec(giu_spec)
    giu_spec.loader.exec_module(giu_mod)
    assert giu_mod.GIU == {}

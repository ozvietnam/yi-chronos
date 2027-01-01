"""Kiểm thử Đợt 381: Tổng Mục Lục Mục 28 (Mốc `376` PR, `275` PDF Docker, `GIU = {}`)."""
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


def test_master_index_section_28_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    assert "chờ ci" not in txt.lower()
    marker = "## 28. Mốc `376` PR"
    assert marker in txt
    sec28_start = txt.index(marker)
    sec28_end = txt.index("## 29.", sec28_start) if "## 29." in txt[sec28_start:] else len(txt)
    sec28 = txt[sec28_start:sec28_end]

    for tok in (
        "#1801", "af7499ea9",
        "#1807", "6053b20d2",
        "#1808", "25e574b18",
        "#1809", "b20151f03",
        "#1819", "a31ca8ad1",
        "#1820", "4574e9939",
        "#1821", "9471fd022",
        "#1779", "a25139806",
        "#1784", "14225721e",
        "kinhdich.online",
        "63/63", "31/31", "17.852.458", "GIU = {}",
        "chua_ro=15", "nguoc=31", "so_dem=19", "di_kem=11",
    ):
        assert tok in sec28, f"Thiếu mốc trong Mục 28: {tok}"

    for num in ("376", "369", "7", "85", "47", "831", "275", "35"):
        assert re.search(rf"(?<![0-9a-f]){num}(?![0-9a-f])", sec28), f"Thiếu số {num} trong Mục 28"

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
    assert len(mod._extract_embedded_pdf_copies(dockerfile)) >= 275
    assert mod._count_stage2_layers(dockerfile) <= 50

    giu_spec = importlib.util.spec_from_file_location(
        "test_cong_tu_vi_co_nguoi_goi",
        ROOT / "tests/test_cong_tu_vi_co_nguoi_goi.py",
    )
    assert giu_spec and giu_spec.loader
    giu_mod = importlib.util.module_from_spec(giu_spec)
    giu_spec.loader.exec_module(giu_mod)
    assert giu_mod.GIU == {}

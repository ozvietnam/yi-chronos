"""Kiểm thử Đợt 292: Tổng Mục Lục Mục 17 (`287` PR, `42/42` hình tượng 2027, `199` PDF Docker) + khóa `31/31` & `goc_khi`."""
from __future__ import annotations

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


def test_master_index_section_17_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    marker = "## 17. Mốc `287` PR"
    assert marker in txt
    sec17_start = txt.index(marker)
    sec17_end = txt.index("## 18.", sec17_start) if "## 18." in txt[sec17_start:] else len(txt)
    sec17 = txt[sec17_start:sec17_end]
    for tok in (
        "287", "85", "47", "831", "17.852.458 B", "199", "35",
        "#1465", "df1258b09",
        "#1468", "4e2ee1a43",
        "#1470", "53da95e2d",
        "#1488", "cf41056fb",
        "#1489", "4e4ace870",
        "42/42", "31/31",
    ):
        assert tok in sec17, f"Thiếu mốc trong Mục 17: {tok}"

    ds = doc_dinh_ly_goc()
    assert len(ds) >= 42
    for d in ds:
        for k in ("tuong_thien_nhien", "tuong_hien_dai_thuan", "tuong_hien_dai_qua_tai"):
            assert len(d[k].strip()) >= 18
        assert "mượt mà mà" not in d["tuong_hien_dai_qua_tai"]

    ht = doc_hinh_tuong_hien_dai()
    all_ht = [
        *ht["chinh_tinh"].values(),
        *ht["phu_tinh_bien_so"].values(),
        *ht["cap_truc"].values(),
    ]
    assert len(all_ht) == 31
    assert all(e["cach_cam_lai"].strip() and e["tuong_thien_nhien"].strip() for e in all_ht)

    gk = json.loads((ROOT / "data/tu_vi/goc_khi.json").read_text(encoding="utf-8"))
    khong_dan = gk["khong_dan"]["so"]
    assert len(khong_dan) <= 76
    assert sum(1 for x in khong_dan if x["vi"] == "chua_ro") <= 15

    mod = _load_embedded_helper()
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert len(mod._extract_embedded_pdf_copies(dockerfile)) >= 199
    assert mod._count_stage2_layers(dockerfile) <= 50

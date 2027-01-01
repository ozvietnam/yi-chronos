"""Kiểm thử Đợt 280: Tổng Mục Lục Mục 15 (`276` PR) + khử lặp số trang `"trang 29 và 29"` ở `goc_khi.py`."""
from __future__ import annotations

import importlib.util
from pathlib import Path

from engine.tinh_hoa.goc_khi import vi_sao
from engine.tu_vi.an_sao import place_14_chinh_tinh
from engine.tu_vi.khop_la import TEN_VN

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


def test_goc_khi_khong_lap_so_trang_va_lam_ro_liem_trinh() -> None:
    ma = {v: k for k, v in TEN_VN.items()}
    vt = {ma[k]: v for k, v in place_14_chinh_tinh(0).items()}
    kq = vi_sao("Liêm Trinh", "tai_bach", "giữ được tiền, tích lũy dần", {"vi_tri": vt}, vt["liem_trinh"])
    assert kq is not None and kq["bac"] == "suy"
    assert "trang 29 và 29" not in kq["nguon"]
    assert kq["nguon"].endswith("trang 29")
    assert "không hội đồng thời Vũ Khúc và Phá Quân" in kq["loi"]


def test_master_index_section_15_matches_live_repo() -> None:
    txt = INDEX_PATH.read_text(encoding="utf-8")
    marker = "## 15. Mốc `276` PR"
    assert marker in txt
    sec15_start = txt.index(marker)
    sec15_end = txt.index("## 16.", sec15_start) if "## 16." in txt[sec15_start:] else len(txt)
    sec15 = txt[sec15_start:sec15_end]
    for tok in (
        "276", "85", "47", "831", "17.852.458 B", "171", "35",
        "#1328", "842da39ef",
        "#1333", "cc5542d5d",
        "#1357", "46d63c62c",
        "#1373", "d9b58bc66",
        "#1377", "1802c2839",
        "#1378", "689d0f57d",
        "#1386", "ae5034cce",
        "#1395", "e0b280a07",
        "#1405", "5db92dc49",
        "#1407", "22a447bf4",
    ):
        assert tok in sec15, f"Thiếu mốc trong Mục 15: {tok}"

    mod = _load_embedded_helper()
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    assert len(mod._extract_embedded_pdf_copies(dockerfile)) >= 171
    assert mod._count_stage2_layers(dockerfile) <= 50

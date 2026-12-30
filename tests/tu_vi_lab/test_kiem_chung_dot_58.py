"""Kiểm thử Đợt 58: khóa snapshot kiểm toán dấu vân `nhan_cau_sach` / `y_mo_cua` và quét OCR `"cung Phụ Thê"`."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-58-van-hash-ocr.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "31-KIEM-TOAN-NHAN-CAU-SACH-Y-MO-CUA-VA-OCR-PHU-THE.md"


def test_dot58_van_tables_snapshot() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    vt = d["van_tables"]

    ymc = vt["data/tu_vi/y_mo_cua.json"]
    assert ymc["total_rows"] == 411
    assert ymc["found_in_wiki"] == 411
    assert ymc["missing_ids"] == []
    assert ymc["raw_van_mismatch_count"] == 0
    assert ymc["runtime_van_mismatch_count"] == 0
    assert ymc["founder_verified_counts"] == {"1": 411}

    ncs = vt["data/tu_vi/nhan_cau_sach.json"]
    assert ncs["total_rows"] == 3047
    assert ncs["found_in_wiki"] == 3047
    assert ncs["missing_ids"] == []
    assert ncs["ve_counts"] == {"nguoi": 2758, "nghe": 163, "phu": 126}
    assert ncs["founder_verified_counts"] == {"-1": 51, "0": 617, "1": 2379}
    assert ncs["fv_neg1_by_book"] == {"tu-vi-dau-so-toan-thu-zh": 51}
    assert ncs["raw_van_mismatch_count"] == 9
    assert ncs["runtime_van_mismatch_count"] == 0
    assert all(m["has_nhan_cung"] and m["matches_after_sua_chu_in_sai"] for m in ncs["van_mismatches"])
    assert {m["atom_id"] for m in ncs["van_mismatches"]} == {
        3941, 3942, 3943, 3944, 3945, 3946, 4055, 4062, 4064,
    }


def test_dot58_ocr_scan_snapshot() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    ocr = d["ocr_cung_phu_the"]
    assert ocr["total_line_hits"] == 6
    assert ocr["page_file_hits"] == 3
    assert ocr["content_file_hits"] == 3
    assert ocr["files"] == [
        "data/restored_books/trung-chau-tu-vi-dau-so-2/content.md",
        "data/restored_books/trung-chau-tu-vi-dau-so-2/pages/p0381.md",
    ]


def test_dot58_monograph_tokens() -> None:
    md = MD_PATH.read_text(encoding="utf-8")
    for tok in (
        "3.047", "411", "2.379", "78,08%", "617", "20,25%", "51", "1,67%",
        "nhân cung", "sua_chu_in_sai", "runtime_van_mismatch_count = 0",
        "4055", "3941", "3946", "p0381.md", "10130", "10134",
    ):
        assert tok in md, f"Missing token {tok!r}"

"""Kiểm thử Đợt 58: khóa snapshot kiểm toán dấu vân `nhan_cau_sach` / `y_mo_cua` và quét OCR `"cung Phụ Thê"` (`re.I`)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-58-van-hash-ocr.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "31-KIEM-TOAN-NHAN-CAU-SACH-Y-MO-CUA-VA-OCR-PHU-THE.md"


def test_dot58_van_tables_snapshot() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    vt = d["van_tables"]

    ymc = vt["data/tu_vi/y_mo_cua.json"]
    assert ymc["runtime_contract"] == "raw"
    assert ymc["total_rows"] == 411
    assert ymc["found_in_wiki"] == 411
    assert ymc["missing_ids"] == []
    assert ymc["raw_van_mismatch_count"] == 0
    assert ymc["post_sua_chu_in_sai_mismatch_count"] == 1
    assert ymc["post_sua_chu_in_sai_mismatches"][0]["atom_id"] == 1045654
    assert ymc["runtime_van_mismatch_count"] == 0
    assert ymc["founder_verified_counts"] == {"1": 411}

    ncs = vt["data/tu_vi/nhan_cau_sach.json"]
    assert ncs["runtime_contract"] == "post_sua_chu_in_sai"
    assert ncs["total_rows"] == 3047
    assert ncs["found_in_wiki"] == 3047
    assert ncs["missing_ids"] == []
    assert ncs["ve_counts"] == {"nguoi": 2758, "nghe": 163, "phu": 126}
    assert ncs["founder_verified_counts"] == {"-1": 51, "0": 617, "1": 2379}
    assert ncs["fv_neg1_by_book"] == {"tu-vi-dau-so-toan-thu-zh": 51}
    assert ncs["raw_van_mismatch_count"] == 9
    assert ncs["post_sua_chu_in_sai_mismatch_count"] == 3
    assert ncs["runtime_van_mismatch_count"] == 3
    assert {m["atom_id"] for m in ncs["post_sua_chu_in_sai_mismatches"]} == {5834, 5903, 17760}
    assert all(m["matches_raw"] and m["ve"] == "nguoi" for m in ncs["post_sua_chu_in_sai_mismatches"])
    assert all(m["has_nhan_cung"] and m["matches_after_sua_chu_in_sai"] for m in ncs["van_mismatches"])
    assert {m["atom_id"] for m in ncs["van_mismatches"]} == {
        3941, 3942, 3943, 3944, 3945, 3946, 4055, 4062, 4064,
    }


def test_dot58_ocr_scan_snapshot() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    ocr = d["ocr_cung_phu_the"]
    assert ocr["total_line_hits"] == 10
    assert ocr["total_occurrences"] == 12
    assert ocr["page_file_line_hits"] == 5
    assert ocr["page_file_occurrences"] == 6
    assert ocr["content_file_line_hits"] == 5
    assert ocr["content_file_occurrences"] == 6
    assert ocr["files"] == [
        "data/restored_books/kinh-dich-va-he-nhi-phan/content.md",
        "data/restored_books/kinh-dich-va-he-nhi-phan/pages/p0637.md",
        "data/restored_books/trung-chau-tu-vi-dau-so-2/content.md",
        "data/restored_books/trung-chau-tu-vi-dau-so-2/pages/p0381.md",
        "data/restored_books/tu-vi-ham-so/content.md",
        "data/restored_books/tu-vi-ham-so/pages/p0042.md",
    ]


def test_dot58_monograph_tokens_and_hashes() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    md = MD_PATH.read_text(encoding="utf-8")
    for tok in (
        "3.047", "411", "2.379", "78,08%", "617", "20,25%", "51", "1,67%",
        "nhân cung", "sua_chu_in_sai", "runtime_van_mismatch_count = 3",
        "5834", "5903", "17760", "1045654", "cung_sao_mapping.py:104",
        "10", "12", "p0381.md", "p0042.md", "p0637.md", "10130", "10134", "1581", "19056",
    ):
        assert tok in md, f"Missing token {tok!r}"
    for m in d["van_tables"]["data/tu_vi/nhan_cau_sach.json"]["van_mismatches"]:
        assert m["stored_van"] in md
        assert m["raw_live_van"] in md
    for m in d["van_tables"]["data/tu_vi/nhan_cau_sach.json"]["post_sua_chu_in_sai_mismatches"]:
        assert m["post_sua_chu_in_sai_van"] in md


def test_dot58_preserves_van_tables_when_wiki_missing(tmp_path: Path, monkeypatch) -> None:
    from scripts.tu_vi_lab import kiem_chung_dot_58_van_hashes_and_ocr as mod

    tmp_out = tmp_path / "out.json"
    tmp_out.write_text(JSON_PATH.read_text(encoding="utf-8"), encoding="utf-8")
    monkeypatch.setenv("YI_WIKI_DB", str(tmp_path / "nonexistent.sqlite3"))
    monkeypatch.setattr(mod, "OUT_JSON", tmp_out)
    assert mod.main() == 0
    after = json.loads(tmp_out.read_text(encoding="utf-8"))
    assert len(after["van_tables"]) == 2
    assert after["van_tables"]["data/tu_vi/nhan_cau_sach.json"]["total_rows"] == 3047
    assert after["ocr_cung_phu_the"]["total_occurrences"] == 12

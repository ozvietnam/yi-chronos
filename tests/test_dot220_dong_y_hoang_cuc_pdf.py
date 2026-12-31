"""Kiểm ấn bản Tổng tập Đông Y · Sức Khỏe · Hoàng Cực Thực Chứng v1.0 (Đợt 220)."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_ID = "dong-y-hoang-cuc-thuc-chung-tong-hop"
BOOK_DIR = ROOT / "data/restored_books" / BOOK_ID
PDF_PATH = ROOT / "data/published/dong-y-hoang-cuc-thuc-chung-tong-hop-v1.0.pdf"


def test_dong_y_hoang_cuc_manifest_and_pdf() -> None:
    manifest = json.loads((BOOK_DIR / "manifest.json").read_text(encoding="utf-8"))
    content = (BOOK_DIR / "content.md").read_text(encoding="utf-8")

    assert manifest["book_id"] == BOOK_ID
    assert manifest["school"] == "dong_y_van_khi"
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["bytes_utf8"] == len(content.encode("utf-8"))
    assert PDF_PATH.exists() and PDF_PATH.stat().st_size > 100_000

    for tok in ("$", "***", "ADR-", "Iron Rule", "PUBLIC-DOMAIN", "dân số", "/Users/", "/private/",
                ".py", ".json", ".vue", "nhiet_c", "han_c", "am_count", "duong_count", "c60_step",
                "tỷ lệ nền (tỷ lệ nền)", "sức khỏe sức khỏe", "chú thích chú thích",
                "phép lồng thế (phép lồng thế)", "bảng bảng", "hàm bộ", "Hàm bộ", "↔", "base rate", " :", "  —"):
        assert tok not in content, f"Rò chuỗi nội bộ trong content.md: {tok}"
    for i, ln in enumerate(content.splitlines(), 1):
        s = re.sub(r"`[^`]*`", "", ln)
        assert s.count("`") == 0, f"Dấu backtick lẻ ở dòng {i}"
        parts = s.split("**")
        for k in range(1, len(parts), 2):
            assert "*" not in parts[k], f"Dấu * lồng trong ** ở dòng {i}: {parts[k]}"
    for needle in ("240/300", "16,00×", "19,75%", "1,23%", "62,50%", "37,50%", "20.736", "46,80%"):
        assert needle in content

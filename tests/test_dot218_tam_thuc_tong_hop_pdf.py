"""Kiểm ấn bản Tổng tập Tam Thức Thực Chứng v1.0 (Đợt 218)."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_ID = "tam-thuc-thuc-chung-tong-hop"
BOOK_DIR = ROOT / "data/restored_books" / BOOK_ID
PDF_PATH = ROOT / "data/published/tam-thuc-thuc-chung-tong-hop-v1.0.pdf"


def test_tam_thuc_tong_hop_manifest_and_pdf() -> None:
    manifest = json.loads((BOOK_DIR / "manifest.json").read_text(encoding="utf-8"))
    content = (BOOK_DIR / "content.md").read_text(encoding="utf-8")

    assert manifest["book_id"] == BOOK_ID
    assert manifest["school"] == "dai_luc_nham"
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["bytes_utf8"] == len(content.encode("utf-8"))
    assert PDF_PATH.exists() and PDF_PATH.stat().st_size > 100_000

    for tok in ("$", "***", "ADR-", "Iron Rule", "PUBLIC-DOMAIN", "dân số", "/Users/", "/private/",
                "strata12_ratchet", "W-STRATA-", "wiki.sqlite3", "ghi_chu_phap", "_thiep_hai_depth",
                ".py", ".json", ".vue", "tỷ lệ nền (tỷ lệ nền)", "bản bản", "chiều xét chiều xét", " :", "ẤТ"):
        assert tok not in content, f"Rò chuỗi nội bộ trong content.md: {tok}"
    for i, ln in enumerate(content.splitlines(), 1):
        s = re.sub(r"`[^`]*`", "", ln)
        assert s.count("`") == 0, f"Dấu backtick lẻ ở dòng {i}"
        parts = s.split("**")
        for k in range(1, len(parts), 2):
            assert "*" not in parts[k], f"Dấu * lồng trong ** ở dòng {i}: {parts[k]}"
    for needle in ("623", "26,94%", "3,40×", "2,50×", "180", "50,00%", "43,06%", "6,94%", "56/72"):
        assert needle in content

"""Kiểm ấn bản Tổng tập Lục Hào · Mai Hoa · Liên Hoa Thực Chứng v1.0 (Đợt 217)."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_ID = "luc-hao-mai-hoa-lien-hoa-thuc-chung-tong-hop"
BOOK_DIR = ROOT / "data/restored_books" / BOOK_ID
PDF_PATH = ROOT / "data/published/luc-hao-mai-hoa-lien-hoa-thuc-chung-tong-hop-v1.0.pdf"


def test_luc_hao_tong_hop_manifest_and_pdf() -> None:
    manifest = json.loads((BOOK_DIR / "manifest.json").read_text(encoding="utf-8"))
    content = (BOOK_DIR / "content.md").read_text(encoding="utf-8")

    assert manifest["book_id"] == BOOK_ID
    assert manifest["school"] == "luc_hao"
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["bytes_utf8"] == len(content.encode("utf-8"))
    assert PDF_PATH.exists() and PDF_PATH.stat().st_size > 100_000

    for tok in ("$", "***", "ADR-", "Iron Rule", "PUBLIC-DOMAIN", "dân số", "/Users/", "/private/",
                "day_branch", "mai_hoa_env", "truoc_menh", "ta_side", "number_right_hand", "luan_su_deeper",
                ".py", ".json", ".vue", "lỗi P0", "tỷ lệ nền (tỷ lệ nền)", "phía phía", "ứng kỳ bộ ứng kỳ", "bộ sinh bộ sinh", "(mục "):
        assert tok not in content, f"Rò chuỗi nội bộ/lặp từ trong content.md: {tok}"
    for i, ln in enumerate(content.splitlines(), 1):
        s = re.sub(r"`[^`]*`", "", ln)
        assert s.count("`") == 0, f"Dấu backtick lẻ ở dòng {i}"
        parts = s.split("**")
        for k in range(1, len(parts), 2):
            assert "*" not in parts[k], f"Dấu * lồng trong ** ở dòng {i}: {parts[k]}"
    for needle in ("3.840", "4.096", "79,69%", "60,94%", "192/384", "6,20×", "52,60%"):
        assert needle in content

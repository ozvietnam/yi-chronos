"""Kiểm ấn bản Tổng tập Tình Duyên & Kiểm Định Liên Môn Thực Chứng v1.0 (Đợt 228)."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_ID = "tinh-duyen-lien-mon-thuc-chung-tong-hop"
BOOK_DIR = ROOT / "data/restored_books" / BOOK_ID
PDF_PATH = ROOT / "data/published/tinh-duyen-lien-mon-thuc-chung-tong-hop-v1.0.pdf"


def test_tinh_duyen_lien_mon_manifest_and_pdf() -> None:
    manifest = json.loads((BOOK_DIR / "manifest.json").read_text(encoding="utf-8"))
    content = (BOOK_DIR / "content.md").read_text(encoding="utf-8")

    assert manifest["book_id"] == BOOK_ID
    assert manifest["school"] == "bat_tu"
    assert manifest["public_domain"] is True
    assert manifest["source_license_spdx"] == "PUBLIC-DOMAIN"
    assert manifest["bytes_utf8"] == len(content.encode("utf-8"))
    assert PDF_PATH.exists() and PDF_PATH.stat().st_size > 100_000

    for tok in (
        "$", "***", "ADR-", "Iron Rule", "PUBLIC-DOMAIN", "dân số", "/Users/", "/private/",
        ".py", ".json", ".vue", "↔", "_pair_score", "cham_cap", "void_branches", "ZoneInfo",
        "PYTHONPATH", "Base Rate", "Barnum", "đồng_tham", "dị_tham", "một_phía",
        "tỷ lệ nền (tỷ lệ nền)", "tỷ lệ nền tỷ lệ nền", "cờ cờ", "động động",
        "trực tiếp trực tiếp", "cắt cắt", "4 chữ số 4 chữ số", "trạng thái trạng thái",
        "bảng bảng", "hàm hàm", "hàm bộ", " :", "  —", "PR ", "the_line", "ung_line",
        "fallback", "caller", "comment", "FALLBACK_USER", "ValueError", "cast_luc_hao",
        "luc_than_of", "nam_que", "`*đồng tham", "`*dị tham", "`*một phía", "toàn bộ toàn bộ",
        "toán tử ba ngôi", "P1 mở:", "Giữ nguyên ở đợt kiểm định này để không làm vỡ",
        "tức là chỉ tra theo", "ghi chú chờ kiểm cũ", "Pythagorean",
    ):
        assert tok not in content, f"Rò chuỗi nội bộ trong content.md: {tok}"
    # Khóa danh sách đánh số mục 3 tách khỏi đoạn mở đầu để Pandoc dựng <ol><li>
    assert "nền tảng:\n\n1. **Đồng bộ" in content
    for i, ln in enumerate(content.splitlines(), 1):
        s = re.sub(r"`[^`]*`", "", ln)
        assert s.count("`") == 0, f"Dấu backtick lẻ ở dòng {i}"
        parts = s.split("**")
        for k in range(1, len(parts), 2):
            assert "*" not in parts[k], f"Dấu * lồng trong ** ở dòng {i}: {parts[k]}"
    for needle in ("25,13%", "0,00%", "77,17%", "35,67%", "2,82%", "60/60", "384/384", "129.600"):
        assert needle in content

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[2]
INDEX_PATH = ROOT / "docs/nghien-cuu-tu-vi/00-TONG-MUC-LUC-30-DOT.md"

_NEW_21 = (
    ("hoang-de-trach-kinh-v1.0.pdf", 10),
    ("ham-long-kinh-duong-quan-tung-v1.0.pdf", 10),
    ("hoang-de-81-nan-kinh-v1.0.pdf", 12),
    ("thanh-nang-tu-ao-ngu-to-thu-v1.0.pdf", 6),
    ("nghi-long-kinh-thap-van-v1.0.pdf", 6),
    ("hong-pham-hoang-cuc-noi-thien-v1.0.pdf", 10),
    ("thien-ngoc-kinh-tu-kho-v1.0.pdf", 11),
    ("ky-mon-don-giap-dien-nghia-v1.0.pdf", 9),
    ("thanh-nang-tang-thu-v1.0.pdf", 18),
    ("ngu-hanh-dai-nghia-v1.0.pdf", 10),
    ("quy-coc-tu-toan-ban-v1.0.pdf", 10),
    ("hua-chan-quan-ngoc-hap-ky-v1.0.pdf", 12),
    ("hoai-nam-tu-tu-thien-v1.0.pdf", 12),
    ("thuong-han-luan-luc-kinh-v1.0.pdf", 10),
    ("ky-mon-thong-tong-yen-ba-v1.0.pdf", 11),
    ("hoang-de-noi-kinh-linh-khu-v1.0.pdf", 12),
    ("hiep-ky-bien-phuong-ban-nguyen-v1.0.pdf", 19),
    ("hiep-ky-than-sat-nghi-ky-v1.0.pdf", 24),
    ("luc-nham-dai-toan-quyen-3-4-v1.0.pdf", 11),
    ("hoang-de-noi-kinh-ngu-van-luc-khi-v1.0.pdf", 22),
    ("luc-nham-dai-toan-quyen-5-6-v1.0.pdf", 10),
)


def test_dot242_master_index_237_matches_live_pdfs() -> None:
    text = INDEX_PATH.read_text(encoding="utf-8")
    assert "## 11. Mốc `237` PR, `79` Chuyên Khảo & `41` Ấn Phẩm PDF A4 Mới Đã Gộp" in text
    assert "`621` trang A4" in text
    assert "55/55" in text
    for hist in ("**`36` PDF duy nhất**", "**`40` PDF duy nhất**", "**`47` PDF duy nhất**"):
        assert hist in text, f"Thiếu số lịch sử Docker chuẩn: {hist}"

    total_pages = 0
    for fn, exp_pages in _NEW_21:
        assert fn in text, f"Thiếu {fn} trong Mục 11"
        p = ROOT / "data/published" / fn
        assert p.is_file(), fn
        with fitz.open(p) as doc:
            assert len(doc) == exp_pages, (fn, len(doc), exp_pages)
            total_pages += len(doc)
        size_dot = f"{p.stat().st_size:,}".replace(",", ".")
        assert f"{size_dot} B" in text, f"Sai dung lượng {fn}: cần {size_dot} B"
    assert total_pages == 255

    df_names = sorted(re.findall(r"data/published/([^ ]+\.pdf)", (ROOT / "Dockerfile").read_text(encoding="utf-8")))
    assert len(df_names) >= 55
    assert "26.419.823 B" in text

    res = subprocess.run(
        [sys.executable, str(ROOT / "scripts/check_campbell_1931_gate.py"), "--as-of", "2026-12-31", "--json"],
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(res.stdout)
    assert payload["status"] == "locked_clean"
    assert payload["violations"] == []

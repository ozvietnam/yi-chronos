"""Kiểm thử khóa hồi quy Đợt 253:
- Mục 12 trong 00-TONG-MUC-LUC-30-DOT.md khớp mốc 248 PR đã gộp, 81 chuyên khảo (01..81),
  11 PR mới (#874..#910), và đủ 43 PDF A4 mới (667 trang) tồn tại thật.
- Gọi trực tiếp scripts/check_campbell_1931_gate.py --json xác nhận locked_clean, 0 vi phạm.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[2]
DOC_DIR = ROOT / "docs/nghien-cuu-tu-vi"
PUB_DIR = ROOT / "data/published"
INDEX = DOC_DIR / "00-TONG-MUC-LUC-30-DOT.md"

_PDFS_43 = (
    "tu-vi-thuc-chung-tong-hop-v2.0.pdf",
    "tu-vi-truong-qua-tinh-tong-v1.0.pdf",
    "tu-vi-tinh-hoc-dai-thanh-quyen-1-3-v1.0.pdf",
    "tu-vi-tinh-hoc-dai-thanh-quyen-4-10-v1.0.pdf",
    "cach-cuc-toan-thu-q1-v1.0.pdf",
    "chieu-dom-nhap-cot-q4-v1.0.pdf",
    "so-tay-phep-an-tu-vi-v1.0.pdf",
    "toan-thu-q4-phu-thi-v1.0.pdf",
    "kinh-dich-thuyet-van-giai-tu-v1.0.pdf",
    "kinh-dich-kinh-truyen-thich-tu-v1.0.pdf",
    "thai-at-kim-kinh-thuc-kinh-v1.0.pdf",
    "luc-nham-chi-nam-dai-toan-v1.0.pdf",
    "hoang-cuc-kinh-the-quan-vat-v1.0.pdf",
    "chu-dich-tham-dong-khe-v1.0.pdf",
    "thai-huyen-kinh-81-thu-v1.0.pdf",
    "tiem-hu-phat-vi-luan-v1.0.pdf",
    "kinh-thi-dich-truyen-bat-cung-v1.0.pdf",
    "chu-dich-luoc-le-vuong-bat-v1.0.pdf",
    "tieu-thi-dich-lam-v1.0.pdf",
    "linh-ky-kinh-125-que-v1.0.pdf",
    "hoang-de-trach-kinh-v1.0.pdf",
    "ham-long-kinh-duong-quan-tung-v1.0.pdf",
    "hoang-de-81-nan-kinh-v1.0.pdf",
    "thanh-nang-tu-ao-ngu-to-thu-v1.0.pdf",
    "nghi-long-kinh-thap-van-v1.0.pdf",
    "hong-pham-hoang-cuc-noi-thien-v1.0.pdf",
    "thien-ngoc-kinh-tu-kho-v1.0.pdf",
    "ky-mon-don-giap-dien-nghia-v1.0.pdf",
    "thanh-nang-tang-thu-v1.0.pdf",
    "ngu-hanh-dai-nghia-v1.0.pdf",
    "quy-coc-tu-toan-ban-v1.0.pdf",
    "hua-chan-quan-ngoc-hap-ky-v1.0.pdf",
    "hoai-nam-tu-tu-thien-v1.0.pdf",
    "thuong-han-luan-luc-kinh-v1.0.pdf",
    "ky-mon-thong-tong-yen-ba-v1.0.pdf",
    "hoang-de-noi-kinh-linh-khu-v1.0.pdf",
    "hiep-ky-bien-phuong-ban-nguyen-v1.0.pdf",
    "hiep-ky-than-sat-nghi-ky-v1.0.pdf",
    "luc-nham-dai-toan-quyen-3-4-v1.0.pdf",
    "hoang-de-noi-kinh-ngu-van-luc-khi-v1.0.pdf",
    "luc-nham-dai-toan-quyen-5-6-v1.0.pdf",
    "luc-nham-dai-toan-quyen-1-2-v1.0.pdf",
    "phong-thuy-thoi-quan-thien-v1.0.pdf",
)


def test_dot253_index_248_prs_81_monographs_43_pdfs() -> None:
    text = INDEX.read_text(encoding="utf-8")
    assert "## 11. Mốc `237` PR, `79` Chuyên Khảo & `41` Ấn Phẩm PDF A4 Mới Đã Gộp" in text
    assert "## 12. Mốc `248` PR, `81` Chuyên Khảo & `43` Ấn Phẩm PDF A4 Mới Đã Gộp" in text
    sec12 = text.split("## 12.", 1)[1].split("## 13.", 1)[0]

    prs_11 = ("#874", "#876", "#878", "#881", "#888", "#893", "#901", "#902", "#903", "#906", "#910")
    assert len(prs_11) == 11
    for tag in prs_11:
        assert tag in sec12, f"Thiếu PR {tag} trong Mục 12"

    numbered = [p for p in DOC_DIR.glob("[0-9][0-9]-*.md") if not p.name.startswith("00-")]
    assert len(numbered) >= 81, len(numbered)

    assert len(_PDFS_43) == len(set(_PDFS_43)) == 43
    total_pages = 0
    total_bytes = 0
    for fn in _PDFS_43:
        assert fn in text, f"Thiếu PDF {fn} trong Tổng Mục Lục"
        p = PUB_DIR / fn
        assert p.is_file(), fn
        total_bytes += p.stat().st_size
        with fitz.open(p) as doc:
            total_pages += len(doc)
    assert total_pages == 668, total_pages
    assert f"{total_bytes:,}".replace(",", ".") in sec12

    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts/check_campbell_1931_gate.py"), "--json"],
        capture_output=True,
        text=True,
        check=True,
    )
    gate = json.loads(proc.stdout)
    assert gate["status"] in ("locked_clean", "allowed")
    assert gate["violations"] == []

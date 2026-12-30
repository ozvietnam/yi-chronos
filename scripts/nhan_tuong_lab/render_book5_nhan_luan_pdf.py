#!/usr/bin/env python3
"""Kết xuất ấn phẩm PDF A5 nhúng sẵn cho sách cổ thứ 5:
Nhân Luân Đại Thống Phú (Khâm Định Tứ Khố Toàn Thư · Trương Hành Giản & Tiết Diên Niên).

- Đọc trực tiếp từ `data/restored_books/nhan-tuong-nhan-luan-dai-thong-phu-pd/content.md`
  (không sửa `content.md`, giữ nguyên `bytes_utf8` và khóa `test_w8_pd_nhanluan_lucnham.py`).
- Hạ cấp tiêu đề `# ` -> `## ` và `## ` -> `### ` trong bộ nhớ để giữ đủ 10 chương Phần 1..10
  lên Mục lục bấm được.
- Chặn hoàn toàn tải tài nguyên ngoài mạng (`url_fetcher`), nhúng 2 sơ đồ SVG giải phẫu.
- Tự động kiểm chứng `fitz` sau khi xuất PDF (0 mã máy, đủ 3 hộp `Lưu ý đọc phản biện`).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-nhan-luan-dai-thong-phu-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
CONTENT_PATH = BOOK_DIR / "content.md"
MANIFEST_PATH = BOOK_DIR / "manifest.json"
PDF_FILENAME = "nhan-tuong-nhan-luan-dai-thong-phu-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME

FORBIDDEN_IN_PDF = (
    "t_now",
    "t_0",
    "Iron Rule",
    "Zero-Storage",
    "PII",
    "ADR-",
    "PUBLIC-DOMAIN",
    "A/L/W",
    "FACS trung tính",
    "ORD-",
    "sha256=",
    "<!-- page",
    "#### ",
)


def _normalize_md_for_a5(raw_md: str) -> str:
    """Bỏ đánh dấu `<!-- page N -->`, `---` phân trang, và hạ bậc tiêu đề để lên Mục lục."""
    out_lines: list[str] = []
    for line in raw_md.splitlines():
        stripped = line.strip()
        if re.fullmatch(r"<!--\s*page\s+\d+\s*-->", stripped):
            continue
        if stripped == "---":
            continue
        if line.startswith("## "):
            out_lines.append("#" + line)
        elif line.startswith("# "):
            out_lines.append("#" + line)
        else:
            out_lines.append(line)
    return "\n".join(out_lines).strip() + "\n"


def main() -> int:
    b4.ROOT = ROOT
    b4.SVG_DIR = ROOT / "docs" / "nghien-cuu-nhan-tuong" / "hinh"

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    raw_md = CONTENT_PATH.read_text(encoding="utf-8")
    norm_md = _normalize_md_for_a5(raw_md)

    # Giữ tương thích với nhãn "Mười phần Cốt Pháp & Khí Sắc" + 2 sơ đồ giải phẫu
    svg_plates = [
        ("thap-hinh-khi-than-tam.svg", "Tháp 4 bậc Hình < Khí < Thần < Tâm"),
        ("tam-dinh-ngu-quan.svg", "Sơ đồ Tam Đình & Ngũ Quan"),
    ]
    for svg_fn, _ in svg_plates:
        svg_raw = (b4.SVG_DIR / svg_fn).read_text(encoding="utf-8")
        for bad in FORBIDDEN_IN_PDF:
            assert bad not in svg_raw, f"{svg_fn} chứa chuỗi cấm {bad!r}"

    pages, nbytes = b4._render_book_pdf(
        manifest["title_vi"],
        "Khâm Định Tứ Khố Toàn Thư · 10 phần Cốt Pháp, Khí Sắc & 3 lưu ý đọc phản biện",
        manifest["author"],
        norm_md,
        svg_plates,
        OUT_PDF,
    )

    import fitz

    with fitz.open(OUT_PDF) as doc:
        full_text = "\n".join(pg.get_text("text") for pg in doc)
        for pno, pg in enumerate(doc, 1):
            for lnk in pg.get_links():
                assert not str(lnk.get("uri") or "").startswith("file://"), f"p.{pno} file://"
            for fnt in pg.get_fonts():
                assert "LastResort" not in str(fnt[3]), f"p.{pno} LastResort font"
    flat_text = re.sub(r"\s+", " ", full_text)
    flat_low = flat_text.lower()
    for bad in FORBIDDEN_IN_PDF:
        assert bad not in full_text and bad not in flat_text, f"{PDF_FILENAME} còn lọt {bad!r}"
    review_boxes = flat_text.count("Lưu ý đọc phản biện")
    assert review_boxes == 3, f"Cần đủ 3 hộp Lưu ý đọc phản biện, thấy {review_boxes}"
    assert "định kiến giới" in flat_low, "Thiếu lưu ý phản biện Phần 9"
    assert "không thay thế chẩn đoán y khoa" in flat_low, "Thiếu lưu ý phản biện Phần 10"

    manifest["published_pdf"] = f"data/published/{PDF_FILENAME}"
    manifest["pdf_pages"] = pages
    manifest["pdf_bytes"] = nbytes
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(
        f"OK {BOOK_ID} -> {OUT_PDF.name}: {pages} A5 pages, {nbytes} B, "
        f"review_boxes={review_boxes}, forbidden_hits=0"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

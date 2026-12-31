#!/usr/bin/env python3
"""Kết xuất lại tệp PDF A5 từ `data/restored_books/<slug>/content.md` hiện có,
tái sử dụng nguyên bộ giao diện CSS, font Việt–Hán, kiểm tra từ cấm `fitz`
của `build_4_editions_0051.py` (không phụ thuộc `/tmp/nt_0051_sources`).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent
if str(LAB_DIR) not in sys.path:
    sys.path.insert(0, str(LAB_DIR))

import build_4_editions_0051 as b4

ROOT = Path(__file__).resolve().parents[2]
b4.ROOT = ROOT
b4.RB_ROOT = ROOT / "data" / "restored_books"
b4.PUB_DIR = ROOT / "data" / "published"
b4.SVG_DIR = ROOT / "docs" / "nghien-cuu-nhan-tuong" / "hinh"

DEFAULT_PLATES: dict[str, tuple[list[tuple[str, str]], str]] = {
    "nhan-tuong-bang-giam-tam-tuong-tuan-tu": (
        [("thap-hinh-khi-than-tam.svg", "Tháp 4 bậc Hình < Khí < Thần < Tâm"), ("tam-dinh-ngu-quan.svg", "Sơ đồ Tam Đình & Ngũ Quan")],
        "Song ngữ nguyên văn Hán–Việt · Dẫn đọc đủ 4 cổ bản & phản biện đạo đức",
    ),
    "nhan-tuong-ma-y-toan-bien-thai-thanh": (
        [("tam-dinh-ngu-quan.svg", "Sơ đồ Tam Đình & Ngũ Quan"), ("thap-hinh-khi-than-tam.svg", "Tháp 4 bậc Hình < Khí < Thần < Tâm")],
        "Cổ bản trước năm 1912 · Dẫn đọc & Dịch ý tiếng Việt · Lưu trữ Thủy Kính Tập",
    ),
    "nhan-tuong-than-tuong-thiet-quan-dao-hua-phu": (
        [("tam-dinh-ngu-quan.svg", "Sơ đồ Tam Đình & Ngũ Quan"), ("long-ban-tay-cheiro.svg", "Sơ đồ bàn tay & 3 đường chỉ chính")],
        "Tuyển tập đạo đức 16 thiên Thiết Quan Đao & Hứa Phụ · Dẫn đọc & phản biện tiếng Việt",
    ),
    "nhan-tuong-tay-phuong-cheiro-galton": (
        [("long-ban-tay-cheiro.svg", "Bàn tay & 3 đường chỉ chính (Cheiro 1900)"), ("ba-ho-van-tay-galton.svg", "Ba họ vân tay chuẩn (Galton 1892)")],
        "Nguyên tác Gutenberg #36979 · Dẫn đọc tiếng Việt 13/13 chương & 3 kiểm định hiện đại",
    ),
}


def rebuild_slug(slug: str) -> None:
    import fitz

    bdir = b4.RB_ROOT / slug
    md_path = bdir / "content.md"
    man_path = bdir / "manifest.json"
    out_pdf = b4.PUB_DIR / b4.PDF_FILENAMES[slug]

    md = md_path.read_text(encoding="utf-8")
    man = json.loads(man_path.read_text(encoding="utf-8"))
    plates, subtitle = DEFAULT_PLATES[slug]

    for bad in b4.FORBIDDEN_TERMS:
        assert bad not in md, f"{slug} content.md chứa chuỗi cấm {bad!r}"
    for svg_fn, _ in plates:
        svg_raw = (b4.SVG_DIR / svg_fn).read_text(encoding="utf-8")
        for bad in b4.FORBIDDEN_TERMS:
            assert bad not in svg_raw, f"{svg_fn} chứa chuỗi cấm {bad!r}"

    pages, nbytes = b4._render_book_pdf(man["title_vi"], subtitle, man["author"], md, plates, out_pdf)

    with fitz.open(out_pdf) as pdf_doc:
        pdf_text = "\n".join(pg.get_text("text") for pg in pdf_doc)
    for bad in b4.FORBIDDEN_TERMS:
        assert bad not in pdf_text, f"{out_pdf.name} sau kết xuất vẫn chứa {bad!r}"

    man["chars"] = len(md)
    man["total_pages"] = pages
    man["pdf_bytes"] = nbytes
    man_path.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK {slug}: content={len(md)}B | pdf={out_pdf.name} ({pages} pages, {nbytes}B) | fitz_jargon=0")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("slugs", nargs="+", choices=sorted(DEFAULT_PLATES))
    args = ap.parse_args()
    for slug in args.slugs:
        rebuild_slug(slug)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

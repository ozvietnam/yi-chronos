#!/usr/bin/env python3
"""Biên dịch 2 ấn bản thực chứng tự chủ lên kệ Thư viện web (`data/restored_books/` -> `6/6` PDF).

100% nghiên cứu thực chứng tự chủ của YI-Chronos (tái lập từ `docs/nghien-cuu-bat-tu/` và
`docs/nghien-cuu-tet-2027/`), tuyệt đối không chứa bản dịch tiếng Việt hiện đại có bản quyền.

Chạy:
    .venv/bin/python3 scripts/build_pd_research_library_editions.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_ROOT = ROOT / "data/restored_books"
_REL_LINK_RE = re.compile(r"\[([^\]]+)\]\((?!https?://|mailto:|#)([^)]+)\)")


def _clean_md(md: str) -> str:
    out: list[str] = []
    in_fence = False
    for line in md.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue
        out.append(line if in_fence else _REL_LINK_RE.sub(r"\1", line))
    return "\n".join(out).strip()


def _strip_first_h1(md: str) -> str:
    lines = md.splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("# "):
            return "\n".join(lines[i + 1 :]).lstrip()
    return md


def _build_edition(
    *,
    book_id: str,
    title_vi: str,
    author: str,
    school: str,
    description: str,
    sources: list[tuple[str, str]],
) -> None:
    book_dir = OUT_ROOT / book_id
    book_dir.mkdir(parents=True, exist_ok=True)
    parts: list[str] = [
        f"# {title_vi}",
        "",
        f"> **{author}** · Ấn bản thực chứng tự chủ (`PUBLIC-DOMAIN`, YI-Chronos, 12/2026). {description}",
        "",
    ]
    for rel_path, heading in sources:
        src = ROOT / rel_path
        if not src.is_file():
            raise FileNotFoundError(f"Thiếu nguồn: {src}")
        cleaned = _clean_md(_strip_first_h1(src.read_text(encoding="utf-8")))
        parts.extend([f"## {heading}", "", cleaned, ""])

    content = "\n".join(parts).strip() + "\n"
    (book_dir / "content.md").write_text(content, encoding="utf-8")

    manifest = {
        "book_id": book_id,
        "title_vi": title_vi,
        "author": author,
        "year": 2026,
        "school": school,
        "language_orig": "vi",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "extractor": "lop_chu",
        "bookflow_stage": "6/6 (xuất bản trực tiếp trên Thư viện web + export-pdf WeasyPrint)",
        "paradigm": "Thực chứng thiên văn JPL DE440s, tỷ lệ nền Wilson 95% & kiểm định bác bỏ — không tiên tri cứng.",
        "chars": len(content),
    }
    (book_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"OK {book_id}: {len(content)} chars")


def main() -> int:
    _build_edition(
        book_id="bat-tu-thuc-chung-tong-hop",
        title_vi="Bát Tự Thực Chứng — Tổng Tập 6 Chuyên Khảo (v1.0)",
        author="Viện Bát Tự Thực Chứng · YI-Chronos",
        school="bat_tu",
        description="Tổng hợp đo đạc không gian 518.400 bộ, khí hậu, độ mỏng manh Barnum, kiểm mù giờ sinh và Bát Tự Hà Lạc.",
        sources=[
            ("docs/nghien-cuu-bat-tu/README.md", "Tổng Quan Phương Pháp Luận"),
            ("docs/nghien-cuu-bat-tu/01-GIAI-PHAU-TOAN-HOC-KHI-HAU-VA-3-PHEP-THU-BAC-BO.md", "Chuyên khảo 1 — Toán Học, Khí Hậu & 3 Phép Thử Bác Bỏ"),
            ("docs/nghien-cuu-bat-tu/02-DO-MONG-MANH-BARNUM-THOI-GIAN-VA-KIEM-MU-LICH-SU.md", "Chuyên khảo 2 — Barnum Thời Gian & Kiểm Mù Lịch Sử"),
            ("docs/nghien-cuu-bat-tu/03-PHAP-Y-VAN-BAN-THAC-THONG-TIN-VA-TONG-KET-SU-MENH-11-THI-NGHIEM.md", "Chuyên khảo 3 — Pháp Y Văn Bản & Tổng Kết 11 Thí Nghiệm"),
            ("docs/nghien-cuu-bat-tu/04-KIEM-MU-TIM-GIO-SINH-VA-LOI-BAT-BIEN-12-CANH.md", "Chuyên khảo 4 — Kiểm Mù Tìm Giờ Sinh & Lời Bất Biến 12 Canh"),
            ("docs/nghien-cuu-bat-tu/05-GIAI-PHAU-THUC-CHUNG-BAT-TU-HA-LAC-VA-QUY-DAO-384-HAO.md", "Chuyên khảo 5 — Bát Tự Hà Lạc & Quỹ Đạo 384 Hào"),
            ("docs/nghien-cuu-bat-tu/06-KIEM-CHUNG-LUC-THONG-KE-N300-BENH-THUOC-VA-KIEM-TOAN-12-MO-DUN.md", "Chuyên khảo 6 — Thống Kê N=300, Bệnh–Thuốc & 12 Mô-đun"),
        ],
    )
    _build_edition(
        book_id="trach-nhat-xong-dat-tet-2027",
        title_vi="Trạch Nhật, Xuất Hành & Xông Đất Tết Đinh Mùi 2027 (Thực Chứng)",
        author="Viện Bát Tự Thực Chứng · YI-Chronos",
        school="lich_phong_thuy",
        description="Quy chiếu Hiệp Kỷ Biện Phương Thư (PUBLIC-DOMAIN), Hạc Thần 60 Hoa Giáp và tỷ lệ nền 3.600 cặp Hoa Giáp.",
        sources=[
            ("docs/nghien-cuu-tet-2027/01-TET-DINH-MUI-2027-XUAT-HANH-KHAI-TRUONG.md", "Phần 1 — Xuất Hành, Khai Trương & Mở Hàng Tết Đinh Mùi 2027"),
            ("docs/nghien-cuu-tet-2027/04-XONG-DAT-KHAI-TRUONG-VA-TY-LE-NEN-60-TUOI-2027.md", "Phần 2 — Xông Đất & Tỷ Lệ Nền 3.600 Cặp Hoa Giáp 2027"),
            ("docs/nghien-cuu-tet-2027/02-KIEM-CHUNG-THAN-SO-PYTAGO-CHALDEAN-BARNUM.md", "Phụ lục — Kiểm Chứng Barnum Thần Số Học Pytago & Chaldean"),
        ],
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

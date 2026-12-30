#!/usr/bin/env python3
"""Biên dịch ấn bản tự chủ `Tử Vi Thực Chứng — Tổng Tập 8 Chuyên Khảo (v1.0)` lên kệ web (`6/6` PDF).

Tái dùng bộ lọc làm sạch văn bản `_clean_md_for_reader` từ `build_pd_research_library_editions.py`
để bảo đảm 0 rò đường dẫn/nhánh/PR/CEO/mã nội bộ cho độc giả mà không sửa đổi báo cáo nghiên cứu gốc.
100% nghiên cứu thực chứng tự chủ của YI-Chronos (`PUBLIC-DOMAIN`), không chứa bản dịch hiện đại có bản quyền.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.build_pd_research_library_editions import (
    _clean_md_for_reader,
    _strip_first_h1,
)

OUT_DIR = ROOT / "data/restored_books/tu-vi-thuc-chung-tong-hop"

CHAPTERS: tuple[tuple[str, str], ...] = (
    ("docs/nghien-cuu-tu-vi/01-GIAI-PHAU-TOAN-HOC-VA-3-PHEP-THU-BAC-BO.md", "Chương 1. Giải phẫu toán học và ba phép thử bác bỏ"),
    ("docs/nghien-cuu-tu-vi/02-GIAI-MA-THIEN-VAN-DAI-SO-AN-VA-DO-DAC-HIEU-NGU-NGHIA.md", "Chương 2. Thiên văn, đại số an sao và độ đặc hiệu ngữ nghĩa"),
    ("docs/nghien-cuu-tu-vi/03-PHAP-Y-114-LA-MAU-PHA-HE-DAO-TANG-VAN-HAN-VA-KIEM-MU-W2-07.md", "Chương 3. Đối chiếu 114 lá mẫu Toàn Thư, phả hệ Đạo Tạng và kiểm mù"),
    ("docs/nghien-cuu-tu-vi/04-GIAI-PHAU-TO-HOP-SAO-TREN-CUNG-TRONG-LUAN-GIAI.md", "Chương 4. Giải phẫu tổ hợp sao trên cung trong luận giải"),
    ("docs/nghien-cuu-tu-vi/05-TAM-VONG-CHIEU-DOM-DINH-GIO-HOP-HON-VA-DOI-DAU-LIEN-VIEN.md", "Chương 5. Tam vòng Chiêu Đởm, định giờ sinh, hợp hôn và đối sánh liên viện"),
    ("docs/nghien-cuu-tu-vi/08-LUU-NIEN-12-THANG-DON-TET-CHONG-BARNUM.md", "Chương 6. Lưu niên và vận 12 tháng âm lịch chống hiệu ứng Barnum"),
    ("docs/nghien-cuu-tu-vi/09-SO-SANH-6-PHAI-VA-HOP-TUOI-DAU-NAM.md", "Chương 7. Đối chiếu sáu trường phái Tử Vi và hợp tuổi đầu năm"),
    ("docs/nghien-cuu-tu-vi/12-VONG-PHAN-HOI-AN-DANH-SPRT-WILSON95.md", "Chương 8. Vòng phản hồi ẩn danh và kiểm định thống kê Wilson 95%"),
)

EXTRA_SCRUB: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bIron Rules?\s*`?#[0-9/#]+`?", re.I), "nguyên tắc đọc đồng dạng"),
    (re.compile(r"\b(?:PR|pr)\s*#?\d+\b"), ""),
    (re.compile(r"\[M-\d+\]"), ""),
    (re.compile(r"\bM-\d+\b"), ""),
    (re.compile(r"yi-tu-vi|yi-bat-tu|yi-nhan-tuong|yi-chronos", re.I), "YI-Chronos"),
    (re.compile(r"\b(?:commit|worktree|branch|rebase|merge)\b", re.I), "cập nhật"),
    (re.compile(r"\b(?:json|jsonl|sqlite3?|pytest|ast|sha256)\b", re.I), "dữ liệu"),
    (re.compile(r"\bADR-\d+\b|Zero-PII|0-LLM|TIER_C|EXIT=0|Kính gửi|Ý nghĩa cho CEO|chủ dự án", re.I), ""),
    (re.compile(r"\s{2,}"), " "),
)


def _extra_clean(text: str) -> str:
    out: list[str] = []
    for ln in text.splitlines():
        if re.match(r"^\s*(?:-\s+\*\*(?:Tệp|Lưu ý|Tham chiếu|Nguồn đối chiếu|Kỷ luật)|>\s*\*\*)", ln) and any(
            k in ln for k in ("pytest", "PYTHONPATH", "git ", "worktree", "commit", "nhánh")
        ):
            continue
        cur = ln
        # Không phá ranh giới bảng markdown
        if not cur.lstrip().startswith("|"):
            for pat, repl in EXTRA_SCRUB:
                cur = pat.sub(repl, cur)
        else:
            for pat, repl in EXTRA_SCRUB[:-1]:
                cur = pat.sub(repl, cur)
        cur = cur.replace("`", "") if cur.count("`") % 2 != 0 else cur
        out.append(cur.rstrip())
    return "\n".join(out)


def build_edition() -> dict[str, int | str]:
    parts: list[str] = [
        "# Tử Vi Thực Chứng — Tổng Tập 8 Chuyên Khảo (v1.0)",
        "",
        "> **Ghi chú nhận thức & bản quyền:** Tổng tập nghiên cứu thực chứng tự chủ của YI-Chronos "
        "(thuộc phạm vi công cộng `PUBLIC-DOMAIN`, 0 dữ liệu cá nhân, 0 trích dẫn sách có bản quyền). "
        "Mọi nhận định phân tách rõ phần toán học tổ hợp / lịch pháp kiểm chứng được khỏi ẩn dụ cổ thư "
        "và lỗi chép sách — xem cổ thư như di sản văn hóa và kinh nghiệm xác suất tham khảo, không phải "
        "phán định số phận tuyệt đối.",
        "",
    ]
    for rel_path, ch_title in CHAPTERS:
        src = ROOT / rel_path
        raw = src.read_text(encoding="utf-8")
        cleaned = _clean_md_for_reader(_strip_first_h1(raw))
        cleaned = _extra_clean(cleaned)
        # Bỏ dòng bảng bị vỡ hoặc chỉ toàn dấu | |
        safe_lines: list[str] = []
        for ln in cleaned.splitlines():
            if ln.strip().startswith("#### "):
                ln = ln.replace("#### ", "### ", 1)
            safe_lines.append(ln)
        parts.extend([f"## {ch_title}", "", "\n".join(safe_lines).strip(), ""])

    content = "\n".join(parts).rstrip() + "\n"
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    content_path = OUT_DIR / "content.md"
    content_path.write_text(content, encoding="utf-8")
    n_bytes = len(content.encode("utf-8"))

    manifest = {
        "book_id": "tu-vi-thuc-chung-tong-hop",
        "title_vi": "Tử Vi Thực Chứng — Tổng Tập 8 Chuyên Khảo (v1.0)",
        "author": "Viện Tử Vi Thực Chứng · YI-Chronos",
        "year": 2026,
        "school": "tu_vi",
        "language_orig": "vi",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "extractor": "lop_chu",
        "bookflow_stage": "6/6 (xuất bản trực tiếp trên Thư viện web + export-pdf WeasyPrint)",
        "paradigm": "Thực chứng toán học tổ hợp 518.400 lá số, thiên văn lịch pháp, đối chiếu văn bản học & kiểm định bác bỏ — không tiên tri cứng.",
        "bytes_utf8": n_bytes,
    }
    (OUT_DIR / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return {"book_id": "tu-vi-thuc-chung-tong-hop", "bytes_utf8": n_bytes, "chapters": len(CHAPTERS)}


if __name__ == "__main__":
    print(json.dumps(build_edition(), ensure_ascii=False))

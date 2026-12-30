#!/usr/bin/env python3
"""Đợt 15: Làm dày `index_12_tang.json` cho Book #4 (Galton 1892 đủ 13 chương + Cheiro + 3 kiểm định hiện đại)
và dọn sạch `snake_case` còn sót (`lo_au_chi_tay=true`) trong bản ghi cũ.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOOK_DIR = ROOT / "data" / "restored_books" / "nhan-tuong-tay-phuong-cheiro-galton"
CONTENT_PATH = BOOK_DIR / "content.md"
INDEX_PATH = BOOK_DIR / "index_12_tang.json"
MANIFEST_PATH = BOOK_DIR / "manifest.json"

STOP_BOUNDARY = (
    "Khóa thứ bậc Hình < Khí < Thần < Tâm. Đây là khung đọc tham chiếu văn hóa và lịch sử khoa học "
    "thuộc phạm vi công cộng, phục vụ tự quán sát hiện tại; không thay thế chẩn đoán y khoa, "
    "không kỳ thị ngoại hình bẩm sinh và không lưu ảnh hay dữ liệu sinh trắc cá nhân."
)


def main() -> None:
    existing = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    # Giữ 2 chuyên khảo cốt lõi đã có, làm sạch snake_case trong văn bản hiển thị
    base_monos = existing.get("monographs") or []
    cleaned_base = json.loads(
        json.dumps(base_monos, ensure_ascii=False).replace(
            "(lo_au_chi_tay=true)", "(người đọc lo lắng về đường chỉ tay ngắn hoặc đứt)"
        )
    )
    existing_slugs = {m["slug"] for m in cleaned_base}

    md = CONTENT_PATH.read_text(encoding="utf-8")
    # Tách toàn bộ 13 chương Galton trong `content.md`
    pat = re.compile(r"### (Chapter ([IVX]+) · [^\n]+)\n(.*?)\n\*\*Bình giải tiếng Việt:\*\* ([^\n]+)", re.S)
    chapters = pat.findall(md)
    assert len(chapters) == 13, f"Kỳ vọng đủ 13 chương Galton, tìm thấy {len(chapters)}"

    new_monos = list(cleaned_base)
    for title_line, roman, body, note_vi in chapters:
        slug = f"galton-1892-ch-{roman.lower()}"
        if slug in existing_slugs:
            continue
        quote = " ".join(
            ln.lstrip("> ").strip() for ln in body.splitlines() if ln.strip().startswith(">")
        )[:1100]
        new_monos.append({
            "slug": slug,
            "kind": "CLASSICAL_CHAPTER",
            "school": "nhan_tuong_hoc",
            "title_vi": title_line,
            "title_zh": f"Francis Galton (1892) · Chapter {roman}",
            "primary_source_url": "https://www.gutenberg.org/ebooks/36979",
            "source_license_spdx": "PUBLIC-DOMAIN",
            "source_quote_zh": quote,
            "summary_vi": note_vi.strip(),
            "author_context": {
                "era_vi": "Cuối thế kỷ XIX (1892)",
                "authors_vi": "Sir Francis Galton (1822–1911)",
                "foundational_axioms_vi": "Phân loại hình thái đường vân tay bằng thống kê quần thể (Arch 6,5%, Loop 67,5%, Whorl 26,0%).",
                "polemical_target_vi": "Mọi suy diễn bói tính cách, năng lực hay số phận từ dấu vân tay.",
            },
            "epistemic_stop_boundary_vi": STOP_BOUNDARY,
        })

    # 3 kiểm định khoa học hiện đại (trích dẫn thư mục, không dán nhãn PUBLIC-DOMAIN cho bài báo hiện đại)
    modern_specs = [
        (
            "empirical-ward-2018-selfie",
            "Kiểm định hiện đại · Ward et al. (2018): Biến dạng góc chụp gần 30 cm",
            "Ward, Ward, Fried & Paskhover (2018), JAMA Facial Plastic Surgery",
            "Chụp selfie ở 30 cm khiến chiều rộng mũi biểu kiến tăng khoảng ~29–30% so với chuẩn chân dung 1,5 m.",
        ),
        (
            "empirical-ekman-1978-facs",
            "Kiểm định hiện đại · Ekman & Friesen (1978): Hệ mã chuyển động cơ mặt FACS",
            "Ekman & Friesen (1978), Facial Action Coding System (FACS)",
            "Cơ mặt phản ánh cảm xúc và sự tập trung nhất thời (ví dụ cau mày khi nghĩ sâu hoặc mệt), tuyệt đối không mã hóa đạo đức hay vận mệnh dài hạn.",
        ),
        (
            "empirical-honekopp-2010-2d4d",
            "Kiểm định hiện đại · Hönekopp & Watson (2010): Giới hạn tự đo tỷ số ngón 2D:4D",
            "Hönekopp & Watson (2010), American Journal of Human Biology",
            "Tỷ số độ dài ngón trỏ/áp út tự đo thủ công chỉ đạt độ tin cậy khoảng ~46% so với đo chuẩn, không dùng để suy đoán tính cách hay năng lực.",
        ),
    ]
    for slug, title_vi, citation_ref, summary_vi in modern_specs:
        if slug in existing_slugs:
            continue
        new_monos.append({
            "slug": slug,
            "kind": "EMPIRICAL_CHECK",
            "school": "nhan_tuong_hoc",
            "title_vi": title_vi,
            "title_zh": title_vi,
            "citation_ref": citation_ref,
            "source_license_spdx": "CITATION-ONLY",
            "source_quote_zh": "",
            "summary_vi": summary_vi,
            "epistemic_stop_boundary_vi": STOP_BOUNDARY,
        })

    out_idx = {
        "book_id": existing["book_id"],
        "schema": "strata12-v1",
        "monograph_count": len(new_monos),
        "monographs": new_monos,
    }
    text = json.dumps(out_idx, ensure_ascii=False, indent=2) + "\n"
    INDEX_PATH.write_text(text, encoding="utf-8")

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    manifest["monograph_count"] = len(new_monos)
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK Book #4 index_12_tang.json: {len(text)}B ({len(new_monos)} monographs)")


if __name__ == "__main__":
    main()

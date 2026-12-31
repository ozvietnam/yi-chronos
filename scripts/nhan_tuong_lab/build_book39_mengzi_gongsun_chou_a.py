#!/usr/bin/env python3
"""Biên soạn ấn phẩm kinh điển thứ 39 thuộc phạm vi công cộng (Kinh điển Nho gia):
Mạnh Tử · Công Tôn Sửu Thượng (孟子·公孫丑上 · zh.wikisource.org, oldid=14260245).

- Mở cặp ấn phẩm thứ 20 (**20 Á Đông + 20 Phương Tây = 40**), đối chiếu với
  *Hippocrates (Adams dịch 1849) · Quan Sát Khí Sắc* (#40) về tâm bất động, ý chí dẫn khí,
  nuôi dưỡng hạo nhiên chi khí tự nhiên không gượng ép và bốn mầm thiện trong hành vi.
- Đọc trực tiếp nguyên bản từ `/tmp/mengzi_gongsun_chou_a.json` (HTTP 200).
- Giữ vững thứ bậc Hình < Khí < Thần < Tâm; cột 1 bảng từ điển thuần Hán tự thông dụng.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-mengzi-duong-khi-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-mengzi-duong-khi-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_JSON = Path("/tmp/mengzi_gongsun_chou_a.json")
SRC_READABLE_URL = "https://zh.wikisource.org/wiki/孟子/公孫丑上"

FORBIDDEN_IN_PROSE = (
    "t_now",
    "t_0",
    "Iron Rule",
    "Zero-Storage",
    "PII",
    "ADR-",
    "PUBLIC-DOMAIN",
    "A/L/W",
    "FACS",
    "Cheirognomy",
    "Cheiromancy",
    "ORD-",
    "sha256=",
    "{{",
    "}}",
)

STOP_BOUNDARY = (
    "Khóa thứ bậc Hình < Khí < Thần < Tâm (Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành). "
    "Tư liệu kinh điển văn hóa phạm vi công cộng (Mạnh Tử · Công Tôn Sửu Thượng, zh.wikisource.org). "
    "Chỉ dùng để tự quán sát nếp nuôi dưỡng nội lực, giữ bình tĩnh và sự điều độ không gượng ép — "
    "không thay thế tư vấn y khoa, không dùng để đoán vận mệnh từ ngoại hình."
)

AUTHOR_CTX = {
    "era_vi": "Thời Chiến Quốc (~TK IV TCN · zh.wikisource.org)",
    "authors_vi": "Mạnh Tử (孟子) — Thiên Công Tôn Sửu Thượng",
    "foundational_axioms_vi": "Ý chí ngay thẳng dẫn dắt khí lực; nuôi dưỡng khí sắc cần sự bền bỉ tự nhiên chứ không nóng vội gượng ép.",
    "polemical_target_vi": "Lối giữ vẻ ngoài cứng nhắc hoặc nóng vội tìm phép màu làm đổi khí sắc trong chốc lát.",
}


def _lex_table(rows: list[tuple[str, str, str, str]]) -> str:
    out = [
        "**Từ điển 4 cột**",
        "",
        "| Thuật ngữ gốc | Bình giải cổ | Hán Việt / Thuật ngữ | Giải nghĩa hiện đại |",
        "| --- | --- | --- | --- |",
    ]
    for a, b, c, d in rows:
        out.append(f"| {a} | {b} | {c} | {d} |")
    return "\n".join(out)


def _clean_ws(raw: str) -> str:
    t = re.sub(r"\{\{[^{}]*\}\}", "", raw)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", "", t)


def main() -> int:
    page = next(iter(json.loads(SRC_JSON.read_text(encoding="utf-8"))["query"]["pages"].values()))
    rev = page["revisions"][0]
    revid = rev["revid"]
    ch_url = f"https://zh.wikisource.org/w/index.php?oldid={revid}"
    clean_src = _clean_ws(rev["slots"]["main"]["*"])

    chapters = [
        (
            "mengzi-01-bat-dong-tam",
            "Chương 1 · Giữ lòng vững trước biến động",
            "公孫丑上 · 不動心",
            "我四十不動心",
            "Bàn về độ vững của *Thần*: không phải mặt lạnh vô cảm, mà là **sự điềm tĩnh tích lũy qua nhiều năm trải nghiệm** khiến trước lời khen chê hay áp lực vẫn giữ được nhịp thở đều và ánh mắt sáng.",
            [
                ("四十", "歷練之齡", "Tứ thập", "Độ vững vàng đến từ rèn luyện lâu năm chứ không sẵn có"),
                ("不動", "臨事不慌", "Bất động", "Không hoảng loạn hay đánh mất chừng mực khi gặp việc lớn"),
                ("心", "內在定力", "Định lực", "Trụ cột bên trong nâng đỡ toàn bộ khí sắc bên ngoài"),
            ],
            "Sự bình tĩnh là năng lực học được qua thực hành mỗi ngày, không phải đặc quyền bẩm sinh.",
        ),
        (
            "mengzi-02-chi-vi-khi-suai",
            "Chương 2 · Ý chí dẫn đường, khí đầy cơ thể",
            "公孫丑上 · 志與氣",
            "志，氣之帥也；氣，體之充也",
            "Mệnh đề đặt trọn cấu trúc *Hình < Khí < Thần < Tâm* của Nho gia: **ý hướng trong tâm làm người cầm lái, còn khí lực (hơi thở, năng lượng sống) là thứ lấp đầy cơ thể**. Đối chiếu *Hippocrates* (#40): khí sắc đổi ngay theo nhịp thở và sức lực.",
            [
                ("志", "方向心念", "Chí", "Sự tập trung và mục tiêu ngay thẳng trong tâm"),
                ("氣", "呼吸活力", "Khí", "Năng lượng sinh lý, hơi thở và sắc thái tươi tỉnh"),
                ("體之充", "充盈全身", "Thể chi sung", "Thân thể đủ sức ngủ nghỉ thì dáng ngồi tự vững"),
            ],
            "Mỗi khi cảm thấy uể oải, xem lại giấc ngủ và hơi thở trước khi tự trách mình yếu kém.",
        ),
        (
            "mengzi-03-tri-ky-chi",
            "Chương 3 · Giữ chí ngay, không làm rối khí lực",
            "公孫丑上 · 無暴其氣",
            "持其志，無暴其氣",
            "Lời nhắc thiết thực hai chiều: vừa giữ định hướng tinh thần rõ ràng, vừa **đừng cưỡng ép cơ thể bằng thức khuya, giận dữ hay thở gấp**. Nuôi khí hài hòa mới giữ được thần thái lâu bền.",
            [
                ("持其志", "守住初衷", "Trì kỳ chí", "Giữ nhịp sống có mục tiêu rõ mà không lao lực"),
                ("無暴", "不加傷擾", "Vô bạo", "Tránh kéo dài căng thẳng hay phản ứng bộc phát"),
                ("其氣", "自身氣機", "Kỳ khí", "Nhịp điều hòa của cơ thể và giọng nói mỗi ngày"),
            ],
            "Một giấc ngủ sâu và bữa ăn đều đặn hiệu quả hơn mọi lời khuyên gồng mình giữ thần thái.",
        ),
        (
            "mengzi-04-hao-nhien-chi-khi",
            "Chương 4 · Nuôi khí lực ngay thẳng khoan thai",
            "公孫丑上 · 浩然之氣",
            "我善養吾浩然之氣",
            "Hạo nhiên chi khí không phải phép thần bí, mà là **cảm giác vững dạ khi sống ngay thẳng lâu ngày**. Không hổ thẹn với lương tâm thì giọng nói đĩnh đạc, vai gáy thả lỏng và ánh mắt dễ gặp ánh nhìn người đối diện.",
            [
                ("善養", "循序滋養", "Thiện dưỡng", "Nuôi dưỡng đều đặn qua việc tử tế nhỏ hằng ngày"),
                ("浩然", "寬廣正大", "Hạo nhiên", "Cảm giác thoáng đãng, không quanh co gượng ép"),
                ("氣", "神氣總體", "Thần khí", "Sức lan tỏa chân thành từ nếp sống nhất quán"),
            ],
            "Không dùng hai chữ khí sắc để phân chia sang hèn; sự tử tế luôn nuôi dưỡng vẻ tự tin lành mạnh.",
        ),
        (
            "mengzi-05-khong-nho-ma-keo",
            "Chương 5 · Đừng nóng vội ép mầm xanh lớn mau",
            "公孫丑上 · 揠苗助長",
            "助之長者，揠苗者也",
            "Ẩn dụ nổi tiếng về người nóng ruột kéo lúa lên cho mau cao rồi làm chết cả ruộng. **Việc cải thiện giọng nói, tư thế hay thần sắc đều cần thời gian tích lũy tự nhiên** — ép gồng quá mức chỉ tạo thêm vẻ căng thẳng.",
            [
                ("助長", "急躁強求", "Trợ trưởng", "Nôn nóng muốn thấy thay đổi trong vài giờ"),
                ("揠苗", "拔苗反害", "Át miêu", "Ép cười gượng hoặc cố nén cảm xúc gây phản tác dụng"),
                ("自然", "順時而成", "Thuận nhịp", "Cho cơ thể thời gian thích nghi bền vững qua từng tuần"),
            ],
            "Thực hành một điều chỉnh nhỏ vừa sức luôn bền hơn đặt mục tiêu khắc nghiệt rồi bỏ cuộc.",
        ),
        (
            "mengzi-06-tu-doan-hanh-vi",
            "Chương 6 · Lòng trắc ẩn là gốc phẩm chất",
            "公孫丑上 · 四端之心",
            "惻隱之心，仁之端也",
            "Lời khép nhân văn cho cặp sách thứ **20**: điều quý giá nhất hiện ra ở con người là **bốn mầm thiện trong hành vi — thương cảm, tự trọng, khiêm nhường và phân biệt đúng sai** (*Tâm & Ngôn hành* tối thượng).",
            [
                ("惻隱", "同理關懷", "Trắc ẩn", "Sự quan tâm thật lòng khi thấy người khác gặp khó"),
                ("端", "初始萌芽", "Đoan", "Hạt mầm có sẵn ở mọi người để nuôi lớn mỗi ngày"),
                ("仁", "善待他人", "Nhân", "Lòng tốt hiện rõ qua cách cư xử bền bỉ lâu dài"),
            ],
            "Thực hành 7 ngày: mở đầu mỗi buổi sáng bằng một nhịp thở chậm và một lời nói tử tế chân thành.",
        ),
    ]

    for slug, _, _, quote_zh, _, _, _ in chapters:
        needle = re.sub(r"\s+", "", quote_zh)
        assert needle in clean_src, f"Trích dẫn KHÔNG khớp nguyên văn Wikisource ở {slug}: {quote_zh}"

    md_parts = [
        "**Tác giả:** *Mạnh Tử · Thiên Công Tôn Sửu Thượng* (孟子·公孫丑上)",
        "",
        f"**Nguồn công cộng:** {SRC_READABLE_URL} (mã bản: {revid}) · Cặp đối chiếu thứ 20",
        "",
    ]
    monographs = []

    for slug, title_vi, title_zh, quote_zh, guide_vi, lex_rows, crit_vi in chapters:
        md_parts.extend([
            f"## {title_vi}",
            "",
            f"*Nguyên mục:* {title_zh} · Nguồn: {ch_url}",
            "",
            f"> {quote_zh}",
            "",
            f"**Dẫn đọc & Dịch ý tiếng Việt:** {guide_vi}",
            "",
            _lex_table(lex_rows),
            "",
            f"**Lưu ý đọc phản biện:** {crit_vi}",
            "",
        ])
        monographs.append({
            "slug": slug,
            "kind": "CLASSICAL_CHAPTER",
            "school": "nhan_tuong_hoc",
            "title_vi": title_vi,
            "title_zh": title_zh,
            "primary_source_url": ch_url,
            "source_license_spdx": "PUBLIC-DOMAIN",
            "source_quote_zh": quote_zh,
            "summary_vi": re.sub(r"[*`]", "", guide_vi),
            "epistemic_stop_boundary_vi": f"{STOP_BOUNDARY} {re.sub(r'[*`]', '', crit_vi)}",
            "author_context": AUTHOR_CTX,
        })

    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    content_md = "\n".join(md_parts).strip() + "\n"
    for bad in FORBIDDEN_IN_PROSE:
        assert bad.lower() not in content_md.lower(), f"Từ cấm trong content.md: {bad!r}"
    (BOOK_DIR / "content.md").write_text(content_md, encoding="utf-8")

    title_vi = "Mạnh Tử · Dưỡng Khí & Bất Động Tâm"
    subtitle = "Bản dịch chọn lọc 6 đoạn về ý chí dẫn khí, nuôi nội lực tự nhiên và bốn mầm thiện"
    author = "Mạnh Tử (Kinh điển Nho gia · Song ngữ Hán–Việt)"
    page_count, nbytes = b4._render_book_pdf(title_vi, subtitle, author, content_md, [], OUT_PDF)

    import fitz  # noqa: PLC0415

    with fitz.open(OUT_PDF) as doc:
        pdf_txt = "\n".join(p.get_text("text") for p in doc)
        for pno, page in enumerate(doc, 1):
            for lnk in page.get_links():
                assert not str(lnk.get("uri") or "").startswith("file://"), f"p.{pno} file://"
            for fnt in page.get_fonts(full=True):
                assert "LastResort" not in str(fnt[3]), f"p.{pno} LastResort font"
    flat_text = re.sub(r"\s+", " ", pdf_txt)
    for bad in FORBIDDEN_IN_PROSE:
        assert bad.lower() not in flat_text.lower(), f"Từ cấm trong PDF: {bad!r}"
    assert flat_text.count("Dẫn đọc & Dịch ý tiếng Việt") == 6

    index_payload = {
        "book_id": BOOK_ID,
        "schema": "strata12-v1",
        "monograph_count": len(monographs),
        "editorial_filter_note": (
            "Tuyển chọn 6 đoạn cốt lõi từ thiên Công Tôn Sửu Thượng (Mạnh Tử) về tâm bất động, "
            "ý chí dẫn khí, không nóng vội gượng ép và bốn mầm thiện trong hành vi."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "孟子·公孫丑上 (Mengzi — Gongsun Chou I)",
        "author": author,
        "subject_id": "nhan_tuong",
        "school": "nhan_tuong_hoc",
        "language_orig": "zh",
        "extractor": "lop_chu",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "published_pdf": f"data/published/{PDF_FILENAME}",
        "sources_http_200": [ch_url],
        "monograph_count": len(monographs),
        "total_pages": page_count,
        "pdf_pages": page_count,
        "pdf_bytes": nbytes,
        "chars": len(content_md),
    }
    (BOOK_DIR / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"OK {BOOK_ID}: content={len(content_md.encode('utf-8'))}B | "
        f"index={len(idx_text.encode('utf-8'))}B ({len(monographs)} monos) | "
        f"pdf={PDF_FILENAME} ({page_count} A5 pages, {nbytes}B) | forbidden=0"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

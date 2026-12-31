#!/usr/bin/env python3
"""Biên soạn ấn phẩm kinh điển thứ 33 thuộc phạm vi công cộng (Thời Tây Hán):
Hoài Nam Tử · Tinh Thần Huấn (淮南子·精神訓 · zh.wikisource.org, oldid=7909697).

- Mở cặp ấn phẩm thứ 17 (**17 Á Đông + 17 Phương Tây = 34**), bàn sâu về
  quan hệ giữa *Tâm–Thần–Hình*, sự giữ gìn khí lực ở năm tạng, không bào mòn tai mắt quá mức
  và nguyên tắc nghỉ ngơi bảo dưỡng thần minh.
- Đọc trực tiếp nguyên bản từ `/tmp/huainanzi_jingshen.json` (đã xác minh oldid=7909697, HTTP 200).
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

BOOK_ID = "nhan-tuong-hoai-nam-tu-tinh-than-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-hoai-nam-tu-tinh-than-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_JSON = Path("/tmp/huainanzi_jingshen.json")
SRC_READABLE_URL = "https://zh.wikisource.org/wiki/淮南子/精神訓"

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
    "Tư liệu triết học dưỡng sinh cổ điển phạm vi công cộng (Hoài Nam Tử · Tinh Thần Huấn, zh.wikisource.org). "
    "Chỉ dùng để tự quán sát nhịp nghỉ ngơi, sự tĩnh tại của tâm trí và sức bền giác quan — "
    "không thay thế chẩn đoán y khoa, không dùng để đoán vận mệnh từ ngoại hình."
)

AUTHOR_CTX = {
    "era_vi": "Thời Tây Hán (Lưu An chủ biên · zh.wikisource.org)",
    "authors_vi": "Hoài Nam Tử (淮南子 · Quyển 7: Tinh Thần Huấn)",
    "foundational_axioms_vi": "Tâm là chủ của hình hài, Thần là báu vật của Tâm; mắt tai và tinh thần đều cần nghỉ ngơi đều đặn để không hao cạn.",
    "polemical_target_vi": "Lối vắt kiệt tinh thần và giác quan liên tục mà vẫn kỳ vọng giữ được ánh mắt sáng hay thần sắc an hòa.",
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
            "jingshen-01-tinh-than-va-cot-hai",
            "Chương 1 · Thần khí và hình hài nương tựa nhau",
            "精神訓 · 精神與骨骸",
            "是故精神，天之有也；而骨骸者，地之有也",
            "Câu mở đầu đặt nền tảng hài hòa giữa *Khí–Thần* (nhịp biến động, tinh anh) và *Hình* (khung xương vững chắc): **phần mềm năng lượng và phần cứng cơ thể cùng hiện diện**, không được tách rời hay thiên lệch.",
            [
                ("精神", "神氣精微", "Thần cốt", "Sinh khí tinh anh phản ánh qua ánh mắt và độ tỉnh táo"),
                ("骨骸", "形體架構", "Cốt hài", "Nền tảng thể chất và dáng đứng vững vàng"),
                ("天之有", "清靈變動", "Tình thái", "Phần linh hoạt biến đổi theo giấc ngủ và cảm xúc"),
            ],
            "Diện mạo chỉ là lớp ngoài của sự cân bằng giữa nghỉ ngơi thể chất và trạng thái tinh thần.",
        ),
        (
            "jingshen-02-tinh-mac-dinh-than",
            "Chương 2 · Lặng tĩnh là nơi thần minh an định",
            "精神訓 · 靜漠定神",
            "夫靜漠者，神明之定也；虛無者，道之所居也",
            "Thiên sách gọi sự **yên tĩnh lắng sâu** là chỗ đứng vững của *thần minh*: khi bớt xao động bên ngoài, tinh thần tự tìm lại trật tự (*Hằng thái*), ánh nhìn trở nên dịu và sáng hơn.",
            [
                ("靜漠", "安寧澄靜", "Tĩnh mạc", "Khoảng lặng ngắn giúp hệ thần kinh hạ nhiệt"),
                ("神明之定", "心神安固", "Thần định", "Tâm trí vững vàng, không cuốn theo ồn ào"),
                ("虛無", "清空雜念", "Dung quý chỉnh", "Gạt bớt áp lực thừa để đầu óc thoáng nhẹ"),
            ],
            "Dành vài phút yên tĩnh mỗi ngày là thói quen chăm sóc tinh thần lành mạnh, không mang màu sắc huyền bí.",
        ),
        (
            "jingshen-03-tai-mat-can-nghi",
            "Chương 3 · Tai mắt cần nghỉ giữa giờ",
            "精神訓 · 耳目節勞",
            "人之耳目曷能久熏勞而不息乎？精神何能久馳騁而不既乎",
            "Câu hỏi tu từ cực kỳ hợp thời đại màn hình: **đôi tai đôi mắt sao có thể chịu quá tải mãi không nghỉ, tinh thần sao chạy mãi không cạn?**. Đây chính là lời cảnh báo *Thời thái* khi thiếu ngủ.",
            [
                ("熏勞", "過度消耗", "Hao thần", "Quá tải ánh sáng màn hình và thông tin liên tục"),
                ("馳騁", "奔波不停", "Trì sính", "Nhịp sống gấp gáp làm hơi thở nông và vai cứng"),
                ("不息", "缺乏休養", "Bất tức", "Thiếu khoảng nghỉ ngắn xen kẽ giữa các giờ làm việc"),
            ],
            "Đôi mắt đờ đẫn sau giờ làm khuya là dấu hiệu cần nghỉ ngơi, không nói lên bản tính hay năng lực.",
        ),
        (
            "jingshen-04-khi-chuyen-ngu-tang",
            "Chương 4 · Giữ khí lực bên trong thay vì tản mát",
            "精神訓 · 血氣內守",
            "夫血氣能專于五藏而不外越，則胸腹充而嗜欲省矣",
            "Khi năng lượng cơ thể **tập trung nuôi dưỡng bên trong thay vì tiêu hao vào ham muốn tán loạn**, lồng ngực và hơi thở đầy đặn, nhịp sống tự nhiên giản dị và bền bỉ hơn (*Cương nhu* điều hòa).",
            [
                ("血氣", "元氣活力", "Huyết khí", "Nguồn sức sống nền tảng của giấc ngủ và vận động"),
                ("不外越", "收斂自持", "Bất ngoại việt", "Không phân tán sức lực vào tranh cãi vô ích"),
                ("胸腹充", "氣息深長", "Khí sắc như vận", "Hơi thở sâu đầy giúp sắc diện hồng hào tự nhiên"),
            ],
            "Ăn đủ chất, ngủ đều giờ và thở chậm sâu mang lại lợi ích rõ rệt hơn mọi mẹo chỉnh sửa ngoại hình.",
        ),
        (
            "jingshen-05-tai-mat-trong-sang",
            "Chương 5 · Lòng đầy đặn thì tai mắt trong sáng",
            "精神訓 · 耳目清達",
            "胸腹充而嗜欲省，則耳目清、聽視達矣",
            "Tiếp nối ngay mạch ý trên: khi thân tâm điều độ, **giác quan trở nên sáng rõ, nghe kỹ và nhìn sâu hơn**. Sự tinh anh không phải nét sắc lạnh bẩm sinh mà là quả ngọt của nếp sống cân bằng.",
            [
                ("耳目清", "神爽目明", "Nhĩ mục thanh", "Cảm nhận tinh tế, ít căng thẳng mắt và tai"),
                ("聽視達", "理解通透", "Thính thị đạt", "Lắng nghe trọn vẹn trước khi phản hồi"),
                ("省", "節簡適度", "Tỉnh", "Giảm bớt dư thừa để tâm trí nhẹ nhàng hơn"),
            ],
            "Rèn thói quen nghe kỹ khi đối thoại giúp tạo ấn tượng tin cậy tự nhiên mà không cần gồng tạo dáng.",
        ),
        (
            "jingshen-06-tam-chu-than-bao",
            "Chương 6 · Tâm là chủ hình hài, Thần là báu vật",
            "精神訓 · 心主神寶",
            "故心者，形之主也；而神者，心之寶也。形勞而不休則蹶，精用而不已則竭",
            "Câu tổng kết sáng chói cho cặp sách thứ **17**: **Tâm làm chủ thân thể, Thần là báu vật của Tâm; thân làm quá sức không nghỉ thì quỵ, tinh thần dùng mãi không ngừng thì cạn**. Biết dừng đúng lúc chính là giữ trọn cả Hình lẫn Thần.",
            [
                ("心之主", "主導核心", "Thần khí", "Tâm thế dẫn dắt toàn bộ dáng điệu và ánh nhìn"),
                ("神之寶", "珍貴精明", "Thần bảo", "Sự tỉnh táo ấm áp cần được trân trọng giữ gìn"),
                ("則竭", "疲乏耗散", "Tắc kiệt", "Cạn kiệt tạm thời khi quên lịch nghỉ ngơi hồi phục"),
            ],
            "Thực hành 7 ngày: áp dụng quy tắc nghỉ mắt 20 giây sau mỗi 20 phút nhìn màn hình và ngủ đủ giờ.",
        ),
    ]

    for slug, _, _, quote_zh, _, _, _ in chapters:
        needle = re.sub(r"\s+", "", quote_zh)
        assert needle in clean_src, f"Trích dẫn KHÔNG khớp nguyên văn Wikisource ở {slug}: {quote_zh}"

    md_parts = [
        "**Tác giả:** *Hoài Nam Tử* (淮南子 · Quyển 7: Tinh Thần Huấn)",
        "",
        f"**Nguồn công cộng:** {SRC_READABLE_URL} (mã bản: {revid}) · Cặp đối chiếu thứ 17",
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

    title_vi = "Hoài Nam Tử · Tinh Thần"
    subtitle = "Bản dịch chọn lọc 6 đoạn thiên Tinh Thần Huấn về Tâm chủ Hình hài"
    author = "Lưu An chủ biên (Thời Tây Hán · Song ngữ Hán–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi từ quyển Tinh Thần Huấn (Hoài Nam Tử, quyển 7) về quan hệ Hình–Thần, "
            "giữ tĩnh định thần, dưỡng tai mắt, huyết khí nội thủ và nguyên tắc Tâm chủ Hình hài."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "淮南子·精神訓 (Huainanzi — Jing Shen Xun)",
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

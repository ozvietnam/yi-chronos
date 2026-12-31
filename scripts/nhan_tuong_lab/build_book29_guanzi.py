#!/usr/bin/env python3
"""Biên soạn ấn phẩm kinh điển thứ 29 thuộc phạm vi công cộng (Thời Chiến Quốc):
Quản Tử · Nội Nghiệp (管子·內業 · zh.wikisource.org, oldid=2326052).

- Mở cặp ấn phẩm thứ 15 (**15 Á Đông + 15 Phương Tây = 30/30**), bàn sâu về
  mối tương thông giữa tư thế ngay ngắn (*Chính hình*), hơi thở điều hòa (*Tâm tĩnh khí lý*),
  tinh thần an định (*Nội nghiệp*), giác quan thư thái và sự tự chủ bền bỉ.
- Đọc trực tiếp nguyên bản từ `/tmp/guanzi_neiye.json` (đã xác minh oldid=2326052).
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

BOOK_ID = "nhan-tuong-quan-tu-noi-nghiep-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-quan-tu-noi-nghiep-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_JSON = Path("/tmp/guanzi_neiye.json")
SRC_READABLE_URL = "https://zh.wikisource.org/wiki/管子/第49篇內業"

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
    "Tư liệu triết học dưỡng sinh cổ điển phạm vi công cộng (Quản Tử · Nội Nghiệp, zh.wikisource.org). "
    "Chỉ dùng để tự quán sát hơi thở, sự tĩnh tại, tư thế ngồi đứng và nếp sống điều độ — "
    "không thay thế tư vấn y khoa, không dùng để đoán vận mệnh giàu nghèo từ một ảnh tĩnh."
)

AUTHOR_CTX = {
    "era_vi": "Thời Chiến Quốc (Tề quốc · Tắc Hạ · zh.wikisource.org)",
    "authors_vi": "Quản Tử (管子 · Thiên thứ 49: Nội Nghiệp)",
    "foundational_axioms_vi": "Tư thế ngay ngắn, tâm trí yên tĩnh và hơi thở điều hòa tự nhiên bồi đắp thần khí vững bền từ bên trong.",
    "polemical_target_vi": "Lối chăm chuốt vẻ bề ngoài rời rạc mà bỏ quên sự nghỉ ngơi, nhịp thở và tâm an ở bên trong.",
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
    t = re.sub(r"<ref[^>]*>.*?</ref>", "", raw, flags=re.S)
    t = re.sub(r"\{\{[^{}]*\}\}", "", t)
    t = re.sub(r"-\{([^}]+)\}-", r"\1", t)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", "", t)


def main() -> int:
    parsed = json.loads(SRC_JSON.read_text(encoding="utf-8"))["parse"]
    revid = parsed["revid"]
    ch_url = f"https://zh.wikisource.org/w/index.php?oldid={revid}"
    clean_src = _clean_ws(parsed["wikitext"]["*"])

    chapters = [
        (
            "neiye-01-chinh-hinh-tinh-tam",
            "Chương 1 · Dáng ngay đi liền với lòng tĩnh",
            "內業 · 形不正・中不靜",
            "形不正，德不來；中不靜，心不治。正形攝德",
            "Nguyên lý mở đầu của *Nội Nghiệp* nối liền thân thể và tâm trí: **dáng ngồi đứng xộc xệch thì sự điềm đạm khó tụ, bên trong rối ren thì lòng khó yên**. Chỉnh lại lưng vai thư giãn là bước đầu rất thực tế để tâm trí lắng xuống.",
            [
                ("正形", "身姿端直", "Chính hình", "Giữ trục cột sống, vai và đầu cổ thẳng nhưng thả lỏng"),
                ("中不靜", "內心浮躁", "Trung bất tĩnh", "Tâm trí xao động khiến nhịp thở gấp và nét mặt căng"),
                ("攝德", "收斂修養", "Nhiếp đức", "Gom sự chú ý về hành động điềm đạm ngay hiện tại"),
            ],
            "Chỉnh tư thế là thói quen chăm sóc cơ thể hằng ngày, không phải thước đo đạo đức hay định kiến về hình dáng bẩm sinh.",
        ),
        (
            "neiye-02-tinh-ton-an-vinh",
            "Chương 2 · Nội lực ổn định thì sắc diện an hòa",
            "內業 · 精存自生・其外安榮",
            "精存自生，其外安榮。內藏以爲泉原，浩然和平，以爲氣淵",
            "Hình ảnh ví von giàu sức sống: **dưỡng nguồn năng lượng yên bình bên trong giống như suối nguồn không cạn**, tự nhiên diện mạo và thần khí bên ngoài tỏa nét tươi tắn, an ổn (*an vinh*) mà không cần gồng ép.",
            [
                ("精存", "元氣儲養", "Tinh tồn", "Giữ sức bền qua giấc ngủ đều, ăn uống lành và làm việc có nghỉ"),
                ("安榮", "神色平和", "An vinh", "Sắc mặt và ánh mắt thư thái, tươi tỉnh tự nhiên"),
                ("氣淵", "深長之息", "Khí uyên", "Hơi thở trầm sâu làm nền cho sự bình tĩnh dài lâu"),
            ],
            "Đừng chạy theo tiêu chuẩn vẻ ngoài nhất thời trên ảnh; sự ổn định từ giấc ngủ và nếp sống mới bền vững theo năm tháng.",
        ),
        (
            "neiye-03-kinh-tru-ky-xa",
            "Chương 3 · Gột bớt xao nhãng để định thần",
            "內業 · 敬除其舍・耳目不淫",
            "敬除其舍，精將自來。精想思之，寧念治之。嚴容畏敬，精將至定",
            "Thiên sách ví thân tâm như một ngôi nhà: **dọn bớt ồn ào và xao nhãng** thì sự tập trung và sáng suốt tự khắc quay về. Giữ nét mặt gọn gàng, ý nghĩ lắng dịu là cách thiết thực nhất để rèn *thần định* trong nhịp sống hiện đại.",
            [
                ("敬除其舍", "清靜身心", "Kính trừ kỳ xá", "Giảm bớt thông báo, căng thẳng và lo âu thừa trong ngày"),
                ("寧念", "念慮安寧", "Ninh niệm", "Giữ dòng suy nghĩ mạch lạc, bớt phân tán"),
                ("至定", "專注澄明", "Chí định", "Trạng thái tỉnh táo yên ổn giúp ánh mắt sáng rõ"),
            ],
            "Dành vài phút không nhìn màn hình trước khi nghỉ ngơi giúp mắt và cơ mặt thả lỏng rõ rệt.",
        ),
        (
            "neiye-04-tam-tinh-khi-ly",
            "Chương 4 · Tâm tĩnh thì hơi thở tự điều hòa",
            "內業 · 心靜氣理",
            "心靜氣理，道乃可止",
            "Chỉ tám chữ nhưng bao trọn mối liên hệ giữa *Tâm* và *Khí*: **khi tâm lắng xuống thì hơi thở trở nên êm và trật tự**. Người tập nhịp thở 4–4–6 sẽ cảm nhận trực tiếp sự dịu lại từ lồng ngực tới đôi mắt và giọng nói.",
            [
                ("心靜", "神安不擾", "Tâm tĩnh", "Buông bớt phản ứng vội vàng khi chưa nghe trọn câu chuyện"),
                ("氣理", "息順脈和", "Khí lý", "Hơi thở trở nên đều đặn, nhẹ nhàng và ít đứt quãng"),
                ("止", "安住定處", "Chỉ", "Sự lắng sâu giúp ta hiện diện trọn vẹn khi giao tiếp"),
            ],
            "Luyện thở chậm chỉ là công cụ thư giãn nhẹ nhàng, không thay thế điều trị y tế khi gặp vấn đề hô hấp hay lo âu kéo dài.",
        ),
        (
            "neiye-05-tam-tri-quan-an",
            "Chương 5 · Lòng an thì giác quan và nét mặt dịu",
            "內業 · 我心治・官乃治",
            "我心治，官乃治；我心安，官乃安",
            "Chữ *Quan* chỉ các giác quan (mắt, tai, miệng, dáng điệu). **Khi tâm thế vững vàng thì ánh nhìn, lắng nghe và lời nói đều tự nhiên điều độ** — thay vì gượng sửa từng nét mặt bên ngoài, hãy quay về ổn định trung tâm bên trong.",
            [
                ("心治", "內在井然", "Tâm trị", "Biết phân biệt việc chính – việc phụ để bớt quá tải"),
                ("官治", "耳目協調", "Quan trị", "Giác quan phản ứng sáng rõ, không hấp tấp"),
                ("心安", "神定無驚", "Tâm an", "Cảm giác yên ổn tạo phong thái đáng tin cậy"),
            ],
            "Khi mệt hoặc đang giận dữ, tạm dừng vài phút trước khi trả lời tin nhắn hay chụp ảnh nhận xét bản thân.",
        ),
        (
            "neiye-06-chu-dong-tu-tam",
            "Chương 6 · Làm chủ tâm, lời và việc hằng ngày",
            "內業 · 執一之君子",
            "君子使物，不爲物使，得一之理，治心在於中，治言出於口",
            "Lời khép đĩnh đạc cho cặp sách thứ **15**: **người tự chủ dẫn dắt thói quen chứ không để hoàn cảnh kéo đi**, lấy sự nhất quán làm gốc — giữ tâm sáng ở trong, giữ lời ôn hòa khi nói ra và làm việc gọn ghẽ có trách nhiệm.",
            [
                ("使物", "自主調度", "Sử vật", "Chủ động điều tiết lịch nghỉ, nhịp thở và môi trường làm việc"),
                ("執一", "守正貫通", "Chấp nhất", "Giữ nguyên tắc nhất quán qua thời gian dài"),
                ("治言", "言辭溫穩", "Trị ngôn", "Lời nói điềm tĩnh, trung thực và tôn trọng người nghe"),
            ],
            "Thực hành 7 ngày: mỗi chiều dừng 2 phút chỉnh lại dáng ngồi, thở chậm ra dài và ghi nhận 1 việc nhỏ đã giữ trọn lời hứa.",
        ),
    ]

    for slug, _, _, quote_zh, _, _, _ in chapters:
        needle = re.sub(r"\s+", "", quote_zh)
        assert needle in clean_src, f"Trích dẫn KHÔNG khớp nguyên văn Wikisource ở {slug}: {quote_zh}"

    md_parts = [
        "**Tác giả:** *Quản Tử* (管子 · Thiên thứ 49: Nội Nghiệp)",
        "",
        f"**Nguồn công cộng:** {SRC_READABLE_URL} (mã bản: {revid}) · Cặp đối chiếu thứ 15",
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

    title_vi = "Quản Tử · Nội Nghiệp"
    subtitle = "Bản dịch chọn lọc 6 đoạn về dáng ngay, tâm tĩnh, hơi thở điều hòa & tự chủ"
    author = "Quản Tử (Thời Chiến Quốc · Song ngữ Hán–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi từ thiên Nội Nghiệp (Quản Tử, bài 49) về dáng ngay, an vinh, "
            "giảm xao nhãng, tâm tĩnh khí lý, điều hòa giác quan và làm chủ tâm–ngôn–hành."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "管子·內業 (Guanzi — Nei Ye)",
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

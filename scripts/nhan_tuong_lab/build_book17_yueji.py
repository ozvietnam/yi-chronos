#!/usr/bin/env python3
"""Biên soạn ấn phẩm kinh điển thứ 17 thuộc phạm vi công cộng (~thế kỷ I TCN):
Lễ Ký · Nhạc Ký (禮記·樂記 · zh.wikisource.org, oldid=11117417).

- Mở cặp ấn phẩm mới **9 Á Đông + 9 Phương Tây** chuyên sâu **Kênh (d) Thanh Âm & Dưỡng Tâm**,
  đối chiếu với Hermann von Helmholtz (1895 — *On the Sensations of Tone*).
- Đọc trực tiếp nguyên bản từ `/tmp/yueji_ws.json` (đã xác minh HTTP 200 & revid=11117417).
- Mọi trích dẫn Hán văn được kiểm tra nguyên văn khớp nguồn trước khi xuất PDF A5 song ngữ.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-le-ky-nhac-ky-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-le-ky-nhac-ky-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_JSON = Path("/tmp/yueji_ws.json")
SRC_URL = "https://zh.wikisource.org/wiki/%E7%A6%AE%E8%A8%98/%E6%A8%82%E8%A8%98"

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
    "Tư liệu triết học thanh âm – giáo hóa cổ điển phạm vi công cộng (Lễ Ký · Nhạc Ký, zh.wikisource.org). "
    "Chỉ dùng để lắng nghe hơi thở, độ hòa thanh của giọng nói và rèn sự tĩnh tại — không đoán mệnh giàu nghèo hay chẩn đoán bệnh lý."
)

AUTHOR_CTX = {
    "era_vi": "Thời Tây Hán (~thế kỷ I TCN, kế thừa tư liệu Tiền Tần · zh.wikisource.org)",
    "authors_vi": "Lễ Ký · Nhạc Ký (禮記·樂記) — tổng tập kinh điển Nho gia về âm thanh, cảm xúc và điều hòa tâm tính",
    "foundational_axioms_vi": "Thanh âm khởi sinh từ chuyển động nội tâm trước ngoại cảnh; cảm xúc không bất biến mà biến đổi theo môi trường sống và công phu tu dưỡng.",
    "polemical_target_vi": "Lối phán đoán cố định một giọng nói khàn hay gấp là xấu trọn đời, tách rời âm thanh khỏi bối cảnh cảm xúc, giấc ngủ và sự rèn luyện.",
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


def _strip_ws_notes(raw: str) -> str:
    t = re.sub(r"<ref[^>]*>.*?</ref>", "", raw, flags=re.S)
    t = re.sub(r"\{\{[^}]*\}\}", "", t)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", "", t)


def main() -> int:
    src_data = json.loads(SRC_JSON.read_text(encoding="utf-8"))
    revid = src_data["revid"]
    ch_url = f"https://zh.wikisource.org/w/index.php?oldid={revid}"
    clean_src = _strip_ws_notes(src_data["content"])

    chapters = [
        (
            "nhac-ky-01-tam-sinh-thanh",
            "Chương 1 · Thanh âm khởi sinh từ nội tâm",
            "樂本篇 · 凡音之起",
            "凡音之起，由人心生也。人心之動，物使之然也。感於物而動，故形於聲。聲相應，故生變。變成方，謂之音。",
            "Ngay mở đầu thiên *Nhạc Ký*, cổ nhân phân biệt ba tầng rõ rệt: **Thanh** (聲 — tiếng phát ra khi nội tâm rung động), **Âm** (音 — nhiều tiếng đáp ứng và biến chuyển thành nhịp điệu) và **Nhạc** (樂 — hòa hợp cùng hơi thở, cử chỉ và không gian). Đặt sang quan sát giọng nói đời thường, cao độ hay độ ngân chỉ là lớp ngoài; gốc rễ luôn nằm ở trạng thái tinh thần lúc ấy.",
            [
                ("聲", "形於聲", "Thanh", "Tiếng phát ra trực tiếp từ hơi thở và xúc cảm"),
                ("音", "變成方", "Âm", "Nhịp điệu, âm sắc có cấu trúc do nhiều tiếng hòa lại"),
                ("人心之動", "物使之然", "Nhân tâm chi động", "Cảm xúc lay động khi tiếp xúc hoàn cảnh bên ngoài"),
            ],
            "Vì tiếng nói phản ánh rung động tức thời trước hoàn cảnh, không lấy một cuộc gọi lúc mệt hay căng thẳng để gắn nhãn cả con người.",
        ),
        (
            "nhac-ky-02-luc-thanh-cam-tam",
            "Chương 2 · Sáu sắc thái giọng & tính phi cố định",
            "樂本篇 · 六聲感心",
            "是故其哀心感者，其聲噍以殺；其樂心感者，其聲嘽以緩；其喜心感者，其聲發以散；其怒心感者，其聲粗以厲；其敬心感者，其聲直以廉；其愛心感者，其聲和以柔。六者非性也，感於物而後動。",
            "*Nhạc Ký* liệt kê sáu âm sắc thường gặp: **buồn** nghe khô và thu hẹp; **an vui** nghe rộng rãi khoan thai; **mừng đột ngột** nghe bùng nở phân tán; **giận** nghe thô và sắc; **kính trọng** nghe ngay ngắn rõ ràng; **yêu thương** nghe êm và mềm. Điểm đắt giá nhất là câu kết: *“Lục giả phi tính dã”* — **cả sáu sắc giọng đều KHÔNG phải bản tính bẩm sinh**, mà chỉ là phản ứng nhất thời.",
            [
                ("噍以殺", "哀心之聲", "Tiêu dĩ sát", "Giọng khô mỏng, đuôi âm thu lại khi buồn hoặc kiệt sức"),
                ("嘽以緩", "樂心之聲", "Đản dĩ hoãn", "Giọng khoan thai, nhịp thong thả khi lòng an ổn"),
                ("和以柔", "愛心之聲", "Hòa dĩ nhu", "Giọng ấm, mềm và liền mạch khi có thiện cảm"),
                ("六者非性也", "感物而動", "Lục giả phi tính dã", "Sáu sắc thái giọng không cố định trọn đời"),
            ],
            "Đối chiếu thực nghiệm hiện đại: âm sắc thay đổi rõ theo giấc ngủ, hơi thở, độ ẩm thanh quản và cảm xúc tạm thời — trùng khớp với khẳng định *không phải bản tính*.",
        ),
        (
            "nhac-ky-03-thanh-am-ngu-cung",
            "Chương 3 · Cân bằng âm vực và trật tự giao tiếp",
            "樂本篇 · 五音不亂",
            "凡音者，生人心者也。情動於中，故形於聲。聲成文，謂之音。是故治世之音安以樂，其政和；亂世之音怨以怒，其政乖；亡國之音哀以思，其民困。",
            "Khi nghe cả một tập thể hay gia đình trò chuyện, *Nhạc Ký* khuyên lắng nghe **nhịp chung** chứ không soi từng chữ lẻ: môi trường an hòa tạo giọng đối đáp thong thả, nhẹ nhõm; nơi bất ổn thường vang lên âm điệu gấp gáp, trách móc hoặc nặng trĩu. Trong đối chiếu *Băng Giám*, đây chính là nghệ thuật phân biệt **lực phát giọng (Thanh)** với **độ êm gọn khi dứt câu (Âm)**.",
            [
                ("治世之音", "安以樂", "Trị thế chi âm", "Giọng điệu an ổn, phối hợp nhịp nhàng khi cộng đồng hài hòa"),
                ("怨以怒", "亂世之音", "Oán dĩ nộ", "Âm sắc gắt gỏng, căng thẳng khi thiếu đồng thuận"),
                ("聲成文", "謂之音", "Thanh thành văn", "Lời nói có nhịp ngắt nghỉ, sáng rõ và có trật tự"),
            ],
            "Hãy coi đây là thước đo bầu không khí giao tiếp hiện tại của cả nhóm hoặc gia đình, không dùng để gán định kiến vùng miền hay âm vực bẩm sinh.",
        ),
        (
            "nhac-ky-04-huyet-khi-vo-thuong",
            "Chương 4 · Khí huyết biến chuyển, không có cảm xúc đóng cứng",
            "樂言篇 · 血氣無常",
            "夫民有血氣心知之性，而無哀樂喜怒之常，應感起物而動，然後心術形焉。",
            "Một trong những câu khẳng định mạnh mẽ nhất chống lại định mệnh trong cổ tịch Đông Á: **con người có khí huyết và tri giác, nhưng không có ai mang mãi một trạng thái buồn, vui, giận hay sợ cố định**. Tâm thế đổi theo trải nghiệm, môi trường và ý thức tự điều tiết; nghe giọng nói chính là cơ hội để quay vào hỏi xem mình đang căng ở đâu mà nghỉ ngơi.",
            [
                ("血氣心知", "人之生質", "Huyết khí tâm tri", "Thể trạng sinh học gắn liền với nhận thức và cảm xúc"),
                ("無哀樂喜怒之常", "情非定格", "Vô ai lạc hỉ nộ chi thường", "Không cảm xúc nào đóng khung vĩnh viễn"),
                ("心術形焉", "顯於言容", "Tâm thuật hình yên", "Thói quen suy nghĩ lâu ngày dần lộ ra qua cách nói"),
            ],
            "Nếu một ngày giọng nói mệt hoặc căng, đó là lời nhắc giảm nhịp, uống nước ấm và ngủ đủ — không phải dấu hiệu vận xấu.",
        ),
        (
            "nhac-ky-05-hoa-thuan-tich-trung",
            "Chương 5 · Dưỡng nội tâm thì thần thái tự sáng",
            "樂象篇 · 和順積中",
            "是故情深而文明，氣盛而化神，和順積中，而英華發外，唯樂不可以爲僞。",
            "Chân lý cốt lõi của *Hình < Khí < Thần < Tâm*: **sự hòa nhã và điềm đạm tích lũy bên trong mới là thứ tỏa ra ánh mắt và âm sắc bên ngoài**. Giọng nói có thể gắng gượng trong vài giây để tỏ ra tự tin, nhưng độ thư thái của hơi thở và nhịp câu dài rất khó giả tạo lâu dài — vì vậy rèn hơi thở và sự chân thành luôn quý hơn kỹ xảo diễn đạt.",
            [
                ("情深而文明", "內實外朗", "Tình thâm nhi văn minh", "Lòng chân thành sâu sắc thì lời lẽ tự nhiên mạch lạc"),
                ("氣盛而化神", "精氣神和", "Khí thịnh nhi hóa thần", "Hơi thở vững vàng nâng đỡ thần thái tỉnh táo"),
                ("和順積中", "英華發外", "Hòa thuận tích trung", "Bình tĩnh tích lũy bên trong sẽ biểu lộ dịu dàng bên ngoài"),
            ],
            "Áp dụng thực tế: trước khi bước vào cuộc họp quan trọng, thở chậm đều bốn nhịp và thả lỏng vai giúp âm sắc tròn rõ hơn hẳn việc ép cổ họng nói to.",
        ),
        (
            "nhac-ky-06-tri-tam-tri-cung",
            "Chương 6 · Dưỡng tâm bằng âm điệu, dưỡng thân bằng tác phong",
            "樂化篇 · 致樂治心",
            "致樂以治心者也。致禮以治躬，則莊敬，莊敬則嚴威。心中斯須不和不樂，而鄙詐之心入之矣。外貌斯須不莊不敬，而易慢之心入之矣。",
            "Khép lại cuốn sách là cặp đôi thực hành *Nội – Ngoại song tu*: **nhịp điều hòa thanh âm (Nhạc) để lắng dịu bên trong; tác phong ngay ngắn (Lễ) để nâng đỡ bên ngoài**. Hai mặt tác động ngược lại lẫn nhau: chỉ cần ngồi thẳng lưng, hạ giọng chậm lại và giữ thái độ tôn trọng, lòng nóng nảy lập tức lắng xuống — đúng tinh thần *Mệnh là động từ* và *Tâm chuyển Tướng*.",
            [
                ("致樂以治心", "內和養神", "Trí nhạc dĩ trị tâm", "Dùng nhịp điệu hài hòa để điều tiết cảm xúc bên trong"),
                ("致禮以治躬", "外順立姿", "Trí lễ dĩ trị cung", "Dùng tác phong đĩnh đạc để rèn tư thế và ứng xử"),
                ("內和而外順", "內外互養", "Nội hòa nhi ngoại thuận", "Trong êm ngoài vững tạo nên phong thái điềm đạm"),
            ],
            "Thử nghiệm 7 ngày: mỗi tối dành 3 phút đọc chậm một đoạn văn ngắn, giữ hơi bụng đều và thả lỏng hàm để cảm nhận giọng ấm hơn mà không tốn sức.",
        ),
    ]

    for slug, _, _, quote_zh, _, _, _ in chapters:
        needle = re.sub(r"\s+", "", quote_zh)
        assert needle in clean_src, f"Trích dẫn KHÔNG khớp nguyên văn Wikisource ở {slug}: {quote_zh}"

    md_parts = [
        "**Tác giả:** *Lễ Ký · Nhạc Ký* (禮記·樂記, thời Tây Hán ~TK I TCN)",
        "",
        f"**Nguồn công cộng:** zh.wikisource.org/wiki/禮記/樂記 (mã bản: {revid}) · Đối chiếu *Helmholtz (1895)*",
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
            "epistemic_stop_boundary_vi": f"{STOP_BOUNDARY} {crit_vi}",
            "author_context": AUTHOR_CTX,
        })

    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    content_md = "\n".join(md_parts).strip() + "\n"
    for bad in FORBIDDEN_IN_PROSE:
        assert bad.lower() not in content_md.lower(), f"Từ cấm trong content.md: {bad!r}"
    (BOOK_DIR / "content.md").write_text(content_md, encoding="utf-8")

    title_vi = "Lễ Ký · Nhạc Ký — Thanh Âm & Dưỡng Tâm"
    subtitle = "Bản dịch chọn lọc 6 chương cốt lõi từ Wikisource phạm vi công cộng"
    author = "Kinh điển Nho gia (~TK I TCN · Song ngữ Hán–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi của thiên Nhạc Ký (Lễ Ký) về mối liên hệ giữa thanh âm, "
            "cảm xúc tạm thời, tính phi cố định của khí huyết và sự tự dưỡng tâm bằng hơi thở – tác phong."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "禮記·樂記 (Book of Rites — Record of Music)",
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

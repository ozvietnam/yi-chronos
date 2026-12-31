#!/usr/bin/env python3
"""Biên soạn ấn phẩm khoa học thực nghiệm thứ 30 thuộc phạm vi công cộng (1896):
Edward Bradford Titchener (1867–1927) — *An Outline of Psychology*
(New York & London, 1896 · The Macmillan Company · Cornell University Library).

- Hoàn tất cột mốc tròn **30/30** (**15 Á Đông + 15 Phương Tây** trước năm 1912),
  đối chiếu trực tiếp với *Quản Tử · Nội Nghiệp* (#29) về cảm xúc gắn với mạch–thở–cơ,
  ánh mắt hướng theo sự chú ý, ranh giới tâm trạng vs cảm xúc, quan sát tự thân điềm tĩnh
  và tính đa dạng cá nhân.
- Đọc trực tiếp nguyên bản từ `/tmp/titchener_1896.txt` (`archive.org/details/cu31924032305306`,
  xuất bản 1896, Cornell University: "There are no known copyright restrictions in the United States").
- Giữ vững thứ bậc Hình < Khí < Thần < Tâm; 0 từ miệt thị TK 19, 0 suy đoán vận mệnh.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-titchener-1896-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-titchener-1896-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/titchener_1896.txt")
SRC_URL = "https://archive.org/details/cu31924032305306"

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
    "idiot",
    "lunatic",
    "negro",
    "kafir",
    "kaffir",
    "hindoo",
    "savage",
    "primitive",
    "hottentot",
    "eugenic",
    "imbecile",
    "moron",
)

STOP_BOUNDARY = (
    "Khóa thứ bậc Hình < Khí < Thần < Tâm (Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành). "
    "Tư liệu tâm lý học thực nghiệm lịch sử phạm vi công cộng (Edward B. Titchener, 1896, Internet Archive). "
    "Chỉ dùng để hiểu mối liên hệ giữa chú ý, ánh mắt, hơi thở, tâm trạng và phép tự quán sát điềm tĩnh — "
    "không thay thế chẩn đoán lâm sàng, không dùng để dán nhãn tính cách cố định từ một khoảnh khắc."
)

AUTHOR_CTX = {
    "era_vi": "Cuối thế kỷ XIX (Cornell / New York, 1896 · Internet Archive)",
    "authors_vi": "Edward Bradford Titchener (1867–1927) — nhà tâm lý học thực nghiệm",
    "foundational_axioms_vi": "Sự chú ý dẫn hướng ánh mắt, cảm xúc làm đổi mạch–hơi thở–trương lực cơ, và tâm trạng khác nhau rất xa theo thời lượng và bối cảnh.",
    "polemical_target_vi": "Sự nhầm lẫn giữa cảm xúc thoáng qua với bản tính bền vững hoặc gượng ép quá mức khi tự quan sát bản thân.",
}


def _lex_table(rows: list[tuple[str, str, str, str]]) -> str:
    out = [
        "**Từ điển 4 cột**",
        "",
        "| Thuật ngữ gốc | Bình giải gốc | Đối chiếu Á Đông | Giải nghĩa hiện đại |",
        "| --- | --- | --- | --- |",
    ]
    for a, b, c, d in rows:
        out.append(f"| {a} | {b} | {c} | {d} |")
    return "\n".join(out)


def _norm_ws(txt: str) -> str:
    t = re.sub(r"-\s*\n\s*", "", txt)
    return re.sub(r"\s+", " ", t)


def main() -> int:
    raw = SRC_TXT.read_text(encoding="utf-8", errors="replace")
    norm_src = _norm_ws(raw)

    chapters = [
        (
            "titchener-01-emotion-body",
            "Chương 1 · Cảm xúc luôn đổi mạch, thở và cơ",
            "Chapter IX · Nature of Emotion",
            "We find, as a matter of fact, that every emotion brings with it changes in pulse, respiration, volume and muscular strength.",
            "every emotion brings with it changes in pulse, respiration, volume and muscular strength",
            "Titchener tóm gọn kết quả thực nghiệm thế kỷ XIX chỉ trong một câu rõ ràng: **mỗi cảm xúc đều đi kèm thay đổi đồng thời về mạch đập, nhịp thở và trương lực cơ**. Đối chiếu *Quản Tử · Nội Nghiệp* (#29), đó chính là nền tảng khoa học cho lời nhắc *tâm tĩnh khí lý*.",
            [
                ("pulse", "heart beat", "Huyết mạch", "Nhịp tim tăng nhẹ khi hồi hộp hay phấn khởi"),
                ("respiration", "breathing pace", "Khí lý", "Hơi thở nhanh hay chậm theo trạng thái nội tâm"),
                ("muscular strength", "body tone", "Cơ lực", "Độ căng hoặc thả lỏng vai, hàm và bàn tay"),
            ],
            "Vì cả cơ thể cùng phản ứng tức thời, không nên tách rời biểu cảm khuôn mặt khỏi thể trạng lúc ngủ thiếu hay vận động mạnh.",
        ),
        (
            "titchener-02-gaze-attention",
            "Chương 2 · Ánh mắt tự quay theo sự chú ý",
            "Chapter VI · Conation and Attention",
            "I turn my eyes directly upon anything that catches my attention in the visual field, and so bring the particular object upon the spot of clearest vision, without realising that I am moving my eyes or why I am moving them.",
            "bring the particular object upon the spot of clearest vision",
            "Ánh mắt hiếm khi đứng yên vô thức — nó **tự động hướng về nơi tâm trí đang đặt sự chú ý**. Kết nối sang *Quản Tử* (#29) về *nhĩ mục bất dâm* và *tinh tương chí định*: giảm xao nhãng môi trường giúp ánh mắt tự nhiên an định và sáng rõ hơn.",
            [
                ("attention", "mental focus", "Chú ý", "Khả năng gom tâm vào điều quan trọng trước mắt"),
                ("visual field", "surroundings", "Trường nhìn", "Ánh nhìn dễ bị kéo đi bởi thông báo hay chuyển động nhanh"),
                ("clearest vision", "steady gaze", "Mục định", "Điểm nhìn hội tụ khi tâm trí bớt phân tán"),
            ],
            "Đảo mắt nhanh trong môi trường ồn ào hoặc trước màn hình nhiều ánh sáng là phản xạ tự nhiên, không chứng tỏ sự thiếu trung thực.",
        ),
        (
            "titchener-03-mood-vs-emotion",
            "Chương 3 · Không đặt khung cứng cho tâm trạng",
            "Chapter IX · Mood and Emotion",
            "We cannot say that a mood lasts for a week, and an emotion for a day ; or that a passion exhausts us in five minutes, and an emotion in five hours.",
            "We cannot say that a mood lasts for a week, and an emotion for a day",
            "Một cảnh báo thực nghiệm sắc sảo: **không tồn tại chiếc đồng hồ cố định để phân định tâm trạng, cảm xúc hay tính khí**. Mỗi người phục hồi với nhịp độ riêng tùy sức khỏe, giấc ngủ và câu chuyện đời sống — do đó tuyệt đối không dán nhãn một ngày khó ở thành bản tính cả đời.",
            [
                ("mood", "lingering tone", "Khí sắc & tâm cảnh", "Sắc thái cảm xúc nền có thể kéo dài rồi dịu dần"),
                ("emotion", "short surge", "Cảm xúc", "Phản ứng rõ nét trước một sự kiện cụ thể"),
                ("exhausts", "energy drain", "Hao thần khí", "Trạng thái mệt tạm thời sau khi căng thẳng kéo dài"),
            ],
            "Hãy quan sát xu hướng qua nhiều tuần và lắng nghe câu chuyện thật thay vì kết luận trong một buổi gặp ngắn.",
        ),
        (
            "titchener-04-value-of-expression",
            "Chương 4 · Giá trị đúng mực của việc đọc biểu cảm",
            "Chapter IX · Expression of Emotions",
            "The observation of the various forms of expression is of psychological value (2) in that it helps us to analyse and reconstruct a particular emotion ; we know what sort of organic sensations to look for and take account of.",
            "The observation of the various forms of expression is of psychological value",
            "Titchener đặt lại đúng vai trò khiêm tốn của quan sát biểu cảm: nó **không dùng để bói toán hay phán xét**, mà giúp ta nhận ra những cảm giác cơ thể (hơi thở gấp, vai co, hàm nghiến) để tự hiểu trạng thái mình rõ hơn và chăm sóc kịp thời.",
            [
                ("forms of expression", "visible cues", "Tình thái", "Các dấu hiệu nét mặt và dáng điệu mang tính gợi ý"),
                ("psychological value", "practical insight", "Thực ích", "Giúp nhận diện sớm căng thẳng để nghỉ ngơi đúng lúc"),
                ("organic sensations", "body signals", "Nội cảm", "Cảm nhận bên trong về nhịp thở, độ mỏi và nhiệt độ"),
            ],
            "Mọi phân tích biểu cảm đều chỉ là gợi ý tham khảo mềm, không thay thế đối thoại trực tiếp và tôn trọng lẫn nhau.",
        ),
        (
            "titchener-05-individual-variety",
            "Chương 5 · Mỗi con người là một tổ hợp riêng",
            "Chapter XV · Individual Differences",
            "Differences of mental constitution show themselves in differences of character, temperament, ability, preferred employment, etc.",
            "differences of character, temperament, ability, preferred employment",
            "Không có một khuôn mẫu duy nhất cho tất cả mọi người: **sự khác biệt về năng lực, khí chất và sở thích rất đa dạng**. Đặt cạnh lời nhắc *chấp nhất, bất vi vật sử* trong *Quản Tử* (#29), vẻ đẹp của tự quán sát nằm ở việc hiểu rõ thế mạnh riêng của mình thay vì so sánh ngoại hình.",
            [
                ("mental constitution", "unique makeup", "Bẩm tư", "Sự kết hợp riêng biệt giữa thói quen, môi trường và năng lực"),
                ("temperament", "natural tempo", "Khí chất", "Nhịp độ phản ứng nhanh hay chậm tự nhiên của mỗi người"),
                ("preferred employment", "chosen path", "Sở trường", "Môi trường và công việc phù hợp mới phát huy hết khả năng"),
            ],
            "Đa dạng về gương mặt, giọng nói hay tính cách là điều bình thường và quý giá trong mọi tập thể lành mạnh.",
        ),
        (
            "titchener-06-calm-self-observation",
            "Chương 6 · Tự quán sát không cần gồng căng",
            "Chapter I · Careful Introspection",
            "The observer will be apt to interrupt his introspection, asking himself whether he is carrying out instructions, whether his attention is at full strain, what is the meaning of this or that condition of the experiment, etc.",
            "whether his attention is at full strain",
            "Khép lại cột mốc tròn **30/30 ấn phẩm (15 Á Đông · 15 Phương Tây)**, Titchener nhắc một điều vô cùng thực tế: **tự quan sát mà quá gồng mình soi xét từng cử chỉ sẽ chỉ làm tâm thêm rối**. Hãy giữ sự nhẹ nhàng của *Nội Nghiệp* (#29) — thở đều, ngủ đủ, sống chân thành và tự rèn từng thói quen nhỏ.",
            [
                ("introspection", "self-reflection", "Tự quán", "Nhìn lại thói quen và cảm xúc một cách bình tĩnh"),
                ("full strain", "over-effort", "Cưỡng cầu", "Sự gồng ép quá mức khiến nét mặt và tâm trí kém tự nhiên"),
                ("calm check", "gentle pause", "Tâm an", "Dừng nhẹ để thở và điều chỉnh thay vì tự trách"),
            ],
            "Thực hành 7 ngày: dành 2 phút yên tĩnh mỗi ngày quan sát hơi thở tự nhiên mà không cố chấm điểm hay gồng mình thay đổi mọi thứ cùng lúc.",
        ),
    ]

    for slug, _, _, quote_en, anchor, _, _, _ in chapters:
        assert anchor in norm_src, f"Anchor KHÔNG khớp nguyên văn Titchener 1896 ở {slug}: {anchor!r}"
        assert quote_en in norm_src, f"Trích dẫn KHÔNG khớp nguyên văn Titchener 1896 ở {slug}: {quote_en!r}"

    md_parts = [
        "**Tác giả:** *Edward Bradford Titchener (1867–1927)* · Cornell / New York, 1896",
        "",
        f"**Nguồn công cộng:** {SRC_URL} (bản xuất bản 1896) · Đối chiếu *Quản Tử · Nội Nghiệp* (#29)",
        "",
    ]
    monographs = []

    for slug, title_vi, title_en, quote_en, _, guide_vi, lex_rows, crit_vi in chapters:
        md_parts.extend([
            f"## {title_vi}",
            "",
            f"*Nguyên mục:* {title_en} · Nguồn: {SRC_URL}",
            "",
            f"> {quote_en}",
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
            "title_zh": title_en,
            "primary_source_url": SRC_URL,
            "source_license_spdx": "PUBLIC-DOMAIN",
            "source_quote_zh": quote_en,
            "summary_vi": re.sub(r"[*`]", "", guide_vi),
            "epistemic_stop_boundary_vi": f"{STOP_BOUNDARY} {re.sub(r'[*`]', '', crit_vi)}",
            "author_context": AUTHOR_CTX,
        })

    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    content_md = "\n".join(md_parts).strip() + "\n"
    for bad in FORBIDDEN_IN_PROSE:
        assert bad.lower() not in content_md.lower(), f"Từ cấm trong content.md: {bad!r}"
    (BOOK_DIR / "content.md").write_text(content_md, encoding="utf-8")

    title_vi = "Edward Titchener (1896) · Tâm Lý Chú Ý & Biểu Cảm"
    subtitle = "Bản dịch chọn lọc 6 đoạn về cảm xúc, ánh mắt, tâm trạng & tự quán sát điềm tĩnh"
    author = "Edward Bradford Titchener (1867–1927 · Song ngữ Anh–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi từ An Outline of Psychology (Edward B. Titchener, 1896) về cảm xúc gắn mạch–thở–cơ, "
            "ánh mắt theo chú ý, tâm trạng vs cảm xúc, giá trị đúng mực của biểu cảm, đa dạng cá nhân và tự quán sát nhẹ nhàng."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "An Outline of Psychology (1896)",
        "author": author,
        "subject_id": "nhan_tuong",
        "school": "nhan_tuong_hoc",
        "language_orig": "en",
        "extractor": "lop_chu",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "published_pdf": f"data/published/{PDF_FILENAME}",
        "sources_http_200": [SRC_URL],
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

#!/usr/bin/env python3
"""Biên soạn ấn phẩm tâm lý học thực nghiệm thứ 13 thuộc phạm vi công cộng (1890):
William James — The Principles of Psychology, Vol. II, Chapter XXV: The Emotions (Gutenberg #57634).

- Đọc trực tiếp nguyên tác sạch (không OCR) từ `/tmp/william_james_1890_v2.txt`.
- Tuyển chọn 6 đoạn kinh điển soi rõ vòng phản hồi hai chiều giữa cơ mặt – tư thế – giọng nói
  và cảm xúc bên trong (cầu nối khoa học hiện đại với *Tâm chuyển Tướng*, *Dung mạo*, *Thanh âm*).
- Nêu rõ hiệu đính khoa học sau năm 1890 (Cannon–Bard 1927, các mô hình hiện đại nhấn mạnh
  cơ thể đồng tham gia chứ không phải nguyên nhân duy nhất của cảm xúc; không thay thế trị liệu tâm lý).
- Xuất `content.md`, `manifest.json`, `index_12_tang.json` (`strata12-v1`, 6 chuyên khảo),
  và PDF A5 `data/published/nhan-tuong-william-james-1890-v1.0.pdf`.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-william-james-1890-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-william-james-1890-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/william_james_1890_v2.txt")
SRC_URL = "https://www.gutenberg.org/ebooks/57634"

FORBIDDEN_IN_PROSE = (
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
    "{{",
    "}}",
    "<!--",
    "LastResort",
    "negro",
    "kafir",
    "kaffir",
    "hindoo",
    "savage",
    "primitive",
    "lunatic",
    "idiot",
    "hottentot",
)

STOP_BOUNDARY = (
    "Khóa thứ bậc Hình < Khí < Thần < Tâm (Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành). "
    "Tư liệu tâm lý học lịch sử phạm vi công cộng (William James, ấn bản gốc 1890, Project Gutenberg #57634), "
    "làm rõ vòng phản hồi giữa tư thế, hơi thở, giọng nói và cảm xúc. Các lý thuyết sau năm 1890 "
    "(như Cannon–Bard 1927) cho thấy tín hiệu cơ thể đồng tham gia chứ không phải nguyên nhân duy nhất; "
    "nội dung này không thay thế chăm sóc sức khỏe tinh thần hay y khoa."
)

AUTHOR_CTX = {
    "era_vi": "Cuối thế kỷ XIX (ấn bản gốc 1890, Project Gutenberg #57634)",
    "authors_vi": "William James (1842–1910) — nhà tâm lý học & triết học, Đại học Harvard",
    "foundational_axioms_vi": "Biểu hiện cơ thể (nét mặt, tư thế, hơi thở, giọng nói) không chỉ phản chiếu cảm xúc mà còn phản hồi ngược lại trạng thái nội tâm.",
    "polemical_target_vi": "Lối tách rời hoàn toàn giữa tâm trí và cơ thể, cũng như thói quen buông xuôi theo tư thế khom mệt hay giọng nói chán nản.",
}


def _grab(flat: str, needle: str, end_needle: str) -> str:
    i = flat.lower().find(needle.lower(), 900000)
    assert i >= 0, f"Thiếu {needle!r}"
    j = flat.find(end_needle, i)
    assert j > i, f"Thiếu {end_needle!r} sau {needle!r}"
    seg = flat[i : j + len(end_needle)]
    seg = seg.replace("_", "").replace("--", " — ")
    seg = re.sub(r"\s+", " ", seg).strip()
    if seg and seg[0].islower():
        seg = seg[0].upper() + seg[1:]
    return seg


def _lex_table(rows: list[tuple[str, str, str, str]]) -> str:
    out = [
        "### Từ điển 4 cột (Tâm lý học 1890 ↔ Đông phương)",
        "| Thuật ngữ gốc | Diễn nghĩa Việt | Tương ứng cổ học Á Đông | Ý nghĩa thực hành |",
        "|---|---|---|---|",
    ]
    for c1, c2, c3, c4 in rows:
        out.append(f"| {c1} | {c2} | {c3} | {c4} |")
    return "\n".join(out)


def _patch_compact_css() -> None:
    import weasyprint  # noqa: PLC0415

    orig_html = weasyprint.HTML
    extra_css = (
        "<style>"
        "@page { margin: 1.35cm 1.2cm 1.45cm 1.2cm; }"
        "body { font-size: 8.2pt; line-height: 1.38; }"
        "h2 { font-size: 11.2pt; margin: 6pt 0 4pt; }"
        "h3 { font-size: 8.8pt; margin: 5.5pt 0 2.5pt; }"
        "p { margin: 3pt 0; }"
        "blockquote { font-size: 7.7pt; padding: 3.5pt 6.5pt; margin: 3.5pt 0; line-height: 1.36; }"
        "table { font-size: 7.1pt; margin: 3.5pt 0 5pt; }"
        "th, td { padding: 2.1pt 3.8pt; }"
        "tr { page-break-inside: avoid; break-inside: avoid; }"
        ".cover .meta { font-size: 7.6pt; }"
        "</style>"
    )

    class _CompactHTML(orig_html):  # type: ignore[misc,valid-type]
        def __init__(self, *args, **kwargs):
            if "string" in kwargs and isinstance(kwargs["string"], str) and "</head>" in kwargs["string"]:
                kwargs["string"] = kwargs["string"].replace("</head>", extra_css + "</head>", 1)
            super().__init__(*args, **kwargs)

    weasyprint.HTML = _CompactHTML  # type: ignore[misc]


def main() -> int:
    b4.ROOT = ROOT
    b4.SVG_DIR = ROOT / "docs" / "nghien-cuu-nhan-tuong" / "hinh"
    _patch_compact_css()

    raw = SRC_TXT.read_text(encoding="utf-8", errors="replace")
    flat = re.sub(r"\s+", " ", raw)

    chapters = [
        (
            "james-01-bodily-changes",
            "Chương 1 · Khi biến đổi cơ thể đồng hành cùng cảm xúc",
            "Chapter XXV · The Emotions (Theory Statement)",
            _grab(
                flat,
                "My theory, on the contrary, is that _the bodily changes follow directly",
                "IS _the emotion_.",
            ),
            "Năm 1890, nhà tâm lý học Harvard William James lật ngược cách nghĩ thông thường: **cảm giác về những biến đổi cơ thể** (nhịp thở, độ căng cơ mặt, nhịp tim) không chỉ là sản phẩm phụ đến sau, mà là **một phần trực tiếp tạo nên cảm xúc**. Đây là cầu nối khoa học kinh điển giúp ta hiểu vì sao *Khí sắc* và *Tâm thái* luôn ảnh hưởng qua lại.",
            [
                ("Bodily changes", "Biến đổi sinh lý cơ thể", "Gần tầng *Khí* & *Thần thái động*", "Chú ý vai, hàm và hơi thở giúp nhận diện sớm căng thẳng"),
                ("Perception", "Sự tiếp nhận tình huống", "Tương ứng khởi niệm của *Tâm*", "Cách diễn giải bối cảnh định hướng phản ứng cơ thể"),
                ("Feeling of changes", "Cảm nhận lại tín hiệu cơ thể", "Cầu nối *Tướng dưỡng Tâm*", "Thay đổi nhịp thở chậm làm dịu cảm xúc gắt nhanh hơn"),
            ],
            "Khoa học sau năm 1890 (Cannon–Bard 1927 và tâm lý học hiện đại) lưu ý rằng phản ứng cơ thể và nhận thức diễn ra song song chứ không một chiều tuyệt đối.",
        ),
        (
            "james-02-feedback-loop",
            "Chương 2 · Vòng phản hồi ngược giữa biểu cảm & nội tâm",
            "Chapter XXV · Expression as Part of Emotion",
            _grab(
                flat,
                "The more rational statement is that we feel sorry",
                "as the case may be.",
            ),
            "Câu nói nổi tiếng của James không nên hiểu máy móc là chỉ cần giả vờ cười sẽ hết mọi nỗi buồn. Giá trị sâu sắc nằm ở **vòng phản hồi hai chiều**: khi ta thả lỏng khuôn mặt căng cứng hay hạ giọng gắt, ta **giảm bớt vòng khuếch đại cơn nóng giận ngay từ gốc sinh lý**.",
            [
                ("Feedback loop", "Vòng phản hồi cảm xúc", "Bổ sung khoa học cho *Tâm chuyển Tướng*", "Căng cơ kéo dài nuôi dưỡng trạng thái bực bội dai dẳng"),
                ("Cry / tremble", "Biểu lộ khóc / run", "Gần *Thanh – Âm* & *Khí tán* khi xúc động mạnh", "Tạo khoảng dừng giúp đánh giá sự việc tỉnh táo hơn"),
                ("Rational statement", "Diễn giải kiểm chứng", "Tránh suy diễn từ một bức ảnh tĩnh", "Ảnh chụp chỉ bắt 1 nhịp trong cả vòng phản hồi động"),
            ],
            "Tuyệt đối không dùng câu này để gạt bỏ cảm xúc thật của người khác hoặc ép người đang khó khăn phải gượng cười.",
        ),
        (
            "james-03-mind-body-unity",
            "Chương 3 · Không có cảm xúc tách rời khỏi thân thể",
            "Chapter XXV · Embodied Emotion",
            _grab(
                flat,
                "A purely disembodied human emotion is a nonentity.",
                "inconceivable.",
            ),
            "James kết luận dứt khoát: **với con người, một cảm xúc tách sạch khỏi mọi cảm nhận thân thể là điều không thể hình dung**. Nhận định này cộng hưởng sâu sắc với truyền thống Á Đông (*Linh Khu*, *Băng Giám*, *Tâm Tướng Thiên*): **Tâm và Thân là một chỉnh thể sống động**, nên dưỡng giấc ngủ, hơi thở và tư thế chính là nuôi dưỡng thần thái bền vững.",
            [
                ("Disembodied emotion", "Cảm xúc tách khỏi cơ thể", "Đối lập quan điểm *Hình – Thần nhất thể*", "Không nên chỉ tự ép ý chí mà bỏ quên nghỉ ngơi thể chất"),
                ("Bodily feeling", "Cảm nhận thân thể", "Gắn liền *Khí huyết* & *Dung mạo*", "Mệt mỏi, thiếu ngủ dễ làm cảm xúc nhạy cảm quá mức"),
                ("Inconceivable", "Không thể tách biệt", "Nhắc đọc đồng bộ cả 4 tầng", "Xem lại giấc ngủ trước khi tự đánh giá bản thân bi quan"),
            ],
            "Tác phẩm triết – tâm lý học thế kỷ XIX không thay thế chẩn đoán hay điều trị chuyên môn khi có trầm cảm hoặc lo âu kéo dài.",
        ),
        (
            "james-04-count-ten-voice",
            "Chương 4 · Đếm đến mười & làm chủ nhịp giọng",
            "Chapter XXV · Restraint and Voice Modulation",
            _grab(
                flat,
                "Refuse to express a passion, and it dies.",
                "no mere figure of speech.",
            ),
            "Lời khuyên **đếm đến mười trước khi trút giận** hay **giữ giọng bình tĩnh để nuôi sự vững vàng** từ lâu đã là kinh nghiệm dân gian — James lý giải bằng cơ chế thần kinh học rõ ràng. Trong *Băng Giám* chương 6 (*Thanh âm*), người giọng dồn gấp dễ hao khí; **hạ tốc độ nói và giữ hơi sâu** là bài tập thực tế hiệu nghiệm nhất.",
            [
                ("Count ten", "Tạm dừng mười nhịp", "Gần đức *Trầm tĩnh* & *Thu liễm* (*Băng Giám* ch.6)", "Ngắt đà leo thang cảm xúc trước khi cất lời khó nghe"),
                ("Refuse to express", "Không tiếp thêm lửa biểu đạt", "Gần nguyên tắc *Hòa khí* trong giao tiếp", "Chủ động điều tiết hành vi, không kìm nén độc hại"),
                ("Keep up courage", "Giữ vững tinh thần", "Cộng hưởng với bài đọc 5 giây & nhịp thở đều", "Giọng chậm, rõ chữ giúp cả người nói lẫn người nghe an tâm"),
            ],
            "Điều tiết cơn nóng giận ngắn hạn khác hoàn toàn với việc dồn nén lâu ngày — luôn cần đối thoại lành mạnh khi cả hai đã bình tĩnh.",
        ),
        (
            "james-05-posture-and-cadence",
            "Chương 5 · Tư thế khom mệt & dư âm giọng nói",
            "Chapter XXV · Posture and Vocal Tone",
            _grab(
                flat,
                "On the other hand, sit all day in a moping posture, sigh,",
                "your melancholy lingers.",
            ),
            "Không phải dáng người bẩm sinh quyết định vui buồn — chính **thói quen ngồi khom cả ngày, thở dài liên tục và đáp lời bằng giọng rầu rĩ** mới giữ cho tâm trạng chùng xuống. Đọc cạnh *Băng Giám* chương 3 (*Dung mạo*), ta thấy cùng một lời nhắc: **cách ta giữ tư thế và cất lời hôm nay** đáng tin hơn mọi đường nét cố định.",
            [
                ("Moping posture", "Tư thế khom rũ, thiếu sinh lực", "Trái với *Dung mạo chỉnh* (*Băng Giám* ch.3)", "Đứng lên vươn vai mỗi giờ làm việc giúp tỉnh táo hơn"),
                ("Sigh", "Thở dài liên tục", "Gần dấu hiệu *hụt hơi* trong phép nghe *Âm*", "Đổi sang thở bụng chậm đều 4–6 nhịp sâu"),
                ("Dismal voice", "Giọng rầu rĩ kéo dài", "Đối lập *Thanh sáng, Âm gọn*", "Tập mở khẩu hình rõ ràng khi chào hỏi buổi sáng"),
            ],
            "Nếu trạng thái uể oải kéo dài nhiều tuần dù đã nghỉ ngơi đầy đủ, đó không chỉ là chuyện tư thế — hãy tìm gặp chuyên gia y tế hoặc tâm lý.",
        ),
        (
            "james-06-smooth-brow-thaw",
            "Chương 6 · Thả lỏng mày, sáng mắt & lời nói ấm",
            "Chapter XXV · Practical Precept of Self-Cultivation",
            _grab(
                flat,
                "Smooth the brow, brighten the eye, contract the dorsal",
                "gradually thaw!",
            ),
            "Đây là câu thực hành đắt giá nhất của toàn sách: **thả lỏng vầng trán, mở sáng ánh mắt, dựng thẳng sống lưng, nói giọng ấm rõ và trao một lời khen chân thành — lòng người dần ấm trở lại**. Cả 5 hành động nhỏ ấy khớp hoàn hảo với **Lộ trình tự rèn 7 ngày** trên `kinhdich.online`, khép trọn vòng nối Đông–Tây: **Tâm chuyển Tướng, Tướng dưỡng lại Tâm**.",
            [
                ("Smooth the brow", "Thả lỏng vùng trán & cơ cau mày", "Làm dịu *Ấn đường* (cơ *corrugator* — *Bell 1844*)", "Gợi ý thực hành mỗi khi làm việc trước màn hình lâu"),
                ("Brighten the eye", "Đánh thức sự tỉnh táo ở ánh mắt", "Tầng *Thần* trong tháp 4 bậc", "Nghỉ mắt 20 giây sau mỗi 20 phút nhìn gần"),
                ("Speak in a major key", "Nói giọng sáng rõ, ấm áp", "Khớp *Thanh sáng* & *Lời nói hòa nhã*", "Mở đầu cuộc trò chuyện bằng một nhận xét tử tế thật lòng"),
            ],
            "Giá trị lớn nhất của bộ 14 ấn phẩm nằm ở thói quen nhỏ thực hành được hôm nay — không phải ở việc gán nhãn vĩnh viễn cho ngoại hình.",
        ),
    ]

    md_parts = [
        "**Tác giả:** William James (1842–1910), Giáo sư Tâm lý học & Triết học, Đại học Harvard",
        "",
        f"**Nguồn gốc phạm vi công cộng:** *The Principles of Psychology*, Tập II, Chương XXV (ấn bản gốc 1890) — {SRC_URL}",
        "",
        "**Nguyên tắc biên tập:** Tuyển chọn 6 đoạn cốt lõi về vòng phản hồi giữa cơ mặt, tư thế, hơi thở, giọng nói và cảm xúc. "
        "Luôn đặt kèm hiệu đính khoa học sau năm 1890 và giữ vững thứ bậc **Hình < Khí < Thần < Tâm**.",
        "",
    ]
    monographs = []

    for slug, title_vi, title_en, quote_en, guide_vi, lex_rows, crit_vi in chapters:
        md_parts.extend([
            f"## {title_vi}",
            "",
            f"*Nguyên mục:* {title_en}",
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
            "source_quote_zh": quote_en[:380],
            "summary_vi": re.sub(r"[*`]", "", guide_vi),
            "epistemic_stop_boundary_vi": f"{STOP_BOUNDARY} {crit_vi}",
            "author_context": AUTHOR_CTX,
        })

    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    content_md = "\n".join(md_parts).strip() + "\n"
    content_md = content_md.replace("`kinhdich.online`", "kinhdich.online")
    for bad in FORBIDDEN_IN_PROSE:
        assert bad.lower() not in content_md.lower(), f"Phát hiện từ cấm trong content.md: {bad!r}"
    (BOOK_DIR / "content.md").write_text(content_md, encoding="utf-8")

    plates = [
        ("thap-hinh-khi-than-tam.svg", "Tháp 4 bậc Hình < Khí < Thần < Tâm"),
        ("tam-dinh-ngu-quan.svg", "Sơ đồ Tam Đình & Ngũ Quan (tham chiếu đối chiếu)"),
    ]
    title_vi = "Cảm xúc & Cơ thể (William James, 1890)"
    author = "William James (1842–1910) · Project Gutenberg #57634"
    subtitle = "Tuyển chọn 6 đoạn cốt lõi · Cầu nối Tâm chuyển Tướng & Phản hồi sinh lý"
    page_count, nbytes = b4._render_book_pdf(title_vi, subtitle, author, content_md, plates, OUT_PDF)

    import fitz  # noqa: PLC0415

    with fitz.open(OUT_PDF) as doc:
        pdf_txt = "\n".join(pg.get_text("text") for pg in doc)
        for pno, pg in enumerate(doc, 1):
            for lnk in pg.get_links():
                assert not str(lnk.get("uri") or "").startswith("file://"), f"p.{pno} file://"
            for fnt in pg.get_fonts():
                assert "LastResort" not in str(fnt[3]), f"p.{pno} LastResort font"
    flat_text = re.sub(r"\s+", " ", pdf_txt)
    for bad in FORBIDDEN_IN_PROSE:
        assert bad.lower() not in flat_text.lower(), f"Phát hiện từ cấm trong PDF: {bad!r}"
    assert flat_text.count("Dẫn đọc & Dịch ý tiếng Việt") == 6

    index_payload = {
        "book_id": BOOK_ID,
        "schema": "strata12-v1",
        "monograph_count": len(monographs),
        "editorial_filter_note": (
            "Chỉ tuyển 6 đoạn tâm lý học kinh điển về mối liên hệ hai chiều giữa cơ thể, giọng nói, tư thế và cảm xúc "
            "(Chương XXV, bản 1890); bổ sung rõ hiệu đính khoa học sau năm 1890."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "The Principles of Psychology, Vol. II, Ch. XXV: The Emotions (1890)",
        "author": author,
        "subject_id": "nhan_tuong",
        "school": "nhan_tuong_hoc",
        "language_orig": "en",
        "extractor": "lop_chu",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "published_pdf": f"data/published/{PDF_FILENAME}",
        "sources_http_200": [
            SRC_URL,
            "https://www.gutenberg.org/cache/epub/57634/pg57634.txt",
        ],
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

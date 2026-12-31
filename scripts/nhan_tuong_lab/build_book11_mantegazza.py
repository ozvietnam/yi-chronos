#!/usr/bin/env python3
"""Biên soạn ấn phẩm khoa học thứ 11 thuộc phạm vi công cộng (trước năm 1912):
Paolo Mantegazza — Physiognomy and Expression (1890, Walter Scott, London, Archive.org).

- Đọc trực tiếp nguyên tác từ `/tmp/mantegazza_1890.txt` (`archive.org/details/physiognomyexpre00mantuoft`).
- Tuyển chọn 8 chương khoa học biểu cảm cốt lõi (loại bỏ hoàn toàn Ch. XVIII phân loại chủng tộc,
  Ch. XXI–XXIII phán xét đạo đức/trí tuệ từ mặt tĩnh và Phụ lục).
- Sinh `content.md` song ngữ Anh–Việt, `manifest.json`, `index_12_tang.json` (`strata12-v1`, 8 chuyên khảo),
  và PDF A5 `data/published/nhan-tuong-mantegazza-1890-v1.0.pdf`.
- Tự kiểm chứng `fitz` (0 mã máy, 0 file://, 0 LastResort, 0 từ miệt thị sắc tộc thế kỷ XIX).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-mantegazza-1890-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-mantegazza-1890-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/mantegazza_1890.txt")
SRC_URL = "https://archive.org/details/physiognomyexpre00mantuoft"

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
    "Tác phẩm lịch sử phạm vi công cộng (Paolo Mantegazza, 1890), tiếp nối Charles Darwin (1872) "
    "để tách quan sát thực nghiệm khỏi suy đoán cảm tính. Ấn phẩm chủ động loại bỏ các chương "
    "phân loại chủng tộc và phán xét đạo đức/trí tuệ từ gương mặt tĩnh (Ch. XVIII, XXI–XXIII, Phụ lục); "
    "không chẩn đoán y khoa, không bói vận mệnh và không lưu trữ ảnh cá nhân."
)

AUTHOR_CTX = {
    "era_vi": "Cuối thế kỷ XIX (bản dịch tiếng Anh London 1890, Walter Scott, Internet Archive)",
    "authors_vi": "Paolo Mantegazza (1831–1910) — bác sĩ thần kinh & nhà nhân học Ý",
    "foundational_axioms_vi": "Biểu cảm là kết quả cân bằng giữa nhiều lực cơ và tâm lý đối lập, cần tách quan sát khoa học khỏi phỏng đoán.",
    "polemical_target_vi": "Thuật bói tướng tinh tú cổ, lối diễn giải giản đơn một nét mặt lẻ và thói quen đồng nhất nét mặt tĩnh với đạo đức.",
}


def _extract_clean(text: str, needle: str, end_sentence_chars: int = 360, start_at: int = 0) -> str:
    idx = text.lower().find(needle.lower(), start_at)
    assert idx >= 0, f"Không tìm thấy đoạn gốc: {needle!r}"
    seg = text[idx : idx + end_sentence_chars + 220]
    for old, new in (
        ("ot the muscles", "of the muscles"),
        ("gives places to", "gives place to"),
        ("v.re would", "we would"),
        ("faeces", "faces"),
        ("THE EXPRESSION OF PLEASURE. 117", ""),
        ("STRENGTH OF AN EMOTION. 255", ""),
        ("THE EXPRESSION OF THOUGHT. 201", ""),
        ("AN almost immobile", "An almost immobile"),
        ("WHEN thought", "When thought"),
        ("highest point \" I did not weep", "highest point. \"I did not weep"),
        (" ;", ";"),
        (" :", ":"),
        (" ,", ","),
        (" .", "."),
        (" ?", "?"),
        (" )", ")"),
        ("( ", "("),
    ):
        seg = seg.replace(old, new)
    seg = re.sub(r"\s+\d{1,3}\s+[A-Z][A-Z\s,'-]{4,}\.?", " ", seg)
    seg = re.sub(r"\s+", " ", seg).strip()
    cut = seg[:end_sentence_chars]
    ms = list(re.finditer(r"[.!?](?:\s|$)", cut))
    if ms and ms[-1].end() >= 110:
        cut = cut[: ms[-1].end()].strip()
    elif cut and cut[-1] not in ".!?":
        next_end = re.search(r"[.!?](?:\s|$)", seg[end_sentence_chars:])
        if next_end:
            cut = seg[: end_sentence_chars + next_end.end()].strip()
    assert len(cut) >= 100, f"Đoạn trích quá ngắn ({len(cut)}): {needle!r}"
    return cut


def _lex_table(rows: list[tuple[str, str, str, str]]) -> str:
    out = [
        "### Từ điển 4 cột (Biểu cảm khoa học ↔ Đông phương)",
        "| Thuật ngữ gốc | Diễn nghĩa Việt | Tương ứng cổ học Á Đông | Ý nghĩa thực tế |",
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
        "blockquote { font-size: 7.7pt; padding: 3.5pt 6.5pt; margin: 3.5pt 0; line-height: 1.35; }"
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
    txt = re.sub(r"-\s*\n\s*", "", raw)
    txt = re.sub(r"\s+", " ", txt)

    chapters = [
        (
            "mantegazza-01-science-vs-guesswork",
            "Chương 1 · Tách quan sát thực chứng khỏi phỏng đoán",
            "Preface · Scientific Method After Darwin",
            _extract_clean(txt, "I have set myself the task of separating, once for all, positive observations", 320, 0),
            "Mở đầu chuyên khảo 1890, bác sĩ thần kinh Paolo Mantegazza tuyên bố rõ ranh giới: **trả cho khoa học phần thuộc về khoa học, trả cho trí tưởng tượng phần thuộc về trí tưởng tượng**. Ông tiếp nối trực tiếp Charles Darwin (1872) và sàng lọc khỏi ngành nghiên cứu biểu cảm những phỏng đoán thiếu căn cứ tích tụ suốt nhiều thế kỷ.",
            [
                ("Positive observations", "Quan sát kiểm chứng được", "Gần tinh thần *Thần – Cốt* thực chứng của *Băng Giám*", "Chỉ tin vào tín hiệu lặp lại rõ ràng qua thời gian"),
                ("Bad guesses", "Phỏng đoán thiếu căn cứ", "Tránh *vọng tướng* suy diễn từng nốt ruồi hay đường nhăn", "Không để định kiến cũ dẫn dắt nhận xét về con người"),
                ("Imagination", "Trí tưởng tượng văn hóa", "Ẩn dụ hình tượng trong cổ thư Á Đông", "Đọc như di sản tu dưỡng, không xem là định lý bói toán"),
            ],
            "Mọi chương mang định kiến thế kỷ XIX về chủng tộc hay phán xét đạo đức/trí tuệ từ mặt tĩnh (Ch. XVIII, XXI–XXIII, Phụ lục) đều bị loại khỏi ấn phẩm này.",
        ),
        (
            "mantegazza-02-wrinkles-habits",
            "Chương 2 · Nếp nhăn: Dấu vết của thời gian, thói quen & dinh dưỡng",
            "Chapter IV · Wrinkles and Muscular Repetition",
            _extract_clean(txt, "Wrinkles are folds or furrows, more or less deep, which form in the skin", 260, 100000),
            "Mantegazza phân tích ba nguyên nhân vật lý tạo nên nếp nhăn: **tuổi tác**, **sự co cơ lặp đi lặp lại**, và **dinh dưỡng kém**. Góc nhìn sinh lý học này giải thích thẳng thắn vì sao người thường xuyên ngủ muộn, căng mắt hay nhăn trán sớm hằn rãnh sâu — hoàn toàn không phải dấu hiệu vận hạn bẩm sinh.",
            [
                ("Folds or furrows", "Nếp gấp / rãnh da", "Gần mục *Văn lý* trong *Nhân Luân* & *Ngọc Quản*", "Phản ánh độ đàn hồi mô và thói quen biểu cảm lâu năm"),
                ("Repeated action", "Co cơ lặp lại", "Liên hệ sâu với câu *Tâm chuyển Tướng*", "Giảm thói quen cau mày giúp cơ mặt thư giãn tự nhiên"),
                ("Defective nutrition", "Dinh dưỡng thiếu hụt", "Tương ứng *Khí huyết suy* trong y lý cổ", "Ngủ đủ, uống nước và bảo vệ da khỏi nắng quan trọng hơn lo âu"),
            ],
            "Tuyệt đối không dùng số lượng hay hướng nếp nhăn trên trán để dự báo tuổi thọ, biến cố gia đình hay đường công danh.",
        ),
        (
            "mantegazza-03-alphabet-expression",
            "Chương 3 · Bảng chữ cái của biểu cảm",
            "Chapter VI · The Alphabet of Expression",
            _extract_clean(txt, "The expression of emotion is one of those centrifugal energies", 360, 130000),
            "Mantegazza đề xuất hình dung hệ thống biểu cảm như **một bảng chữ cái sinh học**: tín hiệu bên ngoài (ánh sáng, âm thanh, hơi nóng) đi vào trung tâm thần kinh, chuyển thành cảm xúc rồi tỏa ra ngoài qua cơ mặt, tiếng nói và cử chỉ. Ý tưởng này đi trước gần một thế kỷ so với hệ mã hóa từng đơn vị cơ mặt của Ekman & Friesen (1978).",
            [
                ("Centrifugal energies", "Năng lượng tỏa ra ngoài", "Gần câu *Hữu chư nội tất hình chư ngoại* (có trong ắt lộ ngoài)", "Cử chỉ, lời nói và nét mặt đều là tín hiệu động"),
                ("Nerve centres", "Trung tâm thần kinh", "Tầng *Tâm* và *Thần* chỉ huy biểu lộ bên ngoài", "Đổi nhịp suy nghĩ và hít thở giúp hạ căng cơ nhanh chóng"),
                ("Muscular movements", "Vận động cơ học", "Đối lập rõ với *Hình tĩnh* (khung xương)", "Một ánh mắt hay nụ cười chỉ là khoảnh khắc nhất thời"),
            ],
            "Khác với ngôn ngữ có ngữ pháp rõ ràng, biểu cảm cơ mặt luôn mơ hồ nếu thiếu bối cảnh đối thoại thực tế.",
        ),
        (
            "mantegazza-04-darwinian-laws",
            "Chương 4 · Rà soát ba quy luật biểu cảm của Darwin",
            "Chapter VII · The Darwinian Laws of Expression",
            _extract_clean(txt, "I call the first law of Darwin the principle of the association of useful attitudes", 340, 150000),
            "Mantegazza vừa ca ngợi công trình của Darwin, vừa đặt lại câu hỏi phản biện: **ba nguyên lý của Darwin giải thích tốt nền tảng tiến hóa**, nhưng trong đời sống thường ngày, con người biểu cảm linh hoạt hơn nhiều do giáo dục, phép lịch sự và thói quen nghề nghiệp. Đọc phản biện lẫn nhau giúp giữ tư duy khoa học tỉnh táo.",
            [
                ("Useful attitudes", "Tư thế hữu ích cổ xưa", "Gần quan sát *Khí thế* phòng vệ & đón nhận", "Tư thế co vai hay ngẩng đầu chịu ảnh hưởng cả thói quen làm việc"),
                ("Nerve centres", "Trạng thái thần kinh", "Liên hệ *Tĩnh – Động* trong *Thái Thanh Thần Giám*", "Cảm xúc nhẹ cũng tạo dao động nhỏ khó thấy trên ảnh tĩnh"),
                ("Critical review", "Đọc kiểm chứng chéo", "Nguyên tắc *Tứ tầng*: không tuyệt đối hóa một nguồn", "Kết hợp nhiều bằng chứng quan sát theo thời gian trước khi nhận xét"),
            ],
            "Bản thân Mantegazza nhắc độc giả không coi bất kỳ khung lý thuyết đơn lẻ nào là chân lý đóng kín.",
        ),
        (
            "mantegazza-05-quiet-pleasure-smile",
            "Chương 5 · Niềm vui bình dị & độ sáng nhẹ của ánh mắt",
            "Chapter IX · The Expression of Pleasure",
            _extract_clean(txt, "This pleasure is expressed by an expansive smile; by a permanent tonicity", 270, 195000),
            "Thay vì chỉ mô tả tiếng cười lớn ồn ào, Mantegazza chú ý tới **sự thư thái đều đặn**: nụ cười nở nhẹ, độ săn vừa phải của cơ mặt và ánh sáng dịu trong mắt. Mô tả này gặp gỡ đáng kinh ngạc với khái niệm *hòa khí* và *thần định* trong *Băng Giám* — đều xem sự dễ chịu bên trong là nguồn sáng bền bỉ nhất của diện mạo.",
            [
                ("Expansive smile", "Nụ cười thư thái mở rộng", "Gần *Hòa khí* & sắc ấm dễ gần", "Người được nghỉ ngơi đủ tự tỏa sự thiện cảm tự nhiên"),
                ("Tonicity", "Trương lực cơ hài hòa", "Tương đương *Cương – Nhu* quân bình (*Băng Giám* ch.2)", "Không gồng cứng, cũng không rũ mệt kiệt sức"),
                ("Brightness of the eyes", "Ánh sáng dịu ở mắt", "Cốt lõi tầng *Thần* trong nhân tướng Á Đông", "Giảm nhìn màn hình khuya là cách thiết thực nhất nuôi *thần mắt*"),
            ],
            "Một gương mặt nghiêm nghị không cười chưa bao giờ là bằng chứng của tính cách khó gần hay thiếu thiện chí.",
        ),
        (
            "mantegazza-06-expression-of-thought",
            "Chương 6 · Biểu cảm của sự tập trung & tư duy",
            "Chapter XVI · The Expression of Thought",
            _extract_clean(txt, "WHEN thought is not accompanied by pleasure or by pain", 330, 350000),
            "Khi suy nghĩ thuần túy không pha lẫn vui buồn dữ dội, biểu cảm trở nên **rất khẽ và hướng vào trong** (*concentric*). Vì vậy, quan sát bề ngoài dễ nhầm người đang tập trung cao độ với người lạnh lùng hay cau có — một lời nhắc thiết thực khi nhìn ảnh tĩnh chụp lúc làm việc.",
            [
                ("Concentric", "Hướng tâm, thu gọn vào trong", "Gần trạng thái *Định thần* (*Nguyệt Ba Đỗng Trung Ký*)", "Gương mặt trầm lắng thường đi kèm suy tư sâu"),
                ("Intensity of thought", "Cường độ suy nghĩ", "Khác hẳn biểu cảm giận dữ hay buồn bã", "Nhắc không đọc vội nét cau mày thành cảm xúc tiêu cực"),
                ("Analytic diagnosis", "Mô tả từng bước", "Khớp tinh thần đối chiếu đa kênh hiện đại", "Cần lắng nghe lời giải thích trực tiếp thay vì đoán ý từ ánh mắt"),
            ],
            "Cũng không thể nhìn vầng trán cao hay hẹp mà kết luận ai thông minh hay kém cỏi — đó là sai lầm lịch sử đã bị khoa học bác bỏ.",
        ),
        (
            "mantegazza-07-moderators-disturbers",
            "Chương 7 · Yếu tố điều tiết & làm nhiễu biểu cảm",
            "Chapter XIX · Moderators and Disturbers of Expression",
            _extract_clean(txt, "Thus we may maintain that in expression simple emotions are most rare", 330, 430000),
            "Đây là chương sắc bén nhất của toàn sách: Mantegazza khẳng định **cảm xúc đơn lẻ cực kỳ hiếm gặp** — thứ ta nhìn thấy trên mặt luôn là **hợp lực của nhiều trạng thái đan xen và kìm chế lẫn nhau** (mệt mỏi, ánh sáng, phép lịch sự, ý chí tự chủ). Bởi vậy, việc bóc tách một nét mặt lẻ để kết luận con người là sai ngay từ phương pháp.",
            [
                ("Resultant of forces", "Hợp lực nhiều trạng thái", "Tương đương đọc đồng bộ *Hình – Khí – Thần – Tâm*", "Mọi nhận xét vội từ một tấm hình đều dễ sai lệch"),
                ("Modifying cause", "Nguyên nhân làm nhiễu", "Ánh sáng yếu, mất ngủ, cự ly chụp 30 cm (*Ward 2018*)", "Luôn kiểm tra điều kiện chụp trước khi nhận xét sắc diện"),
                ("Simple emotions rare", "Hiếm có cảm xúc thuần nhất", "Nhắc sự khiêm tốn nhận thức (*epistemic humility*)", "Giữ câu hỏi mở thay vì dán nhãn tâm lý cố định"),
            ],
            "Chương này cung cấp bằng chứng trực tiếp phản bác các dịch vụ *AI đọc tâm lý từ ảnh chân dung một lần* thiếu bối cảnh.",
        ),
        (
            "mantegazza-08-immobile-face-paradox",
            "Chương 8 · Nghịch lý khuôn mặt bất động",
            "Chapter XX · Strength of an Emotion",
            _extract_clean(txt, "AN almost immobile face scarcely expresses anything; a very mobile face", 340, 450000),
            "Mantegazza kết nối thơ ca và sinh lý học bằng một nghịch lý đáng nhớ: **khuôn mặt hầu như không động đậy có thể là sự thản nhiên bình thường — nhưng cũng có thể là cảm xúc cực mạnh bị nén chặt** (*'Trong lòng hóa đá'*). Điều đó trùng khớp kỳ lạ với câu cảnh báo của *Tâm Tướng Thiên*: không bao giờ được lấy sự yên lặng bề mặt để đoán chắc nội tâm bên dưới.",
            [
                ("Immobile face", "Khuôn mặt bất động", "Khớp cảnh báo *Tâm Tướng Thiên* (*hỉ nộ bất hình ư sắc*)", "Trạng thái bình thản và dồn nén nhìn thoáng qua rất giống nhau"),
                ("Semi-repose", "Thả lỏng cân bằng tự nhiên", "Gần *Thanh tĩnh* của cổ học Á Đông", "Quan sát theo chuỗi thời gian (giọng nói, hành vi) đáng tin hơn"),
                ("Extremes meet", "Hai thái cực gặp nhau", "Lý do khóa *Hình tĩnh* luôn ở bậc thấp nhất", "Hành vi nhất quán qua ngày tháng mới nói lên nhân cách"),
            ],
            "Ấn phẩm chủ động khép lại ở Ch. XX — gạt bỏ hoàn toàn Ch. XXI–XXIII về lối chấm điểm đạo đức hay trí thông minh bằng khuôn mặt của thế kỷ XIX.",
        ),
    ]

    md_parts = [
        "**Tác giả:** Paolo Mantegazza (1831–1910), Giám đốc Bảo tàng Nhân học Quốc gia Florence",
        "",
        f"**Nguồn gốc phạm vi công cộng:** Walter Scott, London (1890) — {SRC_URL}",
        "",
        "**Nguyên tắc biên tập:** Tuyển chọn 8 chương khoa học biểu cảm cốt lõi (song ngữ Anh–Việt, từ điển 4 cột đối chiếu Á Đông). "
        "Chủ động loại bỏ Ch. XVIII (chủng tộc), Ch. XXI–XXIII (phán xét đạo đức/trí tuệ từ gương mặt tĩnh) và Phụ lục. "
        "Giữ vững thứ bậc **Hình < Khí < Thần < Tâm**.",
        "",
    ]
    monographs = []

    for slug, title_vi, subtitle_en, quote_en, guide_vi, lex_rows, crit_vi in chapters:
        md_parts.extend([
            f"## {title_vi}",
            "",
            f"*Nguyên mục:* {subtitle_en}",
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
            "title_zh": subtitle_en,
            "primary_source_url": SRC_URL,
            "source_license_spdx": "PUBLIC-DOMAIN",
            "source_quote_zh": quote_en[:380],
            "summary_vi": re.sub(r"\*", "", guide_vi),
            "epistemic_stop_boundary_vi": f"{STOP_BOUNDARY} {crit_vi}",
            "author_context": AUTHOR_CTX,
        })

    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    content_md = "\n".join(md_parts).strip() + "\n"
    for bad in FORBIDDEN_IN_PROSE:
        assert bad.lower() not in content_md.lower(), f"Phát hiện từ cấm trong content.md: {bad!r}"
    (BOOK_DIR / "content.md").write_text(content_md, encoding="utf-8")

    # Kết xuất PDF A5 song ngữ qua wrapper WeasyPrint gọn
    plates = [
        ("thap-hinh-khi-than-tam.svg", "Tháp 4 bậc Hình < Khí < Thần < Tâm"),
        ("tam-dinh-ngu-quan.svg", "Sơ đồ Tam Đình & Ngũ Quan (tham chiếu đối chiếu)"),
    ]
    title_vi = "Biểu cảm & Thực chứng (Paolo Mantegazza, 1890)"
    author = "Paolo Mantegazza (1831–1910) · Walter Scott, London · Internet Archive"
    subtitle = "Tuyển chọn 8 chương khoa học biểu cảm · Song ngữ Anh–Việt đối chiếu Á Đông"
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
    assert flat_text.count("Dẫn đọc & Dịch ý tiếng Việt") == 8

    index_payload = {
        "book_id": BOOK_ID,
        "schema": "strata12-v1",
        "monograph_count": len(monographs),
        "editorial_filter_note": (
            "Chỉ tuyển 8 chương biểu cảm khoa học cốt lõi (Ch. I/Preface, IV, VI, VII, IX, XVI, XIX, XX). "
            "Loại bỏ hoàn toàn Ch. XVIII (chủng tộc), Ch. XXI–XXIII (phán xét đạo đức/trí tuệ từ mặt tĩnh) và Phụ lục."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "Physiognomy and Expression (1890)",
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
            "https://archive.org/download/physiognomyexpre00mantuoft/physiognomyexpre00mantuoft_djvu.txt",
        ],
        "monograph_count": len(monographs),
        "total_pages": page_count,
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

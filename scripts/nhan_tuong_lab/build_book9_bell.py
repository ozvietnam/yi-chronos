#!/usr/bin/env python3
"""Biên soạn ấn phẩm giải phẫu thứ 9 thuộc phạm vi công cộng (trước năm 1912):
Sir Charles Bell — Giải phẫu và Triết lý Biểu cảm (1844 / ấn bản 1893, Internet Archive).

- Đọc trực tiếp nguyên tác từ `/tmp/bell_1893.txt` (`archive.org/details/anatomyphilosoph00bell`).
- Sinh `content.md` song ngữ Anh–Việt (8 chương giải phẫu cốt lõi, dẫn đọc, từ điển 4 cột đối chiếu Đông–Tây,
  lưu ý đọc phản biện), `manifest.json`, `index_12_tang.json` (`strata12-v1`, 8 chuyên khảo),
  và PDF A5 `data/published/nhan-tuong-charles-bell-giai-phau-1844-v1.0.pdf`.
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

BOOK_ID = "nhan-tuong-charles-bell-giai-phau-1844-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-charles-bell-giai-phau-1844-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/bell_1893.txt")
SRC_URL = "https://archive.org/details/anatomyphilosoph00bell"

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
    "hindoo",
    "savage",
    "primitive",
    "lunatic",
    "idiot",
    "hottentot",
)

STOP_BOUNDARY = (
    "Khóa thứ bậc Hình < Khí < Thần < Tâm (Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành). "
    "Tác phẩm giải phẫu học lịch sử phạm vi công cộng (Sir Charles Bell, bản 1844 / in lại 1893), "
    "làm rõ cơ chế cơ mặt – hô hấp – tuần hoàn đằng sau biểu cảm nhất thời; không thay thế chẩn đoán "
    "y khoa, không đoán vận mệnh hay đạo đức từ ngoại hình bẩm sinh và không lưu ảnh cá nhân."
)

AUTHOR_CTX = {
    "era_vi": "Thế kỷ XIX (bản thứ ba 1844, ấn bản London 1893, Internet Archive)",
    "authors_vi": "Sir Charles Bell (1774–1842) — bác sĩ giải phẫu & thần kinh học",
    "foundational_axioms_vi": "Bộ máy hô hấp và mạng lưới cơ mặt mảnh là nhạc cụ sinh lý trực tiếp phát đi biểu cảm con người.",
    "polemical_target_vi": "Sự tách rời giữa mô tả nét mặt bề ngoài với giải phẫu cơ bắp, hơi thở và bối cảnh tỉnh táo của cơ thể.",
}


def _extract_clean(text: str, needle: str, end_sentence_chars: int = 380) -> str:
    idx = text.lower().find(needle.lower(), 10000)
    assert idx >= 0, f"Không tìm thấy đoạn gốc: {needle!r}"
    seg = text[idx : idx + end_sentence_chars + 180]
    # Làm sạch tối thiểu lỗi OCR rõ ràng (`tlie` -> `the`, `heart s` -> `heart's`, dấu khoảng trắng trước `:;.,`)
    for old, new in (
        ("heart s action", "heart's action"),
        ("consola) tory", "consolatory"),
        ("(d, fig. p. 92), ", ""),
        ("tlie ", "the "),
        ("Derceived", "perceived"),
        ("df death", "of death"),
        ("manifested In fear", "manifested. In fear"),
        ("Lips", "lips"),
        (" ;", ";"),
        (" :", ":"),
        (" ,", ","),
        (" .", "."),
        (" ?", "?"),
        (" )", ")"),
        ("( ", "("),
    ):
        seg = seg.replace(old, new)
    # Bỏ tiêu đề trang đầu OCR (ví dụ: `96 THE EXPRESSION OF THE EYE.`)
    seg = re.sub(r"\s+\d{1,3}\s+[A-Z][A-Z\s,'-]{4,}\.?", " ", seg)
    seg = re.sub(r"\s+", " ", seg).strip()
    cut = seg[:end_sentence_chars]
    ms = list(re.finditer(r"[.!?](?:\s|$)", cut))
    if ms and ms[-1].end() >= 110:
        cut = cut[: ms[-1].end()].strip()
    elif cut and cut[-1] not in ".!?":
        # Đảm bảo dừng đúng ranh giới câu nếu không có dấu câu trước mốc cắt
        next_end = re.search(r"[.!?](?:\s|$)", seg[end_sentence_chars:])
        if next_end:
            cut = seg[: end_sentence_chars + next_end.end()].strip()
    assert len(cut) >= 100, f"Đoạn trích quá ngắn ({len(cut)}): {needle!r}"
    assert cut[0].isupper(), f"Đoạn trích bị cắt đầu câu ({cut[:40]!r}): {needle!r}"
    return cut


def _lex_table(rows: list[tuple[str, str, str, str]]) -> str:
    out = [
        "### Từ điển 4 cột (Giải phẫu ↔ Đông phương)",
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

    raw = SRC_TXT.read_text(encoding="utf-8")
    txt = re.sub(r"-\s*\n\s*", "", raw)
    txt = re.sub(r"\s+", " ", txt)

    chapters = [
        (
            "bell-01-respiration-expression",
            "Chương 1 · Hô hấp: Nhạc cụ gốc của mọi biểu cảm",
            "Essay VIII · Apparatus of Respiration",
            _extract_clean(txt, "In fear or in grief, the movements of the nostrils", 260),
            "Trước Darwin gần ba mươi năm, bác sĩ giải phẫu Charles Bell đã nêu phát hiện nền tảng: **cảm xúc vận hành trực tiếp qua bộ máy hô hấp**. Từ cánh mũi phập phồng, run môi đến tiếng nấc hay hơi thở dài đều dùng chung đường thần kinh với sự hít thở — nối thẳng khoa học thế kỷ XIX với trục *Khí* và *Thanh âm* trong cổ thư Á Đông.",
            [
                ("Respiration", "Bộ máy hô hấp", "Tương đương trục *Khí* (*Hình < Khí < Thần < Tâm*)", "Hơi thở là điểm bắt đầu thực tế để lấy lại sự điềm tĩnh"),
                ("Tremor of lips", "Run môi khi xúc động", "Liên hệ *thần táo* & căng thẳng ngắn hạn", "Không lấy ảnh chụp lúc run hay xúc động làm nét tính cách"),
                ("Manifested", "Biểu lộ ra ngoài", "Gần *tình thái* trong *Băng Giám* ch.4", "Động thái thay đổi theo phút, khác hẳn khung xương tĩnh"),
            ],
            "Rung giọng hay thở gấp chỉ phản ánh cường độ cảm xúc hoặc mệt thể lực ngay thời điểm đó — không mang ý nghĩa dự báo vận hạn.",
        ),
        (
            "bell-02-blushing-surface",
            "Chương 2 · Đỏ mặt & mạng lưới mạch máu bề mặt",
            "Essay III · Blushing and Surface Circulation",
            _extract_clean(txt, "Blushing is too sudden and too partial to be traced", 275),
            "Bell chỉ ra đỏ mặt diễn ra quá nhanh và quá cục bộ (chỉ vùng mặt, cổ và ngực trên) nên không thể giải thích giản đơn bằng nhịp tim đập mạnh. Ông coi đây là cơ chế biểu cảm tự nhiên bẩm sinh của con người khi đối diện tình huống xã hội — mở đường cho nghiên cứu đỏ mặt của Darwin (1872).",
            [
                ("Blushing", "Hiện tượng đỏ mặt", "Một dạng biến thiên *Khí sắc* cực nhanh", "Đổi theo nhiệt độ phòng, ánh sáng đèn và sự ngại ngùng"),
                ("Too partial", "Cục bộ từng vùng", "Nhắc không phán toàn thân từ một mảng da", "Màu da camera điện thoại dễ bị lệch cân bằng trắng"),
                ("Natural provision", "Cơ chế bẩm sinh", "Gần *tri sỉ* & tự nhận thức phương Đông", "Là nét nhân bản, không phải bằng chứng gian dối hay yếu kém"),
            ],
            "Tuyệt đối không dùng sắc đỏ hay tái trên vùng má để suy đoán bệnh lý tim mạch hoặc đánh giá lòng trung thực.",
        ),
        (
            "bell-03-corrugator-brow",
            "Chương 3 · Cơ nhăn mày & ấn tượng tập trung tư duy",
            "Essay V · The Corrugator Supercilii Muscle",
            _extract_clean(txt, "The most remarkable muscle of the human face is the corrugator", 330),
            "Một trong những cơ nhỏ đặc biệt nhất trên mặt người là *corrugator supercilii* (cơ cau mày), bám vào xương trán ngay trên sống mũi. Chỉ một co nhẹ của cặp cơ mảnh này cũng lập tức truyền tải ấn tượng **suy tư sâu sắc** — đối kháng trực tiếp với cơ trán nâng mày khi ngạc nhiên hoặc mở mắt đón ánh sáng.",
            [
                ("Corrugator supercilii", "Cơ cau mày", "Nằm tại vùng *Ấn đường* giữa hai lông mày", "Co tự động khi đọc chữ nhỏ, chói nắng hoặc suy nghĩ khó"),
                ("Antagonist muscle", "Cơ đối kháng", "Song hành nhịp *Cương – Nhu* (*Băng Giám* ch.2)", "Thả lỏng trán giúp giảm cảm giác căng mắt và đau đầu nhẹ"),
                ("Idea of mind", "Ấn tượng tâm trí", "Khớp *Tâm chuyển Tướng*", "Ngủ đủ giấc và bớt nhìn màn hình gần làm dịu nét cau mày"),
            ],
            "Đường rãnh dọc giữa hai mày (hay bị dân gian gắn nhãn nặng nề) thực chất thường chỉ là dấu vết vận động cơ *corrugator* tích tụ theo năm tháng.",
        ),
        (
            "bell-04-eye-movement",
            "Chương 4 · Nhãn cầu & giới hạn khi đọc ánh mắt",
            "Essay IV · Expression of the Human Eye",
            _extract_clean(txt, "It is so far consola) tory to reflect", 300),
            "Bell thận trọng chỉ rõ những chuyển động mắt trông như đau đớn cực độ khi ngất xỉu thực ra chỉ là **hệ quả sinh lý khi dây thần kinh thị giác tạm ngừng tiếp nhận**. Đó là bài học quý giá nhắc ta tách bạch hoàn toàn hiện tượng giải phẫu học khỏi sự phán xét cảm tính hoặc huyền bí hóa ánh mắt.",
            [
                ("White of the eye", "Phần tròng trắng", "Thường được sách xưa ví von nhiều dạng mắt", "Mức lộ tròng trắng phụ thuộc góc nhìn, mí bẩm sinh và độ mỏi"),
                ("Insensibility", "Giảm nhận thức tạm thời", "Cảnh báo không suy diễn đạo đức từ ảnh tĩnh", "Trong tình huống ngất/mệt cần ưu tiên sơ cứu y tế ngay"),
                ("Nerve of vision", "Thần kinh thị giác", "Tầng *Thần* gắn liền sức khỏe nghỉ ngơi", "Nhắm mắt nghỉ 2 phút cải thiện ngay vẻ linh hoạt của ánh nhìn"),
            ],
            "Bản hiện đại tuyệt đối không gán nhãn đạo đức xấu hay yểu thọ cho bất kỳ dáng mắt hay tỷ lệ tròng trắng bẩm sinh nào.",
        ),
        (
            "bell-05-mouth-speech",
            "Chương 5 · Vùng miệng: Sứ mệnh của ngôn ngữ & biểu cảm",
            "Essay II · Human Voice and Speech",
            _extract_clean(txt, "And so must we consider the different functions of the mouth", 240),
            "So sánh với các loài khác, Bell nhấn mạnh bước tiến đặc biệt nhất ở khuôn mặt người: **vùng miệng không chỉ để ăn mà còn để phát âm, đối thoại và bày tỏ sự dịu dàng**. Vì vậy, khi nhìn phần hạ đình (môi và cằm), giá trị cao nhất nằm ở cách ta cất lời rõ ràng và tử tế chứ không nằm ở kích thước khuôn hàm.",
            [
                ("Voice and speech", "Thanh âm & ngôn ngữ", "Trùng khớp *Xuất Nạp Quan* & *Ngôn giả tâm chi thanh*", "Lời nói rành mạch, hòa nhã là dấu hiệu giao tiếp đáng tin"),
                ("Softer passions", "Cảm xúc dịu nhẹ", "Gần đức *Nhu hòa* trong *Băng Giám*", "Nụ cười tự nhiên gắn với sự lắng nghe hơn là vẻ đẹp khuôn mẫu"),
                ("Distinctive office", "Chức năng đặc trưng", "Khẳng định *Ngôn hành* đứng trên *Hình tĩnh*", "Rèn cách diễn đạt mạch lạc có giá trị hơn lo lắng dáng môi"),
            ],
            "Mọi nhãn gán đẹp – xấu hay sang – hèn lên khuôn miệng hoặc cằm đều đi ngược tinh thần tôn trọng sự đa dạng hình thái con người.",
        ),
        (
            "bell-06-orbicularis-angles",
            "Chương 6 · Cơ vòng môi & khóe miệng",
            "Essay IV · Muscles Depressing the Angles of the Mouth",
            _extract_clean(txt, "In ourselves, when these muscles draw upon the orbicularis", 260),
            "Bell mô tả cơ vòng môi (*orbicularis oris*) như một hệ thống dây kéo cân bằng: khi nhóm cơ hạ khóe miệng thắng thế, vẻ mặt lập tức trĩu nặng dù người đó có thể đang bình thường hoặc mệt mỏi sau một ngày dài làm việc. Cơ chế này giải thích rõ tính tạm thời của biểu cảm vùng miệng.",
            [
                ("Angles of the mouth", "Khóe miệng hai bên", "Liên hệ vùng *Địa các* trong nhân tướng cổ", "Khóe miệng thay đổi mạnh theo độ mệt cơ và tư thế cổ"),
                ("Orbicularis", "Cơ vòng quanh môi", "Hoạt động phối hợp cùng nhóm cơ má – cằm", "Căng thẳng làm siết hàm vô thức gây nét mặt nghiêm nghị"),
                ("Bitter expression", "Vẻ mặt chùng xuống", "Nhắc đọc bối cảnh, tránh hiểu lầm", "Thả lỏng xương hàm trước khi chụp giúp gương mặt tự nhiên hơn"),
            ],
            "Một số người có cấu trúc khóe miệng hơi xuôi bẩm sinh — điều đó hoàn toàn không phản ánh tâm tính bi quan hay kém thân thiện.",
        ),
        (
            "bell-07-heart-lungs-control",
            "Chương 7 · Tự chủ cảm xúc & giới hạn của ý chí",
            "Essay III · Heart, Lungs and Outward Restraint",
            _extract_clean(txt, "Over such motions of the body the mind has an unequal control", 280),
            "Bell đưa ra nhận xét cực kỳ tinh tế: bằng ý chí mạnh mẽ, con người có thể **giữ tư thế ngay ngắn và kìm nén phần nào nét mặt**, nhưng luồng hơi từ tim và phổi vẫn để lộ trạng thái căng thẳng thật sự. Điều đó cho thấy sự bình tĩnh bền vững đến từ **rèn thói quen và hơi thở**, chứ không phải gồng cứng nét mặt.",
            [
                ("Heart and lungs", "Tim và phổi", "Gắn với cặp *Thanh – Âm* & *Khí huyết*", "Hơi thở đều là thước đo an toàn nhất của trạng thái thư giãn"),
                ("Unequal control", "Kiểm soát không đồng đều", "Khớp *Tâm Tướng Thiên*: che vẻ mặt vẫn lộ qua nhịp", "Đừng cố diễn mặt lạnh; hãy chăm sóc giấc ngủ và nhịp thở thật"),
                ("General bearing", "Phong thái chung", "Liên hệ *Dung mạo chỉnh* (*Băng Giám* ch.3)", "Thả lỏng vai và hít thở sâu tạo khí thế vững tự nhiên"),
            ],
            "Đây không phải mẹo *phát hiện nói dối* — không có dấu hiệu cơ thể đơn lẻ nào chứng minh ai đang nói thật hay nói dối.",
        ),
        (
            "bell-08-anatomy-ideal",
            "Chương 8 · Giải phẫu, nghệ thuật & tôn trọng vẻ đẹp đa dạng",
            "Essay IX · Anatomy and the Ideal in Art",
            _extract_clean(txt, "Were I to attempt a definition of the ideal in the representation", 320),
            "Khép lại tác phẩm dành cho giới họa sĩ và điêu khắc, Bell mượn định nghĩa khiêm tốn của nhà mỹ học Cicognara về *vẻ đẹp lý tưởng*: đó chỉ là quy ước tạo hình trong nghệ thuật, chứ **không phải thước đo phẩm giá con người ngoài đời thực**. Đây là điểm gặp gỡ đẹp giữa mỹ học giải phẫu phương Tây và chữ *Chỉnh* hài hòa riêng từng thể trạng trong *Băng Giám*.",
            [
                ("Ideal in art", "Lý tưởng tạo hình", "Đối chiếu chữ *Chỉnh* (*Băng Giám* ch.3)", "Cái đẹp nghệ thuật không dùng để chấm điểm đẹp–xấu ngoài đời"),
                ("Anatomy", "Giải phẫu học", "Bổ trợ phương pháp thực chứng hiện đại", "Hiểu cấu trúc cơ giúp nhìn con người thực tế và bao dung hơn"),
                ("Cicognara", "Nhà mỹ học Ý", "Nhấn mạnh tính lịch sử của chuẩn mực thẩm mỹ", "Chuẩn đẹp thay đổi theo từng thời kỳ và từng nền văn hóa"),
            ],
            "Toàn bộ bản trích lược bỏ hoàn toàn các đoạn suy luận về hộp sọ hay phân loại sắc tộc thế kỷ XIX, chỉ giữ lại di sản giải phẫu cơ mặt – hô hấp – mỹ học có giá trị lâu dài.",
        ),
    ]

    md_parts = [
        "# Giải phẫu và Triết lý Biểu cảm — Sir Charles Bell (1844 / 1893)",
        "",
        "> **Ấn phẩm giải phẫu học phạm vi công cộng (trước năm 1912):** Tuyển biên song ngữ Anh–Việt 8 chương cốt lõi từ *The Anatomy and Philosophy of Expression as Connected with the Fine Arts* (Sir Charles Bell, bản thứ ba 1844, ấn bản 1893 trên Internet Archive), công trình nền tảng từng được chính Charles Darwin dẫn chứng.",
        "",
        "> **Nguyên tắc biên tập sạch định kiến:** Chỉ tuyển giữ các luận điểm về **giải phẫu cơ mặt, hô hấp, tuần hoàn bề mặt và mỹ học tạo hình**; lược bỏ hoàn toàn các suy luận lỗi thời thế kỷ XIX về hộp sọ hay sắc tộc.",
        "",
    ]

    monos = []
    for slug, title_vi, title_en, en_quote, guide_vi, lex_rows, note_vi in chapters:
        md_parts.extend([
            f"## {title_vi}",
            f"- **Nguyên đề:** `{title_en}` · **Nguồn đối chiếu:** {SRC_URL}",
            "",
            f"> {en_quote}",
            "",
            f"**Dẫn đọc & Dịch ý tiếng Việt:** {guide_vi}",
            "",
            _lex_table(lex_rows),
            "",
            f"**Lưu ý đọc phản biện:** {note_vi}",
            "",
            f"**Giới hạn nhận thức:** {STOP_BOUNDARY}",
            "",
        ])
        monos.append({
            "slug": slug,
            "kind": "CLASSICAL_CHAPTER",
            "school": "nhan_tuong_hoc",
            "title_vi": title_vi,
            "title_zh": title_en,
            "primary_source_url": SRC_URL,
            "source_license_spdx": "PUBLIC-DOMAIN",
            "source_quote_zh": en_quote,
            "summary_vi": guide_vi,
            "epistemic_stop_boundary_vi": f"{STOP_BOUNDARY} {note_vi}",
            "author_context": AUTHOR_CTX,
        })

    md_text = "\n".join(md_parts).rstrip() + "\n"
    low_md = md_text.lower()
    for bad in FORBIDDEN_IN_PROSE:
        assert bad.lower() not in low_md, f"content.md còn lọt chuỗi cấm {bad!r}"

    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    (BOOK_DIR / "content.md").write_text(md_text, encoding="utf-8")

    plates = [
        ("thap-hinh-khi-than-tam.svg", "Tháp 4 bậc Hình < Khí < Thần < Tâm"),
        ("tam-dinh-ngu-quan.svg", "Sơ đồ Tam Đình & Ngũ Quan (tham chiếu đối chiếu)"),
    ]
    title_vi = "Giải phẫu và Triết lý Biểu cảm (Charles Bell, 1844)"
    author = "Sir Charles Bell (1774–1842) · Internet Archive"
    subtitle = "Song ngữ Anh–Việt 8 chương · Cơ mặt, Hô hấp & Mỹ học biểu cảm"
    pages, nbytes = b4._render_book_pdf(title_vi, subtitle, author, md_text, plates, OUT_PDF)

    import fitz

    with fitz.open(OUT_PDF) as doc:
        full_text = "\n".join(pg.get_text("text") for pg in doc)
        for pno, pg in enumerate(doc, 1):
            for lnk in pg.get_links():
                assert not str(lnk.get("uri") or "").startswith("file://"), f"p.{pno} file://"
            for fnt in pg.get_fonts():
                assert "LastResort" not in str(fnt[3]), f"p.{pno} LastResort font"
    flat_text = re.sub(r"\s+", " ", full_text)
    low_pdf = flat_text.lower()
    for bad in FORBIDDEN_IN_PROSE:
        assert bad.lower() not in low_pdf, f"{PDF_FILENAME} còn lọt {bad!r}"
    assert flat_text.count("Dẫn đọc & Dịch ý tiếng Việt") == 8

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "The Anatomy and Philosophy of Expression (1844 / 1893)",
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
            "https://archive.org/download/anatomyphilosoph00bell/anatomyphilosoph00bell_djvu.txt",
        ],
        "monograph_count": 8,
        "total_pages": pages,
        "pdf_bytes": nbytes,
        "chars": len(md_text),
    }
    (BOOK_DIR / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    idx = {
        "book_id": BOOK_ID,
        "schema": "strata12-v1",
        "monograph_count": len(monos),
        "editorial_filter_note": "Tuyển lọc giải phẫu cơ mặt, hô hấp, tuần hoàn bề mặt và mỹ học; loại bỏ hoàn toàn nhận định lỗi thời thế kỷ XIX về hộp sọ và sắc tộc.",
        "monographs": monos,
    }
    idx_prose = " ".join(
        f"{m['title_vi']} {m['title_zh']} {m['source_quote_zh']} {m['summary_vi']} {m['epistemic_stop_boundary_vi']}"
        for m in monos
    ).lower()
    for bad in FORBIDDEN_IN_PROSE:
        assert bad.lower() not in idx_prose, f"index_12_tang.json còn lọt chuỗi cấm {bad!r}"
    idx_text = json.dumps(idx, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    print(
        f"OK {BOOK_ID}: content={len(md_text.encode('utf-8'))}B | "
        f"index={len(idx_text.encode('utf-8'))}B ({len(monos)} monos) | "
        f"pdf={PDF_FILENAME} ({pages} A5 pages, {nbytes}B) | forbidden=0"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

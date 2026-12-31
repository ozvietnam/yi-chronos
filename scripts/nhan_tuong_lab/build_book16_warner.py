#!/usr/bin/env python3
"""Biên soạn ấn phẩm khoa học thực nghiệm thứ 16 thuộc phạm vi công cộng (1885):
Francis Warner, M.D. (1847–1926) — Physical Expression: Its Modes and Principles (London, 1885).

- Hoàn tất kệ sách cân xứng **16/16** (**8 Á Đông + 8 Phương Tây** trước năm 1912).
- Đọc trực tiếp nguyên tác tiếng Anh từ `/tmp/warner_1885.txt` (`archive.org/details/physicalexpressi00warnrich`,
  `possible-copyright-status: NOT_IN_COPYRIGHT`, không hạn chế truy cập).
- Tuyển chọn 6 đoạn cốt lõi về tư thế nghỉ ngơi, dáng bàn tay buông tự nhiên, đối chiếu trực tiếp
  ba tầng mặt (Tam Đình), phân biệt nhãn cầu với mí mắt–cung mày (Thần tại Mục) và quan sát mệt mỏi.
- Loại bỏ hoàn toàn thuật ngữ phân loại cũ thế kỷ XIX và mọi suy đoán bệnh lý hay định mệnh.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-francis-warner-1885-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-francis-warner-1885-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/warner_1885.txt")
SRC_URL = "https://archive.org/details/physicalexpressi00warnrich"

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
    "savage",
    "primitive",
    "hottentot",
)

STOP_BOUNDARY = (
    "Khóa thứ bậc Hình < Khí < Thần < Tâm (Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành). "
    "Tư liệu quan sát thần kinh – vận động lịch sử phạm vi công cộng (Francis Warner, London 1885, Internet Archive). "
    "Chỉ dùng để tự quan sát tư thế, nét mặt nghỉ và dấu hiệu mệt mỏi sinh hoạt — không thay thế chẩn đoán y khoa, "
    "không phán định mệnh và không lưu ảnh cá nhân."
)

AUTHOR_CTX = {
    "era_vi": "Thế kỷ XIX (ấn bản gốc London 1885 · Internet Archive)",
    "authors_vi": "Francis Warner, M.D. (1847–1926) — bác sĩ lâm sàng người Anh",
    "foundational_axioms_vi": "Biểu cảm biểu hiện ra ngoài qua tư thế cân bằng của các nhóm cơ, ánh nhìn và ba tầng mặt — cần quan sát động thay vì chỉ nhìn khung xương tĩnh.",
    "polemical_target_vi": "Lối gán ý nghĩa thần bí cho dáng tay hay đôi mắt mà không phân biệt đâu là cơ học tư thế, đâu là mệt mỏi nhất thời.",
}


def _lex_table(rows: list[tuple[str, str, str, str]]) -> str:
    out = [
        "**Từ điển 4 cột**",
        "",
        "| Thuật ngữ gốc | Diễn giải ngắn | Tương ứng Á Đông | Giải nghĩa hiện đại |",
        "| --- | --- | --- | --- |",
    ]
    for a, b, c, d in rows:
        out.append(f"| {a} | {b} | {c} | {d} |")
    return "\n".join(out)


def main() -> int:
    if not SRC_TXT.is_file():
        raise FileNotFoundError(f"Thiếu tệp nguồn đã xác minh: {SRC_TXT}")
    raw_flat = re.sub(r"\s+", " ", SRC_TXT.read_text(encoding="utf-8", errors="ignore"))

    # Định dạng: (slug, title_vi, title_en, quote_en, verify_fragment, guide_vi, lex_rows, crit_vi)
    chapters = [
        (
            "warner-01-posture-definition",
            "Chương 1 · Tư thế tĩnh là điểm khởi đầu quan sát",
            "Chapter VIII · Postures Considered as Means of Expression",
            "The term \"posture\" indicates the relative position of the several members of the body with regard to one another and the body in general. [...] For a posture is a condition of quiescence, and, as such, is more easily observed, described, and analyzed.",
            "relative position of the several members of the body with regard to one another",
            "Bác sĩ Francis Warner mở đầu phương pháp quan sát lâm sàng bằng một khái niệm giản dị mà chính xác: **tư thế là vị trí tương đối giữa các phần cơ thể khi ở trạng thái nghỉ**. Do tạm dừng chuyển động, tư thế dễ mô tả, đối chiếu và lặp lại hơn là những cử chỉ thoáng qua — tương đồng trực tiếp với mục *Dung Mạo* trong *Băng Giám* (chương 3).",
            [
                ("Posture", "Vị trí tương đối các bộ phận", "Dung mạo · Cử chỉ", "Tư thế vai, cổ, lưng khi đứng hay ngồi tự nhiên"),
                ("Quiescence", "Trạng thái tạm nghỉ", "Định tĩnh trong Băng Giám", "Khoảnh khắc lắng yên để dễ quan sát trung thực"),
                ("Relative position", "Tương quan giữa các phần", "Quân bình tổng thể", "Không soi một bộ phận rời rạc ngoài bố cục chung"),
            ],
            "Tư thế gù vai hay nghiêng đầu phần lớn do thói quen ngồi màn hình hoặc mỏi cơ — hoàn toàn rèn chỉnh được.",
        ),
        (
            "warner-02-nervous-hand-posture",
            "Chương 2 · Tư thế bàn tay thả lỏng và bàn tay căng",
            "Chapter IX · Postures of the Upper Extremity",
            "In the \"nervous hand\" the wrist is slightly flexed or bent, the metacarpo-phalangeal joints are moderately hyper-extended (extended beyond the straight line), the first and second internodes being either slightly flexed or kept straight. The thumb is extended backwards, and somewhat abducted from the fingers.",
            "the wrist is slightly flexed or bent",
            "Khác với lối bói toán đường chỉ tay, Warner mô tả **dáng bàn tay theo đúng cơ học khớp**: khi căng thẳng hoặc hồi hộp, cổ tay hơi gập còn gốc ngón và ngón cái có xu hướng ưỡn mở ra sau. Điều này nối thẳng với *Nhân Luân Đại Thống Phú* và phản biện của *Galton (1892)*: bàn tay phản ánh **thói quen lao động và trạng thái thần kinh tức thời**, không báo trước vận hạn.",
            [
                ("Nervous hand", "Bàn tay khi căng thẳng", "Thủ thế · Tình thái tay", "Dấu hiệu cơ học tạm thời khi hồi hộp hoặc mỏi"),
                ("Wrist slightly flexed", "Cổ tay hơi gập nhẹ", "Khí tụ hay buông ở khớp cổ tay", "Dễ thấy khi ngồi nghe lâu hoặc giữ tập trung cao"),
                ("Spontaneous posture", "Tư thế tự phát không gồng", "Vẻ tự nhiên khi không diễn", "Khác hoàn toàn với lúc tạo dáng trước ống kính"),
            ],
            "Một bức ảnh chụp bàn tay gồng hay gập không định danh tính cách cả đời — luôn đặt vào bối cảnh vận động lúc đó.",
        ),
        (
            "warner-03-permanent-vs-changing-head",
            "Chương 3 · Nền cấu trúc và tư thế biến đổi ở đầu",
            "Chapter X · Expression in the Head",
            "In the study of expression in the head, as in other parts of the body, we must look to the conditions of its development and its special trophic states, and also to its movements and the postures which result from those movements.",
            "conditions of its development and its special trophic states",
            "Kế thừa trực tiếp *Charles Bell (1844)*, Warner phân biệt rõ **hai tầng hoàn toàn khác nhau**: một bên là cấu trúc nền ít đổi của đầu và mặt, một bên là **những chuyển động cùng tư thế tạo ra theo thói quen sống**. Nhờ tách đôi như vậy, ta tránh được lỗi kinh điển của thời cổ: đổ lỗi cho hình dạng bẩm sinh thay vì nhìn vào trạng thái nghỉ ngơi và nếp sinh hoạt hiện tại.",
            [
                ("Development", "Đặc điểm cấu trúc nền", "Hình tĩnh (bậc thấp nhất)", "Yếu tố bẩm sinh, không dùng để chấm điểm giá trị"),
                ("Movements & postures", "Chuyển động & tư thế lặp lại", "Thần thái & Tập quán", "Chịu tác động trực tiếp của giấc ngủ và rèn luyện"),
                ("Trophic states", "Sắc thái nuôi dưỡng da–mô", "Khí sắc biến động", "Đổi rõ khi nghỉ tốt, vận động đều hay thiếu ngủ"),
            ],
            "Cũng giống câu trong Tuân Tử: cấu trúc bẩm sinh chỉ đứng sau thói quen và bản lĩnh rèn luyện hằng ngày.",
        ),
        (
            "warner-04-three-horizontal-zones",
            "Chương 4 · Chia ba tầng mặt ngang — gặp gỡ Tam Đình",
            "Chapter XI · Expression in the Human Face",
            "Three zones, or horizontal areas, — the upper, middle, and lower. To observe each zone in turn, hold the sheet of paper with one margin horizontal, leaving the forehead above the eyebrows uncovered, — this shows the upper zone; then view only that part of the face which is below the lower margin of the orbits, showing the mouth, the greater part of the cheeks, and the openings of the nose, — this is the lower zone.",
            "leaving the forehead above the eyebrows uncovered",
            "Một sự gặp gỡ lịch sử đáng kinh ngạc giữa Đông và Tây: năm 1885 tại London, bác sĩ Warner cũng khuyên **chia gương mặt thành ba vùng ngang — thượng, trung, hạ** và dùng tờ giấy che từng phần để nhìn kỹ biến đổi cơ ở **trán, vùng mắt, và vùng mũi–má–miệng**! Khác biệt cốt lõi là Warner dùng cách chia ba này để **tách từng nhóm cơ khi phân tích mệt mỏi hay lo âu**, tuyệt đối không dùng để chia giai đoạn giàu nghèo tiền vận – hậu vận.",
            [
                ("Upper zone", "Vùng trán trên chân mày", "Thượng đình", "Biểu lộ rõ phản xạ chú ý, nheo mắt khi chói đèn"),
                ("Middle zone", "Vùng quanh mắt & sống mũi", "Trung đình", "Thay đổi mạnh theo giấc ngủ và độ tập trung"),
                ("Lower zone", "Vùng má, cánh mũi & miệng", "Hạ đình", "Phản ánh rõ hơi thở, lực nhai và nụ cười giao tiếp"),
            ],
            "Kỹ thuật che từng vùng chỉ giúp tập quan sát tinh tế từng nhóm cơ — không dùng để đoán số phận theo độ dài trán hay cằm.",
        ),
        (
            "warner-05-eyeball-vs-surrounding-parts",
            "Chương 5 · Nhãn cầu, mí mắt và cung mày",
            "Chapter XII · Expression in the Eyes",
            "Most people, if questioned, would say that in the human face there is great expression in the eyes; that the eyes are very expressive features, and that the soul and mind shine out in the eyes. In conversational language, the term \"eye\" is used somewhat loosely; but it is necessary in this method of study to differentiate carefully between expression seen in the eyeball, and expression in the parts that surround the eyeball — the eyelids, the eyebrow, etc.",
            "differentiate carefully between expression seen in the eyeball",
            "Mọi sách cổ Á Đông đều nhấn mạnh ánh mắt có thần (*Thần lộ tại mục*). Warner bổ sung một điều chỉnh sắc bén từ giải phẫu học: **phần lớn cảm giác 'mắt biết nói' không phát ra từ bản thân nhãn cầu, mà từ mí mắt, khóe mắt, cung mày và nhịp chuyển hướng nhìn quanh nó**. Ánh đèn phản chiếu, mí sụp vì buồn ngủ hay lông mày thả lỏng đều đổi hoàn toàn ấn tượng về ánh mắt trong tích tắc.",
            [
                ("Eyeball", "Bản thân nhãn cầu", "Nhãn châu (tròng mắt)", "Tự thân ít biến đổi cơ ngoài hướng nhìn và ánh phản chiếu"),
                ("Eyelids & eyebrow", "Mí mắt và cung mày", "Khung mắt & Mày", "Nơi tạo cảm nhận tươi tỉnh, suy tư hay mỏi mệt"),
                ("Conversational language", "Cách nói ước lệ đời thường", "Ẩn dụ văn hóa 'Thần mắt'", "Giúp hiểu thơ văn cổ mà không nhầm sang siêu nhiên"),
            ],
            "Trước khi nghĩ một ai đó đang lạnh lùng hay thiếu thiện cảm, hãy nhớ mỏi mắt màn hình cũng làm mí sụp nhẹ.",
        ),
        (
            "warner-06-analyzing-fatigue",
            "Chương 6 · Quan sát dấu hiệu mệt mỏi một cách khoa học",
            "Chapter XV · Analysis of Expression",
            "Looking at a certain man we recognize that he is fatigued. How can we analyze the expression of fatigue? Being sure upon general knowledge that the man is fatigued, we seek to analyze the expression of fatigue. The first process is observation. We may commence by trying to localize the signs of fatigue in certain parts; look at the head, face, trunk, limbs, their postures and movements; also look to the trophic signs, the form and fullness of the face.",
            "We may commence by trying to localize the signs of fatigue",
            "Kết thúc ấn phẩm bằng bài thực hành thiết thực nhất cho đời sống hiện đại: **nhận ra mệt mỏi bằng quan sát tuần tự thay vì suy đoán**. Warner nhắc ta rà từ đầu, nét mặt, thân mình đến tay chân — cả tư thế lẫn sắc thái da — trước khi đưa ra bất kỳ kết luận nào. Khi soi vào chính mình cuối ngày, đó chính là cách dùng *Nhân Tướng Học* lành mạnh nhất: **biết lúc nào nên nghỉ ngơi, uống nước và thả lỏng vai**.",
            [
                ("Fatigue", "Trạng thái mỏi cơ & tinh thần", "Khí hư tạm thời · Mỏi mệt", "Giảm rõ sau một giấc ngủ đủ và thở chậm đều"),
                ("Localize the signs", "Xác định đúng vùng biểu hiện", "Tứ chi · Đầu diện · Khí sắc", "Quan sát có hệ thống thay vì cảm giác mơ hồ"),
                ("Observation first", "Quan sát trước, diễn giải sau", "Dĩ mục chính nhĩ (Nhân Vật Chí)", "Tránh vội dán nhãn tính cách lên dấu hiệu thiếu ngủ"),
            ],
            "Dấu hiệu mệt mỏi trên gương mặt không thay thế thăm khám bác sĩ — nếu kéo dài bất thường, hãy chủ động kiểm tra sức khỏe.",
        ),
    ]

    for slug, _, _, _, fragment, _, _, _ in chapters:
        assert fragment.lower() in raw_flat.lower(), f"Không tìm thấy đoạn gốc trong Warner 1885 ở {slug}: {fragment}"

    md_parts = [
        "**Tác giả:** Francis Warner, M.D. (1847–1926), bác sĩ lâm sàng người Anh",
        "",
        f"**Nguồn gốc phạm vi công cộng:** *Physical Expression: Its Modes and Principles* (London, 1885) — {SRC_URL}",
        "",
        "**Nguyên tắc biên tập:** Tuyển chọn 6 đoạn cốt lõi song ngữ Anh–Việt đối chiếu cổ học Á Đông (ba tầng mặt ngang *Tam Đình*, mí mắt–cung mày và nhận diện mệt mỏi). Hoàn tất kệ sách cân xứng **16/16** (**8 Á Đông + 8 Phương Tây** trước 1912) theo thứ bậc **Hình < Khí < Thần < Tâm**.",
        "",
    ]
    monographs = []

    for slug, title_vi, title_en, quote_en, _, guide_vi, lex_rows, crit_vi in chapters:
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
        assert quote_en.endswith("."), f"Câu trích chưa kết thúc bằng dấu chấm ở {slug}"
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
            "epistemic_stop_boundary_vi": f"{STOP_BOUNDARY} {crit_vi}",
            "author_context": AUTHOR_CTX,
        })

    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    content_md = "\n".join(md_parts).strip() + "\n"
    for bad in FORBIDDEN_IN_PROSE:
        assert bad.lower() not in content_md.lower(), f"Từ cấm trong content.md: {bad!r}"
    (BOOK_DIR / "content.md").write_text(content_md, encoding="utf-8")

    title_vi = "Francis Warner (1885) · Tư Thế & Ba Tầng Mặt"
    subtitle = "Tuyển dịch 6 chương cốt lõi · London, 1885"
    author = "Francis Warner, M.D. (1847–1926 · Song ngữ Anh–Việt)"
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
            "Tuyển chọn 6 đoạn quan sát tư thế, ba tầng mặt ngang và ánh nhìn từ ấn bản gốc 1885 "
            "(phạm vi công cộng); loại bỏ toàn bộ thuật ngữ phân loại lỗi thời thế kỷ XIX."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "Physical Expression: Its Modes and Principles (London, 1885)",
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
            "https://archive.org/download/physicalexpressi00warnrich/physicalexpressi00warnrich_djvu.txt",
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

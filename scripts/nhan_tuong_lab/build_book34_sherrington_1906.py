#!/usr/bin/env python3
"""Biên soạn ấn phẩm khoa học thực nghiệm thứ 34 thuộc phạm vi công cộng (1906):
Sir Charles Scott Sherrington (1857–1952, giải Nobel Sinh lý 1932) —
*The Integrative Action of the Nervous System* (Yale University Press, 1906 · NOT_IN_COPYRIGHT).

- Hoàn tất cặp ấn phẩm thứ 17 (**17 Á Đông + 17 Phương Tây = 34**), đối chiếu trực tiếp
  với *Hoài Nam Tử · Tinh Thần Huấn* (#33) về liên kết cảm xúc–cơ bắp, phản xạ tư thế
  dịu nhẹ dễ bị ngắt quãng, thế cân bằng động, phối hợp hài hòa và quãng nghỉ hồi phục.
- Đọc trực tiếp nguyên bản từ `/tmp/sherrington_1906.txt` (`archive.org/details/integrativeacti03shergoog`, HTTP 200).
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

BOOK_ID = "nhan-tuong-sherrington-1906-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-sherrington-1906-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/sherrington_1906.txt")
SRC_URL = "https://archive.org/details/integrativeacti03shergoog"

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
    "slave",
    "harem",
)

STOP_BOUNDARY = (
    "Khóa thứ bậc Hình < Khí < Thần < Tâm (Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành). "
    "Tư liệu thần kinh học thực nghiệm lịch sử phạm vi công cộng (Charles S. Sherrington, 1906, Internet Archive). "
    "Chỉ dùng để hiểu mối liên hệ giữa phản xạ tư thế, cân bằng động, biểu hiện cơ–nội tạng và quãng nghỉ hồi phục — "
    "không thay thế chẩn đoán y khoa, không dùng để dán nhãn tính cách cố định từ một khoảnh khắc."
)

AUTHOR_CTX = {
    "era_vi": "Đầu thế kỷ XX (Yale / Liverpool, 1906 · NOT_IN_COPYRIGHT · Internet Archive)",
    "authors_vi": "Charles Scott Sherrington (1857–1952) — nhà sinh lý học thần kinh (Nobel 1932)",
    "foundational_axioms_vi": "Hệ thần kinh tích hợp phản xạ thành tư thế cân bằng động; cảm xúc gắn liền cử động cơ và mọi phản ứng đều cần quãng nghỉ hồi phục.",
    "polemical_target_vi": "Cách xem dáng điệu hay nét mặt như dấu ấn tĩnh tách khỏi phản xạ nhất thời và nhịp nghỉ sinh lý.",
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
            "sherrington-01-emotion-moves",
            "Chương 1 · Cảm xúc luôn gắn liền cử động cơ",
            "Lecture VII · Emotional Expression",
            'There is a strong bond between emotion and muscular action. Emotion "moves" us, hence the word itself.',
            'There is a strong bond between emotion and muscular action. Emotion " moves " us, hence the word itself.',
            "Sherrington giải thích ngay từ gốc chữ: **cảm xúc và cử động cơ bắp gắn chặt nhau** đến mức chính từ *emotion* cũng hàm nghĩa chuyển động. Điều ta thấy trên nét mặt hay vai gáy là tiếng vọng của dòng cảm xúc đang diễn ra.",
            [
                ("emotion", "felt state", "Tình thái", "Trạng thái cảm nhận bên trong luôn đổi theo bối cảnh"),
                ("muscular action", "body motion", "Hình tĩnh", "Động tác cơ bắp phản chiếu tức thời nội tâm"),
                ("bond", "tight link", "Khí sắc như vận", "Sự kết nối chặt chẽ giữa tâm trí và cơ thể"),
            ],
            "Vì cử động đi liền cảm xúc tức thời, không suy diễn tính cách trọn đời chỉ từ một nét nhăn hay cái nhíu mày.",
        ),
        (
            "sherrington-02-visceral-expression",
            "Chương 2 · Phản ứng bên trong góp phần tạo thần sắc",
            "Lecture VII · Corporeal Expression",
            "Visceral disturbance is evidently a part of the corporeal expression of emotion.",
            "Visceral disturbance is evidently a part of the corporeal expression of emotion.",
            "Cơ thể biểu lộ cảm xúc không chỉ qua khuôn mặt mà cả **nhịp tim, hơi thở và cảm giác bụng ngực**. Đối chiếu *Hoài Nam Tử* (#33): *khí chuyên ngũ tạng* — chăm sóc nhịp thở và tiêu hóa ổn định giúp thần sắc thư thái hơn.",
            [
                ("visceral", "inner organs", "Nội tạng", "Cảm giác hồi hộp, nóng lạnh từ tim mạch và hơi thở"),
                ("corporeal", "bodily form", "Thần cốt", "Toàn bộ phản hồi thân thể khi xúc động"),
                ("disturbance", "shift", "Thời thái", "Dao động nhất thời dễ dịu lại khi nghỉ ngơi"),
            ],
            "Sắc mặt nhợt nhạt sau bữa ăn muộn hay lúc hồi hộp là phản ứng sinh lý bình thường, không phải dấu hiệu vận hạn.",
        ),
        (
            "sherrington-03-tonic-posture",
            "Chương 3 · Tư thế đứng ngồi dễ bị ngắt khi căng",
            "Lecture IX · Tonic Reflexes of Attitude",
            "The tonic reflexes of attitude are of habitually low intensity, easily interfered with and temporarily suppressed by intercurrent reflexes, these latter having higher intensity.",
            "The tonic reflexes of attitude are of habitually low intensity, easily interfered with and temporarily suppressed by intercurrent reflexes, these latter having higher intensity.",
            "Tư thế đĩnh đạc thường ngày thực ra được giữ bởi **phản xạ cường độ dịu nhẹ** nên rất dễ bị gián đoạn tạm thời khi gặp tiếng động, lo âu hay quá tải thông tin — đúng lời nhắc *tai mắt sao chịu quá tải mãi không nghỉ* (#33).",
            [
                ("tonic reflexes", "gentle hold", "Hằng thái", "Sức căng nền êm ái giúp giữ lưng vai ngay ngắn"),
                ("low intensity", "soft effort", "Cương nhu", "Sự vững vàng thoải mái thay vì gồng cứng"),
                ("suppressed", "interrupted", "Hao thần", "Sự xao nhãng tạm làm gãy tư thế tự nhiên"),
            ],
            "Thả lỏng vai và hít sâu vài nhịp giúp phản xạ tư thế êm ái quay lại nhanh chóng.",
        ),
        (
            "sherrington-04-relative-equilibrium",
            "Chương 4 · Cân bằng cơ thể luôn là cân bằng động",
            "Lecture IV · Relative Equilibrium",
            "Thus each reflex breaks in upon a condition of relative equilibrium, which latter is itself reflex.",
            "Thus each reflex breaks in upon a condition of relative equilibrium, which latter is itself reflex.",
            "Không tồn tại tư thế hay nét mặt bất động tuyệt đối: **mỗi phản ứng đều diễn ra trên một thế cân bằng tương đối**, tự điều chỉnh liên tục theo từng khoảnh khắc (*Động tĩnh* giao hòa).",
            [
                ("equilibrium", "dynamic poise", "Dung quý chỉnh", "Sự cân bằng sống động thay vì tượng đá bất biến"),
                ("reflex", "quick response", "Phản xạ", "Đáp ứng nhanh của hệ thần kinh với môi trường"),
                ("relative", "shifting", "Biến hóa", "Luôn tùy thuộc thời điểm và sức khỏe hiện tại"),
            ],
            "Đừng cố ép bản thân giữ mãi một nét cười cứng; vẻ tự nhiên linh hoạt luôn dễ chịu hơn.",
        ),
        (
            "sherrington-05-allied-harmony",
            "Chương 5 · Các phản xạ hài hòa luôn hỗ trợ nhau",
            "Lecture IV · Allied Reflexes",
            "Allied reflexes act harmoniously, are capable of simultaneous combination, and in many cases reinforce one another's action on the final common path.",
            "Allied reflexes act harmoniously, are capable of simultaneous combination, and in many cases reinforce one another's action on the final common path.",
            "Khi mắt, tai, hơi thở và cử chỉ cùng hướng về một mục đích chung, chúng **phối hợp hài hòa và tăng cường lẫn nhau**. Đọc tổng thể *Thần–Khí–Hình* luôn sáng suốt hơn soi rời một nét mặt lẻ loi.",
            [
                ("harmoniously", "in concert", "Thần khí", "Sự đồng bộ êm ái giữa ánh mắt, giọng nói và tay chân"),
                ("combination", "whole picture", "Tổng thể", "Nhìn trọn vẹn cả ngữ cảnh thay vì tách mảnh"),
                ("reinforce", "strengthen", "Tương trợ", "Giấc ngủ tốt và hơi thở sâu cùng nâng đỡ phong thái"),
            ],
            "Một cuộc trò chuyện tự nhiên luôn có sự đồng nhịp giữa ánh nhìn dịu, nhịp thở đều và lời nói rõ ràng.",
        ),
        (
            "sherrington-06-refractory-rest",
            "Chương 6 · Nhịp tim và thần kinh cần nghỉ",
            "Lecture II · Refractory Phase",
            "By refractory period was originally meant by Marey the time during which the heart was inexcitable to a stimulus however intense.",
            "By refractory period was originally meant by Marey the time during which the heart was inexcitable to a stimulus however intense.",
            "Lời khép đắt giá nối thẳng *Hoài Nam Tử* (#33) *hình lao bất hưu tắc quỵ*: ngay cả trái tim khỏe nhất cũng có **giai đoạn trơ ngắn để tự nạp lại sức** giữa mỗi nhịp đập. Nghỉ ngơi là quy luật gốc của sinh học, không phải sự lười biếng.",
            [
                ("refractory", "rest window", "Quãng nghỉ", "Khoảng lặng ngắn giúp mô cơ và thần kinh hồi phục"),
                ("inexcitable", "paused", "Tĩnh định", "Không phản ứng quá mức ngay khi vừa làm xong việc"),
                ("stimulus", "incoming cue", "Tác động", "Áp lực âm thanh, ánh sáng và thông tin bên ngoài"),
            ],
            "Thực hành 7 ngày: sau mỗi giờ làm việc tập trung, đứng dậy nghỉ 5 phút không cầm điện thoại để giữ mắt sáng và vai nhẹ.",
        ),
    ]

    for slug, _, _, _, needle, _, _, _ in chapters:
        assert needle.lower() in norm_src.lower(), f"Trích dẫn KHÔNG khớp nguyên văn IA ở {slug}: {needle}"

    md_parts = [
        "**Tác giả:** *Sir Charles Scott Sherrington* (1857–1952 · Nobel Sinh lý 1932)",
        "",
        f"**Nguồn công cộng:** {SRC_URL} (Yale University Press, 1906 · NOT_IN_COPYRIGHT) · Cặp đối chiếu thứ 17",
        "",
    ]
    monographs = []

    for slug, title_vi, title_en, quote_en, _needle, guide_vi, lex_rows, crit_vi in chapters:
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

    title_vi = "Charles Sherrington (1906) · Thần Kinh Tích Hợp"
    subtitle = "Bản dịch chọn lọc 6 đoạn về cảm xúc, tư thế cân bằng động & quãng nghỉ"
    author = "Charles Scott Sherrington (Nobel 1932 · Song ngữ Anh–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi từ The Integrative Action of the Nervous System (Charles S. Sherrington, 1906) "
            "về cảm xúc gắn cử động cơ, phản ứng nội tạng, phản xạ tư thế, cân bằng động, phối hợp hài hòa và giai đoạn nghỉ."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "The Integrative Action of the Nervous System (Yale, 1906)",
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

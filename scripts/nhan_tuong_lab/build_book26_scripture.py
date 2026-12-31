#!/usr/bin/env python3
"""Biên soạn ấn phẩm khoa học thực nghiệm thứ 26 thuộc phạm vi công cộng (1902):
Edward Wheeler Scripture (1864–1945) — *The Elements of Experimental Phonetics*
(New York & London, 1902 · Yale Bicentennial Publications).

- Hoàn tất cột mốc **26/26** (**13 Á Đông + 13 Phương Tây** trước năm 1912),
  đối chiếu trực tiếp với *Luận Ngữ · Thái Bá Đệ Bát* (ấn phẩm #25) về hơi thở bụng–ngực,
  thanh âm cảm xúc, âm sắc, giai điệu giọng nói, nhịp nghỉ và dấu vết mệt mỏi.
- Đọc trực tiếp nguyên bản từ `/tmp/scripture_1902.txt` (`archive.org/details/elementsofexperi00scriuoft`,
  xuất bản tháng 7/1902, NOT_IN_COPYRIGHT trước năm 1912).
- Giữ vững thứ bậc Hình < Khí < Thần < Tâm; không suy diễn đạo đức hay chẩn đoán y khoa từ giọng nói.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-scripture-1902-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-scripture-1902-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/scripture_1902.txt")
SRC_URL = "https://archive.org/details/elementsofexperi00scriuoft"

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
    "Tư liệu ngữ âm học thực nghiệm lịch sử phạm vi công cộng (Edward W. Scripture, 1902, Internet Archive). "
    "Chỉ dùng để hiểu cơ chế hơi thở, âm sắc, cao độ, nhịp nghỉ và sự mệt mỏi trong giọng nói — "
    "không thay thế chẩn đoán tai–mũi–họng hay tâm lý lâm sàng, không kết tội cảm xúc từ một đoạn thu ngắn."
)

AUTHOR_CTX = {
    "era_vi": "Đầu thế kỷ XX (New York · Yale, 1902 · Internet Archive)",
    "authors_vi": "Edward Wheeler Scripture (1864–1945) — nhà thực nghiệm ngữ âm & tâm lý học",
    "foundational_axioms_vi": "Giọng nói là chuyển động phối hợp giữa hơi thở bụng–ngực, dây thanh, cộng hưởng và trạng thái thần kinh — mọi biến thiên đều đo được bằng thực nghiệm.",
    "polemical_target_vi": "Thói nghe giọng vội vàng rồi suy diễn tính cách cố định mà bỏ qua nhịp thở, âm vang và sự mệt mỏi tạm thời.",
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
            "scripture-01-two-types-breathing",
            "Chương 1 · Hai kiểu hô hấp bụng và ngực",
            "Part III · Respiratory Types",
            "According to the preponderance of the diaphragm movement or the rib movement two types of breathing are distinguished, the abdominal and the costal.",
            "two types of breathing are distinguished, the abdominal and the costal",
            "Scripture phân tách rõ **kiểu thở bụng (ưu tiên cơ hoành)** và **kiểu thở ngực (ưu tiên xương sườn)** trong thực nghiệm nói và hát. Khi vai thả lỏng và hơi thở xuống bụng sâu hơn, luồng hơi ổn định giúp giọng phát ra tròn rõ — đây đúng là nền sinh lý cho bài tập nhịp thở 4–4–6 và lời dạy *xuất từ khí* trong *Luận Ngữ* (#25).",
            [
                ("diaphragm movement", "deep breath support", "Đan điền", "Nhịp cơ hoành đều giúp hơi dài và đỡ hụt cuối câu"),
                ("abdominal", "low calm breath", "Thở bụng êm", "Tư thế thư giãn tạo nền cộng hưởng ấm áp"),
                ("costal", "rib-raised breath", "Thở ngực nông", "Thường tăng nhanh khi hồi hộp hay nói vội"),
            ],
            "Kiểu thở có thể thay đổi theo tư thế ngồi, quần áo bó sát hoặc lúc hồi hộp; không bao giờ đánh đồng nhịp thở gấp nhất thời với tính cách nóng nảy.",
        ),
        (
            "scripture-02-organic-vs-speech",
            "Chương 2 · Thanh âm cảm xúc và lời nói có chủ đích",
            "Part III · Origin of Vocal Movements",
            "the movements connected with organic life, such as breathing, coughing, crying from pain, laughing, and various forms of intonation connected directly with the emotions ; the latter originate the specific movements required in speech.",
            "various forms of intonation connected directly with the emotions",
            "Tác giả phân biệt hai lớp vận động thanh quản: **lớp sinh học gắn trực tiếp cảm xúc** (nhịp thở, tiếng cười, tiếng khóc, ngữ điệu tự phát) và **lớp phát âm có chủ đích của ngôn ngữ**. Đặt cạnh *Băng Giám ch.6* và *Luận Ngữ · Thái Bá* (#25), cách phân lớp này giúp người nghe tách bạch cảm xúc tức thời khỏi nội dung lời nói.",
            [
                ("organic life", "vital reflex", "Thanh khí", "Hơi thở và ngữ điệu tự phát phản ánh thể trạng ngay lúc đó"),
                ("intonation", "melodic contour", "Âm điệu", "Đường lên xuống giọng nói dễ lộ lúc căng thẳng hay hào hứng"),
                ("speech", "deliberate articulation", "Ngôn từ", "Nội dung chọn lựa có ý thức cần nghe cùng hành động thực tế"),
            ],
            "Một tiếng ho khan hay giọng hơi khàn chỉ là tín hiệu thể chất tạm thời, không mang bất kỳ ý nghĩa đạo đức hay số mệnh nào.",
        ),
        (
            "scripture-03-timbre-complexity",
            "Chương 3 · Âm sắc giọng nói là tổ hợp tinh vi",
            "Part I · Voice Quality & Timbre",
            "Tones from the voice differ not only in timbre but also in other ways ; the puffs have very complicated forms.",
            "Tones from the voice differ not only in timbre but also in other ways",
            "Tiếp nối *Helmholtz (1895)* (#18), Scripture chứng minh bằng bản ghi thực nghiệm rằng **giọng người không thể rút gọn thành một con số cao hay trầm đơn lẻ**. Mỗi luồng hơi bật qua dây thanh mang hình thái cộng hưởng phức tạp — lý giải vì sao đôi tai người có thể nhận ra độ ấm, độ trong và sự mệt mỏi của người thân.",
            [
                ("timbre", "resonance color", "Âm sắc", "Màu sắc ấm hay sáng riêng biệt do khoang miệng và họng cộng hưởng"),
                ("puffs", "airflow pulses", "Luồng khí", "Chuỗi xung hơi đều đặn tạo âm vang tròn rõ"),
                ("complicated forms", "multi-layer wave", "Hòa thanh", "Cần nghe tổng hòa nhiều yếu tố thay vì một thước đo đơn"),
            ],
            "Thiết bị ghi âm điện thoại, tiếng ồn phòng và khoảng cách micro đều làm méo âm sắc rất mạnh — luôn xét điều kiện ghi trước khi nhận xét.",
        ),
        (
            "scripture-04-melody-expression",
            "Chương 4 · Giai điệu giọng trầm đều và cảm xúc",
            "Chapter XXXII · Melody of Speech",
            "The curves in Plates XII and XIII indicate a very low and even melody of speech that is varied at times for emotional expression.",
            "a very low and even melody of speech that is varied at times for emotional expression",
            "Bằng đồ thị đường cong cao độ thực tế, Scripture ghi nhận **lời nói điềm tĩnh thường giữ một giai điệu trầm và đều đặn**, chỉ nhấn biến ở vài khoảnh khắc cảm xúc thật. Đối chiếu sang *Luận Ngữ* (#25), đó chính là dáng vẻ của *xuất từ khí, tư viễn bỉ bội* — rõ ràng, êm ái và không gào gắt.",
            [
                ("low and even melody", "steady contour", "Trầm ổn", "Giọng điềm đạm dễ nghe và tạo cảm giác tin cậy"),
                ("emotional expression", "natural variation", "Tình thái", "Biến điệu tự nhiên giúp câu nói ấm áp chứ không đều đều cứng nhắc"),
                ("curves", "pitch contour", "Đường giọng", "Đo lường biến thiên theo thời gian thay vì một nốt đứng yên"),
            ],
            "Người có giọng cao bẩm sinh vẫn truyền đạt rất điềm tĩnh nếu nhịp nói thong thả và biết ngắt nghỉ hợp lý.",
        ),
        (
            "scripture-05-pause-rhythm",
            "Chương 5 · Nhịp nghỉ là một phần của lời nói",
            "Chapter XXXIII · Rhythm of Sound and Pause",
            "The result is a ' rhythm of sound and pause, ' or, more briefly, a ' pause rhythm. '",
            "a ' rhythm of sound and pause, ' or, more briefly, a ' pause rhythm. '",
            "Một góc nhìn tinh tế hiếm thấy trong sách cổ: **giữa các âm tiết, khoảng lặng cũng tạo nên nhịp điệu lắng nghe trọn vẹn**. Khi nói quá liền mạch không nghỉ, hơi ngắn dần và người nghe dễ mệt; giữ một nhịp dừng tự nhiên giúp cả người nói lẫn người nghe cùng thoải mái — đúng tinh thần *thành ư nhạc* (#25).",
            [
                ("sound and pause", "speech alternation", "Thanh tịnh", "Sự xen kẽ hài hòa giữa âm thanh và khoảng lắng"),
                ("pause rhythm", "breathing cadence", "Nhịp nghỉ", "Ngắt hơi đúng chỗ giúp câu nói sáng rõ và sâu hơn"),
                ("silence", "active space", "Dư âm", "Khoảng lặng êm giúp ý nghĩa lắng lại trong tâm trí người nghe"),
            ],
            "Khoảng dừng chậm khi trò chuyện thường là lúc người nói đang suy nghĩ cẩn thận, không nên vội coi là ấp úng hay thiếu tự tin.",
        ),
        (
            "scripture-06-fatigue-timing",
            "Chương 6 · Mệt mỏi làm trễ nhịp phát âm",
            "Part IV · Rhythm & Fatigue",
            "Anticipations are more frequent with the young ; postponements occur mainly with the old and because of fatigue, rarely in energetic speaking.",
            "postponements occur mainly with the old and because of fatigue, rarely in energetic speaking",
            "Thử nghiệm về thời điểm phát âm cho thấy **sự trễ nhịp xuất hiện rõ rệt khi cơ thể mệt mỏi** chứ không chỉ phản ánh năng lực hay thái độ. Khép lại cặp đôi thứ **13 (26/26 ấn phẩm: 13 Đông · 13 Tây)**, cả *Luận Ngữ* lẫn *Scripture (1902)* đều chỉ về một quy tắc vàng: **chăm giấc ngủ, nhịp thở và khoảng nghỉ trước khi nghe hay nói điều quan trọng.**",
            [
                ("fatigue", "temporary weariness", "Lao quyện", "Thiếu ngủ hay nói liên tục kéo dài làm nhịp giọng chậm lại"),
                ("postponements", "delayed onset", "Trễ nhịp", "Phản xạ cơ thể tự nhiên khi năng lượng giảm xuống"),
                ("energetic speaking", "rested clarity", "Tinh thần", "Giọng sáng rõ bắt nguồn từ cơ thể được nghỉ ngơi đủ"),
            ],
            "Thực hành 7 ngày: uống đủ nước ấm, dừng thở chậm 3 nhịp giữa buổi làm việc chiều và hạn chế kết luận khi mình hoặc người nghe đang mệt.",
        ),
    ]

    for slug, _, _, quote_en, anchor, _, _, _ in chapters:
        assert anchor in norm_src, f"Anchor KHÔNG khớp nguyên văn Scripture 1902 ở {slug}: {anchor!r}"
        assert quote_en in norm_src, f"Trích dẫn KHÔNG khớp nguyên văn Scripture 1902 ở {slug}: {quote_en!r}"

    md_parts = [
        "**Tác giả:** *Edward Wheeler Scripture (1864–1945)* · New York & London, 1902",
        "",
        f"**Nguồn công cộng:** {SRC_URL} (Yale Bicentennial · xuất bản 1902) · Đối chiếu *Luận Ngữ · Thái Bá Đệ Bát* (#25)",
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

    title_vi = "Edward Scripture (1902) · Ngữ Âm Thực Nghiệm"
    subtitle = "Bản dịch chọn lọc 6 đoạn về hơi thở, âm sắc, giai điệu giọng, nhịp nghỉ & mệt mỏi"
    author = "Edward Wheeler Scripture (1864–1945 · Song ngữ Anh–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi từ The Elements of Experimental Phonetics (Edward W. Scripture, 1902) "
            "về hai kiểu thở bụng–ngực, ngữ điệu cảm xúc, âm sắc, giai điệu lời nói, nhịp nghỉ và tác động của mệt mỏi."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "The Elements of Experimental Phonetics (1902)",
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

#!/usr/bin/env python3
"""Biên soạn ấn phẩm khoa học thực nghiệm thứ 18 thuộc phạm vi công cộng (1895):
Hermann von Helmholtz (1821–1894), bản dịch tiếng Anh Alexander J. Ellis —
*On the Sensations of Tone as a Physiological Basis for the Theory of Music* (London, 3rd ed., 1895).

- Hoàn tất kệ sách cân xứng **18/18** (**9 Á Đông + 9 Phương Tây** trước năm 1912),
  bổ sung đối trọng khoa học âm học phương Tây cho **Kênh (d) Thanh Âm & Dưỡng Tâm**
  song hành với *Lễ Ký · Nhạc Ký* (ấn phẩm #17) và *Băng Giám ch.6*.
- Đọc và đối soát trực tiếp từ 2 bản quét công cộng trên Internet Archive:
  `onsensationston00elligoog` (chính) và `onsensationston02helmgoog` (đối chiếu OCR),
  cả hai đều có `possible-copyright-status: NOT_IN_COPYRIGHT`, không hạn chế truy cập.
- Tuyệt đối không dùng trích đoạn chứa thuật ngữ phân loại cũ thế kỷ XIX, không suy đoán
  tính cách hay vận mệnh từ cao độ/âm vực bẩm sinh.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-helmholtz-1895-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-helmholtz-1895-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/helmholtz_1895.txt")
SRC_URL = "https://archive.org/details/onsensationston00elligoog"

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
    "Tư liệu âm học – sinh lý thính giác lịch sử phạm vi công cộng (Hermann von Helmholtz, bản dịch Ellis 1895, Internet Archive). "
    "Chỉ dùng để hiểu nguyên lý hơi thở, cộng hưởng khoang miệng và nguyên nhân sinh lý của khàn giọng — "
    "không thay thế chẩn đoán tai mũi họng, không phán định mệnh và không lưu bản ghi âm cá nhân."
)

AUTHOR_CTX = {
    "era_vi": "Thế kỷ XIX (ấn bản tiếng Anh lần 3, London 1895 · Internet Archive)",
    "authors_vi": "Hermann von Helmholtz (1821–1894), dịch & chú giải: Alexander J. Ellis (1814–1890)",
    "foundational_axioms_vi": "Âm sắc, độ vang và độ êm của giọng nói đều bắt nguồn từ quy luật dao động điều hòa, cộng hưởng khoang miệng và trạng thái sinh lý thanh quản — hoàn toàn quan sát và rèn luyện được.",
    "polemical_target_vi": "Cách gán nhãn thần bí hoặc phán định mệnh từ giọng trầm, giọng cao hay một hôm khàn tiếng, bỏ qua nguyên nhân cơ học – sức khỏe tạm thời.",
}


def _lex_table(rows: list[tuple[str, str, str, str]]) -> str:
    out = [
        "**Từ điển 4 cột**",
        "",
        "| Thuật ngữ gốc | Bình giải gốc | Hán Việt / Đối chiếu | Giải nghĩa hiện đại |",
        "| --- | --- | --- | --- |",
    ]
    for a, b, c, d in rows:
        out.append(f"| {a} | {b} | {c} | {d} |")
    return "\n".join(out)


def _norm_ws(txt: str) -> str:
    t = re.sub(r"-\s*\n\s*", "", txt)
    return re.sub(r"\s+", " ", t).lower()


def main() -> int:
    raw = SRC_TXT.read_text(encoding="utf-8", errors="replace")
    norm_src = _norm_ws(raw)

    chapters = [
        (
            "helmholtz-01-tone-vs-noise",
            "Chương 1 · Thanh trong và tạp âm hỗn loạn",
            "Part I · Musical Tone and Noise",
            "A musical tone strikes the ear as a perfectly undisturbed, uniform sound which remains unaltered as long as it exists, and it presents no alternation of various kinds of constituents.",
            "perfectly undisturbed, uniform sound",
            "Helmholtz mở đầu bằng ranh giới vật lý rất rõ: **âm thanh trong sáng** (giống giọng nói vững hơi) đến tai như một dòng đều đặn, không bị vỡ nhịp; còn **tạp âm** là dao động rối loạn, không chu kỳ. Khi soi chiếu với *Nhạc Ký* (ấn phẩm #17) và *Băng Giám ch.6*, độ “trong” của Thanh chính là tính đều đặn ổn định của luồng hơi — thứ hoàn toàn rèn được.",
            [
                ("musical tone", "periodic motion", "Thanh trọc · 清濁", "Trong hay đục của âm thanh theo chu kỳ dao động"),
                ("noise", "non-periodic", "Tạp âm", "Âm thô ráp, đứt quãng do dao động thiếu ổn định"),
                ("uniform sound", "undisturbed", "Âm lực đều", "Độ vang liên tục, không rung giật hay hụt hơi"),
            ],
            "Giọng nói đều hay run lúc thuyết trình phụ thuộc trực tiếp vào nhịp thở và sự thư giãn cơ cổ, không liên quan vận số.",
        ),
        (
            "helmholtz-02-pitch-frequency",
            "Chương 2 · Độ cao giọng chỉ là nhịp dao động",
            "Part I · Pitch and Vibration Rate",
            "The pitch of a tone depends only on the number of puffs or swings, and not on their form, force, or method of production.",
            "number of puffs or swings, and not on their form, force",
            "Một khẳng định giải tỏa định kiến rất sâu sắc: **trầm hay bổng chỉ là số lần dây thanh rung trong mỗi giây**, độc lập với sức mạnh hay vẻ đẹp của âm sắc. Vì thế giọng trầm tự nhiên không sang hơn giọng cao, và giọng cao không kém vững hơn giọng trầm — chất lượng thật nằm ở sự rõ chữ và hơi thở liền mạch.",
            [
                ("pitch", "rate of vibration", "Cao độ", "Mức trầm–bổng do tần số rung dây thanh quyết định"),
                ("force", "amplitude", "Cường độ (Thanh)", "Độ mạnh nhẹ của âm thanh theo biên độ dao động"),
                ("quality", "timbre", "Âm sắc (Âm)", "Sắc thái ấm, sáng hay khô tạo nên nét riêng của giọng"),
            ],
            "Đừng so sánh cao độ bẩm sinh với người khác; hai người khác âm vực vẫn có thể truyền đạt rõ ràng, ấm áp như nhau.",
        ),
        (
            "helmholtz-03-mouth-resonance",
            "Chương 3 · Khoang miệng tạo nên âm sắc và độ tròn chữ",
            "Part I · Vowel Cavity Resonance",
            "All those partial tones are reinforced which coincide with a proper tone of the cavity of the mouth, or have a pitch sufficiently near to that of such a tone, while the other partial tones will be more or less damped.",
            "partial tones are reinforced which coincide with a proper tone",
            "Khoang miệng, vòm họng và môi đóng vai trò như một **hộp cộng hưởng tự nhiên**: mở hàm thoải mái và phát âm rõ nguyên âm sẽ khuếch đại đúng các hài âm ấm áp, đồng thời giảm bớt phần âm chói gắt. Ngược lại, nghiến hàm hay khép họng khi căng thẳng sẽ làm âm bị bí và mệt cổ.",
            [
                ("cavity of the mouth", "resonator", "Khoang cộng hưởng", "Không gian vòm miệng–hầu tạo độ vang tự nhiên"),
                ("partial tones", "harmonics", "Hài âm", "Các lớp âm phụ tạo độ dày và ấm của giọng người"),
                ("damped", "weakened", "Triệt tiêu âm", "Âm bị nghẹt hoặc tối khi hàm và cổ họng gồng cứng"),
            ],
            "Thử nghiệm đơn giản: thả lỏng hàm dưới và giữ khoảng trống nhẹ trong khoang miệng khi đọc to một đoạn ngắn — giọng ấm hơn ngay mà không cần gồng.",
        ),
        (
            "helmholtz-04-prime-breath",
            "Chương 4 · Cộng hưởng hơi nền giữ giọng vang mà không tốn sức",
            "Part I · Reinforcement of the Prime",
            "And as it is especially the vibrations of the prime, which by their reaction on the vocal chords retain these in regular vibratory motion, the voice speaks much more powerfully, when the prime itself receives such a reinforcement.",
            "vibrations of the prime",
            "Phát hiện thực nghiệm kỳ diệu của Helmholtz: khi **âm nền** được nâng đỡ bằng hơi thở đều và cộng hưởng tự nhiên, chính sóng âm ấy phản hồi giúp dây thanh rung ổn định hơn — **giọng tự vang mà cổ họng không cần ép**. Đây chính là lời giải thích vật lý cho khái niệm cổ truyền *“khí vững thì thanh trong, dư âm thu gọn”*.",
            [
                ("prime tone", "fundamental", "Âm nền", "Sóng âm gốc nâng đỡ toàn bộ cấu trúc tiếng nói"),
                ("vocal chords", "vibrating folds", "Dây thanh", "Cặp nếp thanh âm rung khi luồng hơi đi qua"),
                ("regular motion", "steady breath", "Hơi đều vững", "Trạng thái rung ổn định khi hơi thở thông suốt"),
            ],
            "Hét to bằng cổ họng gây mệt và khàn nhanh; hít thở sâu bằng cơ hoành giúp giọng đi xa tự nhiên và bền sức hơn.",
        ),
        (
            "helmholtz-05-hoarseness-physiology",
            "Chương 5 · Khàn giọng do sinh lý tạm thời",
            "Part I · Larynx and Hoarseness",
            "When the mucous membrane of the larynx is affected with catarrh, the laryngoscope sometimes shows little flakes of mucus in the glottis. When these are too great they disturb the motion of the vibrating chords and make them irregular, causing the tone to become unequal, jarring, or hoarse.",
            "little flakes of mucus in the glottis",
            "Bằng chứng phản biện định mệnh thẳng thắn nhất thế kỷ XIX: **giọng khàn, đứt quãng hay thô ráp** thường chỉ do niêm mạc thanh quản khô, viêm nhẹ, thiếu ngủ hoặc nói nhiều — làm rung động dây thanh mất đều tạm thời. Nếu ai nghe tiếng khàn rồi phán vận hạn xấu thì hoàn toàn trái cả khoa học lẫn tinh thần *Nhạc Ký* — cũng như **Khí sắc** (氣色), thanh âm biến đổi theo thể trạng từng ngày.",
            [
                ("larynx", "voice box", "Thanh quản", "Cơ quan chứa dây thanh, rất nhạy với giấc ngủ và độ ẩm"),
                ("glottis", "vocal slit", "Thanh môn", "Khe giữa hai dây thanh điều tiết luồng hơi"),
                ("jarring or hoarse", "irregular tone", "Khàn, đứt nhịp", "Dấu hiệu cơ học cần nghỉ ngơi và giữ ẩm, không phải vận xấu"),
            ],
            "Nếu giọng khàn kéo dài trên 2 tuần không rõ lý do, hãy đi khám bác sĩ tai mũi họng thay vì tự lo lắng hay tra cứu tướng số.",
        ),
        (
            "helmholtz-06-consonance-harmony",
            "Chương 6 · Hòa thanh êm dịu và xung đột gắt nhịp",
            "Part II · Consonance and Dissonance",
            "Consonance is a continuous, dissonance an intermittent sensation of tone. Two consonant tones flow on quietly side by side in an undisturbed stream; dissonant tones cut one another up into separate pulses of tone.",
            "separate pulses of tone",
            "Đoạn văn nối liền **Đông và Tây** đẹp nhất trong cả kệ 18 cuốn: *hòa thanh* là hai dòng âm trôi êm cạnh nhau, không va chạm; *nghịch thanh* là các xung âm cắt nhau thành nhịp gắt. Đặt cạnh *Nhạc Ký* (*“hòa dĩ nhu”* so với *“thô dĩ lệ”*), việc nói chậm lại, lắng nghe nhịp người đối diện giúp cuộc trò chuyện trở nên êm dịu, sáng rõ.",
            [
                ("consonance", "continuous stream", "Hòa thanh (Hòa)", "Cảm giác êm ái, trôi chảy khi các âm hòa hợp"),
                ("dissonance", "intermittent pulses", "Nghịch thanh (Lệ)", "Cảm giác gắt, vấp do xung âm va chạm dồn dập"),
                ("undisturbed stream", "blending", "Lưu loát liền mạch", "Dòng giọng đều và thoáng khi giao tiếp bình tĩnh"),
            ],
            "Thực hành 7 ngày: trong mỗi cuộc trò chuyện dễ căng thẳng, tạm dừng 2 giây trước khi đáp và hạ nhẹ tốc độ nói — xung nhịp gắt sẽ dịu ngay.",
        ),
    ]

    for slug, _, _, quote_en, anchor, _, _, _ in chapters:
        assert quote_en.endswith("."), f"Trích dẫn chưa kết thúc trọn câu ở {slug}"
        assert _norm_ws(anchor) in norm_src, f"Neo nguyên văn KHÔNG khớp nguồn ở {slug}: {anchor}"
        for bad in FORBIDDEN_IN_PROSE:
            assert bad.lower() not in quote_en.lower(), f"Từ cấm trong trích dẫn {slug}: {bad}"

    md_parts = [
        "**Tác giả:** Hermann von Helmholtz (1821–1894) · Dịch: Alexander J. Ellis",
        "",
        "**Nguồn công cộng:** archive.org/details/onsensationston00elligoog (bản in 1895, không hạn chế bản quyền)",
        "",
    ]
    monographs = []

    for slug, title_vi, title_orig, quote_en, _, guide_vi, lex_rows, crit_vi in chapters:
        md_parts.extend([
            f"## {title_vi}",
            "",
            f"*Nguyên mục:* {title_orig} · Nguồn: {SRC_URL}",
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
        clean_summary = re.sub(r"[*`]", "", guide_vi)
        clean_crit = re.sub(r"[*`]", "", crit_vi)
        monographs.append({
            "slug": slug,
            "kind": "CLASSICAL_CHAPTER",
            "school": "nhan_tuong_hoc",
            "title_vi": title_vi,
            "title_zh": title_orig,
            "primary_source_url": SRC_URL,
            "source_license_spdx": "PUBLIC-DOMAIN",
            "source_quote_zh": quote_en,
            "summary_vi": clean_summary,
            "epistemic_stop_boundary_vi": f"{STOP_BOUNDARY} {clean_crit}",
            "author_context": AUTHOR_CTX,
        })

    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    content_md = "\n".join(md_parts).strip() + "\n"
    for bad in FORBIDDEN_IN_PROSE:
        assert bad.lower() not in content_md.lower(), f"Từ cấm trong content.md: {bad!r}"
    (BOOK_DIR / "content.md").write_text(content_md, encoding="utf-8")

    title_vi = "Helmholtz (1895) · Khoa Học Thanh Âm"
    subtitle = "Bản dịch chọn lọc 6 đoạn cốt lõi về hơi thở, cộng hưởng & hòa thanh"
    author = "Hermann von Helmholtz · Dịch: A. J. Ellis (1895)"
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
            "Tuyển chọn 6 đoạn cốt lõi của Hermann von Helmholtz (bản dịch Ellis 1895) về âm thuần–tạp âm, "
            "cao độ–âm sắc, cộng hưởng khoang miệng, hơi nền, nguyên nhân sinh lý khàn giọng và hòa thanh."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "On the Sensations of Tone as a Physiological Basis for the Theory of Music (3rd ed., 1895)",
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
            "https://archive.org/details/onsensationston02helmgoog",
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

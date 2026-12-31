#!/usr/bin/env python3
"""Biên soạn ấn phẩm kinh điển thứ 25 thuộc phạm vi công cộng (Thời Xuân Thu):
Luận Ngữ · Thái Bá Đệ Bát (論語·泰伯第八 · zh.wikisource.org, oldid=11118097).

- Mở cặp ấn phẩm thứ 13 (**13 Á Đông + 13 Phương Tây = 26/26**), đối chiếu trực tiếp
  với *Edward Wheeler Scripture (1902) — The Elements of Experimental Phonetics* về
  dung mạo, sắc diện, nhịp thở và thanh khí trong giao tiếp thực tế.
- Đọc trực tiếp nguyên bản từ `/tmp/lunyu_tb.json` (đã xác minh oldid=11118097).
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

BOOK_ID = "nhan-tuong-luan-ngu-thai-ba-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-luan-ngu-thai-ba-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_JSON = Path("/tmp/lunyu_tb.json")
SRC_READABLE_URL = "https://zh.wikisource.org/wiki/論語/泰伯第八"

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
    "Tư liệu triết học Nho gia cổ điển phạm vi công cộng (Luận Ngữ · Thái Bá Đệ Bát, zh.wikisource.org). "
    "Chỉ dùng để tự rèn dung mạo điềm đạm, sắc diện chân thành và giọng nói ôn hòa — "
    "không dùng để phán xét đạo đức, đoán vận mệnh giàu nghèo hay chẩn đoán sức khỏe từ một ảnh tĩnh."
)

AUTHOR_CTX = {
    "era_vi": "Thời Xuân Thu (~thế kỷ VI–V TCN · zh.wikisource.org)",
    "authors_vi": "Khổng Tử và môn đệ (論語 · Thiên Thái Bá Đệ Bát)",
    "foundational_axioms_vi": "Ba điều quý nhất của người tu dưỡng nằm ở dung mạo, sắc diện và thanh khí — tất cả đều có thể tự rèn qua lễ và nhạc.",
    "polemical_target_vi": "Thói nóng nảy, cẩu thả trong cử chỉ, giọng nói thô ráp hoặc giả tạo vẻ ngoài mà đánh mất chữ tín bên trong.",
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
            "lunyu-tb-01-dung-mao-tu-khi",
            "Chương 1 · Dung mạo, sắc diện và thanh khí",
            "泰伯第八 · 動容貌・正顏色・出辭氣",
            "君子所貴乎道者三：動容貌，斯遠暴慢矣；正顏色，斯近信矣；出辭氣，斯遠鄙倍矣",
            "Lời trăn trối cô đọng của Tăng Tử gửi Mạnh Kính Tử đặt đúng trục quan sát mà *Viện Nhân Tướng* sử dụng: **cử chỉ dung mạo (Hình động)** giúp tránh thô bạo hay khinh mạn, **sắc diện ngay ngắn (Khí sắc)** giúp gần với chữ tín, và **nhịp hơi lời nói (Thanh khí)** giúp xa rời lời thô thiển hay trái lẽ. Đây chính là nhịp cầu sang *Edward Scripture (1902)* (#26) về âm sắc và hơi thở.",
            [
                ("容貌", "舉止儀容", "Dung mạo", "Dáng điệu và cử chỉ động khi hiện diện trước người khác"),
                ("顏色", "面色誠正", "Nhan sắc", "Vẻ mặt chừng mực, tự nhiên và thống nhất với nội tâm"),
                ("辭氣", "言辭聲氣", "Từ khí", "Hơi thở, âm lượng và giọng điệu khi cất lời giao tiếp"),
            ],
            "Dung mạo, sắc diện và giọng nói là kết quả của sự tu dưỡng lâu dài; một bức ảnh chụp vội không thể đại diện cho cả con người.",
        ),
        (
            "lunyu-tb-02-cung-than-dung-truc",
            "Chương 2 · Cân bằng bốn khí chất bằng chừng mực",
            "泰伯第八 · 恭愼勇直",
            "恭而無禮則勞，愼而無禮則葸，勇而無禮則亂，直而無禮則絞。",
            "Khổng Tử chỉ ra quy luật rất gần với *Băng Giám* (điều tiết cương nhu): **bốn nét tính cách tốt nếu thiếu chừng mực đều lệch sang thái quá**. Cung kính quá thành nhọc mệt, thận trọng quá thành rụt rè, mạnh mẽ quá thành hỗn loạn, thẳng thắn quá thành gay gắt.",
            [
                ("恭", "敬重有度", "Cung", "Sự tôn trọng nhưng không gồng mình quá sức"),
                ("愼", "謹細不畏", "Thận", "Cẩn trọng hợp lý mà không trở nên rụt rè"),
                ("直", "坦誠婉轉", "Trực", "Ngay thẳng đi kèm sự tinh tế để không gây tổn thương"),
            ],
            "Không dán nhãn tốt hay xấu cho khí chất bẩm sinh hướng nội hay hướng ngoại; chìa khóa luôn nằm ở độ cân bằng theo hoàn cảnh.",
        ),
        (
            "lunyu-tb-03-can-trong-than-the",
            "Chương 3 · Gìn giữ đôi tay và bước chân suốt đời",
            "泰伯第八 · 啟予足・啟予手",
            "啟予足！啟予手！詩云：『戰戰兢兢，如臨深淵，如履薄冰。』",
            "Khi lâm chung, Tăng Tử gọi học trò mở xem tay chân nguyên vẹn để nhắc rằng **giữ gìn thân thể và bước đi hằng ngày là phép tự quán sát thiết thực nhất**. Đặt cạnh quan sát bàn tay và dáng đứng hiện đại, điều quý nhất không nằm ở đường nét lạ hiếm mà ở sự cẩn trọng, biết trân quý sức khỏe.",
            [
                ("足手", "舉身保愛", "Túc thủ", "Đôi chân và bàn tay — biểu tượng cho hành động cẩn trọng"),
                ("兢兢", "戒愼自持", "Căng căng", "Tỉnh táo tự kiểm soát thay vì buông thả nhất thời"),
                ("自修", "日省無怠", "Tự tu", "Rèn nếp sinh hoạt an toàn và đều đặn mỗi ngày"),
            ],
            "Không suy diễn may rủi từ vết chai hay dáng bàn tay; hãy nhìn sự giữ gìn sức khỏe và thói quen lao động lành mạnh.",
        ),
        (
            "lunyu-tb-04-khiem-cung-noi-liem",
            "Chương 4 · Phong thái khiêm cung và điềm tĩnh",
            "泰伯第八 · 有若無・實若虛",
            "以能問於不能，以多問於寡，有若無，實若虛，犯而不校。",
            "Chân dung một người có nội lực vững: **có năng lực vẫn sẵn lòng hỏi người kém hơn, hiểu biết nhiều vẫn khiêm tốn như chưa biết, bị xúc phạm vẫn giữ nhịp điềm tĩnh**. Trong giao tiếp thực tế, sự điềm tĩnh này thường hiện rõ qua nhịp thở chậm và giọng nói không vội ngắt lời.",
            [
                ("有若無", "虛懷自牧", "Hữu nhược vô", "Có thực lực nhưng giữ vẻ nhẹ nhàng, không khoe khoang"),
                ("實若虛", "深藏不露", "Thực nhược hư", "Nội tâm vững vàng nên không cần lên giọng áp đảo"),
                ("不校", "寬容靜定", "Bất hiệu", "Không phản ứng nóng nảy trước lời công kích nhất thời"),
            ],
            "Người nói nhỏ và điềm đạm không hề yếu thế; ngược lại, giọng to gay gắt đôi khi chỉ che giấu sự lo âu nhất thời.",
        ),
        (
            "lunyu-tb-05-thi-le-nhac",
            "Chương 5 · Dưỡng tâm và giọng nói qua thơ, lễ, nhạc",
            "泰伯第八 · 興於詩・成於樂",
            "興於詩，立於禮，成於樂。",
            "Ba chặng rèn luyện con người toàn diện nối liền *Nhạc Ký* (#17) và *Scripture (1902)* (#26): **thơ khơi dậy cảm xúc lành mạnh, lễ giữ tư thế và ranh giới vững chãi, còn nhạc điều hòa hơi thở và thanh âm**. Nghe lại chính giọng nói của mình sau một buổi tập thở chậm chính là thực hành sống động câu *thành ư nhạc*.",
            [
                ("詩", "感發性情", "Thi", "Khơi mở khả năng cảm nhận tinh tế qua ngôn từ đẹp"),
                ("禮", "立身矩度", "Lễ", "Tạo sự ngay ngắn trong dáng đứng, lời chào và ranh giới"),
                ("樂", "調和聲氣", "Nhạc", "Điều hòa nhịp thở, cảm xúc và độ vang tự nhiên của giọng"),
            ],
            "Nghệ thuật và âm nhạc giúp thư giãn thần kinh và giọng nói nhưng không thay thế nghỉ ngơi đủ giấc hay chăm sóc y tế khi cần.",
        ),
        (
            "lunyu-tb-06-chu-tin-tu-tam",
            "Chương 6 · Cảnh báo vẻ ngoài lệch khỏi chữ tín",
            "泰伯第八 · 悾悾而不信",
            "狂而不直，侗而不愿，悾悾而不信，吾不知之矣！",
            "Khép lại thiên Thái Bá là lời nhắc dứt khoát về **sự nhất quán giữa biểu hiện bên ngoài và thực chất bên trong**: mạnh bạo mà thiếu ngay thẳng, ngây thơ mà thiếu chất phác, tỏ vẻ thành khẩn mà thiếu chữ tín thì không thể hiểu nổi. Mọi phép quan sát *dung mạo · sắc diện · thanh khí* sau cùng đều quay về **một thước đo duy nhất: chữ tín và hành động bền lâu**.",
            [
                ("直", "剛健守誠", "Trực", "Sự thẳng thắn gắn liền với trung thực"),
                ("愿", "質樸謹厚", "Nguyện", "Tính chất phác đáng tin cậy hơn vẻ khéo léo"),
                ("信", "言行相符", "Tín", "Sự khớp nhau giữa lời nói, nét mặt và việc làm thực tế"),
            ],
            "Thực hành 7 ngày: trước mỗi cuộc trò chuyện quan trọng, dừng lại một nhịp thở chậm để lời nói, nét mặt và ý định cùng hướng về sự chân thành.",
        ),
    ]

    for slug, _, _, quote_zh, _, _, _ in chapters:
        needle = re.sub(r"\s+", "", quote_zh)
        assert needle in clean_src, f"Trích dẫn KHÔNG khớp nguyên văn Wikisource ở {slug}: {quote_zh}"

    md_parts = [
        "**Tác giả:** *Khổng Tử & môn đệ* (論語 · Thiên Thái Bá Đệ Bát)",
        "",
        f"**Nguồn công cộng:** {SRC_READABLE_URL} (mã bản: {revid}) · Đối chiếu *Edward Scripture (1902)*",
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

    title_vi = "Luận Ngữ · Thái Bá Đệ Bát"
    subtitle = "Bản dịch chọn lọc 6 đoạn về dung mạo, sắc diện, thanh khí & chữ tín"
    author = "Khổng Tử & môn đệ (Thời Xuân Thu · Song ngữ Hán–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi từ thiên Thái Bá Đệ Bát (Luận Ngữ) về ba trụ cột dung mạo–sắc diện–thanh khí, "
            "cân bằng khí chất bằng chừng mực, giữ gìn thân thể, khiêm cung, dưỡng thanh qua nhạc và chữ tín."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "論語·泰伯第八 (Analects — Tai Bo Book VIII)",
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

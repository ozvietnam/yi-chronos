#!/usr/bin/env python3
"""Biên soạn ấn phẩm kinh điển thứ 31 thuộc phạm vi công cộng (Thời Chiến Quốc):
Tuân Tử · Tu Thân (荀子·修身篇 · zh.wikisource.org, oldid=1761058).

- Mở cặp ấn phẩm thứ 16 (**16 Á Đông + 16 Phương Tây = 32**), bàn sâu về
  *Trị khí dưỡng tâm chi thuật* (nghệ thuật điều hòa khí chất nóng–lạnh, gấp–chậm),
  mối liên kết giữa dung mạo–tư thế–lời nói với sự tự tỉnh và sức bền tích lũy từng bước.
- Đọc trực tiếp nguyên bản từ `/tmp/xunzi_xiushen.json` (đã xác minh oldid=1761058, HTTP 200).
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

BOOK_ID = "nhan-tuong-tuan-tu-tu-than-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-tuan-tu-tu-than-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_JSON = Path("/tmp/xunzi_xiushen.json")
SRC_READABLE_URL = "https://zh.wikisource.org/wiki/荀子/修身篇"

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
    "Tư liệu triết học tu dưỡng cổ điển phạm vi công cộng (Tuân Tử · Tu Thân, zh.wikisource.org). "
    "Chỉ dùng để tự soi thói quen hằng ngày, điều hòa khí chất và rèn tác phong điềm đạm — "
    "không thay thế tư vấn y khoa hay tâm lý lâm sàng, không dùng để đoán vận mệnh từ ngoại hình."
)

AUTHOR_CTX = {
    "era_vi": "Thời Chiến Quốc (Triệu quốc · zh.wikisource.org)",
    "authors_vi": "Tuân Tử (荀況 · Thiên thứ 2: Tu Thân)",
    "foundational_axioms_vi": "Khí chất không cố định: mọi thiên lệch nóng–lạnh, gấp–chậm đều điều hòa được qua thói quen, sự tự tỉnh và học hỏi bền bỉ.",
    "polemical_target_vi": "Thói đổ lỗi cho khí chất bẩm sinh hoặc né tránh lời góp ý thẳng thắn khi sửa mình.",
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
    t = re.sub(r"\{\{\*\|[^}]*\}\}", "", raw)
    t = re.sub(r"\{\{[^{}]*\}\}", "", t)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", "", t)


def main() -> int:
    page = next(iter(json.loads(SRC_JSON.read_text(encoding="utf-8"))["query"]["pages"].values()))
    rev = page["revisions"][0]
    revid = rev["revid"]
    ch_url = f"https://zh.wikisource.org/w/index.php?oldid={revid}"
    clean_src = _clean_ws(rev["slots"]["main"]["*"])

    chapters = [
        (
            "xiushen-01-tu-tinh",
            "Chương 1 · Thấy điều lành thì giữ, điều dở thì soi",
            "修身 · 自存與自省",
            "見善，修然必以自存也；見不善，愀然必以自省也",
            "Mở đầu thiên *Tu Thân*, Tuân Tử đặt phản xạ tự soi trước mọi nhận xét bên ngoài: **thấy điều tốt thì chỉnh tề giữ lấy, thấy điều chưa ổn thì trầm lắng quay về tự xét**. Sửa mình bắt đầu từ sự trung thực với hành vi hằng ngày.",
            [
                ("修然", "整飭貌", "Dung quý chỉnh", "Gọn gàng tác phong, chỉnh sửa hành vi khi thấy điều hay"),
                ("自省", "反觀己過", "Tự tỉnh", "Lặng lẽ rà lại phản ứng của bản thân thay vì vội trách người"),
                ("愀然", "謹慎內顧", "Thu nhiên", "Vẻ chừng mực, biết dừng lại trước lời nói hấp tấp"),
            ],
            "Tự soi để tiến bộ nhẹ nhàng mỗi ngày, không biến sự phản tỉnh thành tự trách khắc nghiệt.",
        ),
        (
            "xiushen-02-huyet-khi-dieu-do",
            "Chương 2 · Dùng khí lực và nghỉ ngơi có tiết độ",
            "修身 · 治氣與動靜",
            "凡用血氣、志意、知慮，由禮則治通，不由禮則勃亂提僈",
            "Nhịp làm việc, cảm xúc và suy nghĩ đều cần khung nhịp rõ ràng: **có tiết độ thì thông suốt, buông thả thì rối ren và mệt mỏi**. Câu ngay sau nhấn thêm ăn uống, nghỉ ngơi và động tĩnh cân bằng giúp bớt sinh mệt bệnh.",
            [
                ("血氣", "精力與情緒", "Huyết khí", "Mức năng lượng thể chất và nhiệt độ cảm xúc từng thời điểm"),
                ("志意", "意向方向", "Chí ý", "Mục tiêu và sự chú tâm rõ ràng giúp tránh phân tán"),
                ("治通", "順暢井然", "Trị thông", "Đầu óc sáng, hơi thở đều khi lịch sinh hoạt ổn định"),
            ],
            "Điều tiết giờ ngủ và nghỉ giải lao là việc thực tế hơn mọi lời đoán tướng về sức khỏe.",
        ),
        (
            "xiushen-03-dung-mao-tien-thoai",
            "Chương 3 · Dung mạo phản chiếu tác phong",
            "修身 · 容貌與態度",
            "容貌、態度、進退、趨行，由禮則雅，不由禮則夷固僻違",
            "Tuân Tử không chấm điểm đường nét xương mặt bẩm sinh mà nhìn **dung mạo, thái độ, lúc tiến lùi và dáng bước** (*Hằng thái* rèn được): khi có phép tắc tôn trọng người đối diện, phong thái tự nhiên thanh nhã và vững chãi.",
            [
                ("容貌", "神態與儀表", "Dung mạo", "Tổng thể ánh nhìn, nét mặt thư giãn và cách ăn mặc gọn"),
                ("態度", "應對神情", "Tình thái", "Cách biểu lộ sự lắng nghe và điềm tĩnh trong đối thoại"),
                ("進退", "舉止分寸", "Tiến thoái", "Biết lúc nói, lúc lặng nghe và giữ khoảng cách tôn trọng"),
            ],
            "Tác phong là thói quen luyện được ở mọi lứa tuổi, không liên quan đến sang hèn hay đẹp xấu bẩm sinh.",
        ),
        (
            "xiushen-04-tri-khi-duong-tam",
            "Chương 4 · Phép điều hòa khí chất thiên lệch",
            "修身 · 治氣養心之術",
            "血氣剛强，則柔之以調和；知慮漸深，則一之以易良",
            "Đoạn nổi tiếng bậc nhất về *trị khí dưỡng tâm*: **mạnh mẽ quá cứng thì làm mềm bằng sự hài hòa; suy tính quá sâu thì đưa về sự giản dị chân thành**. Nét *Cương nhu* không phải bản án cố định mà là bài toán cân chỉnh.",
            [
                ("剛强", "性急偏硬", "Cương nhu", "Hai cực mạnh–dịu đều cần cân bằng tùy hoàn cảnh"),
                ("調和", "緩和舒暢", "Điều hòa", "Làm dịu nhịp phản ứng bằng hơi thở chậm và lắng nghe"),
                ("易良", "平易敦厚", "Dị lương", "Giữ lòng sáng, bớt suy diễn phức tạp không cần thiết"),
            ],
            "Mỗi người có thiên hướng riêng; nhận ra chỗ quá tay để giảm nhẹ quan trọng hơn cố trở thành người khác.",
        ),
        (
            "xiushen-05-khuoc-bo-bat-huu",
            "Chương 5 · Từng bước nhỏ bền bỉ hơn sức bộc phát",
            "修身 · 蹞步千里",
            "故蹞步而不休，跛鼈千里；累土而不輟，丘山崇成",
            "Hình ảnh đối chiếu rất gần với nhịp rèn thói quen ngày nay: **bước ngắn mà không dừng thì rùa què cũng tới ngàn dặm; đắp đất không thôi thì thành gò núi**. Phong thái ổn định đến từ sự lặp lại nhỏ mỗi ngày.",
            [
                ("蹞步", "半步小進", "Khuể bộ", "Thay đổi nhỏ vừa sức thực hiện được mỗi ngày"),
                ("不休", "持續不輟", "Bất hưu", "Duy trì nhịp đều đặn qua nhiều tuần lễ"),
                ("累土", "積小成大", "Lũy thổ", "Tích lũy giấc ngủ, vận động và sự điềm tĩnh từng chút"),
            ],
            "Không có mẹo đổi thần sắc cấp tốc sau một đêm; sự bền bỉ mới tạo chuyển biến rõ ràng và tự nhiên.",
        ),
        (
            "xiushen-06-lao-khuyen-dung-mao",
            "Chương 6 · Mệt nhọc vẫn giữ sắc diện dịu tươi",
            "修身 · 安燕不惰・勞勌不枯",
            "君子貧窮而志廣，富貴而體恭，安燕而血氣不惰，勞勌而容貌不枯，怒不過奪，喜不過予",
            "Lời khép trọn vẹn cho cặp sách thứ **16**: **an nhàn thì khí lực không lười rệu; bận rộn mệt nhọc mà nét mặt vẫn giữ sự dịu tươi không héo úa; giận chẳng quá tay, vui chẳng quá đà**. Đó là đỉnh cao của tự chủ (*Thần cốt* vững vàng).",
            [
                ("安燕", "閒適安逸", "Thời thái", "Giữ nhịp vận động nhẹ nhàng ngay cả khi rảnh rỗi"),
                ("不枯", "神氣潤澤", "Bất khô", "Biết nghỉ đúng lúc để ánh mắt và da mặt không suy sụp"),
                ("不過奪", "節制情緒", "Bất quá đoạt", "Không để cơn nóng giận thoáng qua quyết định lời nói"),
            ],
            "Thực hành 7 ngày: khi thấy căng thẳng, dừng 30 giây, thở ra dài và chọn câu nói ngắn gọn chừng mực nhất.",
        ),
    ]

    for slug, _, _, quote_zh, _, _, _ in chapters:
        needle = re.sub(r"\s+", "", quote_zh)
        assert needle in clean_src, f"Trích dẫn KHÔNG khớp nguyên văn Wikisource ở {slug}: {quote_zh}"

    md_parts = [
        "**Tác giả:** *Tuân Tử* (荀況 · Thiên thứ 2: Tu Thân)",
        "",
        f"**Nguồn công cộng:** {SRC_READABLE_URL} (mã bản: {revid}) · Cặp đối chiếu thứ 16",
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

    title_vi = "Tuân Tử · Tu Thân"
    subtitle = "Bản dịch chọn lọc 6 đoạn về trị khí dưỡng tâm, dung mạo và rèn thói quen bền bỉ"
    author = "Tuân Tử (Thời Chiến Quốc · Song ngữ Hán–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi từ thiên Tu Thân (Tuân Tử, bài 2) về tự tỉnh, điều độ huyết khí, "
            "dung mạo–tiến thoái, trị khí dưỡng tâm, tích lũy từng bước và giữ nét mặt dịu khi mệt nhọc."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "荀子·修身篇 (Xunzi — Xiu Shen)",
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

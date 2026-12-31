#!/usr/bin/env python3
"""Biên soạn ấn phẩm kinh điển thứ 27 thuộc phạm vi công cộng (Thời Hán / Tiên Tần):
Lễ Ký · Ngọc Tảo (禮記·玉藻 · zh.wikisource.org, oldid=12723542).

- Mở cặp ấn phẩm thứ 14 (**14 Á Đông + 14 Phương Tây = 28/28**), đối chiếu trực tiếp
  với *Angelo Mosso (1896) — Fear* về chín phép giữ dung mạo (*Cửu dung*),
  sắc diện thay đổi theo tâm thế, nhịp thở trầm tĩnh và dáng đứng vững chãi.
- Đọc trực tiếp nguyên bản từ `/tmp/liji_yuzao.json` (đã xác minh oldid=12723542).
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

BOOK_ID = "nhan-tuong-le-ky-ngoc-tao-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-le-ky-ngoc-tao-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_JSON = Path("/tmp/liji_yuzao.json")
SRC_READABLE_URL = "https://zh.wikisource.org/wiki/禮記/玉藻"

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
    "Tư liệu lễ điển Á Đông phạm vi công cộng (Lễ Ký · Ngọc Tảo, zh.wikisource.org). "
    "Chỉ dùng để tự rèn tư thế, ánh mắt nghỉ ngơi, nhịp thở và sự điềm đạm khi giao tiếp — "
    "không dùng để đánh giá nhân phẩm, đoán vận mệnh giàu nghèo hay chẩn đoán sức khỏe từ một ảnh tĩnh."
)

AUTHOR_CTX = {
    "era_vi": "Thời Tiên Tần – Tây Hán (zh.wikisource.org)",
    "authors_vi": "Lễ Ký (禮記 · Thiên Ngọc Tảo)",
    "foundational_axioms_vi": "Chín phép giữ dung mạo (chân, tay, mắt, miệng, giọng, đầu, hơi thở, dáng đứng, sắc mặt) đều rèn được từ sự tỉnh thức hằng ngày.",
    "polemical_target_vi": "Sự đóng cứng một tư thế lễ nghi mà quên mất bối cảnh sống và lòng ôn hòa tự nhiên khi ở nhà hay trò chuyện.",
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
            "yuzao-01-cuu-dung-tay-chan-mat",
            "Chương 1 · Chân, tay và ánh mắt đoan chính",
            "玉藻 · 足容重・手容恭・目容端",
            "足容重，手容恭，目容端",
            "Ba phép mở đầu trong *Cửu dung* kinh điển của *Lễ Ký*: **bước chân vững vàng không hấp tấp, bàn tay gọn gàng tôn trọng, ánh mắt điềm tĩnh ngay ngắn**. Đây là bản hướng dẫn quan sát cử chỉ cơ thể (*Hình động*) sớm và cô đọng bậc nhất của văn hóa Á Đông.",
            [
                ("足容重", "行步穩重", "Túc dung trọng", "Bước đi chắc chắn, không lướt vội hay rung giật"),
                ("手容恭", "舉止端斂", "Thủ dung cung", "Bàn tay đặt gọn gàng, tránh khua khoắng gây phân tâm"),
                ("目容端", "視線清明", "Mục dung đoan", "Ánh mắt nhìn thẳng vừa phải, không liếc ngang dọc vội vàng"),
            ],
            "Đây là chuẩn rèn tác phong theo lựa chọn cá nhân, tuyệt đối không dùng để kỳ thị người có dáng đi hay cử chỉ khác biệt.",
        ),
        (
            "yuzao-02-mieng-tieng-dau",
            "Chương 2 · Miệng nghỉ êm, giọng tĩnh và đầu ngay",
            "玉藻 · 口容止・聲容静・頭容直",
            "口容止，聲容静，頭容直",
            "Ba phép kế tiếp nối thẳng sang kênh *Thanh âm* và tư thế chụp ảnh chuẩn: **miệng khép nghỉ thoải mái, giọng nói trong tĩnh không ồn ào gắt gỏng, đầu cổ giữ thẳng tự nhiên**. Khi nối sang *Mosso (1896)* (#28), tư thế đầu cổ thả lỏng giúp hơi thở xuống sâu và cơ mặt bớt căng.",
            [
                ("口容止", "口部安舒", "Khẩu dung chỉ", "Miệng nghỉ tự nhiên, tránh mím chặt hay cắn môi căng thẳng"),
                ("聲容静", "語氣沈靜", "Thanh dung tĩnh", "Âm lượng vừa đủ, nhịp nói điềm tĩnh dễ lắng nghe"),
                ("頭容直", "頭頸中正", "Đầu dung trực", "Đầu giữ thẳng ngang tầm mắt giúp ánh nhìn trung thực hơn"),
            ],
            "Khi nghỉ ngơi hoặc quay video, nhớ giữ điện thoại ngang tầm mắt 1,5 m để tránh góc nghiêng làm méo tỷ lệ mặt.",
        ),
        (
            "yuzao-03-khi-dung-sac",
            "Chương 3 · Hơi thở, dáng đứng và sắc mặt",
            "玉藻 · 氣容肅・立容德・色容莊",
            "氣容肅，立容德，色容莊",
            "Ba phép khép lại *Cửu dung* quy tụ trọn ba tầng **Khí · Thần · Tâm**: **hơi thở gọn đều không hổn hển, dáng đứng hiền hòa đĩnh đạc, sắc diện chừng mực**. Nhịp thở sâu chính là cầu nối sinh lý trực tiếp sang bài tập thở 4–4–6 và các thí nghiệm hô hấp của *Angelo Mosso (1896)* (#28).",
            [
                ("氣容肅", "呼吸收束", "Khí dung túc", "Hơi thở êm sâu, giữ nhịp đều ngay cả khi áp lực tăng"),
                ("立容德", "站姿從容", "Lập dung đức", "Dáng đứng thẳng vai thả lỏng, toát vẻ thân thiện và vững chãi"),
                ("色容莊", "容色端莊", "Sắc dung trang", "Vẻ mặt nghiêm túc đúng lúc, không cứng đờ hay giả tạo"),
            ],
            "Sắc mặt thay đổi liên tục theo ánh sáng phòng, nhiệt độ và giấc ngủ; không đánh đồng sắc diện nhợt nhất thời với sự thiếu tự tin.",
        ),
        (
            "yuzao-04-o-nha-on-hoa",
            "Chương 4 · Ở nơi riêng tư vẫn giữ sự ôn hòa",
            "玉藻 · 燕居告温温",
            "燕居告温温",
            "Một nét tinh tế tránh lối gồng mình cứng nhắc: khi trở về không gian riêng tư thân quen, *Ngọc Tảo* khuyên **giữ vẻ ôn hòa ấm áp chứ không cần gồng theo khuôn lễ**. Đối chiếu cùng *Mosso (1896)* (#28), sự thư giãn tự nhiên giúp mạch máu và cơ mặt phục hồi hoàn toàn sau giờ căng thẳng.",
            [
                ("燕居", "日常閑處", "Yến cư", "Khoảng thời gian nghỉ ngơi ở nhà hoặc bên người thân"),
                ("温温", "和柔溫潤", "Ôn ôn", "Nét mặt và lời nói dịu dàng, thân tình, dễ gần"),
                ("舒遲", "從容不迫", "Thư trì", "Nhịp điệu sống thong thả, không gấp gáp vội vàng"),
            ],
            "Con người cần không gian để thả lỏng tự nhiên — đừng áp khuôn dáng nghiêm trang lên mọi bức ảnh đời thường.",
        ),
        (
            "yuzao-05-co-the-trong-boi-canh",
            "Chương 5 · Dáng đứng ngay ngắn nhưng biết linh hoạt",
            "玉藻 · 立容辨卑・頭頸必中",
            "立容辨卑，毋讇，頭頸必中",
            "Câu nhắc cực kỳ hiện đại về **phẩm giá và sự cân bằng**: khi gặp bậc lớn hơn, có thể nhường bước khiêm nhường nhưng **không nịnh bợ cúi rạp, đầu và cổ vẫn giữ ngay chính**. Giữ tư thế ngay ngắn không chỉ giúp hơi thở thông thoáng mà còn giữ trọn sự tôn trọng lẫn nhau.",
            [
                ("辨卑", "知禮謙和", "Biện ti", "Hiểu rõ vai trò và cư xử khiêm nhường đúng mực"),
                ("毋讇", "不卑不亢", "Vô siểm", "Không nịnh hót hay đánh mất lòng tự trọng"),
                ("必中", "正直均衡", "Tất trung", "Trục đầu cổ cân đối giữa thư giãn và tỉnh táo"),
            ],
            "Mỗi nền văn hóa có cách bày tỏ sự tôn trọng khác nhau qua ánh mắt và dáng đứng — luôn đọc kèm bối cảnh văn hóa.",
        ),
        (
            "yuzao-06-ngoc-sac-tinh-tai",
            "Chương 6 · Sắc diện ấm sáng từ hơi thở đủ đầy",
            "玉藻 · 山立・時行・玉色",
            "山立，時行，盛氣顛實揚休，玉色",
            "Hình ảnh khép lại thật đẹp cho cả cặp sách thứ **14 (28/28 ấn phẩm)**: **đứng vững như núi, bước đúng thời điểm, hơi thở đầy đặn sáng ấm nên sắc mặt dịu trong như ngọc**. Hai bờ Đông–Tây gặp nhau rõ ràng: *Ngọc sắc* không phải mỹ phẩm hay dáng mũi bẩm sinh, mà là dấu ấn của giấc ngủ, hô hấp và tâm thế vững vàng.",
            [
                ("山立", "安穩如山", "Sơn lập", "Tư thế vững vàng, bình tĩnh trước biến động ngắn hạn"),
                ("揚休", "氣和舒暢", "Dương hưu", "Hơi thở thông suốt và thần khí tươi tỉnh sau khi nghỉ ngơi"),
                ("玉色", "溫潤清和", "Ngọc sắc", "Sắc diện dịu ấm tự nhiên nhờ nếp sống điều độ"),
            ],
            "Thực hành 7 ngày: mỗi sáng đứng thả lỏng vai 30 giây, mắt nhìn ngang dịu nhẹ và thở chậm đều 3 nhịp trước khi bắt đầu ngày mới.",
        ),
    ]

    for slug, _, _, quote_zh, _, _, _ in chapters:
        needle = re.sub(r"\s+", "", quote_zh)
        assert needle in clean_src, f"Trích dẫn KHÔNG khớp nguyên văn Wikisource ở {slug}: {quote_zh}"

    md_parts = [
        "**Tác giả:** *Lễ Ký* (禮記 · Thiên Ngọc Tảo)",
        "",
        f"**Nguồn công cộng:** {SRC_READABLE_URL} (mã bản: {revid}) · Đối chiếu *Angelo Mosso (1896)*",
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

    title_vi = "Lễ Ký · Ngọc Tảo (Cửu Dung)"
    subtitle = "Bản dịch chọn lọc 6 đoạn về chín phép giữ dung mạo, ở nhà ôn hòa & ngọc sắc"
    author = "Lễ Ký (Tiên Tần – Tây Hán · Song ngữ Hán–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi từ thiên Ngọc Tảo (Lễ Ký) về Cửu dung (chân, tay, mắt, miệng, giọng, "
            "đầu, hơi thở, dáng đứng, sắc mặt), sự ôn hòa khi ở nhà, dáng đứng không nịnh bợ và ngọc sắc."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "禮記·玉藻 (Book of Rites — Yu Zao)",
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

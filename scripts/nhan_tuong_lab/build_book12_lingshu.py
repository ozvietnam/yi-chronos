#!/usr/bin/env python3
"""Biên soạn ấn phẩm cổ học thứ 12 thuộc phạm vi công cộng (tiền Hán / Hán triều):
Hoàng Đế Nội Kinh — Linh Khu: Ngũ Quan, Ngũ Sắc & Ngũ Thái (zh.wikisource.org).

- Đọc trực tiếp nguyên tác từ `/tmp/lingshu_vols.json` (revid 1529474, 1529476, 1529477, 1529478).
- Tuyển chọn 6 thiên nền tảng làm gốc rễ cho `Khí Sắc`, `Ngũ Quan`, `Thần` và `Thanh Âm` trong
  Ma Y / Ngọc Quản / Nguyệt Ba / Nhân Luân / Băng Giám.
- Ranh giới đạo đức & y khoa rõ ràng: đọc như di sản văn hóa–triết học cổ đại; KHÔNG thay thế
  chẩn đoán y khoa, KHÔNG dự báo tuổi thọ (`百歲`) và KHÔNG dán nhãn đạo đức cứng lên cá nhân.
- Xuất `content.md`, `manifest.json`, `index_12_tang.json` (`strata12-v1`, 6 chuyên khảo),
  và PDF A5 `data/published/nhan-tuong-linh-khu-ngu-sac-v1.0.pdf`.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-linh-khu-ngu-sac-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-linh-khu-ngu-sac-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_JSON = Path("/tmp/lingshu_vols.json")

REV_URLS = {
    "vol6": "https://zh.wikisource.org/w/index.php?oldid=1529474",
    "vol8": "https://zh.wikisource.org/w/index.php?oldid=1529476",
    "vol9": "https://zh.wikisource.org/w/index.php?oldid=1529477",
    "vol10": "https://zh.wikisource.org/w/index.php?oldid=1529478",
}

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
    "SKchar",
)

STOP_BOUNDARY = (
    "Khóa thứ bậc Hình < Khí < Thần < Tâm (Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành). "
    "Tư liệu y học & triết học cổ đại phạm vi công cộng (Hoàng Đế Nội Kinh — Linh Khu), "
    "trình bày nhằm truy nguyên thuật ngữ Minh Đường, Khuyết, Đình, Ngũ Quan và Khí Sắc. "
    "Tuyệt đối không dùng sắc mặt để tự chẩn đoán bệnh, không dự báo tuổi thọ và không dán nhãn tính cách cố định."
)

AUTHOR_CTX = {
    "era_vi": "Thời Chiến Quốc – Hán (truyền bản cổ điển trên Wikisource, phạm vi công cộng)",
    "authors_vi": "Ẩn danh / học phái y lý cổ đại (đối thoại Hoàng Đế – Kỳ Bá – Lôi Công – Thiếu Sư)",
    "foundational_axioms_vi": "Ngũ quan phản ánh nhịp mùa và khí huyết bên trong; sự cân bằng âm dương và hơi thở êm chậm là gốc của thần thái bền vững.",
    "polemical_target_vi": "Thói quen soi riêng một vùng nét mặt tĩnh tách rời bối cảnh mùa, giấc ngủ, hơi thở và nếp sống điều độ.",
}


def _grab(by_title: dict[str, str], vol: str, start_needle: str, end_needle: str) -> str:
    txt = by_title[vol]
    i = txt.find(start_needle)
    assert i >= 0, f"Thiếu {start_needle!r} trong {vol}"
    j = txt.find(end_needle, i)
    assert j > i, f"Thiếu {end_needle!r} sau {start_needle!r} trong {vol}"
    seg = txt[i : j + len(end_needle)]
    # Chuẩn hóa dấu hai chấm biến thể U+FE55 (`︰`) sang dấu chuẩn (`：`)
    seg = seg.replace("︰", "：")
    seg = re.sub(r"\s+", " ", seg).strip()
    return seg


def _lex_table(rows: list[tuple[str, str, str, str]]) -> str:
    out = [
        "### Từ điển 4 cột (Linh Khu ↔ Thực tiễn hiện đại)",
        "| Nguyên chữ | Âm Hán–Việt | Nghĩa gốc y lý | Góc đọc hiện đại |",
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
        "blockquote { font-size: 7.9pt; padding: 3.5pt 6.5pt; margin: 3.5pt 0; line-height: 1.42; }"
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

    raw_data = json.load(SRC_JSON.open(encoding="utf-8"))
    by_title = {pg["title"]: pg["revisions"][0]["*"] for pg in raw_data["query"]["pages"].values()}

    chapters = [
        (
            "linh-khu-01-ngu-duyet-ngu-su",
            "Thiên 1 · Ngũ Duyệt Ngũ Sử: Ngũ quan & nhịp mùa",
            "五閱五使第三十七（節選）",
            REV_URLS["vol6"],
            _grab(
                by_title,
                "黃帝內經/靈樞第六卷",
                "五官者，五藏之閱也。",
                "必當治裏。",
            ),
            "Đây là đoạn văn đặt nền móng cho toàn bộ truyền thống *vọng chẩn* và *Khí sắc* Á Đông: **ngũ quan là nơi quan sát năm tạng**, còn **sắc diện biến đổi luân phiên theo năm mùa** (*ngũ sắc canh xuất, dĩ ứng ngũ thời*). Khái niệm này giúp hiểu vì sao các sách tướng đời sau (*Băng Giám* ch.7, *Ma Y*) luôn nhắc người xem sắc mặt phải đặt vào bối cảnh thời tiết và sinh hoạt thay vì soi một tấm ảnh đơn lẻ.",
            [
                ("五官", "Ngũ quan", "Năm giác quan / cửa sổ quan sát (mũi, mắt, môi miệng, lưỡi, tai)", "Liên hệ bối cảnh sinh hoạt, không gán nhãn giàu nghèo"),
                ("明堂", "Minh Đường", "Vùng trung tâm gương mặt (sống mũi) trong y lý cổ", "Gốc từ nguyên của tên cung vị trong sách tướng đời sau"),
                ("五時", "Ngũ thời", "Năm nhịp mùa (xuân, hạ, trưởng hạ, thu, đông)", "Nhắc sắc da thay đổi tự nhiên theo ánh sáng và khí hậu"),
            ],
            "Tuyệt đối không dùng sắc mặt trên ảnh điện thoại để tự chẩn đoán bệnh nội tạng; khi có triệu chứng cơ thể cần đi khám bác sĩ chuyên khoa.",
        ),
        (
            "linh-khu-02-ngu-quan-tuong-ung",
            "Thiên 2 · Phân biệt Ngũ Quan cổ điển",
            "五閱五使第三十七（五官）",
            REV_URLS["vol6"],
            _grab(
                by_title,
                "黃帝內經/靈樞第六卷",
                "鼻者，肺之官也。",
                "耳者，腎之官也。",
            ),
            "*Linh Khu* định nghĩa rõ năm cơ quan trên mặt theo hệ quy chiếu ngũ hành cổ điển: mũi ứng phế (hô hấp), mắt ứng can, môi miệng ứng tỳ, lưỡi ứng tâm, tai ứng thận. Về mặt lịch sử văn hóa, **bảng tương ứng này là nguồn gốc trực tiếp** để các tác phẩm thời Tống – Minh – Thanh (*Ma Y*, *Nhân Luân*, *Ngọc Quản*) phát triển ngôn ngữ mô tả Ngũ Quan.",
            [
                ("鼻者肺之官", "Tỵ giả phế chi quan", "Mũi gắn liền hơi thở và đường hô hấp", "Quan tâm độ thông thoáng hơi thở hơn là dáng mũi cao thấp"),
                ("目者肝之官", "Mục giả can chi quan", "Mắt biểu lộ sự nghỉ ngơi và tỉnh táo", "Ngủ đủ giấc và bớt nhìn màn hình giúp mắt sáng linh hoạt"),
                ("耳者腎之官", "Nhĩ giả thận chi quan", "Tai giữ vai trò lắng nghe và tiếp nhận", "Kỹ năng lắng nghe mới là đức tính cốt lõi đời thường"),
            ],
            "Mối liên hệ *ngũ quan – ngũ tạng* là hệ mô hình y học cổ truyền, không thay thế xét nghiệm hay hình ảnh học y khoa hiện đại.",
        ),
        (
            "linh-khu-03-minh-duong-khuyet-dinh",
            "Thiên 3 · Truy nguyên Minh Đường, Khuyết, Đình, Phiên, Tế",
            "五色第四十九（部位）",
            REV_URLS["vol8"],
            _grab(
                by_title,
                "黃帝內經/靈樞第八卷",
                "明堂者，鼻也。",
                "蔽者，耳門也。",
            ),
            "Năm danh từ xuất hiện dày đặc trong *Ma Y Thần Tướng*, *Ngọc Quản Chiếu Thần Cục* và *Nguyệt Ba Đỗng Trung Ký* thực chất có **cội nguồn ngay tại thiên Ngũ Sắc của *Linh Khu***: **Minh Đường** là mũi, **Khuyết** là khoảng giữa hai lông mày, **Đình** là vùng trán, **Phiên** là hai bên má, **Tế** là vùng trước tai. Nắm rõ từ nguyên này giúp người đọc phân biệt ngay lời văn y lý gốc với phần thêu dệt bói toán đời sau.",
            [
                ("明堂", "Minh Đường", "Vùng mũi (trục giữa khuôn mặt)", "Dễ bị méo rộng ~+30% nếu chụp cận 30 cm (*Ward 2018*)"),
                ("闕 / 庭", "Khuyết / Đình", "Giữa hai mày & vùng trán", "Nơi cơ cau mày phản chiếu rõ sự tập trung hay mệt mắt"),
                ("蕃 / 蔽", "Phiên / Tế", "Hai bên má & cửa tai", "Sắc da vùng này đổi nhanh theo nhiệt độ và ánh sáng đèn"),
            ],
            "Mọi câu sách cổ nhắc tới *thọ trung bách tuế* (sống trăm tuổi) chỉ là lối viết hình tượng ca tụng sự điều độ — tuyệt đối không phải tiên đoán tuổi thọ.",
        ),
        (
            "linh-khu-04-thien-nien-than-hoi-tho",
            "Thiên 4 · Thiên Niên: Thế nào là Thần & hơi thở êm chậm?",
            "天年第五十四（節選）",
            REV_URLS["vol8"],
            _grab(
                by_title,
                "黃帝內經/靈樞第八卷",
                "歧伯曰︰血氣已和，營衛已通，五藏已成，神氣舍心，魂魄畢具，乃成為人。",
                "乃成為人。",
            ),
            "Trước khi bàn bất kỳ đường nét nào, *Linh Khu* định nghĩa **Thần** một cách giản dị mà sâu sắc: **khi khí huyết hòa thuận, thân tâm phối hợp thông suốt, tinh thần lắng yên trong tâm**. Cũng ngay trong thiên này, tác giả nhấn mạnh dấu hiệu thực tiễn của sự bền bỉ là **hơi thở êm và chậm** (*hô hấp vi từ*) — hoàn toàn trùng khớp với bài tập thở chậm 5 giây trên giao diện hiện đại.",
            [
                ("血氣已和", "Huyết khí dĩ hòa", "Khí huyết điều hòa, không căng bức", "Gốc của thần thái tự nhiên sau giấc ngủ đủ"),
                ("神氣舍心", "Thần khí xá tâm", "Tinh thần trú ngụ nơi sự điềm tĩnh của tâm", "Khẳng định *Tâm* và *Thần* luôn đứng trên *Hình tĩnh*"),
                ("呼吸微徐", "Hô hấp vi từ", "Hơi thở nhỏ nhẹ, khoan thai", "Bài tập thực hành thực tế dễ nhất để hạ căng thẳng hàng ngày"),
            ],
            "Phần bàn về giai đoạn mười năm cuộc đời trong thiên *Thiên Niên* phản ánh quan niệm sinh học cổ đại; không suy diễn thành số mệnh từng người.",
        ),
        (
            "linh-khu-05-ngu-hanh-ngu-am",
            "Thiên 5 · Âm Dương 25 Người: Đọc như hệ ẩn dụ ngũ âm cổ",
            "陰陽二十五人第六十四（木形節選）",
            REV_URLS["vol9"],
            _grab(
                by_title,
                "黃帝內經/靈樞第九卷",
                "木形之人，比於上角，似於蒼帝，其為人，蒼色，小頭，長面，大肩背，直身，小手，足好，有才，勞心，少力，多憂，勞於事。",
                "勞於事。",
            ),
            "Thiên *Âm Dương Nhị Thập Ngũ Nhân* chia con người thành năm dáng lớn gắn với **ngũ hành và ngũ âm** (*Giác – Chủy – Cung – Thương – Vũ*). Trong góc nhìn nhân học lịch sử, đây là một trong những **nỗ lực sớm nhất ở Á Đông nhằm liên kết vóc dáng, giọng nói và nhịp sinh hoạt** — giống cách phương Tây cổ dùng bốn khí chất (*temperaments*). Bản đọc hiện đại giữ lại giá trị ngôn ngữ học, gạt bỏ lối gắn chặt tính cách vào dáng người.",
            [
                ("木形之人", "Mộc hình chi nhân", "Nhóm biểu tượng hành Mộc gắn âm Giác", "Minh họa lịch sử về tư duy phân loại sớm ở Đông Á"),
                ("上角", "Thượng Giác", "Một bậc trong hệ ngũ âm cổ đại", "Liên hệ trực tiếp với phép nghe *Ngũ Thanh* trong *Nhân Luân*"),
                ("勞心少力", "Lao tâm thiểu lực", "Người hay suy nghĩ nhiều, dễ mỏi thể lực", "Nhắc cân bằng giữa làm việc trí óc và vận động ngoài trời"),
            ],
            "Tâm lý học hiện đại không công nhận việc suy đoán năng lực, cảm xúc hay sức bền từ hình dáng đầu, mặt hay bàn tay.",
        ),
        (
            "linh-khu-06-am-duong-hoa-binh",
            "Thiên 6 · Thông Thiên: Lý tưởng Quân bình Âm Dương",
            "通天第七十二（和平之人）",
            REV_URLS["vol10"],
            _grab(
                by_title,
                "黃帝內經/靈樞第十卷",
                "陰陽和平之人，居處安靜，",
                "是謂至治。",
            ),
            "Khép lại năm thiên gốc *Linh Khu* là chân dung **người có âm dương quân bình**: **sống yên tĩnh, không hoảng sợ quá mức, không phấn khích quá đà, uyển chuyển thuận theo hoàn cảnh, biết nhường nhịn và khiêm tốn ngay cả lúc ở vị trí cao**. Đây là minh chứng đẹp nhất cho trục **Tâm & Ngôn hành** đứng trên cùng của tháp **Hình < Khí < Thần < Tâm**.",
            [
                ("居處安靜", "Cư xử an tĩnh", "Sinh hoạt điều độ, điềm đạm", "Dễ thực hành mỗi ngày qua giấc ngủ và nhịp làm việc"),
                ("無為懼懼無為欣欣", "Vô vi cụ cụ, vô vi hân hân", "Không để lo âu hay hưng phấn cuốn phăng sự tỉnh táo", "Phản ánh khả năng điều tiết cảm xúc bền vững"),
                ("尊則謙謙", "Tôn tắc khiêm khiêm", "Đứng ở vị trí cao vẫn giữ lòng khiêm cung", "Tiêu chuẩn nhân cách cổ điển vượt xa mọi nét mặt bên ngoài"),
            ],
            "Bản đọc chủ động không trích dẫn bốn nhóm thái cực kia để gán nhãn đạo đức xấu (như *tham* hay *giả dối*) cho bất kỳ con người cụ thể nào.",
        ),
    ]

    md_parts = [
        "**Tác phẩm:** Hoàng Đế Nội Kinh — Linh Khu (tuyển chọn 6 đoạn cốt lõi về Ngũ Quan, Khí Sắc, Thần & Ngũ Thái)",
        "",
        "**Nguồn gốc phạm vi công cộng:** Wikisource tiếng Trung (zh.wikisource.org, các quyển 6, 8, 9, 10)",
        "",
        "**Nguyên tắc biên tập:** Truy nguyên từ vựng gốc (*Minh Đường · Khuyết · Đình · Phiên · Tế · Ngũ Quan · Thần*), "
        "tuyệt đối không dùng sắc mặt để chẩn đoán bệnh, không dự báo tuổi thọ và không dán nhãn tính cách cố định. "
        "Giữ vững thứ bậc **Hình < Khí < Thần < Tâm**.",
        "",
    ]
    monographs = []

    for slug, title_vi, title_zh, src_url, quote_zh, guide_vi, lex_rows, crit_vi in chapters:
        md_parts.extend([
            f"## {title_vi}",
            "",
            f"*Nguyên mục:* {title_zh}",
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
            "primary_source_url": src_url,
            "source_license_spdx": "PUBLIC-DOMAIN",
            "source_quote_zh": quote_zh[:380],
            "summary_vi": re.sub(r"\*", "", guide_vi),
            "epistemic_stop_boundary_vi": f"{STOP_BOUNDARY} {crit_vi}",
            "author_context": AUTHOR_CTX,
        })

    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    content_md = "\n".join(md_parts).strip() + "\n"
    for bad in FORBIDDEN_IN_PROSE:
        assert bad.lower() not in content_md.lower(), f"Phát hiện từ cấm trong content.md: {bad!r}"
    (BOOK_DIR / "content.md").write_text(content_md, encoding="utf-8")

    plates = [
        ("thap-hinh-khi-than-tam.svg", "Tháp 4 bậc Hình < Khí < Thần < Tâm"),
        ("tam-dinh-ngu-quan.svg", "Sơ đồ Tam Đình & Ngũ Quan (truy nguyên Linh Khu)"),
    ]
    title_vi = "Linh Khu — Ngũ Quan, Khí Sắc & Quân Bình"
    author = "Hoàng Đế Nội Kinh (tiền Hán / Hán triều) · Wikisource"
    subtitle = "Song ngữ Hán–Việt 6 thiên · Truy nguyên gốc rễ Khí Sắc & Thần thái"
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
            "Chỉ tuyển 6 đoạn nền tảng về Ngũ Quan, Minh Đường–Khuyết–Đình, Thần & hơi thở êm chậm, "
            "ngũ âm cổ và lý tưởng quân bình âm dương; không trích các nhãn dán tính cách tiêu cực hay chẩn đoán bệnh lý."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "黃帝內經·靈樞（五閱五使・五色・天年・陰陽二十五人・通天）",
        "author": author,
        "subject_id": "nhan_tuong",
        "school": "nhan_tuong_hoc",
        "language_orig": "zh",
        "extractor": "lop_chu",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "published_pdf": f"data/published/{PDF_FILENAME}",
        "sources_http_200": list(REV_URLS.values()),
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

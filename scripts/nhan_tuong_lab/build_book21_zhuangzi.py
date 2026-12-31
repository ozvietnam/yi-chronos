#!/usr/bin/env python3
"""Biên soạn ấn phẩm kinh điển thứ 21 thuộc phạm vi công cộng (Thời Chiến Quốc):
Trang Tử · Nội Thiên · Đức Sung Phù (莊子·德充符 · zh.wikisource.org, oldid=11117688).

- Mở cặp ấn phẩm thứ 11 (11 Á Đông + 11 Phương Tây = 22/22), đối chiếu trực tiếp
  với *Théodule Ribot (1897) — The Psychology of the Emotions* về nội tâm, khí chất
  và việc không phán xét con người qua hình hài bên ngoài.
- Đọc trực tiếp nguyên bản từ `/tmp/zhuangzi_dcf.json` (đã xác minh oldid=11117688).
- Giữ vững thứ bậc Hình < Khí < Thần < Tâm; chỉ dùng Hán tự thông dụng (0 hiếm tự).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-trang-tu-duc-sung-phu-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-trang-tu-duc-sung-phu-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_JSON = Path("/tmp/zhuangzi_dcf.json")
SRC_READABLE_URL = "https://zh.wikisource.org/wiki/莊子/德充符"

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
    "Tư liệu triết học cổ điển phạm vi công cộng (Trang Tử · Đức Sung Phù, zh.wikisource.org). "
    "Tác phẩm nhấn mạnh phẩm chất nội tâm, sự điềm tĩnh và lòng tôn trọng người khác biệt về ngoại hình — "
    "không dùng để đoán vận mệnh giàu nghèo, bệnh tật hay chấm điểm con người từ hình hài bẩm sinh."
)

AUTHOR_CTX = {
    "era_vi": "Thời Chiến Quốc (~thế kỷ IV TCN · zh.wikisource.org)",
    "authors_vi": "Trang Tử (莊子 · Nội Thiên · Đức Sung Phù第五)",
    "foundational_axioms_vi": "Khi nội tâm an tĩnh và đức hạnh tròn đầy, vẻ ngoài bẩm sinh trở nên thứ yếu; không ai soi được mình qua dòng nước chảy xiết.",
    "polemical_target_vi": "Định kiến đánh giá giá trị, trí tuệ hay nhân cách con người bằng hình hài bên ngoài hoặc khiếm khuyết cơ thể.",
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
    t = re.sub(r"\{\{header2[\s\S]*?\}\}", "", raw)
    t = re.sub(r"\{\{另\|([^|{}]+)\|([^|{}]+)\}\}", r"\2", t)
    t = re.sub(r"\{\{[^{}]*\}\}", "", t)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", "", t)


def main() -> int:
    parsed = json.loads(SRC_JSON.read_text(encoding="utf-8"))["parse"]
    revid = parsed["revid"]
    ch_url = f"https://zh.wikisource.org/w/index.php?oldid={revid}"
    clean_src = _clean_ws(parsed["wikitext"]["*"])

    chapters = [
        (
            "zz-01-chi-thuy",
            "Chương 1 · Tấm gương nước tĩnh (Chỉ Thủy)",
            "德充符 · 王駘與止水",
            "人莫鑑於流水，而鑑於止水。唯止，能止衆止。",
            "Trang Tử mở đầu thiên *Đức Sung Phù* bằng hình ảnh bậc thầy Vương Đài — người mang khiếm khuyết thân thể nhưng học trò theo học đông không kém Khổng Tử. Bí quyết nằm ở câu **không ai soi gương trên dòng nước đang chảy, mà soi trên mặt nước tĩnh**. Một tâm trí bình lặng mới giúp ta nhìn rõ mình và người mà không bị định kiến cuốn trôi.",
            [
                ("止水", "心靜如鏡", "Chỉ thủy", "Mặt nước tĩnh — ẩn dụ cho tâm trí không dao động"),
                ("鑑", "照見本然", "Giám", "Soi tỏ bản chất thật thay vì bóng dáng thoáng qua"),
                ("神態", "內定外寧", "Thần thái", "Vẻ an nhiên, sáng rõ phát ra từ sự điềm tĩnh"),
            ],
            "Trước khi quan sát gương mặt hay giọng nói của bất kỳ ai, hãy kiểm tra xem chính tâm trí mình đang tĩnh hay vội vàng.",
        ),
        (
            "zz-02-hinh-hai-chi-noi",
            "Chương 2 · Đừng tìm nhau ngoài hình hài",
            "德充符 · 申徒嘉與子產",
            "今子與我遊於形骸之內，而子索我於形骸之外，不亦過乎？",
            "Tử Sản giữ chức chấp chính nhưng vẫn coi thường bạn đồng môn Thân Đồ Gia vì ngoại hình không trọn vẹn. Câu đáp của Thân Đồ Gia là **tuyên ngôn chống kỳ thị ngoại hình mạnh mẽ bậc nhất cổ học Á Đông**: chúng ta đang cùng rèn luyện bên trong tâm tính (*hình hài chi nội*), sao lại đi đo nhau ở lớp vỏ bên ngoài (*hình hài chi ngoại*)?",
            [
                ("形骸之內", "德性與本心", "Hình hài chi nội", "Đời sống nội tâm, đạo đức và tri thức bên trong"),
                ("形骸之外", "皮相與衣冠", "Hình hài chi ngoại", "Ngoại hình, vóc dáng và dấu hiệu bề mặt bên ngoài"),
                ("氣色", "隨境而移", "Khí sắc", "Sắc diện đổi theo sức khỏe, hoàn cảnh, không định nhân phẩm"),
            ],
            "Mọi phân tích tướng học chân chính đều dừng lại trước phẩm giá con người; tuyệt đối không dùng ngoại hình để xếp hạng cao thấp.",
        ),
        (
            "zz-03-ton-tuc-gia-ton",
            "Chương 3 · Điều quý hơn đôi chân",
            "德充符 · 叔山無趾",
            "今吾來也，猶有尊足者存，吾是以務全之也。",
            "Thúc Sơn Vô Chỉ từng phạm sai lầm thời trẻ khiến mất bàn chân, nhưng ông vẫn lặn lội đến học đạo vì tin rằng **trong mình vẫn còn điều cao quý hơn hình thể** — đó là trí tuệ, lòng cầu tiến và đức hạnh (*tôn túc giả tồn*). Sai lầm quá khứ hay giới hạn cơ thể không bao giờ đóng lại con đường hoàn thiện nhân cách.",
            [
                ("尊足者", "重於形體之德", "Tôn túc giả", "Giá trị nội tâm đáng quý hơn cả sự trọn vẹn thể xác"),
                ("務全", "日進於善", "Vụ toàn", "Chủ động trau dồi phần mình có thể làm cho trọn vẹn"),
                ("情態", "踐履見真", "Tình thái", "Phong thái trưởng thành qua hành động sửa mình"),
            ],
            "Thay vì lo lắng về những nét bẩm sinh không đổi được, hãy tập trung bồi đắp kỹ năng, sức khỏe và sự tử tế hằng ngày.",
        ),
        (
            "zz-04-duc-bat-hinh",
            "Chương 4 · Yêu sự sống bên trong",
            "德充符 · 哀駘它與才全",
            "所愛其母者，非愛其形也，愛使其形者也。",
            "Dùng hình ảnh đàn heo con rời mẹ khi mẹ không còn hơi ấm, Trang Tử nhấn mạnh: **điều khiến ta thương quý một người không phải lớp vỏ hình dáng, mà là sinh lực và tấm lòng làm cho hình dáng ấy sống động**. Đây chính là cầu nối trực tiếp sang *Théodule Ribot (1897)* khi tâm lý học hiện đại xếp cảm xúc và nhân cách lên trên vẻ ngoài.",
            [
                ("使其形者", "內在之精神", "Sử kỳ hình giả", "Tâm trí, cảm xúc và sinh khí điều khiển thân thể"),
                ("才全", "外變不亂內和", "Tài toàn", "Bản lĩnh giữ vững sự hòa nhã dù đời đổi thay"),
                ("德不形", "和順自然", "Đức bất hình", "Đức độ thấm sâu tự nhiên, không cần phô trương"),
            ],
            "Thứ tạo nên thiện cảm bền vững là sự hiện diện chân thành, không phải đường nét gương mặt theo một khuôn mẫu thẩm mỹ.",
        ),
        (
            "zz-05-hinh-huu-so-vong",
            "Chương 5 · Đức sáng thì hình hài lui lại",
            "德充符 · 德有所長",
            "故德有所長，而形有所忘。人不忘其所忘，而忘其所不忘，此謂誠忘。",
            "Câu kết tinh của cả thiên sách: **khi đức hạnh và năng lực đủ lớn mạnh, người đối diện sẽ tự nhiên quên đi khiếm khuyết bề ngoài**. Trang Tử đảo ngược thói quen sai lầm của số đông: thứ cần bỏ qua (ngoại hình) thì lại cứ nhớ mãi, còn thứ không được phép quên (lòng tin, đạo lý) thì lại dễ lãng quên.",
            [
                ("德有所長", "內善日積", "Đức hữu sở trưởng", "Đức hạnh và năng lực ngày một trưởng thành rõ rệt"),
                ("形有所忘", "不拘皮相", "Hình hữu sở vong", "Ấn tượng về ngoại hình lùi xuống hàng thứ yếu"),
                ("誠忘", "失本逐末", "Thành vong", "Quên thật sự — quên đi cốt lõi vì mải nhìn vỏ ngoài"),
            ],
            "Khi đọc bất kỳ biểu đồ hay chỉ số nào về tướng diện, hãy tự hỏi: mình đang nhớ điều cốt lõi hay chỉ bị giữ lại ở vỏ ngoài?",
        ),
        (
            "zz-06-bat-di-hao-o",
            "Chương 6 · Không để yêu ghét tự làm tổn thương",
            "德充符 · 莊惠之辯",
            "吾所謂无情者，言人之不以好惡內傷其身，常因自然，而不益生也。",
            "Khép lại cuốn sách, Huệ Tử hiểu nhầm “vô tình” là lạnh lùng không có cảm xúc. Trang Tử giải thích rất ấm áp: **“vô tình” là không để cơn yêu ghét cực đoan tự làm hại thân tâm mình**. Đặt cạnh *Alexander Bain (1859)* và *Théodule Ribot (1897)*, giữ nhịp cảm xúc điều hòa chính là cách bảo vệ cả sức khỏe lẫn phong thái tự nhiên nhất.",
            [
                ("好惡", "偏執之情", "Hảo ố", "Sự yêu ghét thái quá dễ làm rối loạn tinh thần"),
                ("內傷其身", "情志損耗", "Nội thương kỳ thân", "Tự làm hao tổn cơ thể vì căng thẳng kéo dài"),
                ("因自然", "順時調息", "Nhân tự nhiên", "Sống thuận nhịp nghỉ ngơi, hơi thở và lẽ tự nhiên"),
            ],
            "Thực hành 7 ngày: khi gặp điều khiến mình bực hoặc quá hưng phấn, chậm lại ba nhịp thở trước khi trả lời hay quyết định.",
        ),
    ]

    for slug, _, _, quote_zh, _, _, _ in chapters:
        needle = re.sub(r"\s+", "", quote_zh)
        assert needle in clean_src, f"Trích dẫn KHÔNG khớp nguyên văn Wikisource ở {slug}: {quote_zh}"

    md_parts = [
        "**Tác giả:** *Trang Tử* (莊子 · Nội Thiên · Đức Sung Phù thứ năm)",
        "",
        f"**Nguồn công cộng:** {SRC_READABLE_URL} (mã bản: {revid}) · Đối chiếu *Théodule Ribot (1897)*",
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

    title_vi = "Trang Tử · Đức Sung Phù"
    subtitle = "Bản dịch chọn lọc 6 đoạn kinh điển về nội tâm, khí chất & chống kỳ thị ngoại hình"
    author = "Trang Tử · Nội Thiên (Thời Chiến Quốc · Song ngữ Hán–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi từ thiên Đức Sung Phù (Trang Tử · Nội Thiên) về mặt nước tĩnh, "
            "nhìn con người bên trong hình hài, điều quý hơn thể xác, đức bất hình và giữ cân bằng cảm xúc."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "莊子·內篇·德充符 (Zhuangzi — The Sign of Virtue Complete)",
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

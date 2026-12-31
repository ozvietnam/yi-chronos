#!/usr/bin/env python3
"""Biên soạn ấn phẩm kinh điển thứ 15 thuộc phạm vi công cộng (~240 CN):
Lưu Thiệu (劉邵) — Nhân Vật Chí (人物志 · zh.wikisource.org).

- Nâng kệ sách cổ Nhân Tướng lên 15 ấn phẩm (8 Á Đông · 7 Phương Tây), chuẩn bị cặp cân xứng 8Đ–8T.
- Đọc trực tiếp 6 thiên gốc từ `/tmp/renwuzhi_vols.json` (đã xác minh HTTP 200 & revid trên zh.wikisource.org):
  九徵 (rev=1783931), 七繆 (rev=499858), 八觀 (rev=499857), 效難 (rev=499859),
  材理 (rev=499861), 接識 (rev=499855).
- Mọi trích dẫn Hán văn được kiểm tra nguyên văn khớp nguồn trước khi xuất PDF A5 song ngữ.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-nhan-vat-chi-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-nhan-vat-chi-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_JSON = Path("/tmp/renwuzhi_vols.json")
SRC_URL = "https://zh.wikisource.org/wiki/%E4%BA%BA%E7%89%A9%E5%BF%97"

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
    "Tư liệu tâm lý – nhân quan cổ điển phạm vi công cộng (Lưu Thiệu, thời Tam Quốc ~240 CN, zh.wikisource.org). "
    "Không dùng để đoán mệnh giàu nghèo, bệnh tật hay phán xét một người từ khoảnh khắc đầu tiên."
)

AUTHOR_CTX = {
    "era_vi": "Thế kỷ III (Tam Quốc ~240 CN · zh.wikisource.org)",
    "authors_vi": "Lưu Thiệu (劉邵) — học giả và quan lại nhà Tào Ngụy",
    "foundational_axioms_vi": "Quan sát con người cần lấy chất trung hòa làm gốc, lấy hành vi đã kiểm chứng qua thời gian làm chuẩn, vượt lên trên lời đồn và ấn tượng đầu tiên.",
    "polemical_target_vi": "Thói tin lời đồn át mắt thấy, vội dán nhãn sau một lần gặp mặt và thiên kiến chỉ quý người giống phong cách của mình.",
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


def _strip_ws_notes(raw: str) -> str:
    t = re.sub(r"<ref[^>]*>.*?</ref>", "", raw, flags=re.S)
    t = re.sub(r"\{\{[^}]*\}\}", "", t)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", "", t)


def main() -> int:
    if not SRC_JSON.is_file():
        raise FileNotFoundError(f"Thiếu tệp nguồn đã xác minh: {SRC_JSON}")
    vols = json.loads(SRC_JSON.read_text(encoding="utf-8"))

    # Định dạng: (slug, ws_key, title_vi, title_zh, quote_zh, guide_vi, lex_rows, crit_vi)
    chapters = [
        (
            "rwz-01-cuu-trung-trung-hoa",
            "人物志/九徵",
            "Chương 1 · Đức trung hòa trong chín dấu hiệu",
            "九徵第一 · 中和最貴",
            "凡人之質量，中和最貴矣。中和之質，必平淡無味，故能調成五材，變化應節。",
            "Mở đầu **Nhân Vật Chí**, Lưu Thiệu đặt **chất trung hòa** lên vị trí cao nhất — điều đặc biệt giống với chuẩn cân bằng trong *Linh Khu* và *Băng Giám*. Người càng phô trương một nét gắt thì càng dễ hụt ở mặt đối nghịch; ngược lại, người **bình đạm, điềm tĩnh, không ồn ào** lại có đủ độ mở để phối hợp nhiều vai trò và thích ứng nhịp nhàng khi hoàn cảnh thay đổi.",
            [
                ("中和", "不偏不倚", "Trung hòa", "Cân bằng nội tâm, không thiên lệch cực đoan"),
                ("平淡無味", "不露鋒芒", "Bình đạm vô vị", "Giản dị, điềm tĩnh, không cố phô trương nhất thời"),
                ("變化應節", "進退合宜", "Biến hóa ứng tiết", "Ứng xử linh hoạt, giữ đúng chừng mực theo bối cảnh"),
            ],
            "Chất trung hòa là năng lực rèn luyện được qua nếp sống và tự phản tỉnh, không phải nhãn đóng đinh bẩm sinh.",
        ),
        (
            "rwz-02-that-mau-mat-hon-tai",
            "人物志/七繆",
            "Chương 2 · Đừng để lời đồn át sự quan sát thật",
            "七繆第七 · 以目正耳",
            "是故，知人者，以目正耳；不知人者，以耳敗目。",
            "Trong bảy sai lầm kinh điển khi nhìn người (*Thất Mậu*), sai lầm đầu tiên và phổ biến nhất là **tin tai hơn tin mắt**: nghe số đông khen chê rồi vội tin mà bỏ quên hành vi thực tế mình chứng kiến. Người tỉnh táo luôn dùng **quan sát trực tiếp (mắt) để kiểm chứng lời đồn (tai)**, đặc biệt cẩn trọng trước những nhận xét thiên lệch vì yêu ghét cá nhân.",
            [
                ("以目正耳", "以實證聞", "Dĩ mục chính nhĩ", "Dùng quan sát thực tế để hiệu đính lời đồn"),
                ("以耳敗目", "信傳失真", "Dĩ nhĩ bại mục", "Để dư luận cảm tính làm mờ sự thật ngay trước mắt"),
                ("七繆", "七種誤判", "Thất mậu", "Bảy nguồn thiên kiến nhận thức dễ mắc khi đọc người"),
            ],
            "Không chỉ tránh nghe đồn về người khác, mỗi người cũng cần tránh vội tin những nhãn cũ gắn vào chính mình.",
        ),
        (
            "rwz-03-bat-quan-loi-va-anh-mat",
            "人物志/八觀",
            "Chương 3 · Lời nói và ánh mắt không khớp",
            "八觀第九 · 觀其感變",
            "是故，其言甚懌，而精色不從者，中有違也；其言有違，而精色可信者，辭不敏也；言未發而怒色先見者，意憤溢也；言將發而怒氣送之者，彊所不然也。",
            "Một đoạn tâm lý học hành vi cực kỳ sắc sảo viết từ thế kỷ III: **nếu lời nói nghe rất ngọt mà ánh mắt và thần sắc không thuận theo, hãy dừng lại lắng nghe thêm**; ngược lại, **những người ăn nói vụng về mà ánh mắt thẳng thắn, nhất quán thì chỉ là chưa khéo diễn đạt**. Ở đây, *tín hiệu không lời trong ngữ cảnh* được đặt cao hơn lời hoa mỹ — nhưng chỉ để nhắc ta kiên nhẫn thấu hiểu chứ không kết tội vội.",
            [
                ("精色", "眼神氣韻", "Tinh sắc", "Độ chân thật và liền mạch của ánh mắt, thần sắc"),
                ("中有違", "言心不一", "Trung hữu vi", "Có điều còn băn khoăn chưa nói hết trong lòng"),
                ("辭不敏", "不善表達", "Từ bất mẫn", "Chậm lời hay vụng ăn nói, không đồng nghĩa với kém chân thành"),
            ],
            "Ánh mắt tránh né cũng có thể do rụt rè, mệt mỏi hoặc khác biệt văn hóa — tuyệt đối không xem đó là bằng chứng nói dối.",
        ),
        (
            "rwz-04-hieu-nan-nam-phep-thu",
            "人物志/效難",
            "Chương 4 · Năm phép thử hành vi thay cho xem tướng vội",
            "效難第十一 · 非始相也",
            "故居視其所安，達視其所舉，富視其所與，窮視其所為，貧視其所取。然後乃能知賢否。此又已試，非始相也。",
            "Câu kết đắt giá nhất của toàn sách, khép trọn triết lý **Hình < Khí < Thần < Tâm**: **ở yên** xem họ chọn điều gì làm điểm tựa; **thành đạt** xem họ nâng đỡ ai; **dư dả** xem họ chia sẻ cho ai; **khó khăn** xem họ vẫn giữ cách làm gì; **thiếu thốn** xem họ kiên quyết không nhận điều gì. Tác giả viết thẳng: **“Đó là qua phép thử đã sống thật, không phải xem tướng lúc mới gặp!”**",
            [
                ("已試", "歷事見真", "Dĩ thí", "Đã qua thử thách thực tế trong đời sống và công việc"),
                ("非始相也", "非初見定", "Phi thủy tướng dã", "Không thể định giá con người qua ấn tượng ban đầu"),
                ("達視其所舉", "顯則看舉薦", "Đạt thị kỳ sở cử", "Lúc thuận lợi xem họ trân trọng và trao cơ hội cho ai"),
            ],
            "Hãy dùng năm câu hỏi này để tự soi lại lựa chọn của chính mình khi gặp thuận cảnh lẫn nghịch cảnh.",
        ),
        (
            "rwz-05-tai-ly-thang-bang-ly",
            "人物志/材理",
            "Chương 5 · Thắng bằng lý lẽ hay bằng lời nói",
            "材理第四 · 理勝與辭勝",
            "夫辯，有理勝，有辭勝。理勝者，正白黑以廣論，釋微妙而通之。辭勝者，破正理以求異，求異則正失矣。",
            "Lưu Thiệu tách bạch hai kiểu tranh luận mà thời nào cũng gặp: **người thắng bằng lý lẽ** cố gắng làm sáng tỏ phải trái và tháo gỡ chỗ tinh vi cho mọi người cùng hiểu; **người thắng bằng lời nói** chỉ cố bẻ cong vấn đề để tỏ ra khác biệt, cuối cùng đánh mất cả chân lý lẫn sự tin cậy. Đọc người qua cách họ đối thoại bền vững hơn mọi phép đoán từ dáng mặt.",
            [
                ("理勝", "以理服人", "Lý thắng", "Thuyết phục bằng lẽ phải, bằng chứng và sự rõ ràng"),
                ("辭勝", "以言壓人", "Từ thắng", "Lấn át bằng khẩu tài, đặt phần thắng trên sự thật"),
                ("求異", "刻意標奇", "Cầu dị", "Cố nói ngược số đông để gây chú ý thay vì giải quyết việc"),
            ],
            "Giữ giọng nói rõ chữ, điềm đạm và bám vào sự thật sẽ tự tạo uy tín lâu dài.",
        ),
        (
            "rwz-06-tiep-thuc-thien-kien",
            "人物志/接識",
            "Chương 6 · Vượt thiên kiến chỉ quý người giống mình",
            "接識第六 · 異量之美",
            "能識同體之善，而或失異量之美。",
            "Kết thúc ấn phẩm bằng một bài học khiêm nhường hiếm có: **con người rất dễ nhìn ra ưu điểm ở những ai giống tính cách mình, nhưng lại dễ bỏ qua giá trị của người có phong cách khác biệt**. Người nóng thẳng hay chê người chậm chắc; người cẩn trọng lại thấy người linh hoạt là thiếu quy củ. Biết nhận ra **vẻ đẹp ở người khác kiểu mình** là đỉnh cao của quan sát nhân văn.",
            [
                ("同體之善", "類己之長", "Đồng thể chi thiện", "Ưu điểm dễ nhận ra vì giống phong cách bản thân"),
                ("異量之美", "異質之才", "Dị lượng chi mỹ", "Giá trị riêng ở người khác biệt khí chất và cách làm"),
                ("兼材", "包容眾長", "Kiêm tài", "Năng lực bao dung, phối hợp nhiều kiểu tính cách khác nhau"),
            ],
            "Ghi nhớ câu này trước khi đánh giá một đồng nghiệp hay người thân có nhịp nói, cử chỉ và phong thái khác bạn.",
        ),
    ]

    # Kiểm chứng 100% câu trích khớp nguyên văn Wikisource (loại bỏ ghi chú nội tuyến của người biên tập wiki)
    for slug, ws_key, _, _, quote_zh, _, _, _ in chapters:
        clean_src = _strip_ws_notes(vols[ws_key]["text"])
        needle = re.sub(r"\s+", "", quote_zh)
        assert needle in clean_src, f"Trích dẫn KHÔNG khớp nguyên văn Wikisource ở {slug}: {quote_zh}"

    md_parts = [
        "**Tác giả:** Lưu Thiệu (劉邵, thời Tam Quốc ~240 CN)",
        "",
        f"**Nguồn gốc phạm vi công cộng:** *Nhân Vật Chí* (人物志) — {SRC_URL} (mã bản kiểm chứng: 1783931, 499858, 499857, 499859, 499861, 499855)",
        "",
        "**Nguyên tắc biên tập:** Tuyển chọn 6 chương cốt lõi song ngữ Hán–Việt từ 6 thiên tiêu biểu (*Cửu Trưng · Thất Mậu · Bát Quan · Hiệu Nan · Tài Lý · Tiếp Thức*). Đưa kệ sách cổ lên **15 ấn phẩm** (**8 Á Đông + 7 Phương Tây**). Giữ vững thứ bậc **Hình < Khí < Thần < Tâm**.",
        "",
    ]
    monographs = []

    for slug, ws_key, title_vi, title_zh, quote_zh, guide_vi, lex_rows, crit_vi in chapters:
        revid = vols[ws_key]["revid"]
        ch_url = f"https://zh.wikisource.org/w/index.php?oldid={revid}"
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
            "epistemic_stop_boundary_vi": f"{STOP_BOUNDARY} {crit_vi}",
            "author_context": AUTHOR_CTX,
        })

    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    content_md = "\n".join(md_parts).strip() + "\n"
    for bad in FORBIDDEN_IN_PROSE:
        assert bad.lower() not in content_md.lower(), f"Từ cấm trong content.md: {bad!r}"
    (BOOK_DIR / "content.md").write_text(content_md, encoding="utf-8")

    title_vi = "Nhân Vật Chí · Chín Dấu Hiệu & Năm Phép Thử"
    subtitle = "Bản dịch chọn lọc 6 thiên cốt lõi từ Wikisource phạm vi công cộng"
    author = "Lưu Thiệu (~240 CN · Song ngữ Hán–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi của Lưu Thiệu (~240 CN) về đức trung hòa, kiểm chứng lời đồn, "
            "nhất quán lời nói–ánh mắt, năm phép thử hành vi và vượt thiên kiến nhận thức."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "人物志 (Liu Shao, ~240 CE)",
        "author": author,
        "subject_id": "nhan_tuong",
        "school": "nhan_tuong_hoc",
        "language_orig": "zh",
        "extractor": "lop_chu",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "published_pdf": f"data/published/{PDF_FILENAME}",
        "sources_http_200": [
            f"https://zh.wikisource.org/w/index.php?oldid={vols[k]['revid']}"
            for _, k, _, _, _, _, _, _ in chapters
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

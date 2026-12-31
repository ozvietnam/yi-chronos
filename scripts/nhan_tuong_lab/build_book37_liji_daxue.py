#!/usr/bin/env python3
"""Biên soạn ấn phẩm kinh điển thứ 37 thuộc phạm vi công cộng (Kinh điển Nho gia):
Lễ Ký · Đại Học (禮記·大學 · zh.wikisource.org, oldid=14100042).

- Mở cặp ấn phẩm thứ 19 (**19 Á Đông + 19 Phương Tây = 38**), đối chiếu với
  *Joseph Jastrow (1900) · Thực Chứng & Hoài Nghi* (#38) về sự tĩnh tâm để quan sát sáng tỏ,
  từ bên trong lộ ra bên ngoài (*Thành ư trung, hình ư ngoại*), sự phân tâm khiến nhìn không thấy
  và nếp tự đổi mới hằng ngày (*Nhật nhật tân*).
- Đọc trực tiếp nguyên bản từ `/tmp/liji_daxue.json` (HTTP 200).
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

BOOK_ID = "nhan-tuong-le-ky-dai-hoc-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-le-ky-dai-hoc-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_JSON = Path("/tmp/liji_daxue.json")
SRC_READABLE_URL = "https://zh.wikisource.org/wiki/禮記/大學"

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
    "Tư liệu kinh điển văn hóa phạm vi công cộng (Lễ Ký · Đại Học, zh.wikisource.org). "
    "Chỉ dùng để tự quán sát sự chú tâm, tính nhất quán giữa nội tâm và hành vi cùng nếp rèn mình bền bỉ — "
    "không thay thế tư vấn y khoa, không dùng để đoán vận mệnh từ ngoại hình."
)

AUTHOR_CTX = {
    "era_vi": "Thời Chiến Quốc–Tây Hán (zh.wikisource.org)",
    "authors_vi": "Lễ Ký · Thiên thứ 42: Đại Học (大學)",
    "foundational_axioms_vi": "Biết điểm dừng giúp tâm tĩnh và sáng; lòng chân thật nuôi dưỡng phong thái tự nhiên, còn sự phân tâm khiến giác quan bỏ sót thực tế.",
    "polemical_target_vi": "Lối quan sát vội vã theo định kiến và đánh giá con người bằng hình thức rời rạc.",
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
    t = re.sub(r"\{\{[^{}]*\}\}", "", raw)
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
            "daxue-01-tri-chi-dinh-tinh",
            "Chương 1 · Biết dừng để định tĩnh và suy xét sáng",
            "大學 · 知止定靜",
            "知止而後有定，定而後能静",
            "Năm bước nền trước khi quan sát bất cứ điều gì: biết điểm dừng thì định, định rồi mới yên, yên rồi mới nghĩ kỹ và thấu suốt. *Đại Học* đặt **sự điềm tĩnh của người quan sát** trước mọi phán đoán (*Thần cốt* an định).",
            [
                ("知止", "知所止處", "Tri chỉ", "Biết giới hạn quan sát và không vội kết luận"),
                ("定", "心神穩定", "Định", "Giữ nhịp thở đều, không bị ấn tượng ban đầu cuốn đi"),
                ("静", "澄明平靜", "Tĩnh", "Tâm lặng giúp nhận diện rõ bối cảnh và ánh sáng"),
            ],
            "Mọi nhận xét vội trong vài giây nhìn ảnh đều thiếu nền tĩnh lặng cần thiết để quan sát công bằng.",
        ),
        (
            "daxue-02-thanh-u-trung",
            "Chương 2 · Lòng chân thật tự hiện ra bên ngoài",
            "大學 · 誠中形外",
            "誠於中，形於外",
            "Bốn chữ ngắn nhưng là trục gốc của *Tâm chuyển Tướng*: **sự nhất quán giữa ý nghĩ và việc làm bên trong** lâu dần tự hiện thành khí chất ôn hòa bên ngoài (*Hằng thái*). Ngược lại, nét gồng diễn chỉ đứng được vài khoảnh khắc.",
            [
                ("誠", "真實不欺", "Thành", "Không tự dối mình về thói quen ngủ nghỉ và cư xử"),
                ("中", "內在根基", "Nội tâm", "Thái độ sống tích lũy bền bỉ theo năm tháng"),
                ("形外", "自然顯露", "Hình ngoại", "Phong thái tự nhiên bộc lộ qua ngôn hành lâu dài"),
            ],
            "Đừng dùng một cử chỉ thoáng qua để suy ngược đạo đức; hãy xem sự nhất quán qua thời gian.",
        ),
        (
            "daxue-03-tam-quang-the-ban",
            "Chương 3 · Lòng rộng rãi giúp thân thể khoan thai",
            "大學 · 心廣體胖",
            "富潤屋，德潤身，心廣體胖",
            "Của cải làm sáng căn nhà, đức độ làm sáng con người, còn **tấm lòng rộng mở giúp thân thể thư giãn, sắc mặt dễ chịu** (*Khí sắc như vận*). Đây là lời mô tả thực tế về mối liên hệ giữa tâm lý thoải mái và cơ mặt nhẹ nhàng.",
            [
                ("德潤身", "修養顯於身", "Đức nhuận thân", "Nếp sống tử tế nâng đỡ toàn bộ dáng vẻ"),
                ("心廣", "心量開闊", "Tâm quảng", "Sự bao dung và bớt lo vụn làm giảm căng thẳng"),
                ("體胖", "身姿舒泰", "Thể bàn", "Cơ thể buông lỏng vai gáy, tư thế khoáng đạt"),
            ],
            "Chăm sóc nếp sống lành mạnh và tâm thế nhẹ nhàng mang lại hiệu quả tự nhiên hơn mọi mẹo tạo dáng.",
        ),
        (
            "daxue-04-nhat-nhat-tan",
            "Chương 4 · Đổi mới mỗi ngày qua thói quen nhỏ",
            "大學 · 苟日新",
            "苟日新，日日新，又日新",
            "Câu khắc trên chậu rửa của vua Thang nhắc trọn tinh thần *Mệnh là động từ*: diện mạo và khí chất **không phải bức tượng đóng băng** mà là hành trình làm mới bền bỉ từng ngày, từng tuần.",
            [
                ("日新", "每日更新", "Nhật tân", "Mỗi sáng là cơ hội điều chỉnh một thói quen nhỏ"),
                ("又日新", "持續精進", "Hựu nhật tân", "Kiên trì nhẹ nhàng không đứt quãng theo năm tháng"),
                ("新", "身心舒活", "Đổi mới", "Cảm giác tươi tỉnh từ giấc ngủ đủ và vận động đều"),
            ],
            "Không có kết luận nào khóa chặt tương lai của một người từ những đặc điểm bẩm sinh.",
        ),
        (
            "daxue-05-tam-bat-tai-yen",
            "Chương 5 · Tâm phân tán thì nhìn cũng bỏ sót",
            "大學 · 心不在焉",
            "心不在焉，視而不見，聽而不聞",
            "Câu đối thoại trực tiếp với *Joseph Jastrow (1900)* (#38): **khi đầu óc bận lo hoặc mang sẵn định kiến, mắt nhìn mà không thấy sự thật, tai nghe mà bỏ qua ngữ cảnh**. Mọi sai lầm khi xem tướng đều bắt nguồn từ định kiến của chính người nhìn.",
            [
                ("心不在", "分心成見", "Phân tâm", "Suy nghĩ lệch hướng khiến quan sát thiếu khách quan"),
                ("視不見", "忽略實情", "Thị bất kiến", "Chỉ chú ý chi tiết khớp với điều mình muốn tin"),
                ("聽不聞", "未聽脈絡", "Thính bất văn", "Bỏ qua hoàn cảnh mệt mỏi, ánh sáng hay lời giải thích"),
            ],
            "Trước khi tin một lời nhận xét về ngoại hình, hãy kiểm tra xem người nhìn có mang sẵn định kiến không.",
        ),
        (
            "daxue-06-tu-than-vi-ban",
            "Chương 6 · Mọi việc đều lấy việc rèn mình làm gốc",
            "大學 · 修身為本",
            "壹是皆以脩身爲本",
            "Lời kết gọn gàng cho cặp sách thứ **19**: dù đọc kinh điển Đông phương hay tâm lý thực nghiệm Tây phương, **trọng tâm vẫn là tự hiểu mình và chăm sóc hành vi thực tế** (*Tâm & Ngôn hành* trên mọi hình nét tĩnh).",
            [
                ("壹是", "一體皆然", "Nhất thị", "Nguyên tắc chung nhất áp dụng cho chính bản thân trước"),
                ("脩身", "自省鍛鍊", "Tu thân", "Giữ giấc ngủ, lời nói và thái độ nhất quán mỗi ngày"),
                ("為本", "根本所在", "Vi bản", "Lấy thực hành làm gốc thay cho lời đoán mò"),
            ],
            "Thực hành 7 ngày: mỗi tối ghi một việc nhỏ mình làm nhất quán giữa suy nghĩ và lời nói.",
        ),
    ]

    for slug, _, _, quote_zh, _, _, _ in chapters:
        needle = re.sub(r"\s+", "", quote_zh)
        assert needle in clean_src, f"Trích dẫn KHÔNG khớp nguyên văn Wikisource ở {slug}: {quote_zh}"

    md_parts = [
        "**Tác giả:** *Lễ Ký · Thiên thứ 42: Đại Học* (大學)",
        "",
        f"**Nguồn công cộng:** {SRC_READABLE_URL} (mã bản: {revid}) · Cặp đối chiếu thứ 19",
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

    title_vi = "Lễ Ký · Đại Học"
    subtitle = "Bản dịch chọn lọc 6 đoạn về tĩnh tâm quan sát, thành tâm và tự đổi mới mỗi ngày"
    author = "Lễ Ký (Kinh điển Nho gia · Song ngữ Hán–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi từ thiên Đại Học (Lễ Ký, thiên 42) về sự định tĩnh khi quan sát, "
            "tính chân thật lộ ra ngoài, tâm rộng thân khoan thai, thói quen đổi mới và tránh phân tâm định kiến."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "禮記·大學 (Li Ji — Da Xue)",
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

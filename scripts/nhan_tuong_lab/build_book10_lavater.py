#!/usr/bin/env python3
"""Biên soạn ấn phẩm lịch sử – phản biện thứ 10 thuộc phạm vi công cộng (trước năm 1912):
Lavater & Porta — The Pocket Lavater (1817, Project Gutenberg #57030).

- Góc nhìn: đối chiếu lịch sử tư tưởng châu Âu thế kỷ XVI–XVIII với cổ thư Á Đông và
  phản biện bằng khoa học biểu cảm hiện đại (Charles Bell 1844, Charles Darwin 1872, Galton 1892).
- Hỗ trợ `--src` hoặc tự tải từ Gutenberg #57030 khi chạy tái lập.
- Sinh `content.md`, `manifest.json`, `index_12_tang.json` (`strata12-v1`, 6 chuyên khảo),
  và PDF A5 `data/published/nhan-tuong-lavater-pocket-1817-v1.0.pdf` (1 chương/trang).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-lavater-pocket-1817-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-lavater-pocket-1817-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/lavater_57030.txt")
SRC_URL = "https://www.gutenberg.org/ebooks/57030"
SRC_RAW_URL = "https://www.gutenberg.org/cache/epub/57030/pg57030.txt"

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
    "negro",
    "kafir",
    "hindoo",
    "savage",
    "primitive",
    "lunatic",
    "idiot",
    "hottentot",
)

STOP_BOUNDARY = (
    "Khóa thứ bậc Hình < Khí < Thần < Tâm (Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành). "
    "Tư liệu lịch sử châu Âu phạm vi công cộng (Lavater & Porta, bản 1817, đọc kèm phản biện hiện đại); "
    "không coi nhận định hình thái cố định xưa là khoa học, không chấm điểm đẹp–xấu, không đoán "
    "tính cách/đạo đức/tuổi thọ từ gương mặt tĩnh và không lưu ảnh cá nhân."
)

AUTHOR_CTX = {
    "era_vi": "Thế kỷ XVI–XIX (bản New York 1817, Project Gutenberg #57030)",
    "authors_vi": "Johann Caspar Lavater (1741–1801), Giambattista della Porta (1535–1615) & trích dẫn Johann Gottfried Herder (1744–1803, trong Lời tựa)",
    "foundational_axioms_vi": "Nhân tướng châu Âu xưa mượn ẩn dụ thiên nhiên và hình thú để mô tả gương mặt — đọc phản biện để thấy giới hạn của định kiến ngoại hình.",
    "polemical_target_vi": "Ngộ nhận coi mọi phép quy nạp từ dáng mũi hay đường mặt tĩnh là khoa học tất định.",
}


def _resolve_src(cli_src: str | None) -> Path:
    path = Path(cli_src) if cli_src else SRC_TXT
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(SRC_RAW_URL, path)
    return path


def _extract_verbatim(body: str, needle: str, max_chars: int = 340) -> str:
    idx = body.find(needle)
    assert idx >= 0, f"Không tìm thấy trích đoạn gốc: {needle!r}"
    chunk = body[idx : idx + max_chars + 160].replace("_", "").replace("“", "").replace("”", "")
    chunk = re.sub(r"\s+", " ", chunk).strip()
    cut = chunk[:max_chars]
    ms = list(re.finditer(r"[.!?](?:\s|$)", cut))
    if ms and ms[-1].end() >= 80:
        cut = cut[: ms[-1].end()].strip()
    assert len(cut) >= 80, f"Trích đoạn quá ngắn ({len(cut)}): {needle!r}"
    assert cut[0].isupper(), f"Trích đoạn bị cắt đầu câu ({cut[:40]!r}): {needle!r}"
    assert cut[-1] in ".!?", f"Trích đoạn bị cắt giữa câu ({cut[-25:]!r}): {needle!r}"
    return cut


def _lex_table(rows: list[tuple[str, str, str, str]]) -> str:
    out = [
        "### Từ điển 4 cột (Châu Âu cổ ↔ Á Đông ↔ Thực chứng)",
        "| Khái niệm gốc | Nghĩa Việt | Song song Á Đông | Phản biện hiện đại |",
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
        "blockquote { font-size: 7.7pt; padding: 3.5pt 6.5pt; margin: 3.5pt 0; line-height: 1.35; }"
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
    parser = argparse.ArgumentParser(description="Biên soạn ấn phẩm phản biện lịch sử Lavater & Porta (1817).")
    parser.add_argument("--src", help="Đường dẫn tệp văn bản nguồn Gutenberg #57030.")
    args = parser.parse_args()

    b4.ROOT = ROOT
    b4.SVG_DIR = ROOT / "docs" / "nghien-cuu-nhan-tuong" / "hinh"
    _patch_compact_css()

    raw = _resolve_src(args.src).read_text(encoding="utf-8").replace("\r\n", "\n")
    i = raw.find("*** START OF")
    j = raw.find("*** END OF")
    assert i >= 0 and j > i
    body = re.sub(r"\s+", " ", raw[i:j])

    chapters = [
        (
            "lavater-01-preface-bias",
            "Chương 1 · Lời tựa: Vì sao con người hay đoán qua mặt?",
            "Preface · Universal Habit of Judging Appearances",
            _extract_verbatim(body, "Nothing is more common than to hear the study of physiognomy", 360),
            "Ngay câu mở đầu, Lavater nhận ra một nghịch lý tâm lý thú vị: ai cũng phản đối việc phán xét qua ngoại hình, nhưng trong đời thường **mọi người lại dễ bị ấn tượng đầu tiên dẫn dắt**. Điều đó lý giải chính xác vì sao chúng ta cần một khung kiểm chứng phản biện để **giảm thiên kiến**, thay vì nuôi dưỡng định kiến.",
            [
                ("First impression", "Ấn tượng đầu tiên", "Gần *Hình tĩnh* xếp thấp nhất trong 4 bậc", "Tâm lý học hiện đại gọi là hiệu ứng hào quang (*halo effect*)"),
                ("Reduced to science", "Thành khoa học", "Tách rõ văn hóa lịch sử và thực chứng", "Tướng tĩnh không đạt chuẩn kiểm nghiệm tái lập khoa học"),
                ("Mislead judgments", "Dẫn sai phán xét", "Trùng cảnh báo *Tuân Tử · Phi Tướng Thiên*", "Phán vội từ ảnh dễ tạo bất công trong tuyển dụng và giao tiếp"),
            ],
            "Đọc Lavater như một tấm gương soi lại thói quen phán xét vội vàng của tâm trí con người, không phải cẩm nang chấm điểm người khác.",
        ),
        (
            "lavater-02-forehead-metaphor",
            "Chương 2 · Vùng trán: Từ mỹ từ văn học đến giải phẫu cơ",
            "Herder (dẫn trong Preface) · On the Forehead",
            _extract_verbatim(body, "I can conceive no spectator to whom the forehead can appear uninteresting.", 260),
            "Triết gia Đức Johann Gottfried Herder (được Lavater dẫn trong Lời tựa bản 1817) ca ngợi vùng trán bằng văn chương lãng mạn thế kỷ XVIII (*nơi sự duyên dáng hay sấm sét tụ hội*), coi đó là nơi ý nghĩ hóa thành hành động (câu liền kề sau đoạn trích). Khi đặt cạnh **Charles Bell (1844)**, ta thấy sự thật giản dị hơn nhiều: vầng trán chỉ biến đổi vì cơ trán và cơ cau mày hoạt động theo ánh sáng, giấc ngủ và độ tập trung.",
            [
                ("Forehead", "Vùng trán (*Thượng đình*)", "Tương đương *Nam Nhạc* trong *Nhân Luân Phú*", "Vùng dễ lộ nếp nhăn mỏi mắt hoặc thói quen suy tư"),
                ("Thought into act", "Ý nghĩ hóa hành động", "Gần câu *hành vi nhất quán* ở tầng Tâm", "Hành động thật nằm ở việc làm bền bỉ, không ở độ cao trán"),
                ("Bare canvas", "Bề mặt không che", "Nơi ánh sáng chiếu rõ nhất trên khuôn mặt", "Chụp ngược sáng hoặc thiếu ngủ dễ làm trán tối sắc nhất thời"),
            ],
            "Trán cao hay thấp, rộng hay hẹp là biến thiên di truyền hoàn toàn bình thường — không dự báo trí thông minh hay địa vị xã hội.",
        ),
        (
            "lavater-03-nose-mountain",
            "Chương 3 · Sống mũi: Cùng ẩn dụ 'Ngọn núi' Đông – Tây",
            "Herder (dẫn trong Preface) · The Nose as a Mountain",
            _extract_verbatim(body, "The nose imparts solidity and unity to the whole countenance.", 240),
            "Một trùng hợp văn hóa kỳ thú giữa hai nửa địa cầu: **triết gia Đức Johann Gottfried Herder (được trích trong Lời tựa bản 1817) gọi sống mũi là 'ngọn núi chở che những thung lũng bên dưới'**, gần như trùng khít ẩn dụ ***Trung Nhạc Tung Sơn*** trong *Nhân Luân Đại Thống Phú* của Trung Hoa! Điều đó chứng minh cả hai nền văn hóa đều mượn địa lý để ghi nhớ trục giữa khuôn mặt.",
            [
                ("Mountain metaphor", "Ẩn dụ ngọn núi", "Song song hoàn hảo với *Trung Nhạc (Tung Sơn)*", "Ngôn ngữ hình tượng giúp dễ quan sát bố cục tổng thể"),
                ("Solidity & unity", "Tính vững & thống nhất", "Khớp *cân đối Tam Đình* trong *Ma Y*", "Không đo đơn lẻ mũi khi bỏ qua toàn bộ khuôn mặt"),
                ("Nostrils / Life inhaled", "Lỗ mũi & hơi thở", "Nối trực tiếp trục *Khí* (*Bell 1844*)", "Phập phồng cánh mũi chỉ cho biết nhịp thở ngay lúc đó"),
            ],
            "Nghiên cứu *Ward et al. (2018)* cho thấy chụp selfie gần (~30 cm) làm sống mũi nhìn rộng hơn khoảng 30% — tuyệt đối không phán đoán dáng mũi qua ảnh cận!",
        ),
        (
            "lavater-04-eyes-windows",
            "Chương 4 · Đôi mắt: 'Cửa sổ tâm hồn' & giới hạn tĩnh",
            "Herder (dẫn trong Preface) · Eyes as Windows of the Soul",
            _extract_verbatim(body, "The eyes, considered only as tangible objects, are by their form the windows of the soul", 210),
            "Câu nói nổi tiếng *đôi mắt là cửa sổ tâm hồn* bắt nhịp rất đẹp với *Băng Giám* chương 1 (*Thần tàng ư mục* — ánh mắt là nơi lắng của thần khí). Tuy nhiên, khoa học hiện đại nhắc rõ: mắt chỉ truyền tải cảm giác tỉnh táo hay mệt mỏi **theo từng thời điểm**, không hé lộ đạo đức hay vận mệnh cố định.",
            [
                ("Windows of the soul", "Cửa sổ tâm hồn", "Tương đương *Thần tàng ư mục* (*Băng Giám*)", "Giao tiếp mắt tự nhiên tăng thiện cảm, không đo lòng thiện/ác"),
                ("Light and life", "Ánh sáng & sinh lực", "Phản ánh giấc ngủ và sức khỏe nghỉ ngơi", "Thiếu ngủ đêm qua làm mắt lờ đờ tức thời, ngủ bù là sáng lại"),
                ("Globular shape", "Hình dáng nhãn cầu", "Sách xưa hay phân loại theo kích cỡ mắt", "Độ to nhỏ của mắt do di truyền và góc ống kính, không quyết định tài trí"),
            ],
            "Giữ ánh mắt thư thả khi lắng nghe là thói quen rèn luyện được — không nên gán nhãn cứng lên bất kỳ dáng mắt bẩm sinh nào.",
        ),
        (
            "lavater-05-words-mind",
            "Chương 5 · Lời nói là bức tranh của tâm",
            "Herder (dẫn trong Preface) · Words Are the Pictures of the Mind",
            _extract_verbatim(body, "Words are the pictures of the mind.", 145),
            "Lại thêm một câu danh ngôn xuyên lục địa: **Herder (được trích trong Lời tựa bản 1817) viết 'Lời nói là bức tranh của tâm'**, vang vọng đúng câu ***Ngôn giả tâm chi thanh*** trong *Nguyệt Ba Đỗng Trung Ký*! Rốt cuộc, cả phương Đông lẫn phương Tây đều quay về cùng một kết luận khôn ngoan: **muốn hiểu một người, hãy lắng nghe lời nói và nhìn việc làm thật**.",
            [
                ("Words as pictures", "Lời nói phản ánh tâm", "Khớp từng chữ với *Ngôn giả tâm chi thanh*", "Ngôn từ rõ ràng, tôn trọng cho thấy tư duy mạch lạc"),
                ("Host by the portal", "Xem cửa hiểu chủ", "Gần *Xuất Nạp Quan* trong nhân tướng cổ", "Khác biệt ở cách dùng lời lâu dài, không ở độ dày môi"),
                ("Endearing friendship", "Tình bằng hữu chân thành", "Tầng *Tâm & Ngôn hành* đứng đầu 4 bậc", "Quan sát sự giữ lời hứa quan trọng gấp bội mọi nét mặt"),
            ],
            "Chính tả gốc bản 1817 viết \"flaggon\" [sic] (hiện nay: flagon). Đoạn gốc ngay sau ba câu trích có nhận định chủ quan về chiếc cằm — bản biên tập dừng lại trước đoạn đó và phản biện mọi định kiến về môi/cằm.",
        ),
        (
            "lavater-06-porta-animal-critique",
            "Chương 6 · Porta & Phản biện lối ví người với hình thú",
            "Porta (1586) · Eagle-Beak Analogy — Critical Reading",
            _extract_verbatim(body, "According to Aristotle’s opinion on Physiognomy, he whose nose is curved", 300),
            "Phần phụ lục của Porta (1586) dẫn truyền thuyết gắn *mũi khoằm như mỏ đại bàng* với *lòng dũng cảm* — **hệt như lối ví hình Hổ, hình Hầu, hình Hùng trong *Ngọc Quản Chiếu Thần Cục* phương Đông!** Đọc song song hai bờ Đông – Tây giúp ta tỉnh táo nhận ra: **cả hai chỉ là phép ẩn dụ văn chương cổ đại**, hoàn toàn thiếu bằng chứng thực chứng.",
            [
                ("Brute analogy", "Ví người với loài vật", "Giống ẩn dụ hình thú trong *Ngọc Quản*", "Giá trị lịch sử văn học, không phải khoa học sinh học"),
                ("Beak of an eagle", "Mũi khoằm mỏ ưng", "Nhắc tới *ưng tị* trong sách tướng cũ", "Dáng mũi do di truyền gia đình, không đo lòng can đảm"),
                ("Authority of Loxus", "Dẫn uy tín người xưa", "Bẫy ngụy biện *viện dẫn cổ nhân* (*Tứ Khố Đề Yếu*)", "Uy tín cổ đại không thay thế được phép kiểm chứng độc lập"),
            ],
            "Đây là bài học khép lại trọn bộ 10 ấn phẩm của Viện Nhân Tướng Thực Chứng: trân trọng di sản cổ thư Đông – Tây, giữ vững khoa học thực chứng và **luôn đặt Tâm đức – Hành vi lên trên Hình tướng**.",
        ),
    ]

    md_parts = [
        "# The Pocket Lavater — Đọc Phản Biện Nhân Tướng Châu Âu (1817)",
        "",
        "> **Ấn phẩm thứ 10 · Phạm vi công cộng (trước năm 1912):** Tuyển biên song ngữ Anh–Việt 6 chương tiêu biểu từ *The Pocket Lavater; or, The Science of Physiognomy* (Lavater & Porta, bản New York 1817, Project Gutenberg `#57030`) nhằm **đối chiếu hai bờ Đông – Tây** và giúp người đọc nhận diện giới hạn của lối quy nạp hình thái cổ đại.",
        "",
        "> **Khép trọn kệ 10 ấn phẩm Đông – Tây:** 6 bộ cổ thư Á Đông + 3 công trình khoa học phương Tây (*Galton 1892 · Darwin 1872 · Bell 1844*) + 1 ấn phẩm lịch sử phản biện (*Lavater & Porta 1817*) — tất cả đều quy về trục ***Hình < Khí < Thần < Tâm***.",
        "",
    ]

    monos = []
    for slug, title_vi, title_en, en_quote, guide_vi, lex_rows, note_vi in chapters:
        md_parts.extend([
            f"## {title_vi}",
            f"- **Nguyên đề:** `{title_en}` · **Nguồn đối chiếu:** {SRC_URL}",
            "",
            f"> {en_quote}",
            "",
            f"**Dẫn đọc & Dịch ý tiếng Việt:** {guide_vi}",
            "",
            _lex_table(lex_rows),
            "",
            f"**Lưu ý đọc phản biện:** {note_vi}",
            "",
            f"**Giới hạn nhận thức:** {STOP_BOUNDARY}",
            "",
        ])
        monos.append({
            "slug": slug,
            "kind": "CLASSICAL_CHAPTER",
            "school": "nhan_tuong_hoc",
            "title_vi": title_vi,
            "title_zh": title_en,
            "primary_source_url": SRC_URL,
            "source_license_spdx": "PUBLIC-DOMAIN",
            "source_quote_zh": en_quote,
            "summary_vi": guide_vi,
            "epistemic_stop_boundary_vi": f"{STOP_BOUNDARY} {note_vi}",
            "author_context": AUTHOR_CTX,
        })

    md_text = "\n".join(md_parts).rstrip() + "\n"
    low_md = md_text.lower()
    for bad in FORBIDDEN_IN_PROSE:
        assert bad.lower() not in low_md, f"content.md còn lọt chuỗi cấm {bad!r}"

    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    (BOOK_DIR / "content.md").write_text(md_text, encoding="utf-8")

    plates = [
        ("thap-hinh-khi-than-tam.svg", "Tháp 4 bậc Hình < Khí < Thần < Tâm"),
        ("tam-dinh-ngu-quan.svg", "Sơ đồ Tam Đình & Ngũ Quan (tham chiếu đối chiếu)"),
    ]
    title_vi = "The Pocket Lavater — Đọc Phản Biện (1817)"
    author = "J. C. Lavater & G. della Porta · Project Gutenberg #57030"
    subtitle = "Song ngữ Anh–Việt 6 chương · Đối chiếu ẩn dụ Đông–Tây & tư duy phản biện"
    pages, nbytes = b4._render_book_pdf(title_vi, subtitle, author, md_text, plates, OUT_PDF)

    import fitz

    with fitz.open(OUT_PDF) as doc:
        full_text = "\n".join(pg.get_text("text") for pg in doc)
        for pno, pg in enumerate(doc, 1):
            for lnk in pg.get_links():
                assert not str(lnk.get("uri") or "").startswith("file://"), f"p.{pno} file://"
            for fnt in pg.get_fonts():
                assert "LastResort" not in str(fnt[3]), f"p.{pno} LastResort font"
    flat_text = re.sub(r"\s+", " ", full_text)
    low_pdf = flat_text.lower()
    for bad in FORBIDDEN_IN_PROSE:
        assert bad.lower() not in low_pdf, f"{PDF_FILENAME} còn lọt {bad!r}"
    assert flat_text.count("Dẫn đọc & Dịch ý tiếng Việt") == 6

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "The Pocket Lavater; or, The Science of Physiognomy (1817)",
        "author": author,
        "subject_id": "nhan_tuong",
        "school": "nhan_tuong_hoc",
        "language_orig": "en",
        "extractor": "lop_chu",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "published_pdf": f"data/published/{PDF_FILENAME}",
        "sources_http_200": [SRC_URL, SRC_RAW_URL],
        "monograph_count": 6,
        "total_pages": pages,
        "pdf_bytes": nbytes,
        "chars": len(md_text),
    }
    (BOOK_DIR / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    idx = {
        "book_id": BOOK_ID,
        "schema": "strata12-v1",
        "monograph_count": len(monos),
        "editorial_filter_note": "Đọc phản biện lịch sử tư tưởng châu Âu thế kỷ XVI–XVIII; đối chiếu trực tiếp với cổ thư Á Đông và bác bỏ mọi định kiến hình thú hay phán xét ngoại hình tĩnh.",
        "monographs": monos,
    }
    idx_text = json.dumps(idx, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    print(
        f"OK {BOOK_ID}: content={len(md_text.encode('utf-8'))}B | "
        f"index={len(idx_text.encode('utf-8'))}B ({len(monos)} monos) | "
        f"pdf={PDF_FILENAME} ({pages} A5 pages, {nbytes}B) | forbidden=0"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

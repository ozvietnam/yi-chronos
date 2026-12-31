#!/usr/bin/env python3
"""Biên soạn ấn phẩm khoa học thực nghiệm thứ 20 thuộc phạm vi công cộng (1859):
Alexander Bain (1818–1903) — *The Emotions and the Will* (London, 1859).

- Hoàn tất kệ sách cân xứng **20/20** (**10 Á Đông + 10 Phương Tây** trước năm 1912),
  đối chiếu trực tiếp với *Đại Đái Lễ Ký · Văn Vương Quan Nhân* (ấn phẩm #19) về biểu cảm,
  kiềm chế bản thân, hình thành thói quen và xây dựng nhân cách (*Tâm chuyển Tướng*).
- Đọc trực tiếp nguyên bản từ `/tmp/bain_1859.txt` (`archive.org/details/emotionsandwill02baingoog`,
  `possible-copyright-status: NOT_IN_COPYRIGHT`, năm 1859, không hạn chế truy cập).
- Giữ vững thứ bậc Hình < Khí < Thần < Tâm; không suy diễn bệnh lý hay định mệnh.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-alexander-bain-1859-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-alexander-bain-1859-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/bain_1859.txt")
SRC_URL = "https://archive.org/details/emotionsandwill02baingoog"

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
    "Tư liệu tâm lý học hành vi lịch sử phạm vi công cộng (Alexander Bain, London 1859, Internet Archive). "
    "Chỉ dùng để tự quan sát cảm xúc, thói quen và rèn sự tự chủ mỗi ngày — "
    "không thay thế tư vấn y khoa hay tâm lý lâm sàng, không phán định mệnh cố định."
)

AUTHOR_CTX = {
    "era_vi": "Thế kỷ XIX (London, 1859 · Internet Archive)",
    "authors_vi": "Alexander Bain (1818–1903) — nhà tâm lý học và triết gia người Scotland",
    "foundational_axioms_vi": "Cảm xúc lan tỏa ra toàn cơ thể và nét mặt theo từng khoảnh khắc; ngược lại, thói quen đạo đức và sự tự chủ được bồi đắp từng bước qua lặp lại có ý thức.",
    "polemical_target_vi": "Thói tin tính khí và diện mạo là số phận bất biến, phủ nhận vai trò của môi trường, kỷ luật bản thân và sự lặp lại hằng ngày.",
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
    return re.sub(r"\s+", " ", t).lower()


def main() -> int:
    raw = SRC_TXT.read_text(encoding="utf-8", errors="replace")
    norm_src = _norm_ws(raw)

    chapters = [
        (
            "bain-01-law-of-diffusion",
            "Chương 1 · Cảm xúc lan tỏa ra toàn cơ thể",
            "Part I · Law of Diffusion",
            "According as an impression is accompanied with Feeling, the aroused currents diffuse themselves freely over the brain, leading to a general agitation of the moving organs, as well as affecting the viscera.",
            "aroused currents diffuse themselves freely over the brain",
            "Bain đề xuất *Quy luật Lan tỏa*: mọi xúc cảm mạnh đều truyền đồng thời sang cơ mặt, tay chân, hơi thở và nội tạng. Đối chiếu với *Văn Vương Quan Nhân* (#19) và *Linh Khu* (#1), đây chính là gốc rễ vì sao **Khí sắc** (氣色) thay đổi cả diện mạo lẫn dáng đi chứ không gói gọn ở một đường nét lẻ.",
            [
                ("diffusion", "spread over organs", "Khí sắc · 氣色", "Cảm xúc lan rộng sang cơ mặt, hơi thở và cử chỉ"),
                ("moving organs", "muscular display", "Tình thái · 情態", "Chuyển động tự nhiên của vai, tay và dáng đứng"),
                ("viscera", "internal state", "Tạng phủ", "Trạng thái cơ thể bên trong chịu ảnh hưởng cảm xúc"),
            ],
            "Vì cả cơ thể cùng rung động theo cảm xúc, hãy nhìn tổng thể cử chỉ và sức khỏe thay vì soi riêng một nếp nhăn.",
        ),
        (
            "bain-02-limits-of-expression",
            "Chương 2 · Giới hạn biểu lộ trên cơ mặt",
            "Part I · Limitations of Diffusion",
            "A certain degree of emotional excitement is possible without the full and proper display, but not without the tendency in that direction.",
            "emotional excitement is possible without",
            "Một lưu ý khoa học đáng quý ngay từ năm 1859: **cảm xúc bên trong không phải lúc nào cũng hiện đủ ra khuôn mặt**. Người giữ kín biểu cảm vẫn có thể đang rất xúc động hoặc suy tư sâu — khớp hoàn toàn với lời cảnh báo của *Tâm Tướng Thiên* và *Văn Vương Quan Nhân* rằng không thể đoán lòng người chỉ từ nét mặt tĩnh.",
            [
                ("full display", "visible motion", "Ngoại hình tĩnh", "Dấu hiệu nhìn thấy được trên gương mặt lúc đó"),
                ("tendency", "subtle shift", "Thần ẩn", "Chuyển biến nhẹ kín đáo đòi hỏi quan sát lâu dài"),
                ("limitation", "threshold", "Giới hạn đọc ảnh", "Ảnh tĩnh dễ bỏ sót hoặc hiểu sai nội tâm thật"),
            ],
            "Không kết luận một người lạnh nhạt hay thiếu thiện chí chỉ vì họ ít lộ biểu cảm trên gương mặt.",
        ),
        (
            "bain-03-interpreting-countenance",
            "Chương 3 · Cách con người học đọc nét mặt",
            "Part I · Sympathy & Countenance",
            "Only by this circuitous method can we interpret changes of the countenance and complexion — the crimson blush, the pallor, the brightening or the suffusion.",
            "interpret changes of the countenance",
            "Bain giải thích rằng chúng ta hiểu đỏ mặt, tái mặt hay ánh mắt sáng lên **không phải nhờ bẩm sinh biết xem tướng**, mà nhờ **học qua trải nghiệm và sự đồng cảm** khi sống cùng người khác. Bởi vậy, muốn quan sát đúng một người, phải hiểu thói quen biểu lộ riêng của họ trong nhiều bối cảnh khác nhau.",
            [
                ("countenance", "face expression", "Dung mạo", "Tổng thể nét mặt trong lúc trò chuyện"),
                ("complexion", "blush or pallor", "Sắc diện", "Đỏ, tái hay tươi sáng tạm thời của da mặt"),
                ("sympathy", "shared learning", "Đồng cảm", "Năng lực hiểu cảm xúc qua trải nghiệm chung"),
            ],
            "Mỗi gia đình và nền văn hóa có mức biểu lộ cảm xúc khác nhau; tránh áp một khuôn mẫu duy nhất cho mọi người.",
        ),
        (
            "bain-04-self-control-strength",
            "Chương 4 · Sức mạnh của sự tự chủ",
            "Part I · Self-Control",
            "Thus it is, that what is termed self-control, prudential restraint, moral strength, consists in the intellectual permanency of the volitional element of our feelings.",
            "self-control, prudential restraint, moral strength",
            "Tâm điểm tư tưởng thực chứng: **sức mạnh tự chủ** không phải bẩm sinh lạnh lùng, mà là **khả năng giữ vững mục tiêu dài hạn trước cảm xúc nhất thời**. Khi biết tạm dừng, hít thở sâu và nhớ điều quan trọng nhất với mình, khí sắc và phong thái dần trở nên điềm đạm, vững vàng.",
            [
                ("self-control", "restraint", "Khắc kỷ · Tự chủ", "Giữ chừng mực lời nói và hành động khi xúc động"),
                ("moral strength", "steadiness", "Bản lĩnh", "Sự kiên định với nguyên tắc đúng đắn theo thời gian"),
                ("permanency", "consistency", "Hằng tâm", "Duy trì định hướng bền bỉ thay vì bốc đồng"),
            ],
            "Tự chủ là kỹ năng rèn được qua từng quyết định nhỏ, không phải món quà chỉ dành cho một vài kiểu người.",
        ),
        (
            "bain-05-growth-of-habit",
            "Chương 5 · Rèn thói quen qua lặp lại đều đặn",
            "Part II · Growth of Habit",
            "It is admitted that repetition sustained for a length of time is a sine qua non; there is not the same adequate recognition of the need of an initiative, so strong and so well managed.",
            "repetition sustained for a length of time",
            "Hai trụ cột tạo nên thói quen bền vững theo Bain: **khởi đầu rõ ràng** và **lặp lại đủ lâu**. Đây chính là cơ chế tâm lý hiện đại đằng sau triết lý *Tâm chuyển Tướng* và *Lộ trình tự rèn 7 ngày* của Viện Nhân Tướng: từng hành động nhỏ mỗi ngày tạo nên phong thái tự nhiên lâu dài.",
            [
                ("repetition", "sustained practice", "Tập thành thói quen", "Làm đều đặn mỗi ngày để thành phản xạ tự nhiên"),
                ("initiative", "strong start", "Lập chí", "Bước khởi đầu dứt khoát và dễ thực hiện ngay"),
                ("growth of habit", "gradual change", "Tâm chuyển Tướng", "Nếp sống đổi dần sẽ cải thiện thần thái rõ rệt"),
            ],
            "Đừng đặt mục tiêu quá lớn ngay hôm nay; chỉ cần giữ một thói quen 5 phút liên tục trong 7 ngày đầu tiên.",
        ),
        (
            "bain-06-moral-habits-character",
            "Chương 6 · Nhân cách được bồi đắp từng trận nhỏ",
            "Part II · Moral Habits",
            "The peculiarity of the moral habits, contradistinguishing them from the intellectual acquisitions, is the presence of two hostile powers, one to be gradually raised into the ascendant over the other.",
            "presence of two hostile powers",
            "Đoạn kết khép lại trọn vẹn **20 ấn phẩm Đông–Tây**: rèn nhân cách là **nâng dần thói quen tốt lên trên sự trì hoãn hoặc nóng nảy** từng bước một. Không có số phận nào khóa cứng bạn ở hôm qua — đúng tinh thần *Mệnh là động từ* và lời dạy giữ lời hứa nhỏ trong *Văn Vương Quan Nhân* (#19).",
            [
                ("moral habits", "character building", "Tu dưỡng", "Bồi đắp nếp sống ngay thẳng qua lựa chọn lặp lại"),
                ("ascendant", "gradual victory", "Tiến bộ dần", "Thói quen tốt vững mạnh hơn sau từng lần thực hành"),
                ("character", "lived pattern", "Nhân cách", "Dấu ấn đáng tin cậy nhất — đứng trên mọi hình tướng"),
            ],
            "Ghi nhận lại mỗi lần bạn chọn bình tĩnh thay vì phản ứng vội: đó chính là bằng chứng sống rõ nhất của sự trưởng thành.",
        ),
    ]

    for slug, _, _, quote_en, anchor, _, _, _ in chapters:
        assert quote_en.endswith("."), f"Trích dẫn chưa kết thúc trọn câu ở {slug}"
        assert _norm_ws(anchor) in norm_src, f"Neo nguyên văn KHÔNG khớp nguồn ở {slug}: {anchor}"
        for bad in FORBIDDEN_IN_PROSE:
            assert bad.lower() not in quote_en.lower(), f"Từ cấm trong trích dẫn {slug}: {bad}"

    md_parts = [
        "**Tác giả:** Alexander Bain (1818–1903)",
        "",
        "**Nguồn công cộng:** archive.org/details/emotionsandwill02baingoog (London 1859, không hạn chế bản quyền)",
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
        monographs.append({
            "slug": slug,
            "kind": "CLASSICAL_CHAPTER",
            "school": "nhan_tuong_hoc",
            "title_vi": title_vi,
            "title_zh": title_orig,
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

    title_vi = "Alexander Bain (1859) · Cảm Xúc & Tự Chủ"
    subtitle = "Bản dịch chọn lọc 6 đoạn cốt lõi về biểu cảm, thói quen & nhân cách"
    author = "Alexander Bain (London, 1859 · Song ngữ Anh–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi của Alexander Bain (1859) về quy luật lan tỏa cảm xúc, "
            "giới hạn đọc gương mặt, học cách đồng cảm, tự chủ, hình thành thói quen và bồi đắp nhân cách."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "The Emotions and the Will (London, 1859)",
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

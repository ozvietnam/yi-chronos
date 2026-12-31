#!/usr/bin/env python3
"""Biên soạn ấn phẩm khoa học thực nghiệm thứ 38 thuộc phạm vi công cộng (1900):
Joseph Jastrow (1863–1944) —
*Fact and Fable in Psychology* (Houghton, Mifflin & Co., 1900 · NOT_IN_COPYRIGHT).

- Hoàn tất cặp ấn phẩm thứ 19 (**19 Á Đông + 19 Phương Tây = 38**), đối chiếu trực tiếp
  với *Lễ Ký · Đại Học* (#37) về sai lệch quan sát khi thiếu sáng, thói quen diễn giải
  lệch hướng, cử động tay vô thức theo sự chú ý và cách niềm tin sai lan rộng.
- Đọc trực tiếp nguyên bản từ `/tmp/jastrow_1900.txt` (`archive.org/details/factfableinpsych00jastuoft`, HTTP 200).
- Giữ vững thứ bậc Hình < Khí < Thần < Tâm; 0 từ miệt thị TK 19, 0 suy đoán vận mệnh.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-jastrow-1900-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-jastrow-1900-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/jastrow_1900.txt")
SRC_URL = "https://archive.org/details/factfableinpsych00jastuoft"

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
    "kafir",
    "kaffir",
    "hindoo",
    "savage",
    "primitive",
    "hottentot",
    "eugenic",
    "imbecile",
    "moron",
    "slave",
    "harem",
)

STOP_BOUNDARY = (
    "Khóa thứ bậc Hình < Khí < Thần < Tâm (Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành). "
    "Tư liệu tâm lý học thực nghiệm lịch sử phạm vi công cộng (Joseph Jastrow, 1900, Internet Archive). "
    "Chỉ dùng để nhận diện sai lệch quan sát, ảnh hưởng của định kiến và kiểm chứng các tuyên bố thiếu bằng chứng — "
    "không thay thế chẩn đoán y khoa, không dùng để dán nhãn tính cách cố định từ một bức ảnh."
)

AUTHOR_CTX = {
    "era_vi": "Cuối thế kỷ XIX (Đại học Wisconsin, 1900 · NOT_IN_COPYRIGHT · Internet Archive)",
    "authors_vi": "Joseph Jastrow (1863–1944) — nhà tâm lý học thực nghiệm",
    "foundational_axioms_vi": "Ngộ nhận tâm lý sinh ra từ quan sát kém và lập luận lỗi do định kiến sẵn có; cần kiểm chứng bằng điều kiện đo rõ ràng.",
    "polemical_target_vi": "Các lời đoán mò dựa trên ấn tượng mơ hồ, điều kiện thiếu sáng và thói quen diễn giải cảm tính.",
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
    t = re.sub(r"\s+", " ", t)
    return t


def _squash_hyph(txt: str) -> str:
    return re.sub(r"-\s+", "", re.sub(r"\s+", " ", txt))


def main() -> int:
    raw = SRC_TXT.read_text(encoding="utf-8", errors="replace")
    norm_src = _squash_hyph(raw)

    chapters = [
        (
            "jastrow-01-defective-observation",
            "Chương 1 · Ngộ nhận do lập luận lỗi và định kiến",
            "Preface · Logic and Observation",
            "misconceptions in psychology, as in other realms, are as often the result of bad logic as of defective observation, and that both are apt to be called into being by inherent mental prepossessions.",
            "misconceptions in psychology, as in other realms, are as often the result of bad logic as of defective observation, and that both are apt to be called into being by inherent mental prepossessions.",
            "Jastrow mở đầu cuốn sách bằng lời cảnh báo sắc bén: **sai lầm không chỉ đến từ nhìn thiếu rõ mà còn từ suy luận vội dưới tác động của định kiến sẵn có**. Đối chiếu *Đại Học* (#37): biết dừng để tâm tĩnh (*Tri chỉ*) giúp ta tránh kết luận cảm tính.",
            [
                ("defective observation", "poor seeing", "Thị bất kiến", "Thu thập dữ kiện chưa đủ sáng hay thiếu bối cảnh"),
                ("bad logic", "flawed reasoning", "Sai suy diễn", "Nhảy từ một nét mặt thoáng qua sang phán đoán trọn đời"),
                ("prepossessions", "prior bias", "Tâm bất tại yên", "Định kiến sẵn có dẫn dắt cách người nhìn đọc dữ kiện"),
            ],
            "Kiểm tra điều kiện ánh sáng, góc máy và giả định cá nhân trước khi tin bất kỳ nhận xét tướng mạo nào.",
        ),
        (
            "jastrow-02-vague-impressions",
            "Chương 2 · Ảnh mờ làm nét chủ quan dễ nổi lên",
            "The Mind's Eye · Poor Conditions",
            "Whenever an impression is vague, or an observation made under poor conditions, this subjective element comes to the front. Darkness, fear, any strong emotion, any difficulty in perception reveal the same influence.",
            "Whenever an impression is vague, or an observation made under poor conditions, this subjective element comes to the front. Darkness, fear, any strong emotion, any difficulty in perception reveal the same influence.",
            "Bóng tối, lo âu hay bức ảnh mờ khiến **não tự lấp đầy khoảng trống bằng kỳ vọng chủ quan**. Do đó, một tấm ảnh ngược sáng hay chụp vội lúc mệt mỏi không bao giờ phản ánh đáng tin khí sắc nền (*Thời thái*).",
            [
                ("vague", "unclear input", "Mờ tối", "Tín hiệu yếu dễ tạo cảm giác nhận định thiếu chắc chắn"),
                ("subjective element", "inner fill-in", "Chủ quan", "Trí tưởng tượng của người nhìn tự điền vào chỗ thiếu"),
                ("poor conditions", "bad lighting", "Nghịch sáng", "Ánh đèn gắt, camera sát mặt làm biến dạng cảm nhận"),
            ],
            "Luôn đọc nét mặt dưới ánh sáng tự nhiên đều và tránh chụp khi vừa căng thẳng hay thiếu ngủ.",
        ),
        (
            "jastrow-03-interpretative-habits",
            "Chương 3 · Ống kính tách ảo giác và thói quen",
            "Psychology of Deception · Visual Habits",
            "the photographs do not show the essential illusion which the eyes seem to see, but which is really supplied by the fixed interpretative habits of the spectators.",
            "the photographs do not show the essential illusion which the eyes seem to see, but which is really supplied by the fixed interpretative habits of the spectators.",
            "Jastrow dẫn thí nghiệm chụp chuỗi ảnh nhanh: **nhiều ảo giác mà mắt tưởng thấy thực chất do thói quen diễn giải của người xem tự gắn thêm**. Khi đọc diện tướng hay chỉ tay cũng vậy, cần phân biệt dữ kiện thực với lời kể dân gian.",
            [
                ("illusion", "perceived trick", "Ảo tượng", "Ấn tượng sai lệch giữa dữ kiện thật và điều não nghĩ"),
                ("photographs", "neutral record", "Ghi nhận thật", "Hình ảnh giữ lại chi tiết không chịu định kiến kể chuyện"),
                ("interpretative habits", "fixed frames", "Quán tính nhìn", "Thói quen gắn nhãn cũ cản trở quan sát khách quan"),
            ],
            "Giữ tách bạch rõ ràng giữa đặc điểm đo được trên hình và lời bình mang tính truyền thống văn hóa.",
        ),
        (
            "jastrow-04-involuntary-attention",
            "Chương 4 · Cử động tay vô thức đi theo sự chú ý",
            "Involuntary Movements · Attention",
            "So striking and regular and so varied an involuntary movement, in conformity with changes in the direction of attention, one can expect to secure but seldom, and then only with a good subject.",
            "So striking and regular and so varied an involuntary movement, in conformity with changes in the direction of attention, one can expect to secure but seldom, and then only with a good subject.",
            "Trong thí nghiệm ghi nét vẽ tay khi chú ý đổi hướng, Jastrow cho thấy **cơ tay có thể khẽ dịch theo tâm trí mà chính chủ thể không hay biết**. Đây là bằng chứng thực nghiệm giải thích các hiện tượng xưa hay gán cho thần bí.",
            [
                ("involuntary", "unconscious drift", "Vô thức", "Chuyển động nhỏ xảy ra ngoài sự kiểm soát chủ ý"),
                ("direction of attention", "mental focus", "Chú ý", "Hướng suy nghĩ hiện tại tác động lên nét cơ tinh vi"),
                ("seldom", "rarely strong", "Hiếm rõ", "Không phải ai hay lúc nào cũng biểu lộ giống nhau"),
            ],
            "Đừng giải thích những cử động nhỏ ngẫu nhiên bằng lời đoán siêu nhiên khi chưa loại trừ phản xạ chú ý.",
        ),
        (
            "jastrow-05-false-beliefs",
            "Chương 5 · Hiểu cách niềm tin sai lệch lan truyền",
            "Psychical Research · Belief Spread",
            "the study of how false beliefs spread, of how deception proceeds, teems with points of psychological significance.",
            "the study of how false beliefs spread, of how deception proceeds, teems with points of psychological significance.",
            "Thay vì chế giễu chuyện xưa, Jastrow khuyên **nghiên cứu nghiêm túc cách ngộ nhận lan rộng** để hiểu tâm lý con người. Đó đúng là tinh thần bộ câu hỏi tự kiểm trên trang web: gỡ hiểu lầm bằng dữ kiện rõ ràng thay vì chê bai.",
            [
                ("false beliefs", "unverified claims", "Ngộ nhận", "Lời truyền miệng nghe hợp lý nhưng thiếu chứng cứ"),
                ("spread", "social diffusion", "Lan truyền", "Câu chuyện giàu cảm xúc dễ lan nhanh hơn sự thật khô"),
                ("significance", "learning value", "Giá trị học", "Giúp rèn tư duy phản biện bền vững hơn"),
            ],
            "Trước khi chia sẻ lời phán về hoa tay hay nốt ruồi, hãy tự hỏi nguồn đo gốc có kiểm chứng được không.",
        ),
        (
            "jastrow-06-logic-common-sense",
            "Chương 6 · Giữ lẽ thường trước cơn sốt cảm xúc",
            "Modern Occultism · Common Sense",
            "utterly consuming all inherent foundations of logic and common sense, in the white heat of the emotional interest with which they advance.",
            "utterly consuming all inherent foundations of logic and common sense, in the white heat of the emotional interest with which they advance.",
            "Lời khép sắc sảo cho cặp sách thứ **19**: sự tò mò quá nóng rất dễ làm lu mờ lẽ thường. Khi đọc cùng *Lễ Ký · Đại Học* (#37), ta có trọn đôi cánh: **tĩnh tâm ở bên trong, sáng suốt kiểm chứng ở bên ngoài** (*Tâm & Ngôn hành*).",
            [
                ("logic", "sound check", "Minh biện", "Kiểm tra nguyên nhân–kết quả trước khi tin"),
                ("common sense", "grounded judgment", "Lẽ thường", "Đối chiếu với trải nghiệm đời sống thực tế"),
                ("emotional interest", "heated curiosity", "Hiếu kỳ nóng", "Tâm lý muốn biết nhanh tương lai dễ bị dẫn dắt"),
            ],
            "Thực hành 7 ngày: trước một kết luận nghe rất hấp dẫn, dừng lại 10 giây kiểm nguồn và điều kiện áp dụng.",
        ),
    ]

    for slug, _, _, _, needle, _, _, _ in chapters:
        n_clean = _squash_hyph(needle)
        assert n_clean in norm_src, f"Trích dẫn KHÔNG khớp nguyên văn OCR ở {slug}: {n_clean}"

    md_parts = [
        "**Tác giả:** Joseph Jastrow (1863–1944) · *Fact and Fable in Psychology* (1900)",
        "",
        f"**Nguồn công cộng:** {SRC_URL} · Cặp đối chiếu thứ 19",
        "",
    ]
    monographs = []

    for slug, title_vi, title_en, quote_en, _, guide_vi, lex_rows, crit_vi in chapters:
        md_parts.extend([
            f"## {title_vi}",
            "",
            f"*Nguyên mục:* {title_en} · Nguồn: {SRC_URL}",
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
            "title_zh": title_en,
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

    title_vi = "Joseph Jastrow (1900) · Thực Chứng & Hoài Nghi"
    subtitle = "Bản dịch chọn lọc 6 đoạn về sai lệch quan sát, định kiến diễn giải và lẽ thường khoa học"
    author = "Joseph Jastrow (1900 · Song ngữ Anh–Việt)"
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
            "Tuyển chọn 6 đoạn thực chứng sạch từ Fact and Fable in Psychology (1900) về sai lệch "
            "quan sát, ánh sáng mờ, thói quen diễn giải, cử động chú ý vô thức và kiểm chứng niềm tin."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "Fact and Fable in Psychology (1900)",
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

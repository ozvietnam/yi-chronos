#!/usr/bin/env python3
"""Biên soạn ấn phẩm khoa học thực nghiệm thứ 32 thuộc phạm vi công cộng (1881):
William Benjamin Carpenter (1813–1885) — *Principles of Mental Physiology*
(London, 1881 · Creative Commons Public Domain Mark 1.0 · Internet Archive).

- Hoàn tất cặp ấn phẩm thứ 16 (**16 Á Đông + 16 Phương Tây = 32**), đối chiếu trực tiếp
  với *Tuân Tử · Tu Thân* (#31) về thói quen thần kinh, giới hạn ảnh phẳng,
  biểu cảm động vượt nét tĩnh, kiệt sức làm suy dáng điệu và giá trị của tự chủ.
- Đọc trực tiếp nguyên bản từ `/tmp/carpenter_1881.txt` (`archive.org/details/b28068026`, HTTP 200).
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

BOOK_ID = "nhan-tuong-carpenter-1881-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-carpenter-1881-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/carpenter_1881.txt")
SRC_URL = "https://archive.org/details/b28068026"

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
    "Tư liệu sinh lý học thần kinh lịch sử phạm vi công cộng (William B. Carpenter, 1881, Internet Archive). "
    "Chỉ dùng để hiểu giới hạn của ảnh phẳng, tính linh hoạt của thói quen, tác động của mệt mỏi và rèn luyện tự chủ — "
    "không thay thế chẩn đoán y khoa, không dùng để dán nhãn tính cách cố định từ một bức ảnh."
)

AUTHOR_CTX = {
    "era_vi": "Thế kỷ XIX (London, 1881 · Public Domain Mark 1.0 · Internet Archive)",
    "authors_vi": "William Benjamin Carpenter (1813–1885) — bác sĩ sinh lý học người Anh",
    "foundational_axioms_vi": "Hệ thần kinh định hình theo thói quen lặp lại; một bức ảnh phẳng luôn khiếm khuyết về chiều sâu và biểu cảm động quan trọng hơn nét mặt tĩnh.",
    "polemical_target_vi": "Cách quy giản cảm xúc thành đường nét cứng hoặc đánh giá bản chất con người khi đang kiệt sức.",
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
    return re.sub(r"\s+", " ", t)


def main() -> int:
    raw = SRC_TXT.read_text(encoding="utf-8", errors="replace")
    norm_src = _norm_ws(raw)

    chapters = [
        (
            "carpenter-01-picture-limits",
            "Chương 1 · Giới hạn vốn có của một bức ảnh phẳng",
            "Mental Physiology · Projection & Pictures",
            "Every picture must be essentially defective in some of the attributes of the original, as, for example, in the representation of the projection of objects",
            "Every picture must be essentially defective in some of the attributes of the original",
            "Carpenter nhấn mạnh giới hạn vật lý của ảnh hai chiều: **mọi bức hình đều thiếu hụt thuộc tính của nguyên bản, nhất là độ lồi lõm chiều sâu**. Vì thế một tấm ảnh đơn lẻ không thể đại diện trọn vẹn gương mặt thật.",
            [
                ("defective", "incomplete", "Hình tĩnh", "Thiếu chiều sâu và biến động sáng tối"),
                ("projection", "3D depth", "Khối diện", "Độ nổi không gian dễ méo khi chụp gần"),
                ("original", "living person", "Người thật", "Con người đang sống động luôn giàu thông tin hơn ảnh"),
            ],
            "Hãy luôn xem ảnh tĩnh chỉ là bản tham chiếu sơ bộ, tuyệt đối tránh chấm điểm nét mặt từ một góc chụp.",
        ),
        (
            "carpenter-02-expression-not-static",
            "Chương 2 · Biểu cảm không quy giản vào cơ tĩnh",
            "Mental Physiology · Emotion & Expression",
            "The faintest expression of Emotion in a tone, a look, or a touch, cannot be brought to any common measure, either with those Muscular contractions, or with those molecular changes in Nervous matter, which are the Physical causes of its manifestation.",
            "cannot be brought to any common measure, either with those Muscular contractions",
            "Một câu kết nối hiếm có sang *Hình < Khí < Thần < Tâm*: **nét cảm xúc mong manh trong giọng nói, ánh nhìn hay cái chạm không thể đo ngang bằng với vài co cơ hay biến đổi vật chất**. Tinh thần và bối cảnh luôn vượt lên trên phép đo thô.",
            [
                ("tone", "voice cue", "Thanh âm", "Sắc thái hơi thở và độ êm trong giọng nói"),
                ("look", "gaze cue", "Thần cốt", "Độ định và sự ấm áp của ánh mắt"),
                ("muscular", "body motion", "Tình thái", "Cử động cơ chỉ là bề nổi của cảm xúc bên trong"),
            ],
            "Không dùng một thông số hình học đơn lẻ để quy kết đạo đức hay mức độ chân thành của ai đó.",
        ),
        (
            "carpenter-03-habit-plasticity",
            "Chương 3 · Hệ thần kinh lớn lên theo thói quen",
            "Mental Physiology · Habit & Automatism",
            "The tendency of the Nervous system to grow to the mode in which it is habitually exercised.",
            "tendency of the Nervous system to grow to the mode in which it is habitually exercised",
            "Câu nói kinh điển của Carpenter đặt nền tảng cho khoa học rèn thói quen: **hệ thần kinh tự điều chỉnh theo đúng khuôn mẫu mà ta tập luyện hằng ngày**. Đối chiếu *Tuân Tử* (#31): *khuể bộ bất hưu*, từng bước nhỏ lặp lại làm dịu cả dáng đứng lẫn nét mặt.",
            [
                ("habitually", "by repetition", "Hằng thái", "Nếp lặp lại bền bỉ định hình phản ứng tự nhiên"),
                ("exercised", "practiced", "Tập dưỡng", "Thực hành đều đặn quan trọng hơn gắng sức một lần"),
                ("nervous system", "neural habit", "Thần khí", "Phản xạ cơ thể quen dần với nhịp điềm đạm"),
            ],
            "Thói quen thay đổi theo cả hai chiều; ta có thể chủ động tạo nếp ngủ nghỉ và thả lỏng mới bất cứ lúc nào.",
        ),
        (
            "carpenter-04-countenance-memory",
            "Chương 4 · Trí nhớ giữ biểu cảm hơn từng nét rời",
            "Mental Physiology · Memory of Countenance",
            "The expression of a countenance, which directly appeals to our Ideational consciousness, is much more distinctly recollected by most persons than the features.",
            "expression of a countenance, which directly appeals to our Ideational consciousness",
            "Carpenter quan sát hiện tượng quen thuộc trong đời sống: **ta nhớ rất lâu nét biểu cảm và thần thái của một gương mặt**, lâu hơn nhiều so với số đo mũi, cằm hay gò má rời rạc — đúng tinh thần *trọng Thần hơn Hình*.",
            [
                ("expression", "living mood", "Thần thái", "Dấu ấn sinh động gợi cảm giác gần gũi hay căng thẳng"),
                ("countenance", "whole face", "Dung quý chỉnh", "Tổng thể hài hòa của gương mặt khi giao tiếp"),
                ("features", "static parts", "Ngũ quan", "Đường nét riêng lẻ kém ý nghĩa khi tách khỏi toàn cục"),
            ],
            "Đừng bị cuốn vào so sánh từng chi tiết khuôn mặt; ấn tượng dài lâu đến từ cách bạn hiện diện và lắng nghe.",
        ),
        (
            "carpenter-05-fatigue-volition",
            "Chương 5 · Mệt mỏi làm suy giảm tư thế và tự chủ",
            "Mental Physiology · Fatigue & Effort",
            "With the increasing sense of fatigue, an increased effort becomes necessary ; and at last even the most determined Volition may find itself unable to evoke a respondent movement from the exhausted Muscles.",
            "With the increasing sense of fatigue, an increased effort becomes necessary",
            "Khi mệt mỏi tăng dần, **ngay cả ý chí vững nhất cũng khó giữ được cơ thể nhanh nhẹn và sắc mặt tươi tắn**. Kết nối trực tiếp với *Tuân Tử* (#31) *lao khuyến nhi dung mạo bất khô*: biết nghỉ ngơi đúng lúc là dấu hiệu của trí tuệ, không phải yếu đuối.",
            [
                ("fatigue", "body tiring", "Thời thái", "Cơn mỏi tạm thời làm sụp vai và đờ ánh mắt"),
                ("volition", "effortful will", "Chí lực", "Cố gồng khi cạn sức không hiệu quả bằng nghỉ đúng cách"),
                ("exhausted", "drained state", "Hao thần", "Cơ thể cần hồi phục trước khi đánh giá diện mạo"),
            ],
            "Tránh tự chụp ảnh hay nhận xét người khác vào cuối ngày kiệt sức hoặc sau đêm mất ngủ.",
        ),
        (
            "carpenter-06-self-control",
            "Chương 6 · Tự chủ là gốc của mọi rèn luyện",
            "Mental Physiology · Discipline & Self-Control",
            "The power of Self-control, which the most enlightened Writers of antiquity, and the most successful of modern Educators, concur in regarding as the most valuable result alike of Moral and of Intellectual discipline.",
            "concur in regarding as the most valuable result alike of Moral and of Intellectual discipline",
            "Lời khép trang trọng cho cặp sách thứ **16**: cả cổ học phương Đông lẫn giáo dục thực nghiệm phương Tây đều gặp nhau ở một điểm — **khả năng tự chủ điềm đạm** là thành quả quý nhất của rèn luyện tâm trí và thân thể (*Cương nhu* điều hòa).",
            [
                ("self-control", "calm command", "Tự chủ", "Làm chủ lời nói và phản ứng khi gặp áp lực"),
                ("discipline", "steady habit", "Tu dưỡng", "Sự đều đặn trong sinh hoạt và cách ứng xử"),
                ("antiquity", "classic wisdom", "Cổ học", "Điểm gặp gỡ giữa triết học xưa và thực nghiệm mới"),
            ],
            "Thực hành 7 ngày: dành 5 phút buổi tối nghỉ ngơi không màn hình để hệ thần kinh học lại nhịp thư giãn tự nhiên.",
        ),
    ]

    for slug, _, _, _, needle, _, _, _ in chapters:
        assert needle.lower() in norm_src.lower(), f"Trích dẫn KHÔNG khớp nguyên văn IA ở {slug}: {needle}"

    md_parts = [
        "**Tác giả:** *William Benjamin Carpenter* (1813–1885 · London, 1881)",
        "",
        f"**Nguồn công cộng:** {SRC_URL} (Creative Commons Public Domain Mark 1.0) · Cặp đối chiếu thứ 16",
        "",
    ]
    monographs = []

    for slug, title_vi, title_en, quote_en, _needle, guide_vi, lex_rows, crit_vi in chapters:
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

    title_vi = "William B. Carpenter (1881) · Sinh Lý Tinh Thần"
    subtitle = "Bản dịch chọn lọc 6 đoạn về giới hạn ảnh phẳng, thói quen và tự chủ"
    author = "William Benjamin Carpenter (1813–1885 · Song ngữ Anh–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi từ Principles of Mental Physiology (William B. Carpenter, 1881) "
            "về giới hạn ảnh phẳng, biểu cảm không quy giản vào cơ tĩnh, thói quen thần kinh, "
            "trí nhớ nét mặt, mệt mỏi và giá trị của tự chủ."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "Principles of Mental Physiology (London, 1881)",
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

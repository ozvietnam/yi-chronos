#!/usr/bin/env python3
"""Biên soạn ấn phẩm khoa học thực nghiệm thứ 36 thuộc phạm vi công cộng (1902):
Wilhelm Max Wundt (1832–1920) — *Outlines of Psychology*
(dịch: Charles Hubbard Judd, 1902 · NOT_IN_COPYRIGHT · Internet Archive).

- Hoàn tất cặp ấn phẩm thứ 18 (**18 Á Đông + 18 Phương Tây = 36**), đối chiếu trực tiếp
  với *Lễ Ký · Trung Dung* (#35) về mô hình cảm xúc 3 chiều (dễ chịu–khó chịu, sôi nổi–trầm lắng,
  căng thẳng–thư giãn), cử động biểu cảm vô thức, nhịp nhanh–chậm của cảm xúc và vòng phản hồi thân–tâm.
- Đọc trực tiếp nguyên bản từ `/tmp/wundt_1902.txt` (`archive.org/details/outlinesofpsycho00wunduoft`, HTTP 200).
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

BOOK_ID = "nhan-tuong-wundt-1902-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-wundt-1902-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/wundt_1902.txt")
SRC_URL = "https://archive.org/details/outlinesofpsycho00wunduoft"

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
    "Tư liệu tâm lý học thực nghiệm lịch sử phạm vi công cộng (Wilhelm Wundt, 1902, Internet Archive). "
    "Chỉ dùng để hiểu 3 chiều cảm xúc, cử động biểu cảm vô thức và vòng phản hồi cơ thể–tâm trạng — "
    "không thay thế chẩn đoán lâm sàng, không dùng để dán nhãn tính cách cố định từ một khoảnh khắc."
)

AUTHOR_CTX = {
    "era_vi": "Đầu thế kỷ XX (Leipzig / New York, 1902 · NOT_IN_COPYRIGHT · Internet Archive)",
    "authors_vi": "Wilhelm Max Wundt (1832–1920) — nhà tâm lý học thực nghiệm (bản dịch C. H. Judd)",
    "foundational_axioms_vi": "Mọi cảm nhận biến động trên 3 trục (dễ chịu–khó chịu, sôi nổi–trầm lắng, căng–giãn) và cử động cơ thể có thể khuếch đại ngược lại cảm xúc.",
    "polemical_target_vi": "Lối gán ghép đơn giản một nét mặt thoáng qua với một nhãn tính cách duy nhất.",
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
            "wundt-01-three-dimensions",
            "Chương 1 · Ba trục nền tảng của mọi cảm nhận",
            "§ 7 · Affective Feelings",
            "We call them the series of pleasurable and unpleasurable feelings, that of arousing and subduing (exciting and depressing) feelings, and finally that of feelings of strain and relaxation.",
            "pleasurable and unpleasurable feelings, that of arousing and subduing",
            "Wundt mở rộng cách nhìn cảm xúc từ một trục vui–buồn sang **ba chiều đồng thời**: dễ chịu–khó chịu, sôi nổi–trầm lắng, và căng thẳng–thư giãn. Đối chiếu *Trung Dung* (#35): thế cân bằng *Trung–Hòa* bao gồm cả độ thư giãn của cơ thể lẫn nhịp tâm.",
            [
                ("pleasurable", "pleasant tone", "Tình thái", "Cảm giác dễ chịu hay gợn khó chịu trước bối cảnh"),
                ("arousing", "alert energy", "Khí sắc như vận", "Độ tỉnh táo sôi nổi so với trạng thái lắng dịu"),
                ("relaxation", "easing tone", "Cương nhu", "Thả lỏng cơ hàm, vai và hơi thở sau căng thẳng"),
            ],
            "Vì sắc diện chịu tác động của cả 3 trục, một nét mặt căng chưa chắc là giận dữ — có thể chỉ là tập trung sâu.",
        ),
        (
            "wundt-02-flexible-mix",
            "Chương 2 · Không gò ép cảm xúc vào một khung cứng",
            "§ 7 · Multi-Dimensional Feeling",
            "Any concrete feeling may belong to all of these dimensions, or it may belong to only two, or even to only one of them.",
            "Any concrete feeling may belong to all of these dimensions, or it may belong to only two, or even to only one of them.",
            "Mỗi trạng thái đời thường đều là **tổ hợp linh hoạt** — có khi vừa hơi căng vừa phấn khởi, có khi lặng lẽ nhưng ấm áp. Đó là lý do tuyệt đối tránh dán một nhãn đơn giản lên gương mặt đang giao tiếp.",
            [
                ("concrete feeling", "real moment", "Thời thái", "Cảm nhận cụ thể tại một khoảnh khắc sống động"),
                ("dimensions", "axes", "Đa chiều", "Nhiều lớp đan xen thay vì trắng–đen đối lập"),
                ("belong", "blend into", "Giao hòa", "Sự pha trộn tự nhiên của đời sống nội tâm"),
            ],
            "Hãy hỏi thăm thẳng bối cảnh thay vì suy đoán từ một bức ảnh tĩnh.",
        ),
        (
            "wundt-03-mimetic-threshold",
            "Chương 3 · Nét mặt chỉ lộ rõ khi cảm xúc dâng lên",
            "§ 13 · Mimetic Movements",
            "The mimetic movements appear clearly only when the feelings pass into emotions",
            "The mimetic movements appear clearly only when the feelings pass into emotions",
            "Wundt nhắc rằng **cơ mặt biểu cảm chỉ hiện rõ khi cảm nhận đủ mạnh thành cơn xúc động**. Còn ở trạng thái nền yên ổn, gương mặt có thể rất ít biến động mà bên trong vẫn tỉnh táo và sâu sắc (*Bất động nhi kính* #35).",
            [
                ("mimetic", "facial shift", "Dung quý chỉnh", "Cử động nhỏ trên khóe mắt, chân mày và môi"),
                ("emotions", "strong wave", "Xúc động", "Đợt cảm xúc dâng nhanh trước biến cố cụ thể"),
                ("clearly", "visibly", "Biểu lộ", "Chỉ đọc được khi trạng thái vượt qua ngưỡng nền"),
            ],
            "Gương mặt điềm tĩnh ít biểu lộ không đồng nghĩa với lạnh lùng hay thiếu chân thành.",
        ),
        (
            "wundt-04-involuntary-expression",
            "Chương 4 · Cử động biểu cảm phần lớn là tự nhiên",
            "§ 13 · Symptomatic Movements",
            "As a rule they are entirely involuntary, being either reflexes following emotional excitations, or else impulsive acts prompted by the affective components of the emotion.",
            "entirely involuntary, being either reflexes following emotional excitations",
            "Phần lớn nét nhíu mày hay thở dài **diễn ra hoàn toàn tự động như phản xạ**, trước cả khi ta kịp cân nhắc. Bởi vậy không nên phán xét đạo đức của ai đó chỉ qua một phản xạ nhất thời.",
            [
                ("involuntary", "automatic", "Tự phát", "Phản ứng diễn ra nhanh ngoài chủ đích ý thức"),
                ("reflexes", "quick cue", "Hằng thái", "Phản xạ cơ thể quen thuộc khi gặp bất ngờ"),
                ("excitations", "arousal", "Khởi niệm", "Sự dâng lên ngắn của năng lượng thần kinh"),
            ],
            "Biết dừng một nhịp thở giúp ta nhận ra phản xạ tự động để phản hồi chín chắn hơn.",
        ),
        (
            "wundt-05-emotion-tempo",
            "Chương 5 · Nhịp nhanh–chậm định hình màu sắc cảm xúc",
            "§ 13 · Rapid and Sluggish Emotions",
            "It is the distinction between rapid and sluggish emotions, based upon the greater or less rapidity with which the increase or inhibition of the innervation appears.",
            "It is the distinction between rapid and sluggish emotions, based upon the greater or less rapidity",
            "Không chỉ cường độ, **tốc độ bùng lên và lắng xuống của cảm xúc** cũng làm mỗi người có phong thái khác nhau — người nhanh nhạy, người điềm đạm từ tốn. Cả hai nhịp đều quý khi được cân bằng đúng lúc (*Trung tiết* #35).",
            [
                ("rapid", "swift rise", "Tốc phát", "Phản ứng nhanh nhạy cần đi kèm sự kiểm soát nhịp"),
                ("sluggish", "slow wave", "Từ tốn", "Nhịp ổn định chậm rãi có lợi thế bền bỉ"),
                ("inhibition", "calming brake", "Tiết độ", "Khả năng hãm dịu cảm xúc đúng mức cần thiết"),
            ],
            "Không chấm điểm người phản ứng chậm hay nhanh; quan trọng là sự nhất quán trong hành động.",
        ),
        (
            "wundt-06-body-feedback",
            "Chương 6 · Phản hồi giữa thân thể và cảm xúc",
            "§ 13 · Physical Concomitants",
            "Both in natural and in voluntarily aroused emotions the physical concomitants have, besides their symptomatical significance, the important psychological attribute of being able to intensify the emotion.",
            "Both in natural and in voluntarily aroused emotions the physical concomitants have",
            "Lời khép tuyệt đẹp nối liền *Trung Dung* (#35) *động tắc biến, biến tắc hóa*: **biểu hiện cơ thể không chỉ phản ánh cảm xúc mà còn làm cảm xúc mạnh lên**. Giữ lưng ngay, hàm dịu và hơi thở đều chủ động đưa tâm trí trở về trạng thái bình an (*Thần cốt* vững vàng).",
            [
                ("concomitants", "body signs", "Thần cốt", "Hơi thở, dáng vai và nét mặt đi kèm nội tâm"),
                ("attribute", "property", "Thuộc tính", "Chức năng hai chiều giữa thân thể và tâm trạng"),
                ("intensify", "amplify", "Thần khí", "Cơ thể thả lỏng giúp làm dịu dần căng thẳng"),
            ],
            "Thực hành 7 ngày: khi thấy lo lắng, mở rộng vai nhẹ nhàng và thở ra chậm 3 nhịp để vòng phản hồi thân–tâm tự dịu lại.",
        ),
    ]

    for slug, _, _, _, needle, _, _, _ in chapters:
        assert needle.lower() in norm_src.lower(), f"Trích dẫn KHÔNG khớp nguyên văn IA ở {slug}: {needle}"

    md_parts = [
        "**Tác giả:** *Wilhelm Max Wundt* (1832–1920 · bản dịch C. H. Judd, 1902)",
        "",
        f"**Nguồn công cộng:** {SRC_URL} (NOT_IN_COPYRIGHT) · Cặp đối chiếu thứ 18",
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

    title_vi = "Wilhelm Wundt (1902) · Tâm Lý Học Cảm Xúc"
    subtitle = "Bản dịch chọn lọc 6 đoạn về 3 trục cảm nhận, biểu cảm tự nhiên & phản hồi thân–tâm"
    author = "Wilhelm Max Wundt (1832–1920 · Song ngữ Anh–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi từ Outlines of Psychology (Wilhelm Wundt, 1902) về 3 trục cảm nhận, "
            "cảm xúc đa chiều, cử động biểu cảm tự nhiên, nhịp nhanh–chậm và vòng phản hồi thân–tâm."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "Outlines of Psychology (Leipzig / New York, 1902)",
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

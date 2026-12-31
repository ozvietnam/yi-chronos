#!/usr/bin/env python3
"""Biên soạn ấn phẩm khoa học thực nghiệm thứ 28 thuộc phạm vi công cộng (1896):
Angelo Mosso (1846–1910) — *Fear* (London/New York/Bombay, 1896 · translated from
the 5th Italian edition by E. Lough and F. Kiesow).

- Hoàn tất cột mốc **28/28** (**14 Á Đông + 14 Phương Tây** trước năm 1912),
  đối chiếu trực tiếp với *Lễ Ký · Ngọc Tảo (Cửu Dung)* (#27) về biến thiên màu da
  do mạch máu, cơ mặt và nhịp thở, sự gần gũi giữa mắt và thần kinh, và giấc ngủ.
- Đọc trực tiếp nguyên bản từ `/tmp/mosso_1896.txt` (`archive.org/details/fearange00moss`,
  xuất bản năm 1896, NOT_IN_COPYRIGHT).
- Giữ vững thứ bậc Hình < Khí < Thần < Tâm; không chẩn đoán y khoa hay kết tội cảm xúc từ ảnh tĩnh.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-mosso-1896-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-mosso-1896-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/mosso_1896.txt")
SRC_URL = "https://archive.org/details/fearange00moss"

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
    "harem",
    "slave",
)

STOP_BOUNDARY = (
    "Khóa thứ bậc Hình < Khí < Thần < Tâm (Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành). "
    "Tư liệu sinh lý học lịch sử phạm vi công cộng (Angelo Mosso, 1896, Internet Archive). "
    "Chỉ dùng để hiểu cơ chế mạch máu da mặt, hơi thở và phản xạ cơ quanh mắt khi cảm xúc biến động — "
    "không thay thế chẩn đoán tim mạch hay tâm lý lâm sàng, không dán nhãn tính cách từ một ảnh tĩnh."
)

AUTHOR_CTX = {
    "era_vi": "Cuối thế kỷ XIX (Turin / London, 1896 · Internet Archive)",
    "authors_vi": "Angelo Mosso (1846–1910) — nhà sinh lý học người Ý",
    "foundational_axioms_vi": "Màu da mặt, nhịp thở, cơ quanh mắt và độ run phản xạ đều nhạy với mạch máu và hệ thần kinh tức thời, hoàn toàn biến thiên theo trạng thái.",
    "polemical_target_vi": "Thói gán màu sắc da mặt tái hay đỏ nhất thời thành dấu hiệu cố định của tính khí hay vận mệnh.",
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
            "mosso-01-sensitive-vessels",
            "Chương 1 · Vì sao sắc mặt dễ biến đổi nhất",
            "Chapter V · Pallor and Blushing",
            "The effects of the passions are far more evident on the countenance, with its blushing and sudden pallor, than elsewhere, because in no other part of the body are the blood-vessels so sensitive as in the face.",
            "in no other part of the body are the blood-vessels so sensitive as in the face",
            "Mosso mở ra lời giải sinh lý rất rõ cho khái niệm *khí sắc* trong *Băng Giám* và *Lễ Ký · Ngọc Tảo* (#27): **vi mạch dưới da mặt nhạy cảm hơn bất kỳ vùng nào khác trên cơ thể**, nên cảm xúc, thời tiết lạnh hay vận động nhẹ đều nhanh chóng làm da đỏ ửng hoặc tái đi chỉ trong vài giây.",
            [
                ("blood-vessels", "vascular network", "Huyết mạch", "Hệ vi mạch sát bề mặt da phản ứng rất nhanh"),
                ("blushing", "transient flush", "Hồng sắc", "Máu dồn lên tạm thời khi nóng, ngại ngùng hoặc gắng sức"),
                ("sudden pallor", "rapid constriction", "Bạch sắc", "Tái mặt ngắn hạn khi lạnh, đói hoặc giật mình"),
            ],
            "Vì vi mạch da mặt nhạy cảm, một tấm ảnh thiếu sáng hoặc chụp sau lúc leo cầu thang tuyệt đối không phản ánh sức khỏe dài hạn.",
        ),
        (
            "mosso-02-surface-contraction",
            "Chương 2 · Mạch máu co lại khi giật mình",
            "Chapter V · Vasoconstriction",
            "It is on this account that the vessels at the surface of the body contract, and we grow pale from fright or during violent emotion.",
            "the vessels at the surface of the body contract, and we grow pale",
            "Bằng dụng cụ đo lưu lượng máu do chính ông chế tạo, Mosso giải thích hiện tượng **mạch ngoài da co lại** khiến sắc mặt bệch đi khi sợ hãi hay xúc động mạnh. Đó là cơ chế tự bảo vệ bình thường của cơ thể, không phải dấu hiệu yếu đuối hay thiếu bản lĩnh.",
            [
                ("surface of the body", "peripheral skin", "Bì phu", "Lớp da ngoài nhạy với thay đổi nhiệt độ và áp lực"),
                ("contract", "brief narrowing", "Thu liễm", "Phản xạ co mạch tạm thời dồn năng lượng vào cơ quan chính"),
                ("violent emotion", "intense surge", "Kích động", "Trạng thái qua nhanh sau khi cơ thể ổn định hơi thở"),
            ],
            "Khi thấy ai đó hơi tái mặt lúc phát biểu trước đám đông, hãy nghĩ tới phản xạ sinh lý bình thường chứ đừng vội phán xét.",
        ),
        (
            "mosso-03-muscles-and-respiration",
            "Chương 3 · Cơ mặt và nhịp thở đi liền nhau",
            "Chapter VIII · Expression of the Face",
            "The effects of the passions are reflected principally in the muscles of the face and respiration.",
            "reflected principally in the muscles of the face and respiration",
            "Đây là câu nối trực tiếp đẹp nhất giữa *Mosso (1896)* và *Cửu dung* của *Lễ Ký* (#27): **tác động của cảm xúc hiện rõ nhất trên cả cơ mặt lẫn nhịp thở**. Do đó, điều tiết hơi thở êm sâu (*khí dung túc*) là cách tự nhiên và hiệu quả nhất để thả lỏng nét mặt đang căng cứng.",
            [
                ("muscles of the face", "facial tone", "Sắc dung", "Nhóm cơ quanh trán, mắt và hàm dễ giữ nét căng sau giờ làm"),
                ("respiration", "breathing cycle", "Khí dung", "Nhịp thở sâu và đều giúp dịu cả mạch lẫn cơ mặt"),
                ("reflected", "dynamic mirror", "Tình thái", "Nét mặt là tấm gương động của thể trạng ngay lúc đó"),
            ],
            "Thay vì cố gắng tạo vẻ mặt bình tĩnh trước ống kính, hãy thở chậm ra dài 6 giây để cơ mặt tự dịu lại.",
        ),
        (
            "mosso-04-eyes-proximity",
            "Chương 4 · Đôi mắt phản chiếu nhanh nhất",
            "Chapter VIII · Eyes & Nervous Ease",
            "The proximity of the muscles of the face, and especially of the eyes, to the brain renders the nervous discharges easier.",
            "especially of the eyes, to the brain renders the nervous discharges easier",
            "Cùng góc nhìn với *Mạnh Tử* (#23) và *Darwin (1872)*, Mosso nhấn mạnh **các cơ quanh mắt nằm gần trung tâm thần kinh**, nên dễ nhạy theo sự tỉnh táo hoặc mệt mỏi hơn nhiều nhóm cơ khác. Lời khuyên *mục dung đoan* của *Lễ Ký* (#27) nhắc ta cho đôi mắt thời gian nghỉ ngơi thật sự.",
            [
                ("proximity", "close pathway", "Thần mạch", "Đường liên hệ ngắn giữa trung tâm thần kinh và cơ quanh mắt"),
                ("eyes", "gaze clarity", "Mục dung", "Đôi mắt nhạy với ánh sáng màn hình và sự thiếu ngủ"),
                ("nervous discharges", "reflex signal", "Phản xạ", "Chuyển động mắt thay đổi từng giây theo sự tập trung"),
            ],
            "Đừng bao giờ suy đoán thiện ác hay trí tuệ từ nheo mắt trong ảnh ngoài trời nắng hoặc ảnh chụp sau đêm làm việc khuya.",
        ),
        (
            "mosso-05-sleep-and-breathing",
            "Chương 5 · Giấc ngủ và cảm giác tức ngực",
            "Chapter VI · Respiration & Sleep",
            "These studies of mine of the respiration in sleeping and waking man make us understand more readily the signification of oppression during emotion.",
            "the respiration in sleeping and waking man make us understand more readily",
            "So sánh nhịp thở khi ngủ và khi thức, Mosso chỉ ra **cảm giác nghẹn nhẹ ở ngực khi lo lắng** bắt nguồn từ sự rối nhịp hô hấp — dễ nhầm với bệnh lý nếu không bình tĩnh theo dõi. Ngủ đủ giấc giữ cho hơi thở và sắc mặt (*ngọc sắc*) phục hồi nhẹ nhàng mỗi sáng.",
            [
                ("sleeping and waking", "rest cycle", "Miên tỉnh", "Sự luân phiên đều đặn giúp phục hồi nhịp thở và thần khí"),
                ("oppression", "chest tightness", "Ức muộn", "Cảm giác hơi nặng ngực thoáng qua khi quá căng thẳng"),
                ("understand", "calm awareness", "Tự quán", "Quan sát bình tĩnh thay vì tự hoảng sợ quá mức"),
            ],
            "Tài liệu này mang tính lịch sử; nếu có cảm giác đau tức ngực hoặc khó thở kéo dài, luôn thăm khám bác sĩ chuyên khoa.",
        ),
        (
            "mosso-06-complex-expression",
            "Chương 6 · Biểu cảm luôn đa chiều và phức tạp",
            "Chapter IX · Physiognomy Limits",
            "These experiments show that Herbert Spencer's hypothesis is correct ; but we shall presently see that the matter is exceedingly complicated, and that we must take into account other factors no less important in the expression of the face.",
            "we must take into account other factors no less important in the expression of the face",
            "Chính nhà thực nghiệm lão luyện người Ý kết luận đầy khiêm tốn: **biểu cảm gương mặt cực kỳ phức tạp và không bao giờ quy gọn vào một nguyên nhân đơn lẻ**. Khép lại **28/28 ấn phẩm (14 Đông · 14 Tây)**, thông điệp nhất quán là: **đọc bối cảnh trước, nhìn nhịp sống dài hạn sau, và giữ sự tôn trọng với mọi con người.**",
            [
                ("exceedingly complicated", "multi-factor", "Đa tầng", "Mỗi nét mặt chịu ảnh hưởng của ánh sáng, sức khỏe và văn hóa"),
                ("other factors", "context cues", "Hoàn cảnh", "Câu chuyện thực tế luôn quan trọng hơn một khung hình"),
                ("self-care", "daily rhythm", "Dưỡng thần", "Giữ nhịp ăn ngủ và thở chậm giúp sắc diện ổn định tự nhiên"),
            ],
            "Thực hành 7 ngày: nghỉ mắt 5 phút sau mỗi giờ làm việc, giảm ánh sáng xanh trước khi ngủ và tự soi lại nếp thở khi cảm thấy vội.",
        ),
    ]

    for slug, _, _, quote_en, anchor, _, _, _ in chapters:
        assert anchor in norm_src, f"Anchor KHÔNG khớp nguyên văn Mosso 1896 ở {slug}: {anchor!r}"
        assert quote_en in norm_src, f"Trích dẫn KHÔNG khớp nguyên văn Mosso 1896 ở {slug}: {quote_en!r}"

    md_parts = [
        "**Tác giả:** *Angelo Mosso (1846–1910)* · Turin / London, 1896",
        "",
        f"**Nguồn công cộng:** {SRC_URL} (bản dịch tiếng Anh 1896) · Đối chiếu *Lễ Ký · Ngọc Tảo* (#27)",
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

    title_vi = "Angelo Mosso (1896) · Sinh Lý Cảm Xúc"
    subtitle = "Bản dịch chọn lọc 6 đoạn về vi mạch da mặt, hơi thở, ánh mắt & giấc ngủ"
    author = "Angelo Mosso (1846–1910 · Song ngữ Anh–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi từ Fear (Angelo Mosso, 1896) về độ nhạy vi mạch da mặt, "
            "co mạch khi xúc động, liên hệ cơ mặt–hô hấp, cơ quanh mắt, giấc ngủ và tính đa chiều biểu cảm."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "Fear (1896 · Translated by E. Lough & F. Kiesow)",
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

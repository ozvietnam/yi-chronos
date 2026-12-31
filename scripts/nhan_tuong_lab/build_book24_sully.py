#!/usr/bin/env python3
"""Biên soạn ấn phẩm khoa học thực nghiệm thứ 24 thuộc phạm vi công cộng (1902):
James Sully (1842–1923) — *An Essay on Laughter* (London, 1902).

- Hoàn tất cột mốc tròn **24/24** (**12 Á Đông + 12 Phương Tây** trước năm 1912),
  đối chiếu trực tiếp với *Mạnh Tử · Ly Lâu Thượng* (ấn phẩm #23) về ánh mắt sáng rõ,
  nụ cười thật, tiếng cười do căng thẳng thần kinh và tính xã hội của tiếng cười.
- Đọc trực tiếp nguyên bản từ `/tmp/sully_1902.txt` (`archive.org/details/cu31924028924888`,
  xuất bản năm 1902, phạm vi công cộng trước 1912).
- Giữ vững thứ bậc Hình < Khí < Thần < Tâm; không phán đạo đức hay bệnh lý từ nụ cười tĩnh.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-james-sully-1902-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-james-sully-1902-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/sully_1902.txt")
SRC_URL = "https://archive.org/details/cu31924028924888"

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
)

STOP_BOUNDARY = (
    "Khóa thứ bậc Hình < Khí < Thần < Tâm (Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành). "
    "Tư liệu tâm lý học thực nghiệm lịch sử phạm vi công cộng (James Sully, London 1902, Internet Archive). "
    "Chỉ dùng để hiểu cơ chế sinh lý và vai trò xã hội của nụ cười, ánh mắt và tiếng cười — "
    "không thay thế chẩn đoán y khoa hay tâm lý lâm sàng, không kết tội cảm xúc từ một ảnh tĩnh."
)

AUTHOR_CTX = {
    "era_vi": "Đầu thế kỷ XX (London, 1902 · Internet Archive)",
    "authors_vi": "James Sully (1842–1923) — nhà tâm lý học người Anh",
    "foundational_axioms_vi": "Nụ cười và tiếng cười vừa là phản xạ hô hấp – cơ mặt vừa là tín hiệu giao tiếp xã hội, chịu ảnh hưởng mạnh bởi tâm trạng và hoàn cảnh.",
    "polemical_target_vi": "Cách giải thích đơn giản hóa mọi tiếng cười đều là vui thật hay đoán lòng người chỉ từ khóe miệng trên ảnh tĩnh.",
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
            "sully-01-eye-sparkle",
            "Chương 1 · Ánh mắt sáng khi cười",
            "Chapter II · Physiology of Smiling",
            "The increased brightness of the eyes is probably the effect of their tenseness, due to the contraction of the adjacent muscles and the pressure of the raised cheek",
            "The increased brightness of the eyes is probably the effect of their tenseness",
            "Sully dẫn trực tiếp *Darwin (1872)* để giải thích hiện tượng **ánh mắt sáng long lanh khi cười**: đó là kết quả phối hợp của các cơ quanh mắt và gò má nâng nhẹ cùng tuần hoàn tại chỗ. Đặt cạnh *Mạnh Tử · Ly Lâu Thượng* (#23), nét *mâu tử liễu yên* hoàn toàn có cơ sở sinh lý rõ ràng — nhưng vẫn đổi liên tục theo ánh sáng và giấc ngủ.",
            [
                ("brightness of the eyes", "muscular tension", "Mâu tử · 眸子", "Ánh sáng mắt thay đổi khi cơ quanh mắt và má cùng cử động"),
                ("raised cheek", "orbicular lift", "Thần thái · 神態", "Vẻ tươi tắn tự nhiên cần nhìn trọn khuôn mặt động"),
                ("circulation", "local warmth", "Khí sắc · 氣色", "Sắc mặt và ánh mắt nhạy với nghỉ ngơi và ánh sáng"),
            ],
            "Không kết luận một người mệt mỏi hay kém trung thực chỉ vì ánh mắt trong ảnh thiếu ánh sáng phản chiếu.",
        ),
        (
            "sully-02-bodily-act",
            "Chương 2 · Tiếng cười là hành động toàn thân",
            "Chapter II · Lungs & Diaphragm",
            "laughter is a bodily act, and not fear to allude to such unmetaphysical entities as lung and diaphragm",
            "laughter is a bodily act, and not fear to allude to such unmetaphysical entities",
            "Giống *Charles Bell (1844)* (#10) và *Helmholtz (1895)* (#18), Sully nhấn mạnh **tiếng cười là một động tác cơ thể thực thụ gắn chặt phổi và cơ hoành**. Nó nối trực tiếp nhịp thở (*Khí*) với giọng nói (*Thanh*) và nét mặt (*Hình*), lý giải vì sao một trận cười thoải mái giúp thư giãn cơ thể rõ rệt.",
            [
                ("bodily act", "whole organism", "Khí động", "Tiếng cười huy động toàn bộ cơ hô hấp, vai và mặt"),
                ("lung and diaphragm", "respiratory pump", "Đan điền & phổi", "Nhịp cơ hoành đều tạo âm vang ấm áp, dễ chịu"),
                ("gentle shakings", "rhythmic release", "Thư giãn khí", "Giải tỏa bớt căng cơ sau lúc lo lắng kéo dài"),
            ],
            "Đừng tách rời tiếng cười khỏi nhịp thở và thể trạng chung khi lắng nghe giọng nói của mình hoặc người khác.",
        ),
        (
            "sully-03-smile-contrast",
            "Chương 3 · Ranh giới rõ giữa cười và khóc",
            "Chapter II · Expressive Function",
            "It forms, in respect of certain of its features at least, a marked contrast to the expression of opposite feelings.",
            "a marked contrast to the expression of opposite feelings",
            "Sully chỉ ra nụ cười có nhiều nhóm cơ đối lập rõ rệt với biểu cảm khóc — đúng như *Duchenne (1862)* (#14) từng mô tả — nhưng cũng nhắc luôn **cả hai đều có thể đi kèm giọt nước mắt hay rãnh mũi–má sâu**. Vì thế, không bao giờ dựa vào một nếp gấp duy nhất trên mặt để suy cảm xúc.",
            [
                ("marked contrast", "opposing muscles", "Đối lập biểu cảm", "Nụ cười và nước mắt dùng nhóm cơ khác nhau nhưng có vùng giao"),
                ("opposite feelings", "grief vs joy", "Tình thái · 情態", "Trạng thái đối nghịch đôi khi tạo dấu vết giống nhau"),
                ("facial features", "temporary fold", "Pháp lệnh văn", "Nếp mũi–má không thể tự chứng minh vui hay buồn"),
            ],
            "Đọc biểu cảm cần nhìn trọn bối cảnh câu chuyện, không bao giờ dừng lại ở một đường rãnh trên má.",
        ),
        (
            "sully-04-nervous-laughter",
            "Chương 4 · Tiếng cười do căng thẳng thần kinh",
            "Chapter III · Nervous Laughter",
            "a person laughs during a state of high emotional tension. I propose to speak of such seemingly uncaused reactions as nervous laughter.",
            "I propose to speak of such seemingly uncaused reactions as nervous laughter",
            "Phát hiện thực nghiệm cực kỳ hữu ích: **không phải lúc nào tiếng cười cũng báo hiệu niềm vui**. Khi căng thẳng cao độ hoặc vừa thoát khỏi nỗi sợ bất ngờ, con người dễ bật ra *tiếng cười thần kinh* để giải tỏa áp lực — khớp trực tiếp với lời nhắc *thanh âm tiếu mạo* của *Mạnh Tử* (#23).",
            [
                ("emotional tension", "acute stress", "Căng thẳng nội tâm", "Áp lực bất ngờ khiến phản xạ mặt và giọng lệch khỏi cảm xúc"),
                ("nervous laughter", "relief outburst", "Cười gượng giải tỏa", "Phản ứng bình thường sau khoảnh khắc giật mình hay ngại ngùng"),
                ("context check", "listen deeper", "Quan sát bối cảnh", "Cần lắng nghe và hỏi han nhẹ nhàng thay vì suy diễn"),
            ],
            "Nếu ai đó cười trong tình huống nghiêm túc, hãy cân nhắc khả năng họ đang lo lắng chứ đừng vội trách vô tâm.",
        ),
        (
            "sully-05-social-character",
            "Chương 5 · Tiếng cười là cầu nối xã hội",
            "Chapter I · Social Scope",
            "The common directions of our laughter attest its social character and illustrate how it has insinuated itself into the many movements of social life.",
            "The common directions of our laughter attest its social character",
            "Ngay từ chương mở đầu, Sully khẳng định **tiếng cười mang bản chất xã hội sâu sắc**: con người hiếm khi cười chỉ cho riêng mình, mà dùng nụ cười để sẻ chia, giảm khoảng cách và giữ nhịp hài hòa trong tập thể. Nối sang *Théodule Ribot (1897)* (#22), nụ cười là nhịp cầu đồng cảm hơn là công cụ chấm điểm.",
            [
                ("social character", "shared bond", "Giao cảm xã hội", "Nụ cười gắn kết cộng đồng và làm dịu bầu không khí"),
                ("social life", "shared context", "Hòa hợp tập thể", "Mỗi nền văn hóa có chuẩn mực cười và giữ lễ khác nhau"),
                ("sympathy", "warm bridge", "Đồng cảm", "Lắng nghe chân thành quý hơn nụ cười xã giao"),
            ],
            "Nét mặt thân thiện mang lại thiện cảm ban đầu, nhưng niềm tin bền vững luôn cần sự giữ lời và tôn trọng lâu dài.",
        ),
        (
            "sully-06-pleasurable-mood",
            "Chương 6 · Tâm trạng và sắc thái tiếng cười",
            "Chapter III · Subjective Condition",
            "the great subjective condition of the laughter of tickling is that the child's mind be in \"a pleasurable condition,\" the state of mind which welcomes fun in all its forms.",
            "the great subjective condition of the laughter of tickling",
            "Dẫn lại *Darwin*, Sully nhắc rằng **cùng một kích thích bên ngoài nhưng phản ứng sẽ khác hẳn tùy tâm trạng bên trong đang an vui hay lo âu**. Hoàn tất trọn bộ **24 ấn phẩm (12 Đông · 12 Tây)**, kết luận xuyên suốt cả hai bờ Đông–Tây quy tụ về một câu: **Tâm an thì sắc diện và giọng cười mới tự nhiên sáng tỏ.**",
            [
                ("subjective condition", "inner readiness", "Tâm thế bên trong", "Trạng thái tinh thần định hình cách cơ thể phản ứng"),
                ("pleasurable condition", "calm openness", "Tâm an", "Cảm giác an toàn giúp biểu cảm thư thái và chân thật"),
                ("self-cultivation", "steady habit", "Tâm chuyển Tướng", "Bồi đắp giấc ngủ, hơi thở và sự chân thành mỗi ngày"),
            ],
            "Thực hành 7 ngày: giữ môi trường nghỉ ngơi yên tĩnh và lắng nghe cảm xúc thật của mình trước khi góp mặt vào cuộc trò chuyện dài.",
        ),
    ]

    for slug, _, _, quote_en, anchor, _, _, _ in chapters:
        assert anchor in norm_src, f"Anchor KHÔNG khớp nguyên văn Sully 1902 ở {slug}: {anchor!r}"
        assert quote_en in norm_src, f"Trích dẫn KHÔNG khớp nguyên văn Sully 1902 ở {slug}: {quote_en!r}"

    md_parts = [
        "**Tác giả:** *James Sully (1842–1923)* · London, 1902",
        "",
        f"**Nguồn công cộng:** {SRC_URL} (bản xuất bản 1902 trước năm 1912) · Đối chiếu *Mạnh Tử · Ly Lâu Thượng* (#23)",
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

    title_vi = "James Sully (1902) · Tâm Lý Học Tiếng Cười"
    subtitle = "Bản dịch chọn lọc 6 đoạn về ánh mắt sáng, nụ cười, cơ hoành & tiếng cười căng thẳng"
    author = "James Sully (1842–1923 · Song ngữ Anh–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi từ An Essay on Laughter (James Sully, 1902) về ánh mắt sáng khi cười, "
            "cơ chế hô hấp toàn thân, ranh giới cười–khóc, tiếng cười thần kinh và vai trò xã hội của nụ cười."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "An Essay on Laughter (1902)",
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

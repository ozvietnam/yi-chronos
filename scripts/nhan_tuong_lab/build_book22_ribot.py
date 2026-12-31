#!/usr/bin/env python3
"""Biên soạn ấn phẩm khoa học thực nghiệm thứ 22 thuộc phạm vi công cộng (1897):
Théodule Armand Ribot (1839–1916) — *The Psychology of the Emotions* (London / New York, 1897).

- Hoàn tất cặp ấn phẩm thứ 11 (**11 Á Đông + 11 Phương Tây = 22/22**), đối chiếu trực tiếp
  với *Trang Tử · Đức Sung Phù* (ấn phẩm #21) về đời sống nội tâm, sự đồng cảm và nhân cách
  vượt lên trên lớp vỏ hình hài bên ngoài.
- Đọc trực tiếp nguyên bản từ `/tmp/ribot_1897.txt` (`archive.org/details/psychologyofemot00ribouoft`,
  `possible-copyright-status: NOT_IN_COPYRIGHT`, năm 1897, không hạn chế truy cập).
- Tổng hợp trực tiếp cả 4 nhà nghiên cứu Tây phương trước đó trong kệ sách:
  Lavater (1817), Charles Bell (1844), Duchenne (1862), Mantegazza (1890) và Darwin (1872),
  cùng Alexander Bain (1859).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-ribot-1897-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-ribot-1897-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/ribot_1897.txt")
SRC_URL = "https://archive.org/details/psychologyofemot00ribouoft"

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
    "Tư liệu tâm lý học thực nghiệm lịch sử phạm vi công cộng (Théodule Ribot, 1897, Internet Archive). "
    "Chỉ dùng để tự quan sát đời sống cảm xúc, sự đồng cảm và tính nhất quán của nhân cách — "
    "không thay thế chẩn đoán y khoa hay tâm lý lâm sàng, không dán nhãn định mệnh từ ngoại hình."
)

AUTHOR_CTX = {
    "era_vi": "Cuối thế kỷ XIX (1897 · Contemporary Science Series · Internet Archive)",
    "authors_vi": "Théodule Armand Ribot (1839–1916) — nhà tâm lý học người Pháp",
    "foundational_axioms_vi": "Cảm xúc và xu hướng hành động là nền gốc của đời sống tâm lý; nhân cách thật được đo bằng tính thống nhất và sự bền vững qua thời gian chứ không phải nét mặt tức thời.",
    "polemical_target_vi": "Cách cắt rời một cơ mặt hay một biểu cảm ngắn ngủi để vội vã suy đoán toàn bộ nhân cách của một con người.",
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
            "ribot-01-history-of-expression",
            "Chương 1 · Từ quan sát đến thực nghiệm",
            "Expression · Historical Review",
            "Lavater with his rare talent of personal observation, and those of Charles Bell by a more objective method.",
            "Lavater with his rare talent of personal observation",
            "Ribot khâu nối trọn vẹn bốn cột mốc phương Tây trong kệ sách này: từ quan sát cá nhân của *Lavater (1817)*, giải phẫu hô hấp của *Charles Bell (1844)*, điện sinh lý cơ mặt của *Duchenne (1862)* đến *Mantegazza (1890)* và *Darwin (1872)*. **Mỗi bước tiến đều chuyển từ ấn tượng cảm tính sang phép đo khách quan hơn.**",
            [
                ("personal observation", "individual reading", "Quan sát chủ quan", "Dễ lẫn kinh nghiệm riêng và định kiến ban đầu"),
                ("objective method", "anatomical basis", "Khí sắc · 氣色", "Xem xét nền tảng sinh lý, hơi thở và bối cảnh chung"),
                ("evolution of study", "stepwise rigor", "Thực chứng", "Kiểm chứng bằng dữ liệu thay vì lời truyền miệng"),
            ],
            "Dùng công nghệ đo đạc chỉ để tham khảo khách quan hơn, không thay thế lắng nghe và trải nghiệm sống thật.",
        ),
        (
            "ribot-02-limits-single-muscle",
            "Chương 2 · Phê phán thuyết cơ mặt đơn lẻ",
            "Expression · Limits of Duchenne",
            "In spite of the somewhat artificial nature of the experiments, and the too sweeping character of the conclusions, this was a great step in advance.",
            "In spite of the somewhat artificial nature of the experiments",
            "Ribot khen ngợi bước tiến của Duchenne nhưng cũng **nhắc rõ tính nhân tạo của thí nghiệm kích từng cơ mặt rời rạc và những kết luận quá khái quát**. Nét mặt con người trong đời sống luôn chuyển động thành một tổng thể hòa quyện cùng hơi thở, giọng nói và hoàn cảnh — hệt tinh thần đọc toàn cục trong *Băng Giám* và *Trang Tử*.",
            [
                ("artificial nature", "isolated trigger", "Nét mặt tách rời", "Một co cơ lẻ không đại diện cảm xúc trọn vẹn"),
                ("sweeping conclusions", "overgeneralization", "Vội quy kết", "Tránh gán ý nghĩa tuyệt đối cho một chi tiết mặt"),
                ("living countenance", "whole expression", "Thần thái · 神態", "Phong thái hiện ra từ sự hài hòa toàn thân"),
            ],
            "Đừng bao giờ tách một khung hình chớp mắt hay nhíu mày ra khỏi ngữ cảnh để đánh giá tính cách một người.",
        ),
        (
            "ribot-03-sympathy-and-bain",
            "Chương 3 · Đồng cảm là cầu nối cảm xúc",
            "Part II · Sympathy & Tender Emotions",
            "the tendency of an individual to enter into the active or emotional states of others, these states being revealed by certain media of expression.",
            "the tendency of an individual to enter into the active or emotional states",
            "Dẫn lại định nghĩa của *Alexander Bain (1859)* (#20), Ribot xem **sự đồng cảm (sympathy) là năng lực tự nhiên giúp ta cộng hưởng với trạng thái hoạt động và cảm xúc của người khác**. Ánh mắt dịu dàng, nụ cười sẻ chia và giọng nói ấm áp thực chất là phương tiện kết nối con người, không phải bảng mã để chấm điểm sang hèn.",
            [
                ("sympathy", "shared resonance", "Đồng cảm", "Khả năng lắng nghe và thấu hiểu trạng thái người đối diện"),
                ("media of expression", "face, voice, posture", "Thanh khí & cử chỉ", "Nét mặt, nhịp thở và giọng nói truyền tải cảm xúc"),
                ("plasticity", "flexible adaptation", "Linh hoạt nội tâm", "Khả năng điều chỉnh ứng xử mềm mại theo hoàn cảnh"),
            ],
            "Mục tiêu cao nhất của việc học quan sát biểu cảm là tăng lòng thấu cảm, không phải tìm lỗi hay phòng thủ quá mức.",
        ),
        (
            "ribot-04-unity-and-stability",
            "Chương 4 · Hai dấu hiệu của nhân cách bền vững",
            "Chapter XII · Normal Characters",
            "the temperate come under our definition of character as complying with its two fundamental conditions, unity and stability",
            "the temperate come under our definition of character",
            "Bước sang chương *Nhân cách bình thường*, Ribot đề ra hai tiêu chuẩn rõ ràng thay thế hẳn mọi hình tướng tĩnh: **tính thống nhất (unity)** và **sự bền vững (stability)**. Người điềm đạm, điều hòa (*temperate*) giữ được sự nhất quán giữa suy nghĩ, lời nói và hành động qua nhiều hoàn cảnh — vang vọng trực tiếp lý tưởng *Tài toàn, đức bất hình* trong *Trang Tử · Đức Sung Phù* (#21).",
            [
                ("unity", "inner coherence", "Nhất quán", "Lời nói và việc làm ăn khớp với nhau theo thời gian"),
                ("stability", "steady habit", "Bền vững", "Giữ được sự điềm tĩnh dù hoàn cảnh thay đổi"),
                ("temperate", "balanced poise", "Tình thái · 情態", "Phong thái ôn hòa, biết tiết chế cực đoan"),
            ],
            "Không có một khuôn mặt nào bảo đảm nhân cách; chỉ có thói quen nhất quán và bền bỉ mới định hình uy tín dài lâu.",
        ),
        (
            "ribot-05-concrete-psychology",
            "Chương 5 · Nhìn con người trong bức tranh tổng thể",
            "Chapter XII · Synthetic View",
            "analytic and abstract psychology has as its indispensable complement a synthetic and concrete psychology.",
            "analytic and abstract psychology has as its indispensable complement",
            "Ribot nhắc giới khoa học rằng việc mổ xẻ từng mảnh rời rạc (*tâm lý phân tích*) **luôn cần đi đôi với cái nhìn tổng hợp gắn chặt con người thật đang sống**. Đây là lý do viện đọc tướng phải xếp các chỉ số tỷ lệ gương mặt, chỉ tay hay vân tay ở bậc thấp nhất và luôn mở rộng sang bối cảnh sống, lời nói và nếp sinh hoạt.",
            [
                ("analytic psychology", "isolated traits", "Chia mảnh chi tiết", "Đo riêng lẻ từng đường nét dễ mất bức tranh chung"),
                ("synthetic psychology", "whole person", "Quan sát tổng thể", "Nhìn đủ hoàn cảnh, sức khỏe và lịch sử ứng xử"),
                ("complement", "balanced method", "Hợp nhất Đông–Tây", "Kết hợp số liệu khách quan với sự từng trải nhân văn"),
            ],
            "Hãy cảnh giác trước bất kỳ ứng dụng nào chỉ dựa vào một bức ảnh tĩnh mà dám đưa ra bản mô tả nhân cách trọn đời.",
        ),
        (
            "ribot-06-affective-root",
            "Chương 6 · Cảm xúc dẫn đường cho hành động",
            "Conclusion · Place of Feelings",
            "the foundation of the affective life is appetite or its contrary",
            "the foundation of the affective life is appetite or its contrary",
            "Khép lại cuốn sách ở lời kết luận, Ribot khẳng định **nền gốc của đời sống tình cảm là xu hướng hướng tới hoặc tránh né — tức là hành động hay tạm dừng hành động**. Đối chiếu với câu *Không để yêu ghét tự làm hại thân tâm* của *Trang Tử* (#21), tự chủ cảm xúc chính là chọn đúng nhịp bước cho đời mình mỗi ngày.",
            [
                ("affective life", "feeling & drive", "Đời sống nội tâm", "Nền tảng cảm xúc thúc đẩy hoặc kìm giữ hành vi"),
                ("appetite / contrary", "approach or pause", "Hảo ố · 好惡", "Phản ứng kéo gần hay đẩy ra cần biết điều tiết"),
                ("self-direction", "mindful action", "Tâm chuyển Tướng", "Chủ động rèn thói quen lành mạnh thay vì bị cảm xúc cuốn"),
            ],
            "Thực hành 7 ngày: trước khi phản ứng vội vì bực bội hay ham muốn nhất thời, tự hỏi bước này có đưa mình gần mục tiêu dài hạn không.",
        ),
    ]

    for slug, _, _, quote_en, anchor, _, _, _ in chapters:
        assert anchor in norm_src, f"Anchor KHÔNG khớp nguyên văn Ribot 1897 ở {slug}: {anchor!r}"
        assert quote_en in norm_src, f"Trích dẫn KHÔNG khớp nguyên văn Ribot 1897 ở {slug}: {quote_en!r}"

    md_parts = [
        "**Tác giả:** *Théodule Armand Ribot (1839–1916)* · London / New York, 1897",
        "",
        f"**Nguồn công cộng:** {SRC_URL} (*Contemporary Science Series*, không hạn chế bản quyền) · Đối chiếu *Trang Tử · Đức Sung Phù* (#21)",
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

    title_vi = "Théodule Ribot (1897) · Tâm Lý Học Cảm Xúc"
    subtitle = "Bản dịch chọn lọc 6 đoạn về biểu cảm, đồng cảm & tính thống nhất của nhân cách"
    author = "Théodule Armand Ribot (1839–1916 · Song ngữ Anh–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi từ The Psychology of the Emotions (Théodule Ribot, 1897) về "
            "lịch sử nghiên cứu biểu cảm, giới hạn cơ mặt đơn lẻ, sự đồng cảm, nhân cách thống nhất "
            "và vai trò dẫn đường của cảm xúc."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "The Psychology of the Emotions (1897)",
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

#!/usr/bin/env python3
"""Biên soạn ấn phẩm kinh điển phương Tây thứ 40 thuộc phạm vi công cộng (bản dịch 1849):
Hippocrates — *The Genuine Works of Hippocrates* (tập I, Francis Adams dịch, 1849 · NOT_IN_COPYRIGHT).

- Hoàn tất cặp ấn phẩm thứ 20 (**20 Á Đông + 20 Phương Tây = 40**), đối chiếu trực tiếp
  với *Mạnh Tử · Công Tôn Sửu Thượng* (#39) về quan sát khí sắc theo mùa và môi trường,
  so khuôn mặt với chính nền khỏe mạnh của người ấy, xét giấc ngủ trước khi nhận xét,
  dáng nghỉ tự nhiên, hơi thở thông thoáng và nếp sinh hoạt điều độ.
- Đọc trực tiếp nguyên bản từ `/tmp/hippocrates_1849.txt` (`archive.org/details/genuineworksofhi01hippuoft`, HTTP 200).
- Giữ vững thứ bậc Hình < Khí < Thần < Tâm; 0 từ miệt thị TK 19, 0 chẩn đoán y khoa hay đoán vận mệnh.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-hippocrates-1849-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-hippocrates-1849-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/hippocrates_1849.txt")
SRC_URL = "https://archive.org/details/genuineworksofhi01hippuoft"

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
    "Tư liệu lịch sử y học Hy Lạp cổ đại phạm vi công cộng (Hippocrates, bản dịch Francis Adams 1849, Internet Archive). "
    "Chỉ dùng để hiểu nguyên tắc quan sát theo bối cảnh mùa, giấc ngủ, hơi thở thông thoáng và đường nền cá nhân — "
    "không thay thế chẩn đoán hay điều trị y khoa, không dùng để đoán vận mệnh từ ngoại hình."
)

AUTHOR_CTX = {
    "era_vi": "Hy Lạp cổ đại (~TK V–IV TCN, bản dịch Anh văn 1849 · NOT_IN_COPYRIGHT · Internet Archive)",
    "authors_vi": "Hippocrates (Francis Adams dịch, Sydenham Society, tập I, 1849)",
    "foundational_axioms_vi": "Quan sát con người phải gắn với mùa, môi trường, giấc ngủ và đối chiếu khuôn mặt với chính nền tự nhiên thường ngày của người đó.",
    "polemical_target_vi": "Cách nhìn rời rạc từng nét mặt tĩnh mà bỏ qua sức ngủ, hơi thở, thời tiết và sự khác biệt cá nhân.",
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
            "hippocrates-01-seasons-context",
            "Chương 1 · Xét mùa và khí hậu trước tiên",
            "Airs, Waters, and Places · §1",
            "in the first place to consider the seasons of the year, and what effects each of them produces (for they are not at all alike, but differ much from themselves in regard to their changes).",
            "in the first place to consider the seasons of the year, and what effects each of them produces (for they are not at all alike, but differ much from themselves in regard to their changes).",
            "Ngay câu mở đầu sách *Khí, Nước và Chỗ ở*, Hippocrates yêu cầu **xét mùa, gió và môi trường sống trước tiên**. Điều này tương hợp hoàn toàn với học thuyết *Tứ thời khí sắc* của Á Đông: sắc da và sinh lực luôn biến chuyển theo tiết trời.",
            [
                ("seasons", "yearly cycle", "Tứ thời", "Nhịp xuân–hạ–thu–đông tác động lên độ tươi của da mặt"),
                ("effects", "bodily shift", "Khí sắc", "Thay đổi nhất thời khi chuyển mùa hay đổi nơi ở"),
                ("changes", "variation", "Biến hóa", "Không giữ một đánh giá cố định xuyên suốt bốn mùa"),
            ],
            "Trước khi nhận xét sắc mặt ai, hãy xét thêm thời tiết, độ ẩm và ánh sáng tại nơi họ đang đứng.",
        ),
        (
            "hippocrates-02-like-itself",
            "Chương 2 · So khuôn mặt với nền thường ngày",
            "Book of Prognostics · §2",
            "first, the countenance of the patient, if it be like those of persons in health, and more so, if like itself, for this is the best of all",
            "first, the countenance of the patient, if it be like those of persons in health, and more so, if like itself, for this is the best of all",
            "Nguyên tắc vàng hiếm thấy trong cổ thư: **so gương mặt với chính vẻ thường ngày khỏe mạnh của người ấy (*if like itself*), không áp lên khuôn mẫu đẹp–xấu đồng loạt**. Mỗi gương mặt đều có đường nền riêng đáng tôn trọng.",
            [
                ("countenance", "face state", "Diện mạo", "Tổng thể ánh mắt, cơ mặt và màu sắc hiện tại"),
                ("in health", "rested state", "Bình thái", "Nền sinh lực ổn định khi ăn ngủ điều độ"),
                ("like itself", "own baseline", "Bản sắc", "Đối chiếu chính mình hôm nay với hôm qua thay vì so người khác"),
            ],
            "Không chấm điểm đẹp–xấu theo khuôn chung; quan sát lành mạnh nhất là tự nhận ra sự thay đổi của chính mình.",
        ),
        (
            "hippocrates-03-sleep-deprivation",
            "Chương 3 · Hỏi giấc ngủ trước khi vội đoán",
            "Book of Prognostics · §2 (Regimen Check)",
            "whether the patient has long wanted sleep; whether his bowels have been very loose; and whether he has suffered from want of food",
            "whether the patient has long wanted sleep ; whether his bowels have been very loose ; and whether he has suffered from want of food",
            "Hippocrates dặn người quan sát **phải loại trừ thiếu ngủ, mệt đường ruột và bỏ bữa** trước khi lo ngại về vẻ ngoài hốc hác. Sau một ngày đêm nghỉ ngơi đủ, sắc diện thường đổi khác rõ rệt — đúng tinh thần *Hằng thái* ≠ *Thời thái*.",
            [
                ("wanted sleep", "sleep debt", "Thiếu ngủ", "Quầng mắt và vẻ mệt mỏi phổ biến nhất sau đêm thức muộn"),
                ("want of food", "low energy", "Hụt sức", "Sắc nhợt tạm thời do bỏ bữa hay làm việc quá giờ"),
                ("causes", "context first", "Nguyên nhân", "Luôn kiểm tra nếp sinh hoạt trước khi đưa nhận định"),
            ],
            "Đừng bao giờ gắn ý nghĩa vận hạn lên một gương mặt chỉ vừa trải qua chuyến bay đêm hay đợt chạy hạn chót.",
        ),
        (
            "hippocrates-04-relaxed-posture",
            "Chương 4 · Dáng nghỉ tự nhiên là dáng êm nhất",
            "Book of Prognostics · §3",
            "these are the best of postures which most resemble those of healthy persons.",
            "these are the best of postures which most resemble those of healthy persons.",
            "Trong *Dự liệu §3*, tư thế tốt không phải gồng thẳng cứng như tượng mà là **dáng buông lỏng êm ái giống lúc khỏe mạnh tự nhiên**. Đối chiếu *Mạnh Tử* (#39): nuôi *khí* tự nhiên thay vì nóng vội gượng ép.",
            [
                ("postures", "body poise", "Tư thế", "Cách ngồi đứng và tựa lưng trong đời thường"),
                ("resemble", "natural ease", "Dung quý chỉnh", "Sự hài hòa không gồng gánh theo dáng vóc riêng"),
                ("healthy", "balanced tone", "An hòa", "Thả lỏng vai hàm giúp hơi thở sâu và dễ chịu"),
            ],
            "Một dáng ngồi thoải mái, vững vàng và tự nhiên luôn bền hơn tư thế ép thẳng gây mỏi cổ vai.",
        ),
        (
            "hippocrates-05-free-respiration",
            "Chương 5 · Hơi thở thông thoáng nuôi thần sắc",
            "Book of Prognostics · §5",
            "Free respiration is to be looked upon as contributing much to the safety of the patient in all acute diseases",
            "Free respiration is to be looked upon as contributing much to the safety of the patient in all acute diseases",
            "Nhịp thở nhẹ nhàng, không gấp gáp là **chỉ dấu tích cực bậc nhất về sức phục hồi của cơ thể**. Nối trực tiếp sang *Mạnh Tử* (#39): *chí dẫn khí, khí làm đầy cơ thể* — giữ hơi thở êm là cách thiết thực nuôi thần sắc.",
            [
                ("free respiration", "easy breath", "Khí tức êm", "Hơi thở sâu đều không bị đứt đoạn hay hụt hơi"),
                ("contributing", "supporting", "Bồi dưỡng", "Nền tảng âm thầm nâng đỡ giọng nói và nét mặt"),
                ("safety", "steady recovery", "An ổn", "Dấu hiệu cơ thể đang điều hòa tốt nhịp năng lượng"),
            ],
            "Khi thấy tim đập nhanh hay giọng căng, dừng 3 nhịp thở chậm bằng bụng trước khi tiếp tục trao đổi.",
        ),
        (
            "hippocrates-06-preservation-regimen",
            "Chương 6 · Quan sát để giữ gìn sức sống",
            "Regimen in Acute Diseases · Preserving Health",
            "contribute much to the recovery of the sick, and to the preservation of health in the case of those who use it well",
            "contribute much to the recovery of the sick, and to the preservation of health in the case of those who use it well",
            "Lời khép viên mãn cho bộ **40 ấn phẩm (20 Á Đông + 20 Phương Tây)**: mục đích tối hậu của việc quan sát tỉ mỉ không phải để đoán tương lai hay gắn nhãn con người, mà để **giữ gìn nếp sống lành mạnh và hiểu mình hơn mỗi ngày**.",
            [
                ("recovery", "restoration", "Phục hồi", "Tái tạo năng lượng bằng nghỉ ngơi và nhịp sống đều"),
                ("preservation", "daily care", "Dưỡng sinh", "Chăm sóc chủ động khi cơ thể còn khỏe khoắn"),
                ("use it well", "wise practice", "Ứng dụng", "Biến kiến thức quan sát thành thói quen thiết thực"),
            ],
            "Thực hành 7 ngày: mỗi chiều dành 5 phút đối chiếu hơi thở, giấc ngủ và nét mặt của chính mình hôm nay.",
        ),
    ]

    for slug, _, _, _, needle, _, _, _ in chapters:
        n_clean = _norm_ws(needle)
        assert n_clean in norm_src, f"Trích dẫn KHÔNG khớp nguyên văn OCR ở {slug}: {n_clean}"

    md_parts = [
        "**Tác giả:** Hippocrates · *The Genuine Works of Hippocrates* (tập I, Francis Adams dịch, 1849)",
        "",
        f"**Nguồn công cộng:** {SRC_URL} · Cặp đối chiếu thứ 20",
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

    title_vi = "Hippocrates · Khí Sắc"
    subtitle = "Bản dịch chọn lọc 6 đoạn về mùa, đường nền khuôn mặt, giấc ngủ và hơi thở thông thoáng"
    author = "Hippocrates · Francis Adams dịch (1849 · Song ngữ Anh–Việt)"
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
            "Tuyển chọn 6 đoạn phương pháp quan sát sạch từ tập I The Genuine Works of Hippocrates "
            "(Francis Adams dịch, 1849) về mùa, đường nền cá nhân, giấc ngủ, dáng nghỉ và hơi thở êm."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "The Genuine Works of Hippocrates, Vol. I (1849)",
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

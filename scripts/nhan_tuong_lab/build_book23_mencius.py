#!/usr/bin/env python3
"""Biên soạn ấn phẩm kinh điển thứ 23 thuộc phạm vi công cộng (Thời Chiến Quốc):
Mạnh Tử · Ly Lâu Thượng (孟子·離婁上 · zh.wikisource.org, oldid=2636988).

- Mở cặp ấn phẩm thứ 12 (**12 Á Đông + 12 Phương Tây = 24/24**), đối chiếu trực tiếp
  với *James Sully (1902) — An Essay on Laughter* về ánh mắt, nụ cười, thanh âm và sự
  chân thành không thể giả tạo lâu dài bằng vẻ ngoài.
- Đọc trực tiếp nguyên bản từ `/tmp/mencius_lilou.json` (đã xác minh oldid=2636988).
- Giữ vững thứ bậc Hình < Khí < Thần < Tâm; chỉ dùng Hán tự thông dụng (0 hiếm tự).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-manh-tu-ly-lau-thuong-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-manh-tu-ly-lau-thuong-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_JSON = Path("/tmp/mencius_lilou.json")
SRC_READABLE_URL = "https://zh.wikisource.org/wiki/孟子/離婁上"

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
    "Tư liệu triết học Nho gia cổ điển phạm vi công cộng (Mạnh Tử · Ly Lâu Thượng, zh.wikisource.org). "
    "Chỉ dùng để tự soi sự chân thành, ánh mắt nghỉ ngơi, giọng nói và tinh thần tự phản tư — "
    "không dùng để kết tội, đoán vận mệnh giàu nghèo hay chẩn đoán sức khỏe từ một bức ảnh tĩnh."
)

AUTHOR_CTX = {
    "era_vi": "Thời Chiến Quốc (~thế kỷ IV TCN · zh.wikisource.org)",
    "authors_vi": "Mạnh Tử (孟子 · Thiên Ly Lâu Thượng)",
    "foundational_axioms_vi": "Ánh mắt, giọng nói và nụ cười chỉ là cửa sổ tham khảo tạm thời; đức hạnh và sự tự phản tư mới là gốc rễ bền lâu.",
    "polemical_target_vi": "Lối tô vẽ vẻ mặt, tiếng cười hay lời nói hoa mỹ bề ngoài mà thiếu sự tôn trọng và hành động chân thật.",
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
    t = re.sub(r"-\{([^}]+)\}-", r"\1", t)
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", "", t)


def main() -> int:
    parsed = json.loads(SRC_JSON.read_text(encoding="utf-8"))["parse"]
    revid = parsed["revid"]
    ch_url = f"https://zh.wikisource.org/w/index.php?oldid={revid}"
    clean_src = _clean_ws(parsed["wikitext"]["*"])

    chapters = [
        (
            "mencius-01-mau-tu",
            "Chương 1 · Ánh mắt và lời nói",
            "離婁上 · 存乎人者莫良於眸子",
            "存乎人者，莫良於眸子，眸子不能掩其惡。胸中正，則眸子瞭焉；胸中不正，則眸子眊焉。聽其言也，觀其眸子，人焉廋哉？",
            "Đoạn kinh điển được *Băng Giám* và *Ma Y Thần Tướng* nhắc lại nhiều nhất: Mạnh Tử đặt **đôi mắt (Thần)** đi liền với **lắng nghe lời nói** để nhận ra trạng thái trong lòng. Khi lòng ngay thẳng, ánh mắt thường sáng rõ và định tĩnh; khi rối ren lo âu, ánh mắt dễ mệt mỏi mất tập trung.",
            [
                ("眸子", "目中瞳神", "Mâu tử", "Đôi mắt — nơi dễ phản ánh sự tỉnh táo hoặc mệt mỏi"),
                ("瞭焉", "清明定靜", "Liễu yên", "Sáng rõ, tập trung khi nghỉ ngơi đủ và lòng bình an"),
                ("神態", "聽言觀目", "Thần thái", "Đọc kết hợp ánh mắt sống động cùng lời nói và hành động"),
            ],
            "Thiếu ngủ, ánh sáng chói, khô mắt hay bệnh lý nhẹ đều làm ánh mắt mờ tạm thời — tuyệt đối không phán đạo đức từ một tấm ảnh.",
        ),
        (
            "mencius-02-cung-kiem",
            "Chương 2 · Không giả tạo bằng giọng cười",
            "離婁上 · 聲音笑貌",
            "恭者不侮人，儉者不奪人。侮奪人之君，惟恐不順焉，惡得爲恭儉？恭儉豈可以聲音笑貌爲哉？",
            "Lời cảnh báo sâu sắc bậc nhất nối sang *James Sully (1902)* về tiếng cười và giao tiếp xã hội: **sự tôn trọng và khiêm nhường thật không bao giờ làm giả được chỉ bằng giọng nói êm tai hay nụ cười xã giao**. Nếu hành động vẫn khinh người hay tham lam thì mọi nét mặt đẹp đều vô nghĩa.",
            [
                ("聲音笑貌", "外飾之態", "Thanh âm tiếu mạo", "Giọng nói, nụ cười và vẻ ngoài dễ dàn dựng trong ngắn hạn"),
                ("不侮人", "敬人守禮", "Bất vũ nhân", "Không khinh miệt hay làm tổn thương người đối diện"),
                ("氣色", "隨情難飾", "Khí sắc", "Vẻ mặt nhất thời chỉ là tín hiệu phụ sau hành vi thật"),
            ],
            "Đừng quá dựa vào nụ cười tươi hay lời khen khéo ở lần gặp đầu; hãy nhìn cách họ đối xử với người yếu thế hơn.",
        ),
        (
            "mencius-03-phan-cau-chu-ky",
            "Chương 3 · Gặp vướng mắc hãy quay về soi mình",
            "離婁上 · 反求諸己",
            "愛人不親，反其仁；治人不治，反其智；禮人不答，反其敬。行有不得者，皆反求諸己。",
            "Mạnh Tử chuyển hướng toàn bộ nghệ thuật quan sát từ “soi người” về “**soi lại chính mình**”: thương người mà chưa gần thì xem lại lòng nhân; dẫn dắt mà chưa thuận thì xem lại trí; giữ lễ mà chưa được đáp thì xem lại sự thành kính. Đây là kim chỉ nam đạo đức cho người dùng công cụ tự quán sát.",
            [
                ("反求諸己", "自省其身", "Phản cầu chư kỷ", "Quay lại kiểm điểm lời nói và cách ứng xử của chính mình"),
                ("反其仁", "審其誠愛", "Phản kỳ nhân", "Rà xem sự quan tâm đã xuất phát từ thiện chí thật chưa"),
                ("情態", "由內達外", "Tình thái", "Phong thái đối thoại thay đổi ngay khi tâm thế đổi khác"),
            ],
            "Dùng mọi kết quả đọc tướng để hiểu và điều chỉnh thói quen mình thay vì soi mói hay phán xét người bên cạnh.",
        ),
        (
            "mencius-04-chi-thanh",
            "Chương 4 · Chân thành làm lay động lòng người",
            "離婁上 · 思誠之道",
            "是故誠者，天之道也。思誠者，人之道也。至誠而不動者，未之有也。不誠，未有能動者也。",
            "Nối liền với *Văn Vương Quan Nhân* (#19) và *Trang Tử* (#21): **sự chân thành (Chí thành) mới là sức mạnh lay động bền bỉ nhất**. Không có kỹ thuật biểu cảm, dáng tay hay góc chụp nào thay thế được một trái tim thành thật và lời hứa được giữ trọn.",
            [
                ("誠者", "真實無妄", "Thành giả", "Sự chân thật tự nhiên, không tô vẽ hay giả dối"),
                ("思誠", "日省以踐", "Tư thành", "Nỗ lực rèn luyện để lời nói và suy nghĩ khớp với nhau"),
                ("至誠", "誠積於中", "Chí thành", "Chân thành đến mức sâu sắc, tự tỏa ra sự tin cậy"),
            ],
            "Trong giao tiếp hiện đại, đôi khi sự mộc mạc chân thành tạo niềm tin cao hơn hẳn vẻ ngoài trau chuốt nhưng xa cách.",
        ),
        (
            "mencius-05-quyen-bien",
            "Chương 5 · Giữ nguyên tắc nhưng biết linh hoạt",
            "離婁上 · 禮與權",
            "男女授受不親，禮也。嫂溺援之以手者，權也。",
            "Ví dụ nổi tiếng của Mạnh Tử giúp phá bỏ lối đọc máy móc cứng nhắc: **lễ nghi là khuôn khổ chung, nhưng khi hoàn cảnh cấp bách thì phải dùng trí phán đoán linh hoạt (Quyền)**. Cũng vậy, mọi bảng phân loại khuôn mặt, giọng nói hay chỉ tay chỉ là khung tham chiếu mềm, không phải luật cứng áp cho mọi người.",
            [
                ("禮", "常規之則", "Lễ", "Quy tắc, khuôn mẫu thông thường giúp tham chiếu nhanh"),
                ("權", "審時應變", "Quyền", "Đọc đúng hoàn cảnh cụ thể để xử lý nhân văn hơn"),
                ("偏執", "泥古不化", "Thiên chấp", "Bám cứng một định kiến mà quên mất người thật trước mặt"),
            ],
            "Khi thấy một chỉ số hay quy tắc cổ mâu thuẫn với hoàn cảnh sống thực tế, luôn ưu tiên hoàn cảnh và lòng nhân ái.",
        ),
        (
            "mencius-06-goc-o-ban-than",
            "Chương 6 · Mọi gốc rễ đều bắt đầu từ thân mình",
            "離婁上 · 本在身",
            "人有恒言，皆曰『天下國家』，天下之本在國，國之本在家，家之本在身。",
            "Khép lại thiên sách là một cấu trúc rất gọn và sáng: **mọi sự ổn định bên ngoài đều bắt nguồn từ nếp sống của chính mình**. Ngủ đủ giấc, thở đều, ăn uống điều độ, nói năng ôn hòa và giữ lời hứa nhỏ — đó chính là phép dưỡng *Khí · Thần · Tâm* thiết thực nhất trong đời sống hằng ngày.",
            [
                ("本在身", "修身為始", "Bản tại thân", "Gốc rễ thay đổi nằm ở kỷ luật và nếp sống mỗi ngày"),
                ("恒言", "常談之理", "Hằng ngôn", "Lời nói quen thuộc nhưng dễ bị bỏ qua khi bận rộn"),
                ("Tâm chuyển Tướng", "循序自修", "Tự tu", "Kiên trì rèn thói quen lành mạnh từng bước nhỏ"),
            ],
            "Thực hành 7 ngày: tối ngủ sớm hơn 20 phút, sáng thả lỏng vai và nở một nụ cười nhẹ tự nhiên khi chào người thân.",
        ),
    ]

    for slug, _, _, quote_zh, _, _, _ in chapters:
        needle = re.sub(r"\s+", "", quote_zh)
        assert needle in clean_src, f"Trích dẫn KHÔNG khớp nguyên văn Wikisource ở {slug}: {quote_zh}"

    md_parts = [
        "**Tác giả:** *Mạnh Tử* (孟子 · Thiên Ly Lâu Thượng)",
        "",
        f"**Nguồn công cộng:** {SRC_READABLE_URL} (mã bản: {revid}) · Đối chiếu *James Sully (1902)*",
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

    title_vi = "Mạnh Tử · Ly Lâu Thượng"
    subtitle = "Bản dịch chọn lọc 6 đoạn về ánh mắt, nụ cười, sự chân thành & tự soi mình"
    author = "Mạnh Tử (Thời Chiến Quốc · Song ngữ Hán–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi từ thiên Ly Lâu Thượng (Mạnh Tử) về ánh mắt và lời nói, "
            "cảnh báo giọng cười giả tạo, tinh thần tự phản tư, chí thành, linh hoạt theo hoàn cảnh và tu thân."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "孟子·離婁上 (Mencius — Li Lou Part I)",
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

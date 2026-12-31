#!/usr/bin/env python3
"""Biên soạn ấn phẩm kinh điển thứ 19 thuộc phạm vi công cộng (Tiền Tần / Tây Hán):
Đại Đái Lễ Ký · Văn Vương Quan Nhân (大戴禮記·文王官人 · zh.wikisource.org, oldid=14100257).

- Mở cặp ấn phẩm thứ 10 cân xứng **10 Á Đông + 10 Phương Tây = 20/20**, đối chiếu trực tiếp
  với *Alexander Bain (1859) — The Emotions and the Will* về biểu cảm, thói quen và tự chủ.
- Đọc trực tiếp nguyên bản từ `/tmp/wwgr_ws.json` (đã xác minh HTTP 200 & oldid=14100257).
- Giữ vững thứ bậc Hình < Khí < Thần < Tâm; không dùng hiếm tự dễ lỗi phông (`𨿽`, `㓗`).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-van-vuong-quan-nhan-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-van-vuong-quan-nhan-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_JSON = Path("/tmp/wwgr_ws.json")
SRC_URL = "https://zh.wikisource.org/wiki/大戴禮記_(維基文庫點校本)/文王官人"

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
    "Tư liệu nhân quan học cổ điển phạm vi công cộng (Đại Đái Lễ Ký · Văn Vương Quan Nhân, zh.wikisource.org). "
    "Chỉ dùng để tự phản tư tính nhất quán giữa lời nói, cảm xúc và hành vi theo hoàn cảnh — "
    "không dùng để đoán vận mệnh giàu nghèo, bệnh tật hay dán nhãn một người từ lần gặp đầu."
)

AUTHOR_CTX = {
    "era_vi": "Thời Tiền Tần – Tây Hán (~TK III–I TCN · zh.wikisource.org)",
    "authors_vi": "Đại Đái Lễ Ký · Văn Vương Quan Nhân (大戴禮記·文王官人)",
    "foundational_axioms_vi": "Nhìn người theo sáu phép quan sát (Lục Trưng), kết hợp hoàn cảnh sống, giọng nói, ngũ sắc cảm xúc và hành vi đã kiểm chứng lâu dài.",
    "polemical_target_vi": "Thói tin hình tướng cố định hoặc ấn tượng ban đầu tách rời khỏi bối cảnh, lời hứa và ứng xử thực tế lúc khó khăn.",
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
    t = re.sub(r"<ref[^>]*>.*?</ref>", "", raw, flags=re.S)
    t = re.sub(r"\{\{[^}]*\}\}", "", t)
    t = re.sub(r"<[^>]+>", "", t)
    t = re.sub(r"-\{([^}]+)\}-", r"\1", t)
    return re.sub(r"\s+", "", t)


def main() -> int:
    src_data = json.loads(SRC_JSON.read_text(encoding="utf-8"))
    revid = src_data["revid"]
    ch_url = f"https://zh.wikisource.org/w/index.php?oldid={revid}"
    clean_src = _clean_ws(src_data["content"])

    chapters = [
        (
            "wwgr-01-luc-trung",
            "Chương 1 · Sáu phép quan sát (Lục Trưng)",
            "文王官人 · 六徵總綱",
            "一曰觀誠，二曰考志，三曰視中，四曰觀色，五曰觀隱，六曰揆德。",
            "Ngay đầu thiên, *Văn Vương Quan Nhân* đặt ra **sáu bước quan sát theo trình tự**: xem sự chân thành (Quan thành), xét chí hướng qua hành động (Khảo chí), lắng nghe giọng nói và điều cốt lõi (Thị trung), nhìn sắc thái cảm xúc nhất thời (Quan sắc), nhận ra mặt ẩn sau lời hoa mỹ (Quan ẩn) và cuối cùng đo đức hạnh (Quỹ đức). Không một bước nào dựa vào dáng xương tĩnh.",
            [
                ("觀誠", "察其實心", "Quan thành", "Nhìn sự thật tâm trong cư xử hằng ngày"),
                ("考志", "驗其所向", "Khảo chí", "Xét mục tiêu và hành vi bền bỉ theo thời gian"),
                ("揆德", "度其操守", "Quỹ đức", "Đánh giá uy tín và đạo lý làm người"),
            ],
            "Dùng sáu bước này như khung tự rà bản thân mỗi tháng thay vì chấm điểm người khác trong một buổi gặp.",
        ),
        (
            "wwgr-02-nhan-nguoi-theo-canh",
            "Chương 2 · Quan sát trong hoàn cảnh thật",
            "文王官人 · 因方以觀",
            "貧窮者，觀其有德守也；嬖寵者，觀其不驕奢也；隱約者，觀其不懾懼也。",
            "Một thước đo cực kỳ thực tế: **không ai bộc lộ rõ bản lĩnh khi mọi thứ đều thuận lợi**. Khi thiếu thốn xem họ có giữ nguyên tắc không; khi được ưu ái xem họ có khiêm nhường không; khi ở thế khó xem họ có bình tĩnh không. Đặt cạnh khoa học hiện đại, hành vi dưới áp lực đáng tin hơn hẳn một bức chân dung chỉn chu.",
            [
                ("貧窮者", "觀其德守", "Bần cùng giả", "Người gặp lúc thiếu thốn — xem sự giữ chữ tín"),
                ("驕奢", "戒盈之失", "Kiêu xa", "Thói kiêu ngạo, phung phí khi thuận lợi"),
                ("隱約", "困窘之境", "Ẩn ước", "Hoàn cảnh thu hẹp, nhiều áp lực cần bản lĩnh"),
            ],
            "Nhớ rằng điều kiện sống thay đổi rất nhanh; hoàn cảnh hôm nay chỉ là phép rèn luyện chứ không phải định mệnh trọn đời.",
        ),
        (
            "wwgr-03-thanh-khi-va-tam",
            "Chương 3 · Thanh âm đi liền nội tâm & hơi thở",
            "文王官人 · 以聲處氣",
            "誠在其中，此見於外，以其見占其隱，以其細占其大，以其聲處其氣。",
            "Câu nối trực tiếp với *Lễ Ký · Nhạc Ký* (#17) và *Helmholtz 1895* (#18): **lắng nghe giọng nói (Thanh) để hiểu nhịp hơi (Khí)**, nhìn việc nhỏ để thấy thói quen lớn. Cổ văn còn phân biệt bốn kiểu giọng rõ ràng: khoe khoang nghe tản mác, chân thành nghe êm thuận, nóng nảy nghe thô gắt, bao dung nghe ấm áp.",
            [
                ("以聲處氣", "聽聲察息", "Dĩ thanh xử khí", "Nghe nhịp giọng để cảm nhận hơi thở và sự bình tĩnh"),
                ("順節", "語氣有度", "Thuận tiết", "Nhịp nói đều đặn, biết ngắt nghỉ chừng mực"),
                ("温好", "寬柔之聲", "Ôn hảo", "Âm sắc ấm áp, dễ chịu khi lòng bao dung"),
            ],
            "Một ngày mệt hay thiếu ngủ cũng khiến giọng khàn hoặc gấp; luôn kiểm tra sức khỏe và giấc ngủ trước khi suy luận tâm trạng.",
        ),
        (
            "wwgr-04-ngu-sac-cam-xuc",
            "Chương 4 · Năm sắc thái cảm xúc tức thời",
            "文王官人 · 觀色篇",
            "喜色由然以生，怒色拂然以侮，欲色嘔然以偷，懼色薄然以下，憂悲之色纍然而靜。",
            "*Văn Vương Quan Nhân* mô tả **năm sắc diện cảm xúc phổ quát** tương đồng rất sớm với *Charles Darwin (1872)* và *Alexander Bain (1859)*: vui thì tươi tắn dâng lên; giận thì căng gắt; ham muốn vội vã dễ mất tự nhiên; sợ hãi thu mình; buồn lo lắng xuống yên lặng. Đây là **Khí sắc** (氣色) biến động từng giờ, không bao giờ là dấu ấn số phận.",
            [
                ("喜色", "由然以生", "Hỉ sắc", "Nét mặt sáng thoáng khi gặp niềm vui thật"),
                ("怒色", "拂然以侮", "Nộ sắc", "Cơ mặt căng cứng, dễ bốc đồng khi nóng giận"),
                ("氣色", "隨情而變", "Khí sắc", "Trạng thái mặt nhất thời theo cảm xúc và giấc ngủ"),
            ],
            "Nhận ra dấu hiệu căng hay buồn ở chính mình là tín hiệu nên dừng lại nghỉ ngơi, không phải điềm báo tốt hay xấu.",
        ),
        (
            "wwgr-05-chan-nguy-an-giau",
            "Chương 5 · Giả tạo dễ lộ khi kéo dài",
            "文王官人 · 觀隱篇",
            "生民有靈陽，人有多隱其情，飾其僞，以賴於物，以攻其名也。",
            "Lời nhắc tỉnh táo cho người đọc hiện đại: **con người có thể tô vẽ vẻ ngoài, nụ cười hay lời nói hoa mỹ trong khoảnh khắc**, nhưng thói quen dài hạn luôn bộc lộ sự thật. Vì thế *Hình < Khí < Thần < Tâm* đặt **tâm và ngôn hành** lên đỉnh cao nhất để tránh bị dẫn dắt bởi hình ảnh bề mặt.",
            [
                ("隱其情", "藏其實意", "Ẩn kỳ tình", "Giấu cảm xúc thật sau vỏ bọc lịch sự hoặc im lặng"),
                ("飾其僞", "矯揉造作", "Sức kỳ ngụy", "Cố tình tô vẽ diện mạo để lấy cảm tình ngắn hạn"),
                ("情態", "察於久處", "Tình thái", "Phong thái thật chỉ rõ qua thời gian cộng tác"),
            ],
            "Đừng bao giờ tin các công cụ đọc ảnh đơn lẻ hứa hẹn phát hiện nói dối; ngay cả cổ nhân đã khẳng định phải quan sát bền bỉ qua nhiều việc.",
        ),
        (
            "wwgr-06-ngon-hanh-nhat-quan",
            "Chương 6 · Lời nhỏ giữ tín & rèn nếp sống",
            "文王官人 · 順信與微言",
            "微忽之言，久而可復，幽間之行，獨而不克，行其亡如其存，曰順信者也。",
            "Khép lại cuốn sách là tiêu chuẩn đẹp đẽ nhất của nhân cách: **lời hứa nhỏ vẫn giữ trọn về lâu dài, việc làm lúc không ai thấy vẫn ngay ngắn như lúc đông người**. Đặt cạnh *Alexander Bain (1859)* về **sự hình thành thói quen và tự chủ**, mọi khí chất tốt đẹp đều bắt đầu từ việc giữ từng lời hứa nhỏ mỗi ngày.",
            [
                ("微忽之言", "小諾必踐", "Vi hốt chi ngôn", "Lời nói nhỏ bé vẫn trân trọng và thực hiện đúng"),
                ("久而可復", "言行一致", "Cửu nhi khả phục", "Kiểm chứng lại sau thời gian dài vẫn khớp sự thật"),
                ("順信", "誠實有恒", "Thuận tín", "Lối sống chân thành, đáng tin cậy cả lúc vắng người"),
            ],
            "Thực hành 7 ngày: chọn đúng một lời hứa rất nhỏ mỗi sáng (ngủ đúng giờ, trả lời đúng hẹn, nói lời nhẹ nhàng) và giữ trọn đến tối.",
        ),
    ]

    for slug, _, _, quote_zh, _, _, _ in chapters:
        needle = re.sub(r"\s+", "", quote_zh)
        assert needle in clean_src, f"Trích dẫn KHÔNG khớp nguyên văn Wikisource ở {slug}: {quote_zh}"

    md_parts = [
        "**Tác giả:** *Đại Đái Lễ Ký · Văn Vương Quan Nhân* (Tiền Tần – Tây Hán)",
        "",
        f"**Nguồn công cộng:** zh.wikisource.org (mã bản: {revid}) · Đối chiếu *Alexander Bain (1859)*",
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

    title_vi = "Đại Đái Lễ Ký · Văn Vương Quan Nhân"
    subtitle = "Bản dịch chọn lọc 6 đoạn cốt lõi về Lục Trưng, ngữ cảnh & chữ tín"
    author = "Kinh điển Tiền Tần – Tây Hán (Song ngữ Hán–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi từ thiên Văn Vương Quan Nhân (Đại Đái Lễ Ký) về sáu phép quan sát, "
            "nhìn người trong hoàn cảnh thật, thanh khí, ngũ sắc cảm xúc và giữ trọn lời hứa nhỏ."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "大戴禮記·文王官人 (Elder Dai's Book of Rites)",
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

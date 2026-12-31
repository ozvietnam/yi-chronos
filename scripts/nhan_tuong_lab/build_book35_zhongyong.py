#!/usr/bin/env python3
"""Biên soạn ấn phẩm kinh điển thứ 35 thuộc phạm vi công cộng (Kinh điển Nho gia):
Lễ Ký · Trung Dung (禮記·中庸 · zh.wikisource.org, oldid=14100041).

- Mở cặp ấn phẩm thứ 18 (**18 Á Đông + 18 Phương Tây = 36**), bàn sâu về
  sự tự soi khi ở một mình (*Thận độc*), thế cân bằng cảm xúc (*Trung – Hòa*),
  năm bước học hỏi–suy xét–thực hành và khí chất tĩnh tại không gượng ép.
- Đọc trực tiếp nguyên bản từ `/tmp/liji_zhongyong.json` (đã xác minh oldid=14100041, HTTP 200).
- Giữ vững thứ bậc Hình < Khí < Thần < Tâm; cột 1 bảng từ điển thuần Hán tự thông dụng.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-le-ky-trung-dung-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-le-ky-trung-dung-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_JSON = Path("/tmp/liji_zhongyong.json")
SRC_READABLE_URL = "https://zh.wikisource.org/wiki/禮記/中庸"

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
    "Tư liệu kinh điển văn hóa phạm vi công cộng (Lễ Ký · Trung Dung, zh.wikisource.org). "
    "Chỉ dùng để tự quán sát sự cân bằng cảm xúc, tính chân thành và nếp học hỏi bền bỉ — "
    "không thay thế tư vấn y khoa, không dùng để đoán vận mệnh từ ngoại hình."
)

AUTHOR_CTX = {
    "era_vi": "Thời Chiến Quốc–Tây Hán (zh.wikisource.org)",
    "authors_vi": "Lễ Ký · Thiên thứ 31: Trung Dung (中庸)",
    "foundational_axioms_vi": "Cân bằng cảm xúc (*Trung – Hòa*) và sự chân thành bền bỉ từ bên trong tự tạo nên phong thái đáng kính không cần gượng ép.",
    "polemical_target_vi": "Lối giữ vẻ ngoài chỉ khi có người nhìn hoặc dồn nén cực đoan làm lệch nhịp cảm xúc.",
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
    t = re.sub(r"<[^>]+>", "", t)
    return re.sub(r"\s+", "", t)


def main() -> int:
    page = next(iter(json.loads(SRC_JSON.read_text(encoding="utf-8"))["query"]["pages"].values()))
    rev = page["revisions"][0]
    revid = rev["revid"]
    ch_url = f"https://zh.wikisource.org/w/index.php?oldid={revid}"
    clean_src = _clean_ws(rev["slots"]["main"]["*"])

    chapters = [
        (
            "trungdung-01-than-doc",
            "Chương 1 · Giữ sự ngay thẳng ngay lúc một mình",
            "中庸 · 慎獨",
            "莫見乎隱，莫顯乎微，故君子慎其獨也",
            "Không có điều gì lộ rõ hơn những thói quen nhỏ khi không ai để ý. *Thận độc* nhắc ta nuôi dưỡng **nếp sống thật và giấc ngủ–hơi thở điều độ ở nơi riêng tư** (*Hằng thái*), thay vì chỉ diễn khi bước vào phòng chụp ảnh hay cuộc họp.",
            [
                ("隱", "暗處細節", "Ẩn", "Những thói quen nhỏ lặp lại lúc không có người nhìn"),
                ("微", "細微起念", "Vi", "Dấu hiệu căng thẳng rất khẽ trên nhịp thở và đôi vai"),
                ("慎獨", "獨處自持", "Thận độc", "Tự giữ chừng mực nhẹ nhàng ngay cả khi ở một mình"),
            ],
            "Sự chân thật với bản thân tạo cảm giác an tâm bền vững hơn mọi nỗ lực tạo dáng bên ngoài.",
        ),
        (
            "trungdung-02-trung-hoa",
            "Chương 2 · Cảm xúc phát ra đúng mức là Hòa",
            "中庸 · 中與和",
            "喜怒哀樂之未發，謂之中；發而皆中節，謂之和",
            "Câu nói kinh điển bậc nhất của *Trung Dung*: **trước khi cảm xúc khởi lên thì giữ tâm ngay ngắn (*Trung*); lúc biểu lộ ra vẫn vừa vặn đúng mực thì gọi là *Hòa***. Đây chính là nền tảng *Cương nhu* đối thoại thẳng sang *Wundt (1902)* (#36).",
            [
                ("未發", "平靜基線", "Trung", "Khoảng lặng nền giúp quan sát cảm xúc không bị cuốn đi"),
                ("中節", "合宜分寸", "Trung tiết", "Vui buồn đều bộc lộ tự nhiên, không dồn nén hay quá đà"),
                ("和", "身心和暢", "Khí sắc như vận", "Sự hài hòa khiến ánh mắt, giọng nói và nét mặt dễ chịu"),
            ],
            "Không phải kiềm chế cảm xúc cứng nhắc; cảm xúc được nhận diện và tiết độ hợp lý mới thực sự lành mạnh.",
        ),
        (
            "trungdung-03-hoc-hoi-tinh-tao",
            "Chương 3 · Học rộng, hỏi kỹ và làm trọn vẹn",
            "中庸 · 五步修學",
            "博學之，審問之，慎思之，明辨之，篤行之",
            "Năm bước rèn tư duy sáng suốt: **học rộng, hỏi rõ, nghĩ kỹ, phân biệt rành mạch và thực hành chắc chắn**. Khi đọc bất kỳ nhận định nào về tướng mạo hay chỉ tay, năm bước này giữ ta đứng vững trên nền thực chứng.",
            [
                ("審問", "仔細詢問", "Thẩm vấn", "Kiểm chứng nguồn gốc và bối cảnh trước khi tin"),
                ("明辨", "清楚分辨", "Minh biện", "Tách bạch sự thật sinh lý với định kiến ngoại hình"),
                ("篤行", "踏實執行", "Đốc hành", "Biến kiến thức thành thói quen chăm sóc thân tâm hằng ngày"),
            ],
            "Đặt câu hỏi phản biện giúp bảo vệ cả chính mình lẫn người khác khỏi các lời phán võ đoán.",
        ),
        (
            "trungdung-04-dong-bien-hoa",
            "Chương 4 · Rõ ràng, chuyển động rồi tự đổi mới",
            "中庸 · 動變與化",
            "動則變，變則化",
            "Chỉ sáu chữ nhưng nói trọn triết lý **nếp sống chuyển hóa diện mạo**: có hành động kiên trì thì tạo thay đổi, thay đổi đủ lâu thì hóa thành thói quen tự nhiên (*Thời thái* nối dài thành *Hằng thái* tốt lành).",
            [
                ("動", "實踐行動", "Động", "Bắt đầu từ một điều chỉnh nhỏ hôm nay"),
                ("變", "顯著改變", "Biến", "Cảm nhận sự nhẹ nhõm hơn sau vài tuần đều đặn"),
                ("化", "自然成習", "Hóa", "Nét điềm tĩnh trở thành phong thái tự nhiên không gồng"),
            ],
            "Mỗi người thay đổi theo nhịp độ riêng; so sánh tiến bộ của hôm nay với tuần trước là đủ.",
        ),
        (
            "trungdung-05-chan-thanh-lam-goc",
            "Chương 5 · Thành thật là đầu cuối của mọi việc",
            "中庸 · 誠為根本",
            "誠者，物之終始，不誠無物",
            "Nét mặt có thể bắt chước thoáng qua, nhưng sự **nhất quán và chân thành (*Thành*)** mới giữ được niềm tin dài lâu trong công việc lẫn đời sống gia đình — đúng trọng tâm *Tâm & Ngôn hành* đứng trên mọi nét mặt.",
            [
                ("誠", "真實一貫", "Thành", "Lời nói, thái độ và việc làm khớp nhau qua thời gian"),
                ("終始", "貫徹始終", "Chung thủy", "Sự bền bỉ tạo nên độ tin cậy vững chắc"),
                ("無物", "失去根基", "Dung quý chỉnh", "Hình thức trống rỗng thiếu chân thật sẽ khó đứng vững"),
            ],
            "Đánh giá một con người cần thời gian cùng làm việc và đối thoại thật, không qua vài giây nhìn ảnh.",
        ),
        (
            "trungdung-06-bat-dong-nhi-kinh",
            "Chương 6 · Chưa nói vẫn tỏ nét tĩnh tại",
            "中庸 · 不動而敬・不言而信",
            "君子不動而敬，不言而信",
            "Lời khép đĩnh đạc cho cặp sách thứ **18**: khi bên trong lắng sạch, chân thành và ngay thẳng (*Thần cốt* vững vàng), ngay cả lúc chưa cử động hay cất tiếng, **phong thái vẫn toát lên sự tôn trọng và đáng tin** (*Tình thái* ôn hòa).",
            [
                ("不動", "靜定姿態", "Thần cốt", "Dáng ngồi thoải mái nhưng vững chãi và tôn trọng"),
                ("不言", "默然相感", "Thần khí", "Cảm giác bình an truyền qua ánh mắt dịu và hơi thở đều"),
                ("而信", "自然信任", "Tình thái", "Sự tin cậy lớn lên tự nhiên từ uy tín đã tích lũy"),
            ],
            "Thực hành 7 ngày: trước khi mở lời trong cuộc họp quan trọng, dừng 2 nhịp thở êm để giọng nói ấm và rõ ràng.",
        ),
    ]

    for slug, _, _, quote_zh, _, _, _ in chapters:
        needle = re.sub(r"\s+", "", quote_zh)
        assert needle in clean_src, f"Trích dẫn KHÔNG khớp nguyên văn Wikisource ở {slug}: {quote_zh}"

    md_parts = [
        "**Tác giả:** *Lễ Ký · Thiên thứ 31: Trung Dung* (中庸)",
        "",
        f"**Nguồn công cộng:** {SRC_READABLE_URL} (mã bản: {revid}) · Cặp đối chiếu thứ 18",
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

    title_vi = "Lễ Ký · Trung Dung"
    subtitle = "Bản dịch chọn lọc 6 đoạn về cân bằng cảm xúc, thận độc và phong thái chân thành"
    author = "Lễ Ký (Kinh điển Nho gia · Song ngữ Hán–Việt)"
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
            "Tuyển chọn 6 đoạn cốt lõi từ thiên Trung Dung (Lễ Ký, thiên 31) về thận độc, cân bằng cảm xúc "
            "(Trung–Hòa), năm bước học hỏi phản biện, sự chuyển hóa qua thói quen, tính chân thành và phong thái tĩnh."
        ),
        "monographs": monographs,
    }
    idx_text = json.dumps(index_payload, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "禮記·中庸 (Li Ji — Zhong Yong)",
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

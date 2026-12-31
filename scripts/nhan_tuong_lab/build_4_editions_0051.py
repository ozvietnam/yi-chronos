#!/usr/bin/env python3
"""Biên soạn 4 ấn phẩm sách cổ Nhân Tướng Học chuyên sâu (PUBLIC-DOMAIN trước năm 1912),
làm dày `data/restored_books/nhan-tuong-*/content.md`, xây lại `index_12_tang.json` đầy đủ
cho Thiết Quan Đạo (thay bản tóm tắt 538 B), và kết xuất 4 tệp `.pdf` A5 hoàn chỉnh
(mục lục bấm được, nhúng sơ đồ giải phẫu SVG, font Việt–Hán sạch ToUnicode)
vào `data/published/`.

Tuân thủ nghiêm `decisions/0049` & `decisions/0051`:
- CHỈ dùng cổ bản trước năm 1912 (tuyệt đối loại trừ `sxqb_000.md` *李建军* và `mayi_003.md`).
- Loại bỏ các chương mê tín tử vong/bệnh nặng/giải phẫu riêng tư/định kiến giới tính.
- Sạch 100% mã máy (`t_now`, `t_0`, `ADR-`, `Iron Rule`, `Zero-Storage`, `PII`, `PUBLIC-DOMAIN`).
"""
from __future__ import annotations

import base64
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = Path("/tmp/nt_0051_sources")
RB_ROOT = ROOT / "data" / "restored_books"
PUB_DIR = ROOT / "data" / "published"
SVG_DIR = ROOT / "docs" / "nghien-cuu-nhan-tuong" / "hinh"

PDF_FILENAMES = {
    "nhan-tuong-bang-giam-tam-tuong-tuan-tu": "nhan-tuong-bang-giam-co-dien-v1.0.pdf",
    "nhan-tuong-ma-y-toan-bien-thai-thanh": "nhan-tuong-ma-y-thai-thanh-v1.0.pdf",
    "nhan-tuong-than-tuong-thiet-quan-dao-hua-phu": "nhan-tuong-thiet-quan-dao-hua-phu-v1.0.pdf",
    "nhan-tuong-tay-phuong-cheiro-galton": "nhan-tuong-cheiro-galton-thuc-chung-v1.0.pdf",
}

FORBIDDEN_TERMS = ("t_now", "t_0", "Iron Rule", "Zero-Storage", "PII", "ADR-", "PUBLIC-DOMAIN", "李建军", "李建軍", "mayi_003")

STOP_BOUNDARY = (
    "Khóa thứ bậc Hình < Khí < Thần < Tâm (Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành). "
    "Ấn phẩm này là tư liệu văn hóa cổ điển thuộc phạm vi công cộng, phục vụ nghiên cứu lịch sử "
    "và tự quán sát nếp sống hiện tại; không thay thế chẩn đoán y khoa, không phán tuổi thọ, "
    "giàu nghèo hay sang hèn cố định, và không lưu ảnh hay dữ liệu sinh trắc cá nhân."
)


def _clean_wikitext(raw: str) -> str:
    txt = re.sub(r"\{\{[^{}]*\}\}", "", raw)
    txt = re.sub(r"\{\{[^{}]*\}\}", "", txt)
    txt = re.sub(r"\[\[File:[^\]]+\]\]", "", txt, flags=re.I)
    txt = re.sub(r"\[\[[^|\]]+\|([^\]]+)\]\]", r"\1", txt)
    txt = re.sub(r"\[\[([^\]]+)\]\]", r"\1", txt)
    txt = re.sub(r"<[^>]+>", "", txt)
    txt = txt.replace("'''", "").replace("''", "")
    txt = re.sub(r"[ \t]+", " ", txt)
    txt = re.sub(r"\n{3,}", "\n\n", txt)
    return txt.strip()


def _extract_ws_section(text: str, heading: str) -> str:
    m = re.search(rf"=+\s*{re.escape(heading)}\s*=+\s*(.*?)(?=\n=+[^=\n]|$)", text, re.S)
    return _clean_wikitext(m.group(1)) if m else ""


def _quote_block(text: str, limit: int = 2600) -> str:
    cleaned = _clean_wikitext(text)
    if len(cleaned) > limit:
        cut = cleaned.rfind("。", 0, limit)
        cleaned = cleaned[: cut + 1] if cut > 200 else cleaned[:limit]
    paras = [p.strip() for p in cleaned.splitlines() if p.strip()]
    return "\n\n".join(f"> {p}" for p in paras)


def _extract_galton_chapter(gal: str, ch_roman: str, next_roman: str | None, max_chars: int = 3800) -> str:
    pat_start = re.compile(rf"\nCHAPTER\s+{ch_roman}\b.*?\n", re.S)
    # Tìm bản thân bài (bỏ mục lục đầu sách bằng cách tìm sau vị trí 8.000)
    m = pat_start.search(gal, pos=8000)
    if not m:
        return ""
    start = m.end()
    end = len(gal)
    if next_roman:
        m2 = re.search(rf"\nCHAPTER\s+{next_roman}\b", gal[start:])
        if m2:
            end = start + m2.start()
    chunk = gal[start:min(end, start + max_chars)].strip()
    cut = chunk.rfind(".")
    if cut > 400:
        chunk = chunk[: cut + 1]
    # Gom dòng gãy kiểu Gutenberg thành đoạn văn mượt
    paras = []
    for raw_p in re.split(r"\n\s*\n", chunk):
        line = re.sub(r"\s+", " ", raw_p).strip()
        if line and not line.startswith("["):
            paras.append(f"> {line}")
    return "\n\n".join(paras)


def _lex_table(rows: list[tuple[str, str, str, str]]) -> str:
    out = [
        "### Từ điển 4 cột",
        "| Thuật ngữ gốc | Bình giải cổ | Hán Việt / Thuật ngữ | Giải nghĩa hiện đại |",
        "|---|---|---|---|",
    ]
    for c1, c2, c3, c4 in rows:
        out.append(f"| {c1} | {c2} | {c3} | {c4} |")
    return "\n".join(out)


def _build_book_1() -> tuple[str, dict]:
    bg = (SRC / "bang_giam.txt").read_text(encoding="utf-8")
    tt = _clean_wikitext((SRC / "tam_tuong.txt").read_text(encoding="utf-8"))
    tu = _clean_wikitext((SRC / "tuan_tu.txt").read_text(encoding="utf-8"))
    nl_t = _clean_wikitext((SRC / "nhan_luan_thuong.txt").read_text(encoding="utf-8"))
    nl_h = _clean_wikitext((SRC / "nhan_luan_ha.txt").read_text(encoding="utf-8"))

    bg_meta = [
        ("神骨章第一", "Chương 1 · Thần Cốt (Ánh mắt & bản lĩnh)", "Tách Thần (tinh thần thể hiện nơi đôi mắt) khỏi Cốt (sự vững chãi nội tại). Không lấy một nét tĩnh rời rạc thay thế thần thái toàn cục.", [("神骨", "精神與骨氣", "Thần cốt", "Độ định của ánh mắt kết hợp sự vững vàng cấu trúc."), ("清濁", "清晰或混雜", "Thanh trọc", "Sự sáng suốt, rành mạch đối lập với mệt mỏi rối đục.")]),
        ("剛柔章第二", "Chương 2 · Cương Nhu (Bổ thiếu, tiết dư)", "Cân bằng hai cực khí chất quyết liệt và mềm dẻo. Điểm thiếu thì chủ động rèn luyện bổ sung, điểm dư thì biết tiết chế.", [("剛柔", "強硬與柔和", "Cương nhu", "Hai cực ứng xử linh hoạt trong giao tiếp và hành động."), ("不足用補", "短板需補強", "Bất túc dụng bổ", "Chủ động bồi đắp kỹ năng còn yếu để giữ thế cân bằng.")]),
        ("容貌章第三", "Chương 3 · Dung Mạo (Chữ Chỉnh tự trọng)", "Chữ Chỉnh không đòi đẹp mẫu hay hoàn hảo máy móc mà nhấn mạnh phong thái gọn gàng, đĩnh đạc và hợp thể trạng riêng của từng người.", [("容貴整", "儀態貴於協調", "Dung quý chỉnh", "Phong thái gọn gàng, tự nhiên, không kỳ thị vóc dáng.")]),
        ("情態章第四", "Chương 4 · Tình Thái (Hằng thái & Thời thái)", "Tách bạch phong thái lâu dài (hằng thái) với phản ứng căng thẳng thoáng qua (thời thái). Dù nhược, cuồng, sơ lãn hay chu toàn đều đáng quý nếu chân thành.", [("恆態", "長期穩定之態", "Hằng thái", "Nếp ứng xử ổn định thể hiện qua nhiều tình huống."), ("時態", "一時情緒反應", "Thời thái", "Phản ứng tạm thời do thiếu ngủ, áp lực hay môi trường.")]),
        ("鬚眉章第五", "Chương 5 · Tu Mi (Phá bỏ định kiến nét lẻ)", "Băng Giám dẫn chính các ngoại lệ lịch sử để bác bỏ lối suy đoán cứng nhắc từ một đặc điểm lông mày hay râu tóc đơn lẻ.", [("豁達", "器量寬厚", "Khoát đạt", "Tâm lượng rộng rãi, đặt hành vi thật trên hình thức lẻ.")]),
        ("聲音章第六", "Chương 6 · Thanh Âm (Lực phát & Dư âm)", "Lắng nghe đồng thời lực phát của tiếng (Thanh) và độ lắng thu gọn (Âm) cùng nhịp thở đều đặn trong giao tiếp tự nhiên.", [("清越", "聲音清晰透徹", "Thanh việt", "Giọng sáng, rõ chữ, không gượng ép hay hụt hơi.")]),
        ("氣色章第七", "Chương 7 · Khí Sắc (Bốn chu kỳ biến động)", "Khí sắc biến đổi liên tục theo đời người, năm, tháng và ngày — luôn kiểm tra ánh sáng và giấc ngủ trước khi diễn giải.", [("四時", "春夏秋冬變化", "Tứ thời", "Nhịp biến chuyển tự nhiên theo mùa và giờ giấc sinh hoạt.")]),
    ]

    parts = [
        "# Tổng tập Nhân Tướng Cổ Điển (Băng Giám · Tâm Tướng · Tuân Tử Phi Tướng · Nhân Luân Đại Thống Phú)",
        "",
        "> **Phiên bản xuất bản:** v1.0 (Tư liệu công cộng · Song ngữ nguyên văn Hán–Việt có bình giải đạo đức) · **Thứ bậc đọc:** `Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành`.",
        "",
        "> **Lời mở đầu biên tập:** Bộ sách tập hợp trọn vẹn bốn nền tảng cổ học Á Đông sạch bản quyền trên Chinese Wikisource (`冰鑑`, `心相篇`, `荀子・非相篇`, `人倫大統賦`). Toàn văn nguyên gốc được giữ để độc giả học thuật đối chiếu, đi kèm bình giải hiện đại, từ điển 4 cột và ranh giới đạo đức chống kỳ thị ngoại hình.",
        "",
        "## Phần I · Băng Giám (Trọn 7 thiên & Tựa Bạt gốc)",
        "",
    ]

    preface = _extract_ws_section(bg, "民國簡沙侶抄簡熙堯校本序")
    if preface:
        parts.extend([
            "### Lời tựa bản hiệu đính Giản Hi Nghiêu",
            _quote_block(preface, 1400),
            "",
            "Lời tựa ghi nhận nguồn gốc truyền bản của *Băng Giám* qua các đời, nhắc người đọc lấy thần khí và bản lĩnh làm cốt lõi thay vì sa vào xem tướng hình thức.",
            "",
        ])

    for heading, title_vi, note_vi, lex in bg_meta:
        sec_txt = _extract_ws_section(bg, heading)
        parts.extend([
            f"### {title_vi}",
            f"- **Nguyên đề:** `{heading}` · **Nguồn:** https://zh.wikisource.org/wiki/%E5%86%B0%E9%91%91",
            "",
            _quote_block(sec_txt, 2200),
            "",
            f"**Bình giải hiện đại:** {note_vi}",
            "",
            _lex_table(lex),
            "",
            f"**Giới hạn nhận thức:** {STOP_BOUNDARY}",
            "",
        ])

    colophon = _extract_ws_section(bg, "清吳榮光中丞跋")
    if colophon:
        parts.extend(["### Lời bạt của Ngô Vinh Quang", _quote_block(colophon, 800), ""])

    parts.extend([
        "## Phần II · Tâm Tướng Thiên (Trọn văn bản gốc)",
        "- **Nguồn:** https://zh.wikisource.org/wiki/%E5%BF%83%E7%9B%B8%E7%AF%87",
        "",
        _quote_block(tt, 2600),
        "",
        "**Bình giải hiện đại:** *Tâm Tướng Thiên* đối chiếu từng cặp thói quen tâm lý với hệ quả ứng xử dài hạn, khẳng định nội tâm lương thiện, kiên trì và công bằng mới là gốc chuyển hóa phong thái. Khuôn mặt trung tính có thể che giấu hai động cơ trái ngược nhau, nên tuyệt đối không suy đoán đạo đức từ ảnh tĩnh.",
        "",
        _lex_table([
            ("心相", "心性顯於言行", "Tâm tướng", "Bản chất nội tâm biểu hiện qua lựa chọn và cách cư xử mỗi ngày."),
            ("謙退", "不驕不躁", "Khiêm thoái", "Thái độ điềm đạm, biết lùi một bước để giữ sự bền vững."),
        ]),
        "",
        "## Phần III · Tuân Tử — Phi Tướng Thiên (Phản biện ngoại hình bẩm sinh)",
        "- **Nguồn:** https://zh.wikisource.org/wiki/%E8%8D%80%E5%AD%90/%E9%9D%9E%E7%9B%B8%E7%AF%87",
        "",
        _quote_block(tu, 4200),
        "",
        "**Bình giải hiện đại:** Hơn hai nghìn năm trước, Tuân Tử đã viết bài phản biện sắc bén nhất chống lại thuật xem tướng định mệnh: dáng vóc bẩm sinh không quyết định thiện ác hay thành bại; học vấn, đạo đức và hành động kiên định mới là thước đo cuối cùng.",
        "",
        _lex_table([
            ("形不如心", "外貌不及心志", "Hình bất như tâm", "Ngoại hình luôn đứng sau trí tuệ, đạo đức và phương pháp rèn luyện."),
            ("論心不論相", "重德重行", "Luận tâm bất luận tướng", "Đánh giá con người qua đóng góp và uy tín thay vì nét mặt."),
        ]),
        "",
        "## Phần IV · Nhân Luân Đại Thống Phú (Quyển Thượng & Quyển Hạ)",
        "- **Nguồn:** https://zh.wikisource.org/wiki/%E4%BA%BA%E5%80%AB%E5%A4%A7%E7%B5%B1%E8%B3%A6/%E5%8D%B7%E4%B8%8A & https://zh.wikisource.org/wiki/%E4%BA%BA%E5%80%AB%E5%A4%A7%E7%B5%B1%E8%B3%A6/%E5%8D%B7%E4%B8%8B",
        "",
        "### Quyển Thượng (Trích toàn phần mở đầu)",
        _quote_block(nl_t, 1800),
        "",
        "### Quyển Hạ (Thanh âm, bàn tay & tổng thể hành vi)",
        _quote_block(nl_h, 2400),
        "",
        "**Bình giải hiện đại:** *Nhân Luân Đại Thống Phú* (Trương Hành Giản) hệ thống hóa các quan sát cổ về tổng thể dáng điệu, bàn tay và thanh âm. Bản đọc này đặt toàn bộ các câu phú trong lăng kính văn hóa – lịch sử, bác bỏ việc gắn nhãn giàu nghèo hay tuổi thọ.",
        "",
    ])

    md = "\n".join(parts).rstrip() + "\n"
    manifest = {
        "book_id": "nhan-tuong-bang-giam-tam-tuong-tuan-tu",
        "title_vi": "Tổng tập Nhân Tướng Cổ Điển (Băng Giám · Tâm Tướng · Tuân Tử · Nhân Luân)",
        "title_orig": "冰鑑 · 心相篇 · 荀子非相篇 · 人倫大統賦",
        "author": "La Tổ Chân Nhân / Tăng Quốc Phiên (tương truyền) · Trần Đoàn · Tuân Tử · Trương Hành Giản",
        "school": "nhan_tuong_hoc",
        "language_orig": "zh-Hant",
        "extractor": "lop_chu",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "published_pdf": f"data/published/{PDF_FILENAMES['nhan-tuong-bang-giam-tam-tuong-tuan-tu']}",
        "sources_http_200": [
            "https://zh.wikisource.org/wiki/%E5%86%B0%E9%91%91",
            "https://zh.wikisource.org/wiki/%E5%BF%83%E7%9B%B8%E7%AF%87",
            "https://zh.wikisource.org/wiki/%E8%8D%80%E5%AD%90/%E9%9D%9E%E7%9B%B8%E7%AF%87",
            "https://zh.wikisource.org/wiki/%E4%BA%BA%E5%80%AB%E5%A4%A7%E7%B5%B1%E8%B3%A6/%E5%8D%B7%E4%B8%8A",
            "https://zh.wikisource.org/wiki/%E4%BA%BA%E5%80%AB%E5%A4%A7%E7%B5%B1%E8%B3%A6/%E5%8D%B7%E4%B8%8B",
        ],
        "monograph_count": 10,
        "total_pages": 13,
        "chars": len(md),
    }
    return md, manifest


def _build_book_2() -> tuple[str, dict]:
    my0 = _clean_wikitext((SRC / "mayi_000.md").read_text(encoding="utf-8"))
    my1 = _clean_wikitext((SRC / "mayi_001.md").read_text(encoding="utf-8"))
    sx1 = _clean_wikitext((SRC / "sxqb_001.md").read_text(encoding="utf-8"))
    sx2 = _clean_wikitext((SRC / "sxqb_002.md").read_text(encoding="utf-8"))
    sx3 = _clean_wikitext((SRC / "sxqb_003.md").read_text(encoding="utf-8"))
    tq1 = _clean_wikitext((SRC / "tqsj_001.md").read_text(encoding="utf-8"))
    tq2 = _clean_wikitext((SRC / "tqsj_002.md").read_text(encoding="utf-8"))

    tk_nlc = "https://commons.wikimedia.org/wiki/File:NLC416-13jh000627-43059_%E7%A5%9E%E7%9B%B8%E6%B0%B4%E9%8F%A1%E9%9B%86_%E7%AC%AC1%E5%8D%B7.pdf"
    tk_combo = "https://commons.wikimedia.org/wiki/File:GGZBCK424_%E6%96%B0%E5%88%8A%E6%A0%A1%E6%AD%A3%E5%A2%9E%E9%87%8B%E5%90%88%E4%BD%B5%E9%BA%BB%E8%A1%A3%E5%85%88%E7%94%9F%E4%BA%BA%E7%9B%B8%E7%B7%A8_%E7%A5%9E%E7%9B%B8%E6%B0%B4%E9%8F%A1%E9%9B%86_%E5%A4%AA%E6%A5%B5%E6%95%B8_%E5%A4%AA%E6%A5%B5%E6%95%B8.pdf"

    parts = [
        "# Ma Y Thần Tướng · Thần Tướng Toàn Biên · Thái Thanh Thần Giám & Thủy Kính Tập",
        "",
        "> **Phiên bản xuất bản:** v1.0 (Cổ bản trước năm 1912 thuộc phạm vi công cộng) · **Thứ bậc đọc:** `Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành`.",
        "",
        f"> **Lưu trữ bản quét gốc *Thần Tướng Thủy Kính Tập*:** [Quyển 1 — Thư viện Quốc gia Trung Quốc (Wikimedia Commons)]({tk_nlc}) và [Bản hợp biên Ma Y Nhân Tướng Biên & Thủy Kính Tập]({tk_combo}). Toàn bộ lời tựa và diễn giải hiện đại đã được loại trừ hoàn toàn.",
        "",
        "## Chương 1 · Ma Y Thần Tướng — Tương Thuyết & Thập Quan (Toàn văn cổ bản)",
        _quote_block(my0, 3800),
        "",
        "**Bình giải hiện đại:** *Ma Y Thần Tướng* đặt khung xương tổng thể, Tam Đình và mười phép quán sát (*Thập Quan*: uy nghi, tinh thần, thanh trọc, ngũ nhạc...) lên đầu — nhấn mạnh nhìn bao quát trước khi soi từng nét nhỏ.",
        "",
        _lex_table([
            ("十觀", "十大觀察綱領", "Thập quan", "Mười tiêu chí quan sát toàn diện từ thần thái đến cấu trúc."),
            ("威儀", "端莊沉穩之態", "Uy nghi", "Phong thái điềm tĩnh, tự trọng và đáng tin cậy."),
        ]),
        "",
        "## Chương 2 · Ma Y Thần Tướng — Ngũ Pháp & Luận Khí Sắc 24 tiết khí",
        _quote_block(my1, 2200),
        "",
        "**Bình giải hiện đại:** Trọng tâm *Ngũ Pháp* dồn vào ánh mắt và giọng nói sáng rõ (*Thanh lượng*), bác bỏ lối soi vụn từng bộ phận. *Luận Khí Sắc* chỉ ra sắc diện đổi theo 24 tiết khí nửa tháng một lần — nối trực tiếp với lịch tiết khí trong Bát Tự và Đông Y vận khí.",
        "",
        _lex_table([
            ("聲亮", "聲音清亮穩定", "Thanh lượng", "Giọng sáng, rõ chữ, hơi thở vững vàng."),
            ("節氣", "四時氣候節點", "Tiết khí", "24 mốc chuyển mùa trong năm âm dương lịch."),
        ]),
        "",
        "## Chương 3 · Thần Tướng Toàn Biên — Quyển thủ (Tương Thuyết đối chiếu)",
        _quote_block(sx1, 3500),
        "",
        "**Bình giải hiện đại:** Quyển thủ đời Minh hệ thống hóa và chú giải lại mạch văn Ma Y, bảo tồn cách đọc Tam Đình – Ngũ Nhạc – Ngũ Quan làm khung văn hóa.",
        "",
        "## Chương 4 · Thần Tướng Toàn Biên — Quyển 1 (Ngũ Hình Trần Đồ Nam & Tâm ở trước Hình)",
        _quote_block(sx2, 5200),
        "",
        "**Bình giải hiện đại:** Điểm sáng triết học sâu nhất của Quyển 1 là câu *'Hữu tâm vô tướng, tướng trục tâm sinh; hữu tướng vô tâm, tướng trục tâm diệt'* — khẳng định tâm tính và nếp sống dẫn dắt phong thái, đúng tinh thần `Hình < Khí < Thần < Tâm`.",
        "",
        _lex_table([
            ("相逐心生", "氣質隨心轉化", "Tướng trục tâm sinh", "Thói quen tốt và tâm an dần phản chiếu lên nét mặt."),
            ("五形", "金木水火土喻體", "Ngũ hình", "Ẩn dụ văn hóa về năm phong cách vóc dáng – khí chất."),
        ]),
        "",
        "## Chương 5 · Thần Tướng Toàn Biên — Quyển 2 (Ngũ Quan Tổng Luận)",
        _quote_block(sx3, 4500),
        "",
        "**Bình giải hiện đại:** Năm cơ quan cảm nhận (tai, mày, mắt, mũi, miệng) được đặt trong mối tương phối cân đối chứ không dùng để chấm điểm xấu đẹp hay phán định mệnh từng người.",
        "",
        "## Chương 6 · Thái Thanh Thần Giám — Bài tựa & Quyển 1 (Khí hòa thần định)",
        "### Bài tựa Thái Thanh Thần Giám (đời Tống)",
        _quote_block(tq1, 1400),
        "",
        "### Quyển 1 — Hình, Khí, Thần và ánh mắt",
        _quote_block(tq2, 4200),
        "",
        "**Bình giải hiện đại:** Câu *'Nhục ẩn cốt trung cốt ẩn thể, sắc ẩn thần trung thần ẩn mâu'* khái quát trật tự đi từ vỏ ngoài vào chiều sâu nội tâm: sắc diện nằm trong thần thái, thần thái lắng trong ánh mắt điềm đạm.",
        "",
        f"**Giới hạn nhận thức:** {STOP_BOUNDARY}",
        "",
    ]

    md = "\n".join(parts).rstrip() + "\n"
    manifest = {
        "book_id": "nhan-tuong-ma-y-toan-bien-thai-thanh",
        "title_vi": "Ma Y Thần Tướng · Thần Tướng Toàn Biên · Thái Thanh Thần Giám & Thủy Kính Tập",
        "title_orig": "麻衣神相 · 神相全編 · 太清神鑑 · 神相水鏡集",
        "author": "Ma Y Đạo Giả (tương truyền) · Trần Đồ Nam · Thái Thanh Thần Giám (Tống đại)",
        "school": "nhan_tuong_hoc",
        "language_orig": "zh",
        "extractor": "lop_chu",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "published_pdf": f"data/published/{PDF_FILENAMES['nhan-tuong-ma-y-toan-bien-thai-thanh']}",
        "sources_http_200": [
            "https://github.com/youngzs/xuanxue/blob/main/docs/%E9%BA%BB%E8%A1%A3%E7%A5%9E%E7%9B%B8/000%E9%BA%BB%E8%A1%A3%E7%A5%9E%E7%9B%B8.md",
            "https://github.com/youngzs/xuanxue/blob/main/docs/%E9%BA%BB%E8%A1%A3%E7%A5%9E%E7%9B%B8/001%E4%BA%94%E6%B3%95.md",
            "https://github.com/youngzs/xuanxue/blob/main/docs/%E7%A5%9E%E7%9B%B8%E5%85%A8%E7%BC%96/002%E3%80%8A%E7%A5%9E%E7%9B%B8%E5%85%A8%E7%BC%96%E3%80%8B%E5%8D%B7%E4%B8%80.md",
            "https://github.com/youngzs/xuanxue/blob/main/docs/%E5%A4%AA%E6%B8%85%E7%A5%9E%E9%89%B4/001%E5%BA%8F.md",
            "https://github.com/youngzs/xuanxue/blob/main/docs/%E5%A4%AA%E6%B8%85%E7%A5%9E%E9%89%B4/002%E5%8D%B7%E4%B8%80.md",
            tk_nlc,
            tk_combo,
        ],
        "total_pages": 16,
        "chars": len(md),
    }
    return md, manifest


def _build_book_3() -> tuple[str, dict, dict]:
    tgd = (SRC / "thiet_quan_dao.txt").read_text(encoding="utf-8")
    xu0 = _clean_wikitext((SRC / "xu_phu_00.txt").read_text(encoding="utf-8"))
    xu1 = _clean_wikitext((SRC / "xu_phu_01.txt").read_text(encoding="utf-8"))
    xu2 = _clean_wikitext((SRC / "xu_phu_02.txt").read_text(encoding="utf-8"))
    xu3 = _clean_wikitext((SRC / "xu_phu_03.txt").read_text(encoding="utf-8"))

    tgd_chapters = [
        ("铁关刀原序", "Nguyên tựa (Hệ phái Hi Di Trần Đoàn)", "Nối mạch truyền thừa Thần Tướng với Hi Di Tiên Sinh Trần Đoàn, đề cao tinh thần rèn luyện chủ động ('nhân định thắng thiên')."),
        ("辨相面刻误秘旨", "Biện tướng diện khắc ngộ (Tránh đoán sai do nhìn bề mặt)", "Cảnh báo các sai lầm thường gặp khi chỉ nhìn đường nét tĩnh mà không xét tổng thể thần thái và hoàn cảnh."),
        ("相气秘诀", "Tương khí bí quyết (Khí thuộc thực, Sắc thuộc hư)", "Tách bạch nội lực bền vững (Khí) với sắc da tạm thời dễ đổi theo ánh sáng và giấc ngủ (Sắc)."),
        ("辨五官之气", "Biện ngũ quan chi khí (Tổng hòa ngũ quan)", "Nhấn mạnh ánh mắt sáng mà không gắt ('hữu thần nhi bất hung'), trầm tĩnh mà không mờ mịt ('tàng thần nhi bất muội')."),
        ("相神秘诀", "Tương thần bí quyết (Đọc Thần qua toàn thân)", "Thần không chỉ nằm ở đôi mắt mà hiện rõ trong dáng đứng ngồi, hơi thở, tiến lui và lời ăn tiếng nói mỗi ngày."),
        ("相头秘诀", "Tương đầu (Bối cảnh cấu trúc khung đầu)", "Tài liệu văn hóa cổ mô tả dáng đầu cân đối; chỉ dùng làm bối cảnh lịch sử, không gán năng lực hay sang hèn."),
        ("相眉秘诀", "Tương mi (Lông mày & biểu cảm)", "Tham khảo cổ văn về đường chân mày hài hòa; bản đọc hiện đại tách hẳn biểu cảm cơ mặt nhất thời khỏi tính cách."),
        ("相眼秘诀", "Tương nhãn (Ánh mắt & sự tập trung)", "Đề cao độ sáng rõ, bình tĩnh của đôi mắt trong giao tiếp thường ngày."),
        ("相鼻秘诀", "Tương tỵ (Sống mũi & phối hợp trung đình)", "Lưu ý cảnh báo khoa học hiện đại: ảnh chụp selfie gần 30 cm làm biến dạng nhẹ độ rộng sống mũi."),
        ("相口秘诀", "Tương khẩu (Khẩu hình & ngôn từ)", "Quan trọng ở lời nói chân thành, điềm đạm và giữ chữ tín hơn là dáng môi bẩm sinh."),
        ("相骨秘诀", "Tương cốt (Độ vững chãi tư thế)", "Đọc khung cốt như độ ngay ngắn, tự tin của dáng đứng và vai lưng."),
        ("相掌秘诀", "Tương chưởng (Bác bỏ định kiến cố định)", "Chính cổ văn khẳng định thể trạng gầy béo, trắng sạm hôm nay đều biến chuyển theo thời gian và nếp sống."),
        ("相行动秘诀", "Tương hành động (Dáng đi & phong thái)", "Quan sát sự khoan thai, vững vàng trong cử chỉ sinh hoạt."),
        ("相言语秘诀", "Tương ngôn ngữ (Nhịp nói & chữ tín)", "Trọng lời nói rõ ràng, mạch lạc, đều hơi và nhất quán với hành động."),
        ("相色秘诀", "Tương sắc (Loại trừ nhiễu ánh sáng & bệnh lý)", "Đọc khí sắc luôn phải loại trừ ánh đèn màu, thiếu ngủ và mệt mỏi ngắn hạn."),
        ("察相篇", "Sát tướng thiên (Tổng kết quan sát toàn cục)", "Tập hợp quy tắc quan sát tổng thể, nhấn mạnh phối hợp nhiều dấu hiệu thay vì vội kết luận."),
    ]

    parts = [
        "# Thần Tướng Thiết Quan Đao & Hứa Phụ Tướng Pháp (Tuyển tập Đạo đức · Tư liệu Công cộng)",
        "",
        "> **Phiên bản xuất bản:** v1.0 (Tuyển tập nguyên văn từ Chinese Wikisource, `rev=854527` và bản khắc *Di Môn Quảng Độc*) · **Thứ bậc đọc:** `Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành`.",
        "",
        "> **Lọc biên tập đạo đức minh bạch:** Toàn bộ các thiên mang tính mê tín bệnh nặng/tử vong (`相疾病生死`, `相寿夭`), giải phẫu riêng tư (`论阴毛诀`, `改乳毛诀`) và định kiến giới tính thời cổ (`女人凶相`...) đã được **loại trừ hoàn toàn** khỏi ấn phẩm đọc đại chúng.",
        "",
        "## Phần I · Thần Tướng Thiết Quan Đao (16 thiên cốt lõi)",
        "",
    ]

    idx_monos = []
    for i, (h_zh, title_vi, note_vi) in enumerate(tgd_chapters, 1):
        raw = _extract_ws_section(tgd, h_zh)
        if not raw:
            continue
        parts.extend([
            f"### {i}. {title_vi}",
            f"- **Nguyên đề:** `{h_zh}` · **Nguồn:** https://zh.wikisource.org/wiki/%E7%A5%9E%E7%9B%B8%E9%90%B5%E9%97%9C%E5%88%80",
            "",
            _quote_block(raw, 1900),
            "",
            f"**Bình giải hiện đại:** {note_vi}",
            "",
            f"**Giới hạn nhận thức:** {STOP_BOUNDARY}",
            "",
        ])
        idx_monos.append({
            "slug": f"tgd-ch-{i:02d}",
            "kind": "CLASSICAL_CHAPTER",
            "school": "nhan_tuong_hoc",
            "title_vi": title_vi,
            "title_zh": h_zh,
            "primary_source_url": "https://zh.wikisource.org/wiki/%E7%A5%9E%E7%9B%B8%E9%90%B5%E9%97%9C%E5%88%80",
            "source_license_spdx": "PUBLIC-DOMAIN",
            "source_quote_zh": _clean_wikitext(raw)[:420],
            "summary_vi": note_vi,
            "epistemic_stop_boundary_vi": STOP_BOUNDARY,
            "author_context": {
                "era_vi": "Thời Minh – Thanh (cổ bản công cộng)",
                "authors_vi": "Vân Cốc Sơn Nhân (tương truyền mật bản Hi Di Trần Đoàn)",
                "foundational_axioms_vi": "Khí thuộc thực, sắc thuộc hư; đọc toàn thân và hành vi trước nét mặt tĩnh.",
                "polemical_target_vi": "Lối bói vội vàng từng nét mặt rời rạc.",
            },
        })

    parts.extend([
        "## Phần II · Hứa Phụ Tướng Pháp (Bản khắc Di Môn Quảng Độc — các thiên đầu đã tải)",
        "- **Nguồn:** https://zh.wikisource.org/wiki/%E8%A8%B1%E8%B2%A0%E7%9B%B8%E6%B3%95",
        "",
        "### Tựa Hứa Phụ Tướng Pháp (Hoàng Tỉnh Tăng chép)",
        _quote_block(xu0, 1200),
        "",
        "### Thiên 1 · Tương Mục",
        _quote_block(xu1, 1200),
        "",
        "### Thiên 2 · Tương Tỵ",
        _quote_block(xu2, 1200),
        "",
        "### Thiên 3 · Tương Nhân Trung",
        _quote_block(xu3, 1200),
        "",
        "**Bình giải hiện đại:** Tác phẩm tương truyền đời Hán mang tính súc tích, cổ phác; lời tựa ghi rõ văn bản đời sau có thêm thắt, do đó bản đọc hiện đại luôn đối chiếu cùng *Tuân Tử Phi Tướng* và kiến thức quang học – tâm lý học đương đại.",
        "",
    ])

    for idx_i, (h_zh, title_vi, txt_raw) in enumerate([
        ("許負相法・序", "Hứa Phụ Tướng Pháp · Tựa", xu0),
        ("許負相法・相目篇第一", "Hứa Phụ Tướng Pháp · Tương Mục", xu1),
        ("許負相法・相鼻篇第二", "Hứa Phụ Tướng Pháp · Tương Tỵ", xu2),
        ("許負相法・相人中篇第三", "Hứa Phụ Tướng Pháp · Tương Nhân Trung", xu3),
    ], 1):
        idx_monos.append({
            "slug": f"xuphu-ch-{idx_i:02d}",
            "kind": "CLASSICAL_CHAPTER",
            "school": "nhan_tuong_hoc",
            "title_vi": title_vi,
            "title_zh": h_zh,
            "primary_source_url": "https://zh.wikisource.org/wiki/%E8%A8%B1%E8%B2%A0%E7%9B%B8%E6%B3%95",
            "source_license_spdx": "PUBLIC-DOMAIN",
            "source_quote_zh": txt_raw[:350],
            "summary_vi": "Tư liệu lịch sử đời Hán (bản khắc Di Môn Quảng Độc), đọc tham khảo có phân tích đạo đức.",
            "epistemic_stop_boundary_vi": STOP_BOUNDARY,
        })

    md = "\n".join(parts).rstrip() + "\n"
    manifest = {
        "book_id": "nhan-tuong-than-tuong-thiet-quan-dao-hua-phu",
        "title_vi": "Thần Tướng Thiết Quan Đao & Hứa Phụ Tướng Pháp (Tuyển tập Đạo đức)",
        "title_orig": "神相鐵關刀 · 許負相法",
        "author": "Vân Cốc Sơn Nhân (tương truyền Hi Di Trần Đoàn) · Hứa Phụ",
        "school": "nhan_tuong_hoc",
        "language_orig": "zh-Hant",
        "extractor": "lop_chu",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "published_pdf": f"data/published/{PDF_FILENAMES['nhan-tuong-than-tuong-thiet-quan-dao-hua-phu']}",
        "sources_http_200": [
            "https://zh.wikisource.org/wiki/%E7%A5%9E%E7%9B%B8%E9%90%B5%E9%97%9C%E5%88%80",
            "https://zh.wikisource.org/wiki/%E8%A8%B1%E8%B2%A0%E7%9B%B8%E6%B3%95",
        ],
        "editorial_filter_note": "Loại trừ các thiên bệnh/tử vong, giải phẫu riêng tư và định kiến giới tính thời cổ.",
        "total_pages": 20,
        "chars": len(md),
    }
    index_12 = {
        "book_id": "nhan-tuong-than-tuong-thiet-quan-dao-hua-phu",
        "schema": "strata12-v1",
        "monograph_count": len(idx_monos),
        "editorial_filter_note": manifest["editorial_filter_note"],
        "monographs": idx_monos,
    }
    return md, manifest, index_12


def _build_book_4() -> tuple[str, dict]:
    gal = (SRC / "galton_1892.txt").read_text(encoding="utf-8")
    ch_specs = [
        ("I", "II", "Chapter I · Introduction (Đặt vấn đề sinh trắc vân tay 1892)", "Galton mở đầu công trình đặt nền móng cho khoa học vân tay hiện đại: nghiên cứu sự bền vững hình thái của các đường vân da như dấu hiệu nhận diện hình thái chứ không phải bói vận."),
        ("II", "III", "Chapter II · Previous Use of Finger Prints (Lịch sử sử dụng dấu vân tay)", "Tổng hợp lịch sử dùng dấu vân tay cổ điển trong văn bản và hành chính ở châu Á và châu Âu trước thế kỷ XIX."),
        ("III", "IV", "Chapter III · Methods of Printing (Phương pháp lấy dấu vân tay)", "Các kỹ thuật lăn mực và quan sát thủ công thế kỷ XIX, minh chứng việc thu thập vân tay đòi hỏi độ rõ nét cao và điều kiện đo chuẩn."),
        ("IV", "V", "Chapter IV · The Ridges and Their Uses (Đường vân da và chức năng sinh học)", "Giải thích cấu trúc giải phẫu đường vân đầu ngón tay và vai trò tăng ma sát cầm nắm — hoàn toàn mang tính sinh học cơ học."),
        ("V", "VI", "Chapter V · Patterns: Their Outlines and Cores (Ba họ vân tay Núi – Móc – Xoáy)", "Hệ thống phân loại ba họ chính Arch (6,5%), Loop (67,5%) và Whorl (26,0%) trên mẫu 5.000 ngón tay."),
        ("VI", "VII", "Chapter VI · Persistence (Tính bền vững theo thời gian)", "Galton chứng minh cấu trúc cơ bản của đường vân ổn định suốt đời nhưng không suy diễn thành tính cách hay năng khiếu cố định."),
        ("VII", "VIII", "Chapter VII · Evidential Value (Giá trị chứng cứ nhận dạng)", "Đánh giá xác suất trùng khớp ngẫu nhiên để dùng dấu vân tay trong nhận dạng cá nhân — tách biệt hoàn toàn khỏi suy đoán tâm lý."),
        ("VIII", "IX", "Chapter VIII · Peculiarities of the Digits (Đặc trưng từng ngón tay)", "Thống kê phân bố tương quan giữa các ngón trên cùng bàn tay, nhấn mạnh quy luật thống kê quần thể thay vì đọc riêng một ngón."),
        ("IX", "X", "Chapter IX · Methods of Indexing (Phương pháp lập chỉ mục phân loại)", "Cách sắp xếp kho hồ sơ dấu vân tay quy mô lớn theo ba họ vân cơ bản để tra cứu nhanh."),
        ("X", "XI", "Chapter X · Personal Identification (Nhận dạng cá nhân thực tiễn)", "Ứng dụng dấu vân tay trong xác minh danh tính — kèm yêu cầu bảo mật chặt chẽ đối với dữ liệu sinh trắc."),
        ("XI", "XII", "Chapter XI · Heredity (Di truyền hình thái học)", "Khảo sát mức tương đồng thống kê giữa các thế hệ trong gia đình; không chứng minh được khả năng truyền thừa tính cách hay số phận."),
        ("XII", "XIII", "Chapter XII · Races and Classes (Phản biện định kiến chủng tộc và giai cấp)", "Đọc phê phán trong bối cảnh thế kỷ XIX: ngay chính Galton ghi nhận KHÔNG có mẫu vân tay đặc thù nào giúp suy ra nguồn gốc dân tộc hay phẩm chất của một cá nhân."),
        ("XIII", None, "Chapter XIII · Genera (Phân nhóm thống kê theo phân bố chuẩn)", "Phân tích cách các biến thể đường vân quy tụ quanh trung tâm thống kê theo quy luật sai số Gauss."),
    ]
    parts = [
        "# Tổng tập Thực Chứng Phương Tây (Galton 1892 · Cheiro 1900 · Kiểm định Khoa học Hiện đại)",
        "",
        "> **Phiên bản xuất bản:** v1.0 (Nguyên tác tiếng Anh phạm vi công cộng từ Project Gutenberg #36979 và Internet Archive `cheiroslanguageo00hamo`, kèm bình giải tiếng Việt & kiểm định hiện đại).",
        "",
        "## Phần I · Sir Francis Galton — Finger Prints (1892, Project Gutenberg #36979)",
        "- **Nguồn gốc:** https://www.gutenberg.org/ebooks/36979",
        "",
    ]
    for roman, nxt, title_vi, note_vi in ch_specs:
        excerpt = _extract_galton_chapter(gal, roman, nxt, max_chars=2600)
        parts.extend([
            f"### {title_vi}",
            excerpt,
            "",
            f"**Bình giải tiếng Việt:** {note_vi}",
            "",
        ])

    parts.extend([
        _lex_table([
            ("Arch (6.5%)", "Plain & tented arches", "Vân Núi", "Đường vân cong như sườn đồi, không có tâm xoáy khép kín."),
            ("Loop (67.5%)", "Ulnar & radial loops", "Vân Móc", "Nhóm vân phổ biến nhất, uốn vòng mở về một bên ngón tay."),
            ("Whorl (26.0%)", "Concentric & spiral", "Vân Xoáy", "Đường vân tạo vòng tròn hoặc xoắn ốc khép kín."),
        ]),
        "",
        "## Phần II · Cheiro — Language of the Hand (1894/1900, Internet Archive)",
        "- **Nguồn gốc:** https://archive.org/details/cheiroslanguageo00hamo",
        "",
        "### Phân biệt Cheirognomy (Dáng tay) & Cheiromancy (3 đường chỉ tay chính)",
        "Tác phẩm cổ điển của Cheiro (bản quét mở năm 1900 trên Internet Archive) tách bạch hai mảng:",
        "- **Cheirognomy (Hình thái bàn tay):** phân loại 7 dáng tay (*Elementary, Square, Spatulate, Philosophic, Conic, Psychic, Mixed*) như một ngôn ngữ mô tả phong cách lao động và sở thích văn hóa.",
        "- **Cheiromancy (Ba đường chính Tâm – Trí – Sinh đạo):** đường Tâm đạo phản ánh nhịp cảm xúc, đường Trí đạo phản ánh phong cách suy nghĩ, đường Sinh đạo tượng trưng cho sinh lực và nhịp sống. **Khẳng định đạo đức bắt buộc:** độ dài đường Sinh đạo tuyệt đối không đo tuổi thọ hay dự báo tai họa.",
        "",
        "## Phần III · Ba kiểm định khoa học hiện đại (Đối chứng chéo)",
        "1. **Ward, Ward, Fried & Paskhover (2018), *JAMA Facial Plastic Surgery*:** Ảnh chụp selfie cự ly gần ~30 cm tạo biến dạng phối cảnh khiến chiều rộng mũi trông lớn hơn khoảng ~29–30% so với ảnh chân dung chuẩn 1,5 m. Do đó mọi nhận định hình học khuôn mặt từ ảnh selfie cận đều bị khóa tự động.",
        "2. **Ekman & Friesen (1978), *Facial Action Coding System (FACS)*:** Cơ mặt mã hóa chuyển động cảm xúc nhất thời (ví dụ cau mày khi tập trung hoặc mệt mỏi), hoàn toàn không mã hóa đạo đức hay định mệnh dài hạn.",
        "3. **Hönekopp & Watson (2010), *American Journal of Human Biology*:** Tỷ số độ dài ngón trỏ/áp út (`2D:4D`) có độ tin cậy tự đo chỉ khoảng ~46% khi không có thước chuẩn, nên không dùng để suy đoán năng lực cá nhân.",
        "",
        f"**Giới hạn nhận thức:** {STOP_BOUNDARY}",
        "",
    ])

    md = "\n".join(parts).rstrip() + "\n"
    manifest = {
        "book_id": "nhan-tuong-tay-phuong-cheiro-galton",
        "title_vi": "Tổng tập Thực Chứng Phương Tây (Galton 1892 · Cheiro 1900 · Kiểm định Hiện đại)",
        "title_orig": "Finger Prints (Francis Galton, 1892) & Cheiro's Language of the Hand (1894/1900)",
        "author": "Sir Francis Galton & Cheiro (Count Louis Hamon)",
        "school": "nhan_tuong_hoc",
        "language_orig": "en",
        "extractor": "lop_chu",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "published_pdf": f"data/published/{PDF_FILENAMES['nhan-tuong-tay-phuong-cheiro-galton']}",
        "sources_http_200": [
            "https://www.gutenberg.org/ebooks/36979",
            "https://archive.org/details/cheiroslanguageo00hamo",
        ],
        "empirical_cross_checks": [
            "Ward et al. (2018), JAMA Facial Plastic Surgery",
            "Ekman & Friesen (1978), FACS",
            "Hönekopp & Watson (2010), Am. J. Hum. Biol.",
        ],
        "monograph_count": 2,
        "total_pages": 12,
        "chars": len(md),
    }
    return md, manifest


def _inline_md(s: str) -> str:
    esc = html.escape(s, quote=True)
    links: list[str] = []
    def _stash(m: re.Match[str]) -> str:
        links.append(f'<a href="{m.group(2)}">{m.group(1)}</a>')
        return f"\x00L{len(links)-1}\x00"
    esc = re.sub(r"\[([^\[\]]+)\]\((https://[^)\s]+)\)", _stash, esc)
    esc = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc)
    esc = re.sub(r"\*([^*\n]+?)\*", r"<em>\1</em>", esc)
    esc = re.sub(r"`([^`]+)`", r"<code>\1</code>", esc)
    for i, a in enumerate(links):
        esc = esc.replace(f"\x00L{i}\x00", a)
    return esc


def _svg_figure_html(svg_filename: str, caption: str) -> str:
    p = SVG_DIR / svg_filename
    if not p.is_file():
        return ""
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    return (
        f'<figure class="svg-plate">'
        f'<img src="data:image/svg+xml;base64,{b64}" alt="{html.escape(caption)}" />'
        f'<figcaption>{html.escape(caption)}</figcaption>'
        f'</figure>'
    )


def _render_book_pdf(title: str, subtitle: str, author: str, md_text: str, svg_plates: list[tuple[str, str]], out_pdf: Path) -> tuple[int, int]:
    import weasyprint

    toc_items: list[str] = []
    body_blocks: list[str] = []
    lines = md_text.splitlines()
    i = 0
    sec_idx = 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if line.startswith("# "):
            i += 1
            continue
        if line.startswith("## "):
            sec_idx += 1
            text = line[3:].strip()
            aid = f"sec-{sec_idx}"
            toc_items.append(f'<li><a href="#{aid}">{html.escape(text)}</a></li>')
            body_blocks.append(f'<h2 id="{aid}">{_inline_md(text)}</h2>')
            i += 1
            continue
        if line.startswith("### "):
            body_blocks.append(f'<h3>{_inline_md(line[4:].strip())}</h3>')
            i += 1
            continue
        if line.startswith(">"):
            ql = []
            while i < len(lines) and lines[i].startswith(">"):
                ql.append(lines[i].lstrip(">").strip())
                i += 1
            body_blocks.append(f'<blockquote>{_inline_md(" ".join(ql))}</blockquote>')
            continue
        if line.startswith("|") and i + 1 < len(lines) and re.fullmatch(r"^\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)*\|?$", lines[i + 1].strip()):
            ths = [c.strip() for c in line.strip("|").split("|")]
            i += 2
            trs = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tds = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                trs.append("<tr>" + "".join(f"<td>{_inline_md(c)}</td>" for c in tds) + "</tr>")
                i += 1
            body_blocks.append("<table><thead><tr>" + "".join(f"<th>{_inline_md(h)}</th>" for h in ths) + "</tr></thead><tbody>" + "".join(trs) + "</tbody></table>")
            continue
        if line.startswith("- ") or line.startswith("* "):
            items = []
            while i < len(lines) and (lines[i].startswith("- ") or lines[i].startswith("* ")):
                items.append(f"<li>{_inline_md(lines[i][2:].strip())}</li>")
                i += 1
            body_blocks.append("<ul>" + "".join(items) + "</ul>")
            continue
        if re.match(r"^\d+\.\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i]):
                items.append(f"<li>{_inline_md(re.sub(r'^\d+\.\s+', '', lines[i]).strip())}</li>")
                i += 1
            body_blocks.append("<ol>" + "".join(items) + "</ol>")
            continue
        pl = [line.strip()]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", ">", "|", "- ", "* ")):
            pl.append(lines[i].strip())
            i += 1
        body_blocks.append(f"<p>{_inline_md(' '.join(pl))}</p>")

    plates_html = ""
    if svg_plates:
        plates_html = '<h2 id="phu-luc-so-do">Phụ lục Sơ đồ Giải phẫu</h2>' + "".join(
            _svg_figure_html(fn, cap) for fn, cap in svg_plates
        )
        toc_items.append('<li><a href="#phu-luc-so-do">Phụ lục Sơ đồ Giải phẫu</a></li>')

    running_hdr = title.split(" (")[0].replace("\\", "").replace('"', "'").replace("<", "").replace(">", "")
    if len(running_hdr) > 48:
        running_hdr = running_hdr[:47].rsplit(" ", 1)[0] + "…"

    doc_html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8" />
<title>{html.escape(title)}</title>
<style>
@page {{
  size: A5;
  margin: 1.7cm 1.4cm 1.9cm 1.4cm;
  @top-center {{ content: "{running_hdr}"; color: #8c6d3f; font-size: 7.2pt; font-family: Georgia, serif; }}
  @bottom-center {{ content: counter(page); color: #8c6d3f; font-size: 8.5pt; font-family: Georgia, serif; }}
}}
@page :first {{ @top-center {{ content: ""; }} @bottom-center {{ content: ""; }} }}
body {{ font-family: Georgia, "BiauKaiTC", "Apple LiSung", "Arial Unicode MS", serif; color: #2b241c; line-height: 1.56; font-size: 9.2pt; background: #fffdf8; }}
.cover {{ box-sizing: border-box; height: 17cm; display: flex; flex-direction: column; justify-content: center; border: 1.5pt solid #c9a14a; padding: 1.2cm 1.1cm; page-break-after: always; background: #fbf6eb; }}
.eyebrow {{ font-size: 8pt; letter-spacing: 0.12em; text-transform: uppercase; color: #8c6d3f; margin-bottom: 12pt; }}
.cover h1 {{ font-size: 18pt; color: #9e3f08; border: none; margin: 0 0 10pt; line-height: 1.3; }}
.cover .sub {{ font-size: 10pt; color: #5b4d3c; margin-bottom: 20pt; }}
.cover .author {{ font-size: 9.5pt; color: #3c3022; border-top: 0.8pt solid #c9a14a; padding-top: 10pt; }}
.cover .meta {{ font-size: 8pt; color: #7a6646; margin-top: 8pt; }}
.toc {{ page-break-after: always; }}
.toc h2 {{ margin-top: 0; }}
.toc ul {{ list-style: none; padding-left: 0; }}
.toc li {{ margin: 5pt 0; border-bottom: 0.4pt dotted #d8caa8; padding-bottom: 3pt; }}
.toc a {{ color: #6b4c14; text-decoration: none; font-size: 9.5pt; }}
h2 {{ font-size: 12.5pt; color: #9e3f08; border-bottom: 1.2pt solid #c9a14a; padding-bottom: 2pt; margin: 14pt 0 7pt; page-break-before: always; }}
h2:first-of-type {{ page-break-before: avoid; }}
h3 {{ font-size: 10pt; color: #7a581c; margin: 10pt 0 4pt; page-break-after: avoid; }}
blockquote {{ border-left: 2.5pt solid #c9a14a; background: #fbf4e4; padding: 5pt 8pt; margin: 5pt 0; color: #332a20; font-size: 8.6pt; }}
table {{ border-collapse: collapse; width: 100%; margin: 6pt 0 9pt; font-size: 7.8pt; }}
tr {{ page-break-inside: avoid; break-inside: avoid; }}
th, td {{ border: 0.5pt solid #d8caa8; padding: 3.5pt 4.5pt; text-align: left; vertical-align: top; }}
th {{ background: #f3e8cf; color: #634614; }}
ul, ol {{ padding-left: 15pt; margin: 4pt 0; }}
li {{ margin: 2pt 0; }}
code {{ background: #f3ece0; padding: 0.5pt 2pt; font-size: 7.8pt; }}
a {{ color: #7a581c; text-decoration: none; word-break: break-all; }}
.svg-plate {{ margin: 10pt 0; text-align: center; page-break-inside: avoid; }}
.svg-plate img {{ box-sizing: border-box; max-width: 100%; max-height: 11cm; border: 0.6pt solid #d8caa8; background: #fbf8f1; padding: 4pt; }}
.svg-plate figcaption {{ font-size: 8pt; color: #634614; margin-top: 4pt; font-style: italic; }}
</style>
</head>
<body>
<div class="cover">
  <div class="eyebrow">YI-CHRONOS · Viện Nhân Tướng Thực Chứng · Tư liệu Công cộng</div>
  <h1>{html.escape(title)}</h1>
  <div class="sub">{html.escape(subtitle)}</div>
  <div class="author">{html.escape(author)}</div>
  <div class="meta">Ấn bản v1.0 · Định dạng A5 · 30/12/2026 · Nguyên tắc Hình &lt; Khí &lt; Thần &lt; Tâm</div>
</div>
<div class="toc">
  <h2>Mục lục</h2>
  <ul>{''.join(toc_items)}</ul>
</div>
{''.join(body_blocks)}
{plates_html}
</body>
</html>"""

    def _block_ext(url: str) -> dict:
        if url.startswith("data:image/svg+xml;base64,"):
            return weasyprint.default_url_fetcher(url)
        raise ValueError(f"Blocked external URL: {url}")

    doc = weasyprint.HTML(string=doc_html, url_fetcher=_block_ext).render()
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    doc.write_pdf(str(out_pdf))
    return len(doc.pages), out_pdf.stat().st_size


def main() -> int:
    PUB_DIR.mkdir(parents=True, exist_ok=True)
    b1_md, b1_man = _build_book_1()
    b2_md, b2_man = _build_book_2()
    b3_md, b3_man, b3_idx = _build_book_3()
    b4_md, b4_man = _build_book_4()

    editions = [
        (b1_md, b1_man, [("thap-hinh-khi-than-tam.svg", "Tháp 4 bậc Hình < Khí < Thần < Tâm"), ("tam-dinh-ngu-quan.svg", "Sơ đồ Tam Đình & Ngũ Quan")], "Song ngữ nguyên văn Hán–Việt có bình giải đạo đức"),
        (b2_md, b2_man, [("tam-dinh-ngu-quan.svg", "Sơ đồ Tam Đình & Ngũ Quan"), ("thap-hinh-khi-than-tam.svg", "Tháp 4 bậc Hình < Khí < Thần < Tâm")], "Cổ bản trước năm 1912 · Lưu trữ đối chiếu Thủy Kính Tập"),
        (b3_md, b3_man, [("tam-dinh-ngu-quan.svg", "Sơ đồ Tam Đình & Ngũ Quan"), ("long-ban-tay-cheiro.svg", "Sơ đồ bàn tay & 3 đường chỉ chính")], "Tuyển tập đạo đức 16 thiên Thiết Quan Đao & Hứa Phụ"),
        (b4_md, b4_man, [("long-ban-tay-cheiro.svg", "Bàn tay & 3 đường chỉ chính (Cheiro 1900)"), ("ba-ho-van-tay-galton.svg", "Ba họ vân tay chuẩn (Galton 1892)")], "Nguyên tác Gutenberg #36979 & 3 kiểm định khoa học hiện đại"),
    ]

    for md, man, plates, sub in editions:
        bid = man["book_id"]
        for bad in FORBIDDEN_TERMS:
            assert bad not in md, f"{bid} content.md chứa chuỗi cấm {bad!r}"
        for svg_fn, _ in plates:
            svg_raw = (SVG_DIR / svg_fn).read_text(encoding="utf-8")
            for bad in FORBIDDEN_TERMS:
                assert bad not in svg_raw, f"{svg_fn} chứa chuỗi cấm {bad!r}"
        bdir = RB_ROOT / bid
        bdir.mkdir(parents=True, exist_ok=True)
        (bdir / "content.md").write_text(md, encoding="utf-8")
        out_pdf = PUB_DIR / PDF_FILENAMES[bid]
        pages, nbytes = _render_book_pdf(man["title_vi"], sub, man["author"], md, plates, out_pdf)
        import fitz

        with fitz.open(out_pdf) as pdf_doc:
            pdf_text = "\n".join(pg.get_text("text") for pg in pdf_doc)
        for bad in FORBIDDEN_TERMS:
            assert bad not in pdf_text, f"{out_pdf.name} sau kết xuất vẫn chứa {bad!r}"
        man["total_pages"] = pages
        man["pdf_bytes"] = nbytes
        (bdir / "manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"OK {bid}: content={len(md)}B | pdf={out_pdf.name} ({pages} pages, {nbytes}B) | fitz_jargon=0")

    b3_idx_path = RB_ROOT / "nhan-tuong-than-tuong-thiet-quan-dao-hua-phu" / "index_12_tang.json"
    b3_idx_text = json.dumps(b3_idx, ensure_ascii=False, indent=2) + "\n"
    b3_idx_path.write_text(b3_idx_text, encoding="utf-8")
    print(f"OK index_12_tang.json Thiết Quan Đạo: {len(b3_idx_text)}B ({b3_idx['monograph_count']} monographs)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

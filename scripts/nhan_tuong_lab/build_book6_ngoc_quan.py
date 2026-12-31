#!/usr/bin/env python3
"""Biên soạn ấn phẩm sách cổ thứ 6 thuộc phạm vi công cộng (trước năm 1912):
Ngọc Quản Chiếu Thần Cục — Khâm Định Tứ Khố Toàn Thư (Tống Tề Khưu soạn đề yếu, 3 quyển).

- Đọc trực tiếp nguồn Chinese Wikisource (`提要 oldid=661392`, `卷上 oldid=789010`, `卷中 oldid=789012`,
  loại trừ `卷下` do bản quét Wikisource trùng văn bản `卷中`).
- Sinh trọn bộ `content.md` song ngữ Hán–Việt (12 chương, dẫn đọc, từ điển 4 cột, lưu ý phản biện),
  `manifest.json`, `index_12_tang.json` (`strata12-v1`, 12 chuyên khảo), và tệp PDF A5 nhúng sẵn
  `data/published/nhan-tuong-ngoc-quan-chieu-than-cuc-v1.0.pdf`.
- Tự kiểm chứng `fitz` sau xuất PDF (0 mã máy, 0 file://, 0 LastResort, 0 MediaWiki).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-ngoc-quan-chieu-than-cuc-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-ngoc-quan-chieu-than-cuc-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
WS_JSON = Path("/tmp/ngoc_quan_ws.json")

FORBIDDEN_IN_PROSE = (
    "t_now",
    "t_0",
    "Iron Rule",
    "Zero-Storage",
    "PII",
    "ADR-",
    "PUBLIC-DOMAIN",
    "A/L/W",
    "FACS trung tính",
    "ORD-",
    "sha256=",
    "SKnotes",
    "SKchar",
    "{{",
    "}}",
    "<!--",
    "LastResort",
)

STOP_BOUNDARY = (
    "Khóa thứ bậc Hình < Khí < Thần < Tâm (Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành). "
    "Tư liệu văn hóa cổ điển phạm vi công cộng (Khâm Định Tứ Khố Toàn Thư), phục vụ nghiên cứu lịch sử "
    "và tự quán sát nếp sống hiện tại; không thay thế chẩn đoán y khoa, không phán tuổi thọ, giàu nghèo "
    "hay sang hèn cố định, và không lưu ảnh hay dữ liệu sinh trắc cá nhân."
)

AUTHOR_CTX = {
    "era_vi": "Thời Ngũ Đại – Tống (Khâm Định Tứ Khố Toàn Thư, cổ bản công cộng)",
    "authors_vi": "Tương truyền Tống Tề Khưu (Nam Đường) · Kỷ Quân đề yếu (Thanh)",
    "foundational_axioms_vi": "Tinh sinh Thần, Khí dưỡng Hình; Thanh–Kỳ–Cổ–Quái đều lấy thần khí và tâm đức làm gốc.",
    "polemical_target_vi": "Lối xem tướng rời rạc từng nét mặt hay gán nhãn cứng nhắc lên ngoại hình bẩm sinh.",
}


def _clean_sk_text(raw: str) -> str:
    txt = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    txt = re.sub(r"</?(?:onlyinclude|poem)>", "", txt)
    prev = None
    while prev != txt:
        prev = txt
        txt = re.sub(r"\{\{[^{}]*\}\}", "", txt)
    txt = re.sub(r"\[\[[^|\]]+\|([^\]]+)\]\]", r"\1", txt)
    txt = re.sub(r"\[\[([^\]]+)\]\]", r"\1", txt)
    txt = re.sub(r"<[^>]+>", "", txt)
    txt = txt.replace("\u3000", " ").replace("𤣥", "玄")
    txt = re.sub(r"[ \t]+", " ", txt).strip()
    return txt


def _quote_excerpt(text: str, limit: int = 900) -> str:
    cleaned = _clean_sk_text(text)
    if len(cleaned) > limit:
        cleaned = cleaned[:limit].rstrip()
    return cleaned


def _lex_table(rows: list[tuple[str, str, str, str]]) -> str:
    out = [
        "### Từ điển 4 cột",
        "| Thuật ngữ gốc | Hán Việt | Bình giải cổ | Góc nhìn hiện đại |",
        "|---|---|---|---|",
    ]
    for c1, c2, c3, c4 in rows:
        out.append(f"| {c1} | {c2} | {c3} | {c4} |")
    return "\n".join(out)


def main() -> int:
    b4.ROOT = ROOT
    b4.SVG_DIR = ROOT / "docs" / "nghien-cuu-nhan-tuong" / "hinh"

    raw = json.loads(WS_JSON.read_text(encoding="utf-8"))
    pages_by_title = {p["title"]: p for p in raw["query"]["pages"].values()}

    p_intro = pages_by_title["玉管照神局 (四庫全書本)"]
    p_shang = pages_by_title["玉管照神局 (四庫全書本)/卷上"]
    p_zhong = pages_by_title["玉管照神局 (四庫全書本)/卷中"]

    rev_intro = p_intro["revisions"][0]["revid"]
    rev_shang = p_shang["revisions"][0]["revid"]
    rev_zhong = p_zhong["revisions"][0]["revid"]

    l_intro = [l for l in p_intro["revisions"][0]["*"].splitlines() if l.strip()]
    l_shang = [l for l in p_shang["revisions"][0]["*"].splitlines() if l.strip()]
    l_zhong = [l for l in p_zhong["revisions"][0]["*"].splitlines() if l.strip()]

    # Tìm chính xác dòng 石藴玉而山輝 ở 卷中
    shiyun_lines = [l for l in l_zhong if "石藴玉而山輝" in l or "石蘊玉而山輝" in l]
    assert shiyun_lines, "Không tìm thấy thiên 石藴玉而山輝 trong 卷中"

    chapters = [
        (
            "ngoc-quan-01",
            "Chương 1 · Đề yếu Tứ Khố Toàn Thư",
            "玉管照神局提要",
            l_intro[4],
            rev_intro,
            "Bản Đề yếu do nhóm biên soạn Kỷ Quân thực hiện dưới triều Càn Long, khảo chứng tác giả truyền ngôn Tống Tề Khưu (Nam Đường) và vị trí của bộ sách trong Tử Bộ 7 — Mệnh Thư Tướng Thư. Đây là khung định danh thư mục học giúp phân biệt cổ bản trước năm 1912 với các bản bình chú hiện đại.",
            [("提要", "Đề yếu", "Lời tóm tắt khảo chứng xuất xứ đầu sách", "Chứng cứ văn bản học giúp xác minh nguồn gốc cổ tịch.")],
            "Dùng để hiểu bối cảnh lịch sử hình thành bộ sách; không gán huyền thoại tác giả thành bằng chứng thực nghiệm.",
        ),
        (
            "ngoc-quan-02",
            "Chương 2 · Lữ Động Tân Phú (Khí thế đi đứng & bản lĩnh)",
            "呂洞賓賦",
            l_shang[4],
            rev_shang,
            "Bài phú mở đầu Quyển Thượng nhấn mạnh quan sát động thái toàn thân — dáng đi vững vàng như rồng chuyển, tư thế ngồi điềm tĩnh như hổ tọa — hơn là soi từng đường nét tĩnh. Trong đọc tướng hiện đại, phần giá trị nhất của thiên này là lời nhắc về phong thái tự tin, tư thế thẳng và hơi thở điều hòa.",
            [("龍騰", "Long đằng", "Dáng đi hoạt bát có khí lực", "Bước đi cân đối, vững vàng, không gù rụt."), ("虎踞", "Hổ cứ", "Dáng ngồi vững chãi điềm tĩnh", "Tư thế ngồi ngay ngắn, vai mở tự nhiên.")],
            "Bỏ qua các cách gọi cổ như 'sang hèn' hay 'siêu quần'; chỉ rút bài học rèn tư thế và sự bình tĩnh trong giao tiếp.",
        ),
        (
            "ngoc-quan-03",
            "Chương 3 · Thiên Kim Phú (Thanh · Kỳ · Cổ · Quái)",
            "千金賦",
            l_shang[5],
            rev_shang,
            "Một trong những thiên triết luận nổi tiếng nhất của tướng học Á Đông: 'Thanh tỵ như châu tại uyên, kỳ tỵ như ngọc uẩn thạch, cổ tỵ vạn hộc chi chu, quái nhược huyền nham chi quế'. Bốn sắc thái đều lấy tinh thần bên trong làm trọng tâm — do đó nhân hình có thể khác nhau, miễn sao thần khí sáng rõ và lòng ngay thẳng.",
            [("清奇古怪", "Thanh kỳ cổ quái", "Bốn phẩm chất tinh thần khác biệt", "Đa dạng khí chất cá nhân; không ép theo một khuôn mẫu ngoại hình."), ("精神", "Tinh thần", "Sức sống và sự sáng suốt nội tại", "Mức độ tỉnh táo, ánh mắt định tĩnh và sự tập trung.")],
            "Tuyệt đối không dùng bốn nhãn cổ này để chê bai nét mặt dị biệt; tôn trọng sự đa dạng hình thái tự nhiên.",
        ),
        (
            "ngoc-quan-04",
            "Chương 4 · Trần Tiên Sinh Phong Giám (Tinh · Thần · Khí · Sắc)",
            "陳先生風鑑",
            l_shang[6],
            rev_shang,
            "Thiên Phong Giám dựng trục nhận thức bốn tầng kinh điển: 'Hiển ư ngoại giả vị chi Hình, sinh ư tâm giả vị chi Thần, tại ư huyết nhục giả vị chi Khí, tại ư bì phu giả vị chi Sắc'. Trục này gần như tương ứng trực tiếp với tháp Hình < Khí < Thần < Tâm mà Viện Nhân Tướng Thực Chứng đang áp dụng.",
            [("風鑑", "Phong giám", "Tấm gương soi phong thái tổng thể", "Cách nhìn toàn cục thay vì tách vụn từng bộ phận."), ("精合神生", "Tinh hợp thần sinh", "Nền tảng thể lực sinh ra thần thái", "Ngủ đủ và ăn uống điều độ nuôi dưỡng sự sáng suốt.")],
            "Khi thấy sắc da kém hoặc thần mỏi, ưu tiên kiểm tra giấc ngủ, ánh sáng phòng và sức khỏe thay vì phán đoán số phận.",
        ),
        (
            "ngoc-quan-05",
            "Chương 5 · Trần Tướng Ca (Bảy cương lĩnh đọc tổng thể)",
            "陳相歌",
            l_shang[7],
            rev_shang,
            "Bài ca vần nhắc bảy đường nét lớn cần xem hòa hợp với sắc da tươi nhuận và thần thái khoan thai ('Tinh thần nhàn hạ cái phi thường'). Điểm đáng quý là tác giả bác bỏ lối chọn người theo mập hay gầy quá mức, nhấn mạnh sự thanh thoát, tự nhiên và cân xứng với thể trạng riêng.",
            [("閑暇", "Nhàn hạ", "Phong thái thong dong không cuống quýt", "Biểu hiện của người kiểm soát tốt nhịp thở và căng thẳng."), ("色澤勻", "Sắc trạch quân", "Sắc diện đều đặn, ôn hòa", "Tín hiệu bề mặt của nghỉ ngơi đều và tuần hoàn tốt.")],
            "Không gắn tiêu chuẩn béo–gầy hay màu da làm thước đo năng lực hay giá trị con người.",
        ),
        (
            "ngoc-quan-06",
            "Chương 6 · Tây Nhạc Tiên Sinh Tiệt Tướng Pháp",
            "西嶽先生截相法",
            l_shang[8],
            rev_shang,
            "Khẳng định nguyên tắc kinh điển 'Hảo đầu bất như hảo diện, hảo diện bất như hảo thân' — nhắc người đọc mở rộng góc nhìn từ khuôn mặt sang toàn bộ cơ thể, vóc dáng và cử chỉ. Đồng thời nhắc tới Tam Đình, Ngũ Nhạc, Tứ Độc phải phối hợp hài hòa chứ không phán một điểm đơn lẻ.",
            [("截相", "Tiệt tướng", "Phép rút gọn phép xem trọng điểm", "Nguyên tắc ưu tiên quan sát tổng thể trước chi tiết nhỏ."), ("三停", "Tam đình", "Ba tầng trán–mũi–cằm", "Khung tỷ lệ minh họa; dễ méo khi chụp ảnh cận 30 cm.")],
            "Lưu ý đọc phản biện: các câu cổ như 'ác tử' hay 'khắc tử' là ngôn từ răn đe thời xưa, hoàn toàn không có cơ sở khoa học hay y khoa.",
        ),
        (
            "ngoc-quan-07",
            "Chương 7 · Hồ Tăng Luận Ngọc Quản Tổng Yếu Quyết",
            "胡僧論玉管相書總要訣",
            l_shang[9],
            rev_shang,
            "Tổng kết dòng truyền thừa từ Hứa Phụ, Lữ Công đến Viên Thiên Cương, nhắc người học tướng phải xét lẽ 'doanh khuy hữu lý số' (thịnh suy biến đổi theo thời) và giữ thái độ khiêm cẩn trước khi kết luận.",
            [("盈虧", "Doanh khuy", "Sự đầy vơi, thay đổi theo chu kỳ", "Trạng thái con người luôn biến động, không đóng khung trọn đời.")],
            "Mọi nhận xét qua diện mạo chỉ mang tính thời điểm, tuyệt đối không gắn mác cố định cho bất kỳ ai.",
        ),
        (
            "ngoc-quan-08",
            "Chương 8 · Thông Tiên Lục (Nhịp thở Đan Điền & 120 bộ vị)",
            "通仙錄",
            l_shang[10],
            rev_shang,
            "Mở rộng hình ảnh đầu tròn chân vuông theo vũ trụ quan cổ và đưa khái niệm '120 bộ vị' trên khuôn mặt cùng tiếng nói sâu tròn xuất từ Đan Điền. Trong thực hành hiện đại, điểm hữu ích nhất là lời khuyên rèn giọng vang ấm và hơi thở đều đặn.",
            [("丹闕", "Đan khuyết", "Vùng bụng dưới — gốc hơi thở", "Lấy hơi bằng cơ hoành giúp giọng bền, rõ chữ."), ("一百二十部", "Bách nhị thập bộ", "Hệ bản đồ chi tiết cổ học", "Chỉ dùng khảo cứu lịch sử bản đồ mặt thời Đường–Tống.")],
            "Không dùng 120 bộ vị để tiên đoán năm xảy ra biến cố cá nhân hay sức khỏe cụ thể.",
        ),
        (
            "ngoc-quan-09",
            "Chương 9 · Tạp Luận (Bảng ghi chú nhanh cân đối hình–thanh)",
            "雜論",
            l_shang[11],
            rev_shang,
            "Bản tổng hợp ngắn gọn các cặp từ miêu tả sự cân xứng: mắt sáng rõ, miệng chừng mực, giọng vang rộng, hơi thở khoan thai, lồng ngực mở rộng và tâm điền an ổn. Tựu trung, tác phẩm quay về chữ 'khoan' (rộng rãi) và 'bình' (cân bằng).",
            [("氣欲寬", "Khí dục khoan", "Hơi thở và tâm lượng rộng mở", "Rèn hít thở chậm 4–4–6 để giữ bình tĩnh."), ("聲欲宏", "Thanh dục hoành", "Giọng nói sáng rõ, có lực", "Nói tròn vành rõ chữ với nhịp độ vừa phải.")],
            "Chỉ đọc như lời gợi ý về tư thế, giọng nói và sự điềm đạm; bỏ qua các suy đoán sang hèn.",
        ),
        (
            "ngoc-quan-10",
            "Chương 10 · Luận Ngũ Ứng Ngũ Hợp (Sự hài hòa tương hỗ)",
            "論五應五合",
            l_shang[12],
            rev_shang,
            "Nêu rõ năm cặp tương ứng: Thiên Địa (trán–cằm), Thiên Cung (mũi–mặt), Thiên Tâm (ấn đường–tam bộ), Thiên Cơ (mày–mắt)... Cốt lõi là sự cân đối lẫn nhau giữa các vùng chứ không phải chạy theo một tỷ lệ hoàn hảo máy móc.",
            [("五應", "Ngũ ứng", "Năm cặp phối hợp trên khuôn mặt", "Quan sát sự cân xứng tổng thể trong ánh sáng đều.")],
            "Mỗi khuôn mặt tự nhiên đều có nét bất đối xứng sinh học; không tự ti hay kỳ thị trước sự khác biệt.",
        ),
        (
            "ngoc-quan-11",
            "Chương 11 · Thể Cốt, Hình Khí & Khảo cứu ẩn dụ hình tượng (Quyển Trung)",
            "體骨與形氣",
            l_zhong[4] + " " + l_zhong[5],
            rev_zhong,
            "Mở đầu Quyển Trung bàn về tính cương chính, sự hài hòa giữa thần và hình ('Thần túc quá hình vi quý, hình quá thần giả tiện'). Phần sau của Quyển Trung trong nguyên bản dùng hệ ẩn dụ hàng chục loài chim thú (sư tử, lân, bạch hổ, hạc, yến...) để mô tả khí chất mạnh–nhẹ, trầm–bổng.",
            [("剛正", "Cương chính", "Khí chất ngay thẳng, không xu nịnh", "Phẩm chất đạo đức và bản lĩnh hành động."), ("形神相隨", "Hình thần tương tùy", "Ngoại hình gắn với tinh thần", "Khi tâm tĩnh và sống điều độ, thần thái sáng rõ hơn.")],
            "Lưu ý đọc phản biện đặc biệt: hệ ẩn dụ hình thú thời Ngũ Đại–Tống phản ánh văn chương biểu tượng xưa — tuyệt đối KHÔNG gán nhãn con vật lên ngoại hình hay phẩm giá của bất kỳ người thật nào.",
        ),
        (
            "ngoc-quan-12",
            "Chương 12 · Thạch Uẩn Ngọc Nhi Sơn Huy (Đỉnh cao Hình – Khí – Thần – Đức)",
            "石蘊玉而山輝",
            shiyun_lines[0],
            rev_zhong,
            "Đoạn kết sáng giá nhất của Ngọc Quản Chiếu Thần Cục trích mượn câu văn cổ Lục Cơ: 'Đá chứa ngọc mà núi rạng rỡ, nước ấp châu mà sông đẹp tươi'. Tác giả chốt lại: Hình là chất, Khí mở rộng chất, Thần giữ yên chất; được mất không làm loạn khí, mừng giận không làm kinh thần — ấy chính là độ lượng dày đức đáng hướng tới.",
            [("石蘊玉", "Thạch uẩn ngọc", "Đá ôm ngọc khiến núi rạng ngời", "Nội lực và đức hạnh bên trong làm sáng phong thái bên ngoài."), ("神安氣靜", "Thần an khí tĩnh", "Tâm an thì hơi thở và khí sắc lắng yên", "Nền tảng tự rèn mỗi ngày qua giấc ngủ, hơi thở và lời nói chừng mực.")],
            "Đây là thông điệp nhân văn xuyên suốt 6 ấn phẩm cổ điển của Viện Nhân Tướng Thực Chứng: Mệnh là động từ — tâm và thói quen nuôi dưỡng thần thái.",
        ),
    ]

    md_parts = [
        "# Ngọc Quản Chiếu Thần Cục (Khâm Định Tứ Khố Toàn Thư)",
        "",
        "> **Phiên bản xuất bản:** v1.0 (Tư liệu công cộng trước năm 1912 · Song ngữ nguyên văn Hán–Việt có bình giải đạo đức) · **Thứ bậc đọc:** `Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành`.",
        "",
        "> **Lưu ý đọc phản biện cổ văn:** Bộ sách là tư liệu văn hóa thời Ngũ Đại–Tống (được thu lục trong *Khâm Định Tứ Khố Toàn Thư — Tử Bộ 7*). Các cách nói lịch sử như *quý/tiện*, *thọ yểu*, *khắc tử*, hay hệ ẩn dụ chim thú trong Quyển Trung tuyệt đối không phải kết luận khoa học hay y khoa hiện đại; người đọc luôn đặt phẩm hạnh, lời nói và thói quen sống lên trên hình dáng tĩnh.",
        "",
        "> **Biên tập nguồn sạch trùng lặp:** Bản quét *Quyển Hạ* trên Chinese Wikisource trùng lặp nội dung với *Quyển Trung*, nên ấn phẩm này tuyển lọc trọn vẹn 3 phần độc lập: *Đề yếu* (`oldid=661392`), *Quyển Thượng* (`oldid=789010`) và *Quyển Trung* (`oldid=789012`).",
        "",
    ]

    monos = []
    for slug, title_vi, title_zh, raw_line, revid, guide_vi, lex_rows, note_vi in chapters:
        zh_quote = _quote_excerpt(raw_line, 560)
        assert len(zh_quote) >= 20, f"Trích dẫn quá ngắn ở {slug}"
        src_url = f"https://zh.wikisource.org/w/index.php?oldid={revid}"
        md_parts.extend([
            f"## {title_vi}",
            f"- **Nguyên đề:** `{title_zh}` · **Nguồn đối chiếu:** {src_url}",
            "",
            f"> {zh_quote}",
            "",
            f"**Dẫn đọc & Dịch ý tiếng Việt:** {guide_vi}",
            "",
            _lex_table(lex_rows),
            "",
            f"**Lưu ý đọc phản biện:** {note_vi}",
            "",
            f"**Giới hạn nhận thức:** {STOP_BOUNDARY}",
            "",
        ])
        monos.append({
            "slug": slug,
            "kind": "CLASSICAL_CHAPTER",
            "school": "nhan_tuong_hoc",
            "title_vi": title_vi,
            "title_zh": title_zh,
            "primary_source_url": src_url,
            "source_license_spdx": "PUBLIC-DOMAIN",
            "source_quote_zh": _quote_excerpt(raw_line, 360),
            "summary_vi": guide_vi,
            "epistemic_stop_boundary_vi": f"{STOP_BOUNDARY} {note_vi}",
            "author_context": AUTHOR_CTX,
        })

    md_text = "\n".join(md_parts).rstrip() + "\n"
    for bad in FORBIDDEN_IN_PROSE:
        assert bad not in md_text, f"content.md còn lọt chuỗi cấm {bad!r}"

    BOOK_DIR.mkdir(parents=True, exist_ok=True)
    (BOOK_DIR / "content.md").write_text(md_text, encoding="utf-8")

    plates = [
        ("thap-hinh-khi-than-tam.svg", "Tháp 4 bậc Hình < Khí < Thần < Tâm"),
        ("tam-dinh-ngu-quan.svg", "Sơ đồ Tam Đình & Ngũ Quan"),
    ]
    title_vi = "Ngọc Quản Chiếu Thần Cục (Khâm Định Tứ Khố Toàn Thư)"
    author = "Tương truyền Tống Tề Khưu (Nam Đường) · Kỷ Quân đề yếu (Thanh)"
    subtitle = "Song ngữ 12 chương · Tinh–Thần–Khí–Hình & 12 hộp đọc phản biện"
    pages, nbytes = b4._render_book_pdf(title_vi, subtitle, author, md_text, plates, OUT_PDF)

    import fitz

    with fitz.open(OUT_PDF) as doc:
        full_text = "\n".join(pg.get_text("text") for pg in doc)
        for pno, pg in enumerate(doc, 1):
            for lnk in pg.get_links():
                assert not str(lnk.get("uri") or "").startswith("file://"), f"p.{pno} file://"
            for fnt in pg.get_fonts():
                assert "LastResort" not in str(fnt[3]), f"p.{pno} LastResort font"
    flat_text = re.sub(r"\s+", " ", full_text)
    for bad in FORBIDDEN_IN_PROSE:
        assert bad not in full_text and bad not in flat_text, f"{PDF_FILENAME} còn lọt {bad!r}"
    assert flat_text.count("Dẫn đọc & Dịch ý tiếng Việt") == 12
    assert "định danh thư mục học" in flat_text.lower()
    assert "không gán nhãn con vật" in flat_text.lower()

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "欽定四庫全書 · 玉管照神局 (提要 · 卷上 · 卷中)",
        "author": author,
        "subject_id": "nhan_tuong",
        "school": "nhan_tuong_hoc",
        "language_orig": "zh",
        "extractor": "lop_chu",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "published_pdf": f"data/published/{PDF_FILENAME}",
        "sources_http_200": [
            f"https://zh.wikisource.org/w/index.php?oldid={rev_intro}",
            f"https://zh.wikisource.org/w/index.php?oldid={rev_shang}",
            f"https://zh.wikisource.org/w/index.php?oldid={rev_zhong}",
        ],
        "monograph_count": 12,
        "total_pages": pages,
        "pdf_bytes": nbytes,
        "chars": len(md_text),
    }
    (BOOK_DIR / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    idx = {
        "book_id": BOOK_ID,
        "schema": "strata12-v1",
        "monograph_count": len(monos),
        "editorial_filter_note": "Lọc trùng bản quét Wikisource giữa Quyển Trung và Quyển Hạ; gắn khung đọc phản biện đạo đức cho ẩn dụ hình thú cổ và các từ ngữ định mệnh xưa.",
        "monographs": monos,
    }
    idx_text = json.dumps(idx, ensure_ascii=False, indent=2) + "\n"
    (BOOK_DIR / "index_12_tang.json").write_text(idx_text, encoding="utf-8")

    print(
        f"OK {BOOK_ID}: content={len(md_text.encode('utf-8'))}B | "
        f"index={len(idx_text.encode('utf-8'))}B ({len(monos)} monos) | "
        f"pdf={PDF_FILENAME} ({pages} A5 pages, {nbytes}B) | forbidden=0"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

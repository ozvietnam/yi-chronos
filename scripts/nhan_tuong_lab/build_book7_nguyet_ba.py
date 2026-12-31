#!/usr/bin/env python3
"""Biên soạn ấn phẩm sách cổ thứ 7 thuộc phạm vi công cộng (trước năm 1912):
Nguyệt Ba Đỗng Trung Ký — Khâm Định Tứ Khố Toàn Thư (2 quyển: Đề yếu, Quyển Thượng, Quyển Hạ).

- Đọc trực tiếp nguồn Chinese Wikisource (`提要 oldid=626815`, `卷上 oldid=786405`, `卷下 oldid=786408`).
- Sinh `content.md` song ngữ Hán–Việt (10 chương, dẫn đọc, từ điển 4 cột, lưu ý phản biện),
  `manifest.json`, `index_12_tang.json` (`strata12-v1`, 10 chuyên khảo), và tệp PDF A5
  `data/published/nhan-tuong-nguyet-ba-dong-trung-ky-v1.0.pdf`.
- Tự kiểm chứng `fitz` sau xuất PDF (0 mã máy, 0 file://, 0 LastResort, 0 MediaWiki).
- Dùng đúng chuỗi nguyên văn sạch từ nguồn (lọc bỏ đoạn có mã ký tự hiếm `SKchar`, không đoán chữ).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-nguyet-ba-dong-trung-ky-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-nguyet-ba-dong-trung-ky-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
WS_JSON = Path("/tmp/nguyet_ba_ws.json")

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
    "era_vi": "Đời Tống – Thanh (Khâm Định Tứ Khố Toàn Thư, cổ bản công cộng)",
    "authors_vi": "Khuyết danh (tương truyền chín thiên cổ) · Kỷ Quân đề yếu (Thanh, 1781)",
    "foundational_axioms_vi": "Bảy tấc mặt không bằng một tấc tâm; Hình dưỡng Huyết, Huyết dưỡng Khí, Khí dưỡng Thần.",
    "polemical_target_vi": "Lối phán đoán mệnh cứng nhắc từ nốt ruồi, đường nét tĩnh hay thiên kiến địa vị và giới tính cổ đại.",
}


def _strip_wiki(raw: str) -> str:
    txt = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    m = re.search(r"<onlyinclude><poem>(.*)</poem></onlyinclude>", txt, re.S)
    if m:
        txt = m.group(1)
    txt = txt.replace("\u3000", " ").replace("𤣥", "玄")
    return txt


def _clean_verbatim_segment(text: str, marker_start: str, marker_end: str | None = None) -> str:
    """Cắt chính xác đoạn nguyên văn Hán tự và bảo đảm không còn thẻ Wiki hay SKchar."""
    i = text.find(marker_start)
    assert i >= 0, f"Không tìm thấy điểm đầu: {marker_start!r}"
    if marker_end:
        j = text.find(marker_end, i + len(marker_start))
        assert j > i, f"Không tìm thấy điểm cuối: {marker_end!r}"
        seg = text[i:j]
    else:
        seg = text[i:]
    # Gỡ chú thích SK notes (nếu có) và SK anchor, cấm SKchar lọt qua
    assert "SKchar" not in seg, f"Đoạn trích chứa SKchar chưa sạch: {marker_start!r}"
    prev = None
    while prev != seg:
        prev = seg
        seg = re.sub(r"\{\{[^{}]*\}\}", "", seg)
    seg = re.sub(r"<[^>]+>", "", seg)
    seg = re.sub(r"\s+", " ", seg).strip()
    assert len(seg) >= 24, f"Đoạn trích quá ngắn ({len(seg)}): {marker_start!r}"
    return seg


def _lex_table(rows: list[tuple[str, str, str, str]]) -> str:
    out = [
        "### Từ điển 4 cột",
        "| Thuật ngữ gốc | Hán Việt | Bình giải cổ | Góc nhìn hiện đại |",
        "|---|---|---|---|",
    ]
    for c1, c2, c3, c4 in rows:
        out.append(f"| {c1} | {c2} | {c3} | {c4} |")
    return "\n".join(out)


def _patch_table_break_css() -> None:
    """Chèn CSS gọn cân đối trang A5 cho riêng ấn phẩm 7 (không sửa build_4_editions_0051.py để tránh đụng #692)."""
    import weasyprint  # noqa: PLC0415

    orig_html = weasyprint.HTML

    extra_css = (
        "<style>"
        "@page { margin: 1.35cm 1.2cm 1.45cm 1.2cm; }"
        "body { font-size: 8.3pt; line-height: 1.38; }"
        "h2 { font-size: 11.4pt; margin: 6pt 0 4pt; }"
        "h3 { font-size: 8.9pt; margin: 6pt 0 2.5pt; }"
        "p { margin: 3.5pt 0; }"
        "blockquote { font-size: 7.8pt; padding: 3.5pt 6.5pt; margin: 3.5pt 0; line-height: 1.35; }"
        "table { font-size: 7.2pt; margin: 3.5pt 0 5pt; }"
        "th, td { padding: 2.2pt 4pt; }"
        "tr { page-break-inside: avoid; break-inside: avoid; }"
        ".cover .meta { font-size: 7.6pt; }"
        "</style>"
    )

    class _CompactHTML(orig_html):  # type: ignore[misc,valid-type]
        def __init__(self, *args, **kwargs):
            if "string" in kwargs and isinstance(kwargs["string"], str) and "</head>" in kwargs["string"]:
                kwargs["string"] = kwargs["string"].replace("</head>", extra_css + "</head>", 1)
            super().__init__(*args, **kwargs)

    weasyprint.HTML = _CompactHTML  # type: ignore[misc]


def main() -> int:
    b4.ROOT = ROOT
    b4.SVG_DIR = ROOT / "docs" / "nghien-cuu-nhan-tuong" / "hinh"
    _patch_table_break_css()

    raw = json.loads(WS_JSON.read_text(encoding="utf-8"))
    t_intro = _strip_wiki(raw["月波洞中記 (四庫全書本)"]["text"])
    t_shang = _strip_wiki(raw["月波洞中記 (四庫全書本)/卷上"]["text"])
    t_xia = _strip_wiki(raw["月波洞中記 (四庫全書本)/卷下"]["text"])

    rev_intro = raw["月波洞中記 (四庫全書本)"]["revid"]
    rev_shang = raw["月波洞中記 (四庫全書本)/卷上"]["revid"]
    rev_xia = raw["月波洞中記 (四庫全書本)/卷下"]["revid"]

    chapters: list[tuple[str, str, str, str, int, str, list[tuple[str, str, str, str]], str]] = [
        (
            "nguyet-ba-01-de-yeu",
            "Chương 1 · Đề yếu Tứ Khố & Giám định thư mục",
            "提要 · 月波洞中記二卷",
            _clean_verbatim_segment(
                t_intro,
                "月波洞中記見於宋鄭樵通志藝文畧者一卷",
                "自來術家罕有徵引",
            ),
            rev_intro,
            "Nhóm biên soạn *Khâm Định Tứ Khố Toàn Thư* (1781) khảo chứng rõ *Nguyệt Ba Đỗng Trung Ký* đã xuất hiện trong các bộ thư mục đời Tống như *Thông Chí Nghệ Văn Lược* (Trịnh Tiều) và *Quận Trai Đọc Thư Chí* (Triều Công Vũ), vốn gồm chín thiên bàn về hình thái. Các học giả nhà Thanh cũng thẳng thắn bác bỏ truyền thuyết gán tác phẩm cho thời Tam Quốc niên hiệu Xích Ô hai mươi năm (trong khi Xích Ô chỉ có mười ba năm).",
            [
                ("提要", "Đề yếu", "Bài tóm tắt và khảo chứng học thuật mở đầu sách trong Tứ Khố", "Phương pháp kiểm tra nguồn gốc văn bản trước khi tiếp nhận tri thức"),
                ("九篇", "Cửu thiên", "Chín bài gốc được thư mục đời Tống ghi nhận", "Phân biệt phần lõi cổ xưa với phần đời sau chắp nối thêm"),
                ("相形術", "Tướng hình thuật", "Kỹ thuật quan sát cấu trúc và thần thái con người", "Đọc như di sản văn hóa lịch sử, không phải khoa học dự báo"),
            ],
            "Lối giám định tỉnh táo của các học giả *Tứ Khố Toàn Thư* nhắc người đọc hiện đại: với mọi cổ thư huyền bí, việc đầu tiên là xác minh niên đại và bối cảnh biên soạn, không tin mù quáng vào huyền thoại gửi gắm.",
        ),
        (
            "nguyet-ba-02-tien-te",
            "Chương 2 · Tiên Tế: Chí hướng của chim yến và loan phượng",
            "卷上 · 仙濟",
            _clean_verbatim_segment(
                t_shang,
                "仙濟 燕雀之志嘗思爪下之食",
                "鸞",
            )
            + " · "
            + _clean_verbatim_segment(
                t_shang,
                "是知有衝天之翼者",
                "九天玄微",
            ),
            rev_shang,
            "Thiên mở đầu của sách hoàn toàn không đo mũi hay đếm nốt ruồi, mà đặt câu hỏi về **tầm vóc chí hướng**. Chim sẻ chỉ nghĩ đến hạt thóc dưới chân vẫn thấy đủ đầy bên hàng rào; còn bậc có hoài bão rộng lớn sẽ chọn nơi đứng, việc làm và cách lấy bỏ rất khác. Nhìn vào chí hướng và sự chọn lựa hằng ngày, ta thấy độ rộng của tầm nhìn rõ hơn bất kỳ đường nét tĩnh nào.",
            [
                ("志度氣象", "Chí độ khí tượng", "Tầm vóc hoài bão và phong thái tỏa ra từ nội tâm", "Định hướng giá trị sống và hành động dài hạn"),
                ("取舎", "Thủ xả", "Cách một người chọn nhận hoặc buông bỏ trước lợi ích", "Thước đo tính cách thực tế đáng tin hơn ngoại hình"),
                ("燕雀", "Yến tước", "Chim sẻ nhỏ, hình ảnh ẩn dụ cho tầm nhìn ngắn hạn", "Không mang nghĩa miệt thị nghề nghiệp hay địa vị bẩm sinh"),
            ],
            "Đọc theo tinh thần bình đẳng hiện đại: mỗi người có nhịp sống và lựa chọn riêng. Điểm đáng học ở thiên *Tiên Tế* là tự soi lại chí hướng và nguyên tắc chọn lựa của bản thân thay vì phán xét người khác.",
        ),
        (
            "nguyet-ba-03-cuu-thien-huyen-vi",
            "Chương 3 · Cửu Thiên Huyền Vi: Bố cục tổng thể & chín xương cổ pháp",
            "卷上 · 九天玄微",
            _clean_verbatim_segment(
                t_shang,
                "九天玄微 凡欲相人先視其首",
                "已上九骨皆三品之相",
            ),
            rev_shang,
            "Khi quan sát một gương mặt, cổ nhân bắt đầu từ **cấu trúc tổng thể** (bốn phía, tám hướng cân đối) rồi mới gọi tên chín vị trí gồ xương tiêu biểu trên đầu mặt như gò má (*quyền cốt*), hai góc trán (*nhật nguyệt giác*), sống mũi nối lên trán (*phục tê cốt*), hay xương hai bên gần tai (*cự ngao cốt*). Toàn bộ hệ thống tên gọi mang tính hình tượng địa lý – thiên văn để dễ nhớ vị trí giải phẫu bề mặt.",
            [
                ("四維八方", "Tứ duy bát phương", "Bốn hướng góc và tám phía quanh gương mặt", "Nhắc nhìn cân đối toàn cục trước khi soi chi tiết"),
                ("伏犀骨", "Phục tê cốt", "Tên cổ chỉ vùng xương nổi dọc giữa trán nối sống mũi", "Danh pháp văn hóa, không quyết định địa vị hay phẩm hàm"),
                ("顴骨", "Quyền cốt", "Xương gò má hai bên mặt", "Yếu tố di truyền nhân chủng, không đo năng lực lãnh đạo"),
            ],
            "Các nhãn *tam phẩm* (quan lớn thời phong kiến) chỉ phản ánh thước đo xã hội xưa. Tuyệt đối không dùng khung xương sọ hay gò má để đánh giá năng lực, phẩm chất hay cơ hội của con người hôm nay.",
        ),
        (
            "nguyet-ba-04-cot-phap-cot-khi",
            "Chương 4 · Cốt Pháp & Cốt Khí: Tâm là chủ của Hình",
            "卷上 · 骨法與骨氣",
            _clean_verbatim_segment(
                t_shang,
                "凡骨形已見以手揣而識之者名為骨法",
                "是故神稍清",
            ),
            rev_shang,
            "Đây là một trong những đoạn triết lý sáng rõ nhất của sách: **xem phần tĩnh** chỉ thấy đường nét sẵn có (*cốt pháp*), còn **cảm nhận sinh khí động** mới nắm được chiều hướng thay đổi (*cốt khí*). Đặc biệt, cổ thư nhấn mạnh: *Tâm là chủ của Hình, Hình là đồ dùng của Tâm; Thần làm chủ Tâm*. Nếu Tâm giữ được sự thanh tỉnh và ngay ngắn thì phong thái tự nhiên sáng rõ.",
            [
                ("骨法 / 骨氣", "Cốt pháp / Cốt khí", "Phân biệt khung tĩnh bên ngoài với thần thái sống động bên trong", "Ưu tiên trạng thái năng lượng và tác phong hơn nét mặt cố định"),
                ("心者形之主", "Tâm giả hình chi chủ", "Tâm trí điều khiển và in dấu lên dáng điệu cơ thể", "Nền tảng triết học của thứ bậc Hình < Khí < Thần < Tâm"),
                ("清浄", "Thanh tịnh", "Tâm trí lắng sạch, bớt rối loạn do tham sân hay lo âu", "Giữ giấc ngủ, hơi thở và kỷ luật sinh hoạt giúp cải thiện thần sắc"),
            ],
            "Bản dịch lược bỏ câu phán giàu – nghèo cũ ở cuối đoạn để giữ vững tinh thần thực chứng: thanh tỉnh giúp ta làm việc sáng suốt và ứng xử điềm đạm hơn, nhưng không thay thế năng lực chuyên môn hay nỗ lực xã hội.",
        ),
        (
            "nguyet-ba-05-linh-nhac-cuu-thanh",
            "Chương 5 · Linh Nhạc: Chín tầng quán sát (Cửu Thành)",
            "卷上 · 靈嶽",
            _clean_verbatim_segment(
                t_shang,
                "今以精神氣色才智骨法次第考核設九成之術以觀之",
                "老君歌曰",
            ),
            rev_shang,
            "Thiên *Linh Nhạc* đề xuất thang quan sát **Cửu Thành** gồm 9 lớp đi từ sinh lực đến nhân cách: *(1) tinh thần, (2) hồn phách, (3) hình mạo, (4) khí sắc, (5) động chỉ, (6) hành tàng, (7) chiêm thị, (8) tài trí, (9) đức hạnh*. Điểm đáng quý là *đức hạnh đáng làm gương* và *ứng xử hợp nghĩa* nằm ở tầng cao nhất — vượt xa vẻ ngoài tĩnh lặng.",
            [
                ("九成之術", "Cửu thành chi thuật", "Khung chín tiêu chí quan sát toàn diện con người", "Gợi ý bảng tự soi đa chiều về sinh hoạt, tác phong và đạo đức"),
                ("動止 / 行藏", "Động chỉ / Hành tàng", "Cách đi đứng, dừng nghỉ và lúc tiến lúc lùi trong đời", "Biểu hiện hành vi nhất quán qua thời gian dài"),
                ("徳行可法", "Đức hạnh khả pháp", "Phẩm hạnh chân thực đủ để người khác tin cậy", "Xác nhận tiêu chuẩn tối hậu vẫn là hành động thực tế"),
            ],
            "Không biến 9 tiêu chí này thành bảng chấm điểm đẹp – xấu hay phán xét ngoại hình người khác. Hãy coi đây là gương tự rà soát thói quen ngủ nghỉ, phong thái lắng nghe và sự nhất quán của chính mình.",
        ),
        (
            "nguyet-ba-06-ha-nhac-ngu-nhac",
            "Chương 6 · Hà Nhạc: Ngũ Nhạc Tứ Độc & Lời nói là tiếng của tâm",
            "卷上 · 河嶽",
            _clean_verbatim_segment(
                t_shang,
                "言者心之聲也靈氣漏露發而成響",
                "夫聰明豁達者",
            ),
            rev_shang,
            "Sau khi ví năm vùng trên mặt với năm ngọn núi (*Ngũ Nhạc*) và bốn cửa giác quan với bốn dòng sông (*Tứ Độc*), thiên *Hà Nhạc* chuyển sang trọng tâm rất thực tế: **lời nói là tiếng vọng của tâm**. Khi tinh thần lắng dịu, người ta nói ngắn mà đúng; khi tâm rối bời, lời dễ vội và thừa. Cổ thư còn dẫn lời khuyên giữ miệng cẩn trọng, bớt bới móc lỗi người, *chậm nói mà nhanh làm*.",
            [
                ("言者心之聲", "Ngôn giả tâm chi thanh", "Lời ăn tiếng nói phản ánh trạng thái nội tâm", "Khớp trực tiếp với trục Thanh âm & giao tiếp hiện đại"),
                ("神静辭寡", "Thần tĩnh từ quả", "Khi tâm tĩnh lặng thì lời nói cô đọng, sáng rõ", "Kỹ năng giao tiếp điềm tĩnh giúp tăng độ tin cậy trong công việc"),
                ("訥於言敏於行", "Nột ư ngôn, mẫn ư hành", "Nói năng tiết chế nhưng hành động dứt khoát", "Lời nhắc tự rèn quý báu từ tư tưởng Nho gia cổ"),
            ],
            "Đo nhịp giọng hay cách nói chỉ phản ánh trạng thái hơi thở và sự bình tĩnh ngay lúc giao tiếp — không dùng để gán nhãn đạo đức, càng không suy diễn người ít nói luôn tốt hay người hoạt ngôn là nông cạn.",
        ),
        (
            "nguyet-ba-07-ngoc-cham",
            "Chương 7 · Ngọc Chẩm: Địa danh cổ trên vùng xương chẩm sau gáy",
            "卷上 · 玉枕",
            _clean_verbatim_segment(
                t_shang,
                "玉枕 兩耳上平為百㑹前為額後為腦前為星堂後為玉枕",
                "經云凡人有此骨者",
            ),
            rev_shang,
            "Thiên *Ngọc Chẩm* khép lại chín thiên gốc của *Nguyệt Ba Đỗng Trung Ký* bằng việc mô tả 18 hình thái đặt tên ẩn dụ cho vùng gồ xương sau gáy (*chữ nhất, chữ thập, chữ bát, chữ sơn, ngọc hoàn, ngưỡng nguyệt, phúc nguyệt…*). Đối với người nghiên cứu lịch sử y – văn hóa Á Đông, đây là bản ghi thú vị về cách người xưa mượn hình học chữ Hán để gọi tên cấu trúc giải phẫu.",
            [
                ("百會", "Bách hội", "Vùng đỉnh đầu giao nhau theo đường nối hai tai", "Thuật ngữ quen thuộc dùng chung với Đông y cổ điển"),
                ("玉枕", "Ngọc chẩm", "Vùng ụ chẩm phía sau đầu, ngang tầm tai", "Đặc điểm xương sọ biến thiên tự nhiên theo từng cá nhân"),
                ("十八般", "Thập bát ban", "Mười tám kiểu gọi tên ẩn dụ theo hình khối chữ cổ", "Giá trị tư liệu ngôn ngữ – hình tượng học lịch sử"),
            ],
            "Không có bằng chứng khoa học nào cho thấy hình dáng ụ xương chẩm sau gáy dự báo thọ yểu hay địa vị công hầu. Đọc thiên này thuần túy như một lát cắt về tư duy phân loại hình thái thời Tống.",
        ),
        (
            "nguyet-ba-08-thanh-am",
            "Chương 8 · Thanh Âm: Âm vang vững và nhịp hơi đều",
            "卷下 · 論聲",
            _clean_verbatim_segment(
                t_xia,
                "聲至喉而沉響者貴在喉而出響者須自立",
                "婦人有此聲者",
            ),
            rev_xia,
            "Phần bàn về giọng nói trong Quyển Hạ nhấn mạnh **sự đều đặn và liền mạch** của luồng hơi: âm vang trước sau cân bằng, không hụt hơi hay đứt quãng đột ngột, thường gắn với tinh thần vững vàng và sức bền thể lực khi giao tiếp. Ngược lại, tiếng nói gấp gáp, vỡ tiếng hoặc cạn hơi dễ xuất hiện khi cơ thể mệt mỏi, mất ngủ hay căng thẳng kéo dài.",
            [
                ("沉響", "Trầm hưởng", "Giọng phát sâu từ khoang hơi, có độ vang ổn định", "Giọng nói rõ chữ, vững nhịp hỗ trợ thuyết phục tự nhiên"),
                ("前後匀響", "Tiền hậu quân hưởng", "Âm lượng và nhịp độ đầu câu đến cuối câu đều đặn", "Kết quả của luyện tập hơi thở bụng và sự điềm tĩnh"),
                ("破聲", "Phá thanh", "Giọng khàn vỡ, đứt đoạn do gồng cổ hoặc mệt sức", "Có thể do viêm họng, thiếu ngủ hoặc áp lực — không đoán vận"),
            ],
            "Bản trích dừng trước đoạn bình luận cổ mang thiên kiến giới tính (*phu nhân... vượng phu / phương phu*) để loại bỏ định kiến phong kiến. Về mặt thực tế, giọng nói hoàn toàn có thể cải thiện qua luyện hơi thở và nghỉ ngơi.",
        ),
        (
            "nguyet-ba-09-hinh-huyet-khi-than",
            "Chương 9 · Hình – Huyết – Khí – Thần & Đạo an thần",
            "卷下 · 形血氣神",
            _clean_verbatim_segment(
                t_xia,
                "夫形以養血血以養氣氣以養神故形全則血全",
                "能觀其寤寐則知人貴賤也",
            ),
            rev_xia,
            "Đoạn văn nối liền tướng học với dưỡng sinh Đông phương: **Hình nuôi Huyết, Huyết nuôi Khí, Khí nuôi Thần**. Thân thể được chăm sóc đúng mực thì tuần hoàn khỏe, hơi thở êm thì tinh thần lắng vững. Cổ thư dẫn lời *Mạnh Tử* nhắc rằng khí loạn làm động tâm, nên người hiểu đạo đặt việc **an định tinh thần** lên hàng đầu — và giấc ngủ sâu, tỉnh táo khi thức (*ngộ mị*) là chỉ dấu rõ nhất của sức khỏe tinh thần.",
            [
                ("形養血・氣養神", "Hình dưỡng huyết, khí dưỡng thần", "Chuỗi nuôi dưỡng từ thể chất tới tinh thần", "Khớp thực tiễn giấc ngủ, vận động và thở chậm hiện đại"),
                ("氣不和則神暴", "Khí bất hòa tắc thần bạo", "Hơi thở gấp, căng thẳng làm tâm dễ nóng nảy", "Giải thích đơn giản vì sao nghỉ 5 phút thở sâu đổi hẳn thần thái"),
                ("寤寐", "Ngộ mị", "Trạng thái thức tỉnh táo và ngủ yên giấc", "Gợi ý quan sát nhịp sinh học 7 ngày thay vì nhìn một tấm ảnh"),
            ],
            "Không biến câu *ngộ mị* hay *đồng tử sáng/tối* thành tiêu chuẩn phân chia sang – hèn hay chẩn đoán bệnh lý. Nếu thường xuyên mất ngủ, mệt mỏi kéo dài, hãy thăm khám chuyên khoa y tế.",
        ),
        (
            "nguyet-ba-10-hua-phu-that-thon",
            "Chương 10 · Hứa Phụ: Bảy tấc mặt không bằng một tấc tâm",
            "卷下 · 許負論心",
            _clean_verbatim_segment(
                t_xia,
                "許負謂七寸之靣不如一寸之心七寸之靣易見一寸之心難測",
                "積行者難相",
            ),
            rev_xia,
            "Ở đoạn kết Quyển Hạ, chính cuốn sách tướng cổ tự đặt ra **giới hạn nhận thức tối thượng**: *Hứa Phụ nói bảy tấc gương mặt không bằng một tấc tấm lòng; mặt ngoài dễ thấy, lòng người khó dò*. Người bền bỉ tích đức, giữ hành vi thiện lành thì ngay cả phép tướng cũng không thể đóng khung được — vì **tâm và hành động luôn có quyền chuyển hóa diện mạo và cuộc đời**.",
            [
                ("七寸之面", "Thất thốn chi diện", "Gương mặt bên ngoài dễ nhìn thấy trong khoảnh khắc", "Dữ liệu bề mặt luôn bị giới hạn bởi góc chụp và thời điểm"),
                ("一寸之心", "Nhất thốn chi tâm", "Nội tâm, động cơ và đạo đức khó đo lường từ ảnh", "Chỉ hiểu dần qua hành vi nhất quán và trải nghiệm lâu dài"),
                ("積行者難相", "Tích hành giả nan tướng", "Người kiên trì làm điều đúng vượt khỏi khuôn đoán cũ", "Khẳng định cốt lõi: nếp sống chủ động quyết định tương lai"),
            ],
            "Lưu ý biên tập đạo đức: các bài thơ cổ ở cuối Quyển Hạ như *Hung bạo ngũ chương*, *Ác tử ngũ chương*, *Tật bệnh ngũ chương*, *Yểu chiết ngũ chương* và phần *Bát hạn* tuyệt đối không được tái sử dụng làm lời phán đoán tuổi thọ hay bệnh tật trong ứng dụng hiện đại.",
        ),
    ]

    md_parts = [
        "# Nguyệt Ba Đỗng Trung Ký (Khâm Định Tứ Khố Toàn Thư)",
        "",
        "> **Ấn phẩm phạm vi công cộng (trước năm 1912):** Tuyển biên song ngữ 10 chương cốt lõi từ bản *Khâm Định Tứ Khố Toàn Thư* lưu trên Chinese Wikisource (`提要`, `卷上`, `卷下`), giữ nguyên văn từng đoạn Hán tự sạch và đóng khung đọc phản biện đạo đức cho người đọc hiện đại.",
        "",
        "> **Nguyên tắc biên tập sạch định kiến:** Các mục cổ như *Bát hạn*, *Hung bạo ngũ chương*, *Ác tử ngũ chương*, *Tật bệnh ngũ chương*, *Yểu chiết ngũ chương* cùng các câu phán theo giới tính trong bản xưa **không** được trích dùng như lời dự báo vận mệnh hay y khoa; toàn bộ ấn phẩm xoay quanh trục *Hình < Khí < Thần < Tâm* và lời kết *Bảy tấc mặt không bằng một tấc tâm*.",
        "",
    ]

    monos = []
    for slug, title_vi, title_zh, zh_quote, revid, guide_vi, lex_rows, note_vi in chapters:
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
            "source_quote_zh": zh_quote[:360],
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
    title_vi = "Nguyệt Ba Đỗng Trung Ký (Khâm Định Tứ Khố Toàn Thư)"
    author = "Khuyết danh (chín thiên cổ) · Kỷ Quân đề yếu (Thanh, 1781)"
    subtitle = "Song ngữ 10 chương · Cửu Thành, Thanh Âm & Bảy tấc mặt không bằng một tấc tâm"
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
    assert flat_text.count("Dẫn đọc & Dịch ý tiếng Việt") == 10
    assert "không bằng một tấc tâm" in flat_text.lower()

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "欽定四庫全書 · 月波洞中記 (提要 · 卷上 · 卷下)",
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
            f"https://zh.wikisource.org/w/index.php?oldid={rev_xia}",
        ],
        "monograph_count": 10,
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
        "editorial_filter_note": "Lọc sạch các đoạn chứa ký tự hiếm chưa xác định và đóng khung đọc phản biện đạo đức cho các bài thơ dự báo cổ trong Quyển Hạ.",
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

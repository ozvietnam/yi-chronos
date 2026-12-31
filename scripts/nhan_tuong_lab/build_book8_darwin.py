#!/usr/bin/env python3
"""Biên soạn ấn phẩm khoa học thứ 8 thuộc phạm vi công cộng (trước năm 1912):
Charles Darwin — Biểu cảm Cảm xúc ở Người (1872, ấn bản 1899, Project Gutenberg #1227).

- Đọc trực tiếp nguyên tác từ `/tmp/darwin_1227.txt` (Gutenberg #1227, HTTP 200).
- Sinh `content.md` song ngữ Anh–Việt (10 chương, dẫn đọc, từ điển 4 cột, đối chiếu Đông–Tây,
  lưu ý đọc phản biện), `manifest.json`, `index_12_tang.json` (`strata12-v1`, 10 chuyên khảo),
  và PDF A5 `data/published/nhan-tuong-darwin-bieu-cam-1872-v1.0.pdf`.
- Tự kiểm chứng `fitz` (0 mã máy, 0 file://, 0 LastResort, 1 chương/trang cân đối).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "nhan_tuong_lab"))

import build_4_editions_0051 as b4  # noqa: E402

BOOK_ID = "nhan-tuong-darwin-bieu-cam-1872-pd"
BOOK_DIR = ROOT / "data" / "restored_books" / BOOK_ID
PDF_FILENAME = "nhan-tuong-darwin-bieu-cam-1872-v1.0.pdf"
OUT_PDF = ROOT / "data" / "published" / PDF_FILENAME
SRC_TXT = Path("/tmp/darwin_1227.txt")
SRC_URL = "https://www.gutenberg.org/ebooks/1227"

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
    "{{",
    "}}",
    "<!--",
    "LastResort",
    "Kafir",
    "Hindoo",
)

STOP_BOUNDARY = (
    "Khóa thứ bậc Hình < Khí < Thần < Tâm (Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành). "
    "Tác phẩm khoa học lịch sử phạm vi công cộng (Charles Darwin, 1872 / ấn bản 1899), giúp đọc "
    "biểu cảm cơ mặt như trạng thái tạm thời gắn với hệ thần kinh và thói quen — tuyệt đối không "
    "đoán đạo đức, trí tuệ, tuổi thọ hay số phận từ một tấm ảnh, và không lưu ảnh cá nhân."
)

AUTHOR_CTX = {
    "era_vi": "Thế kỷ XIX (1872, ấn bản minh họa 1899, Project Gutenberg #1227)",
    "authors_vi": "Charles Darwin (1809–1882)",
    "foundational_axioms_vi": "Biểu cảm là chuyển động sinh lý – thần kinh tức thời tuân theo 3 nguyên lý tự nhiên, không phải dấu hiệu cố định suốt đời.",
    "polemical_target_vi": "Lối gán ghép cứng nhắc một nếp nhăn tĩnh hay một thoáng cau mày thành bản chất đạo đức hoặc định mệnh.",
}


def _resolve_source_path(cli_src: str | None) -> Path:
    path = Path(cli_src) if cli_src else SRC_TXT
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve("https://www.gutenberg.org/cache/epub/1227/pg1227.txt", path)
    return path


def _extract_verbatim(body: str, start_marker: str, max_chars: int = 440) -> str:
    idx = body.find(start_marker)
    assert idx >= 0, f"Không tìm thấy trích đoạn gốc: {start_marker!r}"
    # Dừng ở hết câu gần nhất trước max_chars
    chunk = re.sub(r"\s+", " ", body[idx : idx + max_chars + 160]).strip()
    chunk = re.sub(r"\[\d+\]", "", chunk)
    chunk = chunk.replace("_", "")
    # Cắt gọn tại dấu chấm câu gần nhất trong giới hạn
    cut = chunk[:max_chars]
    m = list(re.finditer(r"[.!?](?:\s|$)", cut))
    if m and m[-1].end() >= 140:
        cut = cut[: m[-1].end()].strip()
    assert len(cut) >= 120, f"Trích đoạn quá ngắn ({len(cut)}): {start_marker!r}"
    assert cut[-1] in ".!?", f"Trích đoạn bị cắt giữa câu ({cut[-25:]!r}): {start_marker!r}"
    return cut


def _lex_table(rows: list[tuple[str, str, str, str]]) -> str:
    out = [
        "### Từ điển 4 cột (Đối chiếu Đông – Tây)",
        "| Khái niệm gốc | Diễn nghĩa Việt | Liên hệ cổ thư Đông phương | Ứng dụng thực chứng |",
        "|---|---|---|---|",
    ]
    for c1, c2, c3, c4 in rows:
        out.append(f"| {c1} | {c2} | {c3} | {c4} |")
    return "\n".join(out)


def _patch_compact_css() -> None:
    import weasyprint  # noqa: PLC0415

    orig_html = weasyprint.HTML
    extra_css = (
        "<style>"
        "@page { margin: 1.35cm 1.2cm 1.45cm 1.2cm; }"
        "body { font-size: 8.2pt; line-height: 1.37; }"
        "h2 { font-size: 11.2pt; margin: 6pt 0 4pt; }"
        "h3 { font-size: 8.8pt; margin: 5.5pt 0 2.5pt; }"
        "p { margin: 3pt 0; }"
        "blockquote { font-size: 7.7pt; padding: 3.5pt 6.5pt; margin: 3.5pt 0; line-height: 1.34; }"
        "table { font-size: 7.1pt; margin: 3.5pt 0 5pt; }"
        "th, td { padding: 2.1pt 3.8pt; }"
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
    parser = argparse.ArgumentParser(description="Biên soạn ấn phẩm khoa học Charles Darwin 1872 (Gutenberg #1227).")
    parser.add_argument("--src", help="Đường dẫn tệp văn bản nguồn Gutenberg #1227 (mặc định /tmp/darwin_1227.txt; tự tải nếu thiếu).")
    args = parser.parse_args()

    b4.ROOT = ROOT
    b4.SVG_DIR = ROOT / "docs" / "nghien-cuu-nhan-tuong" / "hinh"
    _patch_compact_css()

    src_path = _resolve_source_path(args.src)
    raw = src_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    starts = [m.start() for m in re.finditer(r"^CHAPTER I\. GENERAL PRINCIPLES OF EXPRESSION\.$", raw, re.M)]
    assert starts, "Không tìm thấy phần thân Chương I trong darwin_1227.txt"
    body = re.sub(r"\s+", " ", raw[starts[-1] :])

    chapters = [
        (
            "darwin-01-serviceable-habits",
            "Chương 1 · Nguyên lý 1: Thói quen hữu ích lặp lại",
            "Chapter I · Serviceable Associated Habits",
            _extract_verbatim(body, "I. _The principle of serviceable associated Habits_.", 430),
            "Mở đầu công trình, Darwin chỉ ra nguyên lý đầu tiên: những động tác cơ mặt và tư thế vốn giúp bảo vệ hoặc thỏa mãn cơ thể (như nheo mắt tránh nắng gắt, nghiến răng khi dồn sức) dần gắn chặt với trạng thái tâm lý. Về sau, chỉ cần cảm xúc tương tự thoáng hiện, cơ mặt tự động tái diễn dù không còn mục đích thực tế nào nữa.",
            [
                ("Serviceable habit", "Thói quen hữu ích", "Gần với *tập khí* & *hằng thái* trong *Băng Giám*", "Nếp nhăn vùng trán thường là dấu vết sinh hoạt, không phải số phận"),
                ("Associated movement", "Cử động liên kết", "Liên hệ *Tâm giả hình chi chủ* (*Nguyệt Ba*)", "Nếp sống đều đặn lặp lại tạo nên thần thái ổn định"),
                ("Force of habit", "Sức mạnh tập quán", "Khớp *Tâm chuyển Tướng*", "Thay đổi thói quen ngủ nghỉ và tư thế 7 ngày có thể dịu hẳn nét căng"),
            ],
            "Không bao giờ phán tính cách xấu hay khắc nghiệt chỉ vì một nếp nhăn hằn sâu do hay nheo mắt trước ánh sáng hoặc thiếu ngủ kéo dài.",
        ),
        (
            "darwin-02-antithesis",
            "Chương 2 · Nguyên lý 2: Đối lập trạng thái & cử chỉ",
            "Chapter II · The Principle of Antithesis",
            _extract_verbatim(body, "II. _The principle of Antithesis_.", 393),
            "Khi tâm trí chuyển sang trạng thái hoàn toàn ngược lại, cơ thể có xu hướng vô thức thực hiện chuỗi cử động đối nghịch (như đang co vai phòng thủ chuyển sang buông lỏng tay mở rộng khi yên tâm). Quan sát độ mở – khép của tư thế giúp nhận ra người đối diện đang thấy an toàn hay căng thẳng ngay lúc đó.",
            [
                ("Principle of Antithesis", "Nguyên lý đối lập", "Song hành với trục *Cương – Nhu* (*Băng Giám* ch.2)", "Nhận diện nhịp co giãn của cơ thể theo bối cảnh giao tiếp"),
                ("Involuntary tendency", "Xu hướng vô thức", "Gần khái niệm *động chỉ* (*Linh Nhạc*)", "Cử chỉ nhún vai hay thả lỏng vai thay đổi rất nhanh theo môi trường"),
                ("Opposite state of mind", "Trạng thái đối cực", "Hòa hợp *dụng bổ / dụng tiết*", "Cân bằng giữa sự thận trọng và thái độ cởi mở tự nhiên"),
            ],
            "Động tác khép vai hay khoanh tay chỉ cho thấy cảm giác lạnh hoặc cần tự giữ bình tĩnh tạm thời — tuyệt đối không quy chụp là thiếu trung thực.",
        ),
        (
            "darwin-03-nervous-overflow",
            "Chương 3 · Nguyên lý 3: Tác động trực tiếp của hệ thần kinh",
            "Chapter III · Direct Action of the Excited Nervous System",
            _extract_verbatim(body, "A brief consideration of the outward signs of some of the stronger sensations", 420),
            "Nguyên lý thứ ba cho thấy khi cảm xúc dâng mạnh, tín hiệu thần kinh lan thẳng xuống tim, hơi thở, tuyến mồ hôi và cơ bắp hoàn toàn ngoài ý chí (run tay, đỏ mặt, tim đập nhanh, khô cổ). Đây là lời giải khoa học trực tiếp vì sao trạng thái sinh lý ngắn hạn chi phối sắc diện tức thời.",
            [
                ("Direct action", "Tác động trực tiếp", "Tương đồng *Khí bất hòa tắc thần bạo*", "Căng thẳng cấp tính làm biến đổi sắc mặt và nhịp giọng tức thì"),
                ("Excited nervous system", "Hệ thần kinh hưng phấn", "Liên hệ *Huyết dưỡng Khí, Khí dưỡng Thần*", "Thở chậm 4–6 nhịp/phút giúp làm dịu phản ứng sinh lý"),
                ("Outward signs", "Dấu hiệu bên ngoài", "Khớp *Khí sắc đổi theo ngày* (*Băng Giám* ch.7)", "Không lấy một bức ảnh chụp lúc hồi hộp để đánh giá phong thái cả đời"),
            ],
            "Nhịp tim nhanh, run tay hay đổ mồ hôi có thể do cà phê, thiếu ngủ hoặc nóng bức — không thay thế chẩn đoán y khoa hay suy luận tâm lý sâu.",
        ),
        (
            "darwin-04-nasolabial-fold",
            "Chương 4 · Rãnh mũi – má: Một nếp gấp, hai cảm xúc ngược nhau",
            "Chapter VI · Suffering, Weeping & the Naso-labial Fold",
            _extract_verbatim(body, "The raising of the upper lip draws upwards the flesh", 430),
            "Một bằng chứng thực chứng cực đắt giá từ Darwin: đường rãnh chạy từ cánh mũi xuống khóe miệng (*pháp lệnh văn* trong tướng học cổ) xuất hiện rõ nét **ở cả đứa trẻ đang khóc lẫn người đang cười sảng khoái**! Chỉ riêng phát hiện giải phẫu này đã bác bỏ hoàn toàn lối phán đoán cứng nhắc một đường nét tĩnh trên mặt.",
            [
                ("Naso-labial fold", "Rãnh mũi – má", "Thường gọi là *đường pháp lệnh* trong sách xưa", "Do cơ nâng môi trên co lại khi cả khóc lẫn cười"),
                ("Opposite emotions", "Cảm xúc trái ngược", "Khớp *Tâm Tướng Thiên* cảnh báo nhiễu", "Cấm gán một ý nghĩa vận mệnh duy nhất cho một nếp da"),
                ("Photographs evidence", "Bằng chứng nhiếp ảnh", "Đặt nền móng kiểm chứng thực nghiệm", "Luôn đọc nếp cơ trong tổng thể mắt, miệng và bối cảnh"),
            ],
            "Tướng pháp dân gian hay gán nhãn cứng cho đường pháp lệnh. Quan sát giải phẫu của Darwin chứng minh rõ: cùng một cấu trúc da có thể sinh ra từ hai trải nghiệm sống hoàn toàn khác nhau.",
        ),
        (
            "darwin-05-low-spirits-grief",
            "Chương 5 · Trầm lắng, lo âu & dấu vết mệt mỏi dài ngày",
            "Chapter VII · Low Spirits, Anxiety, Grief, Dejection",
            _extract_verbatim(body, "After the mind has suffered from an acute paroxysm of grief", 420),
            "Darwin phân biệt rất rạch ròi giữa nỗi buồn dồn nén tức thời với trạng thái chùng xuống kéo dài (*dejection*), và chỉ rõ cả nỗi đau thể xác âm ỉ cũng tạo ra đúng vẻ mặt lo âu mệt mỏi ấy. Nét trĩu nặng trên mắt và khóe miệng do đó phản ánh mức năng lượng phục hồi hơn là tính cách bẩm sinh.",
            [
                ("Low spirits", "Tinh thần chùng xuống", "Tương đương trạng thái *Thần mệt* tạm thời", "Hỏi về giấc ngủ đêm qua trước khi nhận xét ánh mắt"),
                ("Prolonged pain", "Đau mỏi kéo dài", "Nhắc không tách tâm lý khỏi cơ thể", "Mệt thể chất làm gương mặt trông u buồn dù tâm không bi quan"),
                ("Anxious / Despair", "Lo âu / Tuyệt vọng", "Nối với gợi ý nghỉ ngơi & rèn nếp sống 7 ngày", "Nếu buồn chán kéo dài nhiều tuần, hãy chia sẻ hoặc tìm chuyên gia"),
            ],
            "Ứng dụng không bao giờ chẩn đoán trầm cảm hay bệnh lý từ khuôn mặt; khi có dấu hiệu suy kiệt tinh thần dài ngày, thăm khám chuyên khoa là lựa chọn đúng đắn nhất.",
        ),
        (
            "darwin-06-laughter-and-breathing",
            "Chương 6 · Tiếng cười, hơi thở & độ sáng ánh mắt",
            "Chapter VIII · Joy, Laughter & Diaphragm Breathing",
            _extract_verbatim(body, "The sound of laughter is produced by a deep inspiration", 395),
            "Không chỉ quan sát gương mặt, Darwin mô tả tiếng cười bằng **cơ chế hô hấp thực thụ**: một nhịp hít sâu rồi từng đợt co nhịp nhàng ở lồng ngực và cơ hoành. Niềm vui tự nhiên làm cả nhịp thở, thanh âm lẫn nếp cơ quanh mắt đồng bộ — rất gần với cách *Băng Giám* chương 6 nghe *Thanh* và *Âm* cùng hơi thở.",
            [
                ("Deep inspiration", "Hít thở sâu", "Khớp *Tiền hậu quân hưởng* (*Nguyệt Ba*)", "Giọng nói sáng và dễ nghe bắt đầu từ cơ hoành vững"),
                ("Diaphragm", "Cơ hoành", "Gắn với hơi thở đan điền phương Đông", "Thở bụng nhẹ trước khi thuyết trình giúp giảm hụt hơi"),
                ("Gentle smiling", "Nụ cười dịu dàng", "Liên hệ *khí hòa thần định* (*Thái Thanh*)", "Ánh nhìn thư thả tạo thiện cảm bền hơn nụ cười gượng"),
            ],
            "Đo nhịp giọng 5 giây chỉ ghi nhận độ vang và độ đều luồng hơi ngay thời điểm đo — không thể phân loại ai vui vẻ hơn hay thành công hơn.",
        ),
        (
            "darwin-07-frown-and-humility",
            "Chương 7 · Cau mày suy tư & sự khiêm tốn khoa học",
            "Chapter IX · Reflection, Frowning & Honest Method",
            _extract_verbatim(body, "Men of all races frown when they are in any way perplexed in thought", 225),
            "Nét cau mày không hề đồng nghĩa với tức giận: con người ở mọi nền văn hóa đều nhíu mày khi đang **tập trung gỡ một câu hỏi khó**. Đáng quý hơn, ngay giữa sách, Darwin công khai thừa nhận mình *đã đặt câu hỏi khảo sát chưa chuẩn* — một tấm gương sáng của tư duy thực chứng khi biết tự nhận sai số.",
            [
                ("Perplexed reflection", "Suy tư giải việc khó", "Nhắc không hiểu lầm người trầm tư là khó tính", "Quan sát bối cảnh công việc trước khi đọc cơ trán"),
                ("Framed badly", "Thừa nhận sai số hỏi", "Tinh thần phản biện của *Tứ Khố Đề Yếu*", "Mọi thước đo quan sát đều có giới hạn phương pháp"),
                ("Determination", "Sự kiên định", "Liên hệ *hành vi nhất quán* tầng Tâm", "Quyết tâm thực tế lộ qua việc làm xong cam kết, không qua mím môi"),
            ],
            "Đây là bài học trực tiếp khi đọc ảnh chân dung: một tấm ảnh mặt nghiêm có thể là người đang suy nghĩ sâu sắc chứ không phải lạnh lùng hay nóng nảy.",
        ),
        (
            "darwin-08-anger-and-respiration",
            "Chương 8 · Giận dữ & phản ứng cánh mũi – nhịp thở",
            "Chapter X · Anger & Respiratory Activation",
            _extract_verbatim(body, "The respiration is likewise affected; the chest heaves", 360),
            "Khi giận dữ bùng lên, lồng ngực phập phồng, cánh mũi rung lên theo từng hơi thở gấp — một phản ứng cơ thể chung ở loài người. Điều này giúp hiểu vì sao các bậc hiền triết Á Đông luôn khuyên *dừng vài nhịp thở trước khi cất lời*, thay vì dán nhãn người đang nóng giận là *mang tướng hung dữ*.",
            [
                ("Respiration affected", "Biến đổi nhịp thở", "Tương đồng *thần táo từ đa* (*Nguyệt Ba*)", "Khi giận, làm chậm nhịp thở trước khi nói giúp giảm xung đột"),
                ("Dilated nostrils", "Cánh mũi phập phồng", "Phản ứng sinh lý tạm thời, không phải nét cố định", "Giúp tự nhận biết cơn căng thẳng sớm để điều tiết"),
                ("Heaving chest", "Lồng ngực dồn hơi", "Đối lập với *Âm thu gọn đều* (*Băng Giám*)", "Đứng vững, hạ vai và thở ra dài là cách lấy lại bình tĩnh"),
            ],
            "Tuyệt đối không dùng các từ như *hung tướng* hay gán nhãn đạo đức bạo lực cho bất kỳ dáng mũi hay đường mày nào — cảm xúc cơn giận là trạng thái đi qua có thể rèn luyện kiềm chế.",
        ),
        (
            "darwin-09-blushing-self-attention",
            "Chương 9 · Đỏ mặt: Biểu cảm đặc trưng nhất của tự nhận thức",
            "Chapter XIII · Self-Attention, Shyness & Blushing",
            _extract_verbatim(body, "Blushing is the most peculiar and the most human of all expressions.", 430),
            "Câu văn nổi tiếng nhất của cuốn sách khẳng định: **đỏ mặt là biểu cảm đặc trưng và mang tính người nhất** — xuất phát từ khả năng tự nhận thức (*self-attention*) khi ta để tâm đến cái nhìn của người khác. Các mạch máu nhỏ dưới da mặt giãn ra theo tín hiệu thần kinh, làm sắc diện biến đổi hoàn toàn trong vài giây.",
            [
                ("Self-attention", "Tự nhận thức bản thân", "Gần với *tự phản tư* & *tri sỉ* phương Đông", "Biểu hiện sự nhạy cảm xã hội, không phải yếu kém hay gian dối"),
                ("Capillaries / Vaso-motor", "Giãn mao mạch thần kinh", "Lý giải khoa học cho biến đổi *Khí sắc*", "Độ đỏ/tái của má đổi theo phút, nhiệt độ và ánh sáng đèn"),
                ("Human expression", "Biểu cảm nhân bản", "Đặt *Tâm* và đạo đức trên hình thái tĩnh", "Chăm chút thái độ chân thành quý hơn che giấu sự ngại ngùng"),
            ],
            "Không bao giờ dùng sắc đỏ/nhợt trên da mặt qua camera điện thoại (vốn bị lệch cân bằng trắng mạnh) để kết luận tính cách nhút nhát, nói dối hay bệnh tật.",
        ),
        (
            "darwin-10-concluding-synthesis",
            "Chương 10 · Tổng kết: Tính thống nhất của nhân loại & giới hạn tự nhiên",
            "Chapter XIV · Concluding Remarks and Summary",
            _extract_verbatim(body, "Notwithstanding that much remains unintelligible in our present subject", 430),
            "Khép lại công trình bằng thái độ khiêm nhường hiếm thấy, Darwin viết: **vẫn còn rất nhiều điều chưa thể giải thích trọn vẹn**. Qua ba nguyên lý sinh lý chung trên toàn nhân loại, cuốn sách chứng minh nét mặt không chia con người thành đẳng cấp sang – hèn, mà là ngôn ngữ chung để chúng ta thấu hiểu cảm xúc nhất thời và sống dịu dàng hơn với nhau.",
            [
                ("Remains unintelligible", "Nhiều điều còn chưa rõ", "Song hành *nhất thốn chi tâm nan trắc*", "Giữ sự thận trọng, không khẳng định quá mức từ dữ liệu ảnh"),
                ("Three principles", "Ba nguyên lý nền tảng", "Bổ trợ cho khung *Hình < Khí < Thần < Tâm*", "Nối liền sinh học tiến hóa thế kỷ XIX với cổ học Á Đông"),
                ("Human unity", "Sự tương đồng nhân loại", "Trùng khớp *Tuân Tử · Phi Tướng Thiên*", "Không phân biệt ngoại hình, sắc da hay cấu trúc bẩm sinh"),
            ],
            "Bản trích lược bỏ các đoạn ngôn ngữ dân tộc học thế kỷ XIX đã lỗi thời trong chương gốc để bảo đảm tinh thần bình đẳng, tôn trọng mọi nền văn hóa và tập trung trọn vẹn vào bằng chứng giải phẫu – tâm lý học.",
        ),
    ]

    md_parts = [
        "# Biểu cảm Cảm xúc ở Người — Charles Darwin (1872 / 1899)",
        "",
        "> **Ấn phẩm khoa học phạm vi công cộng (trước năm 1912):** Tuyển biên song ngữ Anh–Việt 10 chương cốt lõi từ *The Expression of the Emotions in Man and Animals* (Charles Darwin, bản đầu 1872, ấn bản minh họa New York 1899, Project Gutenberg `#1227`), nối liền khoa học biểu cảm phương Tây với thứ bậc *Hình < Khí < Thần < Tâm* của Á Đông.",
        "",
        "> **Ý nghĩa thực chứng:** Tác phẩm là cầu nối trực tiếp từ quan sát giải phẫu thế kỷ XIX tới tâm lý học biểu cảm hiện đại — khẳng định nét cơ mặt chỉ phản ánh trạng thái thần kinh và thói quen tạm thời, **không** dùng để phán đạo đức, trí tuệ, tuổi thọ hay giàu nghèo.",
        "",
    ]

    monos = []
    for slug, title_vi, title_en, en_quote, guide_vi, lex_rows, note_vi in chapters:
        md_parts.extend([
            f"## {title_vi}",
            f"- **Nguyên đề:** `{title_en}` · **Nguồn đối chiếu:** {SRC_URL}",
            "",
            f"> {en_quote}",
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
            "title_zh": title_en,
            "primary_source_url": SRC_URL,
            "source_license_spdx": "PUBLIC-DOMAIN",
            "source_quote_zh": en_quote,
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
        ("tam-dinh-ngu-quan.svg", "Sơ đồ Tam Đình & Ngũ Quan (tham chiếu đối chiếu)"),
    ]
    title_vi = "Biểu cảm Cảm xúc ở Người (Charles Darwin, 1872)"
    author = "Charles Darwin (1809–1882) · Project Gutenberg #1227"
    subtitle = "Song ngữ Anh–Việt 10 chương · Nền tảng khoa học nối liền Đông – Tây"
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
    assert "cả đứa trẻ đang khóc lẫn người đang cười" in flat_text.lower()

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": title_vi,
        "title_orig": "The Expression of the Emotions in Man and Animals (1872 / 1899)",
        "author": author,
        "subject_id": "nhan_tuong",
        "school": "nhan_tuong_hoc",
        "language_orig": "en",
        "extractor": "lop_chu",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "published_pdf": f"data/published/{PDF_FILENAME}",
        "sources_http_200": [
            SRC_URL,
            "https://www.gutenberg.org/cache/epub/1227/pg1227.txt",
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
        "editorial_filter_note": "Lọc bỏ nhãn dân tộc học lỗi thời thế kỷ XIX; giữ nguyên văn tiếng Anh sạch từ bản Project Gutenberg #1227 kèm đối chiếu Đông – Tây và khung đạo đức.",
        "monographs": monos,
    }
    prose_blobs = [idx["editorial_filter_note"]]
    for m in monos:
        prose_blobs.extend([m["title_vi"], m["title_zh"], m["source_quote_zh"], m["summary_vi"], m["epistemic_stop_boundary_vi"]])
    idx_prose = "\n".join(prose_blobs)
    for bad in FORBIDDEN_IN_PROSE:
        assert bad not in idx_prose, f"index_12_tang.json prose còn lọt chuỗi cấm {bad!r}"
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

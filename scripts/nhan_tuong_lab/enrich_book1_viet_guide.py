#!/usr/bin/env python3
"""Bổ sung phần Dẫn đọc & Dịch ý tiếng Việt, Lưu ý đọc phản biện cổ văn,
Gợi ý tự quán sát thực tế và mở rộng Từ điển 4 cột cho cả 4 phần ấn phẩm #1:
`data/restored_books/nhan-tuong-bang-giam-tam-tuong-tuan-tu/content.md`.

Nguyên tắc:
- Giữ nguyên 100% nguyên văn cổ bản chữ Hán từ Chinese Wikisource.
- Chạy lặp không nhân đôi (idempotent).
- Sạch 100% mã máy và giữ nghiêm thứ bậc `Hình < Khí < Thần < Tâm`.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOOK1_MD = ROOT / "data" / "restored_books" / "nhan-tuong-bang-giam-tam-tuong-tuan-tu" / "content.md"
BOOK1_MAN = ROOT / "data" / "restored_books" / "nhan-tuong-bang-giam-tam-tuong-tuan-tu" / "manifest.json"
BOOK1_PDF = ROOT / "data" / "published" / "nhan-tuong-bang-giam-co-dien-v1.0.pdf"

MARKER = "**Dẫn đọc & Dịch ý tiếng Việt:**"

INSERT_AFTER: list[tuple[str, str]] = [
    (
        "- **Nguyên đề:** `神骨章第一` · **Nguồn:** https://zh.wikisource.org/wiki/%E5%86%B0%E9%91%91",
        f"{MARKER} *Băng Giám* mở đầu bằng ví von nổi tiếng: **đập bỏ vỏ trấu mới lộ hạt gạo (*Thần*); núi sụt mà đá vẫn trấn giữ (*Cốt*)**. "
        "Toàn thân tinh thần tụ ở đôi mắt; để phân biệt chính – tà phải xem **lúc tĩnh và lúc động** (*tĩnh như ngậm châu/ngọc trai, động như nước tràn*), và xem kỹ chỗ **tiếp nối việc chưa xong** (*thoát lược* — sự phóng khoáng ở việc lớn) lẫn **đường kim mũi chỉ ở việc đã xong** (*châm tuyến* — sự chu đáo không làm ẩu). "
        "Cuối thiên mô tả 9 điểm nổi khung xương đầu – mặt (*cửu khởi*), đọc hiện đại chỉ xem như lịch sử mỹ thuật quan sát.\n\n"
        "**Lưu ý đọc phản biện cổ văn:** Câu gắn gò má với tử tức hay sống mũi phạm lông mày với tuổi thọ cha mẹ (*đường thượng bất thọ*) là quan niệm xưa; bản đọc giữ nguyên để tra cứu và không áp đặt lên bất kỳ ai.",
    ),
    (
        "- **Nguyên đề:** `剛柔章第二` · **Nguồn:** https://zh.wikisource.org/wiki/%E5%86%B0%E9%91%91",
        f"{MARKER} Sau *Thần Cốt* là cân bằng **Cương – Nhu**: cái thiếu cần chủ động bồi đắp (*bất túc dụng bổ*), cái thừa cần biết tiết chế (*hữu dư dụng tiết*). "
        "Điểm tinh tế nhất nằm ở đoạn *nội cương nhu*: quan sát ba cặp phản ứng tâm lý (**mừng – giận**, **ẩn – lộ**, **nông – sâu**). Tác giả nhắc rằng người chỉ bộc trực mà thiếu chu toàn dễ bỏ dở giữa chừng; người sắc sảo nếu giữ lòng rộng rãi mới đi được đường dài.\n\n"
        "**Lưu ý đọc phản biện cổ văn:** Câu *“hỏa hình đới kim thì ba mươi chết”* là lối nói tượng trưng cực đoan của cổ học ngũ hành, tuyệt đối không phải dự đoán tuổi thọ.",
    ),
    (
        "- **Nguyên đề:** `容貌章第三` · **Nguồn:** https://zh.wikisource.org/wiki/%E5%86%B0%E9%91%91",
        f"{MARKER} Thiên *Dung Mạo* đưa ra chuẩn thẩm mỹ rất nhân văn: **“Dung quý chỉnh” — cái quý nằm ở sự hài hòa, không nằm ở khuôn mẫu đồng loạt**. "
        "Nguyên văn viết rõ: *thấp mà không khom co, cao mà không gồng cứng, đậm mà không nặng nề, gầy mà không co ro*. Đó là thần thái tự trọng phù hợp với riêng từng tạng người.\n\n"
        "**Gợi ý tự quán sát thực tế:** Đứng thẳng tự nhiên, thả lỏng vai và giữ trang phục gọn gàng nâng hẳn phong thái giao tiếp bất kể chiều cao hay vóc dáng.",
    ),
    (
        "- **Nguyên đề:** `情態章第四` · **Nguồn:** https://zh.wikisource.org/wiki/%E5%86%B0%E9%91%91",
        f"{MARKER} Thiên này đưa ra cặp khái niệm giá trị nhất cho thực chứng hiện đại: **Hằng thái** (nếp ứng xử bền vững lâu dài) đối lập **Thời thái** (phản ứng nhất thời do mệt mỏi hoặc hoàn cảnh). "
        "Cổ nhân phân 4 kiểu khí chất tự nhiên — *nhược* (mềm mỏng nhưng không nịnh bợ), *cuồng* (phóng khoáng nhưng không ồn ào), *sơ lãn* (ung dung nhưng chân thành), *chu toàn* (khéo léo nhưng thẳng thắn) — **kiểu nào giữ được sự chân thật đều đáng quý**. Ngược lại, những dấu hiệu nhất thời như phân tâm khi nói chuyện hay a dua theo đám đông không dùng để định đoạt cả đời người.",
    ),
    (
        "- **Nguyên đề:** `鬚眉章第五` · **Nguồn:** https://zh.wikisource.org/wiki/%E5%86%B0%E9%91%91",
        f"{MARKER} Ngay đầu thiên *Tu Mi*, chính tác giả tự đặt **ngoại lệ lịch sử** để bẻ gãy tư duy máy móc: *mặt tía không lông mày vẫn quý, má vuông ít râu vẫn vinh* (dẫn chuyện Quách Tử Nghi và Hoắc Khứ Bệnh). "
        "Nguyên tắc cốt lõi là xem nét **hài hòa toàn cục** thay vì bới móc một đặc điểm tóc, râu hay lông mày đơn lẻ.",
    ),
    (
        "- **Nguyên đề:** `聲音章第六` · **Nguồn:** https://zh.wikisource.org/wiki/%E5%86%B0%E9%91%91",
        f"{MARKER} Một trong những thiên đặc sắc nhất về **thanh tướng**: tác giả tách bạch **Thanh** (*lực mở ra ở chỗ phát âm*) và **Âm** (*độ lắng thu lại ở dư âm khi dừng câu*). "
        "Bốn trạng thái cảm xúc qua giọng nói được ví von rất giàu hình ảnh: *mừng như trúc gặp gió, giận như sấm ngầm, buồn như đá chạm băng mỏng, vui như tuyết múa*. Giọng nói sáng gọn, có dư âm điềm đạm — không gào gắt, không vội vàng cắt lời — tạo cảm giác tin cậy tự nhiên.\n\n"
        "**Gợi ý tự quán sát thực tế:** Khi trình bày việc quan trọng, chủ ý ngắt nghỉ ở cuối mỗi câu để nghe lại độ lắng và nhịp thở của chính mình.",
    ),
    (
        "- **Nguyên đề:** `氣色章第七` · **Nguồn:** https://zh.wikisource.org/wiki/%E5%86%B0%E9%91%91",
        f"{MARKER} *Khí Sắc* khẳng định **sắc diện biến đổi liên tục theo 4 nhịp thời gian**: cả đời (*thiếu nhạt, trưởng sáng, tráng đậm, lão giản*), một năm (*xuân xanh, hạ hồng, thu vàng, đông trắng* — bản Băng Giám), một tháng (*đầu tháng sáng rõ, sau rằm lắng lại*), và **một ngày** (*sáng thanh, trưa đầy, chiều dịu, tối tĩnh*). "
        "Chính vì biến đổi từng giờ nên không bao giờ được lấy một bức ảnh duy nhất để kết luận vận hạn hay sức khỏe.",
    ),
    (
        "- **Nguồn:** https://zh.wikisource.org/wiki/%E5%BF%83%E7%9B%B8%E7%AF%87",
        f"{MARKER} Mở đầu bằng hai câu bất hủ: **“Tâm giả mạo chi căn, thẩm tâm nhi thiện ác tự kiến; Hành giả tâm chi phát, quan hành nhi họa phúc khả tri”** (*Tâm là gốc của diện mạo; hành vi là biểu hiện của tâm*). "
        "Toàn bài gồm các cặp đối xứng ngắn gọn xoay quanh đạo làm người: công bằng và dối trá, giữ lời và lật lọng, khiêm nhường và tự mãn, biết tự phản tỉnh (*tự phản*) và đổ lỗi cho người khác. Câu chốt đầy tinh thần tự chủ: **“Biết điều thiện thì giữ vững; biết điều chưa tốt mà sửa đi thì họa chuyển thành phúc.”**\n\n"
        "**Lưu ý đọc phản biện cổ văn:** Đoạn gần cuối (*“Nhược luận phụ nhân, tiên tu tĩnh mặc...”*) phản ánh định kiến giới thời Bắc Tống – Minh – Thanh (đặt phụ nữ dưới khuôn mẫu im lặng, cấm tài năng, gắn chuyện gia đạo vào số phận). Những dòng này được giữ nguyên chỉ để kiểm chứng văn bản học và **bị bác bỏ hoàn toàn** dưới đạo đức bình đẳng hiện đại. Các câu gắn *đoản thọ / bạo bệnh* cũng chỉ là lời khuyên dưỡng sinh – tu tâm xưa, không phải chẩn đoán y khoa.",
    ),
    (
        "- **Nguồn:** https://zh.wikisource.org/wiki/%E8%8D%80%E5%AD%90/%E9%9D%9E%E7%9B%B8%E7%AF%87",
        f"{MARKER} Hơn 2.200 năm trước, Tuân Tử đã viết bài phản biện logic sắc bén nhất chống lại thuật xem tướng định mệnh bằng mệnh đề kinh điển: **“Tướng hình bất như luận tâm, luận tâm bất như trạch thuật; hình bất thắng tâm, tâm bất thắng thuật”** (*Xem dáng không bằng xét lòng; xét lòng không bằng chọn phương pháp rèn luyện đúng*). "
        "Ông liệt kê hàng loạt danh nhân cổ có ngoại hình hoàn toàn trái ngược nhau (Nghiêu cao, Thuấn thấp; Chu Công thấp, Khổng Tử cao; Tôn Thúc Ngao hói và chân trái dài hơn; Công Tôn Lữ mặt dài quá cỡ) nhưng đều lập công lớn nhờ trí tuệ và lễ nghĩa — ngược lại Kiệt, Trụ khôi ngô vạm vỡ mà mất nước. "
        "Phần sau bàn sâu về **nghệ thuật ngôn từ và tự rèn mình**: tự đo mình bằng thước thẳng (*dĩ thằng*), đối đãi mềm mỏng rộng lượng với người khác (*dụng duệ / diết*).",
    ),
    (
        "### Quyển Thượng (Trích toàn phần mở đầu)",
        f"{MARKER} Bài phú đời Kim của Trương Hành Giản mở đầu bằng cặp câu tổng quát: **“Hối lận sinh ư động tác chi thủy, thành bại tại ư quyết đoán chi trung”** (*Tiếc nuối bắt đầu từ hành động vội; thành bại nằm ở bản lĩnh quyết đoán*). "
        "Sau đó tác giả lần lượt đi qua khung đầu, trán, lông mày và ánh mắt (*“tính đoan chính giả bình thị vô pha”* — người ngay thẳng ánh nhìn bình tĩnh, không liếc dáo dác).\n\n"
        "**Lưu ý đọc phản biện cổ văn:** Cách viết phú dùng đối ngẫu hoa mỹ (ví dụ *“một quan thành mười năm quý hiển”*, *“lệch trái hại cha, lệch phải hại mẹ”*) là phong cách văn học cường điệu cổ điển, không phải quy luật khoa học.",
    ),
    (
        "### Quyển Hạ (Thanh âm, bàn tay & tổng thể hành vi)",
        f"{MARKER} Quyển Hạ mở rộng từ tai, mũi, nhân trung, miệng, răng, lưỡi, cổ, lưng, bàn tay, bụng, bước chân cho tới **khí – thần – thanh âm** ở đoạn kết rất đáng giá: "
        "**“Đoản tiểu tinh hãn giả, hình bất túc nhi thần hữu dư; trường đại sàn nhược giả, hình hữu dư nhi thần bất túc”** (*Người nhỏ nhắn nhưng lanh lợi là hình tuy nhỏ mà thần dư dả; người cao lớn mà yếu ớt là hình thừa mà thần thiếu*). "
        "Và ví von âm thanh: *tiếng vang sáng như khánh đá, rộng rãi như gọi giữa thung lũng* — trở về đúng nguyên tắc **Khí – Thần – Tâm đứng trên Hình**.\n\n"
        "**Lưu ý đọc phản biện cổ văn:** Mở đầu Quyển Hạ chứa định kiến giới nặng nề (*“duy nữ phú chất... phu tất tang”*) và nhiều câu gán bệnh tật/đói nghèo/chết dữ vào nốt ruồi hay dáng răng. Độc giả chỉ xem như tư liệu văn bản học lịch sử, tuyệt đối không áp dụng trong đời sống hay y tế.",
    ),
]

PART4_DICT = """
### Từ điển 4 cột
| Thuật ngữ gốc | Bình giải cổ | Hán Việt / Thuật ngữ | Giải nghĩa hiện đại |
|---|---|---|---|
| 形不足而神有餘 | 體小而精神足 | Hình bất túc, thần hữu dư | Năng lượng và độ tỉnh táo quan trọng hơn vóc dáng to nhỏ. |
| 度己以繩 | 嚴於律己 | Dĩ thằng (tự kiểm) | Tự giữ kỷ luật với bản thân nhưng rộng lượng khi tiếp người. |
| 動靜清濁 | 動靜觀人本色 | Động tĩnh thanh trọc | So sánh thái độ khi yên ổn và khi gặp tình huống gấp. |
| 脫略 / 針線 | 處事寬細之度 | Thoát lược / Châm tuyến | Sự hài hòa giữa tầm nhìn bao quát và độ chỉn chu chi tiết. |

**Gợi ý tự quán sát thực tế:** Kết hợp cả 4 tác phẩm cổ điển này thành một nguyên tắc sống duy nhất: **luyện hơi thở – giọng nói – ánh mắt bình tĩnh mỗi ngày (Thần & Khí) và giữ lời hứa – tính công bằng (Tâm & Hành)**, thay vì bận lòng về những nét mặt bẩm sinh không thể thay đổi.
"""


def enrich() -> bool:
    raw = BOOK1_MD.read_text(encoding="utf-8")
    if MARKER in raw:
        print("SKIP: Book #1 already enriched.")
        return False

    updated = raw
    for anchor, block in INSERT_AFTER:
        if anchor not in updated:
            raise ValueError(f"Không tìm thấy mốc: {anchor[:60]}")
        updated = updated.replace(anchor, f"{anchor}\n\n{block}", 1)

    updated = updated.rstrip() + "\n" + PART4_DICT
    BOOK1_MD.write_text(updated.rstrip() + "\n", encoding="utf-8")
    print(f"OK enriched {BOOK1_MD.name}: {len(raw)} -> {len(updated)} chars")
    return True


def rebuild_pdf() -> None:
    lab = str(Path(__file__).resolve().parent)
    if lab not in sys.path:
        sys.path.insert(0, lab)
    import build_4_editions_0051 as b4
    import fitz

    md = BOOK1_MD.read_text(encoding="utf-8")
    man = json.loads(BOOK1_MAN.read_text(encoding="utf-8"))
    plates = [
        ("thap-hinh-khi-than-tam.svg", "Tháp 4 bậc Hình < Khí < Thần < Tâm"),
        ("tam-dinh-ngu-quan.svg", "Sơ đồ Tam Đình & Ngũ Quan"),
    ]
    subtitle = "Song ngữ nguyên văn Hán–Việt · Dẫn đọc đủ 4 cổ bản & phản biện đạo đức"

    for bad in b4.FORBIDDEN_TERMS:
        assert bad not in md, f"Book #1 content.md chứa chuỗi cấm {bad!r}"
    for svg_fn, _ in plates:
        svg_raw = (b4.SVG_DIR / svg_fn).read_text(encoding="utf-8")
        for bad in b4.FORBIDDEN_TERMS:
            assert bad not in svg_raw, f"{svg_fn} chứa chuỗi cấm {bad!r}"

    pages, nbytes = b4._render_book_pdf(man["title_vi"], subtitle, man["author"], md, plates, BOOK1_PDF)
    with fitz.open(BOOK1_PDF) as doc:
        pdf_txt = "\n".join(pg.get_text("text") for pg in doc)
    for bad in b4.FORBIDDEN_TERMS:
        assert bad not in pdf_txt, f"{BOOK1_PDF.name} vẫn chứa {bad!r}"
    assert not re.findall(r"\b(\d+)\.\s+\1\.\s", pdf_txt), "Phát hiện danh sách đánh số kép!"

    man["chars"] = len(md)
    man["total_pages"] = pages
    man["pdf_bytes"] = nbytes
    BOOK1_MAN.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK pdf={BOOK1_PDF.name} ({pages} pages, {nbytes}B) | fitz_jargon=0 | double_num=[]")


if __name__ == "__main__":
    enrich()
    rebuild_pdf()

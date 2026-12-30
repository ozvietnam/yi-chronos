#!/usr/bin/env python3
"""Bổ sung phần Dẫn đọc & Dịch ý tiếng Việt, Lưu ý đọc phản biện cổ văn,
Từ điển 4 cột và Gợi ý tự quán sát thực tế cho trọn bộ 16 thiên Thiết Quan Đao
và 4 mục Hứa Phụ Tướng Pháp trong ấn phẩm #3:
`data/restored_books/nhan-tuong-than-tuong-thiet-quan-dao-hua-phu/content.md`.

Nguyên tắc:
- Giữ nguyên 100% nguyên văn cổ bản chữ Hán đã lọc đạo đức từ Chinese Wikisource.
- Chạy lặp không nhân đôi (idempotent).
- Sạch 100% mã máy và giữ nghiêm thứ bậc `Hình < Khí < Thần < Tâm`.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOOK3_MD = ROOT / "data" / "restored_books" / "nhan-tuong-than-tuong-thiet-quan-dao-hua-phu" / "content.md"
BOOK3_MAN = ROOT / "data" / "restored_books" / "nhan-tuong-than-tuong-thiet-quan-dao-hua-phu" / "manifest.json"
BOOK3_PDF = ROOT / "data" / "published" / "nhan-tuong-thiet-quan-dao-hua-phu-v1.0.pdf"

MARKER = "**Dẫn đọc & Dịch ý tiếng Việt:**"

GUIDES: dict[str, str] = {
    "### 1. Nguyên tựa (Hệ phái Hi Di Trần Đoàn)": (
        f"{MARKER} Lời tựa mở ra bằng câu khẳng định tinh thần tự chủ **“Nhân định thắng thiên”** (*con người rèn luyện có thể vượt qua giới hạn ban đầu*). "
        "Tác giả kể lại cơ duyên lưu truyền sách gắn với truyền thống Trần Đoàn (*Hi Di Tiên Sinh*) và nhắc người học giữ tâm khiêm tốn, không biến tri thức quan sát thành trò khoe khoang."
    ),
    "### 2. Biện tướng diện khắc ngộ (Tránh đoán sai do nhìn bề mặt)": (
        f"{MARKER} Thiên này định vị chính xác tên gọi các vùng giải phẫu trên trán và quanh mắt (*Sơn Lâm, Biên Thành, Tinh Xá, Quang Điện, Thái Hà, Ấn Đường, Thiên Đình*). "
        "Mục đích chính là chống nhầm lẫn vị trí khi đọc sách cổ — ví dụ không hiểu sai câu bóng gió kiểu *lấy mây che mặt trời* thành nét cố định."
    ),
    "### 3. Tương khí bí quyết (Khí thuộc thực, Sắc thuộc hư)": (
        f"{MARKER} Đây là một trong những thiên sắc sảo nhất của *Thiết Quan Đao*: **“Sắc thuộc hư, khí thuộc thực”**. "
        "Sắc da chỉ là biểu hiện thoáng qua trên bề mặt (rất dễ đổi vì ánh đèn, thời tiết, giấc ngủ); **Khí** mới là sinh lực bền vững từ bên trong. "
        "Thiên cũng chia Tam Tài (*Thiên – Nhân – Địa*) tương ứng Thượng – Trung – Hạ đình để nhấn mạnh sự cân đối tổng thể."
    ),
    "### 4. Biện ngũ quan chi khí (Tổng hòa ngũ quan)": (
        f"{MARKER} Mô tả cách nhận biết *sức sống* trên tai, đầu, mặt, trán, mũi, miệng, gò má và vóc dáng toàn thân. "
        "Câu đáng nhớ nhất: **“Hữu thần nhi bất hung, tàng thần nhi bất muội”** (*ánh mắt có lực mà không dữ dằn; lắng sâu mà không u mê*)."
    ),
    "### 5. Tương thần bí quyết (Đọc Thần qua toàn thân)": (
        f"{MARKER} Bác bỏ lối nhìn chằm chằm mỗi đôi mắt: tác giả khẳng định **Thần hiện ra trong toàn bộ nếp sinh hoạt** — ngồi, đứng, đi lại, ăn uống, lắng nghe, hơi thở và cách nói chuyện. "
        "Ngồi sụm, vội vàng, liếc lén hay nghe không tập trung là dấu hiệu thần tán; ngược lại, điềm tĩnh, ngay ngắn và chú tâm là thần vững.\n\n"
        "**Gợi ý tự quán sát thực tế:** Mỗi khi làm việc trên máy tính hoặc họp dài, thử chỉnh lại lưng thẳng và hơi thở đều trong 30 giây — bạn sẽ thấy sự tập trung thay đổi ngay tức khắc."
    ),
    "### 6. Tương đầu (Bối cảnh cấu trúc khung đầu)": (
        f"{MARKER} Tài liệu cổ mô tả các tiêu chuẩn hài hòa khung đầu (*đầy đặn, cân đối, ngay ngắn*). "
        "Độc giả hiện đại đọc đoạn này thuần túy như lịch sử thẩm mỹ cổ truyền; tuyệt đối không gán chuyện *phong thủy, con cả/con thứ* hay *sang hèn* vào cấu trúc sọ bẩm sinh."
    ),
    "### 7. Tương mi (Lông mày & biểu cảm)": (
        f"{MARKER} Nêu quan niệm xưa về độ cân đối giữa lông mày và đôi mắt. "
        "**Lưu ý đọc phản biện cổ văn:** Các câu gán số lượng anh em, chuyện hôn nhân hay tai họa lao ngục vào một sợi mày hay nốt ruồi là mê tín truyền miệng cũ, hoàn toàn không có cơ sở thực chứng."
    ),
    "### 8. Tương nhãn (Ánh mắt & sự tập trung)": (
        f"{MARKER} Nhắc lại quy luật trọng tâm: mắt sáng, đen trắng rõ ràng và giữ nhịp bình tĩnh (*thanh lãng*) thể hiện tinh thần minh mẫn. "
        "**Lưu ý đọc phản biện cổ văn:** Những câu gắn *mắt hơi vàng / tia máu* với tính hung bạo hay chết dữ bị bác bỏ — trong hiện đại, mắt đỏ hoặc vàng là dấu hiệu cần nghỉ ngơi hoặc khám nhãn khoa/gan mật, không phải nhãn tính cách."
    ),
    "### 9. Tương tỵ (Sống mũi & phối hợp trung đình)": (
        f"{MARKER} Cổ thư nhấn mạnh **không xem mũi đơn lẻ** mà luôn xét tương phối với hai gò má và toàn khu vực trung đình. "
        "**Lưu ý đọc phản biện cổ văn:** Đoạn cuối chứa nhiều câu định mệnh nặng nề về bệnh trĩ, tai nạn sông nước, thậm chí ấn định *chết trong mười ngày* (*tuần nội tử*). Những câu này chỉ được giữ nguyên làm tư liệu lịch sử và **bị phủ nhận hoàn toàn** bởi y khoa hiện đại; thêm nữa, ảnh selfie cận 30 cm luôn làm mũi bị méo rộng giả (~29–30%)."
    ),
    "### 10. Tương khẩu (Khẩu hình & ngôn từ)": (
        f"{MARKER} Sau phần mô tả khẩu hình hài hòa cổ điển, thông điệp ứng dụng bền vững nhất vẫn là **cách dùng lời nói**: thẳng thắn, biết chừng mực và giữ chữ tín. "
        "**Lưu ý đọc phản biện cổ văn:** Môi khô sẫm hoặc nứt nẻ thường liên quan tới thiếu nước, thời tiết lạnh hay ánh sáng, tuyệt đối không phải dấu hiệu nghèo đói."
    ),
    "### 11. Tương cốt (Độ vững chãi tư thế)": (
        f"{MARKER} Giới thiệu hệ tên gọi cổ truyền của khung xương đầu – mặt (*Thiên Tê, Phục Tê, Nhật Nguyệt giác, Ngọc Chẩm...*). "
        "Nguyên tắc hay nhất nằm ở cuối thiên: mọi nét cứng đều cần sự mềm mại hài hòa bao bọc (*cốt nghi nhục bao*), tránh thái cực cứng nhắc."
    ),
    "### 12. Tương chưởng (Bác bỏ định kiến cố định)": (
        f"{MARKER} Điểm sáng phản biện ngay bên trong *Thiết Quan Đao*: **“Người gầy hôm nay chưa chắc mai không đậm; người sạm hôm nay chưa chắc mai không sáng — lấy điều tạm bợ đó mà đoán người thì sao không sai!”** "
        "Cổ văn nhắc thẳng rằng hình dáng bên ngoài luôn biến đổi theo tuổi tác và nếp sống."
    ),
    "### 13. Tương hành động (Dáng đi & phong thái)": (
        f"{MARKER} Đọc dáng đi qua chữ **“Trọng”** (*vững chãi, bước đều, thân không nghiêng lắc*) đối lập với vẻ **“Khinh, Phù, Mang, Cấp”** (*hấp tấp, chao đảo, thiếu điểm tựa*). "
        "Đây là kỹ năng ngôn ngữ cơ thể có thể luyện tập được mỗi ngày để tạo phong thái điềm đạm."
    ),
    "### 14. Tương ngôn ngữ (Nhịp nói & chữ tín)": (
        f"{MARKER} Chốt ngắn gọn mà sâu: **“Lời nói quan hệ tới vinh nhục; nói nhẹ thì dễ vạ, nói cẩn trọng thì ít oán.”** "
        "Đặt tiêu chí mạch lạc, có gốc rễ và thống nhất lời nói – việc làm (*chống khẩu thị tâm phi*) lên cao hơn hình dáng răng hay môi."
    ),
    "### 15. Tương sắc (Loại trừ nhiễu ánh sáng & bệnh lý)": (
        f"{MARKER} Ghi nhận sắc diện thay đổi từng ngày (*nhất nhật nhất biến*), khuyên phải theo dõi dài ngày chứ không vội kết luận từ một khoảnh khắc. "
        "**Lưu ý đọc phản biện cổ văn:** Các lời gán màu da xanh/đỏ/đen cho cháy nhà, kiện tụng hay *chủ tử* là mê tín xưa; khi da đổi màu bất thường dài ngày, hãy gặp bác sĩ chuyên khoa."
    ),
    "### 16. Sát tướng thiên (Tổng kết quan sát toàn cục)": (
        f"{MARKER} Tổng hợp lại các trích dẫn lịch sử (*Tả Truyện*, *Hán Thư*) và nhấn mạnh ba trục kinh điển: **nhịp thở êm dài**, **dáng đi đứng đĩnh đạc** (*dung chỉ*), và **sự hài hòa Ngũ Nhạc – Tứ Độc**. "
        "Bản đọc hiện đại dùng thiên này để nhắc: *quyết đoán sáng suốt quyết định thành bại* chứ không phải đường nét tĩnh."
    ),
    "### Tựa Hứa Phụ Tướng Pháp (Hoàng Tỉnh Tăng chép)": (
        f"{MARKER} Học giả đời Minh Hoàng Tỉnh Tăng thẳng thắn ghi chú rằng các câu khẩu quyết gán cho Hứa Phụ (đời Hán) **đã được người đời sau thêm thắt nhiều** (*tuy đa hậu thế tăng sắc*), nên khi đọc phải biết gạn lọc tinh thần cổ phác."
    ),
    "### Thiên 1 · Tương Mục": (
        f"{MARKER} Những câu thơ ngắn dễ nhớ đề cao đôi mắt **thanh tú, đen trắng phân minh**. "
        "**Lưu ý đọc phản biện cổ văn:** Các câu *“nữ mục tứ bạch”*, *“mắt đỏ lo sinh nở”* hay *“pháp tử”* là thành kiến phong kiến và mê tín cũ — giữ nguyên để đối chiếu văn bản học, tuyệt đối không áp dụng."
    ),
    "### Thiên 2 · Tương Tỵ": (
        f"{MARKER} Mô tả vẻ cân đối của sống mũi trong văn vần cổ (*ngay thẳng, sáng sủa*). "
        "**Lưu ý đọc phản biện cổ văn:** Các câu gắn dáng mũi với *tai nạn xe ngựa*, *nuôi con người khác* hay *đói khát* là ẩn dụ phóng đại thời cổ, không mang giá trị khoa học."
    ),
    "### Thiên 3 · Tương Nhân Trung": (
        f"{MARKER} Văn vần mô tả vùng nhân trung hài hòa. "
        "**Lưu ý đọc phản biện cổ văn:** Toàn bộ các dự đoán về *con cái, vô sinh hay tuổi thọ* dựa vào độ sâu nhân trung **không có bất kỳ bằng chứng y khoa nào** và được bác bỏ dứt khoát."
    ),
}

FOOTER_DICT = """
### Từ điển 4 cột
| Thuật ngữ gốc | Bình giải cổ | Hán Việt / Thuật ngữ | Giải nghĩa hiện đại |
|---|---|---|---|
| 色屬虛，氣屬實 | 膚色易變，氣為根 | Sắc hư, khí thực | Sắc bề mặt đổi nhanh theo đèn/ngủ; sinh lực bên trong mới bền. |
| 藏神不昧 | 眼神沉靜清醒 | Tàng thần bất muội | Ánh mắt điềm đạm, tập trung sâu nhưng không gườm gắt hay đờ đẫn. |
| 骨宜肉包 | 剛中帶柔 | Cốt nghi nhục bao | Sự cứng cáp luôn cần độ mềm mại hài hòa bao bọc. |
| 容止 / 喘息 | 儀態與呼吸 | Dung chỉ / Suyễn tức | Phong thái cư xử và nhịp thở êm đều trong giao tiếp. |

**Gợi ý tự quán sát thực tế:** Nếu chỉ chọn giữ lại **ba bài học thực chứng** từ toàn bộ *Thiết Quan Đao* và *Hứa Phụ*, đó là: (1) *Sắc bề mặt đổi nhanh, đừng vội tin một khung ảnh*, (2) *Luyện dáng đứng vững và hơi thở đều*, (3) *Giữ lời nói cẩn trọng đi đôi với hành động*.
"""


def enrich() -> bool:
    raw = BOOK3_MD.read_text(encoding="utf-8")
    if MARKER in raw:
        print("SKIP: Book #3 already enriched.")
        return False

    updated = raw
    for heading, guide in GUIDES.items():
        if heading not in updated:
            raise ValueError(f"Thiếu đề mục: {heading}")
        updated = updated.replace(heading, f"{heading}\n\n{guide}\n", 1)

    updated = updated.rstrip() + "\n" + FOOTER_DICT
    BOOK3_MD.write_text(updated.rstrip() + "\n", encoding="utf-8")
    print(f"OK enriched {BOOK3_MD.name}: {len(raw)} -> {len(updated)} chars")
    return True


def rebuild_pdf() -> None:
    lab = str(Path(__file__).resolve().parent)
    if lab not in sys.path:
        sys.path.insert(0, lab)
    import build_4_editions_0051 as b4
    import fitz

    md = BOOK3_MD.read_text(encoding="utf-8")
    man = json.loads(BOOK3_MAN.read_text(encoding="utf-8"))
    plates = [
        ("tam-dinh-ngu-quan.svg", "Sơ đồ Tam Đình & Ngũ Quan"),
        ("long-ban-tay-cheiro.svg", "Sơ đồ bàn tay & 3 đường chỉ chính"),
    ]
    subtitle = "Tuyển tập đạo đức 16 thiên Thiết Quan Đao & Hứa Phụ · Dẫn đọc & phản biện tiếng Việt"

    for bad in b4.FORBIDDEN_TERMS:
        assert bad not in md, f"Book #3 content.md chứa chuỗi cấm {bad!r}"
    for svg_fn, _ in plates:
        svg_raw = (b4.SVG_DIR / svg_fn).read_text(encoding="utf-8")
        for bad in b4.FORBIDDEN_TERMS:
            assert bad not in svg_raw, f"{svg_fn} chứa chuỗi cấm {bad!r}"

    pages, nbytes = b4._render_book_pdf(man["title_vi"], subtitle, man["author"], md, plates, BOOK3_PDF)
    with fitz.open(BOOK3_PDF) as doc:
        pdf_txt = "\n".join(pg.get_text("text") for pg in doc)
    for bad in b4.FORBIDDEN_TERMS:
        assert bad not in pdf_txt, f"{BOOK3_PDF.name} vẫn chứa {bad!r}"
    assert not re.findall(r"\b(\d+)\.\s+\1\.\s", pdf_txt), "Phát hiện danh sách đánh số kép!"

    man["chars"] = len(md)
    man["total_pages"] = pages
    man["pdf_bytes"] = nbytes
    BOOK3_MAN.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK pdf={BOOK3_PDF.name} ({pages} pages, {nbytes}B) | fitz_jargon=0 | double_num=[]")


if __name__ == "__main__":
    enrich()
    rebuild_pdf()

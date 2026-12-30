#!/usr/bin/env python3
"""Biên soạn ấn bản độc giả sạch `Tử Vi Thực Chứng — Tổng Tập 8 Chuyên Khảo (v1.0)` (6/6 PDF).

100% nghiên cứu thực chứng tự chủ của YI-Chronos (`PUBLIC-DOMAIN`), biên tập riêng cho độc giả —
không chạy thay thế biểu thức chính quy mù trên báo cáo kỹ thuật nội bộ, không chứa đường dẫn mã,
nhánh git, mã băm, tên nội bộ hay sách đang khóa bản quyền.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data/restored_books/tu-vi-thuc-chung-tong-hop"

CONTENT_MD = """# Tử Vi Thực Chứng — Tổng Tập 8 Chuyên Khảo (v1.0)

> **Ghi chú nhận thức và bản quyền:** Ấn phẩm này thuộc phạm vi công cộng (biên soạn tự chủ của YI-Chronos, không chứa dữ liệu cá nhân hay nội dung sách có bản quyền). Toàn bộ con số đều bắt nguồn từ các phép đo tái lập được trên không gian 518.400 lá số hợp lệ, dữ liệu thiên văn và các cổ thư phạm vi công cộng. Mọi cổ thư được trình bày với thái độ tôn trọng như di sản văn hóa và kinh nghiệm cổ nhân mang tính xác suất tham khảo — không phải phán định số phận tuyệt đối.

## Chương 1. Đại số phép an Tử Vi và bẫy xác suất trong 518.400 lá số

Trên lưới thời gian chuẩn gồm 12 tháng âm lịch, 30 ngày, 12 giờ, 60 năm Hoa Giáp và 2 giới tính, không gian lá số Tử Vi hợp lệ gồm đúng **518.400 lá số**. Khi quét toàn bộ không gian này bằng công thức đóng cho vị trí sao Tử Vi theo ngày sinh và Ngũ Hành Cục, kết quả cho thấy **144 khuôn lá số không hề phân bố đều nhau**.

Mức độ chênh lệch giữa cung dày nhất và cung thưa nhất lên tới **2,43 lần**. Nguyên nhân thuần túy nằm ở phép chia lấy dư khi phân bố 150 cặp (ngày, Cục) vào 12 cung địa chi. Hệ quả trực tiếp là khi đối chiếu **134 cách cục** cổ điển với giả định đồng đều 1/12:

- Có **34/134 cách cục** hoàn toàn bất biến trước độ lệch của sao Tử Vi (ví dụ *Lộc Tồn giữ Điền, Tài* chiếm đều 16,67%, tương ứng 86.400 lá số).
- Có **49/134 cách cục** lệch trên 5%, **33/134** lệch trên 10% và **21/134** lệch từ 20% trở lên thuần túy do phép chia Cục.
- Trung bình mỗi lá số đồng thời kích hoạt **2,9522 cách cục trọn vẹn**; chỉ 6,51% không dính cách nào, và có lá mang cùng lúc tới 15 cách cục.

| Nhóm cách cục | Cách cục tiêu biểu | Tỷ lệ thật (518.400 lá) | Giả định đều (1/12) | Hệ số lệch |
|---|---|---:|---:|---:|
| Bị thổi phồng mạnh | Cự Môn Thìn, Tuất, năm Tân | 0,0926% (480) | 0,0579% | 1,600× |
| Bị thổi phồng | Phong lưu thái trượng | 0,1898% (984) | 0,1273% | 1,491× |
| Bị thổi phồng | Khôi tinh lâm Mệnh | 0,2407% (1.248) | 0,1736% | 1,387× |
| Bị thổi phồng | Cơ Cự cư Mão | 0,9444% (4.896) | 0,6944% | 1,360× |
| Bị nén hiếm giả | Thiên Cơ, Thiên Lương ở Dậu | 0,8889% (4.608) | 1,3889% | 0,640× |
| Bị nén hiếm giả | Chúng thủy triều đông | 0,3148% (1.632) | 0,4630% | 0,680× |
| Bị nén hiếm giả | Mã đầu đới tiễn | 0,1944% (1.008) | 0,2778% | 0,700× |
| Hiếm thật do điều kiện chặt | Văn Xương, Tham Lang Tỵ Hợi (nữ + sát) | 0,0243% (126) | 0,0232% | 1,050× |
| Hiếm do bị phá hủy 98,7% | Liêm Trinh hãm tại Tỵ, Hợi | 0,0324% (168) | 0,0289% | 1,120× |
| Đại trà nhất | Lộc Tồn giữ Điền, Tài | 16,6667% (86.400) | 16,6667% | 1,000× |

Ngoài ra, 5/134 cách cục bị điều kiện phá hủy hơn 55% số lá đủ hình (*Liêm Trinh hãm* 98,7%, *Tham Hỏa chiếu Mệnh* 82,5%, *Nhật Nguyệt phản bối* 77,5%, *Nữ mệnh có Lộc Tồn* 60,0%, *Nhật Nguyệt giáp Mệnh* 55,9%). Hiểu đúng tỷ lệ nền giúp độc giả tránh khen nhầm một cách cục là "hiếm có khó gặp" chỉ vì ấn tượng chủ quan.

## Chương 2. Độ sáng tinh tú qua ba bộ sách cổ và cấu trúc ẩn

Độ sáng (Miếu, Vượng, Đắc, Lợi, Bình, Hãm) thường được xem là chuẩn mực cứng để đánh giá mạnh yếu của một ngôi sao. Tuy nhiên, khi đối chiếu nguyên văn ba bộ bảng độ sáng phổ biến — *Tử Vi Đẩu Số Toàn Thư* (bản chữ Hán), *Tử Vi Đẩu Số Tân Biên* và *Trung Châu Tử Vi Đẩu Số* — sự sai khác do chép sách và truyền bản hiện ra rất rõ:

| Cặp sách đối chiếu | Số ô chung | Số ô khớp hoàn toàn | Tỷ lệ khớp | Số ô đảo cực |
|---|---:|---:|---:|---:|
| *Toàn Thư Hán* ↔ *Tân Biên* | 161 | 54 | 33,54% | 14 (8,70%) |
| *Toàn Thư Hán* ↔ *Trung Châu* | 161 | 102 | 63,35% | 3 (1,86%) |
| *Tân Biên* ↔ *Trung Châu* | 168 | 61 | 36,31% | 11 (6,55%) |

Khi chạy **20.000 phép hoán vị ngẫu nhiên** có hiệu chỉnh đa giả thuyết (mức ý nghĩa nghiêm ngặt α = 0,01 / 36 = 0,000278) để thử các giả thuyết nguồn gốc như ngũ hành sinh khắc, vòng Trường Sinh 12 bước, góc chiếu Mặt Trời hay phép đối xứng trục Dần–Thân và Tý–Ngọ, **không có một công thức duy nhất nào giải thích trọn vẹn toàn bộ bảng độ sáng** (mức độ giải thích của ngũ hành chỉ khoảng 2%–7%).

Dù vậy, phân tích ma trận độ sáng của 12 sao (trừ Thái Dương và Thái Âm) vẫn phát hiện một trục cấu trúc ẩn rất nhất quán xuyên cả ba sách (độ tương đồng hướng trục đạt **|cos| = 0,9082–0,9708**): nhóm bốn cung *Tứ Mộ* (Thìn, Tuất, Sửu, Mùi) thường nghiêng phía sáng/đắc, đối lập với nhóm *Tỵ, Hợi, Mão, Dậu*. Điều này cho thấy bảng độ sáng là **sản phẩm tích lũy truyền thống pha trộn lỗi sao chép**, không phải hằng số vật lý bất biến; khi xem lá số, người đọc luôn cần ghi rõ đang tra theo bảng độ sáng của bộ sách nào.

## Chương 3. Thiên văn, cảm giác nghe rất đúng và ba sai số đầu vào

Nhiều diễn giải hiện đại mượn thuật ngữ vật lý thiên văn để lý giải lá số. Để kiểm định khách quan, nghiên cứu đã đối chiếu **55.152 ngày thực tế (giai đoạn 1900–2050)** trên lịch thiên văn chính xác của cơ quan hàng không vũ trụ Hoa Kỳ với **10.000 phép hoán vị khối tháng âm**:

- **Toàn bộ 7/7 thiên thể chính** đều bị bác bỏ ảnh hưởng lên cấu trúc cách cục (hệ số giải thích ≤ 0,00022, p sau hiệu chỉnh = 1,00).
- Duy nhất góc pha Trăng–Trời có tương quan (0,0796), nhưng đây chỉ là hệ quả cơ học tự nhiên của việc dùng ngày mùng một đến ngày ba mươi âm lịch.

Vậy vì sao nhiều người đọc lá số vẫn thấy "nghe rất đúng"? Kết quả đo lường chỉ ra ba cơ chế tâm lý và thống kê cộng hưởng:

1. **Song hành cát và hung trong cùng một lá số:** Có tới **48,70% lá số** (54,63% nếu tính cả cách bị phá) đồng thời mang cả cách cục thuận lợi lẫn cách cục cảnh báo/hai mặt, khiến người nghe dễ chú ý phần trùng với trải nghiệm gần đây.
2. **Độ nhạy cực cao với sai số giờ sinh:** Khi chỉ lệch đúng 1 giờ sinh, **94,12% lá số** thay đổi chính tinh tại cung Mệnh và độ trùng lặp cách cục sụp xuống chỉ còn **2,33%** — nhưng lá số sai vẫn kích hoạt trung bình **2,962 cách cục trọn vẹn** nghe hoàn toàn thuyết phục.
3. **Ba sai số đầu vào phổ biến tại Việt Nam:**
   - Giờ pháp định so với giờ Mặt Trời thực địa gây lệch khung giờ đáng kể ở miền Nam (TP. Hồ Chí Minh giai đoạn 1943–1975 lệch **31,53%** trường hợp; Đà Nẵng lệch **29,65%**).
   - Khác biệt múi giờ UTC+7 (Việt Nam) và UTC+8 (Trung Quốc) làm lệch **3,632% số ngày âm lịch** (đổi khuôn lá số 3,049%, thậm chí lệch ngày mùng một Tết ở 8 năm trong chu kỳ đối chiếu).
   - Các dị bản chép sách và quy ước an sao Hỏa Tinh – Linh Tinh sai khác tới **83,33%–91,67%** giữa một số trường phái.

## Chương 4. Tứ Hóa đa phái và kiểm chứng các quy luật phổ quát

Đối chiếu trọn vẹn **5 bảng Tứ Hóa × 10 thiên can × 4 hóa = 200 ô** trong thư viện cổ thư cho thấy:

- **7 thiên can** hoàn toàn thống nhất qua mọi sách (*Giáp, Ất, Bính, Đinh, Kỷ, Quý* và sự vắng mặt hoàn toàn của *Thiên Tướng, Thất Sát* ở cả 4 hóa; *Tử Vi, Thiên Lương* không bao giờ Hóa Kỵ).
- **3 thiên can có bất đồng thật sự giữa các trường phái:** *Mậu, Canh, Nhâm*.

| Thiên can | Mặc định (Lục Bân Triệu) | Toàn Thư giản thể | Trung Châu (Vương Đình Chi) |
|---|---|---|---|
| Mậu | Khoa: Hữu Bật | Khoa: Hữu Bật | Khoa: **Thái Dương** |
| Canh | Khoa: Thái Âm · Kỵ: Thiên Đồng | Khoa: **Thiên Đồng** · Kỵ: **Thái Âm** | Khoa: **Thiên Phủ** · Kỵ: Thiên Đồng |
| Nhâm | Khoa: Tả Phù | Khoa: **Thiên Phủ** | Khoa: **Thiên Phủ** |

Nhờ kiểm tra toàn bộ 200 ô, một câu truyền miệng phổ biến là *"Phủ – Tướng – Sát không bao giờ hóa"* đã được hiệu đính: **Thiên Phủ có Hóa Khoa ở 3/5 bảng trường phái** (tại can Nhâm, và thêm can Canh ở phái *Trung Châu*).

Tương tự, giả thuyết thường được nhắc là *"tam hợp chính tinh tạo thành chuỗi ngũ hành tương sinh 100%"* đã được kiểm bằng phép liệt kê **chính xác 60.060 cặp bộ 3 sao rời nhau** rút từ 14 chính tinh (phân bố hành thứ nhất gồm: Thủy 5, Thổ 3, Hỏa 2, Kim 2, Mộc 2):

- *Tử – Vũ – Liêm* tạo chuỗi sinh `Hỏa → Thổ → Kim` (đúng khi đổi thứ tự, 0/1 theo thứ tự cố định).
- *Sát – Phá – Tham* có 2/4 cách chọn hành kép tạo chuỗi sinh (`Kim → Thủy → Mộc` hoặc `Thủy → Mộc → Hỏa`).
- *Cơ – Nguyệt – Đồng – Lương* (0/1), *Phủ – Tướng* (0/1, Thổ khắc Thủy) và *Cự – Nhật* theo hành đầu (0/1) **không tạo chuỗi sinh**.
- Xác suất ngẫu nhiên cả hai bộ 3 sao cùng tạo chuỗi sinh đạt **p = 0,064336** (hành thứ nhất) và **p = 0,101998** (cho phép hành kép) — đều lớn hơn ngưỡng 0,05. Vì vậy đây chỉ là **quan sát mô tả cục bộ**, không phải định luật phổ quát tuyệt đối.

## Chương 5. Tổ hợp sao trên cung, mâu thuẫn đa phái và kiểm định mù

Trong thực hành luận giải, cổ nhân thường đọc đồng thời cả tam phương tứ chính và hội chiếu. Khi đo định lượng trên toàn không gian lá số:

- **Hiệu ứng loãng sát tinh:** Nếu chỉ đếm đồng cung, 42,24% cung có ít nhất một trong lục sát tinh; nhưng nếu tính cả hội chiếu, tỷ lệ vọt lên **87,79%** (gấp hơn 2 lần). Bởi vậy câu "hội sát tinh thì xấu" gần như luôn có thể viện dẫn trên đa số cung.
- **Tự xung đột khi trộn ba sách:** Nếu ghép đồng thời nhận định từ *Toàn Thư*, *Trung Châu* và *Tân Biên* mà không tách riêng trường phái, **44,38% cung-lá (15.976/36.000)** xuất hiện câu khen và câu chê đối nghịch nhau ngay trong cùng một cung (cao nhất tại *Điền Trạch* 71,77%, *Phúc Đức* 67,67% và *Nô Bộc* 67,33%).
- **Hồ sơ từ vựng rõ ràng nhưng dự báo mù chưa vượt ngưỡng:** Ngôn ngữ mô tả 14 chính tinh có độ tách biệt cao (phân loại đúng **81,56%** so với mức ngẫu nhiên 7,14%). Tuy nhiên, khi đem các chỉ số cổ điển ra thử mù ngoài tập mẫu trên nhóm nhân vật lịch sử chuẩn vàng (gồm cả đối đầu liên phái trên cỡ mẫu 100 người), **không phép thử đơn lẻ nào vượt qua ngưỡng hiệu chỉnh thống kê nghiêm ngặt** (ví dụ đối đầu 6 chỉ tiêu trên 100 hồ sơ đạt 0/6; chỉ số văn – võ đạt diện tích dưới đường cong 0,5166, gần mức tung đồng xu 0,50).

Cũng cần giữ thái độ công tâm về lực thống kê: ở cỡ mẫu nhỏ (dưới 530 người), kết quả "chưa vượt ngưỡng" nghĩa là **chưa đủ bằng chứng khẳng định hiệu quả dự báo cao**, không phải chứng minh mọi kinh nghiệm cổ nhân đều vô giá trị.

## Chương 6. Tam Vòng, đối chiếu 101 dị bản Toàn Thư và Đạo Tạng 1445

Xét lưới cấu trúc **Tam Vòng (Thiên – Địa – Nhân)** trên toàn bộ 518.400 lá số:

- Ở cả 60/60 năm Hoa Giáp, *Lộc Tồn* luôn bị *Kình Dương* và *Đà La* giáp hai bên.
- Cung *Thân Cư* phân bố đều tuyệt đối qua 6 cung (*Mệnh, Phu Thê, Phúc Đức, Quan Lộc, Thiên Di, Tài Bạch*): mỗi cung **86.400/518.400 lá** (1/6).
- Năm bậc tuổi phân bố đều tuyệt đối **12 / 12 / 12 / 12 / 12**.
- Tồn tại **16 bất biến xác suất 0%** giữa giới tính, vị trí vòng Tràng Sinh tại Mệnh và Lộc Tồn (ví dụ nam giới không bao giờ có đồng thời Mệnh tọa Mộc Dục và Lộc Tồn ở tam phương tứ chính: 0/259.200 lá, trong khi nữ giới chiếm 8.640/259.200 lá = 3,33%).

Ở tầng văn bản học, khi rà **101 dị bản** trong *Tử Vi Đẩu Số Toàn Thư* (28 dòng Quyển 1 và 73 dòng Quyển 2), có tới **12 dòng (11,88%) đảo cực cát ↔ hung** và **47 dòng (46,53%) nhầm tên sao, can chi hoặc ngũ hành** — điển hình như *chư cát hợp chiếu* ↔ *chư hung hợp chiếu*, *kỳ phúc sảo khinh* ↔ *kỳ họa sảo khinh*, hay *Liêm Trinh thuộc Mộc* ↔ *Liêm Trinh thuộc Hỏa*.

Kiểm tra hợp lệ từ vựng trên toàn văn **Đạo Tạng Tử Vi Đẩu Số (năm 1445)** — cổ thư sớm hiện còn trong phạm vi công cộng — trên 94 dòng đánh giá được cho thấy: **10/10 cụm từ phân biệt** của bản đối chiếu hiệu đính đều xuất hiện trong *Đạo Tạng* (*Địa Kiếp, Thân Tý Thìn, Thiên Cơ, Hãm Địa, Thiên Phòng/Biên Phòng, Tam Phương Hội, Vị Miễn, Tất Hình Thương, Tương Xâm, Nhược Ngộ*), trong khi **0/10** cụm biến dạng lỗi quét chữ của bản in lại xuất hiện (p = 0,001953). *(Lưu ý phương pháp: đây là phép kiểm hợp lệ từ vựng toàn kho để bác lỗi chép chữ, không phải đối chiếu đồng vị trí từng câu.)*

## Chương 7. Lưu niên 12 tháng âm lịch và hợp tuổi đầu năm chống hiệu ứng Barnum

Hiệu ứng Barnum xảy ra khi các lời giải nghe chung chung đến mức áp cho ai cũng đúng. Trên **24 hồ sơ thử nghiệm (276 cặp so sánh)**, mô hình luận lưu niên 12 tháng có tách nguồn và xử lý tháng nhuận đạt độ trùng lặp từ vựng trung bình rất thấp:

| Năm âm lịch | Số hồ sơ | Số cặp | Độ trùng lặp trung bình | Thấp nhất | Cao nhất |
|---|---:|---:|---:|---:|---:|
| Đinh Mùi 2027 (không nhuận) | 24 | 276 | 5,86% | 0,00% | 90,24% |
| Ất Tỵ 2025 (nhuận tháng 6) | 24 | 276 | 6,21% | 0,00% | 85,71% |

Tỷ lệ nền toán học cho thấy mỗi cung chức đón Lưu Nguyệt đúng **1/12 = 8,33% mỗi tháng**, và bốn Tứ Hóa tháng rọi tối đa **4/12 = 33,33%** số cung. Riêng năm có tháng nhuận (như Ất Tỵ 2025 nhuận tháng 6), cổ pháp cho phép đối chiếu song song hai phương án gắn tháng 6 hoặc tháng 7 thay vì áp đặt một lựa chọn cứng.

Đối với **Hợp Tuổi Đầu Năm**, phép đo phải bảo đảm tính đối xứng tuyệt đối (0/3.600 cặp bị lệch khi đổi chỗ hai người):

- **144 cặp Địa Chi (12 × 12):** trung tính 72 (50,00%), tam hợp 24 (16,67%), đồng chi 12 (8,33%), lục hợp 12 (8,33%), lục xung 12 (8,33%), lục hại 12 (8,33%).
- **3.600 cặp Hoa Giáp (60 × 60):** cân bằng trung tính 1.950 (54,17%), tương trợ cao 1.160 (32,22%), cần giao tiếp khéo 490 (13,61%).

Bởi *Lục Xung* hay *Lục Hại* xuất hiện tự nhiên ở mức nền 8,33% mỗi loại, không nên dùng chúng để kiêng kỵ cứng nhắc hoặc phán đoán rạn nứt quan hệ đầu xuân.

## Chương 8. Nguyên tắc phản hồi ẩn danh và đọc đồng dạng có kiểm chứng

Để một hệ thống tri thức cổ học tiến bộ bền vững thay vì lặp lại định kiến cũ, mọi vòng đo phản hồi từ thực tế đời sống cần tuân thủ bốn rào chắn khoa học và pháp lý:

1. **Bảo vệ dữ liệu cá nhân tuyệt đối:** chỉ tổng hợp ba trường ẩn danh gồm kết quả, quy ước giờ Tý và số đếm; từ chối ngay mọi thông tin định danh cá nhân (họ tên, ngày sinh đầy đủ, thư điện tử, số điện thoại, địa chỉ mạng hay ghi chú riêng).
2. **Tách riêng các sự kiện còn đang theo dõi:** không gộp trường hợp chưa ngã ngũ vào mẫu số tỷ lệ chính xác.
3. **Khóa cỡ mẫu nhỏ:** khi số ca đã ngã ngũ dưới **30 trường hợp**, hệ thống trả trạng thái *chưa đủ mẫu* và không công bố phần trăm để tránh ngộ nhận.
4. **Kiểm định khoảng tin cậy Wilson 95% và kiểm định tuần tự hiệu chỉnh 6 miền:** mức ý nghĩa mỗi miền đặt ở α = 0,05 / 6 = 0,008333, đối chiếu giả thuyết nền 50% với giả thuyết mục tiêu 65% (sai số loại II bằng 0,10).

Bằng cách giữ tách bạch **phần toán học và văn bản học kiểm chứng được**, **phần kinh nghiệm truyền thống mang tính xác suất**, và **phần ẩn dụ chưa có bằng chứng thực nghiệm**, người đọc hiện đại có thể trân trọng chiều sâu di sản Đông phương mà vẫn giữ trọn quyền chủ động và tư duy tỉnh táo trong mọi quyết định đời thực.
"""


def build_edition() -> dict[str, int | str]:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    content = CONTENT_MD.strip() + "\n"
    (OUT_DIR / "content.md").write_text(content, encoding="utf-8")
    n_bytes = len(content.encode("utf-8"))
    manifest = {
        "book_id": "tu-vi-thuc-chung-tong-hop",
        "title_vi": "Tử Vi Thực Chứng — Tổng Tập 8 Chuyên Khảo (v1.0)",
        "author": "Viện Tử Vi Thực Chứng · YI-Chronos",
        "year": 2026,
        "school": "tu_vi",
        "language_orig": "vi",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "extractor": "lop_chu",
        "bookflow_stage": "6/6 (xuất bản trực tiếp trên Thư viện web + export-pdf WeasyPrint)",
        "paradigm": "Thực chứng toán học tổ hợp 518.400 lá số, thiên văn lịch pháp, đối chiếu văn bản học & kiểm định bác bỏ — không tiên tri cứng.",
        "bytes_utf8": n_bytes,
    }
    (OUT_DIR / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return {"book_id": "tu-vi-thuc-chung-tong-hop", "bytes_utf8": n_bytes, "chapters": 8}


if __name__ == "__main__":
    print(json.dumps(build_edition(), ensure_ascii=False))

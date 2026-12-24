# Đọc «Tử Vi Đẩu Số Toàn Thư» quyển 2 từ chữ Hán

> 2026-12-23. 62 trang (trang in 65 đến 126, tức trang tệp 81 đến 142). Số trang trong bài là **trang in**.
> Quy trình như [quyển 1](tu-vi-toan-thu-quyen-1-tu-chu-han.md): hai máy đọc, người dịch soi ảnh quét, dịch bằng Sonnet. Lần này có thêm
> hai người soát độc lập và một **bản in thứ hai** của cùng cuốn sách làm nhân chứng (mục 6): 73 chỗ đã sửa.
> Đây là một vòng đọc để hiểu sách làm việc ra sao, chưa phải là thâm nhuần.

Quyển 1 là phú, nói lý. Quyển 2 là tay nghề: đặt từng sao vào cung thế nào (tr. 65–87), rồi mỗi sao ở mỗi cung hợp ai, kỵ ai
(tr. 88–126).

## 1. Thứ tự xem: chế hóa trước, cung sau

Tr. 76:

> 星曜全要明生克制化之机,次看落于何宫。
> Xem sao trước hết phải rõ cơ sinh, khắc, chế, hóa, sau mới xem rơi vào cung nào.

Sách cho ví dụ ngay: Liêm Trinh thuộc Hỏa, ở Dần là "làng Mộc" thì được nuôi. Vũ Khúc thuộc Kim, đứng cùng Liêm Trinh thì bị Hỏa
chế, "làm tài mà vô dụng". Trang sau nói gọn: Kim vào làng Hỏa, Hỏa vào làng Thủy, Thủy vào làng Thổ, Thổ vào làng Mộc, đều là bị chế.

Vậy cùng một luật với quyển 1 mục 2: sao không tốt xấu tự thân, mà tùy cái gì đang nuôi nó và cái gì đang chế nó.

## 2. Hàng trăm dòng "năm nào hợp, năm nào kỵ" từ đâu ra

Mỗi sao chính có một danh sách kiểu này (Thái Dương, tr. 91): "Cung Mão miếu; người sinh năm Ất, Tân là cách tài quan; người năm Giáp,
Canh thì khốn". Cả quyển có chừng 250 câu như thế, sách không giải thích câu nào. Học thuộc thì được, hiểu thì không.

Em thử hỏi: người năm Ất, Tân có gì ở Mão mà người năm Giáp, Canh không có? Hai sao đặt theo can năm trả lời được:

- **Lộc Tồn** của năm Ất ở đúng Mão, năm Tân ở Dậu (cung đối). Lộc chiếu tới.
- **Kình Dương** của năm Giáp ở đúng Mão, năm Canh ở Dậu. Sát chiếu tới.

Rồi đem thử hết các câu:

| Ở cung ấy, với can năm ấy | Sách khen | Sách chê | Sách không nhắc |
|---|---|---|---|
| Có Lộc Tồn chiếu (tam phương tứ chính) | **85%** (178/210) | 41% (16/39) | 30% (151/501) |
| Có Kình Dương tại chỗ hoặc cung đối | 4% (9/210) | **44%** (17/39) | 19% (94/501) |
| Chính sao ấy hóa Lộc, Quyền hoặc Khoa | 32% | 15% | 13% |
| Chính sao ấy hóa Kỵ | 2% | 23% | 6% |

Đà La và Khôi, Việt không cho dấu hiệu nào. Làm lại trên bản in thứ hai thì được cùng một hình: khen 81%, chê 45%, không nhắc 28%
với Lộc Tồn; 4%, 42%, 17% với Kình Dương.

**Nghĩa là** phần lớn danh sách ấy không phải trăm điều rời để thuộc. Nó là một phép lặp lại: lấy can năm sinh, xem Lộc và Kình rơi
vào đâu, chiếu về cung đang xét. Người viết chắc đã tính như vậy rồi chép kết quả, bỏ mất phép tính.

**Giới hạn:** đây là phép giải thích cách sách lập câu, không chứng minh câu ấy đúng với đời người. Còn chừng 15% câu khen không có Lộc
Tồn chiếu; một phần có Tứ Hóa, một phần chưa rõ. Số câu chê ít (39) nên tỷ lệ bên chê còn thô.

**Dùng được gì:** khi trang luận trích một câu "người năm X ở cung Y", có thể nói thêm *vì sao* bằng lời thường: "vì Lộc Tồn của năm sinh
bạn chiếu về cung này". Đã làm ở ADR-0032 (quyển 2) và 24/12 (quyển 1).

**Thử lại trên quyển 1 (24/12).** Trang in 56–57 của quyển 1 có danh sách cùng loại, không dùng khi tìm ra lời giải. Cặp cung và năm được khen có
Lộc Tồn chiếu tới: 17/21; cặp không nhắc: 14/55. Cùng một bộ sách nên đây là chứng cứ về cách sách lập câu, không phải về đời người.

## 3. Phép an sao: 27 trên 30 khớp, ba chỗ lệch là máy sai

Em chép từng phép của sách thành phép tính rồi so với máy. Ba chỗ lệch (Đẩu Quân, Giải Thần, tháng nhuận) và cách sửa nằm ở
[ADR-0016](../decisions/0016-tu-vi-phep-an-theo-toan-thu-quyen-2.md). Đáng nhớ nhất là Đẩu Quân: hàm cũ ghi rõ dẫn «Toàn Thư» quyển 2,
mà phép tính bên trong là phép an cung Mệnh. Hai sao trùng nhau ở mọi lá suốt mấy tháng không ai thấy.

Sách còn dặn Đẩu Quân dùng để làm gì (tr. 126): sao này coi việc từ mồng một tháng Giêng; dẫu Thái Tuế và hai hạn đều đẹp, nếu Đẩu Quân
đứng vào cung có hung sát thì năm ấy vẫn có được mất, "theo nguyệt hạn mà đoán".

## 4. Hóa Kỵ không phải lúc nào cũng xấu

Tr. 124 kể hết cái xấu của Hóa Kỵ, rồi liệt kê ngoại lệ: Thái Dương ở Dần tới Ngọ mà hóa Kỵ, Thái Âm ở Dậu tới Tý mà hóa Kỵ, đều "luận là
phúc". Liêm Trinh ở Hợi hóa Kỵ thì cũng không hại, vì "lửa vào xứ suối, lại gặp mệnh Thủy". Cái chung của các ngoại lệ: sao đang sáng, hoặc
Kỵ thuộc Thủy đã về đúng chỗ của Thủy. Lại là chế hóa.

Bài luận của ta đang coi Hóa Kỵ là điểm phải giữ ở mọi trường hợp. Nên thêm độ sáng của sao mang Kỵ vào lời dẫn. Đã làm ở ADR-0025 (`engine/tu_vi/hoa_ky.py`).

## 5. Lời về đàn bà, về chết yểu

Quyển 2 có nhiều câu nặng: mệnh nữ gặp sao này thì "làm kỹ nữ, tỳ thiếp" (tr. 120), hạn kia thì "một mạng vào suối vàng" (tr. 104). Em dịch
đủ, không giảm chữ, vì đó là nguyên văn. Khi hiện cho khách thì theo ADR-0015: có lời dẫn rằng sách nói theo thời của nó, và không đưa vào lời
nhắc cho AI.

Có một chi tiết đáng giữ: đầu mục Thất Sát nữ mệnh (tr. 107) lại viết "bình sinh làm việc quả là thông minh, khí cao chí lớn". Sách thấy cái
tài, chỉ là thời ấy không có chỗ cho nó.

## 6. Bản in thứ hai: một nhân chứng nằm sẵn trong thư viện

Thư viện có một bộ «Toàn Thư» khác, in song song chữ Hán và phiên âm. So từng chữ quyển 2: khớp 90,9%. Chỗ lệch cho biết lỗi thuộc bản nào.
Bản ta dịch hay in lẫn các chữ gần nét:

- 戊 (Mậu) thành 戌 (Tuất), nên có câu vô lý "người sinh năm Bính, Tuất";
- 申 (Thân) thành 甲 (Giáp), 天机 thành 无机 hoặc 天命, 祸 (họa) và 福 (phúc) đổi chỗ cho nhau.

Ví dụ tr. 106 «hai hạn gặp Thiên Lương thì **họa** ắt nhiều», bản kia in **phúc**; câu sau nói "sang tột nhất phẩm" nên phúc mới xuôi.
Bảng 101 chỗ đã phân xử (28 ở quyển 1, 73 ở quyển 2) nằm ở `data/tu_vi/di_ban_toan_thu.json`. Chữ Hán giữ như bản in, lời Việt theo chữ
đã phân xử.

Bản thứ hai cũng trả lời hai câu quyển 1 để ngỏ:

- **Sáu cách cục không lá nào có** (ADR-0015): bản kia in y hệt, cả lời giải thích. Vậy không phải lỗi in riêng của một bản; hoặc sai từ đời
  trước nữa, hoặc người đặt tên không an thử.
- **"Đầu ngựa đeo gươm" hay "đeo tên":** bản kia chỗ nào cũng in gươm. Đó là một cách gọi, hai điều kiện khác nhau.

## 7. Đã đưa vào hệ những gì

- 62 trang quyển 2 vào kho trên máy dev, mã sách `tu-vi-toan-thu-han`, lô `toan_thu_han_q2-20261223`; cùng lô thay chữ 20 trang quyển 1 vừa
  sửa. Lô có 1.815 ý còn sống: 1.731 ý có câu trích khớp nguyên văn, 48 khớp
  gần đúng, 36 phải đọc lại; 16 ý không có câu trích đã cho nghỉ. Tất cả còn ở mức "chưa duyệt", chưa nối vào bài luận nào.
- Bảng dị bản `data/tu_vi/di_ban_toan_thu.json`; test chép phép an của sách `tests/test_tu_vi_phep_an_quyen_2.py`.
- Hai trang bảng bị máy đọc lẫn cột (tr. 85, 86: Thương, Sứ và Tứ Hóa theo từng cung) đã chép lại từ ảnh.

## 8. Còn nợ

- Quyển 3 đã chép thành bảng (ADR-0030); quyển 4 (lá mẫu, mẫu thơ) không dùng được.
- Sách khởi đại hạn ở cung cạnh Mệnh và có đồng hạn từng năm trước đó (tr. 74); máy khởi tại Mệnh như đa số sách. Ghi trong ADR-0016.
- Hai chỗ cả hai bản in giống nhau mà vẫn khó hiểu: «僧道屯吉» (tr. 103), «皆与不谋» (tr. 125). Để nguyên, có đánh dấu.

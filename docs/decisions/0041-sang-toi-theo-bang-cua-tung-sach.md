# ADR-0041: Câu của sách nào thì "sáng", "tối" xét theo bảng của sách ấy

- **Ngày:** 2026-12-24
- **Trạng thái:** có hiệu lực (PR #131, lên máy chủ 24/12/2026)
- **Người quyết:** cách làm do Claude chọn, theo ADR-0010 ("mỗi phái một bảng"). Bảng hiện trên lá số vẫn là «Tân Biên» như CEO chọn 23/12

## Bối cảnh

Hai trăm mấy chục câu trong các bảng Toàn Thư và Trung Châu chỉ nói cho lúc sao "ở chỗ sáng" hoặc "ở chỗ tối". Máy xét sáng tối bằng bảng mặc định
của trang là «Tân Biên». Ba sách xếp khác nhau: riêng Toàn Thư có 63 trên 168 ô khác nhóm với Tân Biên. Vậy có câu Toàn Thư viết cho chỗ sáng mà hiện ra
ở chỗ Toàn Thư gọi là tối, và ngược lại.

## Quyết định

1. **Câu của sách nào xét theo bảng của sách ấy** (`nhom_sang(sao, chi, sach)`): Toàn Thư quyển 1, quyển 3; Trung Châu quyển 1 và phần sao đổi tính; phần
   "các sách gặp nhau"; lời "vì sao" (dẫn Toàn Thư). Sách chưa có bảng riêng thì theo bảng của trang.
2. **Chép bảng Trung Châu** (`data/tu_vi/do_sang_trung_chau.json`, quyển 1, trang tệp 32).
3. **Bảy ô hình Toàn Thư để trống thì lấy lời tả của chính quyển 2**, ghi ở mục riêng `loi_quyen_2`, không trộn vào bản chép hình.
4. **Nói cho khách khi sách khác với lá.** Nếu bảng đang hiện trên lá xếp sao ấy khác, câu ghi "ở chỗ sáng theo cách tính của sách này".
5. **Phần viết bài bằng máy không đổi:** câu trái với độ sáng đang hiện trên lá vẫn không đưa cho máy, để bài không tự cãi nhau.

## Căn cứ

- **Trung Châu:** bản quét cắt mất cột tên sao và gần hết cột Hợi. Sách in độ sáng cạnh từng sao trên các lá số mẫu; 268 trang lá mẫu đọc được phủ cả 168 ô, ô
  nào mức hay gặp nhất cũng trùng bảng đã chép. Thứ tự sao và cột Hợi vì thế không phải đoán.
- **Toàn Thư:** lời tả của quyển 2 nói mức sáng ở 142 ô. So với hình của cùng quyển: 129 trên 135 ô cùng nhóm, 6 ô lệch (ghi lại, vẫn theo hình). So với Tân Biên:
  104 trên 142.

## Đã đo

1.000 lá: 930 lá có ít nhất một câu đổi, chừng 2,9 dòng mỗi lá; 0,9 dòng mỗi lá mang lời "theo cách tính của sách này". Số ý nhiều sách cùng nói không đổi (30,6 mỗi lá, 60 lá).

## Vẫn để ngỏ

- Hai dòng Trung Châu đòi "Tử Vi ở chỗ tối": bảng của chính sách ấy cũng không có chỗ nào Tử Vi hãm, nên vẫn nằm ở `khong_the_co`.
- Văn Xương, Văn Khúc chưa có bảng sáng tối của Trung Châu.
- Trang tệp 445 Vương Đình Chi nói Thiên Lương ở Thìn, Tuất là miếu, bảng ghi vượng. Cùng nhóm sáng nên không ảnh hưởng.

## Bổ sung 24/12: câu của kho cũ, xét riêng phần mở đầu

Đọc trọn một lá trên trang thật thì thấy câu của kho cũ còn hiện trái với lá. Bộ lọc `khop_la` đọc gộp câu hỏi, lời sách và lời diễn, lại cố ý nghiêng về giữ,
nên bỏ sót chỗ sách đặt điều kiện: mấy chữ mở đầu câu. Nay `doc_mo_dau` đọc riêng lời sách và `trai_mo_dau` bỏ câu khi:

1. Mở đầu nói sao sáng (tối) mà trên lá thì ngược lại, theo bảng của chính sách ấy. Sách chưa có bảng (Trần Đoàn bản Vũ Tài Lục…) thì chỉ bỏ khi cả ba bảng cùng nói
   ngược. Câu nói đủ hai vế sáng và tối thì giữ.
2. Mở đầu nói một cặp sao chính cùng cung ("Tử Vi, Thiên Tướng thủ cung…", "“Liêm Trinh, Thiên Tướng” hội…") mà trên lá hai sao không cùng cung. Thái Dương và Thái Âm hay được
   gọi chung khi chỉ chiếu nhau nên không xét.
3. Mở đầu nói sao đứng ở một cung mà trên lá sao ấy không ở đó. Câu kể tiếp từng cung ("Vào Huynh Đệ: … Ở Tài Bạch: …") thì giữ ở cung được kể. "Thiên Không thủ Mệnh" thì giữ
   cả khi Địa Không ở Mệnh, vì nhiều sách cũ gọi Địa Không là Thiên Không.

**Thêm sau khi lên trang (24/12, tối):** thử 20 lá trên trang thật còn ba câu lọt, vì kho làm rơi dấu ngoặc của tên cặp ("Thiên Cơ, Cự Môn không ưa Hỏa Tinh…"). Riêng Trung Châu, mở đầu
bằng đúng hai tên sao chính liền nhau thì coi là tên cặp cùng cung; có sao thứ ba, hay nói hai sao đối, chiếu, hội nhau thì không.

**Đo, 400 lá (trước phần thêm này):** 341 lá có ít nhất một câu bị bỏ, tổng 1.154 lượt trên 84.362 (1,4%), 64 câu khác nhau, 224 lượt câu khác lên thế chỗ. Đọc tay danh sách câu bị bỏ. Lượt đầu bỏ oan một câu kể từng
cung ở phần lớn số lá, thấy khi đọc tay chứ bài kiểm không báo. Có câu bệnh nặng từng hiện nhầm người: "“Thiên Đồng, Thiên Lương” chủ về đau thắt ngực" ở lá không có cặp ấy cùng cung.

**Sai số đã sửa:** lần đo đầu ghi "86 trên 300 lá" là sai, vì cổng có giới hạn 120 lượt một giờ nên chỉ chừng 120 lá được đo thật. Bài đo phải đòi mọi lượt gọi trả về thành công.

**Để ngỏ:** cung mượn sao thì xét sáng tối ở cung đang đọc, không ở cung sao thật đứng (cách làm có từ trước). Chưa tìm chỗ sách nói rõ.

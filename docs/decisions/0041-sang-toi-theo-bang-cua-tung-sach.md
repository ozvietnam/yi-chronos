# ADR-0041: Câu của sách nào thì "sáng", "tối" xét theo bảng của sách ấy

- **Ngày:** 2026-12-24
- **Trạng thái:** có hiệu lực khi nhánh `feat/tu-vi-vi-sao-nam-sinh-q1` được gộp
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

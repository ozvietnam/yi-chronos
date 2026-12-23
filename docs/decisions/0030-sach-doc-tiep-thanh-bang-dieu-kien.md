# ADR-0030: Đọc tiếp sáu cuốn sách, mỗi cuốn thành bảng "cung, sao, thế, lời"

- **Ngày:** 2026-12-23
- **Trạng thái:** có hiệu lực (PR #111, đã gộp và lên máy chủ 23/12)
- **Người quyết:** CEO chốt kế hoạch năm đợt; cách làm đợt 4 do Claude chọn

## Bối cảnh

Đợt 4 đọc thêm sách cho mười một cung ngoài Mệnh và cho phần vận hạn, là chỗ bài đang mỏng. Máy chủ chỉ còn một nhà cung cấp AI, dùng chung hạn mức với trang
thật; ADR-0017 đã cho thấy máy rẻ viết lại lời sách thì sai chừng một phần ba.

## Quyết định

1. **Chép tay thành bảng điều kiện, không nhờ máy tách ý.** Tác giả đã soạn sẵn theo lối "sao này ở cung này, đi cùng sao kia thì…". Mỗi dòng giữ số trang;
   lá đúng thế thì câu mới hiện, và câu tự nói rõ nó hiện vì thế nào.
2. **Bảy bảng mới:**

| Bảng (`data/tu_vi/`) | Sách | Số dòng | Vào đâu |
|---|---|---|---|
| `toan_thu_q3.json` | Toàn Thư chữ Hán, quyển 3 | 1.054 | mười một cung |
| `toan_thu_q3_sau.json` (thế sao) | cùng quyển, trang in 163–183 | 60 | Mệnh và vài cung |
| `toan_thu_q3_sau.json` (theo năm) | cùng quyển, trang in 156–163 | 100 | lưu niên |
| `tan_bien_cung.json` | Tử Vi Đẩu Số Tân Biên, phần 2 | 767 | mười một cung |
| `ham_so_han.json` | Tử Vi Hàm Số, các mục "Ở hạn" | 119 | vận mười năm, lưu niên |
| `trung_chau_hoa_dieu.json` | Trung Châu quyển 1, phụ lục bốn mươi Hóa diệu | 65 | sao đổi tính của năm sinh |

3. **Chép lại nhau thì tính một nguồn.** Chương "khi vào các hạn" của «Cách xem vận hạn hằng năm» chép nguyên «Tử Vi Hàm Số», nên lấy từ cuốn gốc.
4. **Bản quét xấu thì rút gọn và nói rõ là rút gọn.** Phụ lục của Trung Châu quyển 1 hỏng nhiều chữ: ghi sát ý, nhãn trên màn hình là "Rút gọn từ sách". Hai mục
   không đọc nổi (Thái Dương hóa Khoa, Văn Xương hóa Kỵ) để trống.
5. **Lời nặng giữ, để riêng** (theo ADR-0029). Phần hạn có thêm luật riêng: tang tóc, tù tội, tan nhà thì vào mục gập lại, và máy viết không nhận được.
6. **Ba bản in lệch nhau thì theo số đông, sách tự mâu thuẫn thì bỏ trống.** Ghi ở `_ghi_chu` của từng tệp.
7. **Hai cuốn Tứ Hóa của Chiến Nguyễn: để tra, chưa đưa vào bài.** Sách dạy phép phi hóa của phái Khâm Thiên (cung này hóa sang cung kia); máy chưa có phép ấy ở
   bài luận. *Em nhận định:* đưa lời vào mà không có phép tính thì câu không gắn được với lá nào.
8. **Quyển 4 «Toàn Thư»: không đưa.** Đó là lá số minh hoạ và mẫu thơ có chỗ trống ("năm mỗ gặp sao mỗ") để thầy điền.

## Kết quả đo (60 lá ngẫu nhiên)

| Số ý mà nhiều sách cùng nói | Trước | Sau |
|---|---|---|
| Phu Thê | 0,6 | 3,1 |
| Tử Tức | 0,7 | 1,5 |
| Quan Lộc | 0,5 | 1,3 |
| Tài Bạch | 0,5 | 1,2 |

Phần mở sẵn của mười một cung dài 770–1.015 chữ cái, không dài hơn trước.

## Sách thiếu chỗ nào

- Toàn Thư quyển 3: Tài Bạch và Điền Trạch thiếu Thất Sát; Tật Ách thiếu Tham Lang, Thiên Lương (bản in rơi mất đoạn).
- Tân Biên bản quét mất trang: Huynh Đệ thiếu Thiên Cơ, Thiên Phủ, Thái Âm; Tử Tức thiếu Tham Lang, Cự Môn, Thiên Tướng. Phần mồ mả (tr. 123–134) và Nô Bộc theo
  nhóm sao (tr. 157–160) chưa lấy.
- Phần thân của Trung Châu quyển 1 (ngoài phụ lục) mới đọc thành chữ, chưa lấy ý.

## Bài học

- Đọc thử trên lá thật mới thấy "hãy suy xét kỹ" bị xếp vào lời chê vì trùng chữ "kỹ", và "cát xương" bị đổi thành "tốt xương".
- So trùng câu bằng máy đếm thiếu: đo ra "chỉ 38 trên 341 câu đã có", thật ra bảng cách cục có gần hết, vì lời chú xen giữa làm câu đứt đoạn.

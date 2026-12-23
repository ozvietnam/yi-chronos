# ADR-0025: Sổ luật gốc Tử Vi; phái Tứ Hóa khách chọn tới mọi bài đọc

- **Ngày:** 2026-12-23
- **Trạng thái:** có hiệu lực (đã gộp và lên máy chủ 23/12)
- **Người quyết:** CEO chốt kế hoạch năm đợt ("Chốt kết hoạch 5 đợt. Triển khai luôn."); chi tiết đợt 2 do Claude chọn
- **Số 0023, 0024** do nhánh `feat/hoi-dong-ban-han-bai-chay-nen` dùng

## Bối cảnh

Máy an hơn trăm sao và chấm vài chục cách cục, mà không có chỗ nào ghi trọn "phép này lấy ở trang nào, sách nào nói khác". Lỗi vì thế nằm im:
phép sai vẫn ra một lá số trông bình thường.

## Quyết định

1. **Một sổ cho mọi phép an:** `data/tu_vi/so_luat_goc.json`, 86 dòng, 37 dòng có ghi sách nói khác. Mỗi dòng chép phép của SÁCH thành công thức;
   `tests/test_tu_vi_so_luat_goc.py` so máy với công thức ấy trên 400 lá. Sao mới, hàm mới mà chưa có dòng trong sổ thì cổng kiểm tra đỏ.
2. **Bốn bảng an sai thì sửa theo sách:** Lưu Hà (năm Quý), Thiên Trù (Canh, Tân), Thiên Phúc (Nhâm, Quý), Đại Hao đào hoa (10 trên 12 năm chi).
   Đại Hao đào hoa nay có mã riêng, thôi lẫn với Đại Hao của vòng Bác Sĩ khi đọc chuyện tình duyên.
3. **Cách cục có tên (40 cách) đều phải có trang sách** (`nguon`) và chỗ sách khác nói khác (`di_biet`), hiện ngay cho khách. 17 cách đã theo
   Toàn Thư (ADR-0015), 2 cách theo Trung Châu; 21 cách còn lại đối chiếu từng trang trong đợt này: 14 cách phải sửa điều kiện (bảng dưới), 3 cách chỉ còn để tra cứu.
4. **Gặp loại điều kiện lạ thì báo lỗi**, thôi trả "không khớp". Hai cách "Vô chính diệu đắc Không", "Hỏa Không, Kim Không" từng im lặng vì lẽ này.
5. **Cách nói về Thiên Mã, Bạch Hổ chỉ báo khi sao ấy ở Mệnh hoặc Thân.** Đây là *em nhận định*, sách không giới hạn: để ở cung bất kỳ thì
   "Tuấn mã" có ở hai phần ba số người, không giúp gì cho ai.
6. **Phái Tứ Hóa khách chọn đi theo khách** tới trang luận theo sách, đọc theo chủ đề, chân dung. Mã phái lạ thì báo lỗi, không lặng lẽ về mặc định.
7. **Hóa Kỵ xét chỗ sao đứng**, chỉ ở những trường hợp Toàn Thư quyển 2 trang 124 nêu đích danh: Thái Dương từ Dần đến Ngọ, Thái Âm từ Dậu đến Tý
   thì "vi phúc luận"; hai sao ấy ở chỗ tối thì nặng hơn. Trường hợp khác giữ câu chung, không tự suy.
8. **Bài lưu sẵn phải nhận ra đúng lá.** Khoá cũ chỉ gồm chính tinh, nên hai người cùng năm mà sinh lệch sáu tháng và sáu giờ nhận chung một bài.
   Khoá nay có thêm phụ tinh, sao nhỏ và Tứ Hóa. Trên màn hình, đổi người hay đổi chủ đề thì bài của lượt trước (kể cả bài về trễ) bị bỏ.

## Các cách cục sửa điều kiện

| Cách | Máy cũ | Theo sách | Trang |
|---|---|---|---|
| Chiết túc mã | Thiên Mã gặp Tuyệt (51,7% số lá) | gặp Đà La | Tân Biên phần 2, 12 |
| Chiến mã | Thiên Mã với Hỏa Tinh | Hỏa Tinh hoặc Linh Tinh | Tân Biên phần 2, 12 |
| Mã cùng đồ | chỉ tính ở Hợi | ở Hợi, hoặc gặp Tuyệt | Tân Biên phần 2, 12 |
| Thư hùng mã | cùng cung Nhật hoặc Nguyệt | gặp cả hai, cả hai sáng | Tân Biên phần 2, 12 |
| Tuấn mã | có Thiên Khốc | có cả Thiên Khốc và Điếu Khách | Tân Biên phần 2, 12 |
| Tứ Linh | Thanh Long | Long Trì | Toàn Thư bản Vũ Tài Lục, 61 |
| Mộ trung Thai Tọa | sao Thai của vòng Tràng Sinh | Tam Thai, Bát Tọa | Tinh Điển, 132 |
| Hỏa Không | cung Tý (thuộc Thủy) | cung Tỵ (thuộc Hỏa) | Mệnh lý, 260 |
| Kho lộ, Kho trống | Thiên Phủ ở cung bất kỳ (45,8%) | Thiên Phủ thủ Mệnh | Trung Châu quyển 2, 39 và 11 |
| Tam Hóa Liên Châu | ba cung liền nhau | thêm: Mệnh hoặc Thân ở trong đó | Phú Giải, 60 |
| Tại dã cô quân | Tử Vi phải ở chỗ yếu | Tử Vi thủ Mệnh, không có Tả Phù, Hữu Bật | Phú Giải, 5 |
| Thiên Khuyết | Nhật chiếu Thiên Cơ (không lá nào có) | Nhật sáng chiếu Cự Môn mà Thiên Cơ gặp | Trung Châu quyển 2, 21 |
| Âm Dương chiếu hư vô | không xét sáng tối | Nhật, Nguyệt phải sáng | Tân Biên phần 2, 43 |

Ba cách chỉ còn để tra cứu, lý do ghi trong tệp: Lộc trùng điệp (thế của vận hạn), Tử mã (trùng với Mã ngộ không vong), Ngưỡng diện triều đẩu
(theo bảng Tứ Hóa đang dùng, không năm sinh nào đủ).

## Hệ quả

- Thiên Phúc đổi ở người năm Nhâm, Quý; Thiên Trù ở năm Canh, Tân; Lưu Hà ở năm Quý.
- Khoá bài lưu sẵn đổi, nên bài cũ viết lại một lần khi khách mở lại. Bài 99 xu dùng khoá khác, không đụng.
- Còn đúng hai máy đọc cách cục trên lá: Nam phái (`cach_cuc_sach` + `cach_cuc_named`, chung một cửa) và phái Chiếu Đởm (`cdk_cach_cuc_matcher`).
  `cach_cuc_dict` (545 mục) chỉ là từ điển tra cứu.
- **Chưa làm:** bài luận sâu 99 xu và mục hợp tuổi vẫn theo bảng Tứ Hóa mặc định. Bài 99 xu đang được sửa ở nhánh kia, đợi gộp rồi nối.
- **Chưa hiểu chắc:** câu "天同在戌化忌，丁人遇吉；巨門在辰化忌，辛人反佳" (năm Đinh, Tân thì hai sao ấy không hóa Kỵ), nên chưa đưa vào máy.

## Bổ sung 23/12/2026: Hỏa Tinh, Linh Tinh giữ theo Trung Châu

CEO chốt: "Giữ Trung Châu". Lá số không đổi. Hai việc đi kèm:

- **Sổ luật thôi dẫn «Toàn Thư» cho phép này.** Trang 69 chỉ nêu cung theo chi năm, không nhắc giờ sinh; nay nằm ở mục sách nói khác, cùng «Tân Biên», «Thực Hành», «Áo Bí».
- **Dưới lá số có một dòng ghi chú** (`HoaLinhGhiChu.vue`, số liệu từ `engine/tu_vi/hoa_linh_phai.py`): lá này an theo Trung Châu, và ở chính lá này thì
  «Toàn Thư», phần lớn sách Việt sẽ đặt hai sao ở cung nào.

Bản «Tân Biên» gõ lại trên mạng chép tuổi Hợi, Mão, Mùi khởi Hỏa ở Dần; mười sách khác trong thư viện đều là Dậu, nên coi là lỗi gõ và dùng Dậu.

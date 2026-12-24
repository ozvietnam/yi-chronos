# Kế hoạch nối tri thức vào bài luận, bắt đầu từ Mai Hoa (24/12/2026)

CEO: *"Lập kế hoạch cẩn thận đi rồi làm."* (trả lời đề xuất: nối Toàn Thư chữ Hán vào mạng khái niệm; dựng bảng câu gắn
điều kiện cho Mai Hoa.)

## 1. Đo trước khi làm

| Đo gì | Kết quả |
|---|---|
| 107.045 liên kết đang có trong kho | 91% số liên kết "nói về" trỏ vào hai chữ chung chung ("Cung", "Địa Chi"): máy gắn đọc nhầm tên cột thành nội dung |
| Ai đọc bảng liên kết | Chỉ phần tra sách của hội đồng, và phần ấy đã bỏ qua loại "nói về". Không màn hình nào dùng |
| Toàn Thư chữ Hán (3.287 ý, 0 liên kết) | Quyển 1, 2, 3 đã vào bài luận bằng **bảng điều kiện** (289 + 464 + 1.054 dòng), không qua liên kết |
| Hỏi hội đồng về một quẻ Mai Hoa | Kho trả cả câu về sao Thiên Lương, Liêm Trinh của Tử Vi |
| Màn hình gieo quẻ, ngày mặc định | Lấy **dương lịch**, năm gõ cứng "Ngọ". Sách dặn năm, tháng, ngày đều theo âm lịch («Đồ giải Mai Hoa Dịch Số» tr. 85, 283). Sai quẻ ở 8.412 trên 8.760 giờ của hai năm 2026–2027 (96%) |
| Lời hào của hào động (bước 1, bước CHỦ) | Trong mã có 9 trên 384 hào |
| "Tam yếu" trên màn hình | Sách: tai, mắt, tâm (tr. 290–291). Máy: ba điểm cộng trừ rồi in "ĐẠI CÁT / ĐẠI HUNG" |
| Luật "11 chiêm chuyên đề" | Phần lớn không có trong sách ("sao Mã", "Khảm ở Dụng là bệnh thận") |
| Nút "Luận sâu Kinh Dịch" | Gọi một biến chưa khai báo nên lần nào cũng báo lỗi |

## 2. Đổi kế hoạch theo số đo

- **Bỏ việc nối 3.287 ý Toàn Thư vào mạng khái niệm.** Không ai đọc bảng ấy; câu của Toàn Thư đã tới khách bằng đường khác.
- **"Liên kết phục vụ luận giải" = bảng điều kiện**: câu sách ↔ thế quẻ máy kiểm được ↔ số trang. Cách này đã chạy ở Tử Vi
  và Tứ Trụ; Mai Hoa chưa có.
- Sửa đường gieo quẻ TRƯỚC: câu hay đến mấy mà đặt lên quẻ sai thì vẫn sai.

## 3. Các bước

| Bước | Làm gì | Coi là xong khi |
|---|---|---|
| 1. Gieo đúng quẻ | Khách chọn giờ dương lịch, máy chủ đổi sang âm lịch; năm theo Tết, không theo Lập Xuân; quẻ hỗ của Càn, Khôn theo sách; chữa nút hỏng | Các quẻ ví dụ trong sách gieo ra đúng; test quét cả hai năm |
| 2. Lời quẻ, lời hào | Đủ 64 quẻ, 384 hào: âm và nghĩa của Ngô Tất Tố | 64/64 và 384/384; tên hào khớp vạch âm dương của quẻ |
| 3. Bảng câu theo điều kiện | «Mai Hoa Dịch Số» quyển 2: 18 loại việc, quẻ sinh Thể, quẻ khắc Thể. Dịch thẳng từ chữ Hán, kèm trang | Mỗi dòng dò được trong trang sách; dòng nào cũng có quẻ khớp; quẻ khác nhau ra câu khác nhau; ghi kèm tỉ lệ |
| 4. Màn hình | Theo đúng thứ tự của sách: lời quẻ → Thể Dụng → điều nghe thấy → dáng người lúc hỏi. Bỏ điểm số và luật không nguồn | Đọc trọn trang thật ở vài quẻ khác nhau, máy tính và điện thoại |
| 5. Hội đồng và "Luận sâu" | Sage nhận đúng bảng câu của quẻ này; phần tra sách chỉ lấy sách của môn mình | So trước và sau trên cùng bộ câu hỏi |
| 6. Khép lại | ADR-0043, bản đồ, cổng kiểm tra, PR | Cổng xanh, không test nào bị bỏ qua |

Sau Mai Hoa mới xét tới Hà Lạc, Hoàng Cực, theo việc khách có dùng hay không.

## 4. Không đụng

- Bảng, mã của Tử Vi và Tứ Trụ (hai phiên khác đang giữ).
- 92.677 liên kết rác: để yên, vì phần tra sách đã bỏ qua; xoá thì phải hỏi CEO.
- Không ghi vào kho tri thức trên máy chủ. Mọi bảng mới là tệp trong kho mã.

## 5. Rủi ro và cách chặn

- **Dịch sai chữ Hán.** Bản Việt 1994 có chỗ ngược nghĩa ("物不失矣" thành "chưa thể tìm được"). Dịch từ chữ Hán, so với bản
  phiên âm trong sách Việt, lệch thì mở ảnh trang.
- **Câu về sống chết, bệnh tật.** Có trong sách thì giữ (CEO, 23/12), để riêng, ghi rõ là lời người xưa, không thay thầy thuốc.
- **Sách còn bản quyền.** Kho mã công khai: chỉ chép nguyên văn cổ thư và bản dịch của mình, không chép lời dịch 1994.

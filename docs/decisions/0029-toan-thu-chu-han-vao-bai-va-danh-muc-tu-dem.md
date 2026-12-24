# ADR-0029: Lời «Toàn Thư» dịch từ chữ Hán vào bài luận; danh mục sách tự đếm; ý trùng để nguyên

- **Ngày:** 2026-12-23
- **Trạng thái:** có hiệu lực (PR #110, đã gộp và lên máy chủ 23/12)
- **Người quyết:** CEO chốt kế hoạch năm đợt; chi tiết đợt 3 do Claude chọn

## Bối cảnh

Quyển 2 «Toàn Thư» có sẵn phần tác giả soạn cho từng sao: lời chung, bảng "ở cung nào hợp người sinh năm nào", lời cho nam, lời cho nữ, lời khi vào
hạn. Phần ấy đã dịch từ chữ Hán, nằm trong kho 2.799 ý, mà khách chưa đọc được câu nào. Thư viện thì không ai trả lời được "cuốn này dùng tới đâu".

## Quyết định

1. **Đi bằng bảng điều kiện đọc tay, không mở toang kho.** `data/tu_vi/toan_thu_q2.json`: 464 mục (393 cho cung Mệnh, 71 cho vận 10 năm), mỗi mục là
   đoạn đúng chữ trong bản dịch kèm điều kiện sách nêu: cung, năm sinh, nam nữ, sao đi cùng. Lá đúng thế thì câu mới hiện. Không dùng AI.
2. **Vận 10 năm có lời riêng.** Trước đây phần vận mượn câu nói về cung Mệnh; nay sao nào sách có lời "vào hạn" thì lời ấy đứng đầu.
3. **Lời nặng giữ nguyên, để riêng.** Lời về sống chết vào mục có sẵn. Lời xưa chê thân phận (nhất là với mệnh nữ) vào một mục mới, gập lại, ghi rõ là nếp
   nghĩ thời ấy, không phải lời nhận xét về người xem. Đây là *em nhận định*; CEO muốn trộn vào phần chính thì đổi một chỗ ở `doc_cung.py`.
4. **Câu đã duyệt chưa chắc dịch đúng: so với ảnh sách.** Dò 123 dòng "cung nào, năm nào" với chữ Hán: ba chỗ bản dịch lệch, đã mở ảnh trang 91 và 102.
   Chỗ lệch ghi ở `sua`: khách đọc chữ đúng, `trich` giữ chữ trong kho để còn lần lại.
5. **Danh mục tự đếm** (`engine/tu_vi/danh_muc.py`, `GET /api/tu-vi/danh-muc-sach`, tab Thư viện, chỉ chủ hệ thống xem). Tên và tác giả theo trang đầu của
   cuốn, không theo tên tệp. Số câu đếm thẳng từ kho bằng đúng cái cửa bài luận đang dùng. Bộ nào có cửa vào bài mà thiếu dòng thì cổng kiểm tra đỏ.
6. **Ý trùng câu trích: để nguyên, không ghi bảng trỏ.** Kế hoạch định gom 14.958 ý. Đo 90 lá: 12.923 câu, không câu nào lặp nguyên văn trong cùng cung; hội
   đồng cũng đã bỏ câu trùng trước khi đưa cho máy. Ý trùng là nhiều câu hỏi cho một câu sách, có ích khi tìm. Thêm một bảng không ai đọc là thêm rác.

## Kết quả đo

| Số đo | Trước | Sau |
|---|---|---|
| Lá có lời Toàn Thư chữ Hán ở Mệnh (180 lá) | 0 | 175 |
| Lá có lời Toàn Thư cho vận 10 năm (180 lá) | 0 | 168 |
| Câu ở cung Mệnh, trung bình (120 lá) | 31,9 | 34,6 |
| Độ dài phần mở sẵn ở cung Mệnh, số chữ cái (120 lá) | 1.761 | 1.759 |

Danh mục: 59 bộ (gồm ba kênh video), 11 bản chép; 8 bộ đã vào bài luận, 2 bộ đã tách ý mà chưa dùng, 49 bộ mới đọc thành chữ. 27.414 câu sách khác nhau trong
kho, 4.605 câu có cửa vào bài.

## Lộ ra khi làm

- Bộ ý tên "Vũ Tài Lục" lấy từ cuốn *Toàn Thư dịch và bình chú*, không phải *Tử Vi Tinh Điển*. **Tinh Điển (371 trang, quét rõ) chưa tách ý nào.**
- «Tinh Hoa Tập Thành» là một bản máy dịch khác của bộ «Tinh Thành»; đọc bộ nào thì đọc bản song ngữ.

## Còn nợ

- ~~Quyển 1 (phú, vấn đáp) và phần sao ở mười một cung còn lại của quyển 2 chưa vào bài.~~ Trả 24/12, và phần quyển 2 là ghi nhầm: xem ADR-0038.
- Chỉ dò năm sinh và cung với chữ Hán; phần lời văn mới so chừng 25 câu.

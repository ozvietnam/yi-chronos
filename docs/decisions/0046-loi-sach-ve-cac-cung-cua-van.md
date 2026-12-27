# ADR-0046: Lời sách về các cung của đại vận, của lưu niên phải tính từ chỗ vận đang đứng và khớp lá mới hiện

- **Ngày:** 2026-12-26
- **Trạng thái:** CEO lệnh sửa ngày 26/12 ("Sửa luôn"); nhánh `fix/tu-vi-luat-van-han`
- **Người quyết:** CEO Thắng (sửa); Claude (cách làm)
- **Nối tiếp:** [ADR-0038](0038-loi-tung-sao-hai-quyen-dau-va-cap-sao.md) (kho công khai chỉ giữ ý rút gọn), [ADR-0041](0041-sang-toi-theo-bang-cua-tung-sach.md) (sáng tối
  đo bằng bảng của từng sách), [ADR-0045](0045-tim-gio-them-lop-kiem-va-luoi-cau-ban-han.md) (phiên tìm ra lỗi)

## Bối cảnh
Ba màn Đại vận, Lưu niên, Vận hạn có mục "Đọc cung này theo vận", lấy ba dòng đầu của bảng `van_han_nguon` theo TÊN CUNG GỐC mà vận đi qua. Câu của sách lại
nói "cung Tài Bạch CỦA đại vận", tức cung đếm từ chỗ vận đang đứng. Đo 300 lá, đại vận từ 20 đến 69 tuổi: 3.151 trên 3.451 lượt gắn lệch cung, 1.525 lượt
nêu sao chính không có ở cung ấy, lá nào cũng dính. Đọc lại trang sách còn thấy nhiều dòng chỉ nói cho một thế sao riêng (Tử Vi, Thiên Phủ ở Huynh Đệ gốc;
Liêm Trinh, Phá Quân ở Mệnh…), một dòng dịch ngược nghĩa và một dòng xếp sai tầng.

## Quyết định
1. **Đọc tay cả 55 dòng cũ và 7 câu gõ sẵn trong mã, cùng đoạn văn chứa nó**, chép thành `data/tu_vi/luat_van_han.json`: 54 câu có điều kiện, 22 mục bỏ kèm lý do.
   Mỗi câu ghi: cung nào của vận, tầng nào, thế sao ở cung gốc nếu sách đòi, thế sao ở cung của vận, trang. Lời ghi rút gọn, không chép nguyên văn.
2. **Cung của vận đếm từ cung Mệnh của vận** (`engine/tu_vi/luat_van.py`). Sao xét gồm sao gốc, sao lưu theo can và chi của vận, bốn sao hóa của vận. Sáng tối đo theo
   bảng Trung Châu. Cung của vận không có sao chính thì mượn cung đối diện, đúng như ví dụ tr. 134–135; cung gốc thì không mượn.
3. **Khớp mới hiện, và nói vì sao khớp**: cung nào, ở chi nào, là cung gốc nào, gặp sao gì, trang mấy. Chỗ máy phải tự chọn cách xét thì ghi "Cách máy xét".
4. **Câu gặp ở nhiều vận đứng cuối, có ghi tỉ lệ.** Ba câu như vậy: có sao dữ ở Tài Bạch (hơn nửa số đại vận), Thiên Mã trùng hay xung (một nửa), mốc cưới hỏi
   (một phần ba số năm).
5. **Hai câu nói về tang để riêng trong mục gập**, và không đưa cho máy viết.
6. **Chỉ đại vận và lưu niên.** Sách không có lời riêng cho tháng, tuần, ngày. Mục đọc theo chủ đề (`chu_de.py`) đọc cung gốc nên thôi dùng các câu này.
7. **Gỡ ghi chú của máy khỏi lời sao** lúc đọc từ kho ("lỗi OCR của…", "ban tu-vi-ham-so ghi muc nay…"): hơn 20 dòng đã duyệt còn dính. Không sửa kho.

8. **Đặt lại đúng cung cho câu của «Tử Vi Hàm Số».** Sách in tắt đề mục ("Ở DI", "Ở HẠN", "Ở BÀO"); bước dọn chữ bằng máy nối thành tên đủ và nối sai (Di thành Điền
   Trạch, Hạn thành Tài Bạch hay Tật Ách, Bào thành Phụ Mẫu). Soát mọi câu của cuốn này đang tới khách với bản đọc độc lập của trang quét: 7 dòng lời sao và 13 ý sai,
   ghi ở `data/tu_vi/sua_cung_ham_so.json`. Câu về hạn thôi gắn vào cung gốc. Kho giữ nguyên, sửa lúc đọc ra (`engine/tu_vi/sua_cung.py`).

## Kiểm
- Mốc ngoài mã: ba ví dụ làm trọn của chính sách (tr. 134–135, 183–184, 398–399) dựng lại bằng lá thật, máy phải ra đúng cung và đúng câu.
- Mỗi câu hiện ra: khoảng cách tới Mệnh của vận phải bằng khoảng cách trên lá gốc, sao được nêu phải có thật ở cung ấy hoặc chiếu tới. 150 lá, 0 lỗi.
- Đo 300 lá: đại vận trung bình 1,5 câu (trước 2,3); 254 trên 1.500 đại vận và 963 trên 3.600 năm không còn câu nào.
- Đã mở cả ba màn trên bản chạy thử: Lưu niên bằng một lá nam và một lá nữ; Đại vận và Vận hạn bằng lá nữ.

## Còn giới hạn
- Sách còn kể Lưu Xương, Lưu Khúc, Niên Giải; máy chưa an nên không câu nào dựa vào.
- Năm chỉ xét sao lưu của năm, chưa chồng sao lưu của đại vận chứa nó.
- Số đo cho biết câu đứng đúng chỗ sách nói, không cho biết câu ấy đúng với đời người.

## Bài học
1. "Cung Tài Bạch của đại vận" và "đại vận đi qua cung Tài Bạch" là hai cung khác nhau: chép luật thì chép cả gốc toạ độ.
2. Câu đứng một mình đọc xuôi, đọc cả đoạn mới biết nó nói cho thế sao nào.
3. Điều kiện lúc nào cũng đúng thì như không có: câu "không có sao tốt chiếu tới" không đúng lần nào trong 592 lần các vế còn lại đã khớp, nên đếm cả câu không bao giờ hiện.

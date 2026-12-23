# ADR-0028: Mọi bài khách trả xu chỉ nói lại câu sách hợp lá; persona hội đồng không viết bài lẻ

- Ngày: 2026-12-23
- Trạng thái: làm theo hướng CEO đã duyệt ("đưa lên máy chủ và thử bài thật"); PR #108, CEO duyệt gộp 23/12, đã lên máy chủ

## Bối cảnh
Sau khi PR #105 lên máy chủ, thử bài thật bằng ngày sinh giả thì ra sáu lỗi. Test vẫn xanh, vì test dùng máy viết giả.

| Chỗ | Khách nhận được | Vì sao |
|---|---|---|
| Hội đồng | một lệnh tạo việc thay cho câu trả lời; lần khác thì rỗng | vai trọng tài bị thay bằng lời nhắc của người chia việc Hermes; bài rỗng không được hỏi lại |
| Hội đồng và trả lời nhanh | sao bịa: "Kình Dương + Lộc Tồn ở Mệnh" cho người có Liêm Trinh, Tham Lang | dữ liệu bị cắt ở 6.000 ký tự, riêng bốn trụ đã 15.000: sage Tử Vi chưa bao giờ thấy lá Tử Vi; các môn gieo quẻ được mời mà không có quẻ |
| Luận cung (10 xu) | mục "GAP", "IMPROVE", "target: engine…" | khuôn persona đòi; cả 14 bài khách đã mua đều dính |
| Vận năm | "2026 Thái Dương hóa Lộc" (đúng ra là Thiên Đồng) | lời nhắc không đưa bảng, máy lấy sao đổi tính của năm sinh |
| Nội tâm Chiếu Đởm (10 xu) | hơn 100 giây chưa xong | lời nhắc rỗng: `.dockerignore` bỏ mọi tệp `.md` |
| Lúc đăng ký | 29 lượt hỏi máy viết mỗi người | ba mục vận chạy ngầm, chỉ bản PDF của trang quản trị đọc |

## Quyết định
1. **Một chỗ viết chung** `engine/tu_vi/bien_tap.py` cho luận cung, vận hạn, nội tâm: lời nhắc ngắn, nguồn do mã tra, lọc đầu ra (mục nội bộ, câu gán
   sai sao đổi tính, chữ vỡ mã). Các bài này không đi qua `run_agent` nữa.
2. **Lọc câu sách trước khi đưa cho máy viết** (`cau_hop`). Máy viết không biết điều kiện nào chưa đạt, nên câu nói về giới kia, cung khác, sao
   không có mặt ở bốn cung liên quan, hay "A + B + C" thiếu một vế thì bỏ từ nguồn. Câu bị bỏ vẫn nằm đủ ở mục Mười hai cung.
3. **Cung ít câu thì lấy "chữ của sao" (ADR-0020) làm nền**; vẫn dưới hai ý thì không viết và hoàn xu.
4. **Đại vận, năm, tháng của bản PDF do mã tính**, không hỏi máy viết; bỏ khỏi luồng đăng ký.
5. **Câu trả lời cuối của hội đồng dùng lời nhắc nằm trong mã** (`TONG_HOP`), không lấy từ kho persona sửa được từ ngoài.
   Lời chất vấn (`CHAT_VAN`) cũng vậy; bản cũ bảo hỏi "tuần nào là window vàng".
6. **Mỗi sage nhận bảng dữ liệu của riêng môn mình** (`engine/ai/la_cho_sage.py`): Tử Vi có đủ 12 cung, câu sách của cung mà câu hỏi nhắm tới, vận
   đang đi; Bát Tự có bốn trụ kèm nghĩa; Chiếu Đởm có chất từng sao; Hà Lạc có lời quẻ, lời hào của bản Ngô Tất Tố. Không cắt cụt.
7. **Môn nào không có dữ liệu thì không được mời.** Danh sách ở trang Hỏi Hermes còn bốn môn trên. Mai Hoa, Lục Hào, Liên Hoa phải gieo một quẻ cho câu hỏi, làm ở
   mục riêng của từng môn; Chiêm tinh, Thần số, Thiết Bản chờ nối dữ liệu.
8. **Kho câu tra theo câu hỏi không đưa vào đường này nữa**: nó hay đưa câu về sao mà người hỏi không có. Câu của bản chữ Hán (ADR-0023) nay tra theo đúng
   sao, đúng cung của người hỏi.
9. **Bài là lệnh gọi công cụ thì coi như hỏng**; cả chuỗi hỏng thì hỏi lại đúng một lần nhà vừa viết hỏng.
10. **Tệp lời nhắc phải vào gói Docker**, có test mô phỏng luật của `.dockerignore`.
11. Bài khách đã mua: gỡ mục nội bộ lúc mở, không viết lại, không thu thêm.

## Đã cân nhắc
- *Sửa từng persona cho hết đòi GAP*: persona còn dùng ở bảng việc Hermes và sửa được từ trang quản trị, sửa xong vẫn có ngày quay lại.
- *Chỉ dặn máy "đừng dùng câu chưa đủ điều kiện"*: đã thử, máy vẫn viết "nếu có Đào Hoa…" vào bài của khách.

## Hệ quả
- Bài ngắn và thường hơn; một cung ít nguồn có thể bị từ chối (đo 48 cung của bốn ngày sinh giả: một cung).
- Chiếu Đởm: bảng tên sao từng chép năm bản, bản nào cũng ghi "Không" là Thiên Hư. Nay một bảng, đúng Thiên Không.
- Người hỏi nay thấy ít môn hơn trong danh sách chọn; đổi lại, mọi sao trong câu trả lời đều có trên lá của họ.
- Điều người hỏi từng kể trong lúc trò chuyện (đã bỏ tên) trước đây cũng bị cắt mất; nay tới được sage, tối đa 1.500 ký tự.
- Còn nợ: các bài Chiếu Đởm khác (từng cung, toàn bộ, đại hạn, lưu niên) vẫn dùng lời nhắc cũ mời đoán "đỉnh, đáy"; mới hai người dùng.
- Bộ đối chiếu `khop_la` coi câu "Nam mệnh… vợ…" là chung cho hai giới; ở đây chặn thêm, chỗ khác chưa.

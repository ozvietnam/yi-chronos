# ADR-0012: Bài luận do máy viết: ngắn, chỉ dùng câu tả đúng lá, và phải viết được

**Ngày:** 2026-12-23 · **Trạng thái:** đang áp dụng · **Liên quan:** ADR-0009, ADR-0010, Iron Rule #6, #8, #9

## Bối cảnh

Khách chê phần luận giải dài, khó hiểu, lặp. Đo ngày 23/12 trước khi sửa thì gặp chuyện nặng hơn: bài "Chuyện về anh" và
bài theo chủ đề **không viết được nữa**. Bài gần nhất lưu trên máy chủ là 03/07/2026.

- Khóa Gemini và DeepSeek trên máy chủ hết hiệu lực (HTTP 400, 401). OpenRouter bỏ bản miễn phí đang dùng (404).
- Chỉ còn MiniMax, nhưng bản M3 với dữ kiện dài 10.000 ký tự thì quá giờ hoặc trả rỗng (3/3 lần thử).
- Màn hình im lặng khi hỏng, nên không ai biết. Hàm gọi máy viết chạy thẳng trong tiến trình phục vụ, làm khách khác chờ.

Đọc bài và dữ kiện thì thấy thêm: ba màn hình (Đào sâu, câu hỏi gợi ý, đại vận) vẫn lấy câu sách không qua bộ lọc hợp lá có
từ đợt 2; câu về bộ phụ tinh và cách cục cũng vậy.

## Quyết định

1. **Chuỗi máy viết** nhận dạng "nhà:bản máy"; thêm `minimax:MiniMax-M2.7-highspeed` đứng trước M3. Không dùng Claude,
   không dùng bản trả tiền khi CEO chưa duyệt.
2. **Bài ngắn, bốn đoạn:** 350–450 chữ (bài đào sâu 500–650), mỗi ý một lần, không chữ nghề, không tên cung, kết bằng một
   việc làm được. Bỏ yêu cầu cũ "tận dụng MỌI trích sách" và câu kết cố định "bảy phần, ba phần". Luật viết chung ở `CACH_VIET`.
3. **Máy viết chỉ nhận câu tả ĐÚNG lá** (`khop_la.sat_la`): mọi sao, mọi Hóa, thế "đồng cung / giáp" và điều kiện "không có
   sao Lộc" đều phải khớp. Chặt hơn mức dùng cho phần trích sách trên màn hình (nghiêng về giữ), vì máy viết không tự biết
   trường hợp nào là của khách. Câu không đưa cho máy viết vẫn hiện ở phần trích sách.
4. **Lời đoán bệnh nặng** không đưa cho máy viết kể lại; vẫn nằm nguyên ở phần trích sách.
5. **Điều hay gặp theo lứa tuổi không phải chuyện đã biết:** lời dặn nói rõ chưa biết khách có vợ chồng, con cái hay chưa.
6. **Lời sách giữ nguyên ý và con số**, kể cả số con (ADR-0005).
7. Đổi phiên bản bài đã lưu (`khaivi-v7`, `monchinh-v4`, `monsau-v4`): bài cũ dựa trên bảng độ sáng và câu sách cũ.
   Các bài này không bán lẻ, nên khách không mất thứ đã mua.
8. Gọi máy viết qua `run_in_threadpool`; hỏng thì màn hình nói ra và có nút thử lại; lớp phụ hỏng thì ghi nhật ký.

## Kết quả đo

- Ba lá thử: 721–884 chữ còn 386–394 chữ; chữ nghề 8–12 lần mỗi bài còn 0. Mỗi bài thường 17–60 giây, có lần 110 giây.
- Câu về bộ phụ tinh ở cung Mệnh trên 60 lá: trong 1.023 lượt cũ, 372 lượt hợp lá; phần còn lại được thay bằng câu khác.

## Còn yếu

- Bản máy rẻ vẫn gõ sai chính tả lác đác, thỉnh thoảng thêm ví dụ chung chung hoặc hiểu lệch một câu sách. Muốn bài hay hơn
  phải có khóa Gemini hoặc DeepSeek mới (chỉ CEO nhập được, ở ⚙️ Cài đặt).
- Chưa có phép kiểm tự động nào bắt được bài hiểu ngược lời sách; hiện chỉ giảm bằng cách không đưa câu lệch lá.

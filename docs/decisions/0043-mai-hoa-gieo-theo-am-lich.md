# ADR-0043: Gieo quẻ Mai Hoa theo âm lịch, năm đổi ở Tết, sổ quẻ chỉ chủ trang đọc

- **Ngày:** 2026-12-24
- **Trạng thái:** làm ở nhánh `fix/mai-hoa-gieo-dung-que`, PR #133, chờ CEO duyệt gộp
- **Người quyết:** CEO Thắng ("Lập kế hoạch cẩn thận đi rồi làm"); Claude (cách làm)
- **Kế hoạch:** [KE-HOACH-NOI-TRI-THUC-2026-12-24.md](../design/KE-HOACH-NOI-TRI-THUC-2026-12-24.md)

## Bối cảnh
Định dựng bảng câu sách theo điều kiện cho Mai Hoa, nên soát máy gieo trước. Máy gieo sai thì câu sách đúng cũng rơi vào quẻ sai.

1. Màn hình lấy ngày, tháng **dương lịch** và gõ cứng năm Ngọ. Sách: "năm, tháng, ngày đều phải lấy âm lịch làm chuẩn" (年、月、日都要以农历为准,
   «Đồ giải Mai Hoa Dịch Số» tr. 85; quyển 1, tr. 283). So 8.760 giờ của 2026–2027: 8.412 giờ ra quẻ khác (96%).
2. Năm nơi trong mã đổi giờ thành bốn con số theo năm lối. Có nơi lấy năm theo Lập Xuân mà tháng theo âm lịch: từ Lập Xuân tới Tết là tháng Chạp
   của năm cũ ghép với chi của năm sau.
3. Càn và Khôn thuần: máy "lấy quẻ biến làm quẻ hỗ". Sách: 乾坤无互,互其变卦, tức là lấy **hỗ của quẻ biến**.
4. Sổ quẻ (câu hỏi, ghi chú riêng) ai cũng đọc và sửa được, không cần đăng nhập. Hai cổng gọi máy viết cũng để ngỏ.
5. Nút «Luận sâu Kinh Dịch» gọi một biến không có, nên bấm lần nào cũng lỗi.

## Quyết định
1. **Khách chọn giờ đồng hồ, máy chủ đổi lịch**, và màn hình nói rõ đã dùng ngày âm lịch nào. Vẫn nhận bốn con số âm lịch gõ tay cho bên gọi khác.
2. **Năm đổi ở mùng Một Tết; 23 giờ là giờ Tý của ngày hôm sau.** Một phép chung; có bài kiểm quét mã cấm lấy trụ năm để gieo.
3. **Chỉ Càn và Khôn mượn hỗ của quẻ biến.** Quẻ khác luôn có hỗ của mình.
4. **Sổ quẻ chỉ chủ trang** đọc, ghi, sửa. Khách gieo thoải mái mà không để lại câu hỏi nào trên máy chủ.
5. **Hai cổng gọi máy viết cần tài khoản**, tối đa 10 lần mỗi giờ.
6. Đồng hồ Mai Hoa trên trang hỏi máy chủ ngày âm lịch, không dùng lịch của trình duyệt: lịch ấy (ICU 78) đặt Tết 2027 chậm một ngày.

## Kiểm
- Mốc ngoài mã: quẻ «xem hoa mai», «hoa mẫu đơn», ví dụ tr. 85, và ngày 6/6/2008 mà sách ghi cả hai lịch (tr. 157).
- Hai bộ đổi lịch của máy chủ khớp nhau ở mọi ngày thử của 2026–2027, gồm quanh Tết và tháng nhuận.
- `tests/test_mai_hoa_gieo_dung.py`, `client/webapp/src/components/wiki/MaiHoaCastPanel.test.js`; chạy trang thật bằng khách chưa đăng nhập.

## Hệ quả
- Người sinh giữa Lập Xuân và Tết: quẻ theo ngày sinh (Lưu vận, "quẻ của bạn") đổi. Tử Vi, Tứ Trụ không đổi.
- Bỏ việc nối Toàn Thư vào mạng khái niệm: đo ra không bài luận nào đọc bảng nối ấy, và Toàn Thư đã nằm trong bảng điều kiện (lý do ở kế hoạch).
- Việc kế: lời quẻ và lời hào đủ 64 và 384, rồi bảng câu sách theo điều kiện.

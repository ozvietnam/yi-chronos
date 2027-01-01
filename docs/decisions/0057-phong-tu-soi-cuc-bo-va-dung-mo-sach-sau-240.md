# ADR-0057 — Phòng Tự Soi Nhân Tướng 100% Cục Bộ & Dừng Mở Sách Mới Sau Mốc 240

- **Ngày:** 2027-01-02
- **Trạng thái:** Đang áp dụng (ủy quyền Tết từ CEO theo thông điệp điều hành `0057`)
- **Phạm vi:** `client/webapp/src/utils/nhanTuongLocalAnalyzer.js`, `localMirrorBridge.js`, `LocalSelfMirrorStudio.vue`, `TrangHoiTuPanel.vue`, `NhanTuongPanel.vue`, `App.vue`

## Bối cảnh
Kho ấn phẩm Đông–Tây của Viện Nhân Tướng Thực Chứng đã chạm **240/240 cuốn** (`120` Á Đông · `120` Phương Tây · `1.493` chương · `2.130` trang A5 tại cặp `#120` — PR `#1895`/`#1906`), vượt xa mục tiêu ban đầu. Trong khi đó, nhánh gửi ảnh cũ ở `NhanTuongPanel.vue` (`POST /phan-tich-anh`) vẫn đẩy byte ảnh JPEG lên máy chủ khi người dùng chọn tệp ảnh.

## Quyết định
1. **Dừng mở thêm cặp sách dịch mới sau cặp `#120` (`240` ấn phẩm).** Hoàn tất xả sạch 2 PR cuối (`#1895` → `#1906`) và kiểm sống trên `kinhdich.online`.
2. **Dựng Phòng Tự Soi Tướng Mặt (Tam Đình / Ngũ Nhạc) – Chỉ Tay – Vân Tay chạy 100% cục bộ trên trình duyệt khách:**
   - **0 byte ảnh gửi hoặc lưu lên máy chủ**; không lưu ảnh dạng văn bản mã hóa, không trích điểm mốc hay dữ liệu nhận diện cá nhân.
   - Mọi bộ đệm pixel `<canvas>` bị ghi đè `0` và giải phóng ngay sau khi xuất kết quả hoặc khi người dùng bấm Xóa.
   - Tuân thủ tuyệt đối thứ bậc **Hình (`10%`) < Khí (`20%`) < Thần (`30%`) < Tâm & Ngôn hành (`40%`)** (ADR-0048) và cặp hình tượng kép thiên nhiên + đời sống hiện đại (ADR-0054).
3. **Xuất luận giải 3 tầng 2027 nối thẳng Trang Hội Tụ** thông qua cầu nối tạm trong `sessionStorage` của riêng tab đang mở (chỉ giữ chuỗi tóm tắt phi định danh ngắn, có nút **Xóa khỏi phiên** 1 chạm).

## Hệ quả & Kiểm chứng
- Khách trên iPhone/Android (kể cả khi trình duyệt nhúng chặn camera trực tiếp) vẫn dùng được Camera gốc điện thoại hoặc chế độ tự căn khung không cần ảnh.
- Kiểm thử đơn vị phải chứng minh: `0` lời gọi `fetch` mang ảnh/FormData, `zeroizeCanvasAndBuffer()` xóa sạch `Uint8ClampedArray` về `0`, `localMirrorBridge` lọc sạch mọi khóa/chuỗi nhạy cảm.

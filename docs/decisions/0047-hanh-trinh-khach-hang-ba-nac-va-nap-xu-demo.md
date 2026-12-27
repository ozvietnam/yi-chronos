# ADR-0047: Hành trình khách hàng 3 nấc (`Free → 19 xu → 99 xu + PDF`) và nạp xu QR Demo

- **Ngày:** 2026-12-27
- **Người/AI quyết:** CEO Anh Thắng chốt hướng, Tư lệnh `yi-chronos` thiết kế & triển khai
- **Trạng thái:** đã chốt (bản PR nhánh `agy/hanh-trinh-khach-hang`, chờ CEO duyệt gộp)

## Bối cảnh
Sau `ADR-0031`, người dùng mới vào `kinhdich.online` đã thấy ô nhập ngày sinh trên trang đầu, nhưng đóng vai khách xem thử vẫn gặp 5 điểm nghẽn lớn:
1. Chỉ cho nhập Dương lịch, giờ sinh không kèm canh giờ; menu đầu trang phơi 20+ mục chuyên môn.
2. Bấm xem xong thấy bàn cờ 12 cung và câu chữ học thuật trước khi biết tính cách, việc/tiền, tình cảm và năm nay của mình ra sao.
3. Không có bản đọc thử cá nhân hóa (`Preview`) và nhảy giá thẳng từ `0đ` lên `99 xu`.
4. Bài `99 xu` chưa có nút tải tệp `PDF` mang tên khách để lưu giữ.
5. Trên web chưa có nút nạp xu (khách mới chỉ có điểm danh `+10 xu/ngày`).

Đồng thời, khi đối chiếu thuật toán đổi lịch `core/lunar_calendar.py`, phát hiện lỗi dịch dấu `c1 -= a + b` từ JS sang Python làm lệch giờ Sóc tới ~43 phút, khiến năm `2023` bị nhận nhầm tháng nhuận `1` thay vì tháng nhuận `2`.

## Các phương án đã cân nhắc
- **A.** Giữ giao diện học thuật mặt tiền, chỉ thêm chú thích giải thích thuật ngữ.
- **B.** Gọi LLM ngay khi khách bấm xem để viết bản tóm tắt đời thường (tốn chi phí AI & dễ bịa/chậm 15–30s).
- **C. (Chọn)** Đảo thứ tự hiển thị ("Ngoài đời thường — Trong sách cổ"): rút tất định **4 thẻ kết quả đời thường tức thì** (`0đ` LLM, `< 0,5s`), thêm công tắc **Dương/Âm lịch**, phễu 3 nấc (`Miễn phí + đọc thử Phần 1 → Vận năm nay 19 xu → Sổ tay 99 xu + PDF`), và hộp nạp xu QR chế độ **Demo** kèm đầu chờ webhook `SePay`/`payOS` an toàn.

## Quyết định
1. **Cửa vào 1 chạm (`ONgaySinh.vue`, `App.vue`, `core/lunar_calendar.py`):**
   - Hỗ trợ cả Dương lịch và Âm lịch (gọi `GET /api/calendar-leap-month` + `POST /api/calendar-convert`, chặn ngày 30 tháng âm thiếu bằng `400`).
   - Sửa lỗi dấu trong `_new_moon` và lỗi cắt số âm `int(l / 2pi)` trong `_sun_longitude` của `core/lunar_calendar.py` (trước 2000 từng lệch nhiều năm tháng nhuận như 1990/1998 và Tết 1985/1998; sau sửa sai số giờ Sóc còn `+2..3 phút`, giữ đúng lịch Việt Nam UTC+7).
   - Giờ sinh kèm canh giờ (`0 giờ (Tý)`, `8 giờ (Thìn)`…).
   - Khách thường (`!isOwner`) chỉ thấy 3 nút chính (`Trang đầu · Hỏi chuyên gia · Sổ tay chuyên sâu`) và 1 menu gọn `Khám phá thêm`.
2. **4 thẻ kết quả đời thường tức thì (`engine/tinh_hoa/tom_tat_doi_thuong.py`, `BonTheKetQua.vue`):**
   - Đưa lên vị trí số 1 ngay sau khi bấm xem (`tom_tat_doi_thuong` gắn thêm vào `/api/tu-vi/3-layer/from-birth` nên tự động giữ quy tắc lùi giờ 1943–1975).
   - Bàn cờ 12 cung (`LaSoLuoi.vue`) và đối chiếu nguyên văn sách cổ (`MuoiHaiCung.vue`) nằm trong ngăn thu gọn ngay bên dưới.
3. **Phễu 3 nấc (`PheuMoKhoa.vue`, `engine/tu_vi/deep_reading_pdf.py`, `api/topup.py`):**
   - Giữ nguyên `XU_COST = {quick: 1, council: 5, deep: 99}` để đồng bộ `AppChat`; thêm `WEB_PACKAGE_XU["van_nam"] = 19`.
   - Gói `19 xu` (`POST /api/hermes/van-nam-nhanh`) lưu vĩnh viễn vào `van_nam_unlocks` (mở lại miễn phí), thiếu xu trả `402` bật thẳng hộp nạp QR.
   - Nút tải sách `PDF` (`GET /api/hermes/deep-reading/pdf`) xuất bằng `WeasyPrint`, thoát `HTML` chống XSS, kèm lời nhắc soi tâm (`Iron Rule #9`).
4. **Nạp xu QR Demo & đầu chờ thật (`engine/payments/topup.py`, `NapXuQrModal.vue`):**
   - Mặc định `YI_TOPUP_MODE=demo`: chủ trang (`owner`) thử không giới hạn; khách thường tối đa **1 lần gói 20 xu** (đủ thử mở Vận năm nay `19 xu`, chống lạm dụng gói `99 xu` đốt tiền LLM).
   - Sẵn sàng webhook `POST /api/webhooks/sepay` (kiểm `Apikey` bằng `hmac.compare_digest`) và `POST /api/webhooks/payos` (kiểm `HMAC-SHA256` theo chuẩn OZ `cong-thanh-toan.md`), chống cộng trùng bằng `xu_wallet.grant(..., ref=...)` và đẩy mã đơn lạ / lệch tiền vào `topup_reconcile`.
   - Lưu ý khi bật thu thật: ưu tiên kênh `payOS` riêng (hoặc đảm bảo tài khoản `SePay` đã nối ngân hàng trước khi đặt `YI_TOPUP_MODE=sepay`).

## Vì sao ⭐
Khách mới cảm nhận ngay giá trị trong 10 giây mà hệ thống **không tốn tiền LLM** và **không vi phạm nguyên tắc đọc đồng dạng** (mọi ý vẫn truy về căn cứ sách cổ ở lớp sau). Chế độ Demo kèm trần 1×20 xu giúp anh Thắng và khách thử trọn hành trình trả phí ngay lập tức mà không mở lỗ hổng đốt chi phí máy viết.

## Hệ quả
- **Được:** Luồng nhập hỗ trợ Âm lịch chuẩn; giảm ngợp mặt tiền; có nấc giá đệm `19 xu` và tài sản lưu giữ `PDF` cho `99 xu`; sửa tận gốc lỗi tháng nhuận `2023` trong lịch Việt.
- **Đánh đổi / Chờ kích hoạt thật:** Chế độ Demo chưa thu tiền thật. Khi bật thật, CEO/QT cần gắn biến môi trường trên máy chủ (`YI_TOPUP_MODE`, khóa webhook, thông tin tài khoản nhận tiền) — không bao giờ ghi khóa vào git.
- **Ảnh hưởng tới:** `core/lunar_calendar.py`, `api/main.py`, `api/topup.py`, `engine/tinh_hoa/tom_tat_doi_thuong.py`, `engine/tu_vi/deep_reading_pdf.py`, `engine/payments/topup.py`, `engine/xu_wallet.py`, `engine/buoc_di.py`, và các màn `ONgaySinh`, `TrangChu`, `App`, `BonTheKetQua`, `PheuMoKhoa`, `NapXuQrModal`, `WalletModal`, `DeepReadingPanel`.

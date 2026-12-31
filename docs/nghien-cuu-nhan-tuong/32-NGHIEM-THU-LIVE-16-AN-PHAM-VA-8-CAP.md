# Báo cáo 32 — Nghiệm thu trực tiếp `16/16` PDF (`9.947.227 B`), mục lục `149` chương & `8` cặp Đông–Tây trên `kinhdich.online`

> **Ngày kiểm chứng trực tiếp:** `2026-12-31` · Bản giao diện đang chạy: `assets/index-RJyjfoBl.js` → `NhanTuongPanel-BAZ2j4PS.js` (`last-modified: 10:43:54 GMT`, `no-cache`).

## 1. Xác minh trực tiếp `16/16` tệp PDF sống (`HTTP 200`, khớp tuyệt đối từng byte)

- **Tổng cộng:** **`16/16` ấn phẩm (`8` Á Đông · `8` Phương Tây)** = **`331` trang A5 · `9.947.227 / 9.947.227 B`** (`EXACT=True`, `ALL_OK=True`).
- Hai ấn phẩm mới nhất vừa lên sóng:
  - `#15` `nhan-tuong-nhan-vat-chi-pd` (*Lưu Thiệu — Nhân Vật Chí ~240 CN*, `#941` `732f816d0`): `HTTP 200`, **`351.939 B`**, `%PDF-`.
  - `#16` `nhan-tuong-francis-warner-1885-pd` (*Francis Warner, M.D., 1885*, `#943` `bf8fc79a2`): `HTTP 200`, **`202.961 B`**, `%PDF-`.

## 2. Xác minh cổng `GET /api/nhan-tuong/muc-luc-14-sach` (giữ URL tương thích ngược)

- `HTTP=200`, `X-Content-Type-Options: nosniff`
- `total_books=16`, `dong_books=8`, `tay_books=8`, `total_chapters_all=149`
- Quét toàn bộ **`149` chương**: **`0` rò thuật ngữ/mã kỹ thuật**.

## 3. Xác minh giao diện thật `390×844` (`final_step_216.png`)

- **Ảnh chụp xác thực máy chủ (`final_step_216.png`, kệ sách `ClassicalMonographShelf` 2 thẻ):**
  - Hiển thị rõ thẻ **`Mục lục sách cổ (Đông · Tây)`**, **`Tất cả (16 bộ · 149 chương)`**, **`Á Đông (8)`**, **`Phương Tây (8)`**.
  - Ô tìm hiển thị trọn vẹn **`"Tìm chương (vd: nụ cười, khí sắc...)"`** không cắt đuôi.
  - Câu trích *Cheiro* hiển thị tiếng Việt chuẩn mạch lạc (*"Hai nhánh song song: xem dáng bàn tay và xem đường chỉ tay. Nhánh thứ nhất bàn về hình dạng bàn tay, ngón tay và ảnh hưởng di truyền; nhánh thứ hai bàn về các đường nét trong lòng bàn tay."*), sạch `0` trộn Anh–Việt.
  - Nút `Tải sách PDF ↗` và `Xem nguyên bản ↗` rõ nét, không tràn ngang.
- **Ghi nhận kèm theo từ lượt duyệt trực tiếp:** `EastWestBridgeCard` đủ **`8` tab** (bấm **`Ba tầng & Phép thử`** hiện *Lưu Thiệu · Nhân Vật Chí (~240 CN)* và *Francis Warner, M.D. (London, 1885)*), `MythCheckQuiz` đủ **`6` câu** (`0/6`), kệ tải nhanh đủ **`16` liên kết PDF**, `0` tràn ngang, `0` lỗi console, `0` rò mã kỹ thuật.

# Báo Cáo Nghiệm Thu 57 — Đại Cột Mốc `240/240` Ấn Phẩm (`320` PR) & Phòng Tự Soi Cục Bộ (`ADR-0057`)

- **Ngày:** 2027-01-02
- **Trạng thái `main`:** Đã gộp PR `#1906` (`9a74a0627`) chốt **`240/240`** và PR `#1936` (`08df25dbe`) mở **Phòng Tự Soi cục bộ đợt 1**.
- **Tổng hợp PR:** `320` PR `decisions/0051` (`+8` PR `decisions/0050` = **`328` tổng PR Nhân Tướng**).

## 1. Đại cột mốc thư viện cổ tịch (`240/240` — DỪNG mở sách mới theo `decisions/0057`)

| Chỉ số đo trực tiếp trên `origin/main` (`9a74a0627`) | Giá trị |
|---|---:|
| Tổng ấn phẩm Nhân Tướng (`data/published/nhan-tuong-*.pdf`) | **`240`** (`120` Á Đông · `120` Phương Tây) |
| Tổng chương `index_12_tang.json` | **`1.493`** |
| Tổng trang A5 | **`2.130`** |
| Tổng dung lượng PDF | **`78.237.977 B`** |
| Tổng PDF nhúng trong Docker (`240` Nhân Tướng + `59` ngoài) | **`299`** |

8 cặp sách cuối (`#113 → #120`, hàng `225 → 240` trong [README.md](./README.md)):
- `#113` (`#1869` `5d79d7298`): *Tuân Tử · Nghiêu Vấn* & *Poincaré 1905*
- `#114` (`#1878` `9b3204dc8`): *Hoài Nam Tử · Tu Vụ Huấn* & *Ellen Key 1909*
- `#115` (`#1881` `7020e5c70`): *Quản Tử · Tâm Thuật Thượng* & *John Muir 1909 / ©1901*
- `#116` (`#1883` `00d11d745`): *Quản Tử · Tâm Thuật Hạ* & *Rousseau · Émile ©1892/1918*
- `#117` (`#1886` `db41baaf5`): *Hoài Nam Tử · Nguyên Đạo Huấn* & *Maria Montessori 1912 / orig. 1909* (9 tr A5)
- `#118` (`#1889` `1e5a468da`): *Lễ Ký · Kinh Giải* & *Friedrich Froebel 1887/1903*
- `#119` (`#1895` `bd1618151`): *Hoài Nam Tử · Thuyên Ngôn Huấn* & *Booker T. Washington 1904*
- `#120` (`#1906` `9a74a0627`): *Hoài Nam Tử · Thái Tộc Huấn* & *John Dewey 1909* (9 tr A5)

Đã hiệu chỉnh tiêu đề cột `README.md:7` từ `"Nguồn gốc trước 1912"` sang **`"Nguồn gốc phạm vi công cộng"`** cho khớp đúng các bản in/tái bản PD Hoa Kỳ trước 1929.

## 2. Chuyển trục sang Phòng Tự Soi cục bộ (`decisions/0057`) & Đóng P0 `[378-NT-PII-01]`

- **PR `#1936` (`08df25dbe`, ĐÃ GỘP):** Dựng `nhanTuongLocalAnalyzer.js`, `localMirrorBridge.js`, `LocalSelfMirrorStudio.vue`, thẻ `ht-local-mirror-bridge` trên `TrangHoiTuPanel.vue`, và `docs/decisions/0057-phong-tu-soi-cuc-bo-va-dung-mo-sach-sau-240.md`.
- **PR `#1945` (`1de7d3ab8`, ĐÃ GỘP):** Nối `<LocalSelfMirrorStudio>` vào `NhanTuongPanel.vue`, nối `@open-page="onOpenPage"` tại `App.vue:1009`, gỡ sạch luồng gửi ảnh cũ (`+96/-777` dòng, `0` `/phan-tich-anh`, `0` `FormData`).
- **PR `#1946` (`4253a38b3`, ĐÃ GỘP):** Kéo-thả cảm ứng Tam Đình/Ngũ Nhạc, hình nền bàn tay SVG, 3 mẫu vân tay SVG, `v-show` giữ ref kính lúp, nút sao chép tóm tắt & tải lịch 7 ngày `.ics`, đổi nhãn tab sang `"Phòng Tự Soi cục bộ (không gửi ảnh đi)"`, vá tương phản 3 đường chỉ tay trên cả 3 theme.
- **PR `#1953` (`45bf53d6e`, ĐÃ GỘP):** `POST /api/nhan-tuong/phan-tich-anh` ngừng đọc body và trả thẳng **`HTTP 410 Gone`** kèm `Cache-Control: no-store`, `X-Content-Type-Options: nosniff`, `local_only_mode: true` (`47/47` pytest xanh).
- **PR `#1966` (`cf76fb997`, ĐÃ GỘP):** Dọn khóa cũ (`max_image_bytes`, `supported_mimes`, `multipart_parser`) khỏi `GET /api/nhan-tuong/meta`, thêm `server_image_upload_enabled: false`, `local_only_mode: true`.
- **PR `#1995` (`edbc99eb1`, ĐÃ GỘP):** Thêm `min-height: 0;` cho ô kiểm trong `.lsm-check` (cố định `16×16 px`).
- **PR `#2000` (`8db6b85c3`, ĐÃ GỘP):** Thêm **Trạm 4 `Thanh Âm`** (đo cục bộ 5 giây qua Web Audio API, `0` lưu ghi âm) gộp vào Tầng 2 `Khí (20%)`.
- **PR `#2003` (`bf798e2fb`, ĐÃ GỘP):** Cầu nối 2 chiều từ Trang Hội Tụ quay thẳng về tab Phòng Tự Soi (`ht-bridge-chip`, ngăn gập `ht-bridge-habits`).
- **PR `#2004` (`37ad08a6d`, ĐÃ GỘP):** Nút **In / Lưu thẻ 2027 (PDF)** (`@media print` chữ `#1f1b16`/`#5c5347` trên nền giấy trắng) và bảng đánh dấu 3 bước tự rèn `0/3 → 3/3` trong RAM tab.
- **PR `#2009` (ĐÃ GỘP):** Ẩn thanh tiêu đề ngoài khi in từ Phòng Tự Soi (`is-local-mode`), rút gọn đoạn liệt kê 240 tên sách thành 1 dòng (`1.493 chương`), thêm nút **Đặt lại khung chuẩn** và chấm báo trạm đã thiết lập (`•`).
- **PR `#2014` (ĐÃ GỘP):** Cá nhân hóa báo cáo 3 tầng 2027 và lịch 7 ngày theo giọng nói, ánh sáng, góc máy và mẫu vân (giới hạn `<= 220` ký tự để cầu nối không cắt chữ).
- **PR `#2015` (ĐÃ GỘP):** Thu gọn 57 câu đọc cổ học vào ngăn `<details class="vrp-more">` đóng mặc định (giảm chiều cao Trạm 4 di động `390×844` từ **2.853 px → 1.519 px**).
- **PR `#2016` (ĐÃ GỘP):** Giới hạn thanh 120 thẻ Đông – Tây trên máy tính xuống **152 px** có cuộn mượt.
- **PR `#2033` (ĐÃ GỘP):** Thêm 3 kịch bản **Thử nhanh 1 chạm** không cần ảnh, điều hướng bàn phím 4 tab (`ArrowLeft`/`ArrowRight`/`Home`/`End`), dòng ngày xuất khi in (`.lsm-print-only`), đóng 2 P3 từ `#2014`/`#2015`.
- **PR `#2038` (ĐÃ GỘP):** Đưa nút **Đo nhịp giọng 5 giây** lên trên khung gợi ý câu đọc trong Trạm 4 và đóng 2 P3 từ `#2033`.
- **PR `#2046` (ĐÃ GỘP):** Đồng bộ viền tách nền chữ (`var(--read-bg-soft, #16110d)`) cho đủ 5 nhãn Ngũ Nhạc trên sơ đồ mặt SVG.

## 3. Nghiệm thu trực tiếp `https://kinhdich.online` (`index-BkcPGp-j.js`)

- **Dữ liệu thư viện:** `GET /api/nhan-tuong/muc-luc-14-sach` = **`240/240`** (`120Đ · 120T · 1.493ch`), SHA-256 `#233 → #240` khớp tuyệt đối.
- **Khóa bảo mật server:** `POST /api/nhan-tuong/phan-tich-anh` trả **`HTTP 410 Gone`** cho mọi loại body (rỗng, multipart, JSON lỗi); `GET /api/nhan-tuong/meta` trả `server_image_upload_enabled: false`, `local_only_mode: true`.
- **QA trình duyệt thật di động `390×844` & máy tính `1280×800`:**
  - `0` request tới `/phan-tich-anh`, `0` lỗi console, `0` từ kỹ thuật lộ mặt khách, `0` tràn ngang (`maxRight = 390 px`).
  - Ô kiểm đúng `16×16 px`; danh sách tự rèn đổi đúng `0/3 → 1/3`; nút **In / Lưu thẻ 2027 (PDF)** hiển thị rõ.
  - Trạm 4 di động giảm từ **`2.853 px` → `1.519 px`** (`-47%`); thanh 120 thẻ Đông – Tây máy tính gọn **`152 px`**.
  - 3 nút **Thử nhanh 1 chạm** xuất báo cáo ngay (`vân xoáy`), **Xóa sạch phiên** dọn sạch báo cáo và (trong Đợt 11) đặt lại toàn bộ chấm báo trạm về `0`.
  - Cầu nối 2 chiều **Trang Hội Tụ** (`.ht-bridge-chip`, `<details class="ht-bridge-habits">`, `Mở lại Phòng Tự Soi`) và điều hướng phím `ArrowLeft` hoạt động mượt.
- **Chờ VPS kéo bản Docker kế tiếp:** xác minh `#2038`, `#2046` và PR Đợt 11.

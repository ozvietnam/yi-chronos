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
- **PR `#1945` (`21eee3c87`, ĐẠT kiểm toán, đang chờ CI):** Nối `<LocalSelfMirrorStudio>` vào `NhanTuongPanel.vue`, nối `@open-page="onOpenPage"` tại `App.vue:1009`, gỡ sạch luồng gửi ảnh cũ (`+96/-777` dòng, `0` `/phan-tich-anh`, `0` `FormData`).
- **PR `#1946` (`752bd42e1`, ĐẠT kiểm toán, đang chờ CI):** Kéo-thả cảm ứng Tam Đình/Ngũ Nhạc (đã kiểm trình duyệt thật: `32% → 22%` không nhảy Ngũ Nhạc), hình nền bàn tay SVG, 3 mẫu vân tay SVG, `v-show` giữ ref kính lúp, nút sao chép tóm tắt & tải lịch 7 ngày `.ics`, đổi nhãn tab sang `"Phòng Tự Soi cục bộ (không gửi ảnh đi)"`, vá tương phản 3 đường chỉ tay & cỡ ô checkbox trên cả 3 theme.
- **PR `#1953` (`79310ec6d`, ĐẠT kiểm toán, đang chờ CI):** `POST /api/nhan-tuong/phan-tich-anh` ngừng đọc body và trả thẳng **`HTTP 410 Gone`** kèm `Cache-Control: no-store`, `X-Content-Type-Options: nosniff`, `local_only_mode: true` (`47/47` pytest xanh).

## 3. Ghi chú kiểm chứng & dọn dẹp tiếp theo

- **QA trình duyệt thật cục bộ (`http://127.0.0.1:4179/`):** Desktop `1280×800` & di động `390×844` (không tràn ngang, `faceStageBox.width = 286px`), đủ 3 giao diện (*Sơn mài hắc kim*, *Tống bản giấy dó*, *Đài quan tượng đêm*), cầu nối sang *Trang Hội Tụ 12 Môn* chạy cả khi backend tắt, `0` request tới `/phan-tich-anh`.
- **Còn chờ sau khi `#1945 → #1946 → #1953` lên sóng:** Xác minh live `https://kinhdich.online` đạt `240/240` (`#233 → #240` khớp SHA-256), `POST /api/nhan-tuong/phan-tich-anh` trả `410`, và tùy chọn dọn khóa cũ (`multipart_parser`, `max_image_bytes`, `supported_mimes`) trong `GET /api/nhan-tuong/meta` (`P3-1` từ `#1953`).

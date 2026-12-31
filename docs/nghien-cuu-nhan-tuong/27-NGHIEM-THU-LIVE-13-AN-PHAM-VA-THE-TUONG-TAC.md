# Báo cáo 27 — Nghiệm thu trực tiếp trên `kinhdich.online` (`13/13` PDF · `85/85` PR)

> **Thời điểm đo:** `2026-12-31` (`main` @ `9370b7d28` sau khi gộp PR `#838`). Toàn bộ `13/13` ấn phẩm công cộng trước năm `1912` (**`304` trang A5 · `9.088.760 B` · `131` chuyên khảo**) đã lên sóng và khớp **chính xác từng byte** trên máy chủ thật.

## 1. Đối chiếu trực tiếp `13/13` tệp PDF sống (`GET /export-pdf`)

| # | Mã sách (`book_id`) | HTTP | Dung lượng thực (`B`) | Khớp gốc |
|---:|---|---:|---:|:---:|
| 1 | `nhan-tuong-linh-khu-ngu-sac-pd` | 200 | 432.303 | ✅ |
| 2 | `nhan-tuong-bang-giam-tam-tuong-tuan-tu` | 200 | 1.454.874 | ✅ |
| 3 | `nhan-tuong-ma-y-toan-bien-thai-thanh` | 200 | 1.479.716 | ✅ |
| 4 | `nhan-tuong-ngoc-quan-chieu-than-cuc-pd` | 200 | 1.359.830 | ✅ |
| 5 | `nhan-tuong-nguyet-ba-dong-trung-ky-pd` | 200 | 795.116 | ✅ |
| 6 | `nhan-tuong-nhan-luan-dai-thong-phu-pd` | 200 | 472.755 | ✅ |
| 7 | `nhan-tuong-than-tuong-thiet-quan-dao-hua-phu` | 200 | 1.083.396 | ✅ |
| 8 | `nhan-tuong-tay-phuong-cheiro-galton` | 200 | 255.927 | ✅ |
| 9 | `nhan-tuong-darwin-bieu-cam-1872-pd` | 200 | 423.898 | ✅ |
| 10 | `nhan-tuong-charles-bell-giai-phau-1844-pd` | 200 | 363.953 | ✅ |
| 11 | `nhan-tuong-lavater-pocket-1817-pd` | 200 | 315.393 | ✅ |
| 12 | `nhan-tuong-mantegazza-1890-pd` | 200 | 354.706 | ✅ |
| 13 | `nhan-tuong-william-james-1890-pd` | 200 | 296.893 | ✅ |
| **Tổng** | **13 ấn phẩm (7 Á Đông + 6 Phương Tây)** | **13/13** | **9.088.760** | **100%** |

## 2. Xác minh gói giao diện & cổng phân tích sống

- **Gói giao diện đang chạy:** `index-CW2le0Zw.js` → `NhanTuongPanel-DA_CdOBl.js` (trang chủ gửi cờ `Cache-Control: no-cache, must-revalidate`).
  - Đã hiện diện `SelfieDistanceLens` (*"Vì sao ảnh chụp gần làm lệch tỷ lệ mũi"* — `2` vị trí) và nhãn nút chính mới **`Phân tích: Hình < Khí < Thần < Tâm`** (giữ 1 dòng trên màn hẹp `390px`).
  - **`0` lỗi lọt thuật ngữ cũ:** `t_now`, `card-nt-`, `Iron Rule`, `Zero-Storage`, `Cheirognomy`, `Cheiromancy`, `FACS trung tính`, `vector PII` đều bằng `0`.
- **Cổng phân tích (`POST /api/nhan-tuong/phan-tich`):** cả bản mẫu lẫn bản chọn đủ 4 kênh đạt **`0` lỗi lọt** trên toàn bộ trường văn bản hiển thị.
- **Chuỗi PR gộp gần nhất (mốc `85/85`):** `#759` (`10/10` PDF), `#784` (`SelfieDistanceLens` + gọn nút `390px`), `#785` (*Mantegazza 1890*), `#788` (Báo cáo `24` `2D:4D`), `#794` (*Linh Khu*), `#805` (`12/12` PDF), `#806` (`FingerRatioExplorer`), `#823` (*William James 1890*), `#838` (gắn `FingerRatioExplorer` + `13/13` PDF = `304` trang A5).

## 3. Hạng mục còn chờ nghiệm thu tiếp

- Chờ gói `NhanTuongPanel` chứa `FingerRatioExplorer` (`#838`) lên sóng hoàn tất sau lượt dựng máy chủ kế tiếp.
- Kiểm tra trực quan bằng trình duyệt di động `390×844` (trượt `SelfieDistanceLens` `30→150 cm`, mở `FingerRatioExplorer`, xác nhận nút vàng `1` dòng) đang tạm hoãn do tác nhân trình duyệt chạm hạn mức tài khoản phụ (sẽ mở lại ngay khi đặt lại hạn mức).

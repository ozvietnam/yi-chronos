# Báo cáo 25 — Nghiệm thu trọn bộ 12 ấn phẩm Đông–Tây (`271` tr A5 · `8.791.867 B` · `125` chuyên khảo)

> **Cột mốc:** Viện Nhân Tướng Thực Chứng (`decisions/0051`) hoàn tất bộ **12/12 ấn phẩm phạm vi công cộng trước năm 1912** (**`7` kinh điển Á Đông + `5` tác phẩm khoa học & phản biện phương Tây 1817–1900**), đồng bộ `Dockerfile`, `restored_books.py`, `NhanTuongPanel.vue`, `nhanTuongShare.js` và các cổng kiểm thử tự động.

## 1. Bảng kê đối chiếu trực tiếp từ 12 `manifest.json` & PDF xuất bản

| # | Ấn phẩm (`data/published/`) | Khối văn hóa | Trang A5 | Byte | Mục `index_12_tang.json` |
|---:|---|---|---:|---:|---:|
| 1 | `nhan-tuong-linh-khu-ngu-sac-v1.0.pdf` | Á Đông (Chiến Quốc–Hán) | 9 | 432.303 | 6 |
| 2 | `nhan-tuong-bang-giam-co-dien-v1.0.pdf` | Á Đông | 34 | 1.454.874 | 10 |
| 3 | `nhan-tuong-ma-y-thai-thanh-v1.0.pdf` | Á Đông | 78 | 1.479.716 | 7 |
| 4 | `nhan-tuong-ngoc-quan-chieu-than-cuc-v1.0.pdf` | Á Đông (Tứ Khố) | 27 | 1.359.830 | 12 |
| 5 | `nhan-tuong-nguyet-ba-dong-trung-ky-v1.0.pdf` | Á Đông (Tứ Khố) | 13 | 795.116 | 10 |
| 6 | `nhan-tuong-nhan-luan-dai-thong-phu-v1.0.pdf` | Á Đông (Tứ Khố) | 10 | 472.755 | 10 |
| 7 | `nhan-tuong-thiet-quan-dao-hua-phu-v1.0.pdf` | Á Đông | 28 | 1.083.396 | 20 |
| 8 | `nhan-tuong-cheiro-galton-thuc-chung-v1.0.pdf` | Phương Tây (1892/1900) | 28 | 255.927 | 18 |
| 9 | `nhan-tuong-darwin-bieu-cam-1872-v1.0.pdf` | Phương Tây (1872/1899) | 13 | 423.898 | 10 |
| 10 | `nhan-tuong-charles-bell-giai-phau-1844-v1.0.pdf` | Phương Tây (1844/1893) | 11 | 363.953 | 8 |
| 11 | `nhan-tuong-lavater-pocket-1817-v1.0.pdf` | Phương Tây (1817) | 9 | 315.393 | 6 |
| 12 | `nhan-tuong-mantegazza-1890-v1.0.pdf` | Phương Tây (1890) | 11 | 354.706 | 8 |
| **Tổng** | **12 ấn phẩm A5 nhúng Docker** | **7 Á Đông + 5 Phương Tây** | **271** | **8.791.867** | **125** |

## 2. Hoàn thiện trải nghiệm & kiểm định trong chuỗi Đợt 84–88

- **Đợt 84 (`#784`):** Gắn `<SelfieDistanceLens />` mặc định đóng dưới Kênh (a), đóng 2 góp ý nhỏ của `#764` (`viewBox 136×128`, `:focus-visible`), gọt nút vàng `Phân tích: Hình < Khí < Thần < Tâm` vừa 1 dòng ở `390px`, thêm quét từ miệt thị thế kỷ XIX trên `index_12_tang.json` sách `#9–#10`.
- **Đợt 85 (`#785`):** Xuất bản *Paolo Mantegazza — Biểu cảm & Thực chứng (1890)* (`11` tr A5, `8` chuyên khảo, loại bỏ Ch. XVIII, XXI–XXIII và Phụ lục).
- **Đợt 86 (`#788`):** Lab tái lập `2D:4D` & chỉ tay cơ học (`OVL = 86,11%–81,81%`, suy giảm tự đo `√0,46 = 0,6782`, báo cáo `24`).
- **Đợt 87 (`#794`):** Xuất bản *Hoàng Đế Nội Kinh — Linh Khu* (`9` tr A5, `6` đoạn cốt lõi từ 5 thiên gốc truy nguyên *Minh Đường · Khuyết · Đình · Phiên · Tế · Ngũ Quan · Thần*).
- **Đợt 88:** Nối trọn bộ **12/12** ấn phẩm vào API thư viện, `28` PDF Docker, thẻ tải nhanh `NhanTuongPanel.vue`, `nhanTuongShare.js` và tổng mục lục `README.md`.

## 3. Khóa đạo đức & bảo mật

Cả 12/12 ấn phẩm đều xác thực `public_domain = true`, `0` mã máy rò vào phần đọc, `0` từ miệt thị sắc tộc thế kỷ XIX, `0` phán đoán y khoa/tuổi thọ, và giữ vững thứ bậc **`Hình < Khí < Thần < Tâm`**.

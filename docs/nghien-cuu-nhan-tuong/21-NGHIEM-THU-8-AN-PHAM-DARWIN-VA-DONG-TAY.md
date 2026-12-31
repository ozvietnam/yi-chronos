# 21 · Nghiệm thu bộ 8 ấn phẩm PD (Đông – Tây), gợi ý đọc 5 giây & cầu nối thực chứng

> **Phạm vi:** Tổng kết 6 đợt đã gộp (`#699`, `#707`, `#711`, `#718`, `#719`, `#721` — cán mốc **70/70 PR** theo định hướng `decisions/0051`) cùng đợt nối danh mục thứ 8 (*Charles Darwin 1872*) và thẻ tương tác `EastWestBridgeCard`. Tổng bộ sách cổ Nhân Tướng đạt **8/8 tệp PDF A5 nhúng sẵn** (**255 trang**, **7.325.542 byte**) và **97 chuyên khảo `index_12_tang.json`**.

## 1. Các đợt đã gộp lên `main`

| PR | Merge SHA | Ngày (UTC) | Nội dung chính |
|---|---|---|---|
| `#699` | `23e7b7039` | 2026-12-31T01:21:00Z | Biên soạn ấn phẩm PD thứ 7 *Nguyệt Ba Đỗng Trung Ký — Khâm Định Tứ Khố Toàn Thư* (13 tr A5, 795.116 B, 10 chương sạch `SKchar`) |
| `#707` | `62d91769c` | 2026-12-31T01:22:43Z | Thêm `VoiceReadingPrompts.vue`: 3 câu đọc mẫu bình tĩnh 5 giây cạnh nút đo giọng ở cả 2 chế độ (WCAG AA `6.13:1 → 18.02:1`) |
| `#711` | `9c6dfb493` | 2026-12-31T01:29:15Z | Báo cáo nghiệm thu 20 & đóng trọn 2 ghi chú P2 của `#692`/`#695` |
| `#718` | `04d18e723` | 2026-12-31T01:40:42Z | Nối ấn phẩm thứ 7 vào `restored_books.py`, bộ kiểm đóng gói Docker (`11 → 12` PDF), `strata12` và giao diện |
| `#721` | `c5c7334c2` | 2026-12-31T01:43:50Z | Tạo thẻ tương tác `EastWestBridgeCard.vue` đối chiếu 4 cặp Đông–Tây (WCAG AA `5.45:1 → 18.02:1`) |
| `#719` | `8fe58e9ab` | 2026-12-31T01:44:32Z | Biên soạn ấn phẩm khoa học PD thứ 8 *Charles Darwin — Biểu cảm Cảm xúc ở Người (1872)* (13 tr A5, 423.928 B, 10 chuyên khảo, lọc sạch nhãn thực dân thế kỷ XIX) |

## 2. Số đo thực tế 8 ấn phẩm PDF & 97 chuyên khảo trên `origin/main`

| Ấn phẩm PDF (`data/published/`) | Số trang A5 | Dung lượng (B) | Gói `index_12_tang.json` | Số chuyên khảo |
|---|---:|---:|---|---:|
| `nhan-tuong-bang-giam-co-dien-v1.0.pdf` | 34 | 1.454.874 | `nhan-tuong-bang-giam-tam-tuong-tuan-tu` | 10 |
| `nhan-tuong-ma-y-thai-thanh-v1.0.pdf` | 78 | 1.479.716 | `nhan-tuong-ma-y-toan-bien-thai-thanh` | 7 |
| `nhan-tuong-ngoc-quan-chieu-than-cuc-v1.0.pdf` | 27 | 1.359.830 | `nhan-tuong-ngoc-quan-chieu-than-cuc-pd` | 12 |
| `nhan-tuong-nguyet-ba-dong-trung-ky-v1.0.pdf` | 13 | 795.116 | `nhan-tuong-nguyet-ba-dong-trung-ky-pd` | 10 |
| `nhan-tuong-nhan-luan-dai-thong-phu-v1.0.pdf` | 34 | 472.755 | `nhan-tuong-nhan-luan-dai-thong-phu-pd` | 10 |
| `nhan-tuong-thiet-quan-dao-hua-phu-v1.0.pdf` | 28 | 1.083.396 | `nhan-tuong-than-tuong-thiet-quan-dao-hua-phu` | 20 |
| `nhan-tuong-cheiro-galton-thuc-chung-v1.0.pdf` | 28 | 255.927 | `nhan-tuong-tay-phuong-cheiro-galton` | 18 |
| `nhan-tuong-darwin-bieu-cam-1872-v1.0.pdf` | 13 | 423.928 | `nhan-tuong-darwin-bieu-cam-1872-pd` | 10 |
| **Tổng cộng (8/8 ấn phẩm)** | **255** | **7.325.542** | **8/8 gói `strata12-v1`** | **97** |

> Số đo lấy trực tiếp từ `origin/main` (`8fe58e9ab`). Trong đợt kiểm toán `#719` vòng 1 đã bắt được và cắt sạch nhãn sắc tộc cũ thế kỷ XIX (`Hindoos`/`Kafirs`) trong Chương 7 bản gốc trước khi gộp vòng 2.

## 3. Tích hợp đợt 77 & theo dõi tiếp

- Đã nối *Charles Darwin (1872)* vào `restored_books.py`, `test_published_pdf_embedded.py` (`12 → 13` PDF nhúng sẵn), `test_nhan_tuong_pack_12tang.py`, `test_unified_library_catalog.py` (`test_all_eight_...`), `NhanTuongPanel.vue`/`.test.js` (`8` liên kết PDF nhanh) và `nhanTuongShare.js`.
- Đã gắn `<EastWestBridgeCard />` thu gọn gọn gàng ngay bên dưới `NguNhacTuDocGuide` để giữ bố cục di động `390×844` thoáng sạch.
- Theo dõi triển khai sống: hàng đợi `deploy.yml` trên `main` hiện liên tiếp bị hủy trung gian do các PR song song gộp dồn; ngay khi nhịp triển khai ổn định sẽ đối soát đủ bộ PDF và `VoiceReadingPrompts`/`EastWestBridgeCard` trực tiếp trên `https://kinhdich.online`.

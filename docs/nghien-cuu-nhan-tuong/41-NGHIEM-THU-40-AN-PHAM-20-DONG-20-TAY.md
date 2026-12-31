# Báo cáo 41 — Nghiệm thu mốc **`40/40` ấn phẩm** (`20` Đông · `20` Tây · `523` tr A5 · `16.300.139 B` · `293` chương)

> **Nguyên tắc nền tảng:** `Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành`. Toàn bộ số liệu và mã gộp dưới đây được đối chiếu trực tiếp trên nhánh chính `origin/main` (`776f46f42`) và kiểm chứng trực tuyến trên **`https://kinhdich.online`** (ngày 01/01/2027).

## 1. Tổng hợp quy mô kệ sách `40/40` đã nối đồng bộ

| Chỉ số | Mốc `36/36` (Báo cáo 40) | Mốc `40/40` hiện tại | Biến động |
|---|---:|---:|---:|
| Số ấn phẩm đã nối đầy đủ | 36 (`18` Đông · `18` Tây) | **40 (`20` Đông · `20` Tây)** | +4 (+2 cặp) |
| Tổng trang A5 PDF (`fitz`) | 491 | **523** | +32 tr A5 |
| Tổng dung lượng PDF thật | 15.295.543 B | **16.300.139 B** (`15,55 MiB`) | +1.004.596 B |
| Tổng chương chuyên khảo | 269 | **293** | +24 chương |
| Cặp đối chiếu Đông–Tây | 18 | **20** (`EastWestBridgeCard.vue`) | +2 cặp |
| Câu tự kiểm nhanh (`MythCheckQuiz.vue`) | 26 (`2×13`) | **30 (`2×15`, nút chạm `44px`)** | +4 câu |
| Câu đọc mẫu 5 giây (`VoiceReadingPrompts.vue`) | 5 | **7** (kèm nhịp SVG 5 giây) | +2 câu |
| Tổng PDF nhúng tường minh trong `Dockerfile` | 95 (gồm `#37`) | **98** (`0` glob) | +3 PDF |

- **Đã xác minh trực tuyến (`https://kinhdich.online`):** `GET /api/nhan-tuong/muc-luc-14-sach` đang trả `36/18/18/269`, **`36/36` PDF khớp từng byte (`15.295.543 B`)** cùng `#37` (*Lễ Ký · Đại Học*, `304.113 B`) và `#38` (*Joseph Jastrow 1900*, `197.273 B`) — tổng **`38` PDF** đã hiện diện trực tuyến trước lượt triển khai `#1216`/`#1220`/`#1222`. Gói `NhanTuongPanel-DPHMVwI_.js` (`182.509 B`) đã xác nhận **0 vết rò rỉ** mã máy hay thuật ngữ nội bộ.

## 2. Chuỗi PR vừa gộp (mốc **177/177** `decisions/0051` · **185** tổng)

| Đợt | PR / Commit | Nội dung |
|---:|---|---|
| 171b | `#1193` (`6ad0e10b1`) | Đồng bộ nút chạm `44px`, `:focus-visible` và giảm chuyển động cho 6 thẻ tương tác còn lại. |
| 173 | `#1203` (`9d39411a4`) | Thêm **#38 *Joseph Jastrow (1900) · Thực Chứng & Hoài Nghi*** (`8 tr A5`, `197.273 B`, `6` chương; khép cặp #19 · `96` PDF). |
| 174 | `#1211` (`4389340b7`) | Thêm **#39 *Mạnh Tử · Dưỡng Khí & Bất Động Tâm*** (`8 tr A5`, `302.567 B`, `6` chương; mở cặp #20 · `97` PDF). |
| 175 | `#1216` (`20e34c8cb`) | Thêm **#40 *Hippocrates · Khí Sắc (1849)*** (`8 tr A5`, `200.643 B`, `6` chương; khép cặp #20 · **`98` PDF**). |
| 176 | `#1200` (`960476ad0`) | Kiểm tỷ lệ tăng tuyến tính `O(n)` với `best-of-3` chống báo động giả CI ở phép đo `ReDoS`. |
| 177 | `#1206` (`e70c5dfcc`) | Báo cáo nghiệm thu 40 mốc `36/36` ấn phẩm (`18Đ + 18T · 491 tr A5 · 269 chương`). |
| 178 | `#1208` (`6e0f00b27`) | Tách `pdfCatalog.js`, thêm thanh lọc *Tất cả / Á Đông / Phương Tây* & ô tìm kiếm trên kệ PDF. |
| 179 | `#1210` (`f7e541f1f`) | Thêm sơ đồ nhịp thở giọng đọc SVG 5 giây và 2 câu đọc mẫu (*Trung Dung*, *Quản Tử*; `5 → 7`). |
| 180 | `#1215` (`c2a5f1a60`) | Hàm dùng chung `foldVi.js` tìm kiếm tiếng Việt không dấu (gồm `đ/Đ → d`) cho kệ PDF & thư viện chương. |
| 182 | `#1220` (`0dc9b47b5`) | Mở rộng `MythCheckQuiz.vue` `26 → 30` câu (`2×15`) phủ kín cặp #19–#20. |
| 183 | `#1222` (`776f46f42`) | Nối đồng bộ **40/40** ấn phẩm (`20` Đông · `20` Tây · `523 tr A5` · `293` chương · `20` cặp) trên API, thư viện & giao diện. |

## 3. Lộ trình kế tiếp (`40/40 → 44/44`)

- Đang chờ kiểm tự động (đều đã kiểm toán **ĐẠT 0/0/0**): `#1223` (nâng tương phản thanh nghỉ `VoiceReadingPrompts.vue` `0.7 → 0.85`) và `#1226` (ấn phẩm **#41 *Lễ Ký · Khúc Lễ Thượng***, `8 tr A5`, `314.506 B`, `6` chương · **`99` PDF**).
- Đã biên soạn và kiểm thị giác xong cục bộ (chờ lần lượt mở PR giữ trần `<= 5` PR mở):
  - **#42** *Michel de Montaigne (1580 / 1877) · Diện Mạo* (`8 tr A5`, `241.566 B`, `6` chương; khép cặp #21).
  - **#43** *Luận Ngữ · Hương Đảng Đệ Thập* (`8 tr A5`, `311.351 B`, `6` chương; mở cặp #22).
  - **#44** *Francis Bacon (1625 / 1909) · Hài Hòa* (`8 tr A5`, `243.265 B`, `6` chương; khép cặp #22).

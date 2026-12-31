# Báo cáo 40 — Nghiệm thu mốc **`36/36` ấn phẩm** (`18` Đông · `18` Tây · `491` tr A5 · `15.295.543 B` · `269` chương)

> **Nguyên tắc nền tảng:** `Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành`. Toàn bộ số liệu và mã gộp dưới đây được đối chiếu trực tiếp trên nhánh chính `origin/main` và máy chủ sống **`https://kinhdich.online`** (ngày 01/01/2027).

## 1. Tổng hợp quy mô kệ sách `36/36` đã nối đồng bộ

| Chỉ số | Mốc `30/30` (Báo cáo 38) | Mốc `36/36` hiện tại | Biến động |
|---|---:|---:|---:|
| Số ấn phẩm đã nối đầy đủ | 30 (`15` Đông · `15` Tây) | **36 (`18` Đông · `18` Tây)** | +6 (+3 cặp) |
| Tổng trang A5 PDF (`fitz`) | 443 | **491** | +48 tr A5 |
| Tổng dung lượng PDF thật | 13.735.586 B | **15.295.543 B** (`14,59 MiB`) | +1.559.957 B |
| Tổng chương chuyên khảo | 233 | **269** | +36 chương |
| Cặp đối chiếu Đông–Tây | 15 | **18** (`EastWestBridgeCard.vue`) | +3 cặp |
| Câu tự kiểm nhanh (`MythCheckQuiz.vue`) | 20 (`2×10`) | **26 (`2×13`, nút chạm `44px`)** | +6 câu |
| Tổng PDF nhúng tường minh trong `Dockerfile` | 89 | **95** (gồm sẵn **#37**) | +6 PDF |

- **Đã xác minh trực tuyến sớm (`https://kinhdich.online`):** **`34` PDF khớp từng byte** (`30/30` bộ cũ = `13.735.586 B` cùng `#31` *Tuân Tử* `336.567 B`, `#32` *Carpenter 1881* `197.275 B`, `#33` *Hoài Nam Tử* `318.524 B`, `#35` *Trung Dung* `313.932 B`). Bộ `#34`, `#36`, `#37` cùng gói nối `36/36` sẽ lên sống ở lượt triển khai kế tiếp.

## 2. Chuỗi PR vừa gộp (mốc **166/166** `decisions/0051` · **174** tổng)

| Đợt | PR / Commit | Nội dung |
|---:|---|---|
| 158 | `#1156` (`b434952ea`) | Thêm **#31 *Tuân Tử · Tu Thân*** (`8 tr A5`, `336.567 B`, `6` chương; mở cặp #16). |
| 159 | `#1157` (`0f90a1baa`) | Thêm **#32 *William B. Carpenter (1881) · Sinh Lý Tinh Thần*** (`8 tr A5`, `197.275 B`, `6` chương; khép cặp #16). |
| 162 | `#1164` (`e8ca03d66`) | Thêm **#33 *Hoài Nam Tử · Tinh Thần*** (`8 tr A5`, `318.524 B`, `6` chương; mở cặp #17). |
| 163 | `#1165` (`318c5260c`) | Thêm **#34 *Charles S. Sherrington (1906) · Thần Kinh Tích Hợp*** (`8 tr A5`, `196.910 B`, `6` chương; khép cặp #17). |
| 165 | `#1172` (`2d9e0e63d`) | Thêm **#35 *Lễ Ký · Trung Dung*** (`8 tr A5`, `313.932 B`, `6` chương; mở cặp #18). |
| 166 | `#1173` (`634299a44`) | Thêm **#36 *Wilhelm Wundt (1902) · Tâm Lý Học Cảm Xúc*** (`8 tr A5`, `196.749 B`, `6` chương; khép cặp #18 · `94` PDF). |
| 168 | `#1179` (`56a352636`) | Đồng bộ vùng chạm di động `44px` cho 5 thẻ tương tác Nhân Tướng. |
| 169 | `#1187` (`db24a9234`) | Thanh thẻ cuộn ngang trên di động `<= 640px` & khóa test `44px` cho `EastWestBridgeCard.vue`. |
| 170 | `#1190` (`ea4bfa3f1`) | Mở rộng `MythCheckQuiz.vue` `20 → 26` câu (`2×13`) phủ kín cặp #16–#18, thêm `min-height: 44px` & `:focus-visible`. |
| 171 | `#1198` (`37a0f9ae8`) | Nối đồng bộ **36/36** ấn phẩm (`18` Đông · `18` Tây · `491 tr A5` · `269` chương · `18` cặp) trên API, thư viện & giao diện. |
| 172 | `#1195` (`cace64736`) | Thêm **#37 *Lễ Ký · Đại Học*** (`8 tr A5`, `304.113 B`, `6` chương; mở cặp #19 · **`95` PDF** toàn kho). |

## 3. Lộ trình kế tiếp (`36/36 → 40/40`)

- Đang hoàn tất gộp kiểm toán **ĐẠT (0/0/0)**: `#1193` (đồng bộ `44px` / `:focus-visible` / `reduced-motion` cho 6 thẻ tương tác còn lại), `#1200` (kiểm tỷ lệ tuyến tính `O(n)` chống báo động giả CI ở phép đo `ReDoS`).
- Tiếp nối chuỗi **20 cặp Đông–Tây (`40/40` ấn phẩm)**:
  - `#38` *Joseph Jastrow (1900) · Thực Chứng & Hoài Nghi* (khép cặp #19 cùng *Lễ Ký · Đại Học*).
  - `#39` *Mạnh Tử · Dưỡng Khí & Bất Động Tâm* (mở cặp #20).
  - `#40` *Hippocrates · Khí Sắc* (Francis Adams dịch, 1849 — khép cặp #20).

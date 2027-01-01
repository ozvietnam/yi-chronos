# Báo cáo 45 — Nghiệm thu mốc **`72/72` ấn phẩm** (`36` Đông · `36` Tây · `779` tr A5 · `25.927.245 B` · `485` chương)

> **Nguyên tắc nền tảng:** `Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành`. Toàn bộ số liệu và mã gộp dưới đây được đối chiếu trực tiếp trên nhánh chính `origin/main` (`a2a6fc2d5`) và trạng thái triển khai **`https://kinhdich.online`** (ngày 01/01/2027).

## 1. Tổng hợp quy mô kệ sách `72/72` đã nối đồng bộ

| Chỉ số | Mốc `68/68` (Báo cáo 44) | Mốc `72/72` hiện tại | Biến động |
|---|---:|---:|---:|
| Số ấn phẩm đã nối đầy đủ | 68 (`34` Đông · `34` Tây) | **72 (`36` Đông · `36` Tây)** | +4 (+2 cặp) |
| Tổng trang A5 PDF (`fitz`) | 747 | **779** | +32 tr A5 |
| Tổng dung lượng PDF thật | 24.574.466 B | **25.927.245 B** (`24,73 MiB`) | +1.352.779 B |
| Tổng chương chuyên khảo | 461 | **485** | +24 chương |
| Cặp đối chiếu Đông–Tây | 34 | **36** (`EastWestBridgeCard.vue`, tìm không dấu + vòng lặp) | +2 cặp |
| Câu tự kiểm nhanh (`MythCheckQuiz.vue`) | 50 (`2×25`) | **58** (`2×29`, đang mở `#1331` → `62`) | +8 câu |
| Câu đọc mẫu 5 giây (`VoiceReadingPrompts.vue`) | 14 | **20** (thêm *Plutarch*, *Locke*, *Pascal*, *Đạo Đức Kinh*, *Thoreau*, *Lubbock*) | +6 câu |
| Tổng PDF nhúng tường minh trong `Dockerfile` | 126 | **131** (`1 + 24 + 65 + 41`, `0` glob; tính thêm 1 PDF dự án khác trên `main`) | +5 PDF |

- **Xác minh trực tuyến (`https://kinhdich.online`):** **`68/68` ấn phẩm (`#1–#68`)** đã xác minh **`HTTP 200` khớp từng byte** (`24.574.466 B`), mục lục trực tuyến `68/34Đ/34T/461`, tệp giao diện `NhanTuongPanel-DE1Bq23l.js` (`Samuel Smiles: 3`, `Blaise Pascal: 3`, `461 chương: 1`, **`0`** chỗ rò mã máy `t_now`/`Iron Rule`/`Zero-Storage`/`card-nt-`/`Cheirognomy`/`FACS`). Bản `a2a6fc2d5` (`72/72` + `20` câu đọc mẫu) tiếp nối qua Coolify.

## 2. Bốn ấn phẩm bổ sung từ `68/68 → 72/72` (cặp `#35` → `#36`)

| # | Ấn phẩm (`data/published/`) | Nguồn gốc trước 1912 | Trang A5 | Byte | Gói `index_12_tang.json` | Chương |
|---:|---|---|---:|---:|---|---:|
| 69 | `nhan-tuong-dao-duc-kinh-v1.0.pdf` | *Đạo Đức Kinh · Bản Vương Bật* (Wikisource) | 8 | 331.260 | `nhan-tuong-dao-duc-kinh-pd` | 6 |
| 70 | `nhan-tuong-thoreau-walden-1882-v1.0.pdf` | *Henry David Thoreau · Walden* (Houghton Mifflin, 1882) | 8 | 356.849 | `nhan-tuong-thoreau-walden-1882-pd` | 6 |
| 71 | `nhan-tuong-hieu-kinh-v1.0.pdf` | *Cổ Văn Hiếu Kinh Khổng Thị Truyện* (Tứ Khố, Wikisource) | 8 | 350.892 | `nhan-tuong-hieu-kinh-pd` | 6 |
| 72 | `nhan-tuong-lubbock-pleasures-1896-v1.0.pdf` | *Sir John Lubbock · The Pleasures of Life* (I: 1896 / II: 1895) | 8 | 313.778 | `nhan-tuong-lubbock-pleasures-1896-pd` | 6 |

## 3. Chuỗi PR vừa gộp (mốc **212/212** `decisions/0051` · **220** tổng)

| PR / Commit | Nội dung |
|---|---|
| `#1323` (`627545a34`) | Mở rộng `MythCheckQuiz.vue` `50 → 58` câu (`2×29`, phủ kín 34 cặp) & chỉnh chú thích `pdfCatalog.js:1`. |
| `#1324` (`f7bfe48f2`) | Mở rộng `VoiceReadingPrompts.vue` `14 → 17` câu (*Plutarch*, *John Locke*, *Blaise Pascal*). |
| `#1325` (`8d1911514`) | Báo cáo 44 nghiệm thu mốc `68/68` (`34Đ · 34T · 747 tr A5 · 461 chương`). |
| `#1330` | Bổ sung cặp **`#35–#36`** và nối trọn **`72/72`** (`36Đ · 36T · 779 tr A5 · 25.927.245 B · 485 chương · 36 cặp · 131 PDF`). |
| `#1332` (`a2a6fc2d5`) | Mở rộng `VoiceReadingPrompts.vue` `17 → 20` câu (*Đạo Đức Kinh*, *Thoreau 1882*, *Lubbock 1895–1896*). |

## 4. Đang mở PR & lộ trình tiếp theo

- **`#1331` (`agy/dot228-quiz-62`):** đã đạt kiểm toán **`0 P0 · 0 P1 · 0 P2`**, mở rộng `MythCheckQuiz.vue` **`58 → 62`** câu (`2×31`, phủ kín 36 cặp).
- **Lô kế tiếp (`#37–#40` hướng mốc `80/80` · `40` Đông · `40` Tây · `843` tr A5 · `533` chương · `139` PDF):** đã hoàn tất biên soạn và tiền kiểm toán độc lập `ĐẠT` (`0/0/0`) cho *Trang Tử · Dưỡng Sinh Chủ* × *William Osler (1906)*, *Tuân Tử · Khuyến Học* × *Benjamin Franklin (1859)*, *Lễ Ký · Biểu Ký* × *Adam Smith (1853)* và *Luận Ngữ · Hiến Vấn* × *Baltasar Gracián (1892)*.

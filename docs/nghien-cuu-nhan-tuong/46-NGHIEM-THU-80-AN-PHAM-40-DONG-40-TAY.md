# Báo cáo 46 — Nghiệm thu mốc **`80/80` ấn phẩm** (`40` Đông · `40` Tây · `843` tr A5 · `28.557.322 B` · `533` chương)

> **Nguyên tắc nền tảng:** `Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành`. Toàn bộ số liệu và mã gộp dưới đây được đối chiếu trực tiếp trên nhánh chính `origin/main` (`3d8c84664`) và trạng thái triển khai **`https://kinhdich.online`** (ngày 01/01/2027).

## 1. Tổng hợp quy mô kệ sách `80/80` đã nối đồng bộ

| Chỉ số | Mốc `72/72` (Báo cáo 45) | Mốc `80/80` hiện tại | Biến động |
|---|---:|---:|---:|
| Số ấn phẩm đã nối đầy đủ | 72 (`36` Đông · `36` Tây) | **80 (`40` Đông · `40` Tây)** | +8 (+4 cặp) |
| Tổng trang A5 PDF (`fitz`) | 779 | **843** | +64 tr A5 |
| Tổng dung lượng PDF thật | 25.927.245 B | **28.557.322 B** (`27,23 MiB`) | +2.630.077 B |
| Tổng chương chuyên khảo | 485 | **533** | +48 chương |
| Cặp đối chiếu Đông–Tây | 36 | **40** (`EastWestBridgeCard.vue`, tìm không dấu + vòng lặp) | +4 cặp |
| Câu tự kiểm nhanh (`MythCheckQuiz.vue`) | 58 (`2×29`) | **70** (`2×35`, phủ kín 40 cặp) | +12 câu |
| Câu đọc mẫu 5 giây (`VoiceReadingPrompts.vue`) | 20 | **24** (thêm *Osler*, *Franklin*, *Adam Smith*, *Gracián*) | +4 câu |
| Tổng PDF nhúng tường minh trong `Dockerfile` | 131 | **139** (`1 + 24 + 71 + 43`, `0` glob) | +8 PDF |

- **Tình trạng trực tuyến (`https://kinhdich.online`):** bản nền `68/68` (`24.574.466 B`) đã xác minh `HTTP 200` khớp từng byte; gói giao diện hiện hành (`/assets/NhanTuongPanel-DinGrbGy.js`) sạch `0` thuật ngữ máy cũ (`t_now`, `Iron Rule`, `Zero-Storage`, `card-nt-*`, `Cheirognomy`, `FACS`, `PII`, `RAM`). Đợt triển khai `3d8c84664` (`deploy.yml` `53067607235`) đang xếp hàng đưa thẳng mốc `80/80` + `24` câu đọc mẫu + `70` câu tự kiểm nhanh lên sản xuất.

## 2. Tám ấn phẩm bổ sung từ `72/72 → 80/80` (cặp `#37` → `#40`)

| # | Ấn phẩm (`data/published/`) | Nguồn gốc trước 1912 | Trang A5 | Byte | Gói `index_12_tang.json` | Chương |
|---:|---|---|---:|---:|---|---:|
| 73 | `nhan-tuong-trang-tu-duong-sinh-chu-v1.0.pdf` | *Trang Tử · Dưỡng Sinh Chủ* (`revid=11117686`, Wikisource) | 8 | 361.343 | `nhan-tuong-trang-tu-duong-sinh-chu-pd` | 6 |
| 74 | `nhan-tuong-osler-aequanimitas-1906-v1.0.pdf` | *Sir William Osler · Aequanimitas* (H. K. Lewis, 1906) | 8 | 312.414 | `nhan-tuong-osler-aequanimitas-1906-pd` | 6 |
| 75 | `nhan-tuong-tuan-tu-khuyen-hoc-v1.0.pdf` | *Tuân Tử · Khuyến Học* (`revid=12969982`, Wikisource) | 8 | 345.618 | `nhan-tuong-tuan-tu-khuyen-hoc-pd` | 6 |
| 76 | `nhan-tuong-franklin-tu-truyen-1859-v1.0.pdf` | *Benjamin Franklin · Tự truyện* (Childs & Peterson, 1859) | 8 | 313.542 | `nhan-tuong-franklin-tu-truyen-1859-pd` | 6 |
| 77 | `nhan-tuong-le-ky-bieu-ky-v1.0.pdf` | *Lễ Ký · Biểu Ký* (`revid=11117441`, Wikisource) | 8 | 334.433 | `nhan-tuong-le-ky-bieu-ky-pd` | 6 |
| 78 | `nhan-tuong-adam-smith-1853-v1.0.pdf` | *Adam Smith · The Theory of Moral Sentiments* (Bohn, 1853) | 8 | 311.158 | `nhan-tuong-adam-smith-1853-pd` | 6 |
| 79 | `nhan-tuong-luan-ngu-hien-van-v1.0.pdf` | *Luận Ngữ · Hiến Vấn* (`revid=12969978`, Wikisource) | 8 | 335.371 | `nhan-tuong-luan-ngu-hien-van-pd` | 6 |
| 80 | `nhan-tuong-gracian-1892-v1.0.pdf` | *Baltasar Gracián · The Art of Worldly Wisdom* (Macmillan, 1892) | 8 | 316.198 | `nhan-tuong-gracian-1892-pd` | 6 |

## 3. Chuỗi PR vừa gộp (mốc **217/217** `decisions/0051` · **225** tổng)

| PR / Commit | Nội dung |
|---|---|
| `#1330` (`81a8c5b7c`) | Bổ sung cặp `#35–#36` và nối trọn `72/72` (`36Đ · 36T · 779 tr A5 · 485 chương · 131 PDF`). |
| `#1331` (`accc69226`) | Mở rộng `MythCheckQuiz.vue` `58 → 62` câu (`2×31`). |
| `#1332` (`a2a6fc2d5`) | Mở rộng `VoiceReadingPrompts.vue` `17 → 20` câu. |
| `#1338` (`fddd2fcb8`) | Bổ sung cặp **`#37–#40`** và nối trọn **`80/80`** (`40Đ · 40T · 843 tr A5 · 28.557.322 B · 533 chương · 40 cặp · 139 PDF`). |
| `#1339` (`88cd9d792`) | Báo cáo 45 nghiệm thu mốc `72/72`. |
| `#1342` (`df9a2fa7f`) | Mở rộng `MythCheckQuiz.vue` `62 → 70` câu (`2×35`, phủ kín 40 cặp). |
| `#1343` (`3d8c84664`) | Mở rộng `VoiceReadingPrompts.vue` `20 → 24` câu (*Osler*, *Franklin*, *Adam Smith*, *Gracián*). |

## 4. Đang mở PR & lộ trình tiếp theo

- **`#1344` (`agy/dot238-clean-meta-ram`):** đã đạt kiểm toán độc lập `ĐẠT` (`0/0/0`), làm sạch nốt chữ `"RAM tạm"` → `"bộ nhớ tạm"` ở `/api/nhan-tuong/meta`.
- **Cặp `#41–#42` hướng mốc `84/84` (`42Đ · 42T · 875 tr A5 · 29.862.871 B · 557 chương · 143 PDF`):** đã hoàn tất kiểm toán độc lập vòng 2 **`ĐẠT`** (*Luận Ngữ · Dương Hóa* × *Aristotle · Rhetoric 1857* đã chuẩn hóa đúng Book III Ch. II tr. 207; *Trang Tử · Nhân Gian Thế* × *Spinoza · Ethics 1901*).
- **Cặp `#43` hướng mốc `86/86` (`145 PDF`):** đã dựng xong *Luận Ngữ · Thuật Nhi* × *La Rochefoucauld (1896)*, đã vá P2 mã mục Wikisource & đếm chữ `se-06`, đang kiểm toán vòng 2.

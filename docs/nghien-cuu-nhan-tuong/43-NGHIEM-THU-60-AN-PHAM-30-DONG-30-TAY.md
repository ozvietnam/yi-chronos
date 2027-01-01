# Báo cáo 43 — Nghiệm thu mốc **`60/60` ấn phẩm** (`30` Đông · `30` Tây · `683` tr A5 · `21.946.007 B` · `413` chương)

> **Nguyên tắc nền tảng:** `Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành`. Toàn bộ số liệu và mã gộp dưới đây được đối chiếu trực tiếp trên nhánh chính `origin/main` (`ebb47e23f`) và xác minh trực tuyến trên **`https://kinhdich.online`** (ngày 01/01/2027).

## 1. Tổng hợp quy mô kệ sách `60/60` đã nối đồng bộ

| Chỉ số | Mốc `50/50` (Báo cáo 42) | Mốc `60/60` hiện tại | Biến động |
|---|---:|---:|---:|
| Số ấn phẩm đã nối đầy đủ | 50 (`25` Đông · `25` Tây) | **60 (`30` Đông · `30` Tây)** | +10 (+5 cặp) |
| Tổng trang A5 PDF (`fitz`) | 603 | **683** | +80 tr A5 |
| Tổng dung lượng PDF thật | 19.099.967 B | **21.946.007 B** (`20,93 MiB`) | +2.846.040 B |
| Tổng chương chuyên khảo | 353 | **413** | +60 chương |
| Cặp đối chiếu Đông–Tây | 25 | **30** (`EastWestBridgeCard.vue`, tìm không dấu + chuyển cặp) | +5 cặp |
| Câu tự kiểm nhanh (`MythCheckQuiz.vue`) | 36 | **50** (`2×25`, `21` Đúng / `29` Sai) | +14 câu |
| Câu đọc mẫu 5 giây (`VoiceReadingPrompts.vue`) | 11 | **14** (kèm nhịp SVG 7 cột, thanh nghỉ `0.85`) | +3 câu |
| Tổng PDF nhúng tường minh trong `Dockerfile` | 108 | **118** (`0` glob) | +10 PDF |

- **Xác minh trực tuyến (`https://kinhdich.online`):**
  - **`56/56` ấn phẩm (`#1–#56`)** đã xác minh **`HTTP 200` khớp từng byte** qua `/api/library/restored-books/<id>/export-pdf` (`50/50` = `19.099.967 B` cộng `#51–#56`: `303.183`, `271.371`, `308.541`, `267.220`, `294.904`, `271.335 B`).
  - `GET /api/nhan-tuong/muc-luc-14-sach`: **`50/25Đ/25T/353`** (bản `a14a12571` / `ebb47e23f` chứa trọn **`60/30Đ/30T/413`**, `14` câu đọc và nút `Thử lại`/`Đặt lại bộ lọc` đang nối tiếp triển khai qua Coolify).
  - Gói giao diện `NhanTuongPanel-jJOOj73N.js`: đã hiển thị **`50 câu về Nhân Tướng`**, **`Tri Y tín ngôn`**, **`cm-clear-btn`** (`44px`), sạch **`0` chỗ rò rỉ** mã máy hay thuật ngữ nội bộ (`t_now`, `Iron Rule`, `Zero-Storage`, `card-nt-*`).

## 2. Mười ấn phẩm bổ sung từ `50/50 → 60/60` (cặp `#26` → `#30`)

| # | Ấn phẩm (`data/published/`) | Nguồn gốc trước 1912 | Trang A5 | Byte | Gói `index_12_tang.json` | Chương |
|---:|---|---|---:|---:|---|---:|
| 51 | `nhan-tuong-le-ky-nho-hanh-v1.0.pdf` | *Lễ Ký · Nho Hạnh* (Wikisource) | 8 | 303.183 | `nhan-tuong-le-ky-nho-hanh-pd` | 6 |
| 52 | `nhan-tuong-cicero-1892-v1.0.pdf` | *Cicero · Phong Thái* (Peabody dịch, 1892) | 8 | 271.371 | `nhan-tuong-cicero-1892-pd` | 6 |
| 53 | `nhan-tuong-le-ky-hoc-ky-v1.0.pdf` | *Lễ Ký · Học Ký* (Wikisource) | 8 | 308.541 | `nhan-tuong-le-ky-hoc-ky-pd` | 6 |
| 54 | `nhan-tuong-quintilian-1903-v1.0.pdf` | *Quintilian · Cử Chỉ* (Watson dịch, 1903) | 8 | 267.220 | `nhan-tuong-quintilian-1903-pd` | 6 |
| 55 | `nhan-tuong-luan-ngu-vi-chinh-v1.0.pdf` | *Luận Ngữ · Vi Chính* (Wikisource) | 8 | 294.904 | `nhan-tuong-luan-ngu-vi-chinh-pd` | 6 |
| 56 | `nhan-tuong-aristotle-1898-v1.0.pdf` | *Aristotle · Thói Quen* (Peters dịch, 1898) | 8 | 271.335 | `nhan-tuong-aristotle-1898-pd` | 6 |
| 57 | `nhan-tuong-mengzi-cao-tu-v1.0.pdf` | *Mạnh Tử · Cáo Tử Thượng* (Wikisource) | 8 | 294.507 | `nhan-tuong-mengzi-cao-tu-pd` | 6 |
| 58 | `nhan-tuong-william-james-1900-v1.0.pdf` | *William James · Thư Giãn* (1900) | 8 | 267.787 | `nhan-tuong-william-james-1900-pd` | 6 |
| 59 | `nhan-tuong-luan-ngu-hoc-nhi-v1.0.pdf` | *Luận Ngữ · Học Nhi* (Wikisource) | 8 | 297.091 | `nhan-tuong-luan-ngu-hoc-nhi-pd` | 6 |
| 60 | `nhan-tuong-emerson-1908-v1.0.pdf` | *Emerson · Phong Thái* (1908) | 8 | 270.101 | `nhan-tuong-emerson-1908-pd` | 6 |

## 3. Chuỗi PR vừa gộp (mốc **205/205** `decisions/0051` · **213** tổng)

| PR / Commit | Nội dung |
|---|---|
| `#1272` (`2c76bb073`) | Cặp **#26**: *Lễ Ký · Nho Hạnh* (#51) + *Cicero · Phong Thái 1892* (#52 · `110` PDF). |
| `#1274` (`6112f9343`) | Nút **Xóa** (`44px`) & bộ đếm `aria-live="polite"` trên `ClassicalMonographShelf.vue`. |
| `#1277` (`6beeaa16f`) | Mở rộng `MythCheckQuiz.vue` `36 → 40` câu (phủ kín 25 cặp Đông–Tây). |
| `#1278` (`ecdc1e85d`) | Báo cáo 42 nghiệm thu mốc `50/50` (`25Đ · 25T · 603 tr A5 · 353 ch`). |
| `#1281` (`d4eed94a0`) | Cặp **#27**: *Lễ Ký · Học Ký* (#53) + *Quintilian · Cử Chỉ 1903* (#54 · `112` PDF). |
| `#1284` (`4d4f95d40`) | Gắn `aria-live="polite"` cho 3 khung đọc động (`SelfieDistanceLens`, `WhorlOddsExplorer`, `FourCycleKhiSac`). |
| `#1287` (`0eb4a4e2f`) | Hoàn tất `aria-live="polite"` cho 3 công cụ tương tác còn lại (`FingerRatioExplorer`, `ThanhAmQuadrant`, `TietKhiCompass`). |
| `#1288` (`a56b21f75`) | Cặp **#28**: *Luận Ngữ · Vi Chính* (#55) + *Aristotle · Thói Quen 1898* (#56 · `114` PDF). |
| `#1293` (`03ea1f0db`) | Mở rộng `MythCheckQuiz.vue` `40 → 50` câu (`2×25`, `21` Đúng / `29` Sai, phủ kín 30 cặp). |
| `#1295` (`79d3c3426`) | Cặp **#29**: *Mạnh Tử · Cáo Tử* (#57) + *William James · Thư Giãn 1900* (#58 · `116` PDF). |
| `#1297` (`d3f0c4a45`) | Mở rộng `VoiceReadingPrompts.vue` `11 → 14` câu (*Học Ký*, *Cicero*, *Quintilian*). |
| `#1299` (`d74fde23c`) | Cặp **#30**: *Luận Ngữ · Học Nhi* (#59) + *Emerson · Phong Thái 1908* (#60 · **`118` PDF**). |
| `#1300` (`a14a12571`) | Nút **Thử lại** (`role="alert"`) & **Đặt lại bộ lọc** 1 chạm + khóa `min-width: 44px` trên `ClassicalMonographShelf.vue`. |
| `#1307` (`ebb47e23f`) | Nối trọn **`60/60`** (`30Đ · 30T · 683 tr A5 · 21.946.007 B · 413 ch · 30 cặp`). |

## 4. Lộ trình kế tiếp (`60/60 → 68/68`, đã tiền kiểm toán ĐẠT cục bộ)

Bốn cặp kế tiếp (`8` ấn phẩm mới · `118 → 126` PDF nhúng Docker · `747` tr A5 · `461` chương) đều đã biên soạn, soi PNG bìa/giữa/cuối và đạt kiểm toán độc lập (`0 P0 · 0 P1 · 0 P2`):

- **Cặp #31 (`#61–#62`):** *Luận Ngữ · Quý Thị* (`oldid=11118099`) & *Plutarch · Bình Thản & Dịu Nộ* (1874 · `plutarchsmoralst01plutuoft`).
- **Cặp #32 (`#63–#64`):** *Luận Ngữ · Nhan Uyên* (`oldid=12969984`) & *John Locke · Nếp Sống & Phong Thái* (1889 · `somethoughtsconc00lockuoft`).
- **Cặp #33 (`#65–#66`):** *Luận Ngữ · Vệ Linh Công* (`oldid=12969985`) & *Blaise Pascal · Suy Tưởng & Giải Ảo* (1888 · `thoughtsofblaise00pasc`).
- **Cặp #34 (`#67–#68`):** *Trang Tử · Đạt Sinh* (`oldid=11117705`) & *Samuel Smiles · Bản Lĩnh & Phong Thái* (1872 · `character00smil`).

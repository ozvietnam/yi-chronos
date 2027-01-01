# Báo cáo 44 — Nghiệm thu mốc **`68/68` ấn phẩm** (`34` Đông · `34` Tây · `747` tr A5 · `24.574.466 B` · `461` chương)

> **Nguyên tắc nền tảng:** `Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành`. Toàn bộ số liệu và mã gộp dưới đây được đối chiếu trực tiếp trên nhánh chính `origin/main` (`f50097418`) và trạng thái triển khai **`https://kinhdich.online`** (ngày 01/01/2027).

## 1. Tổng hợp quy mô kệ sách `68/68` đã nối đồng bộ

| Chỉ số | Mốc `60/60` (Báo cáo 43) | Mốc `68/68` hiện tại | Biến động |
|---|---:|---:|---:|
| Số ấn phẩm đã nối đầy đủ | 60 (`30` Đông · `30` Tây) | **68 (`34` Đông · `34` Tây)** | +8 (+4 cặp) |
| Tổng trang A5 PDF (`fitz`) | 683 | **747** | +64 tr A5 |
| Tổng dung lượng PDF thật | 21.946.007 B | **24.574.466 B** (`23,44 MiB`) | +2.628.459 B |
| Tổng chương chuyên khảo | 413 | **461** | +48 chương |
| Cặp đối chiếu Đông–Tây | 30 | **34** (`EastWestBridgeCard.vue`, tìm không dấu + chuyển cặp) | +4 cặp |
| Câu tự kiểm nhanh (`MythCheckQuiz.vue`) | 50 (`2×25`) | **50** trên `main` (`→ 58` tại `#1323`, `2×29`) | đang mở PR |
| Câu đọc mẫu 5 giây (`VoiceReadingPrompts.vue`) | 14 | **14** trên `main` (`→ 17` tại `#1324`) | đang mở PR |
| Tổng PDF nhúng tường minh trong `Dockerfile` | 118 | **126** (`0` glob) | +8 PDF |

- **Xác minh trực tuyến (`https://kinhdich.online`):** **`56/56` ấn phẩm (`#1–#56`)** đã xác minh **`HTTP 200` khớp từng byte**, mục lục trực tuyến hiện tại `50/25Đ/25T/353` cùng `50 câu về Nhân Tướng`, `Tri Y tín ngôn` và `0` chỗ rò rỉ mã máy (`t_now`, `Iron Rule`, `Zero-Storage`, `card-nt-*`). Bản triển khai `f50097418` chứa trọn **`68/34Đ/34T/461`** đang nối tiếp triển khai qua Coolify.

## 2. Tám ấn phẩm bổ sung từ `60/60 → 68/68` (cặp `#31` → `#34`)

| # | Ấn phẩm (`data/published/`) | Nguồn gốc trước 1912 | Trang A5 | Byte | Gói `index_12_tang.json` | Chương |
|---:|---|---|---:|---:|---|---:|
| 61 | `nhan-tuong-luan-ngu-quy-thi-v1.0.pdf` | *Luận Ngữ · Quý Thị* (Wikisource) | 8 | 313.322 | `nhan-tuong-luan-ngu-quy-thi-pd` | 6 |
| 62 | `nhan-tuong-plutarch-1874-v1.0.pdf` | *Plutarch · Bình Thản & Dịu Nộ* (Goodwin, 1874) | 8 | 269.550 | `nhan-tuong-plutarch-1874-pd` | 6 |
| 63 | `nhan-tuong-luan-ngu-nhan-uyen-v1.0.pdf` | *Luận Ngữ · Nhan Uyên* (Wikisource) | 8 | 345.007 | `nhan-tuong-luan-ngu-nhan-uyen-pd` | 6 |
| 64 | `nhan-tuong-john-locke-1889-v1.0.pdf` | *John Locke · Nếp Sống & Phong Thái* (Quick, 1889) | 8 | 312.544 | `nhan-tuong-john-locke-1889-pd` | 6 |
| 65 | `nhan-tuong-luan-ngu-ve-linh-cong-v1.0.pdf` | *Luận Ngữ · Vệ Linh Công* (Wikisource) | 8 | 338.952 | `nhan-tuong-luan-ngu-ve-linh-cong-pd` | 6 |
| 66 | `nhan-tuong-blaise-pascal-1888-v1.0.pdf` | *Blaise Pascal · Suy Tưởng & Giải Ảo* (Kegan Paul, 1888) | 8 | 352.768 | `nhan-tuong-blaise-pascal-1888-pd` | 6 |
| 67 | `nhan-tuong-trang-tu-dat-sinh-v1.0.pdf` | *Trang Tử · Đạt Sinh* (Wikisource) | 8 | 348.280 | `nhan-tuong-trang-tu-dat-sinh-pd` | 6 |
| 68 | `nhan-tuong-samuel-smiles-1872-v1.0.pdf` | *Samuel Smiles · Bản Lĩnh & Phong Thái* (1872) | 8 | 348.036 | `nhan-tuong-samuel-smiles-1872-pd` | 6 |

## 3. Chuỗi PR vừa gộp (mốc **207/207** `decisions/0051` · **215** tổng)

| PR / Commit | Nội dung |
|---|---|
| `#1313` (`5e8f2abe3`) | Báo cáo 43 nghiệm thu mốc `60/60` (`30Đ · 30T · 683 tr A5 · 413 chương`, đã đính chính dịch giả Cicero `Edmonds`). |
| `#1315` (`f50097418`) | Bổ sung cặp **`#31–#34`** và nối trọn **`68/68`** (`34Đ · 34T · 747 tr A5 · 24.574.466 B · 461 chương · 34 cặp · 126 PDF nhúng`). |

## 4. Đang mở PR & lộ trình tiếp theo

- **`#1323` (`agy/dot222-quiz-58`):** đã đạt kiểm toán **`0 P0 · 0 P1 · 0 P2 · 0 P3`**, mở rộng `MythCheckQuiz.vue` **`50 → 58`** câu (`8 phút`, `25` Đúng / `33` Không đúng, `2×29`, phủ kín 34 cặp) và sửa chú thích `pdfCatalog.js:1` → `68`.
- **`#1324` (`agy/dot223-voice-17`):** mở rộng `VoiceReadingPrompts.vue` **`14 → 17`** câu (*Plutarch*, *John Locke*, *Blaise Pascal*) và làm sạch dòng mô tả *Quintilian*.
- **Sau khi Coolify triển khai `f50097418`:** xác minh trực tuyến `HTTP 200` khớp từng byte cho `#57–#68` (hoàn tất `68/68` PDF trực tuyến) và tiếp tục hướng mốc **`72/72` (`36` cặp)** nếu cần mở rộng thêm cổ tịch ngoài Nho–Đạo (như y học cổ điển, tu từ học và tâm lý học thực nghiệm tiền 1912).

# Báo cáo 47 — Nghiệm thu mốc **`84/84` ấn phẩm** (`42` Đông · `42` Tây · `875` tr A5 · `29.862.871 B` · `557` chương)

> **Nguyên tắc nền tảng:** `Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành`. Toàn bộ số liệu và mã gộp dưới đây được đối chiếu trực tiếp trên nhánh chính `origin/main` (`522120547`) ngày 01/01/2027.

## 1. Tổng hợp quy mô kệ sách `84/84` đã nối đồng bộ

| Chỉ số | Mốc `80/80` (Báo cáo 46) | Mốc `84/84` hiện tại | Biến động |
|---|---:|---:|---:|
| Số ấn phẩm đã nối đầy đủ | 80 (`40` Đông · `40` Tây) | **84 (`42` Đông · `42` Tây)** | +4 (+2 cặp) |
| Tổng trang A5 PDF (`fitz`) | 843 | **875** | +32 tr A5 |
| Tổng dung lượng PDF thật | 28.557.322 B | **29.862.871 B** (`28,48 MiB`) | +1.305.549 B |
| Tổng chương chuyên khảo | 533 | **557** | +24 chương |
| Cặp đối chiếu Đông–Tây | 40 | **42** (`EastWestBridgeCard.vue`, tìm không dấu + vòng lặp) | +2 cặp |
| Câu tự kiểm nhanh (`MythCheckQuiz.vue`) | 70 (`2×35`) | **70** (`#1354` đã `ĐẠT` → `74`, `2×37`) | +4 đang mở |
| Câu đọc mẫu 5 giây (`VoiceReadingPrompts.vue`) | 24 | **24** (`#1352` đã `ĐẠT` → `26`) | +2 đang mở |
| Tổng PDF nhúng tường minh trong `Dockerfile` | 139 | **143** (`1 + 24 + 73 + 45`, `0` glob) | +4 PDF |

## 2. Bốn ấn phẩm bổ sung từ `80/80 → 84/84` (cặp `#41` → `#42`)

| # | Ấn phẩm (`data/published/`) | Nguồn gốc trước 1912 | Trang A5 | Byte | Gói `index_12_tang.json` | Chương |
|---:|---|---|---:|---:|---|---:|
| 81 | `nhan-tuong-luan-ngu-duong-hoa-v1.0.pdf` | *Luận Ngữ · Dương Hóa* (`revid=1075085`, Wikisource; bỏ `十七之二五`) | 8 | 340.280 | `nhan-tuong-luan-ngu-duong-hoa-pd` | 6 |
| 82 | `nhan-tuong-aristotle-rhetoric-1857-v1.0.pdf` | *Aristotle · Treatise on Rhetoric* (Buckley dịch, Bohn 1857; III.II tr. 207) | 8 | 314.198 | `nhan-tuong-aristotle-rhetoric-1857-pd` | 6 |
| 83 | `nhan-tuong-trang-tu-nhan-gian-the-v1.0.pdf` | *Trang Tử · Nhân Gian Thế* (`revid=12873855`, Wikisource) | 8 | 339.627 | `nhan-tuong-trang-tu-nhan-gian-the-pd` | 6 |
| 84 | `nhan-tuong-spinoza-ethics-1901-v1.0.pdf` | *Baruch Spinoza · Ethics* (Elwes dịch, M. Walter Dunne 1901) | 8 | 311.444 | `nhan-tuong-spinoza-ethics-1901-pd` | 6 |

## 3. Chuỗi PR vừa gộp (mốc **220/220** `decisions/0051` · **228** tổng)

| PR / Commit | Nội dung |
|---|---|
| `#1344` (`eac662a01`) | Làm sạch nốt chữ `"RAM tạm"` → `"bộ nhớ tạm"` ở `/api/nhan-tuong/meta` và khóa hồi quy. |
| `#1350` (`cefffc1b1`) | Báo cáo 46 nghiệm thu mốc `80/80` (`40Đ · 40T · 843 tr A5 · 533 chương`). |
| `#1351` (`522120547`) | Bổ sung cặp **`#41–#42`** và nối trọn **`84/84`** (`42Đ · 42T · 875 tr A5 · 29.862.871 B · 557 chương · 42 cặp · 143 PDF`), đồng thời dọn nốt `"RAM tạm"` ở `api/nhan_tuong_routes.py:317`. |

## 4. Ba PR đang mở (đều đã kiểm toán độc lập `ĐẠT` `0 P0 · 0 P1 · 0 P2`)

- **`#1352` (`agy/dot245-voice-26`):** mở rộng `VoiceReadingPrompts.vue` **`24 → 26`** câu (*Aristotle 1857*, *Spinoza 1901*).
- **`#1354` (`agy/dot246-quiz-74`):** mở rộng `MythCheckQuiz.vue` **`70 → 74`** câu (`11 phút`, `2×37`, phủ kín 42 cặp / 84 ấn phẩm).
- **`#1359` (`agy/dot248-wire-90`):** bổ sung cặp **`#43–#45`** và nối trọn **mốc `90/90`** (`45` Đông · `45` Tây · `923` tr A5 · `31.926.750 B` / `30,45 MiB` · `593` chương · `45` cặp · `149` PDF tường minh `1+24+79+45`).

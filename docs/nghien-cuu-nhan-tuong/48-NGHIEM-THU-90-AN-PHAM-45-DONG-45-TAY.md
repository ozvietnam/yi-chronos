# Báo cáo 48 — Nghiệm thu **MỐC `90/90` ấn phẩm** (`45` Đông · `45` Tây · `923` tr A5 · `31.926.750 B` · `593` chương)

> **Nguyên tắc nền tảng:** `Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành`. Toàn bộ số liệu và mã gộp dưới đây được đối chiếu trực tiếp trên nhánh chính `origin/main` (`9360e68e4`) ngày 01/01/2027.

## 1. Tổng hợp quy mô kệ sách `90/90` đã nối đồng bộ

| Chỉ số | Mốc `84/84` (Báo cáo 47) | Mốc `90/90` hiện tại | Biến động |
|---|---:|---:|---:|
| Số ấn phẩm đã nối đầy đủ | 84 (`42` Đông · `42` Tây) | **90 (`45` Đông · `45` Tây)** | +6 (+3 cặp) |
| Tổng trang A5 PDF (`fitz`) | 875 | **923** | +48 tr A5 |
| Tổng dung lượng PDF thật | 29.862.871 B | **31.926.750 B** (`30,45 MiB`) | +2.063.879 B |
| Tổng chương chuyên khảo | 557 | **593** | +36 chương |
| Cặp đối chiếu Đông–Tây | 42 | **45** (`EastWestBridgeCard.vue`, tìm không dấu + vòng lặp) | +3 cặp |
| Câu tự kiểm nhanh (`MythCheckQuiz.vue`) | 70 (`2×35`) | **74** (`2×37`; `#1367` đang mở → **`80`**, `2×40`) | +4 (+6 mở) |
| Câu đọc mẫu 5 giây (`VoiceReadingPrompts.vue`) | 24 | **26** (`#1366` đang mở → **`29`**) | +2 (+3 mở) |
| Tổng PDF nhúng tường minh trong `Dockerfile` | 143 | **149** (`1 + 24 + 79 + 45`, `0` glob) | +6 PDF |

## 2. Sáu ấn phẩm bổ sung từ `84/84 → 90/90` (cặp `#43` → `#45`)

| # | Ấn phẩm (`data/published/`) | Nguồn gốc trước 1912 | Trang A5 | Byte | Gói `index_12_tang.json` | Chương |
|---:|---|---|---:|---:|---|---:|
| 85 | `nhan-tuong-luan-ngu-shuer-v1.0.pdf` | *Luận Ngữ · Thuật Nhi 第七* (`revid=12969980`, Wikisource) | 8 | 382.056 | `nhan-tuong-luan-ngu-shuer-pd` | 6 |
| 86 | `nhan-tuong-la-rochefoucauld-1896-v1.0.pdf` | *La Rochefoucauld · Maxims* (Peter Eckler, New York 1896) | 8 | 311.278 | `nhan-tuong-la-rochefoucauld-1896-pd` | 6 |
| 87 | `nhan-tuong-luan-ngu-cong-da-trang-v1.0.pdf` | *Luận Ngữ · Công Dã Tràng 第五* (`revid=973596`, Wikisource) | 8 | 379.954 | `nhan-tuong-luan-ngu-cong-da-trang-pd` | 6 |
| 88 | `nhan-tuong-la-bruyere-1885-v1.0.pdf` | *Jean de La Bruyère · The Characters* (Nimmo 1885; bỏ *Of Women*) | 8 | 310.534 | `nhan-tuong-la-bruyere-1885-pd` | 6 |
| 89 | `nhan-tuong-luan-ngu-ly-nhan-v1.0.pdf` | *Luận Ngữ · Lý Nhân 第四* (`revid=12969981`, Wikisource) | 8 | 366.307 | `nhan-tuong-luan-ngu-ly-nhan-pd` | 6 |
| 90 | `nhan-tuong-hazlitt-1910-v1.0.pdf` | *William Hazlitt · Table-Talk* (Oxford Univ. Press 1910 / gốc 1821–1822) | 8 | 313.750 | `nhan-tuong-hazlitt-1910-pd` | 6 |

## 3. Chuỗi PR vừa gộp (mốc **224/224** `decisions/0051` · **232** tổng)

| PR / Commit | Nội dung |
|---|---|
| `#1352` (`5e6dc11bf`) | Mở rộng `VoiceReadingPrompts.vue` `24 → 26` câu (*Aristotle 1857*, *Spinoza 1901*). |
| `#1354` (`d694fb591`) | Mở rộng `MythCheckQuiz.vue` `70 → 74` câu (`11 phút`, `2×37`, phủ kín 42 cặp). |
| `#1359` (`899772952`) | Bổ sung cặp **`#43–#45`** và nối trọn **mốc `90/90`** (`45Đ · 45T · 923 tr A5 · 31.926.750 B · 593 chương · 45 cặp · 149 PDF`). |
| `#1360` (`9360e68e4`) | Báo cáo 47 nghiệm thu mốc `84/84`. |

## 4. Đang mở PR & lộ trình tiếp theo hướng `100/100`

- **`#1366` (`agy/dot252-voice-29`):** mở rộng `VoiceReadingPrompts.vue` `26 → 29` câu (*La Rochefoucauld*, *La Bruyère*, *Hazlitt*).
- **`#1367` (`agy/dot253-quiz-80`):** mở rộng `MythCheckQuiz.vue` `74 → 80` câu (`12 phút`, `2×40`, phủ kín 45 cặp / 90 ấn phẩm).
- **Cặp `#46–#47` cục bộ đã kiểm toán độc lập `ĐẠT` (`0 P0 · 0 P1 · 0 P2`):** hướng **`94/94`** (`47Đ · 47T · 955 tr A5 · 33.272.032 B · 617 chương · 153 PDF`) gồm *Luận Ngữ · Bát Dật* × *Samuel Johnson (1903 / c.1901)* và *Mạnh Tử · Tận Tâm Hạ* × *Charles Lamb (1869)*.

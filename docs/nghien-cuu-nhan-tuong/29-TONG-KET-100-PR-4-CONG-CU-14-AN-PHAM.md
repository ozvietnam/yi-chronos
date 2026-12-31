# Báo cáo 29 — Cột mốc 100 PR hợp nhất: `14/14` sách cổ (`7` Đông–`7` Tây), `4/4` công cụ trực quan & mục lục `137` chương

> **Cột mốc:** Viện Nhân Tướng Thực Chứng đạt **`100` PR hợp nhất** (**`92/92` PR `decisions/0051`** + `8` PR nền tảng `decisions/0050`), khép trọn bộ `14/14` ấn phẩm công cộng trước năm `1912` (**`313` trang A5 · `9.390.309 B` · `137` chương**), **`4/4` công cụ trực quan tương tác** phủ kín cả 4 kênh phân tích, và cổng tra cứu mục lục toàn văn `GET /api/nhan-tuong/muc-luc-14-sach`.

## 1. Bốn PR hoàn tất cột mốc `100` (`#870`, `#877`, `#879`, `#882`)

| PR | Commit `main` | Hạng mục | Bằng chứng chính |
| --- | --- | --- | --- |
| `#877` (Đợt 96) | `eafa54347` | Thanh trượt ngón cái `0–10` hoa tay trong `WhorlOddsExplorer.vue` | Đóng góp ý P2 của `#860`; nâng vùng chạm cột `88px` + `:focus-visible`; `23/23` kiểm thử giao diện xanh. |
| `#879` (Đợt 97) | `f3b7b91b6` | Bản đồ 2 chiều **`ThanhAmQuadrant.vue`** dưới Kênh (d) (*Băng Giám*, ch. 6) | Đủ **`4/4`** công cụ trực quan cả 4 kênh; tương phản WCAG AA `>= 5,45:1` cả 3 giao diện (`sepia`/`dark`/`paper`); `0` lưu ghi âm; `24/24` kiểm thử xanh. |
| `#882` (Đợt 98) | `cc2e4e7cd` | `GET /api/nhan-tuong/muc-luc-14-sach` + kệ sách 2 thẻ `ClassicalMonographShelf.vue` | `14` dòng `.dockerignore` tường minh (không glob, `436 KB`), `@lru_cache(maxsize=24)`, header `nosniff`, lọc Đông–Tây / từng bộ / từ khóa, chặn `javascript:` ở cả đường dẫn PDF & nguồn. |
| `#870` (Đợt 95) | `47226fc49` | Nối đủ **`14/14` ấn phẩm (`7` Đông · `7` Tây · `313` tr A5 · `137` chương)** | Bổ sung *G.-B. Duchenne (1862)* lên kệ nhanh, `restored_books.py`, `nhanTuongShare.js`; `Dockerfile`/`.dockerignore`/`test_published_pdf_embedded.py` đạt **`59/59` PDF Docker** (sau `#885`). |

## 2. Hoàn thiện đủ `4/4` công cụ trực quan trên cả 4 trụ Nhân Tướng

1. **Kênh (a) Khuôn mặt & Khí sắc:** `SelfieDistanceLens.vue` — mô phỏng sai lệch góc chụp gần `30 cm` (`+29,7%` rộng mũi) về chuẩn `1,5 m` (`0,0%`).
2. **Kênh (b) Bàn tay & Chỉ tay:** `FingerRatioExplorer.vue` — chồng lấp hai đường cong tỷ lệ ngón trỏ/áp út (`86,11%–81,81%`) và công tắc sai số tự đo (`0,46%` so với `1,00%`).
3. **Kênh (c) Hoa tay (Galton 1892):** `WhorlOddsExplorer.vue` — xác suất lý thuyết `0–10` hoa tay (`2–3 = 52,98%`, trung bình `2,60`) kèm thanh trượt ngón cái di động.
4. **Kênh (d) Thanh âm & Hơi thở (*Băng Giám*, ch. 6):** `ThanhAmQuadrant.vue` — mặt phẳng 2 chiều **Thanh (lực phát) × Âm (độ lắng)**, tự cập nhật khi đo nhịp giọng 5 giây xong (xử lý tạm trên bộ nhớ, không lưu ghi âm).

## 3. Siết kiểm định ở Đợt 99

- `tests/test_nhan_tuong_book_index.py`: siết chốt cứng `total_books == 14`, `dong_books == 7`, `tay_books == 7`, `total_chapters_all == 137`.
- `ThanhAmQuadrant.vue`: làm rõ chú thích ngưỡng `50` (giữa thang *Thanh*) và `60` (khớp `thu_gon_deu` của *Âm* trong `nhanTuongVoiceMeter.js`).
- `28-NGHIEM-THU-14-AN-PHAM-7-DONG-7-TAY.md`: đồng bộ số khóa Docker `53 → 59` và mã commit `47226fc49`.

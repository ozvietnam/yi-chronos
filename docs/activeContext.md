# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `18bce9266`) · **Live `https://kinhdich.online`:** **`e1f947226`** (`assets/index-BX5WV7nP.js`, 5/5 dịch vụ khỏe, warm cache `200`).

## Số đo chuẩn tại `origin/main` (`18bce9266`)
- **`175` sách `content.md`** · **`124` PDF** trong `data/published` · **`118` PDF PD** nhúng tường minh trong `Dockerfile`.
- **`tests/gate_files.txt = 338`** (`EXPECTED_FILES=338`) · Nhân Tướng **`60` ấn phẩm** (`30 Đông · 30 Tây · 683 tr A5 · 413 chương · 30 cặp`).

## Đã đóng & đã live (`e1f947226`, `assets/index-BX5WV7nP.js`)
- **`Ca 330–336`:** `oz-kiem-dinh` đã nghiệm thu đóng `#1234`, `#1236`, `#1245` (`487ms`), `#1249`, `#1252` (`957ms`), `#1255`, `#1260`, `#1261`, `#1267`.
- **Đã deploy `e1f947226` & gửi `[NO-ACK]` mời tái kiểm sang `oz-kiem-dinh`:** `#1282` (`335-L1`), `#1275` (7 tuyến thiên văn `lat=999` → `422`), `#1285` (`335-L2` lỗi thân thiện), `#1290` (`336-L1` `calendar-convert` `1850–2149`), `#1292` (`role='alert'`).

## Đã gộp `main` (`18bce9266`), chờ dựng & triển khai
- **`#1302` (`2e90867a4`, `YICHRONOS-337`):** Đông Y mặc định giờ VN (`UTC+7`) & `year 1900..2100`, `glossary/term` `404` Việt, `kinh-dich/que` ẩn `file`/`routing_keys`, `ky-mon/cell-deep` kiểm 9 cung NFC, huy hiệu `.tb-badge`/`.tt-badge` xuống dòng tại `320px`, `EXPECTED_FILES=338`.
- **`#1306` (`46fd4d37a`):** biên `luu-nguyet` (`tz -12..14`, `1850..2149`), `thanSo*Pdf` dùng `loiDeHieu`, `gieo-duyen.md` sạch `tuvidauso-zh-q1` & tên tác giả hiện đại.
- **`#1308` (`3b1f2a5e1`):** `perf(sky,lunar-returns)` dùng chung `earth.at(3 mốc)` (`3,05×` `calculate_sky_chart`, `1,75×` `lunar_returns`).
- **`#1309` (`18bce9266`):** `POST /api/dong-y/full` sạch 26/26 triệu chứng (`0` sách hiện đại / tuyên bố chữa khỏi / nhãn `Q6..Q12`, đánh số lại Lưu ý) + gọn nhãn `HoangCucPanel.vue:441`.
- **Đồng đội đã gộp:** `#1300`, `#1305` (`60/60 role='alert'`), `#1307` (`60` ấn phẩm Nhân Tướng).

## Đo tốc độ live (`BX5WV7nP`)
- `eclipses (40y)`: `1.862ms` · `lunar-returns`: `1.385ms` · `transit-hits`: `1.317ms` · `solar-returns`: `723ms` · `universe-now`: `368ms` · `sky-now`: `315ms` · `planet-positions`: `210ms` ấm (`5.024ms` khi làm mới đệm 10 phút).

## Bước tiếp theo
1. Gộp PR `#1304` (`YICHRONOS-335-L3`, `b6b8dfd44`, `ĐẠT 0/0/0`) ngay khi CI xanh.
2. Triển khai bản dựng `main` mới lên `https://kinhdich.online`, đo lại & mời `oz-kiem-dinh` chốt đóng `335–337`.
3. Kiểm lại 6 tập biên khảo `restored_books` (`YICHRONOS-336-L2`) nếu còn mở.

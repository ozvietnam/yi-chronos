# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `18bce9266`) · **Live `https://kinhdich.online`:** **`e1f947226`** (`assets/index-BX5WV7nP.js`, 5/5 dịch vụ khỏe, warm cache `200`). **Đã đóng trọn `Ca 306–336` (`#1234`, `#1236`, `#1245`, `#1249`, `#1252`, `#1255`, `#1260`, `#1261`, `#1267`)** · **`e1f947226` đã live & mời `oz-kiem-dinh` tái kiểm (`#1282`, `#1275`, `#1285`, `#1290`, `#1292`)** · **`#1302`, `#1305`, `#1306`, `#1307`, `#1308`, `#1309` đã gộp lên `main` (`18bce9266`)**.

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`18bce9266` / live `BX5WV7nP`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`175` sách `content.md`** · **`124` PDF** trong `data/published` · **`118` PDF PD** nhúng tường minh zero-glob trong `Dockerfile` · Nhân Tướng nối trọn **`60` ấn phẩm** (`30 Đông · 30 Tây · 683 tr A5 · 413 chương · 30 cặp`) | Đánh giá 6 tập biên khảo `restored_books` (YICHRONOS-336 L2) | `#1295`, `#1297`, `#1299`, `#1307` |
| **2. Wiki Kim Cương & Đông Y** | **`POST /api/dong-y/full`** sạch 26/26 triệu chứng (`0` tên sách/tác giả hiện đại, `0` tuyên bố chữa bệnh, `0` nhãn `Q6..Q12`, đánh số lại Lưu ý) · `GET /api/yi-wiki/kinh-dich/que/{slug}` ẩn `file`/`routing_keys` · `gieo-duyen.md` sạch mã kho nội bộ | Gộp `#1304` (dọn `engine/dong_y/`, `tet_xuat_hanh`, `thiet_ban` `_phap`/`method`/Can Chi) | `#1282`, `#1302`, `#1306`, `#1309` |
| **3. Bảo mật, API & Tốc độ Live** | **Đã live `BX5WV7nP`:** `progressed-moon-timeline` **`487ms`** (`#1245`), `compare-basic` **`957ms`** (`#1252`), 7 tuyến thiên văn `lat=999` **`422`**, `calendar-convert` âm `1850–2149` **`422`**, `xong-dat` sạch · **Trên `main`:** `calculate_sky_chart` **`3,05×`** & `lunar-returns` **`1,75×`** (`#1308`), biên `luu-nguyet` (`#1306`), `YICHRONOS-337` (`#1302`) · **Live đo mới:** `eclipses` `1,86s`, `lunar-returns` `1,39s`, `transit-hits` `1,32s` | Triển khai `18bce9266` (kèm `#1304`) lên live & đo lại `lunar-returns` | `#1245`, `#1252`, `#1275`, `#1290`, `#1302`, `#1306`, `#1308` |
| **4. Kiểm định & Hạ tầng (`338` cổng)** | **`tests/gate_files.txt = 338`** (`EXPECTED_FILES=338`, đã khóa `330..337` + `hygiene_335`) · **`60/60 role='alert'`** (`#1305`) · Mọi PR qua `oz-pr-auditor ĐẠT 0/0/0` + CI xanh trước khi gộp | Khóa `test_yichronos_335_b3.py` sau khi `#1304` gộp (`338 → 339`) | `#1275`, `#1302`, `#1305`, `#1309` |

## 📚 Khoá bản quyền cứng

- Giữ khóa *Campbell 1931* tới hết `2027-01-01`, giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép (`#1234–#1309`)
- [x] **Nghiệm thu đóng `Ca 330–336` trên `050660dfc`:** `#1234`, `#1236`, `#1245`, `#1249`, `#1252`, `#1255`, `#1260`, `#1261`, `#1267`.
- [x] **Đã live `e1f947226` (`assets/index-BX5WV7nP.js`):** `#1282` (`335-L1`), `#1275` (`gate 335` + 7 tuyến thiên văn), `#1285` (`335-L2` lỗi thân thiện), `#1290` (`336-L1`), `#1292` (`role='alert'`).
- [x] **Đã gộp `main` (`18bce9266`):** `#1302` (`YICHRONOS-337`, `EXPECTED_FILES=338`), `#1305` (`60/60 role='alert'`), `#1306` (biên `luu-nguyet`, PDF friendly errors, `gieo-duyen.md`), `#1307` (`60` ấn phẩm Nhân Tướng), `#1308` (`perf(sky,lunar-returns)` `3,05×`/`1,75×`), `#1309` (lọc sạch `POST /api/dong-y/full` 26/26 triệu chứng).

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Gộp PR `#1304` (`YICHRONOS-335-L3`, đã `ĐẠT 0/0/0`) ngay khi CI xanh.
2. Triển khai bản dựng `main` mới (gồm `#1302`, `#1304`, `#1306`, `#1308`, `#1309`) lên `https://kinhdich.online`, đo lại hiệu năng & gửi `[NO-ACK]` mời `oz-kiem-dinh` chốt đóng `335–337`.
3. Rà 6 tập biên khảo `restored_books` (`YICHRONOS-336-L2`) nếu `oz-kiem-dinh` còn giữ phiếu.

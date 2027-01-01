# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `53da95e2d`) · **Live `https://kinhdich.online`:** **`5710abe3b`** (`assets/index-zHVfRZYW.js`, `5/5` dịch vụ khỏe).

## Số đo chuẩn tại `origin/main` (`53da95e2d`)
- **`247` sách `content.md`** · **`197` PDF** trong `data/published` · **`191` PDF nhúng `Dockerfile`** (`192` dòng `.pdf` gồm chú thích).
- **`tests/gate_files.txt = 350`** (`#1469`) · `def _dep_require_` trong `api/main.py` == **`2`** · **`42` Định Lý Gốc** (`#1455`) · Nhân Tướng **`132/132` ấn phẩm** (`#1448`, `191` PDF).
- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã đóng & xác minh trên live (`5710abe3b`, `assets/index-zHVfRZYW.js`)
- **Ca 344–346 (`oz-kiem-dinh`):** đóng trọn `340`, `341A`, `342`, `#1341` DST, `#1405`, `#1392/#1406`, `#1414/#1396`, `#1388` (`76/76` auth-before-422), **`#1420`** (`96+24 → 0` URN), **`#1424`**, và **`#1430`** (`0/12` `đứt van` / `tỷ lệ lực`).
- **Wave 5 live (`5710abe3b`):** **`#1451`** (`GET /api/nhan-tuong/sach-12-tang` `core` 19/19 & `all` 36/36 → **`HTTP 200 = 0`**, **`source_urn: null = 0`**); **`#1447`** (`24` Định Lý Gốc).
- **Vòng 4 (`decisions/0053`) hoàn tất:** tái tạo **`30/30`** bản ghi `user_publications` sang **`trang_hoi_tu_v2_4layer_0052_0054_2.0`** (`backup_created: true`, `passed: 30/30`, `plain_leak_count: 0`, `isolation_passed: true`).

## Đã gộp `main` (`53da95e2d`), chờ triển khai Wave 6
- **`#1471` (`YICHRONOS-343`):** bọc 8 handler `GieoDuyenPanel.vue` qua `friendlyGdError()` / `loiDeHieu(429 | >=500)` + an toàn JSON `null` / Pydantic `422`, thêm nút `"+ Nhập ngày sinh ở tab Hồ sơ"` (`min-height: 44px` mobile).
- **`#1474`:** gỡ `40/40` tên tệp nghiên cứu `.md` khỏi `bat-tu-thuc-chung-tong-hop` (`content.md` & PDF `v15.0` `122` trang), sửa regex `O(n)` (`0.00032s` / 40k ký tự) và khóa chống hồi quy trong `tests/test_bat_tu_thuc_chung_pdf.py`.
- **Đã gộp cùng đợt:** `#1443`/`#1448` (`130→132/132` Nhân Tướng), `#1455` (`42` Định Lý Gốc; `#1460` đã đóng do trùng), `#1456`/`#1461` (`holistic_verifier v2`), `#1457`, `#1458` (`MuoiHaiCung`/`CapTrucPanel`), `#1459`, `#1462`, `#1465`, `#1468`/`#1470` (`DaiVan`/`LuuNien`/`VanHan` race guards), `#1469` (`349→350`).

## Bước tiếp theo
1. Theo dõi GHCR `main` @ `53da95e2d` (hạn chế gộp PR mã liên tiếp trong ~15p tránh hủy `concurrency`); xanh là triển khai ngay lên `https://kinhdich.online`.
2. Đo sống Wave 6 (`/api/tu-vi/dinh-ly-goc == 42`, `bat-tu-thuc-chung-tong-hop` `0` `.md`, `GieoDuyenPanel`) và báo `oz-kiem-dinh` Ca 347.
3. Dọn tiếp `43.046.721` (`341B`) và tái dựng PDF `luc-hao-mai-hoa-lien-hoa` khi có `fpdf2`.

# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `578d725e5`) · **Live `https://kinhdich.online`:** `assets/index-zHVfRZYW.js` (`BatTuPanel-Bl4nl45Z.js`, `/api/health` → `200`, `/api/bat-tu/holistic` không token → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`578d725e5`)
- **`247` sách `content.md`** · **`197` PDF** trong `data/published` · **`192` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`, đã khóa `test_dot275..282`, `test_dot287`, `test_dot290`).
- Nhân Tướng nối **`132/132` ấn phẩm** (`#1448`, `191` PDF) · Tử Vi tổng mục lục `42` Định Lý Gốc (`#1455`, `#1465`).
- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-zHVfRZYW.js`)
- **`battu-plain-vi-card`**, **`battu-holistic-imagery`** (`ADR-0052/0053/0054`) và **`battu-three-bridge`** (`ADR-0055` Chu Dịch × Đông Y) đã hiện diện trong `BatTuPanel-Bl4nl45Z.js`.
- Trước đó `oz-kiem-dinh` đã chốt đóng trọn `YICHRONOS-338`, `PR #1341` DST (`f673f4161`), `YICHRONOS-340`, `341A`, Tầng 1 `#1375` (`12/12` mẫu), và `95%` `341B` (mã nguồn `origin/main` hiện không còn chuỗi số nền `43.046.721`).

## Đã gộp `main` (`578d725e5`), chờ bản dựng frontend mới hoàn tất rollout
- **Bát Tự (`ADR-0052–0055`, Vòng 1→4):** `#1371`, `#1374`, `#1383`, `#1388`, `#1391`, `#1398`, `#1409`, `#1416`, `#1426`, `#1432`, `#1436`, `#1444`, `#1456`, **`#1461`** (`holistic_verifier v2`, tổ hợp toàn cục + `battu-combo-checks`), **`#1469`** (`gate_files 349→350`).
- **Liên môn & nền tảng:** `#1419` (`engine/cross_paradigm/plain_tiers.py`, đã phủ `làm đứt van chế Sát` & `tỷ lệ lực nâng đỡ bản mệnh`), `#1420` (lược URN nội bộ 12 chuyên khảo `tu-vi-tet-*`), `#1448` (Nhân Tướng `132/132`), `#1455/#1458/#1465/#1468` (Tử Vi), `#1471` (`YICHRONOS-343` Gieo Duyên).

## Đang mở / vừa chốt
- **PR `#1477` (Đợt 292 · `ADR-0054`):** Cặp Hình Tượng Kép (*Thiên nhiên + Đời sống 2027*) cho 10/10 nhãn Cách cục phổ thông (kể cả `Kình Dương cách`) trong `BatTuPanel.vue` — đã `ĐẠT 0/0/0/0` kiểm toán, đang chờ CI xanh để gộp.

## Bước tiếp theo
1. Gộp `#1477` khi CI xanh; xác nhận `battu-combo-checks` (`#1461`) và `battu-cachcuc-dual` (`#1477`) lên sống trên `kinhdich.online`.
2. Kiểm tra nốt `trang_hoi_tu.py:502` (chuỗi gốc `tỷ lệ lực nâng đỡ bản mệnh`, đã có bộ lọc ở `plain_tiers.py` và test xác nhận trong `test_trang_hoi_tu_12_mon.py`).
3. Mời `oz-kiem-dinh` chốt đóng `339`, `342`, `343` (`#1471`), `#1373` (khi hồi `429`), `#1413` và `#1461`.

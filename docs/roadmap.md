# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `53da95e2d`) · **Live `https://kinhdich.online`:** **`5710abe3b`** (`assets/index-zHVfRZYW.js`, `5/5` dịch vụ khỏe, **30/30** hồ sơ Vòng 4 ở `trang_hoi_tu_v2_4layer_0052_0054_2.0`). **Ca 344–346 đã đóng trọn `340`, `341A`, `342`, `#1341`, `#1405`, `#1414`, `#1420`, `#1424`, `#1430` (`0/12`) và Wave 5 đã đóng `#1451` (`HTTP 200 = 0`, `urn_null = 0`).** **Chờ GHCR Wave 6 (`53da95e2d`):** `#1455` (`42` Định Lý), `#1458`, `#1461`, `#1468`, `#1470`, `#1471` (`343`), `#1474` (`0` `.md`).

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`53da95e2d` / live `zHVfRZYW`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`247` sách `content.md`** · **`197` PDF** trong `data/published` · **`191` PDF nhúng `Dockerfile`** (`192` dòng `.pdf` gồm chú thích) · Nhân Tướng **`132/132` ấn phẩm** (`191` PDF, `#1448`) · Bát Tự Thực Chứng `v15.0` sạch **`0` tên `.md`** (`#1474`) | Tái dựng PDF `luc-hao-mai-hoa-lien-hoa` khi có `fpdf2` | `#1443`, `#1448`, `#1459`, `#1462`, `#1474` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0054`)** | **Live `zHVfRZYW`:** Vòng 4 hoàn tất **`30/30`** (`all_plain_clean: true`, `plain_leak_count: 0`, `backup_created: true`); `#1430` (`0/12` `đứt van` / `tỷ lệ lực`); `24` Định Lý (`#1447`) · **Trên `main`:** **`42` Định Lý Gốc** (`#1455`), `MuoiHaiCung`/`CapTrucPanel` (`#1458`), `holistic_verifier v2` (`#1461`), `DaiVan`/`LuuNien`/`VanHan` race guards (`#1468`/`#1470`), `GieoDuyenPanel` (`#1471`) | Triển khai Wave 6 (`53da95e2d`) xác nhận `/api/tu-vi/dinh-ly-goc == 42` & đóng `YICHRONOS-343` | `#1419`, `#1430`, `#1447`, `#1455`, `#1458`, `#1461`, `#1468`, `#1470`, `#1471` |
| **3. Bảo mật, API & Dọn rò rỉ** | **Đã đóng trên live:** `338–340`, `341A`, `342`, `#1341` DST, `#1420` (`96+24 → 0` URN), **`#1451`** (`HTTP 200 = 0`, `source_urn: null = 0` trên `/sach-12-tang`) · **Trên `main`:** `#1474` (`40 → 0` `.md` trên `bat-tu-thuc-chung-tong-hop` web + PDF v15.0) | Kiểm lại `#1373` (hồi `429`), xử lý chuỗi nền `43.046.721` (`341B`) & `6` Hán–Việt `bat-tu/luan-giai` công khai nếu mở cho khách | `#1401`, `#1411`, `#1420`, `#1451`, `#1471`, `#1474` |
| **4. Kiểm định & Hạ tầng (`350` cổng)** | **`tests/gate_files.txt = 350`** (`#1469`) · `def _dep_require_` trong `api/main.py` == **`2`** · Toàn bộ PR qua `oz-pr-auditor ĐẠT` (`0` P0/P1) + CI xanh trên `head_sha` | Giữ khoảng lặng merge để GHCR Wave 6 hoàn tất, triển khai & mời `oz-kiem-dinh` Ca 347 | `scripts/ci/gate.sh`, `#1469` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Vòng 4 (`decisions/0053`) live trên VPS:** sao lưu DB xong, tái tạo **`30/30`** bản ghi sang `trang_hoi_tu_v2_4layer_0052_0054_2.0` (`passed=30/30`, `plain_leak_count=0`, `isolation_passed=true`).
- [x] **Wave 5 live (`5710abe3b`, `assets/index-zHVfRZYW.js`):** đóng `#1451` (`HTTP 200 = 0`, `urn_null = 0` trên `core` 19/19 & `all` 36/36), `24` Định Lý Gốc (`#1447`).
- [x] **Đã gộp `main` (`53da95e2d`):** `#1471` (`YICHRONOS-343` Gieo Duyên `429/5xx` + nút tab Hồ sơ), `#1474` (gỡ `40/40` tên `.md` web + PDF v15.0, regex `O(n)`), cùng `#1448`, `#1455` (`42` Định Lý; `#1460` đã đóng do trùng), `#1458`, `#1461`, `#1462`, `#1465`, `#1468`, `#1469`, `#1470`.

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Triển khai Wave 6 (`53da95e2d`) khi GHCR xanh: xác nhận `/api/tu-vi/dinh-ly-goc == 42`, `bat-tu-thuc-chung-tong-hop` `0` `.md`, `GieoDuyenPanel` vá `429/5xx` + nút Hồ sơ.
2. Mời `oz-kiem-dinh` Ca 347 đóng `YICHRONOS-343`, kiểm lại `#1373` (khi hồi `429`) và xác nhận mắt `42` Định Lý + `#1458`.
3. Khi có `fpdf2`, tái dựng PDF `luc-hao-mai-hoa-lien-hoa`; cân nhắc gọn chuỗi số nền `43.046.721` (`341B`).

# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `494a6613f`) · **Live `https://kinhdich.online`:** **`d9b58bc66`** (`assets/index-DXqA77DL.js`, 5/5 dịch vụ khỏe). **Ca 344 đã chốt đóng trọn `YICHRONOS-340`, `341A`, Tầng 1 `#1375`, `95%` `341B` và `PR #1341` (DST).** **Đợi triển khai đợt 2:** `#1372/#1377/#1378/#1382/#1383/#1384/#1385/#1386/#1388/#1390/#1391/#1392/#1393/#1395/#1396/#1398/#1399/#1400/#1401/#1402/#1404/#1406/#1407/#1409/#1410/#1411/#1413/#1414`.

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`494a6613f` / live `DXqA77DL`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`227` sách `content.md`** · **`177` PDF** trong `data/published` · **`172` dòng `.pdf` trong `Dockerfile`** · Nhân Tướng nối trọn **`112/112` ấn phẩm** (cặp `#55–#56`, `171` PDF) | Mở rộng tiếp theo `120/120` (`#1418`) | `#1337`, `#1393`, `#1404`, `#1410` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0054`)** | **Live `DXqA77DL`:** Ca 344 xác nhận Tầng 1 `#1375` đạt (`12/12` `M01..M12`, `0` lỗi DOM) · **Trên `main`:** nối Nhân Tướng 15s + Kỳ Môn/Hà Lạc (`#1406`), dọn `%` thập phân Tầng 1 & gập Tầng 3 Bát Tự (`#1413`), `ThuocTuSoi4NacCard` nối vào `NhanTuongPanel` (`#1414`), `hinh_tuong_mua` (`#1398/#1409`), `goc_khi.json` `80→76` (`#1407`), `DinhLyGocPanel` (`#1377/#1378`), `0054` (`#1383/#1385/#1386/#1391/#1392/#1395/#1399`) | Gộp `#1419` (Vòng 4 cache 3 Tầng, `plain_tiers.py`), triển khai đợt 2 & dọn `đứt van chế Sát` ở `plain_tiers.py` | `#1372`, `#1373`, `#1375`, `#1406`, `#1409`, `#1413`, `#1414`, `#1419` |
| **3. Bảo mật, API & Dọn rò rỉ** | **Ca 344 đã đóng trọn:** `PR #1341` (`f673f4161`, kiểm live `2edda608b`), `YICHRONOS-340`, `341A`; `341B` đạt `95%` (còn chuỗi số nền `43.046.721`) · **Trên `main`:** `342` (`#1384`), đóng 2 sót P2 `339` (`#1401`), giữ `when_ast` & `is_internal_source_urn()` (`#1411`) | Gộp `#1420` (lược bỏ 96+24 vết `urn:yi:repo:` trên 12 chuyên khảo `tu-vi-tet-*`) & tái dựng PDF `luc-hao-mai-hoa-lien-hoa` khi có `fpdf2` | `#1341`, `#1384`, `#1401`, `#1411`, `#1420` |
| **4. Kiểm định & Hạ tầng (`341` cổng)** | **`tests/gate_files.txt = 341`** (`EXPECTED_FILES=341`) · Toàn bộ PR gộp qua `oz-pr-auditor ĐẠT` (`0` P0/P1) + CI xanh trên `head_sha` | Triển khai bản dựng Docker `main` đợt 2 & mời kiểm định `339–342`, `#1373` (khi hồi `429`), `#1413` | `scripts/ci/gate.sh`, `#1416` (`341→348`) |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Nghiệm thu Ca 344 (`d9b58bc66`):** đóng trọn `340`, `341A`, Tầng 1 `#1375`, `95%` `341B`; trước đó đóng `338` & `PR #1341` (`f673f4161`, kiểm live `2edda608b`).
- [x] **Đã gộp `main` (`494a6613f`):** `#1401`, `#1404`, `#1406`, `#1407`, `#1409`, `#1410`, `#1411`, `#1413`, `#1414` (và `#1372/#1377/#1378/#1382/#1383/#1384/#1385/#1386/#1388/#1390/#1391/#1392/#1393/#1395/#1396/#1398/#1399/#1400/#1402`).

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Gộp `#1419` (Vòng 4 cache 3 Tầng, đã `ĐẠT`) & `#1420` (lược bỏ URN nội bộ 12 chuyên khảo `tu-vi-tet-*`, đã `ĐẠT`) khi CI xanh.
2. Triển khai bản dựng Docker `main` mới nhất lên `https://kinhdich.online`, đo sống & mời `oz-kiem-dinh` chốt đóng `339`, `342`, `#1373` và `#1413`.
3. Vá thêm 2 mẫu câu Tầng 2/3 từ Ca 344 (`đứt van chế Sát`, `tỷ lệ lực nâng đỡ bản mệnh`) trong `engine/cross_paradigm/plain_tiers.py` sau khi `#1419` gộp.

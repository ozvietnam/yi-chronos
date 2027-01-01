# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `479d39196`) · **Live `https://kinhdich.online`:** `assets/index-BZcLsyXF.js` (`BatTuPanel-CDh1GEmS.js`, `/api/health` → `200`, `/api/bat-tu/holistic` → `401` chủ đích). **`14/14` điểm kiểm sống (`12/12` khối + `v4`); `origin/main` đã lên `holistic_verifier` `v5` (`#1561`) & `415` mục chuẩn.**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`479d39196` / live `BZcLsyXF`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`271` sách `content.md`** · **`221` PDF** trong `data/published` · **`216` dòng `.pdf` trong `Dockerfile`** | Duy trì kiểm PD sạch, tái dựng PDF khi đổi nguồn | `#1448`, `#1464`, `#1474` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **`415` mục chuẩn** (`405` Python + `10` JS Cách cục) · Live **`14/14`** (`v4` đã chạy sống) · `main` có thêm **`battu-daymaster-plain`** (`#1559`) & **`v5`** (`#1561`) | Chờ rollout `479d39196` ra live & gộp `#1555` (`layer1_plain_index.py`) | `#1542`, `#1545`, `#1556`, `#1558`, `#1559`, `#1561` |
| **3. Bảo mật, API & Dọn rò rỉ** | `POST /api/bat-tu/holistic` giữ `HTTP 401` chủ đích (`ADR-0055`); `0` vết `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`); `buildBatTuShareText` Zero-PII | Chốt đóng `339`, `342`, `343` trên live | `#1341`, `#1420`, `#1436`, `#1508`, `#1558` |
| **4. Kiểm định & Hạ tầng (`350` cổng)** | **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`) · **`314` PR luồng `yi-bat-tu`** qua `oz-pr-auditor ĐẠT` (`0` P0/P1/P2) + CI xanh | Gộp `#1555`, `#1566` đang chờ CI | `scripts/ci/gate.sh`, `#1556`, `#1561` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `314` PR luồng `yi-bat-tu`:** live `index-BZcLsyXF.js` đạt **`14/14` điểm kiểm** (`v4`); `main` hoàn tất **`415` mục chuẩn**, khóa JS↔Python (`#1556`), nối & hiện `day_master_plain`/`day_element_plain` (`#1558`, `#1559`), và nâng `holistic_verifier` lên **`v5`** (`#1561`).

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Gộp `#1555` (`layer1_plain_index.py`) và `#1566` (`gieo_duyen.py` tái dùng `TU_HINH`) sau khi CI xanh.
2. Xác minh sống `battu-daymaster-plain` (`#1559`) và `v5` (`#1561`) khi `deploy.yml` hoàn tất.

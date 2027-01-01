# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `03723298d`) · **Live `https://kinhdich.online`:** `assets/index-Bod2VlzJ.js` (`BatTuPanel-Dzx9ryxc.js`, `LifeOverviewModal-tP5LDCrd.js`, `/api/health` → `200`, `/api/bat-tu/holistic` & `/compatibility` → `401`). **`37/37` điểm kiểm sống XANH ĐỦ (chờ rollout `#1717` + `#1718` → `44/44`); `main` đạt `367` PR & `holistic_verifier v6`.**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`03723298d` / live `Bod2VlzJ`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`305` sách `content.md`** · **`253` PDF** trong `data/published` · **`248` dòng `.pdf` trong `Dockerfile`** | Giữ sạch nguồn PD & `_safe_text` ở Báo Mệnh PDF (`#1706`) | `#1691`, `#1706`, `#1464` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **`445` mục chuẩn** · **`5/5` Dụng Thần** · **`holistic_verifier v6`** · **`37/37` sống XANH** (chờ `#1717`/`#1718` → `44/44`) | Gộp `#1725` (`hon_nhan.py`) & hiển thị lên `BatTuPanel.vue` | `#1708`–`#1720`, `Bod2VlzJ` |
| **3. Bảo mật, API & Dọn rò rỉ** | `holistic` & `compatibility` & `marriage-compat` giữ `HTTP 401`; rào y khoa mục VIII `#1717`; `0` vết `43.046.721` | Thêm rào y khoa dưới bảng 12 canh giờ (`P3 #1718`) | `#1706`, `#1709`, `#1717` |
| **4. Kiểm định & Hạ tầng (`351` cổng)** | **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`) · **`367` PR luồng `yi-bat-tu`** qua `oz-pr-auditor ĐẠT` (`0` P0/P1/P2) + CI xanh | Duy trì `ĐẠT 0/0/0` trước khi gộp | `scripts/ci/gate.sh`, `#1706`–`#1720` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `367` PR, LIVE `37/37` & `holistic_verifier v6`:** gộp **`#1706`–`#1711`**, **`#1716`–`#1720`** (đồng bộ 3 miền Sức khỏe/Sự nghiệp/Tài vận, `marriage_compat.py`, `khong_gio_sinh.py`, `LifeOverviewModal` mục IV/VIII, `BatTuPanel` 5 khối mới, `holistic_verifier v6`). Xác nhận **`37/37` xanh** trên `index-Bod2VlzJ.js`.
- [x] **Mốc `358` PR & Báo cáo 10 mục miễn phí:** gộp **`#1690`**, **`#1691`**, **`#1692`**, **`#1694`**.

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Gộp `#1725` (`hon_nhan.py` — hoàn tất 4/4 miền đời sống) và hiển thị lên `BatTuPanel.vue` kèm rào y khoa bảng 12 canh giờ.
2. Xác nhận **`44/44` xanh sống** sau rollout `03723298d`.

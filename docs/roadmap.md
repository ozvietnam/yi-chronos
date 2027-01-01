# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `b94ab6093`) · **Live `https://kinhdich.online`:** `assets/index-BfJeazGp.js` (`BatTuPanel-C9IMvutz.js`, `/api/health` → `200`, `/api/bat-tu/holistic` → `401` chủ đích). **`25/25` điểm kiểm sống XANH ĐỦ (`FAIL=[]`); `main` đạt `346` PR & `445` mục chuẩn.**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`b94ab6093` / live `BfJeazGp`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`293` sách `content.md`** · **`243` PDF** trong `data/published` · **`238` dòng `.pdf` trong `Dockerfile`** | Duy trì kiểm PD sạch, tái dựng PDF khi đổi nguồn | `#1448`, `#1464`, `#1474` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **`445` mục chuẩn** · **`4/5` phép cân bằng Dụng Thần** · **`25/25` sống XANH** · `compatibility.py` đã gắn đủ 6 trường (`#1656`) | Gộp `#1664` (`QuickTasksPanel.vue` hộp Hợp tuổi) | `#1654`, `#1656`, `BfJeazGp` |
| **3. Bảo mật, API & Dọn rò rỉ** | `POST /api/bat-tu/holistic` & `/compatibility` giữ `HTTP 401`; đóng sạch 3 P3 (`#1633`, `#1634`, `#1643`); `0` vết `43.046.721` | Giữ `0` P0/P1/P2/P3 cho các PR kế | `#1654`, `#1655`, `#1656` |
| **4. Kiểm định & Hạ tầng (`350` cổng)** | **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`) · **`346` PR luồng `yi-bat-tu`** qua `oz-pr-auditor ĐẠT` (`0` P0/P1/P2) + CI xanh | Gộp `#1664` khi ĐẠT và CI xanh | `scripts/ci/gate.sh`, `#1653`–`#1656` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `346` PR & LIVE `25/25`:** gộp **`#1653`–`#1656`** (đóng sạch P3 `#1633/#1634/#1643`, nối tương hợp 2 lá số kèm fallback chiều nghịch), xác nhận **`25/25` điểm kiểm XANH** trên `index-BfJeazGp.js`.

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Gộp `#1664` (`QuickTasksPanel.vue` hiển thị 6 trường tương hợp 2 lá số).
2. Xác minh sống 6 thẻ `compat-*` sau khi `#1664` triển khai.

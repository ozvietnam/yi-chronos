# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `b4cfd773f`) · **Live `https://kinhdich.online`:** `assets/index-oDrper-t.js` (`BatTuPanel-CqdXkPBl.js`, `LifeOverviewModal-Co1en5KX.js`, `/api/health` → `200`, `/api/bat-tu/holistic` & `/compatibility` → `401`). **`39/39` điểm kiểm sống XANH ĐỦ (chờ rollout `b4cfd773f` → `52/52`); `main` đạt `372` PR & 4/4 miền đời sống.**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`b4cfd773f` / live `oDrper-t`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`309` sách `content.md`** · **`257` PDF** trong `data/published` · **`252` dòng `.pdf` trong `Dockerfile`** | Nối Cặp Hình Tượng Kép vào `II. Lưu niên` & `4/4` chương Báo Mệnh PDF | `#1691`, `#1706`, `#1464` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **`445` mục chuẩn** · **`5/5` Dụng Thần** · **`4/4` miền đời sống** · **`holistic_verifier v6`** · **`39/39` sống XANH** | Xác minh `52/52` sống sau rollout `b4cfd773f` | `#1725`–`#1732`, `oDrper-t` |
| **3. Bảo mật, API & Dọn rò rỉ** | `holistic`/`compatibility`/`marriage-compat` giữ `HTTP 401`; rào y khoa mục VIII & bảng 12 canh giờ; `0` vết `43.046.721` | Giữ `0` P0/P1/P2 toàn chuỗi | `#1717`, `#1727`, `#1731` |
| **4. Kiểm định & Hạ tầng (`351` cổng)** | **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`) · **`372` PR luồng `yi-bat-tu`** (`14/14` liên tiếp `ĐẠT 0/0/0` + CI xanh) | Duy trì `ĐẠT 0/0/0` trước khi gộp | `scripts/ci/gate.sh`, `#1706`–`#1732` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `372` PR, LIVE `39/39` & 4/4 miền đời sống:** gộp **`#1725`–`#1732`** (`hon_nhan.py`, `BatTuPanel` Hôn nhân & rào y khoa 12 canh giờ, `life_overview.py` + `LifeOverviewModal` mục VII 4 khối). Đạt **`14/14` liên tiếp `ĐẠT 0/0/0`**; live `index-oDrper-t.js` xanh **`39/39`**.
- [x] **Mốc `367` PR & `holistic_verifier v6`:** gộp **`#1706`–`#1720`**.

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Nối Cặp Hình Tượng Kép vào `II. Lưu niên` và `4/4` chương đời sống của Báo Mệnh PDF (`engine/bat_tu/bao_menh_pdf.py`).
2. Xác nhận **`52/52` xanh sống** sau rollout `b4cfd773f`.

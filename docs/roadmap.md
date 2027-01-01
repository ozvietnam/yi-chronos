# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `b4909a80b`) · **Live `https://kinhdich.online`:** `assets/index-BV14H8qR.js` (`BatTuPanel-BimL13Kv.js`, `LifeOverviewModal-CmXusjiG.js`, `/api/health` → `200`, `/api/bat-tu/holistic` & `/compatibility` → `401`). **`48/48` điểm kiểm sống XANH ĐỦ (chờ rollout `#1732` → `52/52`); `main` đạt `374` PR (`16/16` liên tiếp `ĐẠT 0/0/0`).**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`b4909a80b` / live `BV14H8qR`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`313` sách `content.md`** · **`261` PDF** trong `data/published` · **`256` dòng `.pdf` trong `Dockerfile`** | Bổ sung `holistic_verifier v6` vào trang `0. Đọc nhanh` PDF | `#1706`, `#1739`, `#1464` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **`445` mục chuẩn** · **`5/5` Dụng Thần** · **`4/4` miền đời sống** · **`48/48` sống XANH** (`9/9` khối `BatTuPanel` mới) | Hiển thị chip `TKDX`/`THVX` (`v6`) lên `BatTuPanel.vue` | `#1725`–`#1739`, `BV14H8qR` |
| **3. Bảo mật, API & Dọn rò rỉ** | `holistic`/`compatibility`/`marriage-compat` giữ `HTTP 401`; `_safe_text` PDF; `0` vết `43.046.721` | Giữ `0` P0/P1/P2 toàn chuỗi | `#1727`, `#1731`, `#1739` |
| **4. Kiểm định & Hạ tầng (`351` cổng)** | **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`) · **`374` PR luồng `yi-bat-tu`** (`16/16` liên tiếp `ĐẠT 0/0/0` + CI xanh) | Duy trì `ĐẠT 0/0/0` trước khi gộp | `scripts/ci/gate.sh`, `#1706`–`#1739` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `374` PR, LIVE `48/48` & Báo Mệnh PDF `4/4` chương:** gộp **`#1738`** (docs `372`), **`#1739`** (`II. Lưu niên` + `III–VI` Báo Mệnh PDF). Đạt **`16/16` liên tiếp `ĐẠT 0/0/0`**; live `index-BV14H8qR.js` xanh **`48/48`**.
- [x] **Mốc `372` PR & 4/4 miền đời sống:** gộp **`#1725`–`#1732`**.

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Đưa `holistic_verifier v6` vào trang `0. Đọc nhanh` Báo Mệnh PDF & chip `TKDX`/`THVX` lên `BatTuPanel.vue`.
2. Xác nhận **`52/52` xanh sống** sau rollout `#1732`.

# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `531e46950`) · **Live `https://kinhdich.online`:** `assets/index-DZaghcoQ.js` (`BatTuPanel-xCksj_H8.js`, `LifeOverviewModal-wjDIinTo.js`, `/api/health` → `200`, `/api/bat-tu/holistic` & `/compatibility` → `401`). **`52/52` điểm kiểm sống XANH ĐỦ (chờ rollout `#1751` → `54/54`); `main` đạt `377` PR (`19/19` liên tiếp `ĐẠT 0/0/0`).**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`531e46950` / live `DZaghcoQ`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`315` sách `content.md`** · **`263` PDF** trong `data/published` · **`258` dòng `.pdf` trong `Dockerfile`** | Duy trì `_safe_text` & `holistic_verifier v6` PDF (`#1749`) | `#1739`, `#1749`, `#1464` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **`445` mục chuẩn** · **`5/5` Dụng Thần** · **`4/4` miền** · **`10/10` Báo cáo** · **`52/52` sống XANH** | Xác minh `54/54` sống sau rollout `#1751` | `#1749`–`#1751`, `DZaghcoQ` |
| **3. Bảo mật, API & Dọn rò rỉ** | `holistic`/`compatibility`/`marriage-compat` giữ `HTTP 401`; vá `v-if` `#1751`; `0` vết `43.046.721` | Đóng P3 `#1720` (`"trong lá"`) & chép `TKDX`/`THVX` (0 PII) | `#1739`, `#1749`, `#1751` |
| **4. Kiểm định & Hạ tầng (`351` cổng)** | **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`) · **`377` PR luồng `yi-bat-tu`** (`19/19` liên tiếp `ĐẠT 0/0/0` + CI xanh) | Duy trì `ĐẠT 0/0/0` trước khi gộp | `scripts/ci/gate.sh`, `#1706`–`#1751` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `377` PR, LIVE `52/52` & `holistic_verifier v6` PDF+UI:** gộp **`#1749`**, **`#1750`**, **`#1751`** (`0/0/0/0` cả 3, nâng chuỗi **`19/19` liên tiếp `ĐẠT 0/0/0`**). Live `index-DZaghcoQ.js` xanh **`52/52`**.
- [x] **Mốc `374` PR & Báo Mệnh PDF `4/4` chương:** gộp **`#1738`**, **`#1739`**.

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Đóng P3 `#1720` (`"kề bên"` → `"trong lá"`) & thêm `TKDX`/`THVX` vào bản chép `copyTuTru` (0 PII).
2. Xác nhận **`54/54` xanh sống** sau rollout `#1751`.

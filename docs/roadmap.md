# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `5932d45b7`) · **Live `https://kinhdich.online`:** `assets/index-BiX3hwkn.js` (`BatTuPanel-COPcQx_b.js`, `HealthPanel-VKLpDBfY.js`, `LifeOverviewModal-XwXvkLwO.js`, `/api/health` → `200`, `/api/bat-tu/holistic`, `/compatibility` & `/marriage-compat` → `401`). **`62/62` điểm kiểm sống XANH ĐỦ (`FAIL=[]`); `main` đạt `405` PR (`47/47` liên tiếp `ĐẠT 0/0/0`).**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`5932d45b7` / live `BiX3hwkn`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`343` sách `content.md`** · **`291` PDF** trong `data/published` · **`286` dòng `.pdf` trong `Dockerfile`** | Duy trì `_safe_text`, `now_local` đúng múi giờ (`#1862`) | `#1749`, `#1862` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **`445` mục chuẩn** · **`16/16` từ điển + `tong_cach` + `nu_menh` + `benh_thuoc` sạch** · **`3/3` bề mặt `v6`** · **`62/62` sống XANH** | Làm sạch `life_overview.py` `STEM_PROFILE`/`VAI` | `#1850`–`#1880` |
| **3. Bảo mật, API & Múi giờ Quốc tế** | `holistic`/`compatibility`/`marriage-compat` `HTTP 401`; **4/4 chốt múi giờ QT + `bao_menh_pdf`**; ẩn `str(e)` ở `ha_lac`/`luu_van`; `0` vết `43.046.721` | Duy trì 0 rò traceback/lỗi thô | `#1805`, `#1862`, `#1870` |
| **4. Kiểm định & Hạ tầng (`351` cổng)** | **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`) · **`405` PR luồng `yi-bat-tu`** (`47/47` liên tiếp `ĐẠT 0/0/0` + CI xanh) | Tiếp tục `ĐẠT 0/0/0` + CI xanh trước mọi lần gộp | `scripts/ci/gate.sh`, `#1840`–`#1880` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `405` PR & LIVE `62/62` XANH ĐỦ:** gộp **`#1860`**, **`#1862`**, **`#1863`**, **`#1870`**, **`#1879`**, **`#1880`** (chuỗi **`47/47` liên tiếp `ĐẠT 0/0/0`**).
- [x] **Mốc `399` PR & Đồng bộ `3/3` bề mặt `holistic_verifier v6`:** gộp **`#1840`**, **`#1841`**, **`#1850`**, **`#1851`**, **`#1852`**.

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Đồng bộ ngôn từ đời thường 2027 cho `STEM_PROFILE`/`VAI` trong `engine/yi_wiki/life_overview.py` (`dot407`).

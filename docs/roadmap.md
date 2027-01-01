# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `2f957d566`) · **Live `https://kinhdich.online`:** `assets/index-KxYuMSHr.js` (`BatTuPanel-CHLQIz9X.js`, `HealthPanel-BODwV2Gu.js`, `LifeOverviewModal-CFRoEy2h.js`, `/api/health` → `200`, `/api/bat-tu/holistic`, `/compatibility` & `/marriage-compat` → `401`). **`59/59` điểm kiểm sống XANH ĐỦ (chờ rollout `#1852` → `62/62`); `main` đạt `399` PR (PR tài liệu này chốt `400` PR, `41/41` liên tiếp `ĐẠT 0/0/0`).**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`2f957d566` / live `KxYuMSHr`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`339` sách `content.md`** · **`287` PDF** trong `data/published` · **`282` dòng `.pdf` trong `Dockerfile`** | Duy trì `_safe_text` & `holistic_verifier v6` PDF (`#1749`) | `#1739`, `#1749`, `#1464` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **`445` mục chuẩn** · **`16/16` từ điển & bảng Thập Thần sạch** · **`3/3` bề mặt `v6`** · **`59/59` sống XANH** | Xác minh `62/62` sống sau rollout `#1852` | `#1840`, `#1850`, `#1851`, `#1852` |
| **3. Bảo mật, API & Múi giờ Quốc tế** | `holistic`/`compatibility`/`marriage-compat` `HTTP 401`; **4/4 chốt múi giờ QT đã vá** (`#1773`, `#1779`, `#1784`, `#1805`); `0` vết `43.046.721` | Rà biên `bao-menh-pdf` & múi giờ/kinh độ `compat` | `#1773`, `#1779`, `#1784`, `#1805` |
| **4. Kiểm định & Hạ tầng (`351` cổng)** | **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`) · **`399`→`400` PR luồng `yi-bat-tu`** (`41/41` liên tiếp `ĐẠT 0/0/0` + CI xanh) | Tiếp tục `ĐẠT 0/0/0` + CI xanh trước mọi lần gộp | `scripts/ci/gate.sh`, `#1706`–`#1852` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `399`→`400` PR, LIVE `59/59` & Đồng bộ `3/3` bề mặt `holistic_verifier v6`:** gộp **`#1840`**, **`#1841`**, **`#1850`**, **`#1851`**, **`#1852`** (chuỗi **`41/41` liên tiếp `ĐẠT 0/0/0`**).
- [x] **Mốc `394` PR & Làm sạch từ điển + bảng lõi Thập Thần:** gộp **`#1803`**, **`#1805`**, **`#1816`**, **`#1817`**, **`#1824`**, **`#1829`**.

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Xác minh **`62/62` xanh sống** trên `kinhdich.online` sau rollout `#1852`.
2. Rà biên xác thực `POST /api/bat-tu/bao-menh-pdf` (`api/main.py:2467`) và múi giờ/kinh độ `BatTuCompatibilityRequest` (`api/main.py:2362`).

# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `14a2bbc15`) · **Live `https://kinhdich.online`:** `assets/index-Znn8xfs-.js` (`HealthPanel-r3-3X3JA.js`, `BatTuPanel-CH8jklq9.js`, `/api/health` → `200`, `/api/bat-tu/holistic`, `/compatibility` & `/marriage-compat` → `401`). **`57/57` điểm kiểm sống XANH ĐỦ (chờ rollout `#1817` → `59/59`); `main` đạt `394` PR (`36/36` liên tiếp `ĐẠT 0/0/0`).**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`14a2bbc15` / live `Znn8xfs-`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`335` sách `content.md`** · **`283` PDF** trong `data/published` · **`278` dòng `.pdf` trong `Dockerfile`** | Duy trì `_safe_text` & `holistic_verifier v6` PDF (`#1749`) | `#1739`, `#1749`, `#1464` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **`445` mục chuẩn** · **`10/10` từ điển & bảng Thập Thần sạch** · **`57/57` sống XANH** | Đóng P3 `#1829` & xác minh `59/59` sống (`#1817`) | `#1816`, `#1817`, `#1824`, `#1829` |
| **3. Bảo mật, API & Múi giờ Quốc tế** | `holistic`/`compatibility`/`marriage-compat` `HTTP 401`; **4/4 chốt múi giờ QT đã vá** (`#1773`, `#1779`, `#1784`, `#1805`); `0` vết `43.046.721` | Duy trì đối chiếu 1:1 `Bát Tự` × `Tử Vi` & `ADR-0040` | `#1773`, `#1779`, `#1784`, `#1805` |
| **4. Kiểm định & Hạ tầng (`351` cổng)** | **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`) · **`394` PR luồng `yi-bat-tu`** (`36/36` liên tiếp `ĐẠT 0/0/0` + CI xanh) | Tiếp tục `ĐẠT 0/0/0` + CI xanh trước mọi lần gộp | `scripts/ci/gate.sh`, `#1706`–`#1829` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `394` PR & Làm sạch từ điển + bảng lõi Thập Thần:** gộp **`#1803`**, **`#1805`**, **`#1816`**, **`#1817`**, **`#1824`**, **`#1829`** (chuỗi **`36/36` liên tiếp `ĐẠT 0/0/0`**).
- [x] **Mốc `388` PR, LIVE `57/57` & Đóng trọn 3/3 lỗi múi giờ quốc tế:** gộp **`#1770`–`#1784`**.

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Đồng bộ trung lập giới `THAP_THAN_FAMILY["Chính Quan"]` (P3 `#1829`).
2. Xác minh **`59/59` xanh sống** trên `kinhdich.online` sau rollout `#1817`.

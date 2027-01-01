# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `14225721e`) · **Live `https://kinhdich.online`:** `assets/index-DmxP63jG.js` (`HealthPanel-BQAZgBlb.js`, `BatTuPanel-C52pYA7m.js`, `LifeOverviewModal-lc5w6ClT.js`, `/api/health` → `200`, `/api/bat-tu/holistic`, `/compatibility` & `/marriage-compat` → `401`). **`57/57` điểm kiểm sống XANH ĐỦ (`#1771` đã lên sống); `main` đạt `388` PR (`30/30` liên tiếp `ĐẠT 0/0/0`).**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`14225721e` / live `DmxP63jG`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`325` sách `content.md`** · **`273` PDF** trong `data/published` · **`268` dòng `.pdf` trong `Dockerfile`** | Duy trì `_safe_text` & `holistic_verifier v6` PDF (`#1749`) | `#1739`, `#1749`, `#1464` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **`445` mục chuẩn** · **`5/5` Dụng Thần** · **`4/4` miền** · **`10/10` Báo cáo** · **`57/57` sống XANH** | Giữ chuẩn `0` chữ Hán / `0` CSS rác / `0` PII | `#1770`, `#1771`, `DmxP63jG` |
| **3. Bảo mật, API & Múi giờ Quốc tế** | `holistic`/`compatibility`/`marriage-compat` `HTTP 401`; **3/3 lỗi múi giờ QT đã vá** (`#1773`, `#1779`, `#1784`); `0` vết `43.046.721` | Duy trì đối chiếu 1:1 `Bát Tự` × `Tử Vi` & `ADR-0040` | `#1773`, `#1779`, `#1784` |
| **4. Kiểm định & Hạ tầng (`351` cổng)** | **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`) · **`388` PR luồng `yi-bat-tu`** (`30/30` liên tiếp `ĐẠT 0/0/0` + CI xanh) | Tiếp tục `ĐẠT 0/0/0` + CI xanh trước mọi lần gộp | `scripts/ci/gate.sh`, `#1706`–`#1784` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `388` PR, LIVE `57/57` & Đóng trọn 3/3 lỗi múi giờ quốc tế:** gộp **`#1770`**, **`#1771`**, **`#1772`**, **`#1773`**, **`#1779`**, **`#1784`** (chuỗi **`30/30` liên tiếp `ĐẠT 0/0/0`**). Live `index-DmxP63jG.js` xanh **`57/57`**.
- [x] **Mốc `382` PR & Sức khỏe hai mắt + Sức khỏe sâu:** gộp **`#1755`**, **`#1756`**, **`#1758`**, **`#1761`**, **`#1762`**.

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Theo dõi chất lượng sống `57/57` trên `kinhdich.online` và xử lý phiếu liên đội mới (nếu phát sinh).
2. Giữ `0` PR tồn dư & `0` worktree tạm sau mỗi đợt gộp.

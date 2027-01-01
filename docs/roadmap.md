# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `a1c01dc5b`) · **Live `https://kinhdich.online`:** `assets/index-BkyK6IIj.js` (`BatTuPanel-B2B_TC2q.js`, `LifeOverviewModal-Cc78Ezom.js`, `/api/health` → `200`, `/api/bat-tu/holistic`, `/compatibility` & `/marriage-compat` → `401`). **`54/54` điểm kiểm sống XANH ĐỦ (`#1751` đã lên sống); `main` đạt `382` PR (`24/24` liên tiếp `ĐẠT 0/0/0`).**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`a1c01dc5b` / live `BkyK6IIj`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`317` sách `content.md`** · **`265` PDF** trong `data/published` · **`260` dòng `.pdf` trong `Dockerfile`** | Duy trì `_safe_text` & `holistic_verifier v6` PDF (`#1749`) | `#1739`, `#1749`, `#1464` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **`445` mục chuẩn** · **`5/5` Dụng Thần** · **`4/4` miền** · **`10/10` Báo cáo** · **`54/54` sống XANH** | Đưa `#1770` (`glossary`) & `#1771` (`HealthPanel`) lên sống | `#1749`–`#1762`, `BkyK6IIj` |
| **3. Bảo mật, API & Dọn rò rỉ** | `holistic`/`compatibility`/`marriage-compat` giữ `HTTP 401`; đóng P3 `#1720`; `0` vết `43.046.721`; rào y khoa `suc_khoe_sau` (`#1762`) | Duy trì `YICHRONOS-351-SK-01` & 0 PII bản sao chép (`#1758`) | `#1755`, `#1758`, `#1761`, `#1762` |
| **4. Kiểm định & Hạ tầng (`351` cổng)** | **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`) · **`382` PR luồng `yi-bat-tu`** (`24/24` liên tiếp `ĐẠT 0/0/0` + CI xanh) | Gộp `#1770`, `#1771` khi CI xanh | `scripts/ci/gate.sh`, `#1706`–`#1762` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `382` PR, LIVE `54/54` & Sức khỏe hai mắt + Sức khỏe sâu:** gộp **`#1755`**, **`#1756`**, **`#1758`**, **`#1761`**, **`#1762`** (`0/0/0/0` cả 5, chuỗi **`24/24` liên tiếp `ĐẠT 0/0/0`**). Live `index-BkyK6IIj.js` xanh **`54/54`**.
- [x] **Mốc `377` PR & `holistic_verifier v6` PDF+UI:** gộp **`#1749`**, **`#1750`**, **`#1751`**.

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Theo dõi CI & gộp `#1770` (`concept_glossary` 16/40 `plain_dual`) và `#1771` (`HealthPanel` Sức khỏe sâu & trung vận Cầu nối).
2. Xác minh các chỉ dấu `HealthPanel` mới trên `kinhdich.online` sau rollout `#1771`.

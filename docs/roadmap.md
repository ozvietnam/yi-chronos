# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `421cb712b`) · **Live `https://kinhdich.online`:** `assets/index-DYi5y3zJ.js` (`BatTuPanel-BocLGdSa.js`, `/api/health` → `200`, `/api/bat-tu/holistic` → `401` chủ đích). **`33/33` điểm kiểm sống XANH ĐỦ (`FAIL=[]`); `main` đạt `354` PR & Báo Mệnh PDF đời thường 2027.**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`421cb712b` / live `DYi5y3zJ`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`299` sách `content.md`** · **`247` PDF** trong `data/published` · **`242` dòng `.pdf` trong `Dockerfile`** | Bổ sung `10×12` mùa sinh & Đại Vận vào Báo Mệnh PDF | `#1679`, `#1464`, `#1474` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **`445` mục chuẩn** · **`5/5` phép cân bằng Dụng Thần** · **`33/33` sống XANH** (`27/27` + `6/6` `compat-*`) · PDF `#1679` | Nối `life_overview.py` (Báo cáo 10 mục miễn phí) | `#1678`, `#1679`, `DYi5y3zJ` |
| **3. Bảo mật, API & Dọn rò rỉ** | `POST /api/bat-tu/holistic` & `/compatibility` giữ `HTTP 401`; thoát HTML `_safe_text` ở PDF; `0` vết `43.046.721` | Giữ `0` P0/P1/P2/P3 toàn chuỗi | `#1655`, `#1667`, `#1679` |
| **4. Kiểm định & Hạ tầng (`351` cổng)** | **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`) · **`354` PR luồng `yi-bat-tu`** qua `oz-pr-auditor ĐẠT` (`0` P0/P1/P2) + CI xanh | Duy trì `ĐẠT 0/0/0` trước khi gộp | `scripts/ci/gate.sh`, `#1677`–`#1679` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `354` PR & LIVE `33/33`:** gộp **`#1677`**, **`#1678`**, **`#1679`** (Báo Mệnh PDF đời thường 2027), xác nhận **`33/33` điểm kiểm XANH** trên `index-DYi5y3zJ.js`.

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Mở rộng trang đọc nhanh Báo Mệnh PDF (`10×12` mùa sinh, Chu Dịch × Đông Y, Đại Vận hiện tại).
2. Nối Cặp Hình Tượng Kép vào `engine/yi_wiki/life_overview.py`.

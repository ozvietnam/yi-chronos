# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `b0b6e472f`) · **Live `https://kinhdich.online`:** `assets/index-BfJeazGp.js` (`BatTuPanel-C9IMvutz.js`, `/api/health` → `200`, `/api/bat-tu/holistic` → `401` chủ đích). **`25/25` điểm kiểm sống XANH ĐỦ (`FAIL=[]`); `main` đạt `351` PR & `5/5` phép cân bằng Dụng Thần.**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`b0b6e472f` / live `BfJeazGp`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`297` sách `content.md`** · **`247` PDF** trong `data/published` · **`242` dòng `.pdf` trong `Dockerfile`** | Đưa Cặp Hình Tượng Kép vào PDF Báo Mệnh | `#1448`, `#1464`, `#1474` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **`445` mục chuẩn** · **`5/5` phép cân bằng Dụng Thần** (`#1667`) · 8 chu kỳ Đại Vận (`#1668`/`#1670`) · hộp Hợp tuổi (`#1664`) | Xác minh sống `compat-*` & `battu-daivan-plain` | `#1664`, `#1667`, `#1668`, `#1670` |
| **3. Bảo mật, API & Dọn rò rỉ** | `POST /api/bat-tu/holistic` & `/compatibility` giữ `HTTP 401`; `0` P0/P1/P2 toàn chuỗi; `0` vết `43.046.721` | Khóa auto-hide test P3 `#1664` | `#1655`, `#1656`, `#1667` |
| **4. Kiểm định & Hạ tầng (`350` cổng)** | **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`) · **`351` PR luồng `yi-bat-tu`** qua `oz-pr-auditor ĐẠT` (`0` P0/P1/P2) + CI xanh | Duy trì `ĐẠT 0/0/0` trước khi gộp | `scripts/ci/gate.sh`, `#1664`–`#1670` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `351` PR & `5/5` phép cân bằng Dụng Thần:** gộp **`#1664`**, **`#1665`**, **`#1667`** (`Thông Quan`), **`#1668`** (8 chu kỳ Đại Vận), **`#1670`** (hiển thị `Thông Quan` + Đại Vận).

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Đưa Cặp Hình Tượng Kép vào `engine/bat_tu/bao_menh_pdf.py`.
2. Xác minh sống `compat-*` (`#1664`) và `battu-daivan-plain` (`#1670`).

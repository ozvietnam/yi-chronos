# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `af8cd80a8`) · **Live `https://kinhdich.online`:** `assets/index-DYi5y3zJ.js` (`BatTuPanel-BocLGdSa.js`, `LifeOverviewModal-BcWWOOZg.js`, `/api/health` → `200`, `/api/bat-tu/holistic` → `401` chủ đích). **`33/33` điểm kiểm sống XANH ĐỦ (chờ `deploy.yml` rollout `#1694` → `37/37`); `main` đạt `358` PR.**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`af8cd80a8` / live `DYi5y3zJ`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`301` sách `content.md`** · **`249` PDF** trong `data/published` · **`244` dòng `.pdf` trong `Dockerfile`** | Vá P3 bảo vệ Đại Vận tối thiểu ở Báo Mệnh PDF (`#1691`) | `#1679`, `#1691`, `#1464` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **`445` mục chuẩn** · **`5/5` phép cân bằng Dụng Thần** · **`33/33` sống XANH** (chờ `#1694` → `37/37`) · `LifeOverviewModal` `#1692`/`#1694` | Nối Đại Vận `stem_plain`/`nap_am_plain` vào mục 4 `life_overview.py` | `#1691`, `#1692`, `#1694` |
| **3. Bảo mật, API & Dọn rò rỉ** | `POST /api/bat-tu/holistic` & `/compatibility` giữ `HTTP 401`; thoát HTML `_safe_text` ở PDF; `0` vết `43.046.721` | Giữ `0` P0/P1/P2 toàn chuỗi | `#1655`, `#1667`, `#1691` |
| **4. Kiểm định & Hạ tầng (`351` cổng)** | **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`) · **`358` PR luồng `yi-bat-tu`** qua `oz-pr-auditor ĐẠT` (`0` P0/P1/P2) + CI xanh | Duy trì `ĐẠT 0/0/0` trước khi gộp | `scripts/ci/gate.sh`, `#1690`–`#1694` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `358` PR & Báo cáo 10 mục miễn phí:** gộp **`#1690`**, **`#1691`** (mở rộng Báo Mệnh PDF: `10×12` mùa sinh, Chu Dịch × Đông Y, Đại Vận hiện tại), **`#1692`** (`life_overview.py`), **`#1694`** (`LifeOverviewModal.vue` — chờ `deploy.yml` → `37/37`).
- [x] **Mốc `354` PR & LIVE `33/33`:** gộp **`#1677`**, **`#1678`**, **`#1679`** (Báo Mệnh PDF đời thường 2027), xác nhận **`33/33` điểm kiểm XANH** trên `index-DYi5y3zJ.js`.

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Nối `stem_plain` & `nap_am_plain` Đại Vận vào `engine/yi_wiki/life_overview.py` và vá P3 bảo vệ Đại Vận tối thiểu ở `bao_menh_pdf.py`.
2. Xác nhận **`37/37` xanh sống** sau rollout `#1694` và hiển thị Đại Vận đời thường ở mục 4 `LifeOverviewModal.vue` (sau `#1698`).

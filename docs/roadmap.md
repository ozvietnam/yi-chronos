# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `df0fdb34c`) · **Live `https://kinhdich.online`:** `assets/index-CgpU-olf.js` (`BatTuPanel-CHYthINJ.js`, `/api/health` → `200`, `/api/bat-tu/holistic` → `401` chủ đích). **`20/22` điểm kiểm sống (`#1606`, `#1631` chờ `deploy.yml` → `24/24`); `main` đạt `338` PR & `445` mục chuẩn.**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`df0fdb34c` / live `CgpU-olf`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`287` sách `content.md`** · **`237` PDF** trong `data/published` · **`232` dòng `.pdf` trong `Dockerfile`** | Duy trì kiểm PD sạch, tái dựng PDF khi đổi nguồn | `#1448`, `#1464`, `#1474` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **`445` mục chuẩn** (`435` Python / `16` bảng + `10` JS Cách cục) · đã nối & hiện `luc_than_plain` (`#1628`, `#1631`) và `benh_duoc` (`#1634`) | Gộp `#1640`, `#1641` (`phu_uc`, `tong_cach`); xác minh sống `24/24` | `#1628`, `#1631`, `#1633`, `#1634` |
| **3. Bảo mật, API & Dọn rò rỉ** | `POST /api/bat-tu/holistic` giữ `HTTP 401` (`ADR-0055`, **`11` khóa cộng thêm**); rào phi y khoa `benh_thuoc`; `0` vết `43.046.721` | Chốt đóng `339`, `342`, `343` trên live | `#1591`, `#1633`, `#1634` |
| **4. Kiểm định & Hạ tầng (`350` cổng)** | **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`) · **`338` PR luồng `yi-bat-tu`** qua `oz-pr-auditor ĐẠT` (`0` P0/P1/P2) + CI xanh | Gộp `#1640`, `#1641` (`ĐẠT 0/0/0/0`) đang chờ CI | `scripts/ci/gate.sh`, `#1631`, `#1633`, `#1634` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `338` PR luồng `yi-bat-tu`:** đã gộp **`#1628`**, **`#1629`**, **`#1631`**, **`#1633`**, **`#1634`** (nối & hiện Lục Thân trung lập giới, `dung_than_method_plain` trên `/holistic`, và `benh_duoc` phi y khoa).

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Gộp `#1640` (`phu_uc_route`) & `#1641` (`tong_cach_route`) khi CI xanh.
2. Xác minh sống **`24/24`** (`battu-tuevan-plain`, `battu-tinhlam-plain`, `battu-boncung-plain`, `battu-lucthan-plain`) khi `deploy.yml` hoàn tất.

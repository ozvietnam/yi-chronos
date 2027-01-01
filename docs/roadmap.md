# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `6ba84e33c`) · **Live `https://kinhdich.online`:** `assets/index-CgpU-olf.js` (`BatTuPanel-CHYthINJ.js`, `/api/health` → `200`, `/api/bat-tu/holistic` → `401` chủ đích). **`20/22` điểm kiểm sống (`dungthan-plain` + 2 dòng chép đã lên); `main` đạt `445` mục chuẩn.**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`6ba84e33c` / live `CgpU-olf`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`283` sách `content.md`** · **`233` PDF** trong `data/published` · **`228` dòng `.pdf` trong `Dockerfile`** | Duy trì kiểm PD sạch, tái dựng PDF khi đổi nguồn | `#1448`, `#1464`, `#1474` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **`445` mục chuẩn** (`435` Python / `16` bảng + `10` JS Cách cục) · Live **`20/22`** (`#1606` chờ `deploy.yml`) | Xác minh sống **`22/22`** & gộp `#1628` (`luc_than_plain` wiring) | `#1605`, `#1606`, `#1614`, `#1619` |
| **3. Bảo mật, API & Dọn rò rỉ** | `POST /api/bat-tu/holistic` giữ `HTTP 401` (`ADR-0055`, `10` khóa cộng thêm); `0` vết `43.046.721`; `buildBatTuShareText` Zero-PII | Chốt đóng `339`, `342`, `343` trên live | `#1579`, `#1591`, `#1593` |
| **4. Kiểm định & Hạ tầng (`350` cổng)** | **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`) · **`333` PR luồng `yi-bat-tu`** qua `oz-pr-auditor ĐẠT` (`0` P0/P1/P2) + CI xanh | Gộp `#1628` đang chờ CI & kiểm toán | `scripts/ci/gate.sh`, `#1616`, `#1619` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `333` PR luồng `yi-bat-tu`:** live `index-CgpU-olf.js` đạt **`20/22` điểm kiểm**; `main` hoàn tất **`445` mục chuẩn** (`layer1_plain_index.py` `#1619`), nối & hiện Tuế–Vận (`#1605`, `#1606`), và khóa tự ẩn (`#1616`).

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Gộp `#1628` (`luc_than_plain` nối `analyze_luc_than`) sau khi ĐẠT và CI xanh.
2. Xác minh sống **`22/22`** (`battu-tuevan-plain`, `battu-tinhlam-plain`) khi `deploy.yml` hoàn tất.

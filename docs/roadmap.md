# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `cc37b3321`) · **Live `https://kinhdich.online`:** `assets/index-CWMpE3Bl.js` (`BatTuPanel-DvmB_M89.js`, `/api/health` → `200`, `/api/bat-tu/holistic` → `401` chủ đích). **`18/18` điểm kiểm sống (`v5` + Nhật Chủ + Thập Thần từng trụ); `main` đạt `435` mục chuẩn.**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`cc37b3321` / live `CWMpE3Bl`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`275` sách `content.md`** · **`225` PDF** trong `data/published` · **`220` dòng `.pdf` trong `Dockerfile`** | Duy trì kiểm PD sạch, tái dựng PDF khi đổi nguồn | `#1448`, `#1464`, `#1474` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **`435` mục chuẩn** (`425` Python / `15` bảng + `10` JS Cách cục) · Live **`18/18`** (`v5`) · `main` có thêm **`battu-dungthan-plain`** (`#1581`) & **`classify_van_tue` `plain_dual`** (`#1586`) | Xác minh sống `#1581` & `#1591` sau rollout `deploy.yml` | `#1573`, `#1575`, `#1579`, `#1581`, `#1585`, `#1586` |
| **3. Bảo mật, API & Dọn rò rỉ** | `POST /api/bat-tu/holistic` giữ `HTTP 401` chủ đích (`ADR-0055`, đủ `10` khóa cộng thêm); `0` vết `43.046.721`; `buildBatTuShareText` Zero-PII | Chốt đóng `339`, `342`, `343` trên live | `#1341`, `#1508`, `#1558`, `#1579` |
| **4. Kiểm định & Hạ tầng (`350` cổng)** | **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`) · **`325` PR luồng `yi-bat-tu`** qua `oz-pr-auditor ĐẠT` (`0` P0/P1/P2) + CI xanh | Gộp `#1591`, `#1593` đang chờ CI | `scripts/ci/gate.sh`, `#1585`, `#1586` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `325` PR luồng `yi-bat-tu`:** live `index-CWMpE3Bl.js` đạt **`18/18` điểm kiểm** (`v5` + Nhật Chủ + Thập Thần từng trụ); `main` hoàn tất **`435` mục chuẩn** (`layer1_plain_index.py` `#1585`), API/UI `dung_than_plain` (`#1579`, `#1581`), và `classify_van_tue` `plain_dual` (`#1586`).

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Gộp `#1591` (2 dòng chép không PII) và `#1593` (vá P3 `#1586`) sau khi CI xanh.
2. Xác minh sống `battu-dungthan-plain` (`#1581`) và 2 dòng chép (`#1591`) khi `deploy.yml` hoàn tất.

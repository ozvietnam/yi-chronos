# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `c3fbd100a`) · **Live `https://kinhdich.online`:** `assets/index-Cd99jCBl.js` (`BatTuPanel-DcudV8tt.js`, `/api/health` → `200`, `/api/bat-tu/holistic` → `401` chủ đích). **`ADR-0052–0056` xong mốc Đợt 300 (`301` PR luồng `yi-bat-tu`, `380` mục Cặp Hình Tượng Kép Bát Tự).**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`c3fbd100a` / live `Cd99jCBl`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`253` sách `content.md`** · **`203` PDF** trong `data/published` · **`198` dòng `.pdf` trong `Dockerfile`** | Duy trì kiểm PD sạch, tái dựng PDF khi đổi nguồn | `#1448`, `#1464`, `#1474` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **Live `Cd99jCBl`:** **`5/5` khối** (`battu-plain-vi-card`, `battu-holistic-imagery`, `battu-three-bridge`, `battu-combo-checks`, `battu-cachcuc-dual`) · **Trên `main`:** đủ **`380` mục chuẩn** (`#1479/#1480/#1482/#1487/#1490/#1491/#1493`) | Gộp `#1499` (nối nốt Nạp Âm/Tiết Khí/Địa Chi giờ sinh lên UI & API), xác nhận rollout sống | `#1461`, `#1477`, `#1487`, `#1490`, `#1491`, `#1493`, `#1499` |
| **3. Bảo mật, API & Dọn rò rỉ** | `POST /api/bat-tu/holistic` giữ `HTTP 401` chủ đích (`ADR-0055`); `0` vết `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`); `#1420` lược URN nội bộ | Chốt đóng `339`, `342`, `343` trên live sau rollout `c3fbd100a+` | `#1341`, `#1401`, `#1420`, `#1436`, `#1471` |
| **4. Kiểm định & Hạ tầng (`350` cổng)** | **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`) · **`301` PR luồng `yi-bat-tu`** qua `oz-pr-auditor ĐẠT` (`0` P0/P1/P2) + CI xanh | Xác nhận `deploy.yml` đẩy `#1487` & `#1499` ra `kinhdich.online` | `scripts/ci/gate.sh`, `#1469`, `ADR-0056` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc Đợt 300 (`301` PR luồng `yi-bat-tu`, `ADR-0052–0056`):** phủ kín **`380` mục Cặp Hình Tượng Kép** (`#1477..#1493`), nối `#1487` vào `/api/bat-tu/holistic` & `BatTuPanel.vue`, live xác nhận `5/5` khối (`#1499` Đợt 301 đang mở chờ CI/gộp).

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Gộp `#1499` (Đợt 301, đã `ĐẠT 0/0/0/1`) khi CI xanh.
2. Theo dõi rollout `#1487` & `#1499` lên `https://kinhdich.online`, xác nhận đủ `10/10` khối đời thường chạy sống.
3. Mời `oz-kiem-dinh` chốt đóng `339`, `342`, `343`, `#1373` (khi hồi `429`), `#1413`, `#1461`, `#1477`, `#1487`, `#1499`.

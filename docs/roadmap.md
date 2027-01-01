# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `dbd4f092a`) · **Live `https://kinhdich.online`:** `assets/index-DJYuPRTY.js` (`BatTuPanel-BixX3cUw.js`, `/api/health` → `200`, `/api/bat-tu/holistic` → `401` chủ đích). **`12/12` khối Bát Tự Thực Chứng đã chạy sống; `holistic_verifier` đạt `v4` (`#1532`).**

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`dbd4f092a` / live `DJYuPRTY`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`265` sách `content.md`** · **`215` PDF** trong `data/published` · **`210` dòng `.pdf` trong `Dockerfile`** | Duy trì kiểm PD sạch, tái dựng PDF khi đổi nguồn | `#1448`, `#1464`, `#1474` |
| **2. Trải nghiệm 3 Tầng Đời Thường (`0052–0056`)** | **Live `DJYuPRTY`:** đủ **`12/12` khối** (từ `battu-plain-vi-card` tới `battu-combo-chips`) · `holistic_verifier` **`v4`** (`Tam Hợp/Hội/Hình`, `Tý–Mão`, `Lục Xung/Hợp/Hại`, `Ngũ Hợp`, `Tự Hình`, `Phục Ngâm`) | Gộp `thap_than_plain.py` (`10` Thập Thần + `10` Thiên Can Python) | `#1487`, `#1499`, `#1508`, `#1515`, `#1525`, `#1532`, `ADR-0056` |
| **3. Bảo mật, API & Dọn rò rỉ** | `POST /api/bat-tu/holistic` giữ `HTTP 401` chủ đích (`ADR-0055`); `0` vết `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`); `buildBatTuShareText` Zero-PII | Chốt đóng `339`, `342`, `343` trên live sau rollout `dbd4f092a` | `#1341`, `#1420`, `#1436`, `#1471`, `#1508` |
| **4. Kiểm định & Hạ tầng (`350` cổng)** | **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`) · **`307` PR luồng `yi-bat-tu`** qua `oz-pr-auditor ĐẠT` (`0` P0/P1/P2) + CI xanh | Xác nhận `deploy.yml` đẩy `dbd4f092a` (`v4`) ra `kinhdich.online` | `scripts/ci/gate.sh`, `#1469`, `#1532` |

## 📚 Khoá bản quyền cứng

- *Campbell 1931* đã mở khóa từ `2027-01-01T00:00:00Z` (`#1314`). Giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép gần nhất
- [x] **Mốc `307` PR luồng `yi-bat-tu`:** đủ **`12/12` khối sống** trên `index-DJYuPRTY.js`, hoàn tất `ADR-0056` (`#1501`), mở rộng chia sẻ không PII (`#1508`) và nâng `holistic_verifier` lên `v4` (`#1515`, `#1525`, `#1532`).

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Gộp Đợt 307 (`thap_than_plain.py`: `10` Thập Thần + `10` Thiên Can) và Đợt 308 (đồng bộ tài liệu này).
2. Mời `oz-kiem-dinh` chốt đóng `339`, `342`, `343`, `#1373` (khi hồi `429`), `#1413`, `#1461`, `#1487`, `#1499`, `#1525`, `#1532` trên live.

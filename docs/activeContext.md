# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `dbd4f092a`) · **Live `https://kinhdich.online`:** `assets/index-DJYuPRTY.js` (`BatTuPanel-BixX3cUw.js`, `/api/health` → `200`, `/api/bat-tu/holistic` không token → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`dbd4f092a`)
- **`265` sách `content.md`** · **`215` PDF** trong `data/published` · **`210` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`, đã khóa `test_dot275..282`, `test_dot287`, `test_dot290`).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-DJYuPRTY.js`)
- **`12/12` khối Bát Tự Thực Chứng** hiện diện đầy đủ trong `BatTuPanel-BixX3cUw.js`: `battu-plain-vi-card`, `battu-holistic-imagery`, `battu-three-bridge`, `battu-combo-checks`, **`battu-combo-chips`**, `battu-cachcuc-dual`, `battu-special-dual`, `battu-thansat-plain`, `battu-truongsinh-plain`, `battu-tietkhi-plain`, `battu-chigio-plain`, `battu-napam-plain`.
- Chốt đóng trước đó bởi `oz-kiem-dinh`: `338`, `PR #1341` DST, `340`, `341A`, Tầng 1 `#1375`, `95%` `341B`.

## Đã gộp `main` (`dbd4f092a`) — mốc `307` PR luồng `yi-bat-tu` (`ADR-0052–0056`)
- **`#1477`..`#1493`:** `10` Cách cục, `12` Trường Sinh, `39` Thần Sát, `13` cách đặc biệt, `30` Nạp Âm, `24` Tiết Khí, `12` Địa Chi giờ sinh (`380` mục chuẩn).
- **`#1499` (`05e2049c6`) & `#1501` (`300c3cde5`):** nối đủ bảng đời thường vào `/api/bat-tu/holistic` & `BatTuPanel.vue`, ghi `ADR-0056`.
- **`#1508` (`5f3874849`):** chép kèm `4` dòng không PII, vá `OverflowError`, test DOM `battu-special-dual`.
- **`#1515` (`0f68e5aa8`), `#1525` (`5bf7eabf0`), `#1532` (`dbd4f092a`):** `holistic_verifier` v3→v4 (`LUC_HOP`, `Ngũ Hợp thiên can`, `Tự Hình`, `TAM_HINH_GROUPS`, `Tý–Mão`, `LUC_HAI`) + chip hòa giải/kéo căng + chép kèm `Tổ hợp 4 trụ`.

## Bước tiếp theo
1. Gộp PR Đợt 307 (`engine/bat_tu/thap_than_plain.py`: `10` Thập Thần + `10` Thiên Can đơn nhất phía Python) và Đợt 308 (đồng bộ tài liệu này).
2. Mời `oz-kiem-dinh` chốt đóng `339`, `342`, `343`, `#1373` (khi hồi `429`), `#1413`, `#1461`, `#1487`, `#1499`, `#1525`, `#1532` trên `index-DJYuPRTY.js`.

# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `c3fbd100a`) · **Live `https://kinhdich.online`:** `assets/index-Cd99jCBl.js` (`BatTuPanel-DcudV8tt.js`, `/api/health` → `200`, `/api/bat-tu/holistic` không token → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`c3fbd100a`)
- **`253` sách `content.md`** · **`203` PDF** trong `data/published` · **`198` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`, đã khóa `test_dot275..282`, `test_dot287`, `test_dot290`).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-Cd99jCBl.js`)
- **`5/5` khối Bát Tự Thực Chứng** hiện diện trong `BatTuPanel-DcudV8tt.js`: `battu-plain-vi-card`, `battu-holistic-imagery`, `battu-three-bridge`, `battu-combo-checks` (`#1461`), **`battu-cachcuc-dual`** (`#1477`).
- Chốt đóng trước đó bởi `oz-kiem-dinh`: `338`, `PR #1341` DST, `340`, `341A`, Tầng 1 `#1375`, `95%` `341B`.

## Đã gộp `main` (`c3fbd100a`) — mốc Đợt 300 (`301` PR của luồng `yi-bat-tu`, `ADR-0052–0056`)
- **`#1477` (`8b9067240`):** Cặp Hình Tượng Kép `10/10` Cách cục phổ thông (+ `Kình Dương`).
- **`#1478` (`da0529aaf`):** đồng bộ `activeContext` & `roadmap` đợt trước.
- **`#1479` (`799ef6163`), `#1480` (`0ddefea8d`), `#1482` (`c93074f6e`):** `12` Vòng Trường Sinh, `39` Thần Sát, `13` cách đặc biệt.
- **`#1487` (`9aae2d831`):** nối `12/39/13` vào `/api/bat-tu/holistic` & `BatTuPanel.vue` (đang rollout).
- **`#1490` (`576f84d4b`), `#1491` (`4cd85e76f`), `#1493` (`c3fbd100a`):** `30` Nạp Âm, `24` Tiết Khí, `12` Địa Chi giờ sinh (`380` mục chuẩn toàn bảng cổ).

## Đang mở
- **PR `#1499` (Đợt 301 · `ADR-0056`):** nối nốt `30` Nạp Âm, `24` Tiết Khí, `12` Địa Chi giờ sinh vào `/api/bat-tu/holistic` & `BatTuPanel.vue` — đã **`ĐẠT 0/0/0/1`**, đang chờ CI xanh để gộp (`301 → 302`).

## Bước tiếp theo
1. Gộp `#1499` khi CI xanh; xác nhận rollout `battu-truongsinh-plain`, `battu-thansat-plain`, `battu-tietkhi-plain`, `battu-chigio-plain`, `battu-napam-plain` trên `kinhdich.online`.
2. Mời `oz-kiem-dinh` chốt đóng `339`, `342`, `343` (`#1471`), `#1373` (khi hồi `429`), `#1413`, `#1461`, `#1477`, `#1487`, `#1499`.

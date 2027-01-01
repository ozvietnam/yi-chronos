# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `b4909a80b`) · **Live `https://kinhdich.online`:** `assets/index-BV14H8qR.js` (`BatTuPanel-BimL13Kv.js`, `LifeOverviewModal-CmXusjiG.js`, `/api/health` → `200`, `/api/bat-tu/holistic` & `/compatibility` → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`b4909a80b`)
- **`313` sách `content.md`** · **`261` PDF** trong `data/published` · **`256` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`, không sửa để tránh xung đột với các PR song song).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-BV14H8qR.js`)
- **`48/48` điểm kiểm Bát Tự Thực Chứng XANH ĐỦ** (`FAIL=[]` — đủ **`9/9` khối mới trên `BatTuPanel-BimL13Kv.js`** gồm 4/4 miền đời sống + 12 canh giờ + rào y khoa, `6` thẻ `compat-*`, và `6/6` `lifeoverview-*`).
- Chờ `deploy.yml` rollout `#1732` đưa thêm 4 khối Hôn nhân mục VII lên `LifeOverviewModal` → **`52/52`**.
- Chốt đóng trước đó bởi `oz-kiem-dinh`: `338`, `PR #1341` DST, `340`, `341A`, Tầng 1 `#1375`, `95%` `341B`.

## Đã gộp `main` (`b4909a80b`) — mốc `374` PR luồng `yi-bat-tu` (`ADR-0052–0056`)
- **`#1706`–`#1732`:** hoàn tất 4/4 miền đời sống, 12 canh giờ không rõ giờ sinh + rào y khoa, `LifeOverviewModal` I–VIII, **`holistic_verifier v6`** (`TKDX` + `THVX`).
- **`#1738`–`#1739` (`16/16` liên tiếp `ĐẠT 0/0/0`):** đồng bộ tài liệu mốc `372` (`#1738`), nối Cặp Hình Tượng Kép vào `II. Lưu niên` và **`4/4` chương đời sống** Báo Mệnh PDF (`#1739`).

## Bước tiếp theo
1. Đưa tổng quan `holistic_verifier v6` vào trang `0. Đọc nhanh` Báo Mệnh PDF và hiển thị chip `TKDX`/`THVX` trên `BatTuPanel.vue`.
2. Xác minh **`52/52` xanh sống** sau rollout `#1732`.

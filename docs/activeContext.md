# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `531e46950`) · **Live `https://kinhdich.online`:** `assets/index-DZaghcoQ.js` (`BatTuPanel-xCksj_H8.js`, `LifeOverviewModal-wjDIinTo.js`, `/api/health` → `200`, `/api/bat-tu/holistic` & `/compatibility` → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`531e46950`)
- **`315` sách `content.md`** · **`263` PDF** trong `data/published` · **`258` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`, không sửa để tránh xung đột với các PR song song).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-DZaghcoQ.js`)
- **`52/52` điểm kiểm Bát Tự Thực Chứng XANH ĐỦ** (`FAIL=[]` — đủ **`10/10` khối `LifeOverviewModal-wjDIinTo.js`**, **`9/9` khối mới `BatTuPanel-xCksj_H8.js`**, `27` nền và `6` `compat-*`).
- Chờ `deploy.yml` rollout `#1751` đưa thêm 2 chip `TKDX`/`THVX` (`Ngược cả can chi:`, `Hợp dịu xung:`) lên sống → **`54/54`**.
- Chốt đóng trước đó bởi `oz-kiem-dinh`: `338`, `PR #1341` DST, `340`, `341A`, Tầng 1 `#1375`, `95%` `341B`.

## Đã gộp `main` (`531e46950`) — mốc `377` PR luồng `yi-bat-tu` (`ADR-0052–0056`)
- **`#1706`–`#1739`:** hoàn tất 4/4 miền đời sống, 12 canh giờ + rào y khoa, Báo cáo 10 mục I–VIII, Báo Mệnh PDF `0 + II + III–VI`, **`holistic_verifier v6`**.
- **`#1749`–`#1751` (`19/19` liên tiếp `ĐẠT 0/0/0`):** tổng quan `holistic_verifier v6` ở Báo Mệnh PDF (`#1749`), docs `374` (`#1750`), chip `TKDX`/`THVX` + vá lỗi `v-if` ở `BatTuPanel.vue` (`#1751`).

## Bước tiếp theo
1. Đóng P3 `#1720` (`"kề bên"` → `"trong lá"`) và thêm `TKDX`/`THVX` vào bản chép `copyTuTru` (0 PII).
2. Xác minh **`54/54` xanh sống** sau rollout `#1751`.

# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `03723298d`) · **Live `https://kinhdich.online`:** `assets/index-Bod2VlzJ.js` (`BatTuPanel-Dzx9ryxc.js`, `LifeOverviewModal-tP5LDCrd.js`, `/api/health` → `200`, `/api/bat-tu/holistic` & `/compatibility` → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`03723298d`)
- **`305` sách `content.md`** · **`253` PDF** trong `data/published` · **`248` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`, không sửa để tránh xung đột với các PR song song).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-Bod2VlzJ.js`)
- **`37/37` điểm kiểm Bát Tự Thực Chứng XANH ĐỦ** (`FAIL=[]` — `27` trên `BatTuPanel-Dzx9ryxc.js`, `6` thẻ `compat-*`, và **`4/4` khối `lifeoverview-*`** từ `#1694`).
- Chờ `deploy.yml` cho `03723298d` đưa thêm `lifeoverview-daivan-plain`, `lifeoverview-health-guard` (`#1717`) và 5 khối `BatTuPanel` (`#1718`) lên sống → **`44/44`**.
- Chốt đóng trước đó bởi `oz-kiem-dinh`: `338`, `PR #1341` DST, `340`, `341A`, Tầng 1 `#1375`, `95%` `341B`.

## Đã gộp `main` (`03723298d`) — mốc `367` PR luồng `yi-bat-tu` (`ADR-0052–0056`)
- **`#1706`–`#1711`:** vá P3 Báo Mệnh PDF (`#1706`), đồng bộ mốc `358` (`#1707`), Đại Vận đời thường ở `life_overview.py` (`#1708`), `marriage_compat.py` đối xứng 30/30 Nạp Âm (`#1709`), `khong_gio_sinh.py` (`#1711`).
- **`#1716`–`#1720`:** gắn `ngu_hanh_plain_pair` vào Sức khỏe/Sự nghiệp/Tài vận + `batTuMau.json` (`#1716`), `LifeOverviewModal.vue` mục IV & rào y khoa mục VIII (`#1717`), `BatTuPanel.vue` 5 khối mới (`#1718`), **`holistic_verifier.py` v6** thêm Thiên Khắc Địa Xung & Tham Hợp Vong Xung (`#1720`).

## Bước tiếp theo
1. Gộp `#1725` (`hon_nhan.py` — hoàn tất 4/4 miền đời sống, đã `ĐẠT`) và hiển thị lên `BatTuPanel.vue` kèm rào y khoa bảng 12 canh giờ (đóng P3 `#1718`).
2. Xác minh **`44/44` xanh sống** sau rollout `03723298d`.

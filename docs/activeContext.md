# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `af8cd80a8`) · **Live `https://kinhdich.online`:** `assets/index-DYi5y3zJ.js` (`BatTuPanel-BocLGdSa.js`, `LifeOverviewModal-BcWWOOZg.js`, `/api/health` → `200`, `/api/bat-tu/holistic` không token → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`af8cd80a8`)
- **`301` sách `content.md`** · **`249` PDF** trong `data/published` · **`244` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 351`** (`EXPECTED_FILES=351`, không sửa để tránh xung đột với các PR song song).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-DYi5y3zJ.js`)
- **`33/33` điểm kiểm Bát Tự Thực Chứng XANH ĐỦ** (`FAIL=[]` — **`27/27`** trên `BatTuPanel-BocLGdSa.js` gồm `Thông Quan` + `battu-daivan-plain`, và **`6/6`** thẻ `compat-*` ở hộp Hợp tuổi).
- Chờ `deploy.yml` cho `af8cd80a8` (`#1694`) đưa **`4`** khối `lifeoverview-*` lên sống → **`37/37`**.
- Chốt đóng trước đó bởi `oz-kiem-dinh`: `338`, `PR #1341` DST, `340`, `341A`, Tầng 1 `#1375`, `95%` `341B`.

## Đã gộp `main` (`af8cd80a8`) — mốc `358` PR luồng `yi-bat-tu` (`ADR-0052–0056`)
- **`#1664`–`#1679`:** hộp Hợp tuổi (`#1664`), hoàn tất **`5/5` phép cân bằng Dụng Thần** (`#1667`), 8 chu kỳ Đại Vận (`#1668`/`#1670`), khóa tự ẩn `v-if` tương hợp (`#1678`), trang đọc nhanh đời thường 2027 ở Báo Mệnh PDF (`#1679`).
- **`#1690`–`#1694`:** đồng bộ mốc `354` (`#1690`), mở rộng Báo Mệnh PDF (`10×12` mùa sinh, Chu Dịch × Đông Y, Đại Vận hiện tại — `#1691`), nối Cặp Hình Tượng Kép & liên thông 3 môn vào `life_overview.py` (`#1692`) và `LifeOverviewModal.vue` (`#1694`).

## Bước tiếp theo
1. Nối `stem_plain` & `nap_am_plain` của Đại Vận vào `life_overview.py` và vá P3 bảo vệ Đại Vận tối thiểu ở `bao_menh_pdf.py` (`#1691`).
2. Xác minh **`37/37` xanh sống** sau khi `deploy.yml` hoàn tất rollout `#1694`, rồi hiển thị Đại Vận đời thường ở mục 4 `LifeOverviewModal.vue` (sau khi `#1698` gộp).

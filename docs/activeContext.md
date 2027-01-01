# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `df0fdb34c`) · **Live `https://kinhdich.online`:** `assets/index-CgpU-olf.js` (`BatTuPanel-CHYthINJ.js`, `/api/health` → `200`, `/api/bat-tu/holistic` không token → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`df0fdb34c`)
- **`287` sách `content.md`** · **`237` PDF** trong `data/published` · **`232` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`, không sửa để tránh xung đột với các PR song song).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-CgpU-olf.js`)
- **`20/22` điểm kiểm Bát Tự Thực Chứng** hiện diện đầy đủ trong `BatTuPanel-CHYthINJ.js` (`v5`, `battu-daymaster-plain`, `battu-pillar-tt-plain`, `battu-dungthan-plain`, và 2 dòng chép `Hành cân bằng chính`). Còn `#1606` (Tuế–Vận) và `#1631` (Lục Thân) chờ `deploy.yml` đẩy lên **`24/24`**.
- Chốt đóng trước đó bởi `oz-kiem-dinh`: `338`, `PR #1341` DST, `340`, `341A`, Tầng 1 `#1375`, `95%` `341B`.

## Đã gộp `main` (`df0fdb34c`) — mốc `338` PR luồng `yi-bat-tu` (`ADR-0052–0056`)
- **`#1614`–`#1619`:** `luc_than_plain.py` (`+10` trung lập giới), khóa tự ẩn Tuế–Vận, mở rộng `layer1_plain_index.py` (`16` bảng Python / `435` mục / `445` toàn hệ thống).
- **`#1628`–`#1634`:** nối & hiện `luc_than_plain` trung lập giới (`#1628`, `#1631`), đồng bộ mốc `333` (`#1629`), nối `dung_than_method_plain` vào `/api/bat-tu/holistic` (`11` khóa cộng thêm, `#1633`), gắn `benh_duoc` & rào phi y khoa cho `benh_thuoc_detector.py` (`#1634`).

## Bước tiếp theo
1. Gộp `#1640` (`phu_uc_route`) & `#1641` (`tong_cach_route`) — đã **ĐẠT `0/0/0/0`**, đang chờ CI xanh — để phủ `4/5` phép cân bằng Dụng Thần.
2. Xác minh sống **`24/24`** (`battu-tuevan-plain`, `battu-tinhlam-plain`, `battu-boncung-plain`, `battu-lucthan-plain`) khi `deploy.yml` hoàn tất.

# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `9f72e8472`) · **Live `https://kinhdich.online`:** `assets/index-D5wlZpe0.js` (`BatTuPanel-BQLW4D7p.js`, `/api/health` → `200`, `/api/bat-tu/holistic` không token → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`9f72e8472`)
- **`289` sách `content.md`** · **`239` PDF** trong `data/published` · **`234` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`, không sửa để tránh xung đột với các PR song song).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-D5wlZpe0.js`)
- **`22/25` điểm kiểm Bát Tự Thực Chứng** hiện diện đầy đủ trong `BatTuPanel-BQLW4D7p.js` (đã lên trọn Tuế–Vận `battu-tuevan-plain`, `battu-tinhlam-plain`). Còn `#1631` (Lục Thân) và `#1643` (`battu-dungthan-method-plain`) chờ `deploy.yml` đẩy lên **`25/25`**.
- Chốt đóng trước đó bởi `oz-kiem-dinh`: `338`, `PR #1341` DST, `340`, `341A`, Tầng 1 `#1375`, `95%` `341B`.

## Đã gộp `main` (`9f72e8472`) — mốc `342` PR luồng `yi-bat-tu` (`ADR-0052–0056`)
- **`#1628`–`#1634`:** nối & hiện `luc_than_plain` trung lập giới (`#1628`, `#1631`), đồng bộ mốc `333` (`#1629`), nối `dung_than_method_plain` (`11` khóa cộng thêm, `#1633`), gắn `benh_duoc` & rào phi y khoa (`#1634`).
- **`#1640`–`#1643`:** gắn `phu_uc` (`#1640`) & `chuyen_vuong_tong` (`#1641`) → phủ **`4/5` phép cân bằng Dụng Thần**, đồng bộ mốc `338` (`#1642`), hiện `battu-dungthan-method-plain` & sửa mất dấu cách `dieu_tiet` (`#1643`).

## Bước tiếp theo
1. Đóng 3 P3 nhỏ (`#1633`, `#1634`, `#1643`) và nối cặp hình tượng kép vào `compatibility.py`.
2. Xác minh sống **`25/25`** (`battu-boncung-plain`, `battu-lucthan-plain`, `battu-dungthan-method-plain`) khi `deploy.yml` hoàn tất.

# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `b0b6e472f`) · **Live `https://kinhdich.online`:** `assets/index-BfJeazGp.js` (`BatTuPanel-C9IMvutz.js`, `/api/health` → `200`, `/api/bat-tu/holistic` không token → `401` chủ đích theo `ADR-0055`).

## Số đo chuẩn tại `origin/main` (`b0b6e472f`)
- **`297` sách `content.md`** · **`247` PDF** trong `data/published` · **`242` dòng `.pdf` trong `Dockerfile`**.
- **`tests/gate_files.txt = 350`** (`EXPECTED_FILES=350`, không sửa để tránh xung đột với các PR song song).
- `0` vết chuỗi số nền `43.046.721` trong mã chạy (`api/`, `engine/`, `client/`).
- *Campbell 1931* mở từ `2027-01-01T00:00:00Z` (`#1314`); giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.

## Đã xác minh sống trên `kinhdich.online` (`index-BfJeazGp.js`)
- **`25/25` điểm kiểm Bát Tự Thực Chứng XANH ĐỦ** trong `BatTuPanel-C9IMvutz.js` (`FAIL=[]`). Đang chờ `deploy.yml` đẩy tiếp `#1664` (6 thẻ tương hợp `compat-*`) và `#1670` (`Thông Quan` + `battu-daivan-plain`).
- Chốt đóng trước đó bởi `oz-kiem-dinh`: `338`, `PR #1341` DST, `340`, `341A`, Tầng 1 `#1375`, `95%` `341B`.

## Đã gộp `main` (`b0b6e472f`) — mốc `351` PR luồng `yi-bat-tu` (`ADR-0052–0056`)
- **`#1653`–`#1656`:** đồng bộ mốc `342`, đóng sạch 3 P3, gắn Cặp Hình Tượng Kép + fallback chiều nghịch vào `compatibility.py`.
- **`#1664`–`#1670`:** hiện 6 trường tương hợp (`#1664`), đồng bộ mốc `346` (`#1665`), hoàn tất **`5/5` phép cân bằng Dụng Thần** (`#1667` nối `Thông Quan`), gắn `stem_plain` & `nap_am_plain` vào 8 chu kỳ Đại Vận (`#1668`), và hiện `Thông Quan` + `battu-daivan-plain` (`#1670`).

## Bước tiếp theo
1. Đưa Cặp Hình Tượng Kép đời thường 2027 vào báo cáo PDF tải về (`engine/bat_tu/bao_menh_pdf.py`).
2. Xác minh sống `compat-*` (`#1664`) và `battu-daivan-plain` (`#1670`) khi `deploy.yml` hoàn tất.

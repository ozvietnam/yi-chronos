# 📍 Đang làm gì ngay bây giờ

> "Bàn giao ca" ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu nguyên văn tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2026-12-29 (tối) · Đã gộp trọn Đại chiến dịch `v5` (`#204..#209`, `main @ d8544a9ef`) và nạp `11.238/11.238` Thiết Bản GPU `0đ`; đang hoàn tất PR tích hợp cổng `254` tệp lên live `https://kinhdich.online`.

## Vừa hoàn tất (`oz-pr-auditor` độc lập `ĐẠT` & GitHub Actions `CI` 2/2 xanh)
- **PR `#204..#209`:** `expert_context` 11 phái tự bơm (`ADR-0048:24`) + Tháp 12 Tầng trong Thư viện + kiểm kê `115` sách; Thiết Bản độc lập (`18.767/120`) + Đại Lục Nhâm (`720/8.640`) + Thái Ất (`360/72`); Phong Thủy & Trạch Nhật (`sxtwl 365/365`); Viện Nhân Tướng Thực Chứng Zero-Storage (`NT-1..NT-3`); đấu trường JPL DE440s + `BanHoiTuMotTrangCard.vue`; đấu trường `iztro@2.7.1` + `SongLaGioTyCard.vue`.
- **Thiết Bản GPU `0đ`:** `4.370/4.370` đã nạp `WAL` cả cục bộ lẫn VPS live (`remaining=0`).
- **Kiểm toán độc lập chặn sớm lỗi thật:** bắt & vá dark mode `--read-ink` / nền sáng ở cả `#205/#206/#207`, `ZoneInfoNotFoundError` HTTP 500 ở `#205/#206`, và unzeroized RAM split ở `#207`.

## Đang hoàn tất
- **PR `agy/wire-v5-all-live`:** nối 3 router (`phong_thuy`, `nhan_tuong`, `thiet_ban_tam_thuc`), 4 tab `App.vue`, `SongLaGioTyCard` vào `TuViLaSoPanel`, `BanHoiTuMotTrangCard` vào `ChanDungPanel`, sửa `core/true_solar_time.py:50` (6 tỉnh `Đ`), vá QA Ca 299 `P1-01` (`HoangCucPanel` tiếng Việt) + `P2-02` (bỏ đường dẫn Mac cứng), cổng `246 → 254` tệp.
- **Lô dịch dual-GPU `0đ`:** `thiet-ban-than-so-gg` (`588` trang cổ tịch *Trung Châu*, ~60% xong).
- **Đợt sau:** xử lý nốt QA Ca 299 (`P1-02..P1-04`, `P2-01, P2-03, P2-04, P3-01`).

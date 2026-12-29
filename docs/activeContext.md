# 📍 Đang làm gì ngay bây giờ

> "Bàn giao ca" ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu nguyên văn tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2026-12-29 (chiều) · Đã gộp trọn `#184..#190` vào `main @ 2123d3e6c`.

## Vừa hoàn tất (đã kiểm toán `oz-pr-auditor` `ĐẠT` & gộp `main`)
- **PR `#184`, `#185`, `#190` (3 viện thực chứng Bát Tự, Tử Vi, Thiết Bản & Kỳ Môn):** hoàn tất kiểm mù danh nhân `<= 2015`; `#190` phát hiện 2 lỗi P0 trong `engine/ky_mon/` đã ghi vào `docs/roadmap.md`.
- **PR `#186` (Mốc 6A/6B + Mốc 7 Pre-Flight):** `adr0002_polyphonic.py` (`135/135` rõ tác giả & bất đồng), `cjk_search.py` (`raw_text`/`page_start`), `export_thiet_ban_gpu_batch.py` (`anomaly: 0/4.370`), `funnel_report.py` (`0-PII`), `ONgaySinh.vue` `allowUnknownHour`, cập nhật `tests/api_route_inventory.txt` (`+4` route).
- **PR `#187` (Đăng nhập kiểm sống `role="user"` & đại tu 80+ màn Tống Bản):** diệt `HTTP 500` ở `POST /api/yi-hermes/chat`, diệt `HTTP 401` ở `SettingsPanel`, gắn `X-Session-Token` đủ 6 `fetch` ở `MyPublicationsPanel`, nav 3 vai, sửa mobile `DiaBan.vue` + `.main-tabs`, xóa màu tím/xanh dương AI & `transition: all = 0`.
- **PR `#188` (Mốc 5 — Mũi A Bát Tự & Hà Lạc, `2123d3e6c`) & PR `#189` (Mũi B Tử Vi):** vá trọn 9 lỗi toán học & kiểm định lịch sử (`hop_hon.py`, `ham_so_han.json`, `ADR-0046`, `tim_gio.py`, `khong_gio_sinh.py`, `menh_hop_cach.py`, `dinh_chinh_19_la_co.json`).

## Đang hoàn tất để lên live `https://kinhdich.online`
- **PR `agy/wire-m5-m6-live`:** nối `POST /api/bat-tu/khong-gio-sinh` (kèm sửa `doi_gio.mui_dung` cho `1960-06-05` `Etc/GMT-7`) & nút `"Không rõ giờ sinh? Xem 12 canh giờ"` trong `BatTuPanel.vue`, gắn `Adr0002PolyphonicCard.vue` vào `WikiChuyenKhao12Phai.vue` & `BatTuPanel.vue`, đưa 2 tệp test M5 (`test_m5_bat_tu_ha_lac_fixes.py`, `test_m5_tu_vi_fixes.py`) vào `tests/gate_files.txt` (`EXPECTED_FILES=238`), dọn 2 liên kết tệp tạm cục bộ trong `#190` → kiểm toán → gộp → GHCR → deploy live & đăng nhập kiểm sống `role="user"` (`1440×900` & `390×844`).

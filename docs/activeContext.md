# 📍 Đang làm gì ngay bây giờ

> "Bàn giao ca" ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu nguyên văn tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2026-12-29 (tối) · Đã live `#192 @ 4142fd45d` & gộp trọn Mốc 7–8 (`#193..#195` @ `f1a0288fc`).

## Vừa hoàn tất (kiểm toán `oz-pr-auditor` `ĐẠT` & đã gộp `main`)
- **PR `#192` (`4142fd45d` live):** vá 2 lỗi P0 Kỳ Môn (*Phi Điểu* chỉ `丙 + 戊`, `0` rò rỉ `1988`); kiểm sống `POST /api/ky-mon/personal-reading` `3/3` mốc đạt.
- **PR `#193` (Mũi A):** gia cố Kỳ Môn, Thiết Bản (`60/60` Phục Thần, Lập Xuân, `±1` tuổi mụ), Bát Tự/Hà Lạc (`ADR-0040`, `MANG_VS_TRIGRAM_SOURCE`).
- **PR `#194` (Mũi B):** tuổi mụ âm lịch `10` tệp, `ADR-0040` `vu_tru_luc.py`, vá P0 Lục Hào Tuần Không `60/60`, kiểm định `6` môn.
- **PR `#195` (Mũi C):** nạp `W04`, `deduplicate_book_catalog()`, `falseFriendVi` trùng `0`, kiểm chéo `0đ` `144/144` thẻ (`130 ok`, `9 warn`, `5 fail`), dây chuyền Thiết Bản `WAL` (`38/38` thí điểm, `retries=2`).

## Đang hoàn tất để lên live `https://kinhdich.online`
- **PR `agy/wire-m7-gates-live`:** thêm 3 test M7 vào `tests/gate_files.txt` (`EXPECTED_FILES=241`), vá `5` thẻ `fail` giữ `100%` `sourceQuote` & chạy lại kiểm chéo `0đ` (`135 ok, 9 warn, 0 fail`), siết kiểu `audit`/`import`, ghi nhận việc tiếp theo (`cast.py:107-108`, `cdk_cung_analyzer.py:680,829`, lô `4.370` Thiết Bản) → kiểm toán → CI xanh → gộp → GHCR → deploy live (`ADR-0026`).

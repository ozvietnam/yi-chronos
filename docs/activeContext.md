# 📍 Đang làm gì ngay bây giờ

> "Bàn giao ca" ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu nguyên văn tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2026-12-29 (tối) · Đã gộp `#197..#200` (`main @ e05cc5a2`); đang nối cổng `244` tệp lên live `https://kinhdich.online`.

## Vừa hoàn tất (`oz-pr-auditor` `ĐẠT` & CI 2/2 xanh)
- **PR `#196` (`eb5b80cce` live):** cổng `241` tệp, `5` thẻ `fail` → `0 fail`, vá `lap_so.py` `mode=ro` + `kao_khac.py`, kiểm sống `https://kinhdich.online` ĐẠT (`PDF` ấm `0,62s`).
- **PR `#197` (Mũi C):** dứt `9` thẻ `warn` (**`144 ok, 0 warn, 0 fail`**, `0` đổi `sourceQuote`, `0` dòng `crossFamilyNote` lỗi thời), gộp chéo `source_pdf` + regression test, khóa `cross_context` con, `nguyen_hoi_van_the.py` nạp muộn, sửa mốc `1944` `ADR-0040` (`22.30`), cờ CLI `--offset/--retries/--throttle-sec/--resume`.
- **PR `#198` (Chặng 1 `yi-bat-tu`):** diệt P0 LCG `%2` (`64/64` quẻ, `82,83%` hào động), nối `primary_jingfang` (`500/500`), âm lịch Tý sớm `_lunar_via_sxtwl`.
- **PR `#199` (Chặng 3 `yi-bat-tu`):** `cross_dm` phủ `5` hành (`0%` trống), ngưỡng sức khỏe `30%/10%`, cầu nối `kieu`/`loi_sach`, *Campbell 1931* `locked_clean`.
- **PR `#200` (Chặng 2 `yi-bat-tu`):** giao hoán `_pair_score` (`0/10.000`), lọc `ranh_gioi` (`35,67%`), diệt `concord` ảo `FALLBACK_USER`.

## Đang hoàn tất
- **PR `agy/wire-m8-gates-docs`:** thêm `test_c1`, `test_c2`, `test_c3` vào `tests/gate_files.txt` (`EXPECTED_FILES=244`), kiểm toán → CI xanh → gộp → GHCR → deploy live `https://kinhdich.online` (`ADR-0026`).
- **Lô `4.370` Thiết Bản GPU `0đ`:** đang dịch nền (`gpu-5060/qwen3.5:9b`, `--throttle-sec 0.65 --retries 3 --resume`, kiểm định trước khi nạp `WAL`).
- **Trực nhận PR `yi-tu-vi` (Đợt 6 `TN20–TN22`).**

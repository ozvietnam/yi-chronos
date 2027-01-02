# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-02 (`origin/main` @ `8690026b8`) · **Live `https://kinhdich.online`:** **Wave 51** (`bcb324387`, `assets/index-BeIZCLLL.js`, **`689` sách PD công khai**, `case-studies` `482/482` `0` trùng). **`origin/main`:** `EXPECTED_FILES = 539`, **`740` thư mục sách cổ PD** (`W205–W210`), `INVARIANT = 2`.

## Đã gộp `origin/main` mới nhất (Wave 51 → chuẩn bị Wave 52+)
- **Kho sách PD & dữ liệu sạch:** `#2059` (`case-studies` `490→482`, `0` trùng), `#2062` (`W209`, `+6`), `#2082` (`W210`, `+6` → **`740` thư mục** `data/restored_books`), `#2063` (`/GIEO-DUYEN.pdf` sạch nguồn non-PD).
- **`5/5` PR `decisions/0058`:** `#2064` (Việt hóa Tổng Vận 2027), `#2065` (PNG Hội Tụ 2027 Zero-PII), `#2068` (OpenGraph, JSON-LD, `llms.txt`, sitemap, `og-tet-2027.png`), `#2069` (PNG Tết Đinh Mùi 2027 Zero-PII), `#2081` (benchmark chịu tải `20x` & kế hoạch zero-downtime).
- **Mở rộng Định Lý & dọn lỗi liên môn:** `#2078` (`128` Định Lý Gốc, `14/14` môn `>=8`), `#2084` (3 tầng Đại Lục Nhâm & Thái Ất), `#2087` (`cards/daily` bỏ `**` + `401` Mai Hoa), `#2090` (`Hoàng Cực` phồn thể PD), `#2094` (`dau-quan` thêm `year_note_vi`), `#2095` (`Vũ Trụ` phồn thể & rà nhãn Tầng 1).
- **Nền `yi-bat-tu` (`440` PR / `#2061`):** `63` Định Lý Gốc, Mai Hoa `12` canh giờ, Liên Hoa × Bát Tự, Hà Lạc `384/384` lời hào PD, `Tổng Vận Đinh Mùi 2027` và chuẩn nhãn nguồn `Ca 387`.

## Chờ CI / Việc tiếp theo
1. **11 PR đã `ĐẠT` audit chờ CI xanh:** `#2093`, `#2096`, `#2097`, `#2098`, `#2100`, `#2101`, `#2102`, `#2104`, `#2105` V2, `#2106`, `#2107`.
2. **Theo dõi Wave 52+ deploy:** `LIVE_BOOKS=695`, `/GIEO-DUYEN.pdf`, `og-tet-2027.png`, `llms.txt`.
3. **Mục Ca 394 còn mở ở đội bạn:** `yi-tu-vi` (`24/63` thiếu `mon`), `yi-bat-tu` (`luan-giai` T1 + `bao-menh-pdf` `0.4146`), cộng PR Thần Số PDF Jaccard.
4. **Hồi quy kiểm thử cũ (tách PR riêng):** `tests/test_mono_373_clean.py:66` lệch chuỗi (`"ở"` → `"sau hiệu chỉnh đa kiểm định &lt; 0.01"`) do `#2031` sửa `engine/yi_wiki/packs/pack_tu_vi.json:2508`.

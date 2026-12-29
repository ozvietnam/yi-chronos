# 01 — Tổng quan Sách Nhân Tướng 12 Tầng & Nguồn Public-Domain Đã Kiểm HTTP 200

> **Phạm vi:** Viện Nhân Tướng Thực Chứng (`engine/yi_wiki/packs/pack_nhan_tuong_hoc.json`, `data/restored_books/nhan-tuong-*`).
> **Chuẩn đạo đức xuyên suốt:** `Hình < Khí < Thần < Tâm` · `Mệnh là động từ` (Iron Rule #8) · `Đọc đồng dạng, không đoán vận` (Iron Rule #4/#6/#9) · `Zero-Storage` (`0` lưu ảnh hay vector sinh trắc PII).

## 1. Sáu bộ nguồn gốc `PUBLIC-DOMAIN` đã kiểm sống `HTTP 200`

| # | Tác phẩm | Tác giả / niên đại | URL gốc (HTTP 200) | Bản quyền | Số mục trong gói 12 tầng mới |
|---|---|---|---|---|---|
| 1 | *Băng Giám* (冰鑑 — trọn 7 thiên) | La Tổ Chân Nhân / tương truyền Tăng Quốc Phiên (bản 簡熙堯校本) | `https://zh.wikisource.org/wiki/%E5%86%B0%E9%91%91` (rev `2604930`) | `PUBLIC-DOMAIN` | 7 chuyên khảo (ch.1 Thần Cốt → ch.7 Khí Sắc) |
| 2 | *Tâm Tướng Thiên* (心相篇) | Tương truyền Trần Đoàn | `https://zh.wikisource.org/wiki/%E5%BF%83%E7%9B%B8%E7%AF%87` (rev `207991`) | `PUBLIC-DOMAIN` | 1 chuyên khảo mới (+ 3 trong `pack_hien_truong_tnow.json`) |
| 3 | *Tuân Tử — Phi Tướng Thiên* (荀子/非相篇) | Tuân Huống (Chiến Quốc) | `https://zh.wikisource.org/wiki/%E8%8D%80%E5%AD%90/%E9%9D%9E%E7%9B%B8%E7%AF%87` (rev `382201`) | `PUBLIC-DOMAIN` | 1 chuyên khảo mới (+ 4 trong `pack_hien_truong_tnow.json`) |
| 4 | *Nhân Luân Đại Thống Phú* (人倫大統賦) | Trương Hành Giản · Tiết Diên Niên chú | `https://zh.wikisource.org/wiki/%E4%BA%BA%E5%80%AB%E5%A4%A7%E7%B5%B1%E8%B3%A6/%E5%8D%B7%E4%B8%8B` (rev `2514842`) | `PUBLIC-DOMAIN` | 1 chuyên khảo mới (+ 4 trong `pack_hien_truong_tnow.json`) |
| 5 | *Cheiro's Language of the Hand* (bản đầu 1894, văn bản 1900) | Cheiro (Count Louis Hamon) | `https://archive.org/details/cheiroslanguageo00hamo` (open access) | `PUBLIC-DOMAIN` | 1 chuyên khảo (Cheirognomy + 3 đường chính) |
| 6 | *Finger Prints* (1892) | Sir Francis Galton | `https://www.gutenberg.org/ebooks/36979` | `PUBLIC-DOMAIN` | 1 chuyên khảo (`A 6,5% / L 67,5% / W 26,0%` + bác bỏ đoán tính cách) |

*(Ghi chú học thuật: URL `archive.org/details/cheiroslanguageo00chei` là ấn bản 1958 bị khóa lending HTTP 403 nên bị loại bỏ; chỉ dùng bản `cheiroslanguageo00hamo` năm 1900 `access-restricted=None` trả HTTP 200 sạch.)*

## 2. Bốn sơ đồ giải phẫu SVG (`docs/nghien-cuu-nhan-tuong/hinh/`)
- ![Tam Đình & Ngũ Quan](hinh/tam-dinh-ngu-quan.svg)
- ![Bàn tay & 3 đường chỉ tay chính](hinh/long-ban-tay-cheiro.svg)
- ![3 họ vân tay Galton 1892](hinh/ba-ho-van-tay-galton.svg)
- ![Tháp 4 bậc Hình < Khí < Thần < Tâm](hinh/thap-hinh-khi-than-tam.svg)

Tất cả được sinh tất định bởi `scripts/nhan_tuong_lab/sinh_svg_giai_phau.py`, bảng màu Giấy Dó / Sơn Mài Hắc Kim, `0` màu tím AI bị cấm, hợp lệ XML.

## 3. Tương thích không đụng tệp với `yi-chronos`
- Không sửa `pack_hien_truong_tnow.json` hay `diamond_tnow_nhan_tuong_hoc.json` (`0` trùng `slug` / `card_id`).
- Lưu ý bàn giao cho `yi-chronos`: tệp kiểm thử chụp nhanh PR #175 `tests/test_w06_tnow_import.py` (không nằm trong `tests/gate_files.txt`) đang găm cứng 2 mốc cũ: dòng `204` (`total_corpus == 560` → `583`) và dòng `232-234` (`135`/`197` → `147`/`209`); khi hợp nhất gói `pack_nhan_tuong_hoc.json` nên nới thành `>=`.

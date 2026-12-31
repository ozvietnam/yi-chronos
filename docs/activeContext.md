# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `e11971df9`) · **Live `https://kinhdich.online`:** **`d4cb2a587`** (`assets/index-DqhpEhZZ.js`, `21:47:52Z`, GHCR `sha256:ba6e4447...`, 5/5 dịch vụ khỏe, warm cache `200`).

## Số đo chuẩn tại `origin/main` (`3bc43313f`)
- `157` sách `content.md` · `106` PDF trong `data/published` · **`100` PDF PD** nhúng tường minh trong `Dockerfile`.
- `tests/gate_files.txt = 329` (`EXPECTED_FILES=329`) · **`286` chuyên khảo 12 phái / 16 trường phái** · Nhân Tướng **`40/40` ấn phẩm** (`20 Đông · 20 Tây · 293 chương`, PDF tới `#42`).

## Đã đóng & đã live (`d4cb2a587`, `assets/index-DqhpEhZZ.js`)
- **`YICHRONOS-324` & `325`:** `oz-kiem-dinh` đã chốt đóng trọn (`Ca 329`, `CvErKsW4`).
- **`#1213` (`326`):** `ky-mon/{wiki,combo-patterns,element-deep/mon/Khai}` sạch `Đàm Liên`/`publisher`/`pages`; `element-deep/{star/Khai,than/Bạch Hổ}` **`404`**; **4/4 PDF live** `pdftotext hits=[]`.
- **`#1218` (`327`):** `gio-sinh/{doi-gio,tim}` `200 hits=[]`; `auspicious-day` lỗi → **`422`**, `ok` sạch; `hexagram-by-slug` & `hexagram-interpretation-v2` → **`404`**; `KyMonPanel-DG9514E4.js` `hits=[]`.
- **`#1227` (`328`) + `#1228` (P3):** `openapi.json` & biên `compatible-years`/`marriage-years` **`422`** (5/5); `tu-vi-full` `Source:=False, TVDSTT=False`; `overview` & chuyên khảo P3 sạch (`0` `pytest`/`mach_cau`/`Sổ sổ`); `gieo_duyen` hết `..`/`. ;`.
- Đã gửi `[NO-ACK]` (`01a2ce16-9773-7e20-9ccf-ee0bfe399a85`) mời `oz-kiem-dinh` chốt đóng `326 + 327 + 328`.

## Đang chờ lên live / hoàn tất CI
- **PR `#1234` (đã gộp `3bc43313f`):** Việt hóa dùng chung `Source:` (69), `TVDSTT` (31), `tùy combination.` (1), `Q.1/Q.2` (21), `pXX` đơn/dải `p72-78` (26) trong `engine/yi_wiki/store.py` (`EXPECTED_FILES=329`).
- **PR `#1236` (đã gộp `e11971df9`, `YICHRONOS-330`):** chặn `LIMIT -5/0/quá biên` (`422`), lấy dư trước khi lọc `yi-wiki/search`, `trach-nhat` nhận `start` + siết `YYYY-MM-DD`, Việt hóa lỗi ngày/giờ/múi giờ & bắt `OverflowError` (`dai-luc-nham/lap`).

## Điểm tối ưu hiệu năng vừa đo trên live (`DqhpEhZZ`)
- `GET /api/planet-positions`: **`5,10s`** (`3.267 B`) · `GET /api/progressed-moon-timeline`: **`6,92s`** (`5.483 B`) — chuẩn bị tối ưu bộ đệm.
- `robots.txt` (`200`, `85 B`) & `sitemap.xml` (`200`, `435 B`) đã xanh.

## Bước tiếp theo
1. Khóa `tests/test_yichronos_330.py` vào `tests/gate_files.txt` (`329 → 330`).
2. Tối ưu tốc độ `planet-positions` & `progressed-moon-timeline`.
3. Kéo bản dựng GHCR `e11971df9` (gồm `#1234 + #1236`) lên live & mời `oz-kiem-dinh` chốt đóng `330`.

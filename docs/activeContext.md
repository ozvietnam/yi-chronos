# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2026-12-31 (`origin/main` @ `d0443401b`) · **Live `https://kinhdich.online`:** `7b3d8acd5` (`index-COjUBhU8.js`, `/`, `robots.txt`, `sitemap.xml` đều `HTTP 200` `~0,20s`), đang chờ GHCR deploy gói vá P0 bản quyền `#801` + `#807` + `#811`.

## Vừa hoàn tất (`#769–#808`)
- **P0 bản quyền tầng 1 (`#801` đã gộp):** `/list` chỉ trả `72` sách `PUBLIC-DOMAIN` cho khách, `/content` chặn `43/43` non-PD (`HTTP 403`), `/search` sạch `0` rò (`Sachvui.Com`, `Ngô Tất Tố`, `Vũ Tài Lục`, `Campbell`).
- **UX, Tìm kiếm & Học thuật:** `#781` (Bàn duyệt Atoms `72.364/72.364`, sạch tím AI, `EXPECTED_FILES=319`), `#786` (`Gia đạo 429` + `Escape`/`role="dialog"`), `#795` (`Ca 304f` sạch Markdown search), `#798` (*Bát Tự v8.0* sạch `Menlo=0`, `/ToUnicode <>=0`, `265→0` ký tự vỡ), `#790` (*Lục Nhâm* errata), `#782` (Bell/Herder), `#783` (Docker per-line COPY `v8.0`), `#799` (Bát Tự Ch. `23`), `#800` (đồng bộ 11 Nhân Tướng), `#808` (*Thanh Nang Tự*).

## Hàng đợi PR đang mở (cuối buổi sáng 31/12)
- **Đã `ĐẠT` (`0 P0/P1`), chờ CI xanh để gộp (`11` PR):** `#804` (*Linh Kỳ Kinh* bỏ lặp `1.`), `#805` (12/12 Nhân Tướng), `#806` (thẻ 2D:4D), `#807` (P0 `/api/yi-wiki/search` + 9 route lexicon), `#809` (*Nghi Long Kinh*), `#810` (vá `test_w14` `#797` + *Hám Long* `#796`), `#811` (P0 `/figures` + `/api/yi-wiki/{figures,passages,authors}`), `#812` (nền Ch. `23` UI Bát Tự), `#814` (Docker `40/40` tường minh, bỏ glob, thay `#813`), `#816` (đính chính toán học `#802` `46,30%` / `−0,01` điểm %), và `#758` (`1,52 ms`, đang chạy CI).
- **Đang kiểm toán:** `#817` (*Thiên Ngọc Kinh*), `#818` (*Bát Tự v9.0* — kiểm chéo P1 `#802`).
- **Đang chặn gộp (`CHƯA ĐẠT`):** `#779`, `#791`, `#792` (Wave 20–22), `#815` (P1 `/ToUnicode` rỗng 4 dòng Pinyin tr.9).

## Lỗi nền trên `main` đã có PR vá sẵn
- **`#797` gãy `tests/test_w14_pd_nankinh_kymon.py:131`** → **PR `#810` (`ĐẠT`)**.
- **`#803` gãy `tests/tu_vi_lab/test_dot215_index_209.py:63`** (`9.024.942 → 9.099.894 B`) → **PR `#819` (đang kiểm toán)**.
- **`#802` sai nền `1−0,9⁶ = 46,86%`** → **PR `#816` (`ĐẠT`, sửa về `46,30%` / `−0,01` điểm %)**.

## Bước tiếp theo
1. Gộp cuốn chiếu `#807`, `#811`, `#810`, `#819`, `#814`, `#816`, `#758`, `#804`, `#805`, `#806`, `#809`, `#812` khi CI xanh.
2. Kéo ảnh GHCR mới lên `https://kinhdich.online`, đo sống xác nhận `403` non-PD / `passages=[]` / `/figures` khóa / `0` Markdown search / `Menlo=0`, báo `[NO-ACK]` sang `oz/oz-kiem-dinh`.

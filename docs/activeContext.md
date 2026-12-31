# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2026-12-31 (`origin/main` @ `69367c4c3`) · **Live `https://kinhdich.online`:** `7b3d8acd5` (`index-COjUBhU8.js`, `/`, `robots.txt`, `sitemap.xml` `200` `~0,20s`, gzip bật), `deploy.yml` đang dựng GHCR mới chứa **`#801` + `#807`**.

## Vừa hoàn tất (`#769–#813`)
- **P0 bản quyền tầng 1–2 đã gộp (`#801`, `#807`):** `/list` chỉ trả `72` sách PD cho khách, `/content` chặn `43/43` non-PD (`403`), `/search` `0` rò, `/api/yi-wiki/search` trả `passages=[]`, `9` route đọc `/api/yi-lexicon/restored/*` chặn `401/403`.
- **UX, PDF & Học thuật:** `#781` (Atoms `72.364/72.364`, `EXPECTED_FILES=319`), `#786`, `#795`, `#798` (*Bát Tự v8.0* sạch `Menlo`), `#804` (*Linh Kỳ Kinh* bỏ lặp `1.`), `#806` (2D:4D), `#808` (*Thanh Nang*), `#809` (*Nghi Long*), `#812` (UI Ch. `23`), `#813` (Docker `40` PDF, còn glob).

## Hàng đợi PR đang mở (cuối buổi sáng 31/12)
- **Đã `ĐẠT`, chờ CI xanh để gộp (`6` PR):** `#810` (vá `test_w14` `#797` + *Hám Long* `#796`), `#811` (P0 `/figures` + `passages`/`authors`), `#814` (Docker `40/40` tường minh, bỏ glob), `#816` (đính chính `#802` `46,30%` / `−0,01` điểm %), `#819` (`9.099.894 B` `#803`), `#821` (Ch. `25` *Trích Thiên Tủy*).
- **Đang tái kiểm / kiểm toán:** `#758` (`ĐẠT V6 @ 83a05fec`, chờ tái kiểm delta `2968ebd3` `1,52 ms`), `#824`, `#825`.
- **Đang chặn gộp (`CHƯA ĐẠT`):** `#779`, `#791`, `#792` (Wave 20–22), `#815` (P1 Pinyin tr.9), `#817` (P1 `test_w15`), `#818` (P1 toán `#802` `v9.0`), `#820` (Pháp 82/18), `#823` (P2 đếm `4→5` tr.8). *(Riêng `#805` đã `ĐẠT` @ `360c522c` kèm P2 tên *Mantegazza*, chờ gỡ xung đột `#814`.)*

## Lỗi nền trên `main` đã có PR vá sẵn
- **`#797` gãy `test_w14_pd_nankinh_kymon.py:131`** → **PR `#810` (`ĐẠT`)**.
- **`#803` gãy `test_dot215_index_209.py:63`** (`9.024.942 → 9.099.894 B`) → **PR `#819` (`ĐẠT`)**.
- **`#802` sai nền `1−0,9⁶ = 46,86%`** → **PR `#816` (`ĐẠT`)**.

## Bước tiếp theo
1. Gộp cuốn chiếu `#810`, `#811`, `#814`, `#816`, `#819`, `#821`, `#758` khi đủ kiểm toán & CI xanh.
2. Kéo GHCR mới lên `https://kinhdich.online`, đo sống khép trọn P0 bản quyền + `Ca 304`, gửi `[NO-ACK]` sang `oz/oz-kiem-dinh`.

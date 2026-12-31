# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2026-12-31 (`origin/main` @ `1850e9f5b`, `#1019`) · **Live `https://kinhdich.online`:** **`b1a321f4d`** (`deploy.yml 52957691973`, `yi-chronos`/`yi-worker`/`yi-redis` healthy, 5/5 warm cache `200`).

## Số đo chuẩn tại `origin/main` (`1850e9f5b`)
- `127` sách `content.md` · `91` PDF trong `data/published` · **`70` PDF** nhúng tường minh trong `Dockerfile`.
- `tests/gate_files.txt = 322` · Chuyên khảo đánh số: Tử Vi `86` · Bát Tự `40` · Nhân Tướng `32` · Phong Thủy `3` · Tết 2027 `6`.

## Vừa hoàn tất & đã lên live (`b1a321f4d`)
- **`Ca 306–306b` ĐẠT ĐÓNG TRỌN (`0 P0 / 0 P1 / 0 P2`):** `oz-kiem-dinh` nghiệm thu 7/7 phép đo sống @ `94c8c9619` (`#955` Liên Hoa 384/384 sạch `TA/KTS`, `#951` `/llms.txt` & JSON-LD).
- **Vá P0/P1/P2 `YICHRONOS-309` (`#984` + `#996`):**
  - `cjk-search` khóa `owner-only` (`passages=0`, `tabular_verses=0`, `private, no-store`, `Vary: Cookie`).
  - `lexicon/search` gọt sạch nhắc nội bộ `Campbell 1931` / `Cheiro 1959` (`total=0, items=[]`; vẫn giữ mục `字母` sạch).
  - `4/4` GET `/api/yi-lexicon/{stats,tiers/manifest,tiers/current-week,library/stats}` → `401`.
  - `3/3` POST `/api/yi-wiki/nhat-ky/{create,update-outcome/1,llm-doc-lai}` `{}` → `401` trước Pydantic `422`.
  - `works` (`15` mục live) & `authors/{1,10,138,139}`: `corpus_id=None`, sạch `CHỜ ANH TÌM`/`Bản TQ`/`harvest`/`CC-BY-NC`, khách nhận `no-store` (`works`/`search`) hoặc `private, no-store` (`authors`/`passages`).
- **Tốc độ, Cache & SEO (`#967`, `#972`, `#981`, `#983`):** `dai-van.html` OG `1200×630` + `Noto Serif`; `7/7` tuyến `wiki-12-tang` PD & `restored-books/export-pdf` PD trả `public, max-age=300, stale-while-revalidate=600` (`Campbell` `403 private, no-store`, `404 no-store`); khóa `#951/#955/#967` vào cổng chặn (`gate_files = 322`).
- Đã gửi bằng chứng tự đo sống (`ALL_LIVE_309_CHECKS_PASSED=1`) sang `oz/oz-kiem-dinh` mời tái kiểm khép `YICHRONOS-309`.

## Lưu ý tồn đọng ngoài Ca 309
- Bảng `methods` còn chuỗi nội bộ (`Per-page extraction ... thieu-khang-tiet-tq:p*`, `PLACEHOLDER`).
- `data/restored_books/thiet-ban-than-so/manifest.json` chưa khai `public_domain`/`source_license_spdx` tường minh.
- `scripts/publish_bat_tu_thuc_chung_pdf.py:76` còn fallback `"Times New Roman"`; `tests/test_static_catalog_cache_headers.py` chưa vào `gate_files.txt`.

## Bước tiếp theo
1. Nhận xác nhận đóng `YICHRONOS-309` từ `oz-kiem-dinh` trên live `b1a321f4d`.
2. Dọn ghi chú nội bộ bảng `methods` và khóa `test_static_catalog_cache_headers.py` vào cổng CI.

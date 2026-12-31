# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `6cd8b21b1`, `#1119`) · **Live `https://kinhdich.online`:** **`fd1a81f79`** (`assets/index-P0cNvs4I.js`, 5/5 dịch vụ khỏe, warm cache `200`, `0,006–1,09s`).

## Số đo chuẩn tại `origin/main` (`6cd8b21b1`)
- `141` sách `content.md` · `105` PDF trong `data/published` · **`84` PDF PD** nhúng tường minh trong `Dockerfile`.
- `tests/gate_files.txt = 327` · **`286` chuyên khảo 12 phái / 16 trường phái** · **`26` ấn phẩm Nhân Tướng** (`#1109`).

## Đã đóng & đã xanh sống (`fd1a81f79`)
- **`Ca 306–306b`, `Ca 309`, `Ca 310 (CD314)`, `Ca 311–312`, `Ca 313`:** `oz-kiem-dinh` xác nhận **`0 P0 / 0 P1 / 0 P2`** (`96/96` PD PDF, `0` rò `PBC/Xuân Cang`, `66+` tuyến `401` trước `422`, `25/25` `/api/sync/*` `401`, `NFD 40/40 PASS`, `Thư viện` hết lỗi A11Y).
- **Quét sống `YICHRONOS-315` (`#1094`) & `ETag ReDoS` (`#1099`) @ `fd1a81f79`:** `overview` `286` chuyên khảo `bad_315=0`, `ETag W/"8ac345207aece263"` → `304`, payload `8k` `If-None-Match` → `200` (`355ms` RTT), `nhan-tuong/sach-12-tang` sạch `replaces_legacy_atom_ids`, `TrangHoiTuPanel` có `"Đo kiểm trên kho cổ thư"`, `robots/sitemap/llms/dai-van.html` `200`.
- **Quét sống `48/48` tuyến `#1085 + #1088`:** `19/19` (`YICHRONOS-313`) + `29/29` (`#1088`) đều trả `401` trước `422`; `GET /api/yi-wiki/methods` = `401` (không còn rò `PLACEHOLDER`/`Per-page`).

## Đã gộp, chờ deploy live (`6cd8b21b1`, run `53010384488`)
- **`#1106` (`YICHRONOS-316`):** `286/286` chuyên khảo sạch `overview` (`NGUYEN_VAN`, `DUNG_SINH_THE`, `TT_161/162`), `SVG` (`aria-label` + `<text>` lá, tuyến tính `O(n)`), `debate-graph` (bắt trọn `dy-/nt-rule-*` & `ORD-*`), `polyphonic` (giữ khóa đỉnh `"policy": "ADR-0002"` & `source_quote_zh`), bỏ `replaces_legacy_atom_ids`.
- **`#1119` (`YICHRONOS-317`):** khóa `owner-only` cho `/api/chu-de-catalog` & `/{chu_de_id}` (`401`/`403`/`200`); `clean_public_glossary_dict()` dọn **9/53** mục glossary công khai (0 rò `natal/chart/transit/aspect/day master/pattern/phase/tagged/framework/layer/overlay/real-time`); `phu_uc 9×6=54` & `tong_cach 4/4` sạch mã thô.

## Tồn đọng P3 ngoài diff (không chặn)
- `engine/bat_tu/nguyen_luu_trace.py:83,184` (`*_stem`), `engine/bat_tu/concept_glossary.py:840` (`snake_case` `**Liên quan:**`), `engine/yi_hermes/chat.py:135` chưa đi qua `clean_public_glossary_dict()`.
- `data/restored_books/thiet-ban-than-so/manifest.json` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc.

## Bước tiếp theo
1. Triển khai `6cd8b21b1` (`53010384488`), đo sống `YICHRONOS-316`/`317`, gửi `[NO-ACK]` mời `oz-kiem-dinh` chốt đóng trọn `Ca 315–317`.
2. Dọn 3 điểm P3 ở mục tồn đọng khi mở đợt bảo trì kế tiếp.

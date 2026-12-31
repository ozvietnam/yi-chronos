# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2026-12-31 (`origin/main` @ `b23024dc7`) · **Live `https://kinhdich.online`:** **ĐẠT ĐÓNG `Ca 304–304f`** (`index-4fJdZUh6.js`, `0 P0/P1/P2/P3`; `73/73` PD, `0` non-PD lộ, `12-mon 10/10`, `24-tab 24/24` Desktop & Mobile, `144/144` ma trận).

## Số đo chuẩn tại `origin/main` (`b23024dc7`)
- `119` sách (`74` `PUBLIC-DOMAIN`, `45` non-PD) · `59` PDF PD (`55/55` nhúng tường minh zero-glob trong `Dockerfile`, `0` non-PD).
- `tests/gate_files.txt = 319` · Bát Tự: `32` chuyên khảo (`01..32`) · Nhân Tướng: `27` báo cáo (`01..27`) · Tử Vi: `79` chuyên khảo (`01..79`).

## Vừa hoàn tất
- **Vách bản quyền & Docker:** `#801`, `#807`, `#811`, `#833` (fail-closed + `Vary`/`private, no-store`), `#814` & `#867` (`55/55` PDF tường minh).
- **Vá P1 `/ToUnicode` Pinyin & Học thuật:** `#832` (Hồng Phạm), `#854` (Ngọc Hạp Ký `118.491 B`), `#859` (Thương Hàn Luận `110.776 B`), `#816`, `#825`, `#835`, `#848`, `#850`, `#868` (Ch. `31`), `#871` (Lục Nhâm Q.3–4, hậu kiểm `ĐẠT`).
- **Kiểm toán `v11.0.pdf` (`#863`):** `2.725.976 B`, `94` trang, `tu_bad=[]`, `fffd=0`, `0` dấu `*`.

## Cần xử lý ngay
- **PR vá `/ToUnicode` Pinyin hậu gộp** cho **`#851`** (*Linh Khu*) & **`#855`** (*Tiềm Hư Luận*): đang chờ CI xanh để gộp.
- **PR `#872` (*Lục Nhâm Q.5–6*):** đã `oz-pr-auditor ĐẠT`, chờ CI `COMPLETED/SUCCESS` để gộp.
- **Cảnh báo hậu gộp `#873` (`b23024dc7`, *Ngũ Vận Lục Khí*):** đã bị gộp dù `CHƯA ĐẠT` (lỗi `岐伯 → Khổng Tử ×5`, trùng heading, nhãn bản nháp `"chưa hoàn thiện"`, `17/17` hộp cắt cứng 478 ký tự, `13` CJK ngoài hộp trên `p03`) → **giữ ngoài `Dockerfile` tới khi sửa `content.md`**.
- **Chặn gộp (`CHƯA ĐẠT`):** `#779`, `#791`, `#792`, `#820`, `#828`, `#837`, `#846`, `#870`.
- **Đang kiểm toán:** `#874` (*Lục Nhâm Q.1–2*), `#875` (Bát Tự Ch. `33`), `#876` (Tổng Mục Lục Mục 11).

## Bước tiếp theo
1. Gộp PR vá `#851`/`#855` và `#872` khi CI xanh.
2. Mở PR `Dockerfile`/`.dockerignore` tường minh **`55 → 58+`** (`#861`, `#865`, `#871`, `#872`, loại trừ `#873`).
3. Kéo GHCR mới (`>= 73ce1d5a1`) lên live `https://kinhdich.online`, xác nhận `ngoc-hap-ky` (`118.491 B`) & `thuong-han-luan` (`110.776 B`).
4. Mở PR vá `test_dot215_index_209.py` (`366` vs `363` do `#856`) và sửa `content.md` P1 của `#873`.

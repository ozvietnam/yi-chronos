# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2026-12-31 (`origin/main` @ `cd68e7465`) · **Live `https://kinhdich.online`:** **`65be296b5`** (`deploy.yml 52936608750`, `index-DFoqw4zR.js`, `index-D8JrPM86.css`, 5/5 container healthy + warm cache `200`).

## Số đo chuẩn tại `origin/main` (`cd68e7465`)
- `119` sách `content.md` · `82` tệp PDF trong `data/published` · **`62/62` PDF** nhúng tường minh trong `Dockerfile` (`#913`).
- `tests/gate_files.txt = 320` · Chuyên khảo đánh số: Tử Vi `84` · Bát Tự `40` · Nhân Tướng `30`.

## Vừa hoàn tất & đã lên live (`65be296b5`)
- **Bảo mật & Auth `Ca 306–306b`:** `#894` (`P2-01`: `13/13` GET `/api/yi-publishing/*` → `401`), `#909` (`P1-03`: `8/8` GPS/feedback/lục-hào → `401`), `#908` (`P1-02`/`P2-02`: `dev_leaks=0`, vá crash `others.map(kemMui)`), `#933` (`P2-05`: `GieoDuyenPanel` đủ `_authHeaders`/`credentials:"include"` & chặn khách 4 nút `require_caller`).
- **Tương phản & UX `Ca 306`:** `#925` (`P2-03`: `.hc-sel >= 120px`, `--hanh-tho` paper `#7a4c0f`, `PersonalQuaiPanel` `color-mix`), `#928` (`P2-04`: Kỳ Môn `.km-insight-num` & `.km-cell-num` `#fff`, `.km-row-lbl` `--read-text-soft`).
- **Lõi Bát Tự & `dot 37`:** `#912` (`'Tỷ Kiên'`), `#916` (vá `#907`+`#910`), `#922` (vá đảo ngũ hành `17.465+3.723` bộ ở `phu_uc_route` & `tong_cach_route`), `#932` (đồng bộ `dot 37` dùng `resolve_thap_than_element()`, sửa `30` lỗi ruff, `test_dot_37` xanh).
- Đã gửi thư `[NO-ACK]` đo thật sang `oz/oz-kiem-dinh` mời tái kiểm live `65be296b5` đóng trọn `Ca 306–306b`.

## Cần theo dõi tiếp
- **PR còn mở của các làn song song:** Wave 20–37 (`#779`, `#791`, `#792`, `#820`, `#828`, `#837`, `#846`, `#880`, `#889`, `#898`, `#914`, `#923`, `#930`, `#934`, `#942`, `#945`), Nhân Tướng (`#941`, `#943`), Bát Tự `v15.0` (`#944`).
- **Lưu ý kỹ thuật nhỏ:** `scripts/publish_bat_tu_thuc_chung_pdf.py:73` còn `Times-New-Roman` trong chuỗi fallback font; `ALL_PATHS` trong `phu_uc_route.py` chưa liệt kê `PATH_NHUOC_THIEU_TRO` (đã định tuyến đủ `9` lộ trình).

## Bước tiếp theo
1. Nhận kết quả tái kiểm `Ca 306–306b` từ `oz-kiem-dinh` trên `index-DFoqw4zR.js`.
2. Kiểm toán/vá `#944` (`v15.0`), `#941/#943` và các PR Wave còn chặn trước khi gộp.

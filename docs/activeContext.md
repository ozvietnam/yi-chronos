# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2026-12-31 (`origin/main` @ `31757ddd4`) · **Live `https://kinhdich.online`** hiện chạy `@ d12a96c4` (`Ca 303` ĐẠT ĐÓNG `0 P0/P1/P2`); hàng đợi vá **`Ca 304`** và **`#675–#722`** đã gộp lên `main`, chờ GHCR hoàn tất để kéo lên máy chủ thật.

## Vừa hoàn tất (`origin/main` đến `31757ddd4`)
- **Đóng trọn `Ca 304` trên `main` (`#704`, `#705`, `#708`, `#710`, `#717`):** HTTP `422` cho `11` tuyến Bát Tự/Đông Y, `/calculate` và `/yi-narrative`; sạch dev-note trên `7.198` passages, `37` authors, `16` works, `ky-mon/wiki`, `my-vip-features`; ẩn `cost_estimate_usd` với người dùng thường.
- **Bảo mật, SEO & UX (`#682`, `#689`, `#693`, `#701`, `#703`, `#707`, `#714`):** `robots.txt` + `sitemap.xml`, FTS5/NFD, CSP/nosniff SVG, gỡ `/Users/...` cố định, vá audio iOS `interrupted`, đủ `16/16` ký tự ẩn `_INVISIBLE_RE`.
- **Thư viện & học thuật (`#690`, `#692`, `#699`, `#700`, `#712`, `#716`, `#718`, `#719`, `#720`, `#721`, `#722`):** `105` thư mục sách (`60` PD manifest), `25` PDF xuất bản (`8` Nhân Tướng), `EXPECTED_FILES = 314`, *Cẩm nang Tết 2027* Phần 9, helper `muc_toan_thu_co_bu`, thẻ đối chiếu Đông–Tây, đính chính Ch76 & báo cáo `19/20`.

## Nợ nhỏ & PR đang theo dõi
- **Sắp gộp khi CI xanh / tái kiểm đạt:** `#726` (Ca 304b lưới `.kt-head` Liên Hoa di động), `#727` (Chuyên khảo 17 Bát Tự), `#729` (lọc chú thích HTML `O(n)` PDF export, chặn `target_year`, tái dùng `list_features_public()`, ẩn `str(e)` Tử Vi, sửa mục lục `76`).
- **Đang chờ sửa/tái kiểm sau `CHƯA ĐẠT`:** `#697`, `#709`, `#723`, `#724` (Wave 16–19, xung đột `EXPECTED_FILES` `315 → 318`), `#715` (PDF Tử Vi v2.0 — đã sạch `↔◌`, chờ tái kiểm V6), `#725` (3 PDF Tinh Mệnh — đã đóng `↔◌`, chờ tái kiểm V3 `max-width: none`), `#728` (chỉnh mẫu số `30,98%` / `23,33%` vs `23,45%`).
- **Phiếu mới ghi nhận (`Ca 304c` P3 & `Ca 304d` P2):** Liên Hoa raw JSON khi `429` + Trang Hội Tụ lặp `"Dương Cục cục 1"`; Thiết Bản lộ `"Ghi chú ADR-0002"`, `"(hien)"`, `mineru/qwen` trong `/stats`, `3/4` câu Bát Quái Gia Tắc thiếu `vi`.
- **Nợ hậu `#719` (đã gộp sớm):** cắt cụt chữ `reflection.` → `reflecti` ở Ch. 7 *Darwin 1872* (`max_chars=215` → cần nâng `225` và tái xuất PDF).

## Bước tiếp theo
1. Theo dõi `deploy.yml` GHCR trên `main` → kéo ảnh lên `https://kinhdich.online` → đo sống `Ca 304`, `Ca 304b`, `robots.txt`/`sitemap.xml`, FTS5, SVG và PDF *Nguyệt Ba*.
2. Gộp cuốn chiếu `#726`, `#727`, `#729` và tái kiểm ngay khi `#715`, `#725`, `#728`, Wave 16–19 đẩy SHA mới.

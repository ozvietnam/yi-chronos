# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2026-12-31 (`origin/main` @ `31757ddd4`) · **Chủ đạo:** Bảng Đích Sứ Mệnh 4 Cột · **Tàu Gộp Mode A:** `allow_auto_merge=true`, `ci.yml` đã bỏ chạy trùng `push`/`PR` (`#251`).

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái hiện tại (2026-12-31) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF 6/6 (`PUBLIC-DOMAIN`)** | **`105` thư mục sách** (`109` mục cấp 1 gồm `by-school/` & `3` tệp chỉ mục; `60` manifest `PUBLIC-DOMAIN`) · **`25` PDF xuất bản** trong `data/published/` (gồm **`8` ấn phẩm Nhân Tướng**, `bat-tu-v6.0`, *Cẩm nang Tết 2027* Phần 9 `#716`) | Xuất bản nốt PDF `PUBLIC-DOMAIN` đợt Wave 16–19 (`#697`, `#709`, `#723`, `#724` đang sửa P1/P2) & 3 cổ tịch Tinh Mệnh (`#725`), vá cắt cụt Ch. 7 *Darwin 1872* hậu `#719` (`#733`) | `#675`, `#687`, `#690`, `#692`, `#699`, `#716`, `#718`, `#719` |
| **2. Wiki Kim Cương & Chuyên khảo** | **Tử Vi:** `80` tệp (`00` mục lục + `79` chuyên khảo) · **Bát Tự:** `16` tệp (`#727` thêm `17`) · **Nhân Tướng:** `20` báo cáo (`#722` đính chính báo cáo `19/20`) · Đã lọc sạch dev-note `7.198` passages (`#710`) | Đính chính mục lục `76` (`#729`), hoàn tất thẻ đối chiếu Đông–Tây (`#721` đã gộp), nối sách thứ 8 vào giao diện (`#732`) | `#686`, `#694`, `#698`, `#700`, `#710`, `#713`, `#721`, `#722` |
| **3. Live `kinhdich.online`** | **`Ca 303` ĐẠT ĐÓNG** (`0 P0/P1/P2` @ `d12a96c4`) · Đã gộp trọn bản vá **`Ca 304`** (`#704`, `#705`, `#708`, `#710`, `#717`), SEO `robots.txt`/`sitemap.xml` (`#701`), FTS5/SVG (`#682`, `#689`), audio iOS (`#703`) | Kéo ảnh GHCR mới nhất lên máy chủ thật, đo sống `Ca 304` + `Ca 304b` (`#726`) + `7`–`8` PDF Nhân Tướng & gửi kiểm định đóng ca | `#682`, `#689`, `#701`, `#703`, `#704`, `#705`, `#708`, `#710`, `#717`, `#718` |
| **4. Kiểm định & Hạ tầng (`314` cổng)** | **`tests/gate_files.txt = 314`**, **`EXPECTED_FILES = 314`** (`#690`) · Người viết ≠ Người chấm (`oz-pr-auditor`) chặn sớm lỗi OCR, `U+FE0E` `↔◌`, `str(e)` và vòng lặp PDF | Đóng `#729` (lọc chú thích HTML `O(n)` trong PDF export, chặn `target_year`, ẩn `str(e)` Tử Vi) & kiểm soát `EXPECTED_FILES` tuần tự `315 → 318` | `#690`, `#714`, `#720`, `#722`, `#727`, `#729` |

## 📚 Kho ấn phẩm & khóa bản quyền

- **Nhân Tướng `8` PDF A5:** *Ma Y / Thái Thanh*, *Thần Tướng / Thiết Quan Đạo / Hứa Phụ*, *Băng Giám*, *Nhân Luận Đại Thông Phú*, *Cheiro–Galton*, *Ngọc Quản Chiếu Thần Cục* (`#692`), *Nguyệt Ba Đỗng Trung Ký* (`#699`/`#718`), *Darwin 1872* (`#719`, nợ P1 cắt chữ `reflecti`).
- **Tử Vi · Bát Tự · Tết · Thần Số:** `Tu-Vi-Tinh-Duoc-v0.5`, `tuvidauso-zh-v1.2`, `tu-vi-dau-so-toan-thu-viet-v1.0`, `dao-tang-tu-vi-dau-so-v1.0`, `bat-tu-thuc-chung-tong-hop-v6.0` (`#675`), `trach-nhat-xong-dat-tet-2027-v1.0` (`#716`), `balliett-philosophy-of-numbers-v2.0`, `cheiro-book-of-numbers-core-v0.2`.
- **Khoá bản quyền cứng:** giữ khóa *Campbell 1931* tới hết `2027-01-01`, giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*, không đẩy sách hiện đại chưa có quyền.

## ✅ Các chặng mới gộp (`#675–#722`)
- [x] **Bảo mật & `Ca 304`:** gỡ `/Users/...` cố định (`#693`), CSP/nosniff SVG Hoàng Cực (`#689`), FTS5 `AND` & NFC (`#682`), `422` cho `11` tuyến Bát Tự/Đông Y + `/calculate` + `/yi-narrative` (`#704`, `#710`, `#717`), sạch dev-note `7.198` passages & ẩn chi phí VIP (`#705`, `#708`, `#710`), đủ `16/16` ký tự ẩn `_INVISIBLE_RE` (`#714`).
- [x] **SEO, UI & Học thuật:** `robots.txt` + `sitemap.xml` (`#701`), audio iOS `interrupted` (`#703`), mẫu đọc 5 giây (`#707`), làm mềm `"dễ ngoại tình"` `11/32 → 0/32` (`#712`), đính chính Ch76 `56/161` vs `59/168` (`#700`), helper `muc_toan_thu_co_bu` (`#720`), thẻ đối chiếu Đông–Tây (`#721`), đính chính báo cáo `19/20` (`#722`).

## 🟢 0 mục chờ CEO (đã đóng băng toàn bộ ngày 30/12/2026)

## ⏭️ Việc tiếp theo
1. Gộp `#726` (Ca 304b di động Liên Hoa), `#727` (Chuyên khảo 17 Bát Tự), `#729` (lọc chú thích PDF, chặn `target_year`, ẩn `str(e)` Tử Vi) khi CI xanh & tái kiểm `ĐẠT`.
2. Kéo ảnh GHCR mới nhất lên `kinhdich.online` → đo sống xác nhận `Ca 304` + `Ca 304b` + PDF *Nguyệt Ba* → báo kiểm định đóng ca.
3. Theo dõi các nhánh đang sửa `CHƯA ĐẠT`: `#697`, `#709`, `#723`, `#724` (Wave 16–19, tăng `EXPECTED_FILES` tuần tự), `#715` (PDF Tử Vi v2.0), `#725` (3 PDF Tinh Mệnh), `#728` (gợi ý tỷ lệ nền Phong Thủy), và trả nợ P1 `reflecti` hậu `#719`.

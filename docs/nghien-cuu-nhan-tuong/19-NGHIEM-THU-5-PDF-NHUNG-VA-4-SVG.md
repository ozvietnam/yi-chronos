# 19 — Nghiệm thu mốc 57 PR `decisions/0051`: 5/5 PDF nhúng A5 (202 trang) & 4/4 sơ đồ SVG sạch tràn chữ

**Cập nhật:** 31/12/2026 · **Nền tảng:** `decisions/0049` (chỉ cổ bản trước năm 1912) · `decisions/0051` (Chủ Sản Phẩm Viện Nhân Tướng Thực Chứng).

## 1. Bảng 9 Pull Request đã gộp sau `#622` (mốc 48): `#632 → #644` (nâng tổng lên **57 PR** `decisions/0051`)

| Đợt | PR | Mã gộp | Nội dung | Kiểm chứng |
|---|---|---|---|---|
| 55 | `#632` | `b729c9362` | Thay nốt `A/L/W` → `Núi / Móc / Xoáy` ở `adapters.fingerprint.note` (`GET /api/nhan-tuong/meta`) và khóa hồi quy 11 chuỗi nội bộ. | `oz-pr-auditor ĐẠT` · CI xanh · Đã gộp |
| 56 | `#634` | `bc67afbd1` | Xuất bản & nhúng ấn phẩm PDF A5 thứ 5 *Nhân Luân Đại Thống Phú* (**34 trang, 472.766 B**, 19 liên kết mục lục, đủ 3 hộp `Lưu ý đọc phản biện`) + sửa tràn viền phải 2 sơ đồ `tam-dinh-ngu-quan.svg` & `thap-hinh-khi-than-tam.svg`. | `oz-pr-auditor ĐẠT` · Kiểm ảnh PNG thật · Đã gộp |
| 57 | `#635` | `a746b7b8e` | Sửa tràn viền chữ & chồng nhãn `Core`/`Δ` trên 2 sơ đồ còn lại `long-ban-tay-cheiro.svg` & `ba-ho-van-tay-galton.svg` (đồng bộ `Núi · Móc · Xoáy`). | `oz-pr-auditor ĐẠT` · Kiểm ảnh PNG thật · Đã gộp |
| 58 | `#636` | `0f0f3d174` | Đóng P2 `#635`: sửa URL `/details/cheiroslanguageo00hamo`, gỡ đường dẫn cứng trong `rebuild_pdf_from_content_md.py`, tái kết xuất đủ 4 PDF #1–#4 với 4 SVG sạch tràn viền. | `oz-pr-auditor ĐẠT` · `25 passed` · Đã gộp |
| 59 | `#637` | `0d65cc254` | Thêm `NguNhacTuDocGuide.vue` (+test): bản đồ tương tác **Ngũ Nhạc (5 núi) · Tứ Độc (4 sông) · Ngũ Thanh (5 âm)** trích từ *Nhân Luân Đại Thống Phú* Phần 4 + cập nhật mô tả sách #5 (`34 tr A5 · 10 phần & 3 lưu ý đọc phản biện`). | `oz-pr-auditor ĐẠT` · `32/32 Vitest` · Đã gộp |
| 60 | `#638` | `ad5193ad8` | Đóng trọn 3/3 P2 `#637`: ký hiệu tắt không trùng (`N/Đ/Tr/T/B`, `Gi/Ho/Tế/Hà`), viền `:focus-visible` cho bàn phím, đổi `<svg role="group">`. | `oz-pr-auditor ĐẠT` · CI xanh · Đã gộp |
| 61 | `#639` | `fc0ff96e5` | Thêm `index_12_tang.json` chuẩn `strata12-v1` (10 chuyên khảo `nldt-sk-01..10`, **100% nguyên văn** từ Chinese Wikisource `rev=762464`/`762468`) cho sách #5 + khóa hồi quy. | `oz-pr-auditor ĐẠT` · CI xanh · Đã gộp |
| 62 | `#642` | `8ea031f98` | Biến 3 thẻ lộ trình 7 ngày thành ô chạm đánh dấu thực hành hôm nay trong RAM tạm (`0/N → N/N`, không `localStorage`, tự reset khi đổi bản đọc). | `oz-pr-auditor ĐẠT` · CI xanh · Đã gộp |
| 63 | `#644` | `a692ec9f1` | Gia cố bảo mật: thêm `X-Content-Type-Options: nosniff` (cả 3 route `POST` + `/svg/*`) và `Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'` cho `/api/nhan-tuong/svg/{kind}`. | `oz-pr-auditor ĐẠT` · CI xanh · Đã gộp |

## 2. Tổng kiểm kê 5/5 ấn phẩm PDF A5 nhúng sẵn sau `#687` (**202 trang · 4.746.668 B · 65 chuyên khảo `index_12_tang.json`**)

| # | Ấn phẩm | Tệp nhúng (`data/published/`) | Trang A5 | Dung lượng | `index_12_tang.json` |
|---|---|---|---|---|---|
| 1 | *Băng Giám · Tâm Tướng · Tuân Tử* | `nhan-tuong-bang-giam-co-dien-v1.0.pdf` | 34 | 1.454.874 B | Có (`10` chuyên khảo) |
| 2 | *Ma Y · Toàn Biên · Thái Thanh* | `nhan-tuong-ma-y-thai-thanh-v1.0.pdf` | 78 | 1.479.716 B | Có (`7` chuyên khảo) |
| 3 | *Nhân Luân Đại Thống Phú (Tứ Khố)* | `nhan-tuong-nhan-luan-dai-thong-phu-v1.0.pdf` | 34 | 472.755 B | Có (`10` chuyên khảo nguyên văn `oldid=762464/762468`) |
| 4 | *Thiết Quan Đao & Hứa Phụ* | `nhan-tuong-thiet-quan-dao-hua-phu-v1.0.pdf` | 28 | 1.083.396 B | Có (`20` chuyên khảo) |
| 5 | *Cheiro & Galton (1892)* | `nhan-tuong-cheiro-galton-thuc-chung-v1.0.pdf` | 28 | 255.927 B | Có (`18` chuyên khảo: `2` gốc + `13` Galton + `3` kiểm định) |

## 3. Ghi chú kỹ thuật phát hiện & xử lý
- *(Đính chính sau kiểm toán độc lập hậu `#650`/`#664`)*: Bản SVG cũ tại `#634`/`#635` còn **2 lỗi thị giác P1** (`tam-dinh-ngu-quan.svg` cắt mất chữ `T` của `"Thượng Đình"` thành `"hượng Đình"` và `ba-ho-van-tay-galton.svg` chứa ký tự `▲` ra `□` trên CairoSVG), `long-ban-tay-cheiro.svg` nhãn `Sinh đạo (Life)` cắt ngang viền bàn tay, và `build_4_editions_0051.py` thiếu `box-sizing: border-box` cho `.svg-plate img` (`+3,20pt`) cùng đường dẫn tuyệt đối cố định. Toàn bộ mã nguồn SVG, CSS (`#673`) và **cả 5/5 tệp PDF A5 nhúng trong `data/published/`** (`202` trang, `margin_right = 39,69pt` chuẩn `0,00pt` tràn lề, `old_galton_txt = 0`, tái xuất qua `rebuild_pdf_from_content_md.py` & `render_book5_nhan_luan_pdf.py`) đã được vá và nghiệm thu sạch.
- Toàn bộ 5/5 sách đều khớp byte-for-byte với `data/published/` qua `tests/test_unified_library_catalog.py` và tự động đóng gói vào Docker bằng quy tắc `nhan-tuong-*.pdf` (không còn trễ khởi động nguội WeasyPrint cho sách #5).
- Lượt triển khai máy chủ thật `kinhdich.online` tiếp theo sẽ đồng bộ trọn gói `#632 → #644` để thay nốt chữ `A/L/W` trên `/api/nhan-tuong/meta`, phục vụ trực tiếp bản PDF nhúng 34 trang cho *Nhân Luân Đại Thống Phú*, và bật tiêu đề bảo mật `nosniff` + `CSP` trên `/api/nhan-tuong/svg/*`.

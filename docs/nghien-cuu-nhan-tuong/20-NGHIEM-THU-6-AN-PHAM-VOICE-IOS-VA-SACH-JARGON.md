# 20 · Nghiệm thu 6 ấn phẩm PD, đồng bộ 4 SVG, sửa đo giọng iOS & xóa sạch thuật ngữ sót

> **Phạm vi:** Tổng kết 6 đợt đã gộp (`#664`, `#676`, `#677`, `#688`, `#692`, `#695`) nối tiếp báo cáo [19-NGHIEM-THU-5-PDF-NHUNG-VA-4-SVG.md](./19-NGHIEM-THU-5-PDF-NHUNG-VA-4-SVG.md), nâng bộ ấn phẩm phạm vi công cộng trước năm 1912 lên **6/6 tệp PDF A5 nhúng sẵn** (**229 trang**, **6.106.498 byte**) và **77 chuyên khảo `index_12_tang.json`**.

## 1. Các đợt đã gộp lên `main`

| PR | Merge SHA | Ngày (UTC) | Nội dung chính |
|---|---|---|---|
| `#664` | `f10abeb9a` | 2026-12-31T00:39:13Z | Đồng bộ `scripts/nhan_tuong_lab/sinh_svg_giai_phau.py` khớp từng byte với 4 SVG sạch + thêm chốt `FORBIDDEN_TOKENS` |
| `#677` | `117d83d6a` | 2026-12-31T00:52:42Z | Chốt kiểm từ cấm không phân biệt hoa–thường (`if tok.lower() in low:`) trong `sinh_svg_giai_phau.py` |
| `#676` | `a2bdaa68e` | 2026-12-31T00:53:27Z | Sửa lỗi đo giọng 5 giây trên iOS Safari/WebView: tạo `AudioContext` và gọi `resume()` đồng bộ trước `await getUserMedia`, xóa sạch mảng mẫu trong `finally` |
| `#688` | `b9825108a` | 2026-12-31T01:07:19Z | Đóng 2 P2 của `#676`: bọc `ctx.resume()` trong `try/finally` và khóa thêm 3 ca biên đồng thời trong `nhanTuongVoiceMeter.test.js` |
| `#692` | `249309451` | 2026-12-31T01:08:51Z | Bổ sung ấn phẩm thứ 6 *Ngọc Quản Chiếu Thần Cục* (27 trang A5, 1.359.830 B, 12 chuyên khảo `strata12-v1`, lọc trùng *Quyển Trung*/*Quyển Hạ*, chuẩn hóa `𤣥 → 玄` bỏ `LastResort`, khóa `tr { break-inside: avoid; }`) |
| `#695` | `3d8137d2a` | 2026-12-31T01:15:31Z | Xóa nốt cụm từ tiếng Anh / kỹ thuật còn sót trên `POST /api/nhan-tuong/phan-tich` và `GET /api/nhan-tuong/sach-12-tang?scope=all` (`Arch/Loop/Whorl`, `vector`, `Cheirognomy`/`Cheiromancy`, `— FACS —`, `HTTP 200 PUBLIC-DOMAIN`) |

## 2. Số đo thực tế 6 ấn phẩm PDF & 77 chuyên khảo trên `origin/main`

| Ấn phẩm PDF (`data/published/`) | Số trang A5 | Dung lượng (B) | Gói `index_12_tang.json` | Số chuyên khảo |
|---|---:|---:|---|---:|
| `nhan-tuong-bang-giam-co-dien-v1.0.pdf` | 34 | 1.454.874 | `nhan-tuong-bang-giam-tam-tuong-tuan-tu` | 10 |
| `nhan-tuong-ma-y-thai-thanh-v1.0.pdf` | 78 | 1.479.716 | `nhan-tuong-ma-y-toan-bien-thai-thanh` | 7 |
| `nhan-tuong-ngoc-quan-chieu-than-cuc-v1.0.pdf` | 27 | 1.359.830 | `nhan-tuong-ngoc-quan-chieu-than-cuc-pd` | 12 |
| `nhan-tuong-nhan-luan-dai-thong-phu-v1.0.pdf` | 34 | 472.755 | `nhan-tuong-nhan-luan-dai-thong-phu-pd` | 10 |
| `nhan-tuong-thiet-quan-dao-hua-phu-v1.0.pdf` | 28 | 1.083.396 | `nhan-tuong-than-tuong-thiet-quan-dao-hua-phu` | 20 |
| `nhan-tuong-cheiro-galton-thuc-chung-v1.0.pdf` | 28 | 255.927 | `nhan-tuong-tay-phuong-cheiro-galton` | 18 |
| **Tổng cộng (6/6 ấn phẩm)** | **229** | **6.106.498** | **6/6 gói `strata12-v1`** | **77** |

> Số đo byte lấy trực tiếp từ `origin/main` (`a2c5f40f6`) sau khi các đợt biên tập PDF nối tiếp cập nhật dấu thời gian.

## 3. Đóng ghi chú P2 & bước tiếp theo

- Đã đổi tên `test_all_four_nhan_tuong_pd_books_are_free_of_raw_machine_jargon` thành `test_all_six_nhan_tuong_pd_books_are_free_of_raw_machine_jargon` trong `tests/test_unified_library_catalog.py` (đóng P2 `#692`).
- Đã bổ sung quét `reversed_statement_vi` và `epistemic_stop_boundary_vi` trong `tests/test_nhan_tuong_api.py` (đóng P2 `#695`).
- Các PR đang chạy kiểm tra tự động (đã đạt kiểm toán độc lập): `#699` (ấn phẩm thứ 7 *Nguyệt Ba Đỗng Trung Ký*, 13 trang A5, 10 chương) và `#707` (3 câu đọc mẫu bình tĩnh 5 giây cạnh nút đo giọng).
- Bước kế: sau khi `#699` gộp, nối *Nguyệt Ba Đỗng Trung Ký* vào `restored_books.py`, bộ kiểm thử danh mục và `NhanTuongPanel.vue`, đồng thời kiểm chứng trực tiếp trên `https://kinhdich.online`.

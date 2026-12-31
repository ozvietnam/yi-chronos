# Báo cáo 31 — Nối trọn kệ sách cân xứng `16/16` (`8` Á Đông · `8` Phương Tây · `331` trang A5 · `9.947.227 B` · `149` chương)

> **Cột mốc:** Viện Nhân Tướng Thực Chứng (`decisions/0051`) hoàn tất **`100` PR `decisions/0051`** (cùng `8` PR nền tảng `decisions/0050` = **`108` PR hợp nhất**) với kệ sách **`16/16` ấn phẩm phạm vi công cộng trước năm `1912`**: **`8` kinh điển Á Đông + `8` tác phẩm phương Tây (1817–1900)**, tổng cộng **`331` trang A5 · `9.947.227 B` · `149` chương/chuyên khảo**.

## 1. Hai ấn phẩm mới nối trọn cặp `8` Đông – `8` Tây

| # | Ấn phẩm | Nguồn gốc công cộng | Trang A5 | Byte | Mục | PR / Commit |
|---:|---|---|---:|---:|---:|---|
| 15 | **Lưu Thiệu — *Nhân Vật Chí* (~240 CN)** | `zh.wikisource.org` (`rev=1783931/499858/499857/499859/499861/499855`) | 9 | `351.939` | 6 | `#941` (`732f816d0`) |
| 16 | **Francis Warner, M.D. (1885) — *Physical Expression*** | `archive.org/details/physicalexpressi00warnrich` (`NOT_IN_COPYRIGHT`) | 9 | `202.961` | 6 | `#943` (`bf8fc79a2`) |

*(Lưu ý kiểm chứng bằng `fitz`: ấn phẩm #13 *William James (1890)* cập nhật ở `#900` thành **`298.911 B`**, do đó tổng chính xác của cả `16/16` tệp PDF là **`9.947.227 B`**.)*

## 2. Xác nhận trực tiếp các cải tiến đã lên sóng `https://kinhdich.online` (`index-DFoqw4zR.js`)

- **`#904` (`MythCheckQuiz`):** đã lên sóng bản **`6` hiểu lầm**.
- **`#918` (`EastWestBridgeCard`):** đã lên sóng bản **`7` cặp Đông–Tây** (`Nụ cười & Cơ mắt`…).
- **`#920` (trích dẫn *Cheiro* & ô tìm `390px`):** đã lên sóng câu dịch Việt mạch lạc (*"Hai nhánh song song: xem dáng bàn tay và xem đường chỉ tay…"*), ô tìm gọn **`Tìm chương (vd: nụ cười, khí sắc…)`**.

## 3. Đồng bộ hệ thống ở Đợt 106

- `engine/yi_library/restored_books.py`: bổ sung tiêu đề và phân loại **`Nhân Tướng Học`** cho cả 2 ấn phẩm #15, #16.
- `api/nhan_tuong_routes.py`: mở rộng danh sách tường minh từ `14 → 16` bộ sách (**giữ nguyên đường dẫn `/api/nhan-tuong/muc-luc-14-sach` để tương thích ngược tuyệt đối với trình duyệt cũ**), phục vụ đủ **`16/8/8/149`**.
- `NhanTuongPanel.vue` + `.test.js` + `nhanTuongShare.js`: hiển thị đủ **`16`** liên kết tải nhanh PDF.
- `tests/test_nhan_tuong_book_index.py`: khóa cứng `total_books == 16`, `dong_books == 8`, `tay_books == 8`, `total_chapters_all == 149`.
- `tests/test_unified_library_catalog.py` & `tests/test_nhan_tuong_pack_12tang.py`: kiểm định toàn vẹn PDF, `manifest.json`, `index_12_tang.json`, `0` từ miệt thị cũ.
- `Dockerfile`, `.dockerignore`, `tests/test_published_pdf_embedded.py`: đã khóa tường minh **`64/64` PDF Docker** (không glob) ngay từ `#941` & `#943`.

# Chuyên khảo 73 — Lệch chính tả `Tả Phù/Phụ` ở `viet_names.py`, mở SQLite ghi-đọc ở `star_aliases.py`/`bo_phu_tinh.py`, đối xứng `14` bộ phụ tinh và `vong_sao.py`

> Dữ liệu tái lập: [`docs/nghien-cuu-tu-vi/so-lieu-dot-171-viet-names-aliases-bo-phu-tinh-vong-sao.json`](so-lieu-dot-171-viet-names-aliases-bo-phu-tinh-vong-sao.json) · Kịch bản: [`scripts/tu_vi_lab/kiem_chung_dot_171.py`](../../scripts/tu_vi_lab/kiem_chung_dot_171.py) · Kiểm thử khóa hồi quy: [`tests/tu_vi_lab/test_kiem_chung_dot_171.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_171.py).
> Lưu ý: kết quả thuần kiểm toán mã nguồn và đại số tổ hợp hữu hạn (`12` Hoa Giáp đầu × `12` tháng × `12` giờ, `day=15`, `nam` = `1.728` lá cho `bo_phu_tinh.py`); không dùng dữ liệu đời tư hay mô hình ngôn ngữ lớn.

## 1. Tóm tắt 4 phát hiện cốt lõi

1. **Lệch `19/114` tên sao và `3` cặp chính tả trong `engine/tu_vi/viet_names.py`:**
   - `STAR_VI` có **`108`** khóa nhưng chỉ **`106`** nhãn duy nhất (`2` nhãn lặp: `Liêm Trinh` ← `liem_trinh`/`lien_trinh`; `Đại Hao` ← `dai_hao`/`dai_hao_nien`).
   - Đối chiếu với **`114`** tên sao thực tế từ `an_sao.cast_la_so()` (`9` bảng gồm cả `trang_sinh`), có **`19` tên trên lá số không nằm trong `STAR_VI.values()`**, nổi bật nhất là **`3` cặp lệch chính tả** cùng gốc với lỗi rơi `Khoa` năm Nhâm ở `do_nam_svg.py`:
     - **`Tả Phù`** (lá số) ≠ **`Tả Phụ`** (`viet_names.py:13`)
     - **`Thiên Hỉ`** (lá số) ≠ **`Thiên Hỷ`** (`viet_names.py:34`)
     - **`Trường Sinh`** (lá số) ≠ **`Tràng Sinh`** (`viet_names.py:39`)
   - Các tên còn thiếu gồm `10` sao còn lại của vòng `trang_sinh` (*Mộc Dục, Quan Đới, Lâm Quan, Suy, Bệnh, Tử, Mộ, Tuyệt, Thai, Dưỡng*) và `6` sao/mốc (*Thiên La, Địa Võng, Văn Tinh, Địa Giải, Đẩu Quân, Đại Hao đào hoa*). Ngược lại có **`11`** nhãn trong `STAR_VI` không xuất hiện trực tiếp trong `9` bảng lá số (`Hóa Lộc/Quyền/Khoa/Kỵ`, `Quan Phủ`, `Thiên Hỷ`, `Tràng Sinh`, `Tả Phụ`, `Triệt`, `Tuần`, `Đào Hoa`).

2. **Mở SQLite không chỉ-đọc và lệch `"Tả Phụ"` ở `engine/tu_vi/star_aliases.py`:**
   - `star_aliases.py:70` gọi thẳng `sqlite3.connect(DB_PATH)` (**không `?mode=ro`, không `.as_uri()`, không `try/finally`**).
   - `_VI_TO_CANON` (`28` tên) chứa **`"Tả Phụ"`** (`star_aliases.py:35`), không khớp tên `"Tả Phù"` trong `cast_la_so()`.
   - Kho hạt giống `star_aliases.json` hiện có **`66`** biệt danh và **`12`** mẫu cung.

3. **Đối xứng xác suất nền `14` bộ phụ tinh và mở SQLite không chỉ-đọc ở `engine/tu_vi/bo_phu_tinh.py`:**
   - `bo_phu_tinh.py:149` gọi thẳng `sqlite3.connect(db)` (**không `?mode=ro`, không `.as_uri()`**), và `bo_phu_tinh.py:20` hiển thị `"Tả Phụ – Hữu Bật"`.
   - Trên **`1.728`** lá mẫu (xét cung Mệnh), các bộ ngược chiều đối xứng cùng hội tụ về đúng 3 phân số đóng: **`480/1.728 = 27,78%` (`5/18`)**, **`432/1.728 = 25,00%` (`1/4`)**, và **`288/1.728 = 16,67%` (`1/6`)** (riêng `hong_hy` luôn đối cung nên chỉ đủ cặp qua `đồng cung` / `xung chiếu`).

4. **Độ gọn và 2 điểm dọn nhỏ ở `engine/tu_vi/vong_sao.py`:**
   - Lọc đúng **`14`** chính tinh (`CHINH_TINH`), ánh xạ **`11`** nhãn sách (`_BOOK_LABEL`), áp dụng **`45`** quy tắc thay thế an toàn/lọc vết nội bộ (`_VONG_SAO_REPLACEMENTS`).
   - `vong_sao.py:62` mở bằng chuỗi thô `f"file:{p}?mode=ro"` (chưa dùng `.as_uri()`); `vong_sao.py:11` còn chữ nội bộ `"Iron #9"` trong `docstring`.

## 2. Xác suất nền `du_cap` của `14` bộ phụ tinh tại cung Mệnh (`1.728` lá mẫu)

| Bộ phụ tinh (`slug`) | Số lá `du_cap` / `1.728` | Tỷ lệ |
| --- | ---: | ---: |
| `ta_huu`, `xuong_khuc`, `khong_kiep`, `long_phuong`, `khoc_hu`, `an_quy`, `thai_toa` (mỗi bộ) | 480 | 27,78% |
| `loc_ma` | 444 | 25,69% |
| `kinh_da`, `hoa_linh`, `thai_cao`, `co_qua` (mỗi bộ) | 432 | 25,00% |
| `khoi_viet` | 384 | 22,22% |
| `hong_hy` | 288 | 16,67% |

> **Ghi chú khoa học:** Con số `16,67%`–`27,78%` cho thấy việc "gặp bộ đôi sao ở tam phương tứ chính hoặc giáp Mệnh" là **hiện tượng xác suất nền thường gặp** do phép an sao cơ học, không phải dấu hiệu hiếm gặp đặc biệt — luôn cần đặt trong bối cảnh **kinh nghiệm cổ nhân** và toàn cục lá số.

## 3. Khuyến nghị sửa lỗi kế tiếp (ngoài phạm vi PR tài liệu này)

- **Chốt chế độ chỉ-đọc (`?mode=ro` + `.as_uri()` + `try/finally`):** Sửa `star_aliases.py:70`, `bo_phu_tinh.py:149`, và `vong_sao.py:62` đồng nhất với `cung_sao_mapping.py:122` / `danh_muc.py:59`.
- **Dọn chú thích nội bộ:** Bỏ `"Iron #9"` khỏi `vong_sao.py:11`.
- **Thống nhất bảng tên sao:** Giữ rõ bảng ánh xạ tương đương `Tả Phù ↔ Tả Phụ`, `Thiên Hỉ ↔ Thiên Hỷ`, `Trường Sinh ↔ Tràng Sinh` giữa `cast_la_so()` và `viet_names.py` / `star_aliases.py` (không đổi đột ngột nhãn giao diện đang hiển thị).

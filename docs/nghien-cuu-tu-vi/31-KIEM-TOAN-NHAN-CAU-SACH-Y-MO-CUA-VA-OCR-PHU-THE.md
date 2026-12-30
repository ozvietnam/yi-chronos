# 31. Kiểm Toán Dấu Vân `nhan_cau_sach.json` / `y_mo_cua.json` & Lỗi OCR `"cung Phụ Thê"`

Nghiên cứu **Đợt 58** của **Viện Tử Vi Thực Chứng & Tự Điển (`yi-tu-vi`)** kiểm toán tính đồng bộ giữa các tệp JSON mang dấu vân SHA-1 rút gọn (`van`, `10` ký tự đầu của `engine/tinh_hoa/loi_de.van_tay()`) với kho `wiki.sqlite3` mở chế độ chỉ-đọc (`?mode=ro`), đồng thời quét toàn kho `data/restored_books/` tìm lỗi OCR `"cung Phụ Thê"` phát hiện ở Đợt 52. Mọi số liệu gốc lưu tại `docs/nghien-cuu-tu-vi/so-lieu-dot-58-van-hash-ocr.json`, tái lập bằng `scripts/tu_vi_lab/kiem_chung_dot_58_van_hashes_and_ocr.py`.

---

## 1. Tổng quan đối chiếu dấu vân (`van`) với `wiki.sqlite3` (chỉ-đọc)

| Tệp dữ liệu | Số mục | Tìm thấy | Hợp đồng băm chạy thật | Lệch thô (`raw`) | Lệch sau `sua_chu_in_sai` | Lệch chạy thật | Phân bố `founder_verified` |
| --- | ---: | ---: | --- | ---: | ---: | ---: | --- |
| `data/tu_vi/y_mo_cua.json` *(nền `main`)* | `411` | **`411 / 411`** | `raw` *(`cung_sao_mapping.py:104`)* | **`0`** | `1` *(tham chiếu `1045654`)* | **`0`** | `fv=1: 411` (`100%`) |
| `data/tu_vi/nhan_cau_sach.json` | `3.047` | **`3.047 / 3.047`** | `post_sua_chu_in_sai` *(`doc_cung.py:106`)* | `9` | **`3`** | **`3`** | `fv=1: 2.379` (`78,08%`) · `fv=0: 617` (`20,25%`) · **`fv=-1: 51` (`1,67%`)** |

- **`nhan_cau_sach.json` phân bố nhãn `ve`:** `nguoi: 2.758`, `nghe: 163`, `phu: 126`.
- **`51` mục `founder_verified = -1`** (đã đánh dấu loại) nằm trọn **`51 / 51`** trong cuốn `tu-vi-dau-so-toan-thu-zh` (bộ lọc đọc cung cần tiếp tục chặn theo `founder_verified = 1` trước khi gọi `nhan()`).
- **`617` mục `founder_verified = 0`** tập trung chủ yếu ở `trung-chau-tu-vi-dau-so-2` (`365`), `tuvi-bon-ba-tiktok` (`116`), và `tu-vi-dau-so-toan-thu-zh` (`86`).

---

## 2. Phân tách đầy đủ `9` lệch thô và `3` lệch chạy thật ở `nhan_cau_sach.json`

Toàn bộ **`9`** dòng lệch `van` so với văn bản thô trong `wiki.sqlite3` (`3941–3946, 4055, 4062, 4064`) đều thuộc cuốn `tu-vi-dau-so-toan-thu-vu-tai-luc` (`p63–p64, p74–p75`), đều có `founder_verified = 1`, và **`9 / 9`** đều chứa `"nhân cung"` (bản chữ Hán in `闲宫`, tức *nhàn cung*). Khi đi qua đường chạy thật (`engine/tu_vi/cross_school.py:127` gọi `sua_chu_in_sai()` trước khi `engine/tinh_hoa/doc_cung.py:106` gọi `nhan()`), **`9 / 9` dòng này đều khớp chính xác từng mã SHA-1** — vì vậy **không được** ghi đè `9` mã `van` đó bằng băm thô.

| `atom_id` | Trang | `ve` | `stored_van` | `raw_live_van` | `post_sua_chu_in_sai_van` | Khớp chạy thật? |
| ---: | ---: | --- | --- | --- | --- | --- |
| `3941` | `63` | `nghe` | `a07c5ed274` | `6a0f1dbf2a` | `a07c5ed274` | **Khớp** |
| `3942` | `63` | `nghe` | `028a2b5631` | `63ddcc377f` | `028a2b5631` | **Khớp** |
| `3943` | `64` | `nghe` | `42f417066b` | `f1abd1962c` | `42f417066b` | **Khớp** |
| `3944` | `64` | `nghe` | `83ab7df4d3` | `211ebd7f58` | `83ab7df4d3` | **Khớp** |
| `3945` | `64` | `nghe` | `a5abd3ec30` | `12ed9f0b6e` | `a5abd3ec30` | **Khớp** |
| `3946` | `64` | `nghe` | `8cb2cef597` | `3b1c989a7e` | `8cb2cef597` | **Khớp** |
| `4055` | `74` | `phu` | `98b85f2ed6` | `f160cdf13c` | `98b85f2ed6` | **Khớp** |
| `4062` | `75` | `nguoi` | `8b053c069e` | `7ff585ae90` | `8b053c069e` | **Khớp** |
| `4064` | `75` | `nguoi` | `c34a558202` | `8e55699ba2` | `c34a558202` | **Khớp** |

Tuy nhiên, khi quét `sua_chu_in_sai()` trên toàn bộ **`3.047`** dòng, phát hiện **`3` dòng khớp thô nhưng lệch sau `sua_chu_in_sai()`** (`runtime_van_mismatch_count = 3`, tất cả thuộc `tu-vi-ham-so` do `sua_cung.py` sửa tên cung):

| `atom_id` | Trang | `ve` | `stored_van` (= `raw_live_van`) | `post_sua_chu_in_sai_van` | Ghi chú |
| ---: | ---: | --- | --- | --- | --- |
| `5834` | `140` | `nguoi` | `7f859a0a73` | `f81aae0d21` | Lệch băm chạy thật; hiện `ve = "nguoi"` nên chưa làm rơi nhãn |
| `5903` | `176` | `nguoi` | `935319186d` | `0cac6c9c3c` | Lệch băm chạy thật; hiện `ve = "nguoi"` nên chưa làm rơi nhãn |
| `17760` | `211` | `nguoi` | `b312fa4fd5` | `8c2fd9774e` | Lệch băm chạy thật; hiện `ve = "nguoi"` nên chưa làm rơi nhãn |

- *(Tham chiếu ở `y_mo_cua.json`: hợp đồng nạp thật của `cung_sao_mapping.py:104` băm văn bản thô nên `runtime_van_mismatch_count = 0`; chỉ có `1` dòng đổi băm nếu chạy thử `sua_chu_in_sai()` là `atom_id = 1045654`, tr. `669`, `stored = raw = 638b4bb2b7`, `post = 93865705f7`.)*

---

## 3. Quét toàn kho `data/restored_books/` cho lỗi OCR `"cung Phụ Thê"` (không phân biệt hoa/thường)

- Quét biểu thức `cung\s+phụ\s+thê` (`re.I`) trên toàn bộ tệp `.md` trong `data/restored_books/` ghi nhận đúng **`10` dòng khớp (`12` lượt chuỗi)** ở **`3` đầu sách (`6` tệp = `3` trang rời + `3` bản gộp)**:
  - `data/restored_books/trung-chau-tu-vi-dau-so-2/pages/p0381.md`: dòng `3` (`2` lượt), `5`, `7` (`4` lượt) · `content.md`: dòng `10130` (`2` lượt), `10132`, `10134` (`4` lượt)
  - `data/restored_books/tu-vi-ham-so/pages/p0042.md`: dòng `44` (`1` lượt) · `content.md`: dòng `1581` (`1` lượt)
  - `data/restored_books/kinh-dich-va-he-nhi-phan/pages/p0637.md`: dòng `9` (`1` lượt) · `content.md`: dòng `19056` (`1` lượt)
- Bản vá `engine/tu_vi/star_aliases.py` (PR `#391`) đã chặn nhận nhầm `phu_mau` ở tầng mã nguồn đối với `"cung Phụ Thê"`.

---

## 4. Khuyến nghị tiếp theo

1. Ghi chú rõ hai hợp đồng dấu vân khác nhau (`y_mo_cua.json` = thô; `nhan_cau_sach.json` = sau `sua_chu_in_sai()`) trong kiểm tra đồng bộ tương lai để không sửa nhầm.
2. Tiếp tục kiểm toán lược đồ `nhap_cot_tien_kinh_tong_doan.json` (tách hai trục `polarity` / `auspiciousness` dạng trường bổ sung không phá vỡ tương thích ngược).

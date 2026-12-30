# 31. Kiểm Toán Dấu Vân `nhan_cau_sach.json` / `y_mo_cua.json` & Lỗi OCR `"cung Phụ Thê"`

Nghiên cứu **Đợt 58** của **Viện Tử Vi Thực Chứng & Tự Điển (`yi-tu-vi`)** kiểm toán tính đồng bộ giữa các tệp JSON mang dấu vân SHA-1 rút gọn (`van`, `10` ký tự đầu của `engine/tinh_hoa/loi_de.van_tay()`) với kho `wiki.sqlite3` mở chế độ chỉ-đọc (`?mode=ro`), đồng thời quét toàn kho `data/restored_books/` tìm lỗi OCR `"cung Phụ Thê"` phát hiện ở Đợt 52. Mọi số liệu gốc lưu tại `docs/nghien-cuu-tu-vi/so-lieu-dot-58-van-hash-ocr.json`, tái lập bằng `scripts/tu_vi_lab/kiem_chung_dot_58_van_hashes_and_ocr.py`.

---

## 1. Tổng quan đối chiếu dấu vân (`van`) với `wiki.sqlite3` (chỉ-đọc)

| Tệp dữ liệu | Số mục | Tìm thấy trong kho | Thiếu ID | Lệch dấu vân (`van`) | Phân bố `founder_verified` |
| --- | ---: | ---: | ---: | ---: | --- |
| `data/tu_vi/y_mo_cua.json` *(nền `main`)* | `411` | **`411 / 411`** | `0` | **`0`** | `fv=1: 411` (`100%`) |
| `data/tu_vi/nhan_cau_sach.json` | `3.047` | **`3.047 / 3.047`** | `0` | **`9`** | `fv=1: 2.379` (`78,08%`) · `fv=0: 617` (`20,25%`) · **`fv=-1: 51` (`1,67%`)** |

- **`nhan_cau_sach.json` phân bố nhãn `ve`:** `nguoi: 2.758`, `nghe: 163`, `phu: 126`.
- **`51` mục `founder_verified = -1`** (đã đánh dấu loại) nằm trọn **`51 / 51`** trong cuốn `tu-vi-dau-so-toan-thu-zh` (cần kiểm xem bộ lọc đọc cung có chặn theo `founder_verified = 1` trước khi gọi `nhan()` hay không).
- **`617` mục `founder_verified = 0`** tập trung chủ yếu ở `trung-chau-tu-vi-dau-so-2` (`365`), `tuvi-bon-ba-tiktok` (`116`), và `tu-vi-dau-so-toan-thu-zh` (`86`).

---

## 2. Phát hiện thật: `9 / 9` dòng lệch dấu vân đều chứa `"nhân cung"` (`Nhàn cung`!)

Toàn bộ **`9`** dòng lệch `van` trong `nhan_cau_sach.json` thuộc duy nhất cuốn `tu-vi-dau-so-toan-thu-vu-tai-luc` (`p63–p64, p74–p75`), đều có `founder_verified = 1`, và **`9 / 9`** đều chứa chuỗi **`"nhân cung"`** (không phân biệt hoa/thường). Ngay trên `p0063.md` của bản phục dựng, dòng trên viết *"Nhàn Cung hoặc Lạc Nhàn"* nhưng đoạn ngay dưới gõ thành *"nhân cung"*.

Vì `engine/tinh_hoa/loi_de.py:175–178` trả về `"nguoi"` bất cứ khi nào `m["van"] != van_tay(cau)`, sự lệch dấu vân này làm **`7 / 9` câu bị rơi nhãn về mặc định `"nguoi"`** (`6` câu `"nghe"` + `1` bài phú cổ `"phu"` `atom_id=4055`):

| `atom_id` | Trang | `ve` lưu trong tệp | `stored_van` | `live_van` | Bị rơi về `"nguoi"`? |
| ---: | ---: | --- | --- | --- | --- |
| `3941` | `63` | `nghe` | `a07c5ed274` | `6a0f1dbf2a` | **Có** |
| `3942` | `63` | `nghe` | `028a2b5631` | `63ddcc377f` | **Có** |
| `3943` | `64` | `nghe` | `42f417066b` | `f1abd1962c` | **Có** |
| `3944` | `64` | `nghe` | `83ab7df4d3` | `211ebd7f58` | **Có** |
| `3945` | `64` | `nghe` | `a5abd3ec30` | `12ed9f0b6e` | **Có** |
| `3946` | `64` | `nghe` | `8cb2cef597` | `3b1c989a7e` | **Có** |
| `4055` | `74` | `phu` | `98b85f2ed6` | `f160cdf13c` | **Có** |
| `4062` | `75` | `nguoi` | `8b053c069e` | `7ff585ae90` | Không |
| `4064` | `75` | `nguoi` | `c34a558202` | `8e55699ba2` | Không |

*(Ghi chú trung thực: phép thay trực tiếp `"nhân cung" → "nhàn cung"` trên văn bản hiện tại chưa khôi phục đúng `stored_van` cũ — tức bản gốc trước đây còn có khác biệt khác ngoài riêng chữ `"nhân"`, nên đợt kiểm toán này ghi đúng cả hai mã `stored_van` và `live_van` mà không suy đoán nguyên nhân.)*

---

## 3. Quét toàn kho `data/restored_books/` cho lỗi OCR `"cung Phụ Thê"`

- Quét biểu thức `cung Phụ [Tt]hê` trên toàn bộ tệp `.md` trong `data/restored_books/` ghi nhận đúng **`6` lượt** ở **duy nhất `1` trang sách** thuộc `trung-chau-tu-vi-dau-so-2`:
  - `data/restored_books/trung-chau-tu-vi-dau-so-2/pages/p0381.md`: dòng `3`, `5`, `7` (`3` lượt)
  - `data/restored_books/trung-chau-tu-vi-dau-so-2/content.md`: dòng `10130`, `10132`, `10134` (`3` lượt bản gộp tương ứng)
- Không phát hiện thêm sách phục dựng nào khác mắc lỗi này; bản vá `engine/tu_vi/star_aliases.py` (PR `#391`) đã chặn nhận nhầm `phu_mau` ở tầng mã nguồn.

---

## 4. Khuyến nghị tiếp theo

1. Đồng bộ lại `van` cho `9` mục (`3941–3946, 4055, 4062, 4064`) trong `data/tu_vi/nhan_cau_sach.json` sau khi rà nguyên văn từng dòng trên `wiki.sqlite3`, để `7` mục (`6` `"nghe"`, `1` `"phu"`) không bị rơi nhãn về `"nguoi"`.
2. Đợt tiếp theo có thể giữ nguyên tệp nguồn phục dựng `p0381.md` (chỉ đọc) hoặc ghi chú lỗi OCR (`"cung Phụ Thê"`, `"Thiên H"`, `"Linh Tình"`, `"Liên Tình"`) ở tầng hiển thị nếu đoạn này từng được đưa vào bài luận.

# Chuyên khảo 63 — Kiểm toán `case_matcher`, `highlights` và `cung_sao_mapping` trên `518.400` lá số

> **Phạm vi:** Đo vét cạn chính xác (*exact exhaustive enumeration*) toàn bộ `518.400` lá số hợp lệ (`12` tháng × `30` ngày × `12` giờ × `60` hoa giáp năm × `2` giới) cho hai mô-đun gợi ý điểm nhấn (`engine/tu_vi/case_matcher.py` + `data/tu_vi/case_studies.json`, `engine/tu_vi/highlights.py` + `engine/tu_vi/la_so_input_builder.py`), và kiểm kê chỉ-đọc (*read-only*, `?mode=ro`) ánh xạ `(sao, cung)` trong `engine/tu_vi/cung_sao_mapping.py`. Mọi con số tái lập 100% từ [so-lieu-dot-146-case-highlights-mapping.json](so-lieu-dot-146-case-highlights-mapping.json) qua `scripts/tu_vi_lab/kiem_chung_dot_146.py`.

---

## 1. Tóm tắt điều hành (Đèn 3 Màu)

| Hạng mục | Kết quả đo thật | Ý nghĩa |
|---|---|---|
| `case_matcher` — tổng tỷ lệ khớp ít nhất `1` mẫu | **`133.632 / 518.400` (`25,7778%`)** | Hơn `1/4` dân số giả định nhận thẻ "giống lá số lịch sử" |
| `tu_lo_dung_manh` (so với điều kiện phú cổ) | Khớp **`43.200` (`8,3333%`)** vs đủ *miếu/vượng + hội Tướng Quân*: **`7.056` (`1,3611%`)** | **Phóng đại `6,12×`** do thiếu lọc độ sáng và không bắt buộc `Tướng Quân` |
| `highlights.cung_ruc_ge_2` & `cung_nang_ge_2` | **`100,0%`** (`518.400`) & **`93,4016%`** (`484.194`) | Ngưỡng `>= 2` luôn bật, mất khả năng phân biệt cung "rực/nặng" thật sự |
| **Lỗi bất đối xứng `thien_quy`** | `thien_quy` có trong `CAT_TINH` nhưng vắng khỏi `VONG_VI_TO_CANON` | **`0 / 518.400`** lá tính `Thiên Quý`, trong khi sao đôi `Ân Quang` tính đủ `100%` |
| `cung_sao_mapping` — độ phủ `14 × 12` | **`168 / 168`** (cả thẻ mạnh `strong` cũng đủ **`168 / 168`**) | Phủ trọn lưới chính tinh; riêng dòng `122` mở SQLite thiếu `?mode=ro` |

---

## 2. Kiểm toán `case_matcher.py` & `data/tu_vi/case_studies.json` (`518.400` lá)

Phiên bản trên `origin/main` đã kiểm *Tam Phương Tứ Chính* (*hội chiếu* đồng cung, tam hợp, đối cung) qua `_all_placed_stars(la_so)` — bao gồm cả `bac_si_belt` (nơi chứa `Tướng Quân`). Tuy nhiên, đối chiếu tỷ lệ nền (*base rate*, tỷ lệ trùng ngẫu nhiên trong toàn không gian lá số) còn **4 điểm lệch thiết kế** rõ ràng:

| Mẫu (`pattern_id`) | Số lá khớp / `518.400` | Tỷ lệ | Phân bố điểm (`score`) | Nhân vật | Ghi chú thực chứng |
|---|---:|---:|---|---:|---|
| `tu_phu_dan` | `4.320` | `0,8333%` | `18`: `2.160` · `22`: `1.440` · `26`: `720` | `6` | `tam_hop_required: "Dần-Ngọ-Tuất"` thừa vì đã khóa `menh_branch="Dần"`; trùng `sorted()` chỉ do thứ tự bảng chữ cái (`"Thân-Tý-Thìn"` sẽ thành `"Thân-Thìn-Tý"`). |
| `tu_pha_thin_tuat` | `7.200` | `1,3889%` | `15`: `7.200` | `2` | Nhánh duy nhất khớp đồng nhất 100% điểm số (`2/144`). |
| `khong_tu_thien_di` | **`86.400`** | **`16,6667%`** | `5`: `21.600` · `7`: `28.800` · `9`: `24.000` · `11`: `9.600` · `13`: `2.400` | `1` | Không khóa chính tinh → đúng **`1/6`** toàn bộ lá số khớp cách Khổng Tử. |
| `tu_lo_dung_manh` | **`43.200`** | **`8,3333%`** | `5`: `28.800` · `7`: `14.400` | `1` | Ghi chú sách nêu *"Liêm Trinh nhập miếu hội Tướng Quân"*, nhưng bộ lọc chỉ bắt buộc `Liêm Trinh` thủ Mệnh. |

- **Phân bố số mẫu khớp đồng thời trên mỗi lá:** `0` mẫu: **`384.768`** (`74,2222%`) · `1` mẫu: **`126.144`** (`24,3333%`) · `2` mẫu: **`7.488`** (`1,4444%`). Tổng khớp ít nhất `1` mẫu = **`133.632`** (`25,7778%`).
- **Tách điều kiện thật của `tu_lo_dung_manh` trên `518.400` lá:**
  - `Liêm Trinh` thủ Mệnh: **`43.200`** (`8,3333%`).
  - `Liêm Trinh` *miếu/vượng* (`level_at` trả chữ thường `'miếu'`, `'vượng'`) tại Mệnh: **`21.600`** (`4,1667%`).
  - `Liêm Trinh` thủ Mệnh và *hội Tướng Quân* (trong *Tam Phương Tứ Chính*, `bac_si_belt` đổi chiều thuận/nghịch theo âm/dương nam nữ): **`14.400`** (`2,7778%`, đúng `1/3` vì `Tướng Quân` chiếm `4/12` cung hợp chiếu — kiểm chéo toàn cục `tq_tam_hop_hoac_dong_xung_menh = 172.800 = 33,3333%`, `tq_dong_cung_menh = 43.200 = 8,3333%`).
  - **Đủ cả ba điều kiện** (*Liêm Trinh tại Mệnh* ∧ *miếu/vượng* ∧ *hội Tướng Quân*): **`7.056`** (`1,3611%`) — thấp hơn **`6,12×`** so với `43.200` lá hiện đang khớp.
- **Chi tiết câu chữ nhỏ:** `case_matcher.py` dòng `105` và `112` còn viết cố định `"(anh tại {menh_branch})"` thay vì đại từ trung tính.

> **Góc nhìn tôn trọng cổ nhân:** các tỷ lệ trên **không** phủ nhận giá trị đọc đồng dạng hay ý nghĩa đạo lý của các tích truyện Toàn Thư Q3–Q4; chúng chỉ chỉ rõ khi chuyển lời phú thành bộ lọc máy, cần nêu kèm *tỷ lệ nền* và lọc đúng đủ điều kiện để người đọc không bị gắn nhãn "giống cổ nhân hiếm" chỉ vì điều kiện quá rộng.

---

## 3. Kiểm toán `highlights.py` & lỗi mất sao `thien_quy` (`518.400` lá)

Phép kiểm bất biến xác nhận toàn bộ các tập sao mà `highlights.py` dùng (`chinh_tinh`, `phu_tinh`, `sat_tinh`, `sao_le`, `sao_q2`, `tu_hoa`, `tuan`, `triet`, `menh_index`, `than_index`) **bất biến theo giới tính**. Bốn sao phụ thuộc ngày âm nằm ở `sao_le` (`Ân Quang`, `Thiên Quý`) và `sao_q2` (`Tam Thai`, `Bát Tọa`), đã được đối chiếu đúng công thức theo ngày.

### 3.1. Bảng tỷ lệ nền từng quy tắc "điểm nổi bật" (`518.400` lá)

| Quy tắc (`highlights.py`) | Điểm ưu tiên | Số lá kích hoạt | Tỷ lệ | Cơ chế toán học |
|---|---:|---:|---:|---|
| `cung_ruc_ge_2` (tối đa cát tinh / cung `>= 2`) | `56` | **`518.400`** | **`100,0%`** | Có `16` cát tinh đi vào `12` cung → theo nguyên lý chuồng bồ câu (*Pigeonhole principle*), luôn có ít nhất `1` cung `>= 2`. |
| `cung_nang_ge_2` (tối đa sát tinh / cung `>= 2`) | `54` | **`484.194`** | **`93,4016%`** | Phân bố cực đại `max_sat`: `1` (`34.206`), `2` (`373.860`), `3` (`102.672`), `4` (`7.470`), `5` (`192`). |
| `bat_ky_di_cach_menh` (ít nhất `1` dị cách Mệnh) | `80–95` | **`308.040`** | **`59,4213%`** | Đa số lá số mang ít nhất `1` nhãn "dị cách". |
| `hoa_ky_4_cung_chinh` (Kỵ ở Mệnh/Phu/Tài/Tật) | `60/76` | `172.368` | `33,25%` | Xấp xỉ `4/12 = 33,3333%`. |
| `tuan_hoac_triet_tai_menh` | `88` | `158.400` | `30,5556%` | Đúng `11/36` (Tuần `1/6`, Triệt `1/6`, giao nhau `tuan_va_triet_cung_menh = 14.400 = 1/36`). |
| `loc_quyen_khoa_tai_menh` | `72` | `122.556` | `23,6412%` | Gần `3/12` (giảm nhẹ do Tứ Hóa có lúc trùng cung). |
| `menh_than_dong_cung` | `80` | `86.400` | `16,6667%` | Đúng `2/12` (giờ Tý và giờ Ngọ). |
| `vo_chinh_dieu` | `95` | `85.824` | `16,5556%` | Lệch nhẹ khỏi `24/144` do phân phối không đều của Ngũ Cục. |
| `khong_hoac_kiep_tai_menh` | `82` | `79.200` | `15,2778%` | Đúng `11/72 = 1/6 - 1/72` (trùng cung tại giờ Tý và giờ Ngọ). |

Phân bố cực đại cát tinh trên `1` cung (`max_cat_per_palace_dist`, không tính `thien_quy`): `2`: `30.300` · `3`: `265.744` · `4`: `167.032` · `5`: `44.400` · `6`: `8.898` · `7`: `1.638` · `8`: `364` · `9`: `18` · `10`: `6`.

### 3.2. Lỗi mất đối xứng `thien_quy` (nên vá ở đợt mã nguồn riêng)

- Trong `engine/tu_vi/highlights.py`, `CAT_TINH` liệt kê đủ `17` sao, gồm cả `"an_quang"` lẫn `"thien_quy"`.
- Trong `engine/tu_vi/la_so_input_builder.py`, `"Ân Quang": "an_quang"` nằm trong `VONG_VI_TO_CANON` (được nạp vào `vong_sao_per_palace`), nhưng **`"Thiên Quý": "thien_quy"`** chỉ nằm ở `SAO_NHO_THEM` (dòng `64`), **không** nằm trong `VONG_VI_TO_CANON`.
- Hệ quả: `cat_tinh_unreachable_in_input = ["thien_quy"]` (`0 / 518.400` lá tính `Thiên Quý`), trong khi `sat_tinh_unreachable_in_input = []` (`8/8` sát tinh đủ mặt, gồm cả `hoa_ky` và ba hóa cát `hoa_loc`, `hoa_quyen`, `hoa_khoa` đã có trong `phu_tinh_per_palace`).

---

## 4. Kiểm kê chỉ-đọc `cung_sao_mapping.py` (dữ liệu thật `wiki.sqlite3`)

- **Cảnh báo an toàn DB:** `engine/tu_vi/cung_sao_mapping.py:122` mở `sqlite3.connect(DB_PATH)` **không** có `?mode=ro` (khác với `vong_sao.py` dùng `file:{p}?mode=ro` ở chế độ `uri=True`). Báo cáo này đã truy vấn bằng `?mode=ro`.
- **Thống kê phủ dữ liệu sống:**
  - Tổng dòng ứng viên (từ `8` nguồn cổ thư/bài giảng đã lọc `anti_paradigm` và `quan_diem`): **`6.470`**.
  - Đã gắn thẻ `(sao, cung)`: **`3.385`** (`2.853` thẻ mạnh `star_primary` = **`84,28%`**, `532` thẻ yếu); chưa gắn thẻ: **`3.085`**.
  - Trạng thái duyệt: `2.662` dòng `verified = 1`, `723` dòng `verified = 0`.
  - Lọc tên tác giả cụ *Thiên Lương* khỏi sao *Thiên Lương*: loại đúng **`34`** gắn nhầm.
  - Số cặp `(sao, cung)` duy nhất: **`1.005`** (`644` cặp mạnh), tổng cạnh **`6.926`**; bảng mở cửa bổ sung `y_mo_cua.json`: **`414`** mục.
  - **Độ phủ lưới `14` chính tinh × `12` cung:** **`168 / 168`** (và **`168 / 168`** ngay cả khi chỉ xét thẻ mạnh).
- **Phân bố theo nguồn (`by_school`):** `trung-chau-tu-vi-dau-so-2` (`2.047`) · `tu-vi-dau-so-toan-thu-vu-tai-luc` (`598`) · `tu-vi-ham-so` (`299`) · `tu-vi-nghiem-ly-toan-thu-thien-luong` (`149`) · `tuvi-bon-ba-tiktok` (`146`) · `tu-vi-dau-so-toan-thu-zh` (`86`) · `nguyet-do-so-menh-tiktok` (`31`) · `tu-vi-huy-tuan-tiktok` (`29`).
- **Top 5 cặp dày nhất:** `(tu_vi, menh)` `132` · `(thai_duong, menh)` `74` · `(vu_khuc, menh)` `71` · `(that_sat, menh)` `63` · `(thai_am, menh)` `63` — phản ánh thiên lệch trọng tâm cổ thư vào cung **Mệnh**.

---

## 5. Đề xuất hành động (không sửa mã nguồn trong chuyên khảo này)

1. **P1 (bảo toàn đối xứng dữ liệu):** đưa `"Thiên Quý"` vào `VONG_VI_TO_CANON` (hoặc đồng bộ với `highlights.CAT_TINH`) kèm kiểm thử hồi quy để `an_quang` và `thien_quy` đối xứng trong `cung_ruc`.
2. **P1 (an toàn DB chỉ-đọc):** sửa `engine/tu_vi/cung_sao_mapping.py:122` sang `sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)`.
3. **P2 (chống lạm phát tỷ lệ nền):** hiển thị tỷ lệ nền thật (`16,67%` Khổng Tử, `8,33%` Tử Lộ nếu chưa lọc miếu/vượng + Tướng Quân, `59,42%` bất kỳ dị cách Mệnh) và nâng ngưỡng `cung_ruc`/`cung_nang` (ví dụ `>= 4` cát tinh / `>= 3` sát tinh để chỉ nêu điểm thật sự tập trung).
4. **P2 (làm sạch `case_matcher`):** đổi `"(anh tại ...)"` sang trung tính và bỏ `tam_hop_required` thừa hoặc so sánh theo tập hợp `set(...)` thay vì chuỗi `sorted()`.

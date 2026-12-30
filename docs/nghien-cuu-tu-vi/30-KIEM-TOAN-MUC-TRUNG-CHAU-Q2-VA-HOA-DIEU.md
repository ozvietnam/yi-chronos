# 30. Kiểm Toán `muc_trung_chau_q2.json` (`223` Mục) & `trung_chau_hoa_dieu.json` (`65` Luật)

Nghiên cứu **Đợt 56** của **Viện Tử Vi Thực Chứng & Tự Điển (`yi-tu-vi`)** kiểm toán hai bảng tri thức trụ cột thuộc dòng *Trung Châu Tử Vi Đẩu Số* (Tam Hợp Phái), tách bạch dữ liệu đã xác minh trên văn bản gốc và số đo vét cạn trên không gian `518.400` lá số (không dùng mô hình ngôn ngữ, không suy diễn số phận):

1. `data/tu_vi/muc_trung_chau_q2.json` (`223` mục lục Chương 4–5 của *Trung Châu* quyển 2)
2. `data/tu_vi/trung_chau_hoa_dieu.json` (`65` luật phụ lục *Ý nghĩa của bốn mươi Hóa diệu* quyển 1)

Mọi số liệu gốc lưu tại `docs/nghien-cuu-tu-vi/so-lieu-dot-56-muc-q2-hoa-dieu.json`, tái lập bằng `scripts/tu_vi_lab/kiem_chung_dot_56_muc_q2_hoa_dieu.py`.

---

## 1. Kiểm toán `data/tu_vi/muc_trung_chau_q2.json` (`223` mục)

| Chỉ tiêu | Kết quả | Đánh giá |
| --- | ---: | --- |
| Tổng số mục (`4.*` + `5.*`) | **`223`** (`60` + `163`) | Tăng đơn điệu trang **`0`** bước lùi; **`0`** mã `muc` trùng |
| Đối chiếu tên sao trực tiếp trên trang `trang` | **`223 / 223`** | **`0`** trang lệch sao trên toàn bộ bản phục dựng |
| Chương 4 (`60` thế sao) — phủ `(sao, chi)` | **`168 / 168`** (`100%`) | **`0`** trùng cặp; `36` mục đơn tinh + `24` mục song tinh; **`0`** cặp song tinh bất khả thi trên `12` vị trí `Tử Vi` |
| Chương 5 (sao × cung) — phủ `(cung, sao)` | **`163 / 168`** (`97,02%`) | **`0`** trùng cặp; **khuyết đúng `5` mục** |

### Phát hiện quan trọng: `5` mục khuyết ở Chương 5 đều **có thật** trong bản phục dựng

Do mục lục in/máy quét (`p0893–p0897`) nhảy số bỏ sót, `5` tiểu mục sau vắng mặt trong `muc_trung_chau_q2.json` nhưng nội dung thực tế **vẫn tồn tại đầy đủ** ở `data/restored_books/trung-chau-tu-vi-dau-so-2/pages/`:

| Mục khuyết | Cung | Sao | Trang thật | Tiêu đề nguyên văn trong tệp trang | Ý đã duyệt bị chặn trước khử trùng (`wiki.sqlite3`, chỉ-đọc) |
| --- | --- | --- | ---: | --- | ---: |
| `5.2.8` | `huynh_de` | `thai_am` | `562` | `## 5.2.8. Thái Âm ở cung huynh đệ` | `7` |
| `5.4.9` | `tu_tuc` | `tham_lang` | `635` | `### 5.4.9. Tham Lang ở cung Tử Nữ` | **`23`** |
| `5.6.11` | `tat_ach` | `thien_tuong` | `712` | `### 5.6.11. Thiên Tướng ở cung Tật Ách` | `2` |
| `5.11.12` | `phuc_duc` | `thien_luong` | `864` | `### 11.12. Thiên Lương ở cung Phúc Đức` *(mất chữ số `5.`)* | `4` |
| `5.11.13` | `phuc_duc` | `that_sat` | `865` | `### Thất Sát ở cung Phúc Đức` *(mất mã `5.11.13.`)* | `8` |
| **Tổng** | — | — | — | **`5 / 5` mục xác minh có thật** | **`44` ý** |

- Do `scripts/mo_cua_y_da_duyet.py` kiểm `m["sao"][0] in dau`, các mục lân cận không bị gán nhầm sang sao khác; tuy nhiên thiếu `5` mục này làm **`44` ý đã duyệt** (`nguyen_van`/`gan_dung`, `founder_verified=1`, đạt `du_cau`) bị loại im lặng trước bước khử trùng bộ ba từ (`bo_ba`). Đề xuất bổ sung `5` mục này và tái sinh `y_mo_cua.json` ở **Đợt 57**.

---

## 2. Kiểm toán `data/tu_vi/trung_chau_hoa_dieu.json` (`65` luật)

| Chỉ tiêu | Kết quả | Ghi chú |
| --- | ---: | --- |
| Số luật / dải mã | **`65`** (`40001–40065`) | **`0`** mã trùng; `24` luật có điều kiện `khi`, `41` luật không điều kiện |
| Cặp `(sao, hoa)` duy nhất | **`37`** | Phân bố hóa: `loc: 21`, `quyen: 17`, `ky: 15`, `khoa: 12` |
| Phân bố cung | `menh: 38`, `*: 22` | Còn lại: `dien_trach: 2`, `phuc_duc: 1`, `phu_the: 1`, `tat_ach: 1` |
| Toán tử `khi` (hợp lệ 100%) | `hoimot: 6`, `gioi: 6`, `mot: 5` | `toi: 2`, `chi: 2`, `sang: 2`, `co: 1` |
| Thứ tự trang | **`1` bước lùi** | `40049` (`p825`, `thai_am@khoa`) `→` `40050` (`p817`, `thien_luong@khoa`) |

### Đối chiếu độ phủ với `5` phái Tứ Hóa (`engine/tu_vi/tu_hoa_phai.py`)

Vì phái `trung_chau` đặt `Thiên Phủ` Hóa Khoa ở cả `Canh` lẫn `Nhâm`, tổng số cặp `(sao, hoa)` duy nhất chỉ là `39` (không phải `40`).

| Phái Tứ Hóa | Số cặp trong bảng phái | Phủ trong `hoa_dieu` | Thiếu trong `hoa_dieu` | Dư (ngoài phái) |
| --- | ---: | ---: | --- | --- |
| **`trung_chau`** | `39` | **`37 / 39`** (`94,87%`) | `thai_duong@khoa`, `van_xuong@ky` *(đúng `2` mục quét mờ nêu ở `_ghi_chu`)* | `0` |
| `toan_thu_ban_dich` | `39` | `37 / 39` | `huu_bat@khoa`, `van_xuong@ky` | `0` |
| `mac_dinh` | `39` | `36 / 39` | `huu_bat@khoa`, `ta_phu@khoa`, `van_xuong@ky` | `thien_phu@khoa` |
| `toan_thu_gian_the` | `39` | `36 / 39` | `huu_bat@khoa`, `thien_dong@khoa`, `van_xuong@ky` | `thien_dong@ky` |
| `thien_luong` | `39` | `35 / 39` | `huu_bat@khoa`, `ta_phu@khoa`, `thien_dong@khoa`, `van_xuong@ky` | `thien_dong@ky`, `thien_phu@khoa` |

### Quét vét cạn `518.400` lá số (`0,74 s`, kiểm chứng chéo `200 / 200` lá khớp `hoa_dieu.cac_y`)

- **Dưới phái `trung_chau`:** **`65 / 65`** luật đều kích hoạt (`0` luật chết).
  - Hiếm nhất: `ma 40030` (`tham_lang@quyen` tại `menh`, `mot:hoa_tinh,linh_tinh`, tr. `788`) = **`552 / 518.400`** (`0,1065%`).
  - Rộng nhất: `ma 40045` (`thien_phu@khoa` tại `*`, tr. `819`) = **`103.680 / 518.400`** (`20,0000%`, ứng cả can `Canh` lẫn `Nhâm`).
- **Dưới phái `mac_dinh`:** **`64 / 65`** luật kích hoạt; đúng **`1` luật về `0`** là **`ma 40045`** (`thien_phu@khoa`).
- **Đúng `4` luật lệch số lá giữa `mac_dinh` và `trung_chau`** (cùng bắt nguồn từ bất đồng Hóa Khoa can `Canh` — tương tự mục `#6 tr. 216` trong `trung_chau_q1.json`):

| Mã luật | Cặp sao/hóa | Cung & điều kiện | `mac_dinh` | `trung_chau` |
| ---: | --- | --- | ---: | ---: |
| `40045` | `thien_phu@khoa` | `*` | **`0`** | **`103.680`** |
| `40047` | `thai_am@khoa` | `menh` | `9.216` | `4.752` |
| `40048` | `thai_am@khoa` | `menh`, `sang:thai_am` | `4.320` | `2.160` |
| `40049` | `thai_am@khoa` | `menh`, `gioi:F` | `4.608` | `2.376` |

---

## 3. Phát hiện chính tả chéo cần ghi nhận (chưa sửa trong đợt kiểm toán)

- Hàm `engine/tu_vi/viet_names.py:13` và ghi chú nguồn `engine/tu_vi/tu_hoa_phai.py:45` (cùng docstring `an_sao.py:835,837,839`) viết `"Tả Phụ"`, trong khi bảng mã chạy thật `an_sao.py:281,977,1049`, `khop_la.py:91` dùng `"Tả Phù"`, còn `engine/tu_vi/phu_the/dieu_kien.py:22` và `soat_bai.py:283` ghi chú rõ `"Tả Phù"` là tên chuẩn tránh nhầm. Riêng `la_so_input_builder.py:17` đã ánh xạ cả hai dạng.

---

## 4. Khuyến nghị bước tiếp theo

1. **Đợt 57:** Bổ sung `5` tiểu mục có thật (`5.2.8`, `5.4.9`, `5.6.11`, `5.11.12`, `5.11.13`) vào `data/tu_vi/muc_trung_chau_q2.json` (`223 → 228`, phủ `168 / 168`) và chạy lại `scripts/mo_cua_y_da_duyet.py --ghi` để kiểm lượng ý mới thực sự mở cửa sau khử trùng.
2. **Đợt 58+:** Rà soát thống nhất `"Tả Phù"` / `"Tả Phụ"` ở tầng hiển thị và kiểm tra có cần chú giải giao diện cho `ma 40050` (`p817` đặt sau `p825`).

# 27. Kiểm Toán Cấu Trúc 3 Tầng Luận Giải: `goc_khi`, `nhan_cau_sach`, `dong_dang`

Nghiên cứu **Đợt 49** của **Viện Tử Vi Thực Chứng & Tự Điển (`yi-tu-vi`)** kiểm toán tính toàn vẹn, độ cân bằng phân bố và độ khép kín tham chiếu chéo giữa `3` tệp dữ liệu luận giải cốt lõi trong `data/tu_vi/`:

- **`goc_khi.json`** (`32` sao: `14` chính tinh và `18` phụ tinh)
- **`nhan_cau_sach.json`** (`3.047` nhãn câu sách)
- **`dong_dang.json`** (`1.008` mệnh đề đọc tay)

Mọi số liệu gốc tái lập hoàn toàn bằng `scripts/tu_vi_lab/kiem_chung_dot_49_goc_khi_nhan_cau_dong_dang.py` và lưu tại `docs/nghien-cuu-tu-vi/so-lieu-dot-49-goc-khi-nhan-cau-dong-dang.json`.

---

## 1. Độ khép kín tham chiếu chéo (`0` lệch cả hai chiều)

| Phép kiểm toàn vẹn | Kết quả | Đánh giá |
| --- | ---: | --- |
| Sao không có liên kết `dan` trong `goc_khi.json` | **`0 / 32`** | Mọi sao đều có tối thiểu `1` đường dẫn ý nghĩa |
| Khóa `cung` sai trong `goc_khi.json` và `dong_dang.json` | **`0` / `0`** | Đúng trọn `12` cung chức năng |
| Chủ đề `(cung, y)` chỉ có ở `dong_dang`, thiếu ở `goc_khi` | **`0`** | Khép kín `100%` |
| Chủ đề `(cung, y)` chỉ có ở `goc_khi`, thiếu ở `dong_dang` | **`0`** | Khép kín `100%` (`91` có `dan` + `3` `y_it_sach` + phần bổ sung `khong_dan` hợp đúng `97`) |
| Trùng mã băm nội dung `van` trong `nhan_cau_sach.json` | **`0 / 3.047`** | Toàn bộ `3.047` nhãn câu sách duy nhất |
| Trùng bộ ba `(cung, y, cau)` trong `dong_dang.json` | **`0 / 1.008`** | Không có dòng thừa vô nghĩa |

---

## 2. Thống kê từng tầng dữ liệu

### Tầng A — `goc_khi.json` (`32` sao, `465` liên kết `dan`, `97` mục `khong_dan`)

- **Phân loại nguồn sách gọi là hóa khí (`sach_goi_la_hoa_khi`):** `12` sao `True` / `20` sao `False`.
- **Liên kết dẫn giải (`dan`):** **`465`** liên kết bao phủ **`91`** cặp `(cung, y)`.
- **Mục chưa có đường dẫn thẳng (`khong_dan`):** **`97`** mục (`chua_ro`: `35`, `nguoc`: `32`, `so_dem`: `19`, `di_kem`: `11`) cộng **`3`** mục `y_it_sach`.
- **Sao có nhiều mục `khong_dan` nhất:** `thien_co` (`12`), `thien_dong` (`11`), `tu_vi` (`10`), `liem_trinh` (`9`), `cu_mon` (`8`), `pha_quan` (`5`), `tham_lang` (`5`), `thien_luong` (`5`).

### Tầng B — `nhan_cau_sach.json` (`3.047` nhãn)

- `nguoi` (nói về người): **`2.758`** (`90,52%`)
- `nghe` (nói về nghề): **`163`** (`5,35%`)
- `phu` (vế phụ): **`126`** (`4,14%`)
- Không phát hiện bất kỳ nhóm trùng mã băm `van` nào (`3.047 / 3.047` mã duy nhất).

### Tầng C — `dong_dang.json` (`1.008` mệnh đề, độ lệch cung **`9,87×`**)

| Cung | Số mệnh đề | Tỷ trọng / `1.008` |
| --- | ---: | ---: |
| `phu_the` | **`227`** | **`22,52%`** |
| `menh` | `151` | `14,98%` |
| `tai_bach` | `120` | `11,90%` |
| `quan_loc` | `106` | `10,52%` |
| `tu_tuc` | `102` | `10,12%` |
| `thien_di` | `74` | `7,34%` |
| `tat_ach` | `70` | `6,94%` |
| `phu_mau` | `41` | `4,07%` |
| `dien_trach` | `34` | `3,37%` |
| `no_boc` | `32` | `3,17%` |
| `phuc_duc` | `28` | `2,78%` |
| `huynh_de` | **`23`** | **`2,28%`** |

- **Câu dùng chung đa chủ đề:** **`899`** câu văn duy nhất; có **`96`** câu văn xuất hiện `>= 2` lần gắn cho các chủ đề khác nhau (`109` dòng lặp văn bản, `0` dòng trùng bộ ba `(cung, y, cau)`). Tối đa `4` lần/câu (mệnh đề công chức/giáo dục/tài chính cho nữ và mệnh đề nhạy bén/ngoại giao/ngôn ngữ).

---

## 3. Nhận xét & định hướng cân bằng dữ liệu

1. **Cấu trúc rất sạch:** Khác với nhiều bảng thô hay bị lệch khóa hoặc nhân bản dòng trùng, bộ ba `goc_khi` – `nhan_cau_sach` – `dong_dang` đạt chuẩn toàn vẹn khóa ngoại và khép kín `0` sai lệch hai chiều.
2. **Độ lệch chủ đề rõ rệt theo tâm lý đọc lá số truyền thống:** Nhóm `phu_the` + `menh` + `tai_bach` + `quan_loc` + `tu_tuc` chiếm hơn hai phần ba (`706 / 1.008 = 70,04%`) tổng số mệnh đề, trong khi `huynh_de` (`23`), `phuc_duc` (`28`), `no_boc` (`32`), `dien_trach` (`34`) rất mỏng (`phu_the / huynh_de = 9,87×`). Khi mở rộng đọc tay về sau, nên ưu tiên `4` cung mỏng này trước.
3. **Minh bạch nguồn lý giải:** `97` mục `khong_dan` (trong đó `35` mục `chua_ro` và `32` mục `nguoc`) cho thấy kho hiện có thái độ học thuật lành mạnh: ghi nhận thẳng chỗ nào **chưa truy được lối dẫn từ gốc khí** thay vì gán ép giải thích.

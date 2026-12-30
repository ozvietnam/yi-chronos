# Chuyên khảo 69 — Điểm mù `22/61` sao trong `soat_bai.py`, `45/168` ô lệch Ngũ Hành ↔ độ sáng (`ngu_hanh_nen.py`) và đối sánh `NANG_LOI` (`bien_tap.py`)

> Dữ liệu tái lập: [`docs/nghien-cuu-tu-vi/so-lieu-dot-162-soat-bai-ngu-hanh-bien-tap.json`](so-lieu-dot-162-soat-bai-ngu-hanh-bien-tap.json) · Kịch bản: [`scripts/tu_vi_lab/kiem_chung_dot_162.py`](../../scripts/tu_vi_lab/kiem_chung_dot_162.py) · Kiểm thử khóa hồi quy: [`tests/tu_vi_lab/test_kiem_chung_dot_162.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_162.py).
> Lưu ý: kết quả thuần kiểm toán đại số / hợp đồng mã (không dùng mô hình ngôn ngữ lớn, không dùng dữ liệu đời tư hay đường dẫn cục bộ).

## 1. Tóm tắt 3 phát hiện cốt lõi

1. **Điểm mù `22/61` sao (`36,07%`), va chạm bỏ dấu và phân biệt hoa/thường trong `engine/tu_vi/soat_bai.py`**:
   - Bộ dò lỗi vị trí `loi_vi_tri()` nhận diện `61` tên sao chuẩn trong `_TEN_SAO`, nhưng `vi_tri(ls)` chỉ gộp `4` bảng (`sao_q2`, `sat_tinh`, `phu_tinh`, `chinh_tinh`) → chỉ phủ **`39/61 (63,93%)` sao**; **`22/61 (36,07%)` sao rơi vào vùng mù im lặng (`None`)**: `15` sao `sao_le` (*Ân Quang, Lưu Hà, Phá Toái, Quốc Ấn, Thiên Giải, Thiên Hình, Thiên Phúc, Thiên Quan, Thiên Quý, Thiên Sứ, Thiên Thương, Thiên Thọ, Thiên Trù, Thiên Tài, Thiên Y*), `2` sao `bac_si_belt` (*Tiểu Hao, Đại Hao*), `2` sao `thai_tue_belt` (*Bạch Hổ, Tang Môn*), `1` sao trùng khóa ở cả `thai_tue_belt` lẫn `bac_si_belt` (*Quan Phù* — 官符 và 官府), `1` sao `tuong_tinh_belt` (*Hoa Cái*) và `1` tên đổi riêng (*Quan Phủ* — được ánh xạ ở `doc_tien_trinh.py:52`, `la_so_input_builder.py:69-70`, `viet_names.py:30`, `khop_la.py:120`, nhưng `cast_la_so()` giữ chung tên `"Quan Phù"` ở cả hai vòng).
   - Va chạm khóa bỏ dấu trong `_SAO_KHONG_DAU` (`len = 60` cho `61` sao chuẩn): **`"quan phu": ["Quan Phù", "Quan Phủ"]`** — khóa từ điển chỉ giữ 1 trong 2 sao (phụ thuộc thứ tự băm tập hợp do cả hai chuỗi đều dài `8` ký tự).
   - Bắt lỗi **`"tam hợp thổ"` phân biệt chữ hoa/thường** (`soat_bai.py:248`): `"Có tam hợp thổ."` bắt được (`True`), còn **`"Có Tam hợp Thổ."` bị bỏ lọt (`False`)**.
   - Các phần lõi đều chuẩn xác: `_quan_he()` khớp trên `90` cặp Can có thứ tự (`hợp: 10, khắc: 20, xung: 20`) và `132` cặp Chi có thứ tự (`hợp: 36, tam hợp: 24, hình: 14, hại: 12, xung: 12`); từ điển `tieng_viet.txt` gồm **`4.779` tiếng** (`0/12` từ đời thường bị báo nhầm); bảng sửa gõ hỏng `_GO_HONG` có **`37` mục**.
2. **Độ nhất quán toán học và `45/168` ô lệch của `engine/tu_vi/ngu_hanh_nen.py`**:
   - `quan_he(a, b)` thỏa phản đối xứng (*antisymmetry*) **`25/25`** cặp (`5` mỗi loại: `dong_hanh`, `a_sinh_b`, `b_sinh_a`, `a_khac_b`, `b_khac_a`).
   - `che_hoa(a, b)` hợp lệ đúng **`5/5`** cặp khắc và thỏa đủ 4 đẳng thức vòng `SINH`/`KHAC`.
   - Trên **`168` ô** (`14` chính tinh × `12` cung), **`45/168 (26,79%)` ô** được chính mô-đun đánh cờ `ghi_chu_lech` do sinh–khắc Ngũ Hành không khớp độ sáng cổ (`miếu–vượng–đắc–bình–hãm`). Đáng chú ý: `16/50 (32,00%)` ô `hãm` lại là `cung sinh sao` (`11`) hoặc `đồng hành` (`5`); ngược lại `5/40 (12,50%)` ô `miếu` và `10/37 (27,03%)` ô `vượng` lại rơi vào thế `cung khắc sao` (`b_khac_a`).
3. **Chặn oan từ đa nghĩa giữa `bien_tap.NANG_LOI` và `cross_school._BENH_NANG_RE`**:
   - Trên bộ `9` câu mẫu (`3` nặng, `6` lành tính/thành ngữ): `bien_tap.NANG_LOI` vẫn chặn oan **`4/6`** câu lành tính/thành ngữ (`"không hề mù quáng"`, `"điểm mù nhận thức"`, `"điếc không sợ súng"`, `"câm lặng trước khó khăn"`), trong khi `cross_school._BENH_NANG_RE` (đã siết ở PR `#604`) chỉ còn chạm `1/6` (`"điếc không sợ súng"`).
   - Bảng viết tắt bản Hán trong `bien_tap.py`: **`25` chữ tắt đơn** (`_HAN_TAT_DON`) và **`9` cặp tắt đôi** (`_HAN_TAT_DOI`).

## 2. Phân bố `quan_he` (sao ↔ đất cung) theo mức độ sáng (`168` ô)

| Mức độ sáng | `b_sinh_a` (cung sinh sao) | `dong_hanh` | `a_sinh_b` (sao sinh cung) | `a_khac_b` (sao khắc cung) | `b_khac_a` (cung khắc sao) | Tổng ô |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `miếu` | 12 | 8 | 8 | 7 | 5 | 40 |
| `vượng` | 4 | 10 | 6 | 7 | 10 | 37 |
| `đắc` | 5 | 10 | 6 | 6 | 7 | 34 |
| `bình` | 0 | 1 | 2 | 2 | 2 | 7 |
| `hãm` | 11 | 5 | 10 | 10 | 14 | 50 |
| **Tổng** | **32** | **34** | **32** | **32** | **38** | **168** |

> **Ý nghĩa khoa học:** Bảng trên tái khẳng định một cách trung thực điều mà chính chú thích của `ngu_hanh_nen.py` đã nhắc: sinh–khắc Ngũ Hành giữa sao và cung **chỉ giải thích được một phần nhỏ**, tuyệt đối không phải quy luật duy nhất quyết định bảng miếu–hãm cổ (`45/168` ô lệch rõ rệt).

## 3. Khuyến nghị sửa lỗi kế tiếp (ngoài phạm vi PR tài liệu này)

- Mở rộng `soat_bai.vi_tri(ls)` thêm `sao_le`, `thai_tue_belt`, `bac_si_belt`, `tuong_tinh_belt`: nếu loại trùng `Quan Phù`/`Quan Phủ` và `Đại Hao` thì lấp được `19/22` sao; muốn lấp trọn **`22/22`** cần đổi tên `bac_si_belt["Quan Phù"] → "Quan Phủ"` (khớp `doc_tien_trinh.py:52` / `la_so_input_builder.py:70`) và tách riêng `"Đại Hao"` với `"Đại Hao đào hoa"`.
- Thêm cờ `re.I` cho mẫu dò `"tam hợp thổ"` tại `soat_bai.py:248`.
- Xem xét đồng bộ quy tắc từ đa nghĩa `mù` / `câm` / `điếc` trong `bien_tap.NANG_LOI` theo chuẩn đã siết của `cross_school._BENH_NANG_RE` (tránh chặn nhầm *"không hề mù quáng"*, *"điểm mù nhận thức"*, *"câm lặng"*).

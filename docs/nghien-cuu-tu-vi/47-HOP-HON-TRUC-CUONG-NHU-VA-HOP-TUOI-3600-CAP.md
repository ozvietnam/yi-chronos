# Chuyên khảo 47 — Kiểm toán `hop_tuoi_dau_nam` (`3.600` cặp Hoa Giáp), trục *Cương–Nhu* (`518.400` lá) và lệch khóa `cuc` của `hop_hon.py`

> **Thời gian chạy:** **`0,14 s`** trên trọn **`60 × 60 = 3.600`** cặp Hoa Giáp, **`25`** cặp Cục và **`518.400`** lá số (`TU_HOA_TABLE` mặc định).
> **Số liệu gốc:** [`so-lieu-dot-98-hop-hon-6phai-3600.json`](so-lieu-dot-98-hop-hon-6phai-3600.json) · **Kịch bản:** [`kiem_chung_dot_98_hop_hon_6phai_3600.py`](../../scripts/tu_vi_lab/kiem_chung_dot_98_hop_hon_6phai_3600.py).
> **Tinh thần đọc cổ tịch:** *Các chỉ số hợp tuổi / hợp hôn là tỷ lệ nền (`base rate`) để kiểm chứng độ cân bằng của thang chấm và tránh hiệu ứng thiện cảm / hù dọa đầu năm; không phán định hợp hay tan.*

---

## 1. Thang chấm `hop_tuoi_dau_nam()` trên `3.600` cặp Hoa Giáp (`1984–2043 × 1984–2043`)

- **Tính đối xứng tuyệt đối:** **`asymmetric_pairs = 0 / 3.600`** (`hop_tuoi_dau_nam(a, b) == hop_tuoi_dau_nam(b, a)`).
- **Tỷ lệ nền địa chi (`chi_rel`):** `trung_tinh` **`1.800` (`50,0000%`)**, `tam_hop` **`600` (`16,6667%`)**, `dong_chi` / `luc_hop` / `luc_xung` / `luc_hai` đều **`300` (`8,3333%`)**; **`can_ngu_hop`** đạt **`360` (`10,0000%`)**.
- **Độ lệch dương của `symmetry_index` (`-4..+4`):** trung bình **`+0,5417`** (không đối xứng quanh `0`!).

| Nhóm kết quả (`band`) | Số cặp (`3.600`) | Tỷ lệ | So sánh |
| :--- | :---: | :---: | :--- |
| **`tuong_tro_cao`** (`≥ +2`) | **`1.160`** | **`32,2222%`** | Gấp **`2,37×`** nhóm `can_giao_tiep_kheo` |
| **`can_bang_trung_tinh`** (`-1..+1`) | **`1.950`** | **`54,1667%`** | Chiếm hơn một nửa |
| **`can_giao_tiep_kheo`** (`≤ -2`) | **`490`** | **`13,6111%`** | Chưa tới `1/7` |

- **Cơ chế toán học gây lệch dương:** `tam_hop` (`+2`, `600` cặp = `16,67%`) gấp đôi `luc_xung` (`-2`, `300` cặp = `8,33%`), lại cộng thêm `can_ngu_hop` (`+2`, `360` cặp = `10%`) không có thành phần âm đối ứng. Khi hiển thị đầu năm, nên công bố rõ tỷ lệ nền này để người đọc không ngộ nhận *"hợp nhiều"* là hiếm.

---

## 2. Trục *Cương–Nhu* và `Hóa Lộc` tại `Phu Thê` trên `518.400` lá số (`hop_hon.py`)

`hop_hon.py` chia `14` chính tinh thành **`8` sao `SAO_CUONG`** và **`6` sao `SAO_NHU`**. Phân bố cung `Mệnh` trên toàn không gian `518.400` lá:

| Phân loại cung `Mệnh` | Số lá (`518.400`) | Tỷ lệ |
| :--- | :---: | :---: |
| **`cương` thuần** | **`202.176`** | **`39,0000%`** |
| **`nhu` thuần** | **`158.976`** | **`30,6667%`** |
| **`hỗn hợp`** (cả cương lẫn nhu đồng cung) | **`71.424`** | **`13,7778%`** |
| **`vcd`** (vô chính diệu) | **`85.824`** | **`16,5556%`** |

- **`cương` thuần nhiều hơn `nhu` thuần `+8,3333` điểm % (`+43.200` lá số).**
- **Ngũ hành `Cục` trên `25` cặp `(Cục 1, Cục 2)`:** `sinh` **`10/25` (`40,0000%`)**, `khac` **`10/25` (`40,0000%`)**, `cung` **`5/25` (`20,0000%`)**.
- **`Hóa Lộc` đóng tại `Phu Thê` (bảng mặc định):** **`43.056 / 518.400 = 8,3056%`** (thấp nhẹ hơn `1/12 = 8,3333%` đúng `-144` lá).

---

## 3. Lệch khóa `cuc` giữa `build_la_so_input()` và `hop_hon._tu_vi_compat()`

- **Đường API sống (`api/tu_vi_3layer.py:262`) KHÔNG lỗi** vì `render_from_birth()` chủ động gắn thêm khóa `"cuc"` (`"thuy_nhi_cuc"`, ...).
- **Tuy nhiên**, `engine/tu_vi/la_so_input_builder.py:186` **chỉ xuất khóa `"cuc_name"`** (`build_la_so_input_has_cuc_key: false`), còn `engine/tu_vi/hop_hon.py:106` chỉ đọc `ls.get("cuc")`. Vì vậy bất kỳ lời gọi trực tiếp nào đưa đầu ra của `build_la_so_input()` vào `phan_tich_hop_hon()` sẽ **âm thầm bỏ qua quy tắc `Cục sinh khắc`** (mẫu thử `Canh Ngọ` tháng `5` ngày `15` giờ `Ngọ` nam × `Ất Sửu` tháng `2` ngày `10` giờ `Mão` nữ trong JSON: điểm nhánh `_tu_vi_compat()["diem"]` là `56` khi thiếu `"cuc"` so với `60` khi gắn `"cuc"`, hụt **`4` điểm**; khi đi qua `phan_tich_hop_hon()` với trụ Bát Tự và quẻ Hà Lạc rỗng, `diem_tong` chịu trọng số `0,24` nên dịch `52 → 53`).

---

## 4. Giới hạn phép kiểm

- Chưa đo đầy đủ `diem_tong` của `phan_tich_hop_hon()` trên toàn bộ cặp lá số (vì còn phụ thuộc trụ Bát Tự và quẻ Hà Lạc).
- Nghiên cứu này không sửa `engine/tu_vi/hop_hon.py` hay `engine/tu_vi/la_so_input_builder.py`.

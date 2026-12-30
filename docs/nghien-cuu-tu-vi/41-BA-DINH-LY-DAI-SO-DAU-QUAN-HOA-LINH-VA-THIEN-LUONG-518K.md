# 41. Ba Định Lý Đại Số Trên `518.400` Lá: *Đẩu Quân*, `3` Lối An *Hỏa–Linh* & Phái *Thiên Lương*

Chuyên khảo này chứng minh vét cạn (`exhaustive sweep`) `3` định lý đồng dư tất định trên không gian **`518.400` lá số hợp lệ** từ ba mô-đun chạy thật: `engine/tu_vi/dau_quan.py`, `engine/tu_vi/hoa_linh_phai.py` và `engine/tu_vi/thien_luong.py`.

Mọi số liệu trích trực tiếp từ [`so-lieu-dot-79-dau-quan-hoa-linh-thien-luong-518k.json`](so-lieu-dot-79-dau-quan-hoa-linh-thien-luong-518k.json), tái lập `100%` bằng `scripts/tu_vi_lab/kiem_chung_dot_79_dau_quan_hoa_linh_thien_luong_518k.py` (**`0,13 s`**).

> Lưu ý cách đọc: các định lý dưới đây mô tả **tính chất số học `mod 12` và `mod 4`** của phép an sao; ý nghĩa truyền thống vẫn tôn trọng di sản cổ nhân và không dùng để phán định số phận cứng.

---

## 1. Định lý chia đôi `6–6` của *Đẩu Quân* (`dau_quan.py`)

Trên toàn bộ **`1.728`** bộ `(chi năm lưu niên × tháng sinh × giờ sinh)`, vị trí *Đẩu Quân* (`dq`) và cung `Mệnh` (`menh`) khóa cứng đồng dư:

```text
dq + menh − chi_lưu_niên ≡ 2 (mod 12)
```

Hệ quả là chỉ số cung `(menh − dq) mod 12 ≡ 2 · menh − chi_lưu_niên − 2 (mod 12)` **luôn cùng tính chẵn–lẻ với `chi_lưu_niên`**:
- **Năm Dương chi** (`Tý, Dần, Thìn, Ngọ, Thân, Tuất`): *Đẩu Quân* **chỉ** rơi vào `6` cung chẵn — **`Mệnh`, `Phu Thê`, `Tài Bạch`, `Thiên Di`, `Quan Lộc`, `Phúc Đức`**.
- **Năm Âm chi** (`Sửu, Mão, Tỵ, Mùi, Dậu, Hợi`): *Đẩu Quân* **chỉ** rơi vào `6` cung lẻ — **`Huynh Đệ`, `Tử Tức`, `Tật Ách`, `Nô Bộc`, `Điền Trạch`, `Phụ Mẫu`**.
- Cụ thể ở năm **`Ngọ`** (như **`2026` Bính Ngọ**), số lần *Đẩu Quân* đi vào cung **`Tử Tức`** (lời chú `Q3 p0148`) là **`0 / 144` tổ hợp (`0,0%`)**.

---

## 2. Mức đồng thuận & va chạm của `3` lối an *Hỏa Tinh – Linh Tinh* (`hoa_linh_phai.py`)

Quét đủ **`1.440`** bộ `(can × chi × giờ × giới)` × `360` = **`518.400` lá**:

| Cặp so sánh | Trùng cả `2` sao | Tỉ lệ (`%`) | Trùng riêng `Hỏa` | Trùng riêng `Linh` | Giờ trùng cả `2` |
| --- | ---: | ---: | ---: | ---: | --- |
| **`Trung Châu` ↔ `Toàn Thư`** | `43.200` | **`8,3333%`** (`1/12`) | `43.200` | `43.200` | Chỉ giờ **`Tý`** |
| **`Trung Châu` ↔ `Phần lớn sách Việt`** | **`86.400`** | **`16,6667%`** (`1/6`) | **`302.400`** (`58,3333%`) | **`302.400`** (`58,3333%`) | **`Tý`, `Ngọ`** |
| **`Toàn Thư` ↔ `Phần lớn sách Việt`** | `43.200` | **`8,3333%`** (`1/12`) | `43.200` | `43.200` | Chỉ giờ **`Tý`** |

- **Va chạm `Hỏa == Linh`:**
  - `Trung Châu`: **`0`** (`0,0%`)
  - `Toàn Thư`: **`0`** (`0,0%`)
  - **`Phần lớn sách Việt`** (*Tân Biên* / *Thực Hành*): **`43.200 / 518.400` (`8,3333%` = `1/12`)**.

*(Vì `+6 ≡ −6 mod 12`, ở giờ `Ngọ` việc đếm thuận hay nghịch cho cùng một cung — do đó `Trung Châu` và `Phần lớn sách Việt` hội tụ thêm ở giờ `Ngọ`.)*

---

## 3. Phân bố chính xác của phái *Thiên Lương* (`thien_luong.py`)

Quét đủ **`8.640`** bộ `(can chi × tháng × giờ)` × `60` = **`518.400` lá**:
- **`5` bậc tuổi (`bac_tuoi`):** chia đều tuyệt đối **`12` năm / `60` năm** (**`103.680` lá = `20,0%`** mỗi bậc `1..5`).
- **`am_duong_thuan_nghich`:** chia đôi tuyệt đối **`259.200` thuận lý (`50,0%`)** / **`259.200` nghịch lý (`50,0%`)**.
- **Cặp vòng `(Mệnh → Thân)` theo Thái Tuế (`4 × 4 = 16` cặp lý thuyết):**
  - Chỉ **`8 / 16` cặp** tồn tại, mỗi cặp đúng **`64.800` lá (`12,5%`)** (mọi cặp có hướng trong `{Thái Tuế, Tuế Phá}²` và `{Thiếu Dương, Thiếu Âm}²`, gồm cả `Tuế Phá → Tuế Phá` và `Thiếu Âm → Thiếu Âm`).
  - **`8 / 16` cặp bất khả (`0 / 518.400`)** do `Thân − Mệnh ≡ 2 · hi (mod 12)` (`hi` đếm từ `0`: `Tý = 0..Hợi = 11`, tức `2 · (H − 1)`) luôn là số chẵn nên không bao giờ lệch `1` hoặc `3 (mod 4)`.
- **Động lực đời người (`dong_luc_doi_nguoi` khác `null`):** kích hoạt đúng **`129.600 / 518.400` (`25,0%` = `1/4`)**, gồm `64.800` lá `Thái Tuế → Tuế Phá` và `64.800` lá `Tuế Phá → Thái Tuế`.

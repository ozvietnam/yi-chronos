# Giải Phẫu Tam Thức Đợt 2: Va Chạm `720` Khóa Đại Lục Nhâm (`3,40×` Trung Truyền) & Thái Ất `360` Năm

- **Ngày đo:** `2026-12-31`
- **Bản nền:** `origin/main` (sau PR `#1018`)
- **Nguồn số liệu tái lập:** [so-lieu-tam-thuc-dot2.json](so-lieu-tam-thuc-dot2.json) · Kịch bản: `scripts/tam_thuc_lab/kiem_chung_tam_thuc_dot2.py` · Kiểm thử: `tests/test_dot204_tam_thuc_dot2.py`.
- **Ranh giới nhận thức:** Báo cáo chỉ đo **bất biến toán học vòng quay lịch pháp** (`mod 12 / 60 / 72 / 360`) và **tỷ lệ nền** (`base rate`) của `engine/tam_thuc/`; tuyệt đối không phán định cát hung cá nhân hay quốc gia.

---

## 1. Đại Lục Nhâm (`720` Khóa): Độ Bội Va Chạm `623` & Thiên Lệch Tam Truyền `3,40×`

Quét trọn `60` Hoa Giáp × `12` giờ trên cả `12` *Nguyệt Tướng*:

1. **Bất biến Nguyệt Tướng:** phân bố `12` Địa Chi ở *Sơ Truyền* **giống hệt nhau trên cả `12/12` Nguyệt Tướng** (`so_truyen_invariant_all_12_nguyet_tuong = true`).
2. **Độ bội va chạm `(Tứ Khóa, Tam Truyền)`:** `720` khóa danh nghĩa nén về **`623`** chữ ký phân biệt:
   - **`526`** chữ ký xuất hiện đúng **`1`** lần (`73,06%` không gian khóa).
   - **`97`** chữ ký xuất hiện đúng **`2`** lần (`13,47%` cặp dư; tương ứng **`194/720 = 26,94%`** khóa thuộc cặp trùng; **`0`** bộ ba trở lên; `526 + 2 × 97 = 720`).
3. **Thiên lệch phân bố `12` Địa Chi ở cả `3` tầng Tam Truyền:**

| Bậc *Tam Truyền* | Chi cao nhất | Chi thấp nhất | Tỷ số `Max / Min` |
| --- | --- | --- | ---: |
| **Sơ Truyền** | `Tỵ` — **`84`** (`11,67%`) | `Mùi` — **`46`** (`6,39%`) | **`1,83×`** |
| **Trung Truyền** | `Hợi` — **`102`** (`14,17%`) | `Thìn` — **`30`** (`4,17%`) | **`3,40×`** |
| **Mạt Truyền** | `Dần` — **`95`** (`13,19%`) | `Dậu` — **`38`** (`5,28%`) | **`2,50×`** |

---

## 2. Thái Ất Thần Số (`1864–2223`, `360` Năm = `5 × 72` Cục)

| Chỉ tiêu | Trong `72` cục | Trong `360` năm | Tỷ lệ (`360` năm) |
| --- | ---: | ---: | ---: |
| **Chủ > Khách** | `36` | **`180`** | **`50,00%`** |
| **Khách > Chủ** | `31` | **`155`** | **`43,06%`** |
| **Chủ = Khách (hòa)** | `5` | **`25`** | **`6,94%`** |

- **`exact_5x_72 = true`:** toàn bộ tỷ lệ trên `360` năm lặp đúng gấp `5` lần chu kỳ `72` cục (`36 + 31 + 5 = 72`), `8` cung ngoại vi đều tuyệt đối `45` năm/cung (`Trung Cung 5 = 0`).
- **Phân bố nhóm toán (`360` năm):**
  - *Chủ Toán:* `Đoản toán = 185 (51,39%)` · `Trường toán = 95 (26,39%)` · `Đơn toán = 80 (22,22%)`.
  - *Khách Toán:* `Đoản toán = 225 (62,50%)` · `Đơn toán = 75 (20,83%)` · `Trường toán = 60 (16,67%)`.
- **Ảnh chụp năm `2027` (`Đinh Mùi`):** `Cục 56/72` (*Nhâm Tý Nguyên*) · *Thái Ất* tại **cung `3` — `Cấn (艮)`** (*Đông Bắc*) · *Văn Xương* `Dậu` (cung `6`) · *Kế Thần* `Mùi` (cung `7`) · *Thủy Kích* `Ngọ` (cung `2`) · `Chủ Toán = 13` / `Khách Toán = 9` / `Định Toán = 22` (*Chủ > Khách*, chỉ số đại số rút gọn chưa áp trọng số cổ điển *Vô Thiên / Vô Địa / Vô Nhân*).

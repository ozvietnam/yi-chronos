# 11. Giải Phẫu Bát Trạch Cung Phi, Phi Tinh Đinh Mùi 2027 & Tỷ Lệ Nền Cảnh Báo 8 Hướng (`TN27–TN29`)

> **Tái lập:** `PYTHONPATH=. .venv/bin/python3 scripts/bat_tu_lab/kiem_chung_bat_tu_dot_11.py`  
> **Số liệu gốc:** [so-lieu-dot-11.json](so-lieu-dot-11.json) (`23.175 B`, SHA-256 `e475c1089bc14476431ae96fb023d5c4133e0745b905297c6259ef47440ecdea`)  
> **Kiểm thử tự động:** [test_kiem_chung_bat_tu_dot_11.py](../../tests/bat_tu_lab/test_kiem_chung_bat_tu_dot_11.py) (`2 passed`, `EXIT=0`)  
> **Kỷ luật dữ liệu:** `100%` toán tổ hợp và quy tắc cổ điển phạm vi công cộng (*Bát Trạch Minh Cảnh*, ma phương *Lạc Thư*, *Huyền Không Phi Tinh*). Không chứa dữ liệu cá nhân (`zero_pii: true`), không gọi mô hình ngôn ngữ trả phí (`zero_llm: true`).

---

## 1. Tóm tắt điều hành (3 phát hiện chính)

1. **`TN27` — Đối xứng toán học `Z₂³` hoàn hảo nhưng dân số lệch cố định `5/9` Tây Tứ vs `4/9` Đông Tứ:** Trong toàn bộ `9! = 362.880` hoán vị `1..9`, chỉ có đúng **`8`** ma phương `3×3` tổng `15` (định thức `det = 360`). Bảng `8×8 = 64` cặp *Du Niên* có **`0`** lỗi đối xứng (`4 Cát / 4 Hung = 50,00%` cho mọi cung). Tuy nhiên vì quy ước cổ ánh xạ Trung Cung `5 → Khôn` (nam) và `5 → Cấn` (nữ), **cả hai giới đều rơi vào Tây Tứ Mệnh với tỷ lệ nền đúng `5/9 = 55,56%`** (trên `1900–2050`: nam **`84/151 = 55,63%`**, nữ **`85/151 = 56,29%`**).
2. **`TN28` — Nghịch lý phân hóa Đông–Tây năm Đinh Mùi `2027` (`Cửu Tử Hỏa` nhập Trung Cung, Vận `9`):** Đúng **`4/8 = 50,00%`** hướng ngoài bị gắn cờ truyền thống (`Bắc`: *Ngũ Hoàng năm*; `Tây`: *Tam Sát + Nhị Hắc năm*; `Tây Nam`: *Thái Tuế*; `Đông Bắc`: *Tuế Phá*). Do 3/4 hướng đó thuộc nhóm **Tây Tứ**, người thuộc **Tây Tứ Mệnh** chỉ còn **`4/16 = 25,00%`** cặp *Cát* sạch cờ (`1/4` hướng mỗi quái), trong khi **Đông Tứ Mệnh** còn **`12/16 = 75,00%`** (`3/4` hướng mỗi quái). Đồng thời **`4/8 = 50,00%`** hướng *Sinh Khí* đụng trực diện cờ năm `2027`, và có đúng **`3` lần `Nhị Ngũ giao gia`** (tháng tiết khí `3`, `9`, `12`).
3. **`TN29` — Tỷ lệ nền sợ hãi (`Fear Base Rate`) qua trọn chu kỳ `lcm(9, 12) = 36` năm (`2020–2055`):** Không một năm nào có ít hơn **`3/8`** hướng bị gắn cờ truyền thống, cũng không năm nào vượt quá **`5/8`** hướng. Trung bình **`3,7778 / 8 = 47,22%`** phương hướng luôn mang ít nhất 1 cờ cảnh báo mỗi năm (`3` hướng: `15/36` năm; `4` hướng: `14/36` năm; `5` hướng: `7/36` năm). Điều này chứng tỏ lời khuyên «tránh tuyệt đối mọi hướng có sao xấu» là bất khả thi về mặt tổ hợp — chỉ nên dùng như gợi ý sắp xếp gọn gàng, sạch thoáng và giảm ồn.

---

## 2. Kết quả chi tiết `TN27` — Đối xứng `Z₂³` & phân bố Cung Phi `1900–2050`

- **Chứng minh đại số:**
  - Số ma phương bình thường `3×3` trong `9! = 362.880` hoán vị: **`8`** (nhóm đối xứng nhị diện $D_4$ của *Lạc Thư*).
  - Định thức *Lạc Thư*: **`360`**, tổng mọi hàng/cột/đường chéo: **`15`**.
  - Ma trận *Du Niên* (`8×8 = 64` cặp): **`0`** lỗi đối xứng (`all_quai_have_4_cat_4_hung = true`, tỷ lệ nền ngẫu nhiên **`50,00%`**).
- **Chu kỳ đúng 9 năm (`2020–2028`):** cả nam và nữ đều lặp chính xác **`5` Tây / `4` Đông (`55,56%` / `44,44%`)**.
- **Quét `1900–2050` (`151` năm, `17` năm Trung Cung mỗi giới):**

| Giới tính | Tây Tứ Mệnh | Đông Tứ Mệnh | `χ²` so với `50/50` | `p`-value | Quái tăng gấp đôi do Trung Cung `5` |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Nam** | `84/151` (`55,63%`) | `67/151` (`44,37%`) | `1,9139` | `0,16653` | **Khôn: `33`** (các quái khác `16–17`) |
| **Nữ** | `85/151` (`56,29%`) | `66/151` (`43,71%`) | `2,3907` | `0,122057` | **Cấn: `34`** (các quái khác `16–17`) |

> **Lưu ý thống kê trung thực:** Ở cỡ mẫu `n = 151`, kiểm định `χ²` chưa xuống dưới `0,05` vì biên độ lệch chỉ `+5,56` điểm phần trăm (`5/9 - 1/2`), nhưng đây là **hệ quả đại số tất định** của ánh xạ Trung Cung `5` (`Khôn`/`Cấn`) chứ không phải biến động ngẫu nhiên.

---

## 3. Kết quả chi tiết `TN28` — Phi Tinh Đinh Mùi `2027` × `8` Cung Phi

Trong năm `2027` (*Đinh Mùi*, **Vận `9`**, sao **Cửu Tử (`9`)** nhập Trung Cung):
- **`4` hướng sạch cờ:** `Đông Nam` (sao `8`), `Nam` (sao `4`), `Đông` (sao `7`), `Tây Bắc` (sao `1`).
- **`4` hướng có cờ truyền thống:** `Bắc` (sao `5` — *Ngũ Hoàng năm*), `Tây` (sao `2` — *Tam Sát*, *Nhị Hắc năm*), `Tây Nam` (sao `6` — *Thái Tuế*), `Đông Bắc` (sao `3` — *Tuế Phá*).
- **Tổng hợp `32` cặp `(Cung Phi, hướng Cát)`:** **`16/32` (`50,00%`)** gặp cờ năm `2027`; **`4/8` (`50,00%`)** hướng *Sinh Khí* bị gắn cờ.

| Cung Phi | Nhóm | Hướng *Sinh Khí* (sao `2027`) | Cờ trên *Sinh Khí* | Số hướng *Cát* sạch cờ / 4 |
| :--- | :---: | :--- | :--- | :---: |
| **Khảm** | Đông Tứ | Đông Nam (`8`) | — | **`3/4`** (`Đông`, `Đông Nam`, `Nam`) |
| **Chấn** | Đông Tứ | Nam (`4`) | — | **`3/4`** (`Đông`, `Đông Nam`, `Nam`) |
| **Ly** | Đông Tứ | Đông (`7`) | — | **`3/4`** (`Đông`, `Đông Nam`, `Nam`) |
| **Tốn** | Đông Tứ | Bắc (`5`) | *Ngũ Hoàng năm* | **`3/4`** (`Đông`, `Đông Nam`, `Nam`) |
| **Cấn** | Tây Tứ | Tây Nam (`6`) | *Thái Tuế* | **`1/4`** (`Tây Bắc`) |
| **Khôn** | Tây Tứ | Đông Bắc (`3`) | *Tuế Phá* | **`1/4`** (`Tây Bắc`) |
| **Đoài** | Tây Tứ | Tây Bắc (`1`) | — | **`1/4`** (`Tây Bắc`) |
| **Càn** | Tây Tứ | Tây (`2`) | *Tam Sát*, *Nhị Hắc năm* | **`1/4`** (`Tây Bắc`) |

- **`3` lần `Nhị Ngũ giao gia` trong `12` tháng tiết khí `2027`:**
  1. Tháng tiết khí `3` — cung `7` (**Tây**): niên tinh `2` × nguyệt tinh `5`.
  2. Tháng tiết khí `9` — cung `1` (**Bắc**): niên tinh `5` × nguyệt tinh `2`.
  3. Tháng tiết khí `12` — cung `7` (**Tây**): niên tinh `2` × nguyệt tinh `5`.

---

## 4. Kết quả chi tiết `TN29` — Tỷ lệ nền cảnh báo `8` hướng chu kỳ `36` năm (`2020–2055`)

Do `lcm(9, 12) = 36`, toàn bộ tổ hợp *(Niên tinh × Địa chi năm)* lặp lại đúng sau `36` năm:
- **Thấp nhất:** **`3/8`** hướng bị gắn cờ (**`15/36` năm** = `41,67%`).
- **Phổ biến thứ hai:** **`4/8`** hướng bị gắn cờ (**`14/36` năm** = `38,89%`).
- **Cao nhất:** **`5/8`** hướng bị gắn cờ (**`7/36` năm** = `19,44%`).
- **Trung bình dài hạn:** **`3,7778/8` (`47,22%`)** hướng luôn mang cờ; trung bình chỉ còn **`4,2222/8` (`52,78%`)** hướng sạch hoàn toàn.

| Năm | Can/Chi | Sao Trung Cung | Hướng có cờ / 8 | Hướng sạch / 8 | Các hướng có cờ |
| :---: | :---: | :---: | :---: | :---: | :--- |
| `2020` | Tý | `7` | `3/8` | `5/8` | Bắc, Nam, Đông |
| `2021` | Sửu | `6` | `5/8` | `3/8` | Bắc, Tây Nam, Đông, Đông Bắc, Đông Nam |
| `2022` | Dần | `5` | `3/8` | `5/8` | Bắc, Tây Nam, Đông Bắc |
| `2023` | Mão | `4` | `3/8` | `5/8` | Tây, Tây Bắc, Đông |
| `2024` | Thìn | `3` | `4/8` | `4/8` | Nam, Tây, Tây Bắc, Đông Nam |
| `2025` | Tỵ | `2` | `4/8` | `4/8` | Tây Bắc, Đông, Đông Bắc, Đông Nam |
| `2026` | Ngọ | `1` | `3/8` | `5/8` | Bắc, Nam, Tây Bắc |
| **`2027`** | **Mùi** | **`9`** | **`4/8`** | **`4/8`** | **Bắc, Tây, Tây Nam, Đông Bắc** |
| `2028` | Thân | `8` | `3/8` | `5/8` | Nam, Tây Nam, Đông Bắc |
| `2029` | Dậu | `7` | `3/8` | `5/8` | Nam, Tây, Đông |
| `2030` | Tuất | `6` | `3/8` | `5/8` | Bắc, Tây Bắc, Đông Nam |
| `2031` | Hợi | `5` | `4/8` | `4/8` | Tây, Tây Bắc, Tây Nam, Đông Nam |

---

## 5. Bảng phân loại 3 cột cho người đọc Tết Đinh Mùi `2027`

| 🟢 1. Đã chứng minh chắc chắn | 🟡 2. Giả thuyết mở (cần lưu ý ứng dụng) | 🔴 3. Ngộ nhận / ảo giác tỷ lệ nền cần bỏ |
| :--- | :--- | :--- |
| Chỉ có **`8`** ma phương `3×3` tổng `15`; `Du Niên` lập nhóm đối xứng `Z₂³` (`0` lỗi trên `64` cặp, nền **`50%`** Cát) | Có thể hiển thị trực tiếp tỷ lệ nền **`47,22%`** (`3–5/8` hướng luôn mang cờ) cạnh bảng Phi Tinh trên web để tránh gây lo lắng quá mức | Tin rằng «hướng Tây Tứ / Đông Tứ chia đúng `50/50` dân số» (thực tế quy ước Trung Cung `5` khóa cứng **`5/9 = 55,56%`** Tây Tứ) |
| Năm `2027` (`Cửu Tử` nhập Trung Cung): Đông Tứ còn **`3/4`** hướng *Cát* sạch cờ (`12/16`), Tây Tứ chỉ còn **`1/4`** (`4/16`, duy nhất `Tây Bắc`) | Kiểm tra đối chiếu hướng nắng/gió/nhiệt thực tế (`vat_ly_kien_truc.py`) cho các phòng nằm hướng `Tây`, `Tây Nam`, `Đông Bắc`, `Bắc` | Hoang mang khi thấy hướng *Sinh Khí* của mình dính cờ năm (`4/8 = 50%` Cung Phi đều gặp cảnh này năm `2027`) hoặc tưởng có năm sạch hết `8/8` hướng |

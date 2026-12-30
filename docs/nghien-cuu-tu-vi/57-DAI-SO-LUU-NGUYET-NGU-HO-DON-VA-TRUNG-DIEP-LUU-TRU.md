# Chuyên khảo 57 — Đại số Lưu Nguyệt (Ngũ Hổ Độn) và Định lý Trùng điệp Lưu trú (`Đại Vận ↔ Lưu Niên`)

> **Phạm vi:** Kiểm chứng vét cạn (không lấy mẫu ngẫu nhiên) trên 3 mô-đun đang vận hành:
> - `engine/tu_vi/luu_nguyet.py` (nhịp Tứ Hóa `12` tháng âm lịch theo *Ngũ Hổ Độn*)
> - `engine/tu_vi/luu_tru.py` (hệ sao lưu Đại Vận ↔ Lưu Niên và 4 cờ trùng điệp)
> - `engine/tu_vi/dai_van_luu_nien_phu_the.py` (cung Phu Thê Đại Vận và dấu mốc `Hồng Loan` / `Thiên Hỉ`)
>
> **Dữ liệu tái lập:** `docs/nghien-cuu-tu-vi/so-lieu-dot-125.json` (chạy từ `scripts/tu_vi_lab/kiem_chung_dot_125.py`).  
> **Khóa hồi quy:** `tests/tu_vi_lab/test_kiem_chung_dot_125.py`.

---

## Tóm tắt phát hiện cốt lõi

1. **Chu kỳ `5` năm (`60` tháng) và điểm mù phụ tinh trong `luu_nguyet.py`:** `Ngũ Hổ Độn × TU_HOA_TABLE` lặp lại tuyệt đối sau đúng **`5` năm (`60` tháng)** với cả `10` thiên can xuất hiện đều `6/60` lần. Tuy nhiên vì `natal_universe.py` không trả khóa `"phu_tinh"` trong `dia_ban.cung`, **`30/60` tháng (`50,00%`)** bị mất ít nhất một cung đích sang `"(phụ tinh)"` (`branch=None`), tương ứng **`36/240` ô (`15,00%`)** — riêng **`Khoa` mất `24/60` (`40,00%`)** và **`Kỵ` mất `12/60` (`20,00%`)**.
2. **Ba đẳng thức nhóm vòng `Z₁₂` (số học đồng dư theo 12 cung) trong `luu_tru.py`:**
   - `Lưu Văn Xương(can) ≡ (Lộc Tồn(can) + 3) mod 12` (`10/10` can).
   - `Lưu Văn Khúc(can) ≡ (11 − Lộc Tồn(can)) mod 12` (`10/10` can), tương đương phép phản chiếu `(Xương + Khúc) ≡ 2 mod 12` qua trục Sửu–Mùi.
   - `Niên Giải(chi) = (10 − chi) mod 12` bảo toàn hoàn toàn quan hệ *Tam Phương Tứ Chính* (`TPTC` — độ lệch ∈ `{0, 4, 6, 8}`) trên **`144/144`** cặp địa chi (**`48/144 = 33,3333%`**).
3. **Tính dư thừa đại số giữa các cờ trùng điệp:** Trên toàn bộ **`100/100`** cặp `(can ĐV, can LN)` và trên cả **`5/5`** bảng phái Tứ Hóa đang khai (`mac_dinh`, `thien_luong`, `toan_thu_ban_dich`, `toan_thu_gian_the`, `trung_chau`), **ba cờ boolean `bool(song_loc)`, `bool(xuong_khuc_hoi)`, và `loc_ton_tptc` hoàn toàn trùng nhau (`38/100 = 38,00%`)**. Riêng cờ `song_ky` ở `thien_luong` và `toan_thu_gian_the` tăng từ **`10/100` (`10,00%`)** lên **`12/100` (`12,00%`)** do va chạm `Hóa Kỵ = Thái Âm` giữa `Ất` và `Canh`.
4. **Hiệu ứng ghép cặp chẵn–lẻ (*parity coupling*):** Khi ghép đồng thời `song_loc` và `nien_giai_dong_chieu` trên **`3.600`** cặp hoa giáp (`60 × 60`) và **`7.200`** năm–Đại Vận thực tế, tỷ lệ cùng bật là **`624/3.600 = 1.248/7.200 = 17,3333%`** — cao hơn **`+4,6667` điểm phần trăm** so với kỳ vọng độc lập ngây thơ (`38,00% × 33,3333% = 12,6667%`).
5. **Tỷ lệ kích hoạt nền ở `dai_van_luu_nien_phu_the.py`:** Cặp `Hồng Loan / Thiên Hỉ` luôn đối xung `180°`, nên `luu_nien_phu_the_markers` chắc chắn bật đúng **`4/12` năm (`33,3333%`)** với mọi cung Mệnh. Ở `cung_phu_the_dai_van` trên lưới vét cạn không lặp **`3.600` lá số phân biệt (`10 can × 12 Mệnh × 30 ngày` = `43.200` cung Đại Vận)**, cảnh báo Hóa Kỵ gốc xuất hiện **`6,6667%` (`2.880/43.200`)** với **`37,50%` (`1.080/2.880` = `3/8`)** phát **hai dòng cảnh báo cùng lúc** (`Thái Dương, Liêm Trinh, Vũ Khúc`); cảnh báo Hóa Kỵ Đại Vận đạt **`6,6389%` (`2.868/43.200`)** ở `mac_dinh` (`6,6481%` ở `thien_luong`).

---

## 1. Đại số Lưu Nguyệt (`luu_nguyet.py`)

Kiểm tra vét cạn giai đoạn `1984–2043` (`60` năm liên tiếp) và `1900–2100` (`201` năm):

| Chỉ số | Kết quả đo thật | Ý nghĩa |
| --- | --- | --- |
| Chu kỳ lặp `(can tháng, chi tháng)` | Đúng **`5` năm (`60` tháng)** (`1984–2043`: `true`) | Không có sự đa dạng mới sau năm thứ 5 |
| Số cặp `(can tháng, chi tháng)` phân biệt | **`60 / 60`** | Mỗi can tháng xuất hiện đúng **`6`** lần |
| `luu_nguyet.year_stem(y)` khớp `luu_tru.year_to_ganzhi(y)[0]` | **`true`** (`1900–2100`) | Cả hai đều neo theo năm dương lịch, chưa tách ranh giới Tết âm lịch |
| Khóa `"phu_tinh"` trong `engine/natal_universe.py` | **`false`** | Bốn sao phụ không bao giờ có mặt trong `star_to_branch` |
| Số tháng bị mất ít nhất 1 cung đích | **`30 / 60` (`50,00%`)** | Gồm `5/10` can: Bính, Mậu, Kỷ, Tân, Nhâm |
| Tổng ô Tứ Hóa tháng mất cung đích | **`36 / 240` (`15,00%`)** | Tất cả đổ về `"(phụ tinh)"`, `branch = null` |

Phân rã mất cung đích theo từng loại Hóa trong chu kỳ `60` tháng:

| Loại Hóa | Ô mất cung đích | Tỷ lệ mất |
| --- | --- | --- |
| `Lộc` | `0 / 60` | **`0,00%`** |
| `Quyền` | `0 / 60` | **`0,00%`** |
| `Khoa` | `24 / 60` | **`40,00%`** |
| `Kỵ` | `12 / 60` | **`20,00%`** |

Chi tiết `5` thiên can kích hoạt điểm mù trên `TU_HOA_TABLE` mặc định (mà `luu_nguyet.py` đang neo cứng): `Bính` (`Khoa: Văn Xương`), `Mậu` (`Khoa: Hữu Bật`), `Kỷ` (`Kỵ: Văn Khúc`), `Tân` (`Khoa: Văn Khúc, Kỵ: Văn Xương`), `Nhâm` (`Khoa: Tả Phù`). Lưu ý thêm giới hạn đã ghi trong mã nguồn (`luu_nguyet.py`): chu kỳ mô hình hóa `12` tháng âm/năm, chưa tách riêng tháng nhuận (`13` tháng). Nếu sau này nối `tu_hoa_phai`, số tháng/ô bị mất sẽ còn `24/60` (`40,00%`, `30/240` ô = `12,50%`) ở `toan_thu_ban_dich` / `toan_thu_gian_the` và `18/60` (`30,00%`, `24/240` ô = `10,00%`) ở `trung_chau`; riêng `Kỵ` luôn mất `12/60` (`20,00%`) trên cả `5/5` phái.

---

## 2. Ba đẳng thức `Z₁₂` và tính dư thừa cờ trùng điệp (`luu_tru.py`)

### 2.1. Liên hệ đóng giữa Lộc Tồn, Lưu Xương, Lưu Khúc và Niên Giải

Theo quy ước `Tý = 0, Sửu = 1, ..., Hợi = 11`:

- Cả `Lộc Tồn`, `Lưu Văn Xương` và `Lưu Văn Khúc` đều chỉ phân bố trên `8` chi và **tránh hoàn toàn Tứ Mộ** (`Sửu, Thìn, Mùi, Tuất`).
- Trên `10/10` thiên can:
  - $\text{Lưu Văn Xương}(c) \equiv \text{Lộc Tồn}(c) + 3 \pmod{12}$ (phép quay vuông góc $+90^\circ$).
  - $\text{Lưu Văn Khúc}(c) \equiv 11 - \text{Lộc Tồn}(c) \pmod{12}$, kéo theo $(\text{Xương} + \text{Khúc}) \equiv 2 \pmod{12}$ (phép phản chiếu trục Sửu–Mùi).
- Vì cả phép tịnh tiến ($+3$) lẫn phép phản chiếu ($x \mapsto a - x$) trên $\mathbb{Z}_{12}$ đều bảo toàn tập hiệu *Tam Phương Tứ Chính* $S = \{0, 4, 6, 8\}$ (do $S$ đối xứng qua phép đổi dấu $-S \equiv S \pmod{12}$):
  - Nhánh `or` trong `xuong_khuc_hoi` (`chiếu(Xương) or chiếu(Khúc)`) bất đồng **`0/100`** cặp can — hoàn toàn dư thừa.
  - `xuong_khuc_hoi` bất đồng với `loc_ton_tptc` **`0/100`** cặp can — cả hai cùng trả **`38/100` (`38,00%`)** (`26` cặp cùng lớp đồng dư mod `3` + `12` cặp khác lớp).
  - `Niên Giải(chi) = (10 - chi) mod 12` bất đồng với quan hệ `TPTC` trên chính địa chi thô **`0/144`** cặp chi (`48/144 = 33,3333%`).

Vì sao `loc_ton_tptc` đạt **`38,00%`** thay vì `33,33%` (`1/3`)? Vì `10` thiên can dồn trọng số `2` vào `Tỵ` (`Bính, Mậu`) và `Ngọ` (`Đinh, Kỷ`) trong khi `6` chi còn lại (`Dần, Mão, Thân, Dậu, Hợi, Tý`) mỗi chi có trọng số `1`, tạo đúng `5` can ở lớp `mod 3 = 2` và `5` can ở lớp `mod 3 = 0`.

### 2.2. So sánh `5` phái Tứ Hóa

| Phái (`tu_hoa_phai.PHAI`) | Số sao `Hóa Lộc` phân biệt | Số sao `Hóa Kỵ` phân biệt | Va chạm `Hóa Kỵ` | Cặp `song_ky` / `100` | Số cặp `song_loc` ngoài `Lộc Tồn TPTC` | `bool(song_loc) == bool(xuong_khuc_hoi)` |
| --- | --- | --- | --- | --- | --- | --- |
| `mac_dinh` | `10` | `10` | Không | `10` (`10,00%`) | **`0`** | **`true`** |
| `trung_chau` | `10` | `10` | Không | `10` (`10,00%`) | **`0`** | **`true`** |
| `toan_thu_ban_dich` | `10` | `10` | Không | `10` (`10,00%`) | **`0`** | **`true`** |
| `thien_luong` | `10` | **`9`** | `Thái Âm`: `Ất, Canh` | **`12` (`12,00%`)** | **`0`** | **`true`** |
| `toan_thu_gian_the` | `10` | **`9`** | `Thái Âm`: `Ất, Canh` | **`12` (`12,00%`)** | **`0`** | **`true`** |

Khi `Lộc` là song ánh trên `10` sao, điều kiện `Hóa Lộc trùng sao` chỉ xảy ra khi `can ĐV == can LN`, mà khi đó `Lộc Tồn ĐV == Lộc Tồn LN` (lệch `0 ∈ S`) đã luôn đúng sẵn. Do đó trong `luu_tru.py`, về mặt cờ boolean, `song_loc` không mang thêm thông tin nào ngoài `xuong_khuc_hoi` (và thực chất là hàm xác định của riêng `loc_ton_tptc`).

### 2.3. Định lý ghép cặp chẵn–lẻ (*parity coupling*)

Vì `Ngũ Hổ Độn` luôn khởi `can Dần` ở nhóm can dương chẵn (`Bính, Mậu, Canh, Nhâm, Giáp`), nên trên mọi `(can năm, chi ĐV)` ta có **`can ĐV ≡ chi ĐV (mod 2)`** (`true` cho `120/120` tổ hợp). Tương tự, năm lưu niên trong chu kỳ `60` hoa giáp luôn thỏa `can LN ≡ chi LN (mod 2)`. Kết hợp với việc mọi phần tử của $S = \{0, 4, 6, 8\}$ đều **chẵn**, ma trận **`60 × 60 = 3.600`** cặp hoa giáp tách đôi sắc nét:

| Nhóm cặp `(ĐV, LN)` | Số cặp | `Lộc Tồn TPTC` | `Niên Giải TPTC` | Đồng thời cả hai |
| --- | --- | --- | --- | --- |
| **Cùng tính chẵn–lẻ** | `1.800` | `936` (`52,00%`) | `1.200` (`66,67%`) | **`624` (`34,67%`)** |
| **Khác tính chẵn–lẻ** | `1.800` | `432` (`24,00%`) | **`0` (`0,00%`)** | **`0` (`0,00%`)** |
| **Toàn bộ** | `3.600` | `1.368` (`38,00%`) | `1.200` (`33,33%`) | **`624` (`17,3333%`)** |

Đối chiếu trực tiếp trên **`7.200`** năm–Đại Vận thực tế sinh từ `cast_la_so` (đủ `60` hoa giáp × `12` Đại Vận × `10` năm):
- `song_loc` = `2.736 / 7.200` (**`38,0000%`**)
- `xuong_khuc_hoi` = `2.736 / 7.200` (**`38,0000%`**)
- `nien_giai_dong_chieu` = `2.400 / 7.200` (**`33,3333%`**)
- `song_ky` = `720 / 7.200` (**`10,0000%`**) trên `mac_dinh` / `trung_chau` / `toan_thu_ban_dich` (tăng lên **`864 / 7.200 = 12,0000%`** ở `thien_luong` / `toan_thu_gian_the` do va chạm `Hóa Kỵ = Thái Âm` giữa `Ất` và `Canh`).
- `loc_and_nien_giai` = **`1.248 / 7.200` (`17,3333%`)** — chênh **`+4,6667` điểm phần trăm** (`1,37×`) so với phép nhân độc lập ngây thơ (`12,6667%`).

Đây là bài học phương pháp luận quan trọng: người đọc lá số dễ nhầm việc "vừa gặp Song Lộc vừa gặp Niên Giải đồng chiếu" là trùng hợp hiếm `1/8` (`12,67%`), trong khi thực tế do cấu trúc chẵn–lẻ của Lục Thập Hoa Giáp, nó xảy ra gần **`1/6` năm (`17,33%`)** — và **chỉ xảy ra trong các năm cùng chẵn–lẻ với cung Đại Vận**.

---

## 3. Kiểm toán `dai_van_luu_nien_phu_the.py`

### 3.1. Dấu mốc `Hồng Loan` / `Thiên Hỉ`

- Với cả `12/12` địa chi năm, `(Hồng Loan − Thiên Hỉ) mod 12 == 6` (luôn đối xung `180°`).
- Vì thế với mọi vị trí cung Mệnh (`12/12`), trong chu kỳ `12` năm bất kỳ luôn có đúng **`4 / 12` năm (`33,3333%`)** mà `Hồng Loan` hoặc `Thiên Hỉ` rơi vào `Mệnh` hoặc `Phu Thê` (đã xác nhận sống trên `luu_nien_phu_the_markers(2024..2035)` trả đúng `4` mốc).

### 3.2. Cảnh báo kép tại `cung_phu_the_dai_van`

Do `cung_phu_the_dai_van` **bất biến** theo giới tính (`nam/nữ`) và theo địa chi năm sinh cùng tính chẵn–lẻ (`dai_van_phu_the_invariance_checked: true`), kiểm chứng thực sự vét cạn không lặp là lưới **`3.600` lá số phân biệt (`10 can × 12 Mệnh × 30 ngày` = `43.200` cung Đại Vận, `4.320` ĐV/sao)** — đối chiếu thêm lát cắt `d=15` (`120` lá phân biệt lặp `12×` thành `17.280` ĐV):

| Chỉ số | Toàn lưới `mac_dinh` (`43.200` ĐV) | Toàn lưới `thien_luong` (`43.200` ĐV) | Lát cắt `d=15` (`17.280` ĐV) |
| --- | --- | --- | --- |
| Cung Đại Vận có ≥ 1 cảnh báo | `5.350` (**`12,3843%`**) | `5.294` (**`12,2546%`**) | `2.136` (**`12,3611%`**) |
| Cảnh báo Hóa Kỵ gốc (`warn_natal_hoa_ky`) | `2.880` (**`6,6667%`**) | `2.880` (**`6,6667%`**) | `1.152` (**`6,6667%`**) |
| Trong đó **phát kép 2 dòng cho 1 sao** | **`1.080`** (`37,50%` = `3/8`) | **`1.080`** (`37,50%` = `3/8`) | **`432`** (`37,50%` = `3/8`) |
| Cảnh báo Hóa Kỵ Đại Vận (`warn_dv_hoa_ky`) | `2.868` (**`6,6389%`**) | `2.872` (**`6,6481%`**) | `1.104` (**`6,3889%`**) |
| Trùng cả Hóa Kỵ gốc lẫn ĐV | `398` | `458` | — |

Giải thích con số **`6,6667%`** và **`37,50%`**: Có `8/10` can năm cho Hóa Kỵ rơi vào chính tinh (`Kỷ = Văn Khúc`, `Tân = Văn Xương` bị bỏ qua vì chỉ đối chiếu `chinh_tinh`), nên tỷ lệ chính xác là $\frac{8}{10} \times \frac{1}{12} = \frac{1}{15} = 6,6667\%$. Đúng `3/8` sao trong nhóm đó (`Thái Dương, Liêm Trinh, Vũ Khúc`, mỗi sao `144` lần trên lát cắt `d=15`) kích hoạt thêm một dòng cảnh báo thứ hai trong `dai_van_luu_nien_phu_the.py`.

Riêng `warn_dv_hoa_ky` trên toàn lưới `mac_dinh` đạt **`6,6389%`** (chênh rất nhẹ `-0,0278` điểm % so với `6,6667%`, dao động theo từng cặp cung Mệnh lục hợp từ **`6,4444%`** ở `Tý/Sửu` lên **`6,9444%`** ở `Ngọ/Mùi`; `Dần/Mão/Tuất/Hợi = 6,5000%`, `Thìn/Tỵ = 6,7778%`, `Thân/Dậu = 6,6667%`) do `can ĐV` phụ thuộc `chi ĐV` qua *Ngũ Hổ Độn*. Phân rã theo từng sao trên `4.320` ĐV/sao (`mac_dinh`): `Thái Dương` **`372` (`8,6111%`)**, `Vũ Khúc` **`364` (`8,4259%`)**, `Tham Lang` & `Thiên Cơ` **`360` (`8,3333%`)**, `Liêm Trinh` & `Thiên Đồng` **`356` (`8,2407%`)**, `Cự Môn` **`352` (`8,1481%`)**, `Thái Âm` **`348` (`8,0556%`)**, còn `Văn Xương` / `Văn Khúc` là **`0` (`0,0000%`)**. Ở `thien_luong` (tương tự `toan_thu_gian_the`), va chạm `Hóa Kỵ = Thái Âm` giữa `Ất` và `Canh` làm số cung trùng cả gốc lẫn ĐV tăng **`398 → 458`**, nên tổng cung có ≥ 1 cảnh báo giảm nhẹ **`5.350 → 5.294` (`12,2546%`)**.

---

## 4. Hàm ý tôn trọng cổ nhân và kỹ thuật hệ thống

- **Kinh nghiệm cổ nhân và xác suất nền:** Các quy tắc lưu trú (`Song Lộc`, `Xương–Khúc hội`, `Niên Giải đồng chiếu`, `Hồng Loan/Thiên Hỉ` lưu niên) là những cách tổ chức chu kỳ thời gian giàu tính đối xứng của cổ nhân; khi trình bày cho người đọc nên gắn kèm **tỷ lệ nền** (`38%`, `33%`, `17,33%`) để tránh tạo ấn tượng hiếm giả.
- **Ba cơ hội cải tiến kỹ thuật rõ ràng (chưa tự đổi hợp đồng API ở PR nghiên cứu này):**
  1. Nếu muốn `luu_nguyet.py` hết mất `40%` `Khoa` và `20%` `Kỵ` tháng, cần đưa `4` phụ tinh (`Văn Xương, Văn Khúc, Tả Phù, Hữu Bật`) vào bản đồ sao cung của `luu_nguyet_rhythm`.
  2. Trong giao diện đọc trùng điệp `luu_tru.py`, nên giải thích rõ `xuong_khuc_hoi` và `song_loc` **tương đương logic ở mức cờ boolean** trên `100/100` cặp can (dù vị trí sao khác nhau và danh sách thô `trung_diep["song_loc"]` có thêm phần tử `Hóa Lộc trùng sao` trên `10/100` cặp `can ĐV == can LN`; vẫn giữ nguyên trường API cũ để tránh phá tương thích ngược).
  3. Tại `dai_van_luu_nien_phu_the.py`, cân nhắc gộp hai dòng cảnh báo cùng sao cho `Vũ Khúc / Thái Dương / Liêm Trinh` thành một dòng rõ ràng hơn nếu triển khai đợt chỉnh lý nội dung tiếp theo.

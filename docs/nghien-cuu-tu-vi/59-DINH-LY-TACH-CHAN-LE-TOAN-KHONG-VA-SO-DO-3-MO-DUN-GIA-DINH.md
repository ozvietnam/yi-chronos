# Chuyên khảo 59 — Định lý tách chẵn–lẻ **Toàn Không** (`dang_son_truc.py`) và số đo nền `3` mô-đun gia đình (`phu_the_signals`, `tu_tuc_reader`, `gia_dao`)

> **Phạm vi kiểm chứng vét cạn (không lấy mẫu):**
> - `engine/tu_vi/dang_son_truc.py` — `144` cặp `(tháng âm, giờ sinh)` và `1.728` tổ hợp `(tháng, giờ, cung đích)` (tương đương chính xác toàn bộ **`518.400`** lá số vì `8` sao này không phụ thuộc can/chi năm, ngày sinh hay giới tính).
> - `engine/tu_vi/phu_the_signals.py` — **`17.280`** lá số thật (`m=1..12, d=15, 60 hoa giáp × 12 giờ × 2 giới`).
> - `engine/tu_vi/tu_tuc_reader.py` — **`17.280`** lá số thật.
> - `engine/tu_vi/gia_dao.py` (`nam_sinh_con`) — `144` cặp `(tháng, giờ)` trên chu kỳ `12` năm và cửa sổ `10` năm.
>
> **Dữ liệu tái lập:** `docs/nghien-cuu-tu-vi/so-lieu-dot-134.json` (`scripts/tu_vi_lab/kiem_chung_dot_134.py`).
> **Khóa hồi quy:** `tests/tu_vi_lab/test_kiem_chung_dot_134.py`.

---

## Tóm tắt phát hiện cốt lõi

1. **Định lý tách chẵn–lẻ *Toàn Không* trên nhóm vòng `Z₁₂` (`144/144` & `1.728/1.728` = `100%` không gian `518.400` lá số):**
   - Trong hệ **theo tháng sinh (`m`)**: `Tả Phù = (3 + m) mod 12`, `Hữu Bật = (11 − m) mod 12` (cùng tính chẵn/lẻ `(m + 1) mod 2`), còn `Thiên Hình = (8 + m) mod 12`, `Thiên Riêu = m mod 12` (cùng tính chẵn/lẻ `m mod 2`).
   - Trong hệ **theo giờ sinh (`h ∈ 0..11`)**: `Văn Xương = (10 − h) mod 12`, `Văn Khúc = (4 + h) mod 12` (cùng tính chẵn/lẻ `h mod 2`), còn `Địa Không = (11 − h) mod 12`, `Địa Kiếp = (11 + h) mod 12` (cùng tính chẵn/lẻ `(h + 1) mod 2`).
   - Vì mọi *Tam Phương Tứ Chính* (`TPTC(t) = {t, t+4, t+6, t+8}`) đều **bảo toàn tính chẵn/lẻ** (`4, 6, 8` đều chẵn!), ta suy ra `3` hệ quả tuyệt đối (`0` ngoại lệ):
     - Cặp tháng `{Tả, Hữu}` và `{Hình, Riêu}` **loại trừ nhau `100%`** (`both_month = 0 / 1.728`).
     - Cặp giờ `{Xương, Khúc}` và `{Không, Kiếp}` **loại trừ nhau `100%`** (`both_hour = 0 / 1.728`).
     - Tổng số sao trên trục *Đằng Sơn* **luôn thỏa `tro + hoai ≤ 4`** (`0` trường hợp `5..8` sao); khi `tro ≥ 3` thì `hoai = 0` (`236/236`) và khi `hoai ≥ 3` thì `tro = 0` (`256/256`).
   - Hệ quả thực chứng: ý niệm *"phản đề phương-vị bắt buộc"* của *Đằng Sơn* (Q1, Ch.24–25) **chính là một định lý chẵn–lẻ rời rạc thật trên `Z₁₂`**, không phải ngẫu nhiên cảm tính. *(Chỉ khác cách đặt tên gọi "lương cực/cực dương/cực âm".)*
2. **Ba phát hiện thực chứng trên `3` mô-đun gia đình:**
   - **`phu_the_signals.py`:** `1.882 / 1.882` (**`100,00%`**) lượt bật `dao_hoa_field` (`10,8912%` tổng số lá) **rò thẳng mã `snake_case`** (`thien_rieu, dai_hao_nien, hong_loan, hoa_cai`) vào văn xuôi trả người đọc; `duyen_xa` đạt đúng **`17/72 = 23,6111%`** (`Thân cư Thiên Di = 1/6`, `Thiên Mã tại Phu Thê = 1/12`, giao nhau đúng `1/72` = độc lập hoàn toàn!).
   - **`tu_tuc_reader.py`:** **Thiên lệch giới tính `1,4423×` nghiêng về con trai** (`3.600` lá `hơi thiên con trai` = `20,83%` vs `2.496` lá `hơi thiên con gái` = `14,44%`), bắt nguồn trực tiếp từ việc tập `NAM_DAU` có **`7` sao** còn `BAC_DAU` chỉ có **`6` sao** (chênh cấu trúc `7 > 6`, không phản ánh xác suất sinh học `≈ 1:1`).
   - **`gia_dao.py` (`nam_sinh_con`):** Trong chu kỳ `12` năm, mọi lá số (`144/144`) đều trúng **đúng `4 / 12` năm (`33,33%`)**; trong cửa sổ `10` năm, trúng **`3` năm (`96/144 = 66,67%`)** hoặc **`4` năm (`48/144 = 33,33%`)**, do *Tử Tức* luôn cách *Mệnh* đúng `3` cung nên hai cặp đối xung `{Mệnh, Thiên Di}` và `{Tử Tức, Điền Trạch}` rời nhau hoàn toàn.

---

## 1. Định lý tách chẵn–lẻ **Toàn Không** (`dang_son_truc.py`)

### 1.1. Tám công thức đóng `mod 12` (`144/144` cặp tháng × giờ)

| Hệ phụ thuộc | Sao (nhóm) | Công thức đóng (`Z₁₂`, `0 = Tý`) | Tính chẵn/lẻ (`mod 2`) | Số cặp khớp |
| --- | --- | --- | --- | ---: |
| Tháng âm `m ∈ 1..12` | `Tả Phù` (*trợ*) | `(3 + m) mod 12` | `(m + 1) mod 2` | `144 / 144` |
| Tháng âm `m` | `Hữu Bật` (*trợ*) | `(11 − m) mod 12` | `(m + 1) mod 2` | `144 / 144` |
| Tháng âm `m` | `Thiên Hình` (*hoại*) | `(8 + m) mod 12` | **`m mod 2`** | `144 / 144` |
| Tháng âm `m` | `Thiên Riêu` (*hoại*) | `m mod 12` | **`m mod 2`** | `144 / 144` |
| Giờ sinh `h ∈ 0..11` | `Văn Xương` (*trợ*) | `(10 − h) mod 12` | `h mod 2` | `144 / 144` |
| Giờ sinh `h` | `Văn Khúc` (*trợ*) | `(4 + h) mod 12` | `h mod 2` | `144 / 144` |
| Giờ sinh `h` | `Địa Không` (*hoại*) | `(11 − h) mod 12` | **`(h + 1) mod 2`** | `144 / 144` |
| Giờ sinh `h` | `Địa Kiếp` (*hoại*) | `(11 + h) mod 12` | **`(h + 1) mod 2`** | `144 / 144` |

Ba quan hệ dịch chuyển cứng bổ sung (`144/144`):
- `Thiên Hình − Thiên Riêu ≡ 8 (mod 12)` (luôn tạo *Tam Hợp* `120°` với nhau).
- `Địa Không − Văn Xương ≡ 1 (mod 12)` và `Địa Kiếp − Văn Khúc ≡ 7 (mod 12)`.

### 1.2. Ma trận đếm `(tro, hoai)` trên `1.728` tổ hợp `(m, h, cung đích)`

| `tro` \ `hoai` | `0` | `1` | `2` | `3` | `4` | Tổng hàng (`tro`) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **`0`** | `38` | `76` | `170` | `160` | `96` | `540` |
| **`1`** | `60` | `168` | `172` | **`0`** | **`0`** | `400` |
| **`2`** | `226` | `140` | `186` | **`0`** | **`0`** | `552` |
| **`3`** | `144` | **`0`** | **`0`** | **`0`** | **`0`** | `144` |
| **`4`** | `92` | **`0`** | **`0`** | **`0`** | **`0`** | `92` |
| **Tổng cột (`hoai`)** | `560` | `384` | `528` | `160` | `96` | **`1.728`** |

- **`tro == hoai`**: `392 / 1.728` (`22,69%`).
- **Phân bố `4` trạng thái trục (`build_dang_son_truc`):**
  - `lưỡng cực giao`: **`666 / 1.728` (`38,54%`)**
  - `thiên dương`: **`522 / 1.728` (`30,21%`)**
  - `thiên âm`: **`502 / 1.728` (`29,05%`)**
  - `tĩnh` (vắng cả `8` sao): **`38 / 1.728` (`2,20%`)** — hiếm nhất!

*(Ghi chú biên tập: `dang_son_truc.py:139` vẫn trả khóa `"paradigm"` cho giao diện nếu gọi trực tiếp — cần lưu ý tách biệt tên trường nội bộ khỏi văn bản hiển thị.)*

---

## 2. Số đo nền `3` mô-đun gia đình (`17.280` lá số thật, `d = 15`)

### 2.1. `phu_the_signals.py` (`read_phu_the_signals`)

| Chỉ số | Số lá | Tỷ lệ | Nhận xét thực chứng |
| --- | ---: | ---: | --- |
| `dao_hoa_field` (tổng) | `1.882` | `10,8912%` | Gồm `mạnh: 1.122`, `vừa: 760` |
| Rò mã `snake_case` trong `dao_hoa_field.mo_ta` | **`1.882`** | **`100,00%`** của lượt bật | Nối thẳng `sorted(dh_phu)` (`thien_rieu`, `dai_hao_nien`, `hong_loan`, `hoa_cai`) |
| `doc_than_risk` (`0` / `1` / `2` / `3` yếu tố) | `7.458 / 7.522 / 2.230 / 70` | `43,16% / 43,53% / 12,91% / 0,41%` | `56,84%` lá số có ít nhất `1` yếu tố |
| `duyen_xa` (tổng) | **`4.080`** | **`23,6111%` (`= 17/72`)** | `Thân cư Thiên Di` (`2.640`) + `Thiên Mã Phu Thê` (`1.200`) + cả hai (`240 = 1/72`, **độc lập chính xác**) |

### 2.2. `tu_tuc_reader.py` (`read_tu_tuc`)

| Trục | Kết quả (`n = 17.280`) | Phân tích gốc rễ |
| --- | --- | --- |
| `gioi_tinh_con` | `cân bằng: 11.184 (64,72%)` · `hơi thiên con trai: 3.600 (20,83%)` · `hơi thiên con gái: 2.496 (14,44%)` | **Lệch `1,4423×` nghiêng trai** do `NAM_DAU = 7` sao > `BAC_DAU = 6` sao |
| `so_con` | `nhỉnh hơn: 3.218 (18,62%)` · `trung bình: 9.732 (56,33%)` · `thiên ít: 4.330 (25,06%)` | Nên trình bày kèm tỷ lệ nền, tránh đọc thành số con tất định |
| `phuc_con` (`Thiên Đồng`) | `1.440` (`8,3333% = 1/12`) | Chính xác phân bố đều `1/12` cung |

### 2.3. `gia_dao.py` (`nam_sinh_con`)

- **Chu kỳ `12` năm:** **`144 / 144`** cặp `(tháng, giờ)` trúng **đúng `4 / 12` năm (`33,33%`)**.
- **Cửa sổ `10` năm:** `96 / 144` (`66,67%`) trúng `3` năm; `48 / 144` (`33,33%`) trúng `4` năm.
- **Lý do đại số:** *Tử Tức* luôn lệch *Mệnh* `3` cung (`mod 12`), nên `{Mệnh, Mệnh+6}` và `{Tử Tức, Tử Tức+6}` rời nhau hoàn toàn — mỗi năm chỉ có thể trúng tối đa một trong hai cung, và tổng số năm kích hoạt luôn cố định `4/12` (không mang thông tin chọn lọc hiếm như người đọc dễ tưởng).

---

## 3. Khuyến nghị sửa mã tiếp theo (tách PR riêng)

1. **Sửa lỗi hiển thị `snake_case` ở `engine/tu_vi/phu_the_signals.py`:** thêm từ điển nhãn tiếng Việt cho `DAO_HONG_PHU` để `1.882/1.882 → 0` rò mã kỹ thuật trong văn xuôi trả người đọc.
2. **Ghi chú minh bạch tỷ lệ nền** khi hiển thị `tu_tuc_reader` (`7` Nam Đẩu vs `6` Bắc Đẩu tạo thiên lệch cấu trúc `1,44×`) và `nam_sinh_con` (xác suất nền `4/12 = 33,33%` mọi lá số).
3. **Không sửa mã vận hành `engine/` hay `data/`** trong chuyên khảo này.

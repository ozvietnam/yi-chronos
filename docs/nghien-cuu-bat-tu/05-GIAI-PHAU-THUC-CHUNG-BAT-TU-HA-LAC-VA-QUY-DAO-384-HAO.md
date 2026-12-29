# BÁO CÁO ĐỢT 5 — GIẢI PHẪU THỰC CHỨNG `BÁT TỰ HÀ LẠC` & QUỸ ĐẠO `384` HÀO (`TN14–TN15`)

> **Viện nghiên cứu:** `🔥 Viện Bát Tự Thực Chứng · yi-bat-tu`  
> **Kịch bản tái lập:** [kiem_chung_bat_tu_dot_5.py](file:///Users/ozvietnamdesktop/Desktop/yi-bat-tu/scripts/bat_tu_lab/kiem_chung_bat_tu_dot_5.py) (`SEED = 20270101`, `MC_PERMS = 20_000`, `α_global = 0.01`)  
> **Dữ liệu nguồn:** [so-lieu-dot-5.json](file:///Users/ozvietnamdesktop/Desktop/yi-bat-tu/docs/nghien-cuu-bat-tu/so-lieu-dot-5.json)  
> **Khung đạo đức:** Chỉ đối chiếu `100` danh nhân đã mất (`<= 2015`) cùng `3` danh sĩ Việt Nam đã mất trong `danh_si_ha_lac.json` (`tan_da` 1939, `nguyen_hien_le` 1984, `to_hoai` 2014). Tuyệt đối không đưa dữ liệu người đang sống.

---

## Tóm tắt điều hành (đọc <= 30 giây)

| Thí nghiệm | Phát hiện cốt lõi | Con số thực chứng | Kết luận |
| :--- | :--- | :--- | :--- |
| **`TN14`** (Không gian `20.000` lá Hà Lạc) | **Định lý bất khả thi chẵn-lẻ:** quái Địa không bao giờ bằng `5`, `7` (`Đoài`), `9` (`Ly`)! | Đúng **`4/64` quẻ mất vĩnh viễn** (`Cách`, `Khuê`, `Ly`, `Đoài`); **`24/384` trạng thái trống**; `Khôn` (`994`, `4.97%`) gấp **`14.62×`** `Phệ Hạp` (`68`, `0.34%`); `Gini = 0.3582`; `Entropy = 5.6726 / 6.000 bits` | **PHÂN PHỐI MÉO CỰC NẶNG** — bản chất số học chẵn-lẻ Hà Đồ cấm tuyệt đối 4 quẻ Tiên Thiên! |
| **`TN14`** (Kiểm toán `menh_hop_cach.py`) | **5 khiếm khuyết mã nguồn** làm hạng `Khanh Tướng (8–10)` bất khả đạt! | `TC7 = 0.00%` (`"Thiếu nạp âm"`) · `TC9 = 0.00%` (`TODO`) · `TC3 = 2.65%` (`12/384` hào) · `TC10` sai docstring · `HAO_DANG_VI` có `17/21` mục · `Khanh Tướng = 0.00%` (`max = 6/10`) · `Không hợp cách = 66.37%` | **BÁO ĐỘNG ĐỎ MÃ NGUỒN**: cả 3 danh sĩ Tản Đà (`2`), Nguyễn Hiến Lê (`2`), Tô Hoài (`1`) đều bị chấm `"Không hợp cách"`! |
| **`TN14`** (Biên Đông Chí / Hạ Chí) | `sau_dong_chi` lật chiều `Hào Nguyên Đường` ở `Bảng 13b/13c` | **`50.00%`** trên quẻ Thuần Càn / Thuần Khôn (`4.97%` dân số); khi giao tiết rơi giữa canh giờ (`9/12` sự kiện `2020–2025`), **4 trụ Bát Tự giữ nguyên 100%** nhưng Hà Lạc vẫn có thể lật toàn bộ quỹ đạo | **ĐIỂM GÃY ẨN** riêng của Hà Lạc khác hẳn Bát Tự |
| **`TN15`** (Kiểm bác bỏ trên `N = 100` danh nhân `<= 2015`) | Kiểm đồng loạt `HL1..HL5` (`Bonferroni M = 5`, `α = 0.002`) | `HL1` MHC vs nền: `1.98` vs `2.036` (`p = 0.63782`) · `HL2` `van_nam`: `+0.10` (`p = 0.30158`) · `HL3` chéo `100×100`: `p = 0.06880` · `HL4` lĩnh vực: `AUROC = 0.5530` (`p = 0.36348`) · **`HL5` Ridge LOOCV: `AUROC = 0.4960` (`p = 0.45718`)** | **CHƯA BÁC BỎ `H0` Ở CẢ `5/5` PHÉP THỬ** — quỹ đạo và điểm số Hà Lạc không vượt ngẫu nhiên |

---

## 1. `TN14` — Định lý bất khả thi chẵn-lẻ & méo tổ hợp trên `20.000` lá thật (`1900–2049`)

Quét `20.000` lá lịch thật (`10.000` Nam + `10.000` Nữ):
- **Trị số thô:** `tien_raw` (tổng lẻ) trong `[4, 62]`, TB `28.079` (`σ = 8.158`); `dia_raw` (tổng chẵn) trong `[10, 68]`, TB `37.848` (`σ = 8.160`).
- **Rút gọn mã số (`tien_reduced` ngưỡng `25`, `dia_reduced` ngưỡng `30`):**
  - `tien_reduced` phủ đủ `1..9`, kích hoạt mã số `5` (Luật Tam nguyên) ở **`12.50%`** lá số.
  - **`dia_reduced` = `0.0%` tại `5`, `0.0%` tại `7`, `0.0%` tại `9`!** Vì `dia_raw` luôn chẵn và `DIA_THRESHOLD = 30` cũng chẵn nên hiệu luôn chẵn; quy tắc *"bỏ số 0 ở bội 10"* chỉ sinh `{1, 2, 3, 4, 6}` (ngoài `{2, 4, 6, 8}` trực tiếp), **tuyệt đối không bao giờ ra `5`, `7` (`Đoài`) hay `9` (`Ly`)**.
- **Hệ quả tất yếu — Định lý `4` quẻ mất vĩnh viễn:** Vì quái Địa không thể là `Đoài` hoặc `Ly`, đúng **`4` quẻ Tiên Thiên** tạo bởi `(Đoài/Ly × Đoài/Ly)` là **`Cách`, `Khuê`, `Ly`, `Đoài`** có xác suất **`0.00%` tuyệt đối** trong không gian Hà Lạc!
- **Phân phối `64` quẻ Tiên Thiên:** chỉ quan sát **`60/64`** quẻ; `Entropy = 5.6726 / 6.0000 bits` (hiệu suất `94.54%`); `Gini = 0.3582`; tỷ lệ **`max / min = 14.62×`** (`Khôn`: `994` = `4.970%`, `Bác`: `825` = `4.125%`, `Quán`: `759` = `3.795%`, `Thăng`: `682` = `3.410%`, `Bĩ`: `638` = `3.190%` vs `Phệ Hạp`: `68` = `0.340%`, `Tùy`/`Quy Muội`: `73` = `0.365%`, `Phong`: `74` = `0.370%`, `Khốn`: `92` = `0.460%`).
- **Không gian `384` trạng thái `(Tiên Thiên, Nguyên Đường)`:** quan sát **`360/384`** (`24` trạng thái trống hoàn toàn), `Entropy = 8.1779 / 8.5850 bits` (`Gini = 0.4064`).

### 1.1 Kiểm toán `Hóa Công / Nguyên Khí` (tự đối chiếu số khai báo trong mã nguồn)

| Chỉ dấu | Đo thực nghiệm (`20.000` lá) | Khai báo trong `hoa_cong.py` | Chênh lệch |
| :--- | ---: | ---: | ---: |
| `hoa_cong` | `62.19%` | `63.00%` | `-0.81%` |
| `thien_nguyen_khi` | `60.01%` | `59.00%` | `+1.01%` |
| `dia_nguyen_khi` | `61.53%` | `63.00%` | `-1.47%` |
| `ca_hai` (Phú Quý song toàn) | **`38.82%`** | `40.00%` | `-1.18%` |
| `khong_co_gi` | `7.90%` | `8.00%` | `-0.10%` |

*(Nhận xét: số khai báo trong `hoa_cong.py` khá sát thực tế, nhưng **`ca_hai = 38.82%`** là nhãn đại trà rất dễ tạo ảo giác `Barnum` nếu không ghim tỷ lệ nền rõ ràng!)*

### 1.2 Kiểm toán `10` tiêu chuẩn `menh_hop_cach.py` & `5` khiếm khuyết mã nguồn

| Tiêu chuẩn | Tỷ lệ `+1` | Tỷ lệ `-1` | Ghi chú kiểm toán mã nguồn |
| :--- | ---: | ---: | :--- |
| `tc1_ten_que` | `23.59%` | `0.00%` | `GOOD_NAME_HEXAGRAMS` ghi trùng `"Hàm"`, `"Phong"` (thực chất `16` quẻ tốt, `12` quẻ xấu) |
| `tc2_vi_tri_nd` | `33.56%` | `0.00%` | Bình thường |
| `tc3_loi_hao_nd` | **`2.65%`** | `0.00%` | Seed `loi_hao` mới phủ **`12/384` hào** (`Càn`, `Khôn`; thiếu **`372` hào**!) |
| `tc4_nguyet_lenh` | `1.97%` | `0.00%` | Rất hiếm |
| `tc5_yem_tro` | `53.08%` | `0.00%` | Hơn nửa dân số đạt |
| `tc6_so_am_duong` | `22.38%` | `0.00%` | Bình thường |
| **`tc7_hanh_menh`** | **`0.00%`** | `0.00%` | **LỖI THẦM LẶNG:** `extract_tu_tru()` không trả `nap_am`/`element` nên `cast.py` luôn truyền `None` → `"Thiếu nạp âm"`! Khi đối chứng phòng lab truyền đủ `NAP_AM_MAP`, tỷ lệ đạt bật lên **`42.69%`**! |
| `tc8_dang_vi` | `50.79%` | `0.00%` | `HAO_DANG_VI` chỉ có **`17` mục** dù chú thích ghi `21` (`HAO_KHONG_DANG_VI` đủ `14`) |
| **`tc9_can_nam`** | **`0.00%`** | `0.00%` | **CHƯA CÀI ĐẶT:** gán cứng `0` (`"TODO: cross-ref TNK từ hoa_cong"`) |
| `tc10_quan_chung` | `19.93%` | `3.97%` | **SAI DOCSTRING:** ghi chỉ `+1` khi NĐ trùng hào chủ, thực tế code trả `1` cho cả `Phục hào 1` lẫn `Phục hào 2`! |

- **Hệ quả phân hạng (hiện hành vs đối chứng sửa `TC7`):**
  - Hiện hành: `score ∈ [-1, 6]`, TB `2.0395` (`σ = 1.1756`); **`Khanh Tướng = 0.00%`**, `Phú Quý = 1.77%`, `Trung bình = 31.85%`, **`Không hợp cách = 66.37%`**.
  - Khi sửa riêng `TC7` (lab control): **`Khanh Tướng = 0.00%`**, `Phú Quý = 6.22%`, `Trung bình = 41.42%`, `Không hợp cách = 52.35%`.
- **Biên Đông Chí / Hạ Chí (`2020–2025`, `12` sự kiện):** Có **`9/12`** sự kiện giờ giao tiết nằm gọn trong 1 canh giờ nên `4` trụ Bát Tự giữ nguyên `100%` (riêng `3` kỳ Đông Chí `2020–2022` rơi sát ranh giờ lẻ `HH:00` làm đổi cả trụ Giờ); riêng với quẻ `Thuần Càn`/`Thuần Khôn` (`4.97%` dân số), `Bảng 13b/13c` lật `Hào Nguyên Đường` ở **`50.00%`** trường hợp dù Tứ Trụ không đổi.
- **Mâu thuẫn sách gốc (`van_nam.CHO_SACH_LECH`):** Ví dụ tr. 45 (năm 1969 của Hoàng Hoa Cúc) ghi `Đại Súc` (hào chủ `2`), trái với hình tr. 43 của chính sách ghi năm 1968 là `Đại Súc`, năm 1969 là `Bí`.

---

## 2. `TN15` — Kiểm định bác bỏ `Bát Tự Hà Lạc` trên `N = 100` danh nhân lịch sử (`<= 2015`)

Kiểm định `Monte Carlo = 20_000` hoán vị, hiệu chỉnh **`Bonferroni M = 5` (`α_Bonf = 0.002`)**.

| Phép thử | Chỉ số đo chính | Giá trị quan sát | Đối chứng / Nền | `MC p` | Kết luận (`α = 0.002`) |
| :--- | :--- | ---: | ---: | ---: | :--- |
| **`HL1`** (`menh_hop_cach` vs nền ghép giới/tháng) | Điểm TB (`N = 100`) · riêng có giờ (`n = 91`) | `1.9800` · `2.0330` | `2.0360` (`Δ = -0.0560`) | `0.63782` (`t-test n=91: 0.98087`) | **CHƯA BÁC BỎ `H0`** |
| **`HL2`** (`van_nam` nội nhân `peak - adverse`) | Cực tính tên quẻ · Đáng vị | `+0.1000` (`54` ca ≠ 0) · `-0.0100` (`14` ca ≠ 0) | `0.0000` | `0.30158` · `1.00000` | **CHƯA BÁC BỎ `H0`** |
| **`HL3`** (Hoán vị chéo quỹ đạo `100 × 100`) | Đường chéo vs ngoài đường chéo | `0.1000` vs `0.0030` (`Δ = +0.0970`) | `0.0000` | `0.06880` | **CHƯA BÁC BỎ `H0`** |
| **`HL4`** (Phân biệt `van_nghe` vs `quan_chinh_khoa`) | `AUROC` (`MHC` · `TC10` · `HCNK`) | `0.5530` · `0.5348` · `0.5138` | `0.5000` | `0.36348` | **CHƯA BÁC BỎ `H0`** |
| **`HL5`** (`Ridge Hat LOOCV`, `32` đặc trưng hoạt động) | `LOOCV AUROC` (`λ = 10.0`) | **`0.4960`** | `0.5000` | `0.45718` | **CHƯA BÁC BỎ `H0`** |

### Bảng 2.1 — Kết quả thực tế trên `3` danh sĩ Việt Nam đã mất (`<= 2015`) trong `danh_si_ha_lac.json`

| ID | Năm mất | Quẻ Tiên Thiên | Hào NĐ | Quẻ Hậu Thiên | Điểm `MHC` | Hạng hiện hành |
| :--- | ---: | :--- | ---: | :--- | ---: | :--- |
| `tan_da` | `1939` | `Mông` | `2` | `Khiêm` | `2` | `khong_hop_cach` |
| `nguyen_hien_le` | `1984` | `Quán` | `4` | `Thái` | `2` | `khong_hop_cach` |
| `to_hoai` | `2014` | `Đại Quá` | `6` | `Tiểu Súc` | `1` | `khong_hop_cach` |

> **Tổng kết thực chứng:** Trong `N = 100` danh nhân thế giới & Việt Nam, có đúng **`70` người bị xếp `"khong_hop_cach"`**, `29` người `"trung_binh"`, chỉ `1` người `"phu_quy"` và `0` người `"khanh_tuong"`. Mô-đun `menh_hop_cach.py` cần được sửa ngay `TC7`, `TC9`, `TC10`, `HAO_DANG_VI`, phủ seed `TC3` và gắn cảnh báo tỷ lệ nền trước khi bày điểm số ra trước người dùng!

# BÁO CÁO ĐỢT 6 — KIỂM CHỨNG LỰC THỐNG KÊ `N = 300`, `BỆNH–THUỐC` & KIỂM TOÁN `12` MÔ-ĐUN ĐỜI SỐNG (`TN16–TN17`)

> **Viện nghiên cứu:** `🔥 Viện Bát Tự Thực Chứng · yi-bat-tu`  
> **Kịch bản tái lập:** [kiem_chung_bat_tu_dot_6.py](scripts/bat_tu_lab/kiem_chung_bat_tu_dot_6.py) (`SEED = 20270102`, `MC_PERMS = 20_000`, `α_global = 0.01`)  
> **Dữ liệu nguồn:** [so-lieu-dot-6.json](docs/nghien-cuu-bat-tu/so-lieu-dot-6.json)  
> **Khung đạo đức:** `100%` (`300/300`) danh nhân lịch sử đã mất `<= 2015`, không trùng `id`, cân bằng tầng thế kỷ sinh (`Mann-Whitney p = 0.9363`).

---

## Tóm tắt điều hành (đọc <= 30 giây)

| Thí nghiệm | Câu hỏi cốt lõi | Kết quả định lượng | Kết luận |
| :--- | :--- | :--- | :--- |
| **`TN16A`** (`H7` & `Bệnh–Thuốc`) | `suc_dung_than` & `benh_thuoc_detector.py` có khác nền ngẫu nhiên và có lỗi mã không? | `SVH_61` (`17.608%`) vs nền `10.000` lá (`17.486%`), **`MW p = 0.66751`** · **`3/5` bệnh gán cứng `thuoc_present = False`** → `"quý"` hiện hành **`0.00%` (`SVH`/`TTT`)**, **`0.08%` (nền)**; đối chứng sửa lỗi → **`5.27%`** (`65×`!) | **LỖI MÃ NGUỒN ĐÃ CHỨNG MINH** (`Nguyên Lưu tắc mạch` chiếm `38.67%` mọi lá mà không bao giờ có thuốc!) |
| **`TN16B`** (`N = 300`, cân bằng thế kỷ sinh) | Khi nâng lực thống kê từ `N = 100` (`MDE 0.7339`) lên **`N = 300` (`MDE 0.6346`)**, có mô hình nào vượt `Bonferroni M = 7` (`α = 0.001429`)? | **`0/7` mô hình vượt ngưỡng**: `M1 = -0.0550` (`p = 0.399`), `M2` swap (`p = 0.760`), `M3 = 0.5086`, `M4 = +0.0300`, **`M5 H7` đảo dấu `r = -0.0478` (`p = 0.409`)**, `M6` Ridge `26d = 0.5377` (`p_strat = 0.14969`), `M7` BT+HL `49d = 0.5084` (`p_strat = 0.37948`) | **KHÔNG TÌM THẤY TÍN HIỆU DỰ BÁO ĐỜI THỰC** ở ngưỡng `AUROC >= 0.6346` (`ADR-0002 (chỉ đạo 28/12 — Viện Nghiên Cứu)`) |
| **`TN17`** (Mô-đun đời sống & `gieo_duyen.py`) | Có lệch lịch Lập Xuân, bất đối xứng Bát Trạch hay thiên kiến xu nịnh không? | `gieo_duyen`: **`9.48%`** dân số (`5.194/6.000` ngày đầu năm `1900–2049`) bị **sai Năm Can-Chi**, `4.76%` sai Nạp Âm, `4.24%` sai Cung Phi · **Tây Tứ Mệnh `55.83%` vs Đông `44.17%`** · `marriage_years` dương **`100.00%`** · `hn_nam_chi_ngay = 100.0%` · `suc_khoe` luôn báo đúng **`2`** cảnh báo (`200/200`) | **CẦN VÁ LỖI LẬP XUÂN & GẮN CẢNH BÁO `BASE RATE`** trước khi mở rộng người dùng |
| **`TN17`** (Sổ đính chính `19` lá sách cổ) | Bao nhiêu trong `19` lá in sai (`11` SVH + `8` TTT) có ứng viên sửa `1` chữ? | **`16 / 19` (`84.21%`)** lá có ứng viên sửa đúng `1` chữ (`Hamming = 1`) khôi phục trọn `60 Giáp Tý + Ngũ Hổ Độn + Ngũ Thử Độn` | Sẵn sàng bàn giao để hiệu đính bản phục dựng (không tự sửa tệp gốc) |

---

## 1. `TN16A` — Kiểm chứng độc lập `H7` (`suc_dung_than`) & `benh_thuoc_detector.py`

| Bộ lá số | `n` | `suc_dung_than` TB (`σ`) | Tỷ lệ thấu / có gốc | `Bệnh–Thuốc` hiện hành (`quý` / `TB` / `khó_đoán` / `rất_hung`) | Đối chứng sửa lỗi lab (`quý` / `TB` / `khó_đoán` / `rất_hung`) |
| :--- | ---: | :--- | :--- | :--- | :--- |
| `SVH_61` (độc lập ngoài TTT) | `61` | `17.608%` (`16.525%`) | `40.98%` / `90.16%` | **`0.00%`** / `0.00%` / `50.82%` / `49.18%` | `4.92%` / `0.00%` / `50.82%` / `44.26%` |
| `TTT_219` (tham chiếu) | `219` | `20.928%` (`21.577%`) | `53.42%` / `91.32%` | **`0.00%`** / `0.00%` / `49.77%` / `50.23%` | `4.57%` / `0.00%` / `49.77%` / `45.66%` |
| Nền lịch thật (`1900–2049`) | `10.000` | `17.486%` (`15.101%`) | — | **`0.08%`** / `0.00%` / `54.44%` / `45.48%` | **`5.27%`** / `0.30%` / `54.44%` / `39.99%` |

- **Kiểm định `SVH_61` vs nền `10.000` lá (`suc_dung_than`):** `Mann-Whitney p = 0.66751` (không khác biệt).
- **Xác nhận lỗi gán cứng `thuoc_present = False` trên `10.000` lá:**
  - `Nguyên Lưu tắc mạch`: **`3.867` lá (`38.67%`)** — `raw_thuoc_present_rate = 0.00%`.
  - `Hư Phù (DM không có gốc)`: `860` lá (`8.60%`) — `raw_thuoc_present_rate = 0.00%`.
  - `Tài nhiều khắc Ấn`: `170` lá (`1.70%`) — `raw_thuoc_present_rate = 40.59%`.
  - `Quan Sát vượng + Ấn vô lực`: `165` lá (`1.65%`) — `raw_thuoc_present_rate = 0.00%`.
  - `Tỷ Kiếp đoạt Tài`: `101` lá (`1.01%`) — `raw_thuoc_present_rate = 20.79%`.

---

## 2. `TN16B` — Kiểm mù lịch sử **`N = 300`** cân bằng thế kỷ sinh (`ADR-0002 (chỉ đạo 28/12 — Viện Nghiên Cứu)`)

### 2.1 Cân bằng thời đại & Đường cong lực thống kê (`Statistical Power`)
- **Cân bằng năm sinh:** `van_nghe` TB `1826.28` vs `quan_chinh_khoa` TB `1822.07`, **`Mann-Whitney p = 0.9363`** (không có biến nhiễu thế kỷ sinh!).
  - Phân tầng: `<1750` (`16` vs `23`), `1750–1799` (`18` vs `18`), `1800–1849` (`45` vs `35`), `1850–1889` (`42` vs `43`), `1890–1930` (`29` vs `31`).
- **Lực thống kê (`Bonferroni M = 7`, `α_per_test = 0.001429`, hai phía):**
  - `N = 100` cũ: `SE0 = 0.05802`, `MDE AUROC (80% power) = 0.7339`.
  - **`N = 300` mới:** **`SE0 = 0.03339`**, **`MDE AUROC (80% power) = 0.6346`** — đủ lực phát hiện khuynh hướng xác suất vừa (`0.60–0.65`) theo đúng chuẩn `ADR-0002 (chỉ đạo 28/12 — Viện Nghiên Cứu)`!

### 2.2 Kết quả đồng loạt `7` mô hình (`MC = 20_000`)

| Mô hình | Chỉ số đo chính | Giá trị | `MC p` (tự do) | `MC p` (khóa tầng năm sinh) | Qua `Bonf` (`0.001429`)? |
| :--- | :--- | ---: | ---: | ---: | :---: |
| **`M1`** Bát Tự nội nhân (`peak − adverse`) | Chênh lệch điểm TB | `-0.0550` | `0.39893` | — | ❌ |
| **`M2`** Hoán vị chéo Bát Tự `300 × 300` | Đường chéo TB | `-0.0550` | `0.75976` | — | ❌ |
| **`M3`** Thực Thương vs Quan Sát | `AUROC` | `0.5086` | `0.84616` | — | ❌ |
| **`M4`** Hà Lạc `van_nam` nội nhân (`n = 300`) | Chênh lệch điểm TB | `+0.0300` | `0.63097` | — | ❌ |
| **`M5`** `H7 suc_dung_than` & `Bệnh–Thuốc` | `Spearman r` · `AUROC BT` | **`-0.0478`** · `0.5833` | `0.40904` | — | ❌ |
| **`M6`** Ridge Hat LOOCV Bát Tự (`26d`, `λ=10`) | `LOOCV AUROC` | **`0.5377`** | `0.14759` | `0.14969` | ❌ |
| **`M7`** Ridge Hat LOOCV BT + HL (`49d`, `λ=10`) | `LOOCV AUROC` | **`0.5084`** | `0.38133` | `0.37948` | ❌ |

> **Bài học tái lập vàng:** Hai tín hiệu mong manh nhất ở các đợt trước đều **tự tan biến khi mở rộng mẫu cân bằng**:
> - `H7` (`suc_dung_than`) từng đạt `r = +0.2552` nội bộ trong *Trích Thiên Tủy* (`TN10`), sang `N = 300` lịch sử thực thì **đảo dấu về `r = -0.0478` (`p = 0.40904`)**.
> - `M6` (Ridge `26d`) từng nhích `0.594` ở `N = 100`, sang `N = 300` cân bằng thế kỷ sinh thì **hồi quy về `0.5377` (`p_strat = 0.14969`)**.

---

## 3. `TN17` — Kiểm toán `12` mô-đun đời sống & Sổ đính chính `19` lá sách cổ

1. **`so_doi_song_ty_le.py` (`249` mục):**
   - `1` câu nổ **`100.0%`** (`hn_nam_chi_ngay` cho mọi lá nam), `2` câu nổ `>= 50%`, `15` câu hiếm `< 1%`, `24` câu chỉ dành cho nam, `13` câu chỉ dành cho nữ.
2. **`gieo_duyen.py` (`G1–G4`):**
   - **Lỗi lệch biên Lập Xuân (`1900–2049`, quét `6.000` ngày `01/01–09/02`):** có **`5.194` ngày** lệch Năm Can-Chi so với `cast_bat_tu` → tương đương **`9.48%` dân số cả năm** bị gán sai Năm Can-Chi, **`4.76%`** sai hành Nạp Âm, và **`4.24%`** sai nhóm Đông/Tây Tứ Mệnh!
   - **Bất đối xứng Bát Trạch (`1920–2039`):** do gập cung `5 → Khôn(2)/Cấn(8)`, nhóm **Tây Tứ Mệnh chiếm `134/240 = 55.83%`** (lý thuyết `55.56%`) còn **Đông Tứ Mệnh chỉ chiếm `106/240 = 44.17%`** (lý thuyết `44.44%`).
   - **Thiên kiến tích cực (`2.000` hồ sơ):** `compatible_years` luôn trả đúng `6.0` năm tốt (`Hợp: 7.165`, `Hòa hợp: 4.353`, `Rất hợp: 482`, `0` năm xấu); `marriage_years` đạt tỷ lệ năm dương **`100.00%`** (`Hòa hợp: 2.723`, `Hợp: 930`, `Rất hợp: 77`, `0` năm thử thách).
3. **`suc_khoe.py` & `hoa_giai.py`:**
   - `suc_khoe.py`: **`200/200 = 100.00%`** lá luôn nhận đúng **`2` cảnh báo tạng phủ** (hành nhiều nhất + hành ít nhất) bất kể lá cân bằng đến đâu.
   - `hoa_giai.py`: `Tam Sát` khóa cố định **`3/12 = 25.0%`** phương vị mỗi năm.
4. **Sổ Đính Chính `19` Lá Sách Cổ (`classical_errata_manifest`):**
   - Tổng cộng **`19` lá** (`du-doan-tu-tru-thieu-vy-hoa`: **`11` lá** · `trich-thien-tuy-binh-chu-nham-thiet-tieu`: **`8` lá**).
   - **`16 / 19` (`84.21%`)** lá có ứng viên sửa đúng `1` chữ (`Hamming = 1`) khôi phục trọn tính hợp lệ toán học (`60 Giáp Tý + Ngũ Hổ Độn + Ngũ Thử Độn`). Toàn bộ danh sách dòng và ứng viên sửa nằm trong `tn17_life_modules_and_errata.classical_errata_manifest.entries` của [so-lieu-dot-6.json](docs/nghien-cuu-bat-tu/so-lieu-dot-6.json).

---

## Bảng tổng kết 3 cột toàn chuỗi Đợt 4–6 (`TN12–TN17`, chuẩn `ADR-0002 (chỉ đạo 28/12 — Viện Nghiên Cứu)`)

| 🟢 1. Đã chứng minh chắc chắn (giữ & nâng cấp sản phẩm) | 🟡 2. Giả thuyết mở (cần mẫu hộ tịch lớn hơn) | 🔴 3. Lỗi mã / Cần lưu ý tỷ lệ nền / Lệch chuẩn cần sửa ngay |
| :--- | :--- | :--- |
| Lõi Bất Biến 12 Canh Giờ (`day_nap_am 99.83%`, `dieu_hau 98.83%`, `3/39` sao, `32/249` câu) | Tín hiệu `tim_gio.py` chế độ `luc` (`50.00%` vs `32.64%`, `p = 0.02185` trên `N = 36`) | Mặc định `12:00 Ngọ` khi thiếu giờ (sai `50.06%` Dụng thần, `89.80%` Hà Lạc Tiên Thiên) |
| Định lý `4` quẻ Hà Lạc bất khả thi (`Cách`, `Khuê`, `Ly`, `Đoài` = `0%`) & méo `14.62×` | Kiểm chứng đa nguồn với dữ liệu người sinh có giờ hộ tịch `N >= 150` cho `tim_gio.py` | Ghép Bát Tự/Hà Lạc vào `tim_gio.py` (tụt `MRR` từ `0.3103` xuống `0.2615–0.2825`) |
| `tim_gio.py` thuần Tử Vi tối ưu hơn ghép đa trường phái | — | `menh_hop_cach.py` (`TC7 = 0%`, `TC9 = 0%`, `TC3 = 12/384`, `TC10` sai docstring, `HAO_DANG_VI 17/21`) |
| Sổ đính chính `19` lá cổ (`16/19` sửa được bằng `1` chữ) | — | `benh_thuoc_detector.py` (3/5 bệnh gán cứng `thuoc_present = False` → `"quý" = 0.08%`) |
| Khung xác suất `ADR-0002 (chỉ đạo 28/12 — Viện Nghiên Cứu)`: không thấy hiệu ứng dự báo `>= 0.6346` trên `N = 300` cân bằng thế kỷ | — | `gieo_duyen.py` lệch Lập Xuân (`9.48%` sai Can-Chi), bất đối xứng `55.83%`/`44.17%`, dương `100%` |

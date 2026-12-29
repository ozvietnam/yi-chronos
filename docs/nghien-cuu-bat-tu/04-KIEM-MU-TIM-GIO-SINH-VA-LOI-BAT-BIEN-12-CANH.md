# BÁO CÁO ĐỢT 4 — KIỂM MÙ `tim_gio.py` & LÕI BẤT BIẾN 12 CANH GIỜ (`TN12–TN13`)

> **Viện nghiên cứu:** `🔥 Viện Bát Tự Thực Chứng · yi-bat-tu`  
> **Kịch bản tái lập:** [kiem_chung_bat_tu_dot_4.py](file:///Users/ozvietnamdesktop/Desktop/yi-bat-tu/scripts/bat_tu_lab/kiem_chung_bat_tu_dot_4.py) (`SEED = 20261231`, `MC_PERMS = 20_000`, `α_global = 0.01`)  
> **Dữ liệu nguồn:** [so-lieu-dot-4.json](file:///Users/ozvietnamdesktop/Desktop/yi-bat-tu/docs/nghien-cuu-bat-tu/so-lieu-dot-4.json)  
> **Khung học thuật:** `ADR-0002` (*"kinh nghiệm cổ nhân có xác suất, trích dẫn đầy đủ và tôn trọng tác giả"*) & `Iron Rules #4/#6/#8/#9` (không phán sinh tử cá nhân; `100%` nhân vật lịch sử đã mất `<= 2015`).

---

## Tóm tắt điều hành (đọc <= 30 giây)

| Thí nghiệm | Câu hỏi kiểm chứng | Kết quả định lượng | Kết luận thực chứng |
| :--- | :--- | :--- | :--- |
| **`TN12A`** | Nếu người dùng trả lời khớp 100% theo sách (`Oracle`), `tim_gio.py` tách được giờ sinh không? | `khong`: `Top-1 = 92.00%`, `Top-2 = 100.00%`, `ECE = 0.6232` (`488/500 = 97.60%` ngày có cặp giờ đồng nhất đáp án) · `gan`: `Top-1 = 99.80%`, `ECE = 0.1267` | **HỆ SỐ `_DO_DOC = 0.21` QUÁ NHẠT Ở `khong`**: xác suất trung bình chỉ `29.68%` dù thực trúng `92.00%` (thiếu tự tin khi `Oracle` trả lời đủ `12.57` câu) |
| **`TN12B`** | Kiểm mù `tim_gio.py` trên **`N = 36` danh nhân lịch sử đã mất (`<= 2015`)** có giờ sinh ghi chép rõ | `khong`: `5/36 = 13.89%` (ngẫu nhiên `7.69%`, `MC p = 0.13944`) · `luc`: `18/36 = 50.00%` (ngẫu nhiên `32.64%`, `MC p = 0.02185`, trượt `Bonf = 0.00333`) · `gan`: `20/36 = 55.56%` (ngẫu nhiên `46.30%`, `MC p = 0.16884`) | **CHƯA BÁC BỎ `H0`**: khi chỉ dùng dữ kiện tiểu sử khách quan (`ngoi_thu`, `van_TU_DEN`), tín hiệu ở `luc` nhích nhẹ danh nghĩa (`p = 0.02185`) nhưng **chưa qua `Bonferroni`** |
| **`TN12C`** | Cộng thêm `Bát Tự lưu niên` hoặc `Hà Lạc van_nam` vào `tim_gio.py` có tăng độ chính xác không? | `tu_vi_only`: **`5/36 = 13.89%` (`MRR = 0.3103`, `LL = 2.5166`)** vs `+bat_tu`: `3/36 = 8.33%` (`MRR = 0.2615`) vs `+ha_lac`: `3/36 = 8.33%` (`MRR = 0.2804`) vs `cả 3`: `4/36 = 11.11%` (`MRR = 0.2825`) | **BÁC BỎ VIỆC GHÉP ĐA TRƯỜNG PHÁI VÀO `tim_gio.py`**: Bát Tự và Hà Lạc riêng lẻ chỉ đạt `2/36 = 5.56%` (thấp hơn đoán mò `7.69%`), ghép vào chỉ thêm nhiễu! |
| **`TN13`** | Nếu không nhớ giờ sinh mà mặc định `12:00 Ngọ` trên **`39.000` lá thật (`3.000` ngày × `13` khe)** thì sai bao nhiêu? | **Sai số `12:00 Ngọ` (12 khe `00:30–22:00`):** `Dụng thần` **`50.06%`** · `Bệnh–Thuốc` **`35.85%`** · `Vượng/Nhược` **`24.71%`** · `Hà Lạc Tiên Thiên` **`89.80%`** · `Hậu Thiên` **`90.67%`** | **CẤM GIẢ ĐỊNH `12:00 Ngọ`**: chỉ có **`5` lớp nền + `Điều hầu` (`98.83%`) + `3/39 Thần sát` + `32/249 Sổ Đời Sống`** đủ bất biến để hiện chắc chắn khi thiếu giờ sinh |

---

## 1. `TN12A` — Giải phẫu lý thuyết thông tin & hiệu chuẩn của `engine/gio_sinh/tim_gio.py`

Chạy mô phỏng `Oracle` (người trả lời giả định khớp 100% với quy tắc sách) và `Noisy Respondent` (người trả lời có tỷ lệ nhầm lẫn tự nhận thức) trên **`500` ngày sinh ngẫu nhiên (`1930–1995`)** với `tim_gio._nam_am_nay = 2026`.

- **Cấu trúc câu hỏi:** trung bình **`12.57` câu** ở chế độ `khong` (`13` khe ứng viên do giờ Tý bị nửa đêm cắt đôi thành `00:30` và `23:30`).
- **Điểm mù cấu trúc (cặp giờ đồng nhất vector đáp án):** **`488 / 39000` cặp (`1.251%`)**, xuất hiện trên **`488 / 500` ngày (`97.60%`)** — tức gần như mọi ngày đều tồn tại đúng 1 cặp giờ mà bộ câu hỏi hiện tại không thể phân biệt tuyệt đối kể cả khi người dùng trả lời hoàn hảo.
- **Ngưỡng động cơ hiện hành:** `_DO_DOC = 0.21`, trần cứng `_TRAN = 0.92`, `_NGUONG_RO = 0.80`, `_NGUONG_NGHIENG = 0.65`.

### Bảng 1.1 — Hiệu năng `Oracle` theo 3 chế độ `prior` (giả định ban đầu về giờ sinh)

| Chế độ `prior` | Số ứng viên TB | `Top-1` | `Top-2` | `Top-3` | `MRR` (thứ hạng nghịch đảo TB) | `Brier` (`Top-1`) | `ECE` (sai số hiệu chuẩn) | Xác suất dự đoán TB |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `khong` (không biết gì) | `13.00` | `0.9200` | `1.0000` | `1.0000` | `0.9600` | `0.4554` | **`0.6232`** | `0.2968` |
| `luc` (nhớ buổi sinh) | `3.16` | `0.9200` | `1.0000` | `1.0000` | `0.9600` | `0.0566` | `0.1175` | `0.8025` |
| `gan` (giấy tờ `±1h`) | `2.85` | `0.9980` | `0.9980` | `0.9980` | `0.9980` | `0.0191` | `0.1267` | `0.8713` |

### Bảng 1.2 — Độ suy giảm theo nhiễu tự nhận thức (chế độ `khong`)

| Mức nhiễu câu chủ quan | `Top-1` | `Top-2` | `Top-3` | `Brier` (`Top-1`) | `ECE` | Dự đoán TB | Nhãn mức tin cậy (`tiers`) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `0%` (`err_0`) | `0.920` | `1.000` | `1.000` | `0.4554` | `0.6232` | `0.2968` | `chua_tach` (`500/500`) |
| `15%` (`err_15`) | `0.802` | `0.960` | `0.978` | `0.4560` | `0.5595` | `0.2425` | `chua_tach` (`500/500`) |
| `30%` (`err_30`) | `0.562` | `0.758` | `0.842` | `0.3626` | `0.3658` | `0.1962` | `chua_tach` (`500/500`) |
| `50%` (`err_50`) | `0.236` | `0.408` | `0.530` | `0.1788` | `0.0747` | `0.1613` | `chua_tach` (`500/500`) |

> **Nhận xét kỹ thuật:** Ở chế độ `khong`, **`100%` (`500/500`) ca đều bị dán nhãn `"chua_tach"`** dù người dùng trả lời chuẩn `100%`! Nguyên nhân là hệ số softmax `_DO_DOC = 0.21` được tinh chỉnh cho `gan` (`2–3` khe giờ), khi mở rộng ra `13` khe thì khối xác suất bị dàn mỏng. Đây là thiết kế an toàn (chống phán quá chắc), nhưng giao diện nên giải thích rõ cho người dùng khi chọn *"Không biết gì"*.

---

## 2. `TN12B` & `TN12C` — Kiểm mù lịch sử (`N = 36`, đã mất `<= 2015`) & đối đầu đa trường phái

Để tránh thiên kiến hậu nghiệm (biết trước giờ sinh rồi điền tính cách vừa vặn), `TN12B` **chỉ điền dữ kiện tiểu sử khách quan kiểm chứng được**: `ngoi_thu` (con cả / con thứ theo phả hệ công khai) và `van_TU_DEN` (đối chiếu `peak_year` / `adverse_year` không chồng lấp), đồng thời **ghim `tim_gio._nam_am_nay = min(death_year, birth_year + 80)`** để không hỏi đại vận sau khi nhân vật đã mất. Kiểm định `Bonferroni M = 3` (`α_Bonf = 0.00333`, `MC = 20_000`).

| Chế độ `prior` | `n` | Khe TB | Câu có tín hiệu TB | Trúng khe `Top-1` (KTC Wilson 95%) | Ngẫu nhiên khe | Trúng Địa chi `Top-1` | `MRR` | `Log-Loss` (Đều) | `MC p` (`Top-1`) | `MC p` (`MRR`) | Qua `Bonf`? |
| :--- | ---: | ---: | ---: | :--- | ---: | ---: | ---: | :--- | ---: | ---: | :---: |
| `khong` | `36` | `13.00` | `1.86` | `5/36` (`13.89%`, `[6.08%–28.66%]`) | `7.69%` | `6/36` (`16.67%`) | `0.3103` | `2.5166` (`2.5649`) | `0.13944` | `0.06335` | ❌ |
| `luc` | `36` | `3.08` | `2.08` | `18/36` (`50.00%`, `[34.47%–65.53%]`) | `32.64%` | `20/36` (`55.56%`) | `0.6944` | `1.0845` (`1.1226`) | `0.02185` | `0.03040` | ❌ |
| `gan` | `36` | `2.22` | `2.11` | `20/36` (`55.56%`, `[39.58%–70.46%]`) | `46.30%` | `20/36` (`55.56%`) | `0.7546` | `0.7573` (`0.7833`) | `0.16884` | `0.22049` | ❌ |

> **Đọc trung thực:** Dù ở cả 3 chế độ, tỷ lệ trúng thực tế đều cao hơn xác suất đoán mò từ `+9.3` đến `+17.4` điểm phần trăm (`luc`: `50.00%` vs `32.64%`), **không chế độ nào vượt ngưỡng `Bonferroni α = 0.00333`** trên `N = 36` với riêng 2 biến khách quan. Muốn kiểm định dứt khoát tín hiệu nhỏ ở `luc` cần mẫu lớn hơn (`N >= 150`) có giờ sinh hộ tịch và tiểu sử được mã hóa mù độc lập.

### Bảng 2.2 — Đối đầu đa trường phái (`TN12C`, chế độ `khong`, `N = 36`)

| Cấu hình mô hình | Trọng số `(TV, BT, HL)` | `Top-1` khe | `Top-3` khe | `Top-1` Địa chi | `MRR` | `Log-Loss` |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| **`tu_vi_only`** (hiện hành) | `(1.00, 0.00, 0.00)` | **`5/36` (`13.89%`)** | **`33.33%`** | **`16.67%`** | **`0.3103`** | **`2.5166`** |
| `bat_tu_only` | `(0.00, 0.50, 0.00)` | `2/36` (`5.56%`) | `13.89%` | `8.33%` | `0.1940` | `2.7258` |
| `ha_lac_only` | `(0.00, 0.00, 0.50)` | `2/36` (`5.56%`) | `19.44%` | `8.33%` | `0.2410` | `2.6397` |
| `tu_vi_plus_bat_tu` | `(1.00, 0.35, 0.00)` | `3/36` (`8.33%`) | `27.78%` | `8.33%` | `0.2615` | `2.6123` |
| `tu_vi_plus_ha_lac` | `(1.00, 0.00, 0.35)` | `3/36` (`8.33%`) | `30.56%` | `11.11%` | `0.2804` | `2.5478` |
| `combined_all_3` | `(1.00, 0.25, 0.25)` | `4/36` (`11.11%`) | `25.00%` | `16.67%` | `0.2825` | `2.5886` |

**Quyết định kỹ thuật dứt khoát:** Giữ nguyên `tim_gio.py` thuần Tử Vi — **tuyệt đối KHÔNG ghép thêm điểm lưu niên Bát Tự hay quẻ năm Hà Lạc** vào bộ tìm giờ sinh, vì cả hai đều dưới mức ngẫu nhiên (`5.56%` < `7.69%`) và làm tụt `MRR` + tăng `Log-Loss`.

---

## 3. `TN13` — Lõi Bất Biến 12 Canh Giờ (`3.000` ngày × `13` khe = `39.000` lá thật, `1900–2049`)

Trong `3.000` ngày lấy mẫu phân tầng trên `150` năm lịch thiên văn `JPL DE440s`, có **`99` ngày (`3.30%`)** xảy ra giao tiết đổi Trụ Tháng ngay giữa ngày. Bảng dưới đo tỷ lệ bất biến tuyệt đối (`Exact Day-Invariance`), **sai số im lặng nếu mặc định `12:00 Ngọ`** (`Noon-12:00 Error`), và độ bất định `Shannon Entropy (bits)` cho cả **12 khe (`00:30–22:00`)** lẫn **13 khe (tính thêm `23:30` Tý đêm)**.

| Tầng đầu ra | Bất biến `12` khe | Sai số `12:00` (`12` khe) | Entropy `12` khe (bits) | Bất biến `13` khe | Sai số `12:00` (`13` khe) | Khuyến nghị hiển thị khi thiếu giờ |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| `day_nap_am` (Nạp Âm Ngày) | **`99.83%`** | `0.01%` | `0.001` | `51.13%` | `3.76%` | 🟢 Hiện chắc chắn (ghi chú mốc `23:00`) |
| `year_nap_am` (Nạp Âm Năm) | **`99.73%`** | `0.08%` | `0.002` | **`99.73%`** | `0.08%` | 🟢 Hiện chắc chắn (lưu ý giao Lập Xuân) |
| `day_pillar` (Trụ Ngày) | **`99.70%`** | `0.03%` | `0.001` | `1.47%` | `7.58%` | 🟢 Hiện chắc chắn nếu sinh trước `23:00` |
| `year_pillar` (Trụ Năm) | **`99.50%`** | `0.14%` | `0.004` | **`99.50%`** | `0.14%` | 🟢 Hiện chắc chắn (lưu ý giao Lập Xuân) |
| `dieu_hau_hanh_dau` (Điều hầu) | **`98.83%`** | `0.30%` | `0.009` | `43.27%` | `4.62%` | 🟢 Hiện chắc chắn nếu sinh trước `23:00` |
| `month_pillar` (Trụ Tháng) | **`96.70%`** | `0.91%` | `0.026` | **`96.63%`** | `0.97%` | 🟢 Hiện kèm cảnh báo `3.30%` ngày giao tiết |
| `cuc_vuong_80` (`>= 80%`) | `69.70%` | `10.00%` | `0.202` | `64.70%` | `10.66%` | 🟡 Hiện phân phối xác suất theo `12` canh |
| `cach_dac_biet` (Cách đặc biệt) | `61.50%` | `10.95%` | `0.258` | `57.37%` | `11.33%` | 🟡 Hiện phân phối xác suất theo `12` canh |
| `cach_cuc_chinh` (Cách cục chính) | `50.67%` | `10.84%` | `0.302` | `0.73%` | `17.53%` | 🟡 Hiện phân phối xác suất theo `12` canh |
| `vuong_nhuoc_40` (Vượng/Nhược) | `38.93%` | **`24.71%`** | `0.463` | `30.63%` | `26.33%` | 🔴 CẤM chốt đơn bằng `12:00 Ngọ` |
| `benh_thuoc_grade` (Bệnh–Thuốc) | `17.33%` | **`35.85%`** | `0.699` | `11.57%` | `36.76%` | 🔴 CẤM chốt đơn bằng `12:00 Ngọ` |
| `dung_than_element` (Dụng thần) | **`5.90%`** | **`50.06%`** | `1.204` | `3.50%` | `51.74%` | 🔴 CẤM chốt đơn bằng `12:00 Ngọ` |
| `hl_menh_hop_cach_grade` | `1.00%` | **`38.52%`** | `0.900` | `0.60%` | `39.19%` | 🔴 CẤM chạy mặc định `12:00 Ngọ` |
| `hl_nguyen_duong` (Hào NĐ) | `0.00%` | **`77.53%`** | `2.250` | `0.00%` | `77.08%` | 🔴 CẤM chạy mặc định `12:00 Ngọ` |
| `hl_tien_thien` (Quẻ Tiên Thiên) | `0.00%` | **`89.80%`** | `3.416` | `0.00%` | `90.45%` | 🔴 CẤM chạy mặc định `12:00 Ngọ` |
| `hl_hau_thien` (Quẻ Hậu Thiên) | `0.00%` | **`90.67%`** | `3.415` | `0.00%` | `91.37%` | 🔴 CẤM chạy mặc định `12:00 Ngọ` |

### Thống kê tập hợp `39 Thần sát` & `249` câu `Sổ Đời Sống`
- **`39 Thần sát`:** `full_day_jaccard = 0.3122` (`12` khe) / `0.1995` (`13` khe); trung bình **`19.24`** sao thay đổi theo giờ (`22.74` nếu gồm `23:30`). **Chỉ đúng `3/39` sao bất biến `>= 99%`** (`Âm Dương Xô Lệch`, `Thập Ác Đại Bại`, `Khôi Cương`), `7` sao bán nhạy, và **`29/39` sao nhạy giờ**.
- **`249` câu `Sổ Đời Sống`:** `full_day_jaccard = 0.1636` (`12` khe) / `0.0517` (`13` khe); trung bình **`71.04`** câu nhạy giờ (`90.19` nếu gồm `23:30`). **Chỉ `32/249` câu bất biến `>= 99%`**, còn **`217/249` câu nhạy giờ**!

---

## Kiến nghị 3 cột cho `yi-chronos` (`ADR-0002`)

1. **Đã chứng minh chắc chắn:** Bộ lõi **Lõi Bất Biến 12 Canh Giờ** (`year_pillar`, `month_pillar`, `day_pillar`, `year_nap_am`, `day_nap_am`, `dieu_hau_hanh_dau`, `3` sao Thần sát ngày, `32` câu Sổ Đời Sống) đủ chuẩn hiển thị ở chế độ *"Không nhớ giờ sinh"*. Bát Tự và Hà Lạc **không** cải thiện `tim_gio.py`.
2. **Giả thuyết mở cần mẫu lớn hơn:** Tín hiệu `luc` (`50.00%` vs `32.64%`, `MC p = 0.02185`) trên `tim_gio.py` cần kiểm trên mẫu hộ tịch `N >= 150`.
3. **Thói quen sai cần loại bỏ ngay:** **Mặc định `12:00 Ngọ` khi thiếu giờ sinh** gây sai **`50.06%`** Dụng thần, **`89.80%`** quẻ Tiên Thiên Hà Lạc và **`90.67%`** quẻ Hậu Thiên. Phải khóa hẳn chế độ Hà Lạc khi thiếu giờ sinh và chuyển `Dụng thần` / `Vượng–Nhược` sang thanh phân phối xác suất `p_k` trên 12 canh giờ!

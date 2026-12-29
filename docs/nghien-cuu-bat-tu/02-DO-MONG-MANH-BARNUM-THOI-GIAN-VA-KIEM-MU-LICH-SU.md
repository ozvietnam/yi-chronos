# Báo Cáo Thực Chứng Đợt 2 — Độ Mong Manh Đầu Vào, `Barnum` Thời Gian & Kiểm Định Mù Đôi Lịch Sử (`TN4`–`TN7`)

- **Ngày thực hiện:** `2026-12-28` · **Viện:** `yi-bat-tu` (nhánh `agy/vien-bat-tu-thuc-chung`)
- **Dữ liệu số gốc (tái lập `EXIT=0`):** [so-lieu-dot-2.json](file:///Users/ozvietnamdesktop/Desktop/yi-bat-tu/docs/nghien-cuu-bat-tu/so-lieu-dot-2.json)
- **Mã tái lập:** [kiem_chung_bat_tu_dot_2.py](file:///Users/ozvietnamdesktop/Desktop/yi-bat-tu/scripts/bat_tu_lab/kiem_chung_bat_tu_dot_2.py) (`seed = 20261229`, `MC_PERMS = 20.000`, `156,03` giây)
- **Bộ kiểm chứng chéo:** [test_kiem_chung_bat_tu_dot_2.py](file:///Users/ozvietnamdesktop/Desktop/yi-bat-tu/tests/bat_tu_lab/test_kiem_chung_bat_tu_dot_2.py)
- **Nguồn thiên văn:** `JPL DE440s` (`1900–2050`); `sxtwl` cho mốc trước `1850` (đã đối chiếu Đợt 1 lệch cực đại `58,55` giây).

---

## Tóm tắt điều hành (Đọc `<= 30` giây)

1. **Độ mong manh đầu vào & Sụp đổ im lặng (`TN4`, CHẮC):**
   - Cùng `1` thời điểm sinh vật lý (`1.323.648` điểm lưới `1900–2050`), khác múi giờ `VN (UTC+7)` vs `Trung Quốc (UTC+8)` làm lật **`50,0%` trụ giờ, `4,1667%` trụ ngày**, khiến **`8,8%` lật Vượng/Nhược** và **`19,57%` đổi Dụng thần**.
   - Thời `1943–1975` (cộng giờ Mặt Trời thật), lấy thẳng giờ đồng hồ trên giấy làm sai trụ tại **TP.HCM `38,27%`** (`16,8%` đổi Dụng thần), **Đà Nẵng `34,87%`**, Điện Biên `23,58%`, Hà Nội `19,47%`.
   - Sai `+1` canh giờ (`+2h`) gây **Sụp đổ im lặng (`Silent Collapse` — hệ thống vẫn in ra kết quả tự tin dù đầu vào sai)**: **`49,0%` đổi Dụng thần**, `Jaccard` (độ trùng lặp) `Sổ Đời Sống` tụt còn **`0,5013`**, nhưng lá sai vẫn in **`28,61` câu** và **`11,38` Thần sát**.
   - **Bẫy trùng ngày sinh *Trích Thiên Tủy* (`1725–1935`):** **`32.499 / 42.990` (`75,6%`)** bộ 3 trụ `(Năm, Tháng, Ngày)` lặp `>= 2` lần; **`167/219` (`76,26%`)** lá có `>= 2` nghiệm ngày sinh (`51` lá duy nhất).
2. **`Barnum` (hiệu ứng đọc lời chung tưởng nói riêng mình) Tĩnh & Thời Gian (`TN5`, CHẮC):**
   - **Tĩnh (`1.200` lá):** **`100,0%` lá** vừa có câu khen vừa có câu dặn dè chừng (`28,68` câu/lá); **`68,92%`** mâu thuẫn ngay trong mục Hôn nhân; **`37,75%`** bật `cach_doc_thu_hai`.
   - **Thời gian (`120.000` nhân-năm):** **`86,23%`** năm có cảnh báo xấu, **`81,03%`** năm có tín hiệu tốt, **`68,5%`** năm **báo động kép (vừa tốt vừa xấu)**; **`100,0%`** thập kỷ có dấu hiệu `năm hạn`.
   - **Phân rã `SVD` (tách trục thông tin chính) & *Đạo Tạng 1445*:** Trục chính bảng `Điều hầu` (`Rank-1 = 70,56%`, `p = 0,029149`) tách rạch ròi **`Thủy (-0,7102)` ↔ `Hỏa (+0,653)`**; `|cos v1| = 0,6314` so với *Cùng Thông Bảo Giám*.
3. **Bác bỏ 4 giả thuyết mở Đợt 1 (`TN6`, `Bonferroni M = 6`, `α = 0,001667`):**
   - `5/6` phép kiểm **`BÁC BỎ`** (`H2` chuyển giao `>= 85%` tụt điểm trên cả SVH `61` lẫn TTT `86`, `LOOCV AUROC = 0,541`; `H1` bộ định tuyến `12-path` vùng yếu `< 40%` đoán ngược `AUROC = 0,3586`; `H3` Điều hầu trên `277` lá thường đạt `54,84%` vs `54,88%`, **`p = 1,0`**).
   - **Bất ngờ duy nhất (trong văn của 1 tác giả *Trích Thiên Tủy*):** Sau kiểm soát biến nhiễu phân tầng `Mantel-Haenszel`, **`Nguyệt lệnh × Xung` trên vận đơn chi (`n = 283`)** vẫn đạt `6/33` (**`18,18%`**) vs `128/250` (**`51,2%`**), **`OR_adj = 0,24`**, **`p_Bonf_6 = 0,0015 < 0,01`**. (Cần kiểm chứng trên tác giả thứ hai trước khi coi là quy luật chung).
4. **Kiểm định mù đôi `W2-07` ngoài đời thực trên `40` danh nhân lịch sử công khai đã mất (`TN7`):**
   - **`0/6` phép thử vượt ngưỡng `Bonferroni < 0,01` — TẤT CẢ `p_Bonf_6 = 1,0`!** (Cả năm thành tựu lẫn biến cố, tập có giờ sinh ghi chép `n = 31`, tráo lá `40×40`, và dự đoán nghề `văn nghệ` vs `quân/chính/khoa`).

---

## `TN4` — Độ Mong Manh Đầu Vào, Sụp Đổ Im Lặng & Pháp Y Giải Ngược Tứ Trụ

### 4.1. `VN (UTC+7)` vs `Trung Quốc (UTC+8)` (`1900–2050`, `1.323.648` mốc `JPL DE440s`)

| Kịch bản so sánh | Lệch Trụ Năm | Lệch Trụ Tháng | Lệch Trụ Ngày | Lệch Trụ Giờ | Lệch `>= 1` trụ |
|---|---:|---:|---:|---:|---:|
| **Cùng thời điểm vật lý `UTC`** (`early_zi 23:00`) | `0,0%` | `0,0%` | **`4,1667%`** | **`50,0%`** | **`50,0%`** |
| **Cùng chuỗi giờ ghi trên giấy** (`UTC+7` vs `UTC+8`) | `0,0114%` | `0,1369%` | `0,0%` | `0,0%` | — |

Trên mẫu `4.000` thời điểm (kịch bản cùng `UTC`): **`8,8%` lật Vượng↔Nhược**, **`8,88%` đổi Cách cục**, **`19,57%` đổi hành Dụng thần** chỉ do lệch `1` múi giờ.

### 4.2. Giờ đồng hồ lịch sử `1943–1975` & Giờ Mặt Trời thật (`12.000` mẫu/kỷ nguyên)

| Địa phương | Kỷ nguyên `1943–1975` (đổi giờ + Mặt Trời) | Đối chứng `1976–2025` (chỉ Mặt Trời) |
|---|---:|---:|
| **TP.HCM** (`106,70°E`, miền Nam) | **`38,27%`** (Giờ `38,23%`, Ngày `3,16%`, Tháng `0,12%`) | `7,17%` (Giờ `7,17%`, Ngày `0,57%`) |
| **Đà Nẵng** (`108,22°E`, miền Nam) | **`34,87%`** (Giờ `34,82%`, Ngày `2,88%`, Tháng `0,12%`) | **`10,76%`** (Giờ `10,76%`, Ngày `0,91%`) |
| **Điện Biên** (`103,02°E`, miền Bắc) | `23,58%` (Giờ `23,57%`, Ngày `1,91%`, Tháng `0,03%`) | `8,88%` (Giờ `8,88%`, Ngày `0,8%`) |
| **Hà Nội** (`105,85°E`, miền Bắc) | `19,47%` (Giờ `19,46%`, Ngày `1,57%`, Tháng `0,03%`) | `6,49%` (Giờ `6,49%`, Ngày `0,5%`) |

Tác động lõi trên `1.500` lá TP.HCM (`1943–1975`): **`7,47%` lật Vượng↔Nhược** và **`16,8%` đổi hành Dụng thần**.

### 4.3. Sụp đổ im lặng (`+1` canh giờ = `+2h`, `1.200` lá) & Hai lối đếm Tuổi Khởi Đại Vận

- Khi lệch `+2h`: **`9,75%` lật Trụ Ngày**, **`21,83%` lật Vượng↔Nhược**, **`19,67%` đổi Cách cục**, **`49,0%` đổi Dụng thần**, `2,75%` đổi tuổi khởi vận, `0,17%` đổi trụ Đại vận tuổi 35.
- Độ tương đồng `Jaccard` (số mục chung chia tổng số mục) tụt còn **`0,6526`** (`Thần sát`) và **`0,5013`** (`Sổ Đời Sống`). Dù sai lệch lớn, **lá sai vẫn xuất bản bình thường `28,61` câu Sổ Đời Sống và `11,38` Thần sát**.
- **Hai lối đếm Tuổi Khởi Đại Vận của cùng sách Thiệu Vĩ Hoa:** trên `55` lá mẫu, đếm trọn giờ khớp **`37/55` (`67,27%`)**, đếm cả hai đầu khớp **`48/55` (`87,27%`)**; trên `1.200` lá lịch thật, **`30,92%`** lá bị lệch `1` tuổi giữa hai lối.

### 4.4. Pháp y giải ngược ngày sinh bộ *Trích Thiên Tủy* (`sxtwl`)

| Cửa sổ lịch sử | Bộ 3 trụ `(Năm, Tháng, Ngày)` lặp `>= 2` lần | Phân phối nghiệm `219` lá (`0 / 1 / 2 / 3 / 4+`) | Đa nghiệm (`>= 2` ngày) `219` lá | Đa nghiệm `86` lá Dụng thần |
|---|---:|---:|---:|---:|
| **`1735–1835`** (`36.889` ngày) | `7.829 / 29.060` (**`26,94%`**) | `44 / 103 / 72 / 0 / 0` | **`32,88%`** | `24,42%` |
| **`1725–1935`** (`77.065` ngày) | **`32.499 / 42.990` (`75,6%`)** | `1 / 51 / 159 / 8 / 0` | **`76,26%`** | **`69,77%`** |

Hệ quả phương pháp luận: tuyệt đối cấm gán bừa `1` ngày Dương lịch khi chỉ biết `4` trụ cổ mà chưa lọc nghiệm duy nhất hoặc neo thêm sử liệu!

---

## `TN5` — `Barnum` Tĩnh, `Barnum` Thời Gian (`120.000` Nhân-Năm), `SVD` & *Đạo Tạng 1445*

### 5.1. `Barnum` tĩnh trên `Sổ Đời Sống` (`1.200` lá = `600` nam + `600` nữ)
- Trung bình **`28,68` câu/lá** (`23,67` câu chính + `5,01` câu rộng `> 35%`).
- **`100,0%` lá số (`1.200/1.200`)** chứa đồng thời cả câu **khen** lẫn câu **dặn dè chừng**.
- Mâu thuẫn khen + dặn **ngay trong cùng một mục**: Hôn nhân **`68,92%`** (`99,58%` có câu), Tài vận **`46,5%`** (`100,0%` có câu), Bệnh tật **`17,92%`**, Quan vận **`6,08%`**, Tính cách `0,0%`.
- **`37,75%`** lá bật `cach_doc_thu_hai` (thêm trung bình `0,89` câu).

### 5.2. `Barnum` thời gian trên `120.000` nhân-năm (`2.000` lá × `60` tuổi `15–74`)
- Phân phối `verdict` Lưu niên: `thuận` **`28,12%`**, `thuận nhẹ` **`19,85%`**, `thử thách` **`27,98%`**, `hỗn tạp` **`8,05%`**, `trung tính` `15,99%`.
- Tần suất bật cờ hàng năm: `>= 1` dấu hiệu `SO_NAM_HAN` **`48,78%`** (cao nhất: `giao_van` `20,0%`, `dung_bi_khac` `12,72%`, `ban_menh` `8,33%`, `nhap_mo` `8,33%`, `phan_phuc_ngam` `5,0%`, `van_xung_de_cuong` `4,86%`, `thien_khac_dia_xung` `3,33%`, `ngay_xung_khac_nam` `3,33%`, `tue_van_cung_gap` `1,68%`); `Xung/Hình/Hại` **`67,82%`**; `Hợp/Tam hợp/Bán hợp` **`57,4%`**.
- **Hội chứng Báo động kép:** **`86,23%`** năm có cảnh báo xấu, **`81,03%`** năm có tín hiệu tốt, **`68,5%`** năm **vừa tốt vừa xấu cùng lúc**. Ở cấp thập kỷ (`12.000` thập kỷ): **`100,0%`** có `SO_NAM_HAN`, **`98,43%`** có năm `thử thách`, **`100,0%`** có báo động kép.
- Trên **`39.420`** nhân-năm có `cach_doc_thu_hai`: **`85,45%`** đổi `verdict` và **`25,83%`** lật ngược **`thuận ↔ thử thách`**.

### 5.3. Phân rã `SVD` bảng `Điều hầu` & Pháp y *Chính Thống Đạo Tạng* (`1445 CE`)
- Ma trận `12 tháng × 5 hành` của bảng `Điều hầu`: phương sai **`Rank-1 = 70,56%`** (`mc_p = 0,029149`), **`Rank-2 = 90,92%`** (`mc_p = 0,016099`). Vector `v1` là trục nhiệt đối lập thuần túy: **`Thủy (-0,7102)` ↔ `Hỏa (+0,653)`**; vector `v2` tách **`Mộc (+0,8278)`**.
- So sánh `101` ô chung với *Cùng Thông Bảo Giám*: **`|cos v1| = 0,6314`**, **`|cos v2| = 0,681`** (tương đồng cấu trúc vừa–mạnh ở không gian `5` hành).
- **Pháp y *Chính Thống Đạo Tạng* (`1445 CE`, `163.423` ký tự):** Xuất hiện `9/20` thuật ngữ (`36` lượt: `流年=17`, `格局=9`, `日主=3`, `八字=2`, `用神=1`, `七殺=1`, `印綬=1`, `羊刃=1`, `大運=1`), nhưng **`0` lượt** với `四柱`, `正官`, `正財`, `偏財`, `食神`, `傷官`, `建祿`, `調候`.

---

## `TN6` — Kiểm Định Bác Bỏ `4` Giả Thuyết Mở Đợt 1 (`Bonferroni M = 6`, `α = 0,001667`)

| Phép thử | Kết quả đo | `p` gốc (`MC 20.000`) | `p_Bonf_6` | Phán quyết |
|---|---|---:|---:|---|
| **`H2a` Chuyển giao lật pha `>= 85%` → `SVH 61` lá** | `R0 = 45,9%` (`28/61`) → `R2 = 42,62%` (`26/61`, `-3,28 pp`); `>= 85%` thuận thế `3/6` | `0,935903` | **`1,0`** | **`BÁC BỎ`** |
| **`H2b` Chuyển giao lật pha `>= 85%` → `TTT 86` lá** | `R0 = 38,37%` (`33/86`) → `R2 = 36,05%` (`31/86`, `-2,33 pp`); `>= 85%` thuận thế `2/3` | `1,0` | **`1,0`** | **`BÁC BỎ`** |
| **`H2c` `LOOCV Logistic` (`386` lời bình / `219` lá)** | `OOF AUROC = 0,541` (`1.000` hoán vị) | `0,048951` | **`0,293706`** | **`BÁC BỎ`** |
| **`H4` `Nguyệt lệnh × Xung` (phân tầng `n = 283` vận đơn chi)** | `6/33` (**`18,18%`**) vs `128/250` (**`51,2%`**), **`OR_adj = 0,24`**, `obs−exp = -9,794` | **`0,00025`** | **`0,0015`** | **ỦNG HỘ (*1 tác giả*)** |
| **`H1` Bộ định tuyến `12-path` (`phu_uc` + `tong_cach`)** | Toàn mẫu `386`: `54,15%` (`AUROC = 0,5664`, `38` lá Tòng); vùng yếu `< 40%` (`n=120`): **`43,33%` (`AUROC = 0,3586`)** | `0,035548` / `0,966152` | **`0,213288`** / **`1,0`** | **`BÁC BỎ`** |
| **`H3` Điều hầu trên `277` lá thường (`< 80%`, không đặc biệt)** | `34/62` (`54,84%`) vs `118/215` (`54,88%`), `diff = -0,0005` | `1,0` | **`1,0`** | **`BÁC BỎ`** |

*(Ghi nhận phụ kiểm soát nhiễu `TN6`: trên đủ `353` dòng có chi vận, `Nguyệt lệnh × Xung` là `18/48 = 37,5%` vs `168/305 = 55,08%`, `OR_adj = 0,518`, `p = 0,026499`. `Nguyệt lệnh × Hợp` đơn chi là `21/31 = 67,74%` vs `113/252 = 44,84%`, `OR_adj = 2,385`, `p = 0,010149`. `Nhật chi × Hại` vẫn ngược chiều lời răn cổ: `23/31 = 74,19%` vs `163/322 = 50,62%`, `OR_adj = 2,493`, `p = 0,022899`.)*

**Nhận xét khoa học trung thực về `Nguyệt lệnh × Xung`:** Đây là quy luật nội bộ **mạnh nhất** còn sống sót qua kiểm định phân tầng `Mantel-Haenszel` + `Bonferroni M = 6` (`p_Bonf_6 = 0,0015 < 0,01`) trong bộ lời bình của *Trích Thiên Tủy Xiển Vi* (`1` tác giả). Tuy nhiên, kết quả này **không** chứng minh được quy luật dự đoán đời thật (xem `TN7` bên dưới), và cần kiểm chéo trên một bộ lời bình của tác giả độc lập thứ hai.

---

## `TN7` — Kiểm Định Mù Đôi `W2-07` Trên `40` Danh Nhân Lịch Sử Công Khai Đã Mất

- **Tập mẫu tiền-đăng-ký:** `40` nhân vật công khai đã mất (sinh **`1749–1920`**, mất muộn nhất **`2014`**; `20` `van_nghe` + `20` `quan_chinh_khoa`; **`31`** nhân vật có giờ sinh ghi chép công khai). Chỉ so năm thành tựu (`peak_year`) vs năm biến cố bất lợi (`adverse_year`) trước khi qua đời.
- **Kết quả (`MC 20.000` hoán vị, `Bonferroni M = 6`, `α = 0,001667`):** **`0/6` phép thử vượt ngưỡng!**

| Phép thử mù đôi `W2-07` | Cỡ mẫu | Kết quả đo | `p` gốc (1 phía) | `p_Bonf_6` | Phán quyết |
|---|---:|---|---:|---:|---|
| **`T1` Hiệu `peak − adverse` (`verdict`, TB `12` canh giờ)** | `40` | `mean = -0,21563` (`13+ / 20− / 7 hòa`) | `0,959652` | **`1,0`** | **`BÁC BỎ`** |
| **`T2` Hiệu `adverse − peak` (`SO_NAM_HAN`, TB `12` canh giờ)** | `40` | `mean = -0,25` (`12+ / 21− / 7 hòa`) | `0,871106` | **`1,0`** | **`BÁC BỎ`** |
| **`T3` Riêng tập có giờ sinh ghi chép (`verdict`)** | `31` | `mean = -0,32258` (`9+ / 14− / 8 hòa`) | `0,945103` | **`1,0`** | **`BÁC BỎ`** |
| **`T4` Tráo chéo lá Bát Tự `40×40` (đường chéo vs ngẫu nhiên)** | `40` | Đúng người `-0,21563` vs ngẫu nhiên `-0,00644 ± 0,11977` | `0,960902` | **`1,0`** | **`BÁC BỎ`** |
| **`T5a` Nghề nghiệp `hỏa/mộc` (`Phù ức`, tr. 26)** | `20/20` | `van_nghe 40,0%` vs `quan_chinh_khoa 51,67%` (`-11,67 pp`) | `0,870906` | **`1,0`** | **`BÁC BỎ`** |
| **`T5b` Nghề nghiệp `hỏa/mộc` (`Điều hầu`, tr. 26)** | `20/20` | `van_nghe 45,0%` vs `quan_chinh_khoa 35,0%` (`+10,0 pp`) | `0,362382` | **`1,0`** | **`BÁC BỎ`** |

*(Kiểm phụ `SO_NAM_HAN` trên `31` người có giờ sinh ghi chép: `mean = -0,09677`, `8+ / 10− / 13 hòa`, `p = 0,692965`.)*

### Phụ lục thực chứng: Cặp cùng ngày sinh lịch sử `1809-02-12` (Abraham Lincoln & Charles Darwin)
- Cả hai có chung `3` trụ: **`Kỷ Tỵ | Bính Dần | Kỷ Mùi`** (đã kiểm chéo `sxtwl`).
- Qua cả `12` canh giờ của ngày `1809-02-12`, máy đều gọi Vượng (`12/12`, `phe_minh` từ `56,9%` đến `84,0%`), `2` Cách cục (`Chính Quan`, `Chính Ấn`) và `2` Dụng thần (`mộc`, `kim`), nhưng hai quỹ đạo sự kiện thật khác hẳn nhau (Lincoln: `peak 1860 / adverse 1832`; Darwin: `peak 1859 / adverse 1851`).

---

## Đối Sánh Liên Viện: `yi-bat-tu` (Đợt 1–2) ↔ `yi-tu-vi` (`TN1–TN11`)

| Trục đối sánh | `yi-bat-tu` (Đợt 1–2) | `yi-tu-vi` (`TN1–TN11`) |
|---|---|---|
| **Không gian nền** | `518.400` bộ (`18,9837 bit`), méo `Kepler 2` (`1,06054×`) | `518.400` khe (`18,7286 bit` thực), méo `144` khuôn (`2,4286×`) |
| **Lệch `VN↔TQ` & `1943–1975`** | `UTC+7/8`: `50,0%` giờ, `4,1667%` ngày; TP.HCM `1943–1975`: **`38,27%`** | `VN/TQ`: `3,632%` ngày; TP.HCM `1943–1975`: `31,53%` |
| **Bẫy `Barnum` thời gian** | **`68,5%`** năm báo động kép; **`100,0%`** thập kỷ có `SO_NAM_HAN` | `71,77%` năm báo động kép; `100,0%` thập kỷ có cảnh báo |
| **Phả hệ *Đạo Tạng 1445*** | Có `9/20` thuật ngữ Bát Tự (`36` lượt, `流年=17`, `格局=9`) | `18/18` Phi Tinh, `0/8` chính tinh cốt lõi *Toàn Thư*, `0` Tứ Hóa |
| **Mâu thuẫn liên phái** | `Phù ức ↔ Điều hầu`: `26,45%` (`κ=0,0805`) | `Toàn Thư ↔ Tân Biên`: `33,54%`–`36,42%` |
| **Kiểm định mù đôi `W2-07`** | **`0/6`** phép thử vượt `p_Bonf < 0,01` (tất cả `p_Bonf_6 = 1,0`) | **`0/6`** phép thử vượt `p_Bonf < 0,01` |

---

## Bảng Phân Loại 3 Cột Tổng Hợp (Đợt 1 + Đợt 2) cho CEO Anh Thắng

| [1. Đã chứng minh chắc chắn] | [2. Giả thuyết mở (cần dữ liệu ngoài *Trích Thiên Tủy*)] | [3. Đã bị bác bỏ / Mê lầm / Ngụy khoa học cần bỏ] |
|---|---|---|
| Không gian `518.400` bộ (`18,9837 bit`); `JPL DE440s` khớp `sxtwl` (`max 58,55s`); `Kepler 2`: Hạ dài hơn Đông `5,3669` ngày (`1,06054×`). | **`Nguyệt lệnh × Xung` trên vận đơn chi** (`p_Bonf_6 = 0,0015`, `OR_adj = 0,24` trong văn *Trích Thiên Tủy*): `H0`: trên tác giả độc lập thứ hai hoặc mẫu đời thật `N >= 300`, không giảm tỷ lệ khen (`p_Bonf < 0,01`). | Mốc cứng `80%` cực vượng & chuyển giao quy tắc `>= 85%` (`SVH 61`: `-3,28 pp`; `TTT 86`: `-2,33 pp`; `LOOCV AUROC = 0,541`, `p_Bonf_6 = 0,2937`). |
| Độ mong manh đầu vào: `UTC+7/8` lệch `50,0%` trụ giờ (`4,1667%` ngày); `1943–1975` TP.HCM lệch **`38,27%`**; `+2h` đổi Dụng thần **`49,0%`** (`Jaccard` còn `0,5013`). | **Kiểm định mù đôi cỡ mẫu lớn `N >= 300` người thật ẩn danh:** `H0`: hiệu điểm `peak − adverse` và tần suất `SO_NAM_HAN` không thắng hoán vị ngẫu nhiên (`p_Bonf < 0,01`). | **Năng lực dự báo sự kiện lịch sử/nghề nghiệp (`W2-07`):** `0/6` phép thử đạt (`p_Bonf_6 = 1,0` trên `40` danh nhân, `31` giờ ghi chép, tráo lá `40×40`). |
| `Barnum` tĩnh & thời gian: **`100,0%`** lá vừa khen vừa dặn; **`68,5%`** năm báo động kép; **`100,0%`** thập kỷ có `SO_NAM_HAN`; `17/39` Thần sát `>= 30%`. | — | **Phù ức tuyến tính (`52,07%`), bộ định tuyến `12-path` vùng yếu (`AUROC = 0,3586`), Điều hầu trên lá thường (`54,84%` vs `54,88%`, `p = 1,0`), `Nhật chi × Hại` là xấu (thực tế ngược `74,19%`).** |
| Phả hệ: `Điều hầu` khớp *Cùng Thông Bảo Giám* `96/101` (`|cos v1|=0,6314`), `SVD Rank-1 = 70,56%` tách trục `Thủy↔Hỏa`; *Đạo Tạng 1445* có `9/20` thuật ngữ Bát Tự. | — | Gán `1` ngày sinh duy nhất cho bộ 4 trụ cổ *Trích Thiên Tủy* (`76,26%` đa nghiệm trong `1725–1935`); tuyên bố `12.960.000` lá khác nhau; ẩn dụ năng lượng bí ẩn. |

---

## 5 Khuyến Nghị Bàn Giao Cho `yi-chronos`

1. **Cảnh báo biên giờ sinh & lịch sử `1943–1975` ngay trên giao diện:** Vì `+2h` làm `49,0%` đổi Dụng thần và TP.HCM `1943–1975` lệch `38,27%`, bắt buộc nhắc rõ "chưa lùi giờ đồng hồ / chưa đổi giờ Mặt Trời thật" và hiển thị song song hai khả năng khi sinh sát biên canh giờ.
2. **Hiển thị tần suất nền cạnh `SO_NAM_HAN` và `Sổ Đời Sống`:** Không để khách hiểu nhầm "năm hạn" là hiếm khi `48,78%` năm và **`100,0%` thập kỷ** đều bật cờ, **`68,5%`** năm báo động kép, và **`100,0%`** lá vừa khen vừa dặn.
3. **Ngừng dùng `phu_uc_route` / `tong_cach_route` để khẳng định hướng tốt/xấu ở vùng lá yếu (`< 40%`):** Phép chấm mù cho `AUROC = 0,3586` (ngược dưới mức ngẫu nhiên `0,5`).
4. **Dán nhãn rõ "cấu trúc tham chiếu cổ thư" thay vì dự đoán:** `W2-07` đạt `0/6` (`p_Bonf_6 = 1,0`) trên `40` danh nhân lịch sử và `Phù ức ↔ Điều hầu` chỉ trùng `26,45%` (`κ = 0,0805`). Giữ đúng tinh thần đọc đồng dạng (`Iron Rules #4/#6/#8/#9`).
5. **Gắn cờ "từ 2 lối đếm" cho Tuổi Khởi Đại Vận & `cach_doc_thu_hai`:** `30,92%` lá lệch `1` tuổi khởi vận giữa hai trang cùng bộ sách, và `25,83%` nhân-năm có `cach_doc_thu_hai` lật ngược `thuận ↔ thử thách`.

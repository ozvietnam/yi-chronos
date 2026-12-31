# Chuyên khảo 25 — Kiểm Định Bác Bỏ *Không Vong*, *Tam Hợp*, *Lục Xung* & *Vòng Trường Sinh* Trên 386 Lời Bình *Trích Thiên Tủy*

> **Đợt 128 (`TN56–TN58`)** · `Monte Carlo = 20.000` hoán vị (`SEED = 20261231`) + hiệu chỉnh đa giả thuyết **`Bonferroni` (`m = 16`, `α = 0,003125`)** · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · Kiểm thử trực tiếp `3` giả thuyết mở từ Chuyên khảo 21, 23 và 24 trên `219` lá / `386` lời bình vận (*`353`* dòng có Địa chi Đại Vận, *`33`* dòng chỉ ghi Thiên can; tỷ lệ vận thuận nền **`200/386 = 51,81%`**).

---

## 1. Phạm vi & cảnh báo học thuật

- Mọi kết luận dưới đây chỉ đo **hệ thống bình chú cổ điển của Nhậm Thiết Tiều** (*Trích Thiên Tủy Xiển Vi*, văn bản lịch sử), **không** đồng nhất với xác suất sự kiện đời thực của người đương đại.
- Để chống dò ngưỡng hậu nghiệm (*p-hacking*), toàn bộ `16` phép thử chính được khai báo trước khi chạy; các phép tách sâu biến nhiễu cho đại vận có Lục Xung bản mệnh ở mục 3.3 được ghi tách rõ là **kiểm tra độ nhạy hậu nghiệm** (không tính vào `m = 16`).

---

## 2. Kết quả `TN56` — *Tuần Không Vong* (không lệch chọn mẫu, `0` sức dự báo)

| Kiểm tra | Mẫu sách (`219` lá / `386` dòng) | Chuẩn nền / nhóm đối chứng | Chênh lệch | Giá trị `p` (`Bonferroni`) |
|---|---:|---:|---:|---:|
| Lệch chọn mẫu: `>= 1` trụ *Không Vong* | `87/219` (`39,73%`) | `42,13%` (`518.400` bộ) | `−2,40` điểm `%` | `0,4942` (nhị thức) |
| Lệch chọn mẫu: *Năm / Tháng / Giờ* | `18,26%` / `14,16%` / `17,81%` | `16,67%` mỗi trụ | `+1,60 / −2,51 / +1,14` | `0,5255 / 0,3645 / 0,6502` |
| Bản mệnh `>= 1` trụ *Không Vong* → vận tốt | `72/136` (`52,94%`) | `128/250` (`51,20%`) | `+1,74` điểm `%` | `0,7190` (`1,0000`) |
| Bản mệnh *Tháng/Giờ* dính *Không Vong* | `51/95` (`53,68%`) | `149/291` (`51,20%`) | `+2,48` điểm `%` | `0,6387` (`1,0000`) |
| *Đại Vận* chạm *Không Vong* (`353` dòng) | `33/61` (`54,10%`) | `153/292` (`52,40%`) | `+1,70` điểm `%` | `0,8921` (`1,0000`) |

**Kết luận:** **Bác bỏ hoàn toàn** giả thuyết *Tuần Không Vong* dự báo vận xấu hơn tỷ lệ nền trong *Trích Thiên Tủy Xiển Vi* (`p_Bonf = 1,00` ở cả `3/3` phép thử).

---

## 3. Kết quả `TN57` — *Xung–Hợp–Hại, Tam Hợp/Hội, Tự Hình & Thuần Dương/Âm*

### 3.1. Lệch chọn mẫu rõ rệt trong `219` lá cổ so với toàn không gian `518.400` bộ

| Đặc điểm bản mệnh | `219` lá sách | Nền `518.400` bộ | Chênh lệch | `p` nhị thức |
|---|---:|---:|---:|---:|
| ***Thuần Dương / Thuần Âm*** | `44/219` (**`20,09%`**) | `12,50%` | **`+7,59` điểm `%`** | **`0,001421`** (`1,61×`) |
| ***Tự Hình*** | `49/219` (**`22,37%`**) | `14,70%` | **`+7,68` điểm `%`** | **`0,002185`** (`1,52×`) |
| ***Tam Hội* đủ `3`** | `21/219` (**`9,59%`**) | `4,86%` | **`+4,73` điểm `%`** | **`0,003881`** (`1,97×`) |
| *Tam Hợp* đủ `3` | `17/219` (`7,76%`) | `4,86%` | `+2,90` điểm `%` | `0,057026` |
| *Sạch Xung và Hại* | `95/219` (`43,38%`) | `35,65%` | `+7,73` điểm `%` | `0,019719` |
| *Ngũ Hợp* | `84/219` (`38,36%`) | `46,29%` | `−7,94` điểm `%` | `0,021026` |
| *Lục Xung / Lục Hợp / Lục Hại* | `36,53%` / `36,07%` / `33,79%` | `40,34%` | `−3,81 / −4,26 / −6,55` | `0,2706 / 0,2152 / 0,0536` |

Tác giả cổ điển ưu tiên tuyển chọn những lá số có cấu trúc **cực đoan và dễ bàn** (*Tam Hội*, *Tự Hình*, *Thuần Dương/Âm* cao gấp `1,52×–1,97×` tỷ lệ nền tự nhiên).

### 3.2. `8` phép thử chính trên lời bình vận (`Monte Carlo = 20.000`, `m = 16`)

| Phép thử | Nhóm có dấu hiệu | Nhóm không có | Chênh lệch | `MC p` | `p_Bonf` |
|---|---:|---:|---:|---:|---:|
| Bản mệnh *Tam Hợp* đủ `3` | `15/30` (`50,00%`) | `185/356` (`51,97%`) | `−1,97` điểm `%` | `0,8211` | `1,0000` |
| Bản mệnh *Tam Hội* đủ `3` | `16/38` (`42,11%`) | `184/348` (`52,87%`) | `−10,77` điểm `%` | `0,1891` | `1,0000` |
| Bản mệnh sạch *Xung và Hại* | `101/175` (`57,71%`) | `99/211` (`46,92%`) | `+10,79` điểm `%` | `0,0217` | `0,3472` |
| Bản mệnh *Thuần Dương / Âm* | `42/67` (`62,69%`) | `158/319` (`49,53%`) | `+13,16` điểm `%` | `0,0245` | `0,3920` |
| *Đại Vận* ghép đủ *Tam Hợp* | `16/29` (`55,17%`) | `170/324` (`52,47%`) | `+2,70` điểm `%` | `0,8485` | `1,0000` |
| *Đại Vận* ghép đủ *Tam Hội* | `5/11` (`45,45%`) | `181/342` (`52,92%`) | `−7,47` điểm `%` | `0,7578` | `1,0000` |
| *Đại Vận Lục Hợp* bản mệnh | `62/109` (`56,88%`) | `124/244` (`50,82%`) | `+6,06` điểm `%` | `0,3016` | `1,0000` |
| ***Đại Vận Lục Xung* bản mệnh (DUY NHẤT ĐẠT)** | **`50/123` (`40,65%`)** | **`136/230` (`59,13%`)** | **`−18,48` điểm `%`** | **`0,001600`** | **`0,025599`** |

### 3.3. Kiểm tra độ nhạy hậu nghiệm cho ***Đại Vận Lục Xung* bản mệnh** (khử biến nhiễu văn bản & ghép vận)

- **Vận đơn chi (`283` dòng):** ***Lục Xung*** tụt còn **`24/88 = 27,27%`** so với **`110/195 = 56,41%`** (**`−29,14` điểm `%`**, `Fisher p = 0,000006`!). Ngược lại, trong cùng tập `283` dòng, *Lục Hợp* (`+6,31` điểm `%`, `p = 0,3557`) và *Lục Hại* (`+2,26` điểm `%`, `p = 0,7984`) **đều vô hiệu**.
- **Vì sao gộp toàn bộ `353` dòng chỉ còn `−18,48` điểm `%`?** Nhóm vận ghép `2` chi (`67` dòng) thường gộp khen cả đoạn `20` năm tốt (`23/32 = 71,88%` vs `26/35 = 74,29%`, `p = 1,0000`), và `3/3` dòng ghép `3` chi đều thuận — làm loãng tín hiệu đơn chi.
- **Loại sạch chữ Hán `"冲"` trong lời bình** (kiểm tra chống vòng lặp đọc văn bản): còn **`20/65 = 30,77%`** vs **`110/189 = 58,20%`** (**`−27,43` điểm `%`**, `p = 0,000165`)! (*Chữ `"冲"` xuất hiện ở `23` dòng có xung và `6` dòng không xung.*)
- **Loại sạch các từ tang sự (`亡 / 死 / 卒 / 不禄`)** trên vận đơn chi: **`24/46 = 52,17%`** vs **`109/154 = 70,78%`** (**`−18,61` điểm `%`**, `p = 0,021729`).
- **So cặp ngay trong cùng một lá số** (loại bỏ hoàn toàn khác biệt giữa người này với người kia): trên `61` lá có cả vận xung lẫn vận không xung → **`31` lá kém hơn vs `9` lá tốt hơn** (`21` hòa, `TB −31,97` điểm `%`, `sign p = 0,000680`); riêng vận đơn chi (`37` lá) → **`18` kém vs `3` tốt** (`16` hòa, `TB −39,64` điểm `%`, `sign p = 0,001490`).
- **Phân rã theo trụ bị xung (`353` dòng):** trụ *Tháng* `−17,58` điểm `%` (`p = 0,029052`), trụ *Ngày* `−10,86` (`p = 0,198498`), trụ *Năm* `−10,68` (`p = 0,326107`), trụ *Giờ* `−2,96` (`p = 0,853171`).

---

## 4. Kết quả `TN58` — *Vòng Trường Sinh `12` cung* (đồng thuận *không* ủng hộ đổi Âm Can sang đi thuận)

| Kiểm tra trên dòng có Địa chi Đại Vận | `n` | `r` (`R²`) | Đúng dấu (`score ≠ 0`) | `MC p` | `p_Bonf` |
|---|---:|---:|---:|---:|---:|
| Toàn bộ — Chuẩn cổ điển (Âm nghịch, *Hỏa–Thổ*) | `353` | `+0,0523` (`0,27%`) | `168/326` (`51,53%`) | `0,3314` | `1,0000` |
| Toàn bộ — Đồng hành thuận cả Âm Can | `353` | `+0,0169` (`0,03%`) | `161/322` (`50,00%`) | `0,7536` | `1,0000` |
| Toàn bộ — Điểm trợ lực *Tàng Can `30°`* | `353` | `−0,0714` (`0,51%`) | `163/352` (`46,31%`) | `0,1802` | `1,0000` |
| **Âm Can — Chuẩn cổ điển (nghịch hành)** | `108` | **`+0,2134` (`4,55%`)** | **`59/100` (`59,00%`)** | `0,028049` | `0,4488` |
| **Âm Can — Đồng hành thuận** | `108` | `+0,0893` (`0,80%`) | `52/96` (`54,17%`) | `0,3621` | `1,0000` |
| Dương Can — Chuẩn cổ điển (mô tả) | `245` | `−0,0165` (`0,03%`) | `109/226` (`48,23%`) | `0,7973` | — |
| *Mậu/Kỷ* — *Hỏa–Thổ* vs *Thủy–Thổ* (mô tả) | `55` | `−0,0158` vs `+0,0320` | `50,00%` vs `51,02%` | `0,9315 / 0,8138` | — |

- **McNemar ghép cặp trên Âm Can (`50` cặp lệch):** chuẩn cổ điển đúng riêng `27`, đồng hành thuận đúng riêng `23` (`p = 0,671811`). **Không có bằng chứng** rằng bỏ quy tắc nghịch hành Âm Can làm dự báo tốt hơn — thậm chí điểm số thô còn nghiêng ngược về chuẩn cổ điển (`59,00%` vs `54,17%`).
- **McNemar trên *Mậu/Kỷ* (`46` cặp lệch):** *Hỏa–Thổ* đúng riêng `22`, *Thủy–Thổ* đúng riêng `24` (`p = 0,882996`) — hòa ngang tung đồng xu.

---

## 5. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Trong *Trích Thiên Tủy Xiển Vi*, ***Đại Vận Lục Xung* bản mệnh là tín hiệu duy nhất qua `Bonferroni m = 16`** (`40,65%` vs `59,13%`, **`−18,48` điểm `%`**, `p_Bonf = 0,025599`); tách vận đơn chi còn **`−29,14` điểm `%`** (`p = 0,000006`), trụ vững sau khi bỏ chữ `"冲"` (`−27,43` điểm `%`), bỏ từ tang sự (`−18,61` điểm `%`) và so cặp ngay trong cùng lá (`31` vs `9`, `p = 0,000680`) | Kiểm chứng độc lập quy luật *Đại Vận Lục Xung* trên tập tiểu sử lịch sử ngoài sách (*`N >= 300`*, kiểm mù hoàn toàn) để phân biệt quy ước bình chú của Nhậm Thiết Tiều với tương quan thực tế | Áp máy móc *"vận xung chắc chắn xấu"* lên đời thực — đây mới là phát hiện trên **văn bản cổ điển**, chưa phải bằng chứng nhân quả đời sống |
| Bộ `219` lá sách cổ có **lệch chọn mẫu thật**: *Thuần Dương/Âm* (`20,09%` vs `12,50%`, `p = 0,001421`), *Tự Hình* (`22,37%` vs `14,70%`, `p = 0,002185`), *Tam Hội đủ `3`* (`9,59%` vs `4,86%`, `p = 0,003881`) | Cập nhật tỷ lệ nền `Xung/Hợp/Hại` (`40,34%`), `Tam Hợp/Hội` (`4,86%`) và lưu ý độ lệch mẫu cổ thư khi dựng ấn bản `v10.0` | Coi `219` lá *Trích Thiên Tủy* là mẫu đại diện ngẫu nhiên cho dân số |
| *Tuần Không Vong* (`p_Bonf = 1,00`), *Tam Hợp / Tam Hội* (`p_Bonf = 1,00`), *Vòng Trường Sinh* toàn bộ (`p_Bonf = 1,00`), và đổi *Hỏa–Thổ ↔ Thủy–Thổ* (`p = 0,8830`) **đều vô hiệu** trên `386` lời bình | Giữ nguyên quy ước hiển thị cổ điển của *Vòng Trường Sinh* (chỉ ghi chú tương quan *Tàng Can* thấp cho *Ất/Đinh/Quý*) | Sửa mã *Vòng Trường Sinh* sang bỏ nghịch hành Âm Can chỉ dựa trên tương quan tĩnh với *Tàng Can* — thực nghiệm bác bỏ giả thuyết đó (`27` vs `23`, `p = 0,6718`) |

# Chuyên khảo 60 — Đại số **Song Lá Giờ Dạ Tý** (`song_la_gio_ty.py`) và tỷ lệ rời khung `23h` theo giờ mặt trời thật tại `6` tỉnh/thành Việt Nam

> **Phạm vi kiểm chứng vét cạn (không lấy mẫu):**
> - Tổ hợp an sao *Tử Vi* trong cùng tháng âm lịch: `12` tháng × `10` can/chi năm × `29` cặp ngày `d ↔ d+1` = **`3.480`** cặp.
> - Ranh giới đổi tháng âm lịch `d = 30 → (m + 1, d = 1)`: **`110`** cặp (`m = 1..11`).
> - Chuyển đổi giờ đồng hồ `23:00–23:59` sang **giờ mặt trời thật** (*True Solar Time* — `core/true_solar_time.py`, có xét kinh độ & phương trình thời gian *Equation of Time*) cả năm `2026`: `365` ngày × `60` phút = **`21.900`** phút mỗi địa phương trên `6` tỉnh/thành từ Tây sang Đông Việt Nam.
> - Kiểm chứng API sống `dung_song_la_da_ty()` trên toàn bộ **`365`** ngày năm `2026` lúc `23:30:00`.
>
> **Dữ liệu tái lập:** `docs/nghien-cuu-tu-vi/so-lieu-dot-136.json` (`scripts/tu_vi_lab/kiem_chung_dot_136.py`).
> **Khóa hồi quy:** `tests/tu_vi_lab/test_kiem_chung_dot_136.py`.

---

## Tóm tắt phát hiện cốt lõi

1. **Định lý bất biến `Cục 2` (*Thủy Nhị Cục*) cho sinh giờ Dạ Tý trong cùng tháng:**
   - Trên **`3.480`** cặp ngày liền kề `d ↔ d+1` (giữ nguyên tháng/năm, giờ `Tý`), **chỉ duy nhất `Cục 2`** có các cặp giữ nguyên trọn bộ `14` chính tinh: **`336 / 696` (`48,2759%` = `14 / 29` cặp)** — chính là mọi cặp *ngày chẵn → ngày lẻ* `(2→3, 4→5, ..., 28→29)`.
   - Cả `4` Cục còn lại (`Cục 3, 4, 5, 6`) đều đạt **`0 / 696` (`0,0000%`)** — tức `100%` đổi vị trí `14` chính tinh khi đổi ngày.
   - Tổng toàn bảng: **`336 / 3.480` (`9,6552%`)**. *(Lưu ý: `14/29` = `48,2759%` trên `1/5` số lá `Cục 2` = `14/145` = `9,6552%`.)*
2. **Định lý ranh giới tháng (`d = 30 → m + 1, d = 1`):**
   - Cung *Mệnh* **luôn đổi** (`0 / 110` giữ nguyên), nhưng **`Cục` vẫn giữ nguyên `60 / 110` (`54,5455%`)**.
3. **Kiểm chứng trung thực `dung_song_la_da_ty()` trên `365` ngày năm `2026` (`23:30:00`):**
   - Cờ `khong_can_phan_biet` bật đúng **`28 / 365` ngày (`7,67%`)**, toàn bộ đều thuộc `Cục 2` (`28 / 59` ngày `Cục 2` năm `2026`).
   - Số ngày cần phân biệt nhưng bị rỗng câu hỏi hiệu chuẩn: **`0 / 365`** (`empty_questions_when_needed = 0`). Mô-đun `song_la_gio_ty.py` xử lý đúng trường hợp bất biến này.
4. **Rò rỉ khung `23:00–23:59` khi bỏ qua giờ mặt trời thật tại Việt Nam (`2026`):**
   - Theo múi giờ chuẩn `UTC+7` (`105,0°E`), độ lệch kinh độ dọc Việt Nam (`103,0°E → 108,2°E`) cộng phương trình thời gian khiến **`12,54%` đến `21,70%`** các ca sinh ghi trên đồng hồ là `23:00–23:59` **thực chất không còn nằm trong giờ Dạ Tý** — cực Tây (*Điện Biên*) rơi ngược về giờ *Hợi* **`15,22%`**, còn cực Đông (*Đà Nẵng*) vượt mốc `00:00+` sang *Tảo Tý* ngày hôm sau **`21,51%`**.

---

## 1. Bảng bất biến `14` chính tinh trong cùng tháng (`d ↔ d + 1`)

| Cục | Số cặp giữ nguyên `14` chính tinh | Tỷ lệ | Cơ chế đại số |
| --- | ---: | ---: | --- |
| **`Cục 2` (*Thủy Nhị Cục*)** | **`336 / 696`** | **`48,2759%`** | `d` chẵn → `d + 1` lẻ (`2→3, ..., 28→29`, `14 / 29` cặp) cùng vị trí `Tử Vi` |
| `Cục 3` (*Mộc Tam Cục*) | `0 / 696` | `0,0000%` | Luôn dịch cung khi `d → d + 1` |
| `Cục 4` (*Kim Tứ Cục*) | `0 / 696` | `0,0000%` | Luôn dịch cung khi `d → d + 1` |
| `Cục 5` (*Thổ Ngũ Cục*) | `0 / 696` | `0,0000%` | Luôn dịch cung khi `d → d + 1` |
| `Cục 6` (*Hỏa Lục Cục*) | `0 / 696` | `0,0000%` | Luôn dịch cung khi `d → d + 1` |
| **Tổng cộng** | **`336 / 3.480`** | **`9,6552%`** | `14 / 145` |

> **Ý nghĩa cho người dùng:** Nếu bạn thuộc *Thủy Nhị Cục* và sinh giờ Dạ Tý vào **ngày âm lịch chẵn (`2..28`)** (trong cùng tháng, không qua `29/30`), việc theo phái *sang ngày mới* hay *giữ ngày gốc* **cho ra cùng một bộ `14` chính tinh**, không cần hoang mang tranh cãi giữa hai phần mềm.

---

## 2. Tỷ lệ chuyển pha `23:00–23:59` sang giờ mặt trời thật tại `6` tỉnh/thành (`2026`, `n = 21.900` phút/điểm)

| Địa phương | Kinh độ Đông | Rơi về giờ *Hợi* (`22h`) | Giữ khung *Dạ Tý* (`23h`) | Sang *Tảo Tý* (`00h+` ngày mới) | Tổng rời khung `23h` |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Điện Biên** | `103,0°E` | **`3.333` (`15,22%`)** | `18.158` (`82,91%`) | `409` (`1,87%`) | **`17,09%`** |
| **Phú Quốc** | `103,96°E` | `2.258` (`10,31%`) | `18.905` (`86,32%`) | `737` (`3,37%`) | `13,68%` |
| **Hà Nội** | `105,85°E` | `755` (`3,45%`) | `19.153` (`87,46%`) | `1.992` (`9,10%`) | `12,54%` |
| **TP.HCM** | `106,7°E` | `377` (`1,72%`) | `18.667` (`85,24%`) | `2.856` (`13,04%`) | `14,76%` |
| **Móng Cái** | `107,97°E` | `77` (`0,35%`) | `17.411` (`79,50%`) | `4.412` (`20,15%`) | `20,50%` |
| **Đà Nẵng** | `108,2°E` | `42` (`0,19%`) | `17.147` (`78,30%`) | **`4.711` (`21,51%`)** | **`21,70%`** |

*(Khuyến nghị thực tế cho người đọc: sinh khung `23:00–23:59` tại Việt Nam **nên nhập luôn nơi sinh/tỉnh thành** để hiệu chỉnh giờ mặt trời thật trước khi phân vân hai phái Dạ Tý — đặc biệt tại miền Trung/Đông như Đà Nẵng, Móng Cái hoặc cực Tây như Điện Biên.)*

---

## 3. Giới hạn kiểm chứng

- Chưa xét năm nhuận `366` ngày và ngày `30` âm lịch có thể bị rút về `29` trong tháng thiếu (thực tế lịch âm có tháng `29` và `30` xen kẽ, song bất biến `Cục 2` trong cùng tháng vẫn giữ nguyên `100%` cho mọi cặp `d` chẵn → `d + 1` lẻ `≤ 29`).
- Chưa tách biến thiên sai lệch `±1–2` phút do phương trình thời gian giữa các năm trong chu kỳ `4` năm nhuận dương lịch.
- Không sửa mã vận hành `engine/` hay dữ liệu `data/` trong chuyên khảo này.

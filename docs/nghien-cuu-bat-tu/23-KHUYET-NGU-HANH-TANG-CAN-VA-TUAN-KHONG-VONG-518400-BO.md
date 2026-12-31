# Chuyên khảo 23 — Khuyết Ngũ Hành (8 Chữ Gốc vs Tàng Can 30°) & Tuần Không Vong Trên 518.400 Bộ

> **Đợt 124 (`TN52–TN53`)** · Đếm tổ hợp chính xác tuyệt đối (`0` sai số lấy mẫu) **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · Tái lập tất định 100% trên toàn bộ `518.400` lá Bát Tự hợp lệ.

---

## 1. Mục tiêu & phương pháp

Hai phép kiểm tỷ lệ nền bổ sung trực tiếp cho Chuyên khảo 22:

1. **(`TN52`) Trong `359.932` lá (`69,43%`) bị gọi là *"khuyết ngũ hành"* trên `8` chữ gốc (`4` Can + `4` Chi), có bao nhiêu lá thực ra ĐÃ CÓ đủ cả `5` hành nếu tính thêm *Tàng Can `30°`* bên trong `4` Địa chi?** Nén từng cặp *(Năm, Tháng)* và *(Ngày, Giờ)* thành mặt nạ `5` bit để đếm chính xác tuyệt đối cả `518.400` bộ.
2. **(`TN53`) Xác suất chính xác của *Tuần Không Vong* (`6` tuần *Giáp* × `2` chi trống tính từ trụ Ngày) rơi vào trụ *Năm*, trụ *Tháng*, trụ *Giờ* là bao nhiêu?** So sánh trực tiếp với kỳ vọng độc lập `1 − (10/12)³ = 42,13%`.

---

## 2. Kết quả `TN52` — `73,05%` ca *"khuyết hành bề mặt"* thực chất đủ `5` hành trong *Tàng Can*

| Chỉ số trên toàn bộ `518.400` lá | `8` chữ gốc (bề mặt) | Có cộng *Tàng Can `30°`* |
|---|---:|---:|
| Đủ cả `5` hành (`khuyết 0`) | `158.468` (`30,57%`) | **`421.383` (`81,29%`)** |
| Thiếu ít nhất `1` hành (`>= 1`) | **`359.932` (`69,43%`)** | **`97.017` (`18,71%`)** |
| — Thiếu đúng `1` hành | `271.481` (`52,37%`) | `92.757` (`17,89%`) |
| — Thiếu đúng `2` hành | `84.030` (`16,21%`) | `4.150` (`0,80%`) |
| — Thiếu đúng `3` hành | `4.400` (`0,85%`) | `110` (`0,02%`) |
| — Thiếu `4` hành (thuần `1` hành) | `21` (`0,00%`) | **`0` (`0,00%`)** |

- Có tới **`262.915` lá (`50,72%` toàn bộ dân số mô hình!)** trông như thiếu hành trên `8` chữ gốc nhưng **thực chất đầy đủ cả `5` hành** khi mở *Tàng Can* — tức **`262.915 / 359.932 = 73,05%`** lời chẩn đoán *"khuyết ngũ hành bề mặt"* bị *Tàng Can* bác bỏ!
- Không tồn tại bất kỳ lá nào trong `518.400` bộ chỉ có duy nhất `1` hành khi tính đủ *Tàng Can* (`khuyết 4 = 0`).

### So sánh từng hành (`8` chữ gốc vs *Tàng Can `30°`*)

| Hành | Khuyết ở `8` chữ gốc | Khuyết cả *Tàng Can* | Được *Tàng Can* bổ sung | Tỷ lệ *"cứu sống"* trên ca bề mặt |
|---|---:|---:|---:|---:|
| Kim | `105.600` (`20,37%`) | `25.120` (`4,85%`) | `80.480` | `76,21%` |
| Mộc | `105.600` (`20,37%`) | `25.905` (`5,00%`) | `79.695` | `75,47%` |
| Thủy | `102.400` (`19,75%`) | `24.649` (`4,75%`) | `77.751` | `75,93%` |
| Hỏa | `99.225` (`19,14%`) | `23.409` (`4,52%`) | `75.816` | `76,41%` |
| **Thổ** | `40.000` (`7,72%`) | **`2.304` (`0,44%`)** | `37.696` | **`94,24%`** |

Vì `8/12` Địa chi đều chứa **Thổ** trong *Tàng Can* (chỉ `Tý`, `Mão`, `Dậu`, `Hợi` không có Thổ), tỷ lệ **thực sự khuyết Thổ hoàn toàn** rơi xuống còn **`0,44%`** (`2.304/518.400`), tức *Tàng Can* xóa bỏ **`94,24%`** số ca tưởng khuyết *Thổ*!

---

## 3. Kết quả `TN53` — Tỷ lệ nền *Tuần Không Vong* trên `518.400` bộ

Mỗi trong `6` tuần *Giáp* có đúng `2` chi trống (*Giáp Tý*: Tuất–Hợi; *Giáp Tuất*: Thân–Dậu; *Giáp Thân*: Ngọ–Mùi; *Giáp Ngọ*: Thìn–Tỵ; *Giáp Thìn*: Dần–Mão; *Giáp Dần*: Tý–Sửu):

| Số trụ phạm *Không Vong* (trong Năm, Tháng, Giờ) | Số lá / `518.400` | Tỷ lệ chính xác |
|---|---:|---:|
| `0` trụ (sạch *Không Vong*) | `300.000` | `57,87%` |
| `1` trụ | `180.000` | `34,72%` |
| `2` trụ | `36.000` | `6,94%` |
| `3` trụ (cả Năm, Tháng, Giờ) | `2.400` | `0,46%` |
| **Ít nhất `1` trụ (`>= 1`)** | **`218.400`** | **`42,13%`** |

- Từng trụ riêng lẻ (*Năm*, *Tháng*, *Giờ*) đều đúng **`86.400/518.400 = 16,67%`** (`2/12 = 1/6`).
- Tổng tỷ lệ ít nhất `1` trụ dính *Không Vong* là **`42,13%`**, khớp tuyệt đối kỳ vọng độc lập **`1 − (10/12)³ = 42,13%`** (ràng buộc *Ngũ Hổ Độn / Ngũ Thử Độn* chỉ khóa Thiên can nên không làm lệch xác suất *Không Vong* theo Địa chi).

---

## 4. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Khi tính đủ *Tàng Can `30°`*, tỷ lệ khuyết ít nhất `1` hành sụt từ **`69,43%`** xuống **`18,71%`**; **`73,05%`** (`262.915/359.932`) ca *"khuyết bề mặt"* thực chất đã đủ cả `5` hành; khuyết *Thổ* hoàn toàn chỉ **`0,44%`** | Bổ sung tỷ lệ *Tàng Can* `18,71%` (và `42,13%` *Không Vong*) vào bảng tỷ lệ nền trên báo cáo web / PDF tổng tập `v9.0` | Dựa vào `8` chữ bề mặt để phán *"lá này thiếu hành hoàn toàn"* (sai bản chất ở **`73,05%`** số ca!) |
| Đúng **`42,13%`** (`218.400/518.400`) lá Bát Tự tự nhiên có ít nhất `1` trụ (*Năm/Tháng/Giờ*) rơi vào *Tuần Không Vong*; từng trụ là **`16,67%`** | Kiểm định trên `386` lời bình vận cổ điển xem *Không Vong* ở trụ Tháng/Giờ có mang thông tin vượt tỷ lệ nền `16,67%` hay không | Xem nhãn *"gặp Không Vong"* như dấu hiệu hiếm gặp hay bất thường — thực tế cứ `10` lá có hơn `4` lá mang sẵn |
| Không tồn tại bất kỳ lá nào trong `518.400` bộ chỉ có `1` hành khi mở *Tàng Can* (`0/518.400`) | — | Hiểu nhầm *"cách cục thuần một hành"* nghĩa là `0` dấu vết của cả `4` hành còn lại trong *Tàng Can* |

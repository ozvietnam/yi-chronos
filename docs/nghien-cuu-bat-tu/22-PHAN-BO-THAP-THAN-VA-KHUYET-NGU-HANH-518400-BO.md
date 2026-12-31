# Chuyên khảo 22 — Phân Bố Chính Xác Thập Thần & Khuyết Ngũ Hành Trên Toàn Bộ 518.400 Lá Bát Tự

> **Đợt 121 (`TN50–TN51`)** · Đếm tổ hợp chính xác tuyệt đối (`0` sai số lấy mẫu) **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · Tái lập tất định 100% trên toàn bộ `60 × 12 × 60 × 12 = 518.400` bộ hợp lệ.

---

## 1. Mục tiêu & phương pháp

Hai câu hỏi về **tỷ lệ nền** thường gây ngộ nhận *"hiệu ứng chung chung"* khi đọc lá số Bát Tự:

1. **(`TN50`) Khóa *Ngũ Hổ Độn* và *Ngũ Thử Độn* có làm lệch phân bố `10` *Thập Thần* ở *Niên can*, *Nguyệt can* và *Thời can* không?** Đếm chính xác toàn bộ `518.400` bộ (`60` trụ năm × `12` tháng × `60` trụ ngày × `12` giờ) và tách riêng từng *Nhật can* trên `12` giờ sinh.
2. **(`TN51`) Bao nhiêu phần trăm trong `518.400` bộ bị *"khuyết ngũ hành"* (`0` chữ ở `1` hành trong `8` chữ gốc: `4` Can + `4` Chi)?** Gộp chính xác biểu đồ tần suất `720` cặp *(Năm, Tháng)* với `720` cặp *(Ngày, Giờ)* để ra số lượng từng hành (`0..8`) không qua lấy mẫu ngẫu nhiên.

---

## 2. Kết quả `TN50` — Phân bố *Thập Thần* (bác bỏ lệch toàn cục, lộ lệch `2×` theo từng *Nhật can*)

- **Trên toàn bộ `518.400` lá (`Niên can`, `Nguyệt can`, `Thời can` và gộp `3` can `1.555.200` lượt):** cả `10` *Thập Thần* đều **bằng nhau tuyệt đối `51.840` lá/thần (`10,00%`)**, tỷ lệ `lớn nhất / nhỏ nhất = 1,0000`, **`χ² = 0,00` (`df = 9`)**. Phép dịch vòng của *Ngũ Hổ Độn* và *Ngũ Thử Độn* triệt tiêu hoàn toàn độ lệch khi cộng gộp `10` *Nhật can*.
- **Tuy nhiên, khi cố định từng *Nhật can* (ma trận `12` giờ sinh của *Thời can*):** **luôn có đúng `2` *Thập Thần* xuất hiện `2/12` (`16,67%`) giờ — gấp đôi (`2,00×`) so với `8` thần còn lại (`1/12 = 8,33%`)!** Cặp nhân đôi quay vòng đều theo *Nhật can*:

| *Nhật can* | Cặp *Thập Thần* xuất hiện `2/12` giờ sinh (`16,67%` mỗi thần) | `8` thần còn lại |
|---|---|---:|
| Giáp, Quý | *Tỷ Kiên*, *Kiếp Tài* | `1/12` (`8,33%`) |
| Ất, Bính | *Thực Thần*, *Thương Quan* | `1/12` (`8,33%`) |
| Đinh, Mậu | *Thiên Tài*, *Chính Tài* | `1/12` (`8,33%`) |
| Kỷ, Canh | *Thất Sát*, *Chính Quan* | `1/12` (`8,33%`) |
| Tân, Nhâm | *Thiên Ấn*, *Chính Ấn* | `1/12` (`8,33%`) |

---

## 3. Kết quả `TN51` — *"Khuyết Ngũ Hành"* trên `518.400` lá (`4.147.200` chữ gốc)

### 3.1. Bẫy tỷ lệ nền: gần `7/10` lá tự nhiên thiếu ít nhất `1` hành!

| Số hành bị khuyết (trong `8` chữ gốc) | Số lá / `518.400` | Tỷ lệ chính xác |
|---|---:|---:|
| Đủ cả `5` hành (`khuyết 0`) | `158.468` | **`30,57%`** |
| **Thiếu ít nhất `1` hành (`>= 1`)** | **`359.932`** | **`69,43%`** |
| — Thiếu đúng `1` hành | `271.481` | `52,37%` |
| — Thiếu đúng `2` hành | `84.030` | `16,21%` |
| — Thiếu đúng `3` hành | `4.400` | `0,85%` |
| — Thiếu `4` hành (thuần một hành) | **`21`** | `0,00%` |

*(Ghi chú: `21` lá thuần một hành gồm `16` lá thuần **Thổ**, `4` lá thuần **Thủy**, `1` lá thuần **Hỏa**, và **`0` lá thuần *Kim* hay *Mộc***! Tỷ lệ `21/518.400 ≈ 0,0041%`.)*

### 3.2. Bất đối xứng giữa *Thổ* và `4` hành còn lại (so với kỳ vọng đều `0,8⁸ = 16,78%`)

Vì `4/12` Địa chi (`33,33%`) mang hành **Thổ** so với `2/12` (`16,67%`) ở mỗi hành kia, tỷ trọng hành *Thổ* trong `8` chữ gốc vọt lên **`26,67%`** so với **`18,33%`** ở `4` hành còn lại (**`χ² = 115.200,00`** so với phân bố đều `20%`):

| Hành | Tỷ lệ trong `12` Chi | Tỷ trọng `8` chữ | Số lá khuyết (`0` chữ) | Tỷ lệ khuyết | Số lá `>= 4` chữ | Tỷ lệ `>= 4` chữ | Số chữ tối đa khả dĩ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Kim | `16,67%` | `18,33%` | `105.600` | **`20,37%`** | `21.552` | `4,16%` | **`6`** |
| Mộc | `16,67%` | `18,33%` | `105.600` | **`20,37%`** | `21.552` | `4,16%` | **`6`** |
| Thủy | `16,67%` | `18,33%` | `102.400` | `19,75%` | `24.276` | `4,68%` | `8` (`4` lá) |
| Hỏa | `16,67%` | `18,33%` | `99.225` | `19,14%` | `21.019` | `4,05%` | `8` (`1` lá) |
| **Thổ** | **`33,33%`** | **`26,67%`** | **`40.000`** | **`7,72%`** | **`68.496`** | **`13,21%`** | **`8` (`16` lá)** |

Các điểm cấu trúc đáng kinh ngạc:

- Xác suất khuyết `4` hành kia trung bình gấp **`2,58×`** (*`2,5802×`*) so với khuyết *Thổ* (`7,72%`).
- Ngược lại, tỷ lệ có **`>= 4` chữ *Thổ*** (`13,21%`) cao gần gấp **`3×`** so với `4` hành kia (`4,05%–4,68%`).
- Dù *Kim, Mộc, Thủy, Hỏa* có cùng tỷ lệ `2/10` Can và `2/12` Chi, xác suất khuyết của chúng vẫn tách bậc (`Kim/Mộc 105.600 > Thủy 102.400 > Hỏa 99.225`) và **tổ hợp `7` hay `8` chữ *Kim* hoặc *Mộc* bất khả thi tuyệt đối (`tối đa = 6`)** do ràng buộc *Ngũ Hổ Độn* và *Ngũ Thử Độn*!

---

## 4. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| **`69,43%`** (`359.932/518.400`) lá Bát Tự tự nhiên **khuyết ít nhất `1` hành**; chỉ **`30,57%`** đủ cả `5` hành (chưa kể *Tàng Can*) | Gắn tỷ lệ nền **`69,43%`** và tách rõ *"khuyết bề mặt `8` chữ"* với *"khuyết cả Tàng Can"* trên báo cáo lá số | Nói với khách *"lá này bị khuyết hành, cần mua vật phẩm bù ngay"* như thể đó là dấu hiệu hiếm — thực tế gần `7/10` người sinh đều gặp |
| Khuyết **Thổ** chỉ chiếm **`7,72%`** (`40.000` lá) so với `19,14%–20,37%` ở `4` hành kia (**`2,58×`**); **`>= 4` chữ Thổ** tới **`13,21%`**; **không tồn tại** lá `7–8` chữ *Kim* hoặc *Mộc* | Đo tiếp tỷ lệ *"khuyết sau khi tính đủ Tàng Can"* trên `518.400` bộ để đối chiếu với số liệu `8` chữ gốc | Mặc định `5` hành có xác suất thiếu ngang nhau (`16,78%`) hoặc coi *Thổ vượng bề mặt* là hiếm gặp |
| Trên toàn cục `518.400` lá, `10` *Thập Thần* ở `3` can lộ chia đều **`10,00%`** (`χ² = 0,00`); riêng với từng *Nhật can* cố định, `2` thần ở *Thời can* luôn cao gấp **`2,00×`** (`16,67%` vs `8,33%`) | — | Kết luận *"Thời can có phân bố lệch toàn cục"* (đã bác bỏ: `10,00%` đều khi gộp `10` *Nhật can*) |

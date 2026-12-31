# Chuyên khảo 19 — Hình Học 360° La Bàn 24 Sơn & Xác Suất Nhảy Sơn Do Từ Thiên / Nhiễu La Bàn

> **Đợt 115 (`TN44–TN45`)** · Thực chứng hình học & mô phỏng **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · Tái lập tất định 100% (`seed = 42`, bước lưới `0,01°`).

---

## 1. Mục tiêu & phương pháp

Hai câu hỏi thực tiễn cho người xem hướng nhà và bố trí không gian đón Tết trên La bàn 24 Sơn:

1. **(`TN44`) Tỷ lệ nền thật của nhãn *Kiêm hướng* và *Đại Không Vong* trên trọn vòng `360°` là bao nhiêu?** Quét `36.000` điểm cách đều `0,01°`, đối chiếu với giá trị giải tích chính xác, kiểm tra đối xứng `Tọa = Hướng + 180°` và phân bố Ngũ hành / Tam Nguyên Long / loại ký hiệu của `24` sơn.
2. **(`TN45`) Không hiệu chỉnh độ lệch từ địa phương tại Việt Nam hoặc tự đo bằng la bàn điện thoại dễ làm *nhảy Sơn* (khác `15°`) và *nhảy Cung Quái* (khác `45°`) tới mức nào?** Tính song song cả kịch bản dịch chuyển cố định theo độ lệch từ (`−0,5°` đến `−5,0°`) lẫn mô phỏng **Monte Carlo** (`20.000` mẫu/mức với nhiễu Gauss `σ = 1°, 2°, 3°, 5°`, cố định hạt giống `42`).

---

## 2. Kết quả `TN44` — Hình học `360°` (`36.000` điểm) & cấu trúc `24` sơn

Với nửa dải cảnh báo **Kiêm hướng `±3,0°`** quanh mỗi ranh `15°` và **Đại Không Vong `±1,5°`** quanh `8` ranh cung Bát Quái `45°`:

| Trạng thái phương vị | Số điểm / `36.000` | Tỷ lệ lưới | Góc giải tích | Tỷ lệ giải tích |
|---|---:|---:|---:|---:|
| Chính hướng | `21.576` | `59,93%` | `216,0°` | `60,00%` |
| Kiêm hướng (riêng, ngoài Đại Không Vong) | `12.016` | `33,38%` | `120,0°` | `33,33%` |
| Đại Không Vong | `2.408` | `6,69%` | `24,0°` | `6,67%` |
| **Tổng vùng gắn cờ ranh giới** | **`14.424`** | **`40,07%`** | **`144,0°`** | **`40,00%`** |

*(Ghi chú sai số rời rạc hóa: bước `0,01°` đóng biên `≤ 1,5°` và `≥ 4,5°` lệch so với độ dài giải tích liên tục: *Đại Không Vong* `+8` điểm [`2.408` vs `2.400`, 8 ranh cung × `+1`], *Kiêm hướng (riêng)* `+16` điểm [`12.016` vs `12.000`, 16 ranh sơn thường đóng 2 đầu], tổng vùng gắn cờ `+24` điểm [`14.424` vs `14.400`], và *Chính hướng* `−24` điểm [`21.576` vs `21.600`].)*

**Đối xứng & bất đối xứng nội tại của `24` sơn:**

- **Đối xứng `Tọa = Hướng + 180°`:** khớp **`100,00%`** ở cả nhãn trạng thái ranh giới lẫn *Tam Nguyên Long*.
- **Cân bằng tuyệt đối:** *Tam Nguyên Long* chia đều **`8` Nhân / `8` Thiên / `8` Địa**; ký hiệu gồm **`12` Địa Chi, `8` Thiên Can, `4` Quái Duy**.
- **Bất đối xứng Ngũ hành:** **`Thổ` `6`**, **`Kim` `5`**, **`Mộc` `5`**, **`Hỏa` `4`**, **`Thủy` `4`** (không phải `4,8` đều mỗi hành).
- **Đồng nhất hành trong `8` cung Bát Quái:** chỉ **`4/8` cung chính hướng** (*Khảm* thủy, *Chấn* mộc, *Ly* hỏa, *Đoài* kim) đồng nhất một hành; **`4/8` cung góc** pha `2–3` hành (*Cấn*: mộc/thổ; *Khôn*: kim/thổ; *Tốn*: hỏa/mộc/thổ; *Càn*: kim/thổ/thủy).

---

## 3. Kết quả `TN45` — Độ nhạy nhảy Sơn (`24`) và nhảy Cung Quái (`8`)

### 3.1. Dịch chuyển cố định do độ lệch từ địa phương (`36.000` điểm)

| Kịch bản / địa danh | Độ lệch từ | Nhảy Sơn / `36.000` | Tỷ lệ lưới (giải tích) | Nhảy Quái / `36.000` | Tỷ lệ lưới (giải tích) |
|---|---:|---:|---:|---:|---:|
| TP.HCM | `−0,5°` | `1.200` | `3,33%` (`3,33%`) | `400` | `1,11%` (`1,11%`) |
| Đà Nẵng | `−1,0°` | `2.400` | `6,67%` (`6,67%`) | `800` | `2,22%` (`2,22%`) |
| Hà Nội | `−1,5°` | `3.600` | **`10,00%`** (`10,00%`) | `1.200` | `3,33%` (`3,33%`) |
| Cao Bằng / Lạng Sơn | `−2,0°` | `4.800` | **`13,33%`** (`13,33%`) | `1.600` | `4,44%` (`4,44%`) |
| Tham chiếu lệch `3°` | `−3,0°` | `7.200` | `20,00%` (`20,00%`) | `2.400` | `6,67%` (`6,67%`) |
| Tham chiếu lệch `5°` | `−5,0°` | `12.000` | `33,33%` (`33,33%`) | `4.000` | `11,11%` (`11,11%`) |

### 3.2. Nhiễu ngẫu nhiên Gauss khi đo thực địa (`20.000` mẫu/mức, hạt giống `42`)

| Độ lệch chuẩn `σ` | Nhảy Sơn (mô phỏng / lý thuyết) | Nhảy Quái (mô phỏng / lý thuyết) | Nhảy Sơn khi ở vùng gắn cờ | Nhảy Sơn khi ở chính hướng |
|---:|---:|---:|---:|---:|
| `1,0°` | `5,30%` / `5,32%` (`1.061`) | `1,83%` / `1,77%` (`366`) | **`13,29%`** | **`0,01%`** |
| `2,0°` | `10,40%` / `10,64%` (`2.080`) | `3,60%` / `3,55%` (`720`) | **`23,83%`** | **`1,32%`** |
| `3,0°` | **`15,95%`** / `15,96%` (`3.189`) | `5,50%` / `5,32%` (`1.099`) | **`31,37%`** | **`5,75%`** |
| `5,0°` | **`26,47%`** / `26,60%` (`5.294`) | `8,65%` / `8,87%` (`1.730`) | **`39,32%`** | **`17,76%`** |

*(Xấp xỉ lý thuyết khi đuôi phân bố nhỏ: `√(2/π) · σ / W` với `W = 15°` cho Sơn và `W = 45°` cho Cung Quái.)*

---

## 4. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Đúng **`40,00%`** (`144°/360°`, lưới `40,07%`) vòng La bàn 24 Sơn nằm trong vùng *Kiêm hướng* hoặc *Đại Không Vong*; đối xứng `Tọa–Hướng` và `Tam Nguyên Long` (`8/8/8`) đạt **`100,00%`** | Tích hợp nhắc quy đổi độ lệch từ theo vùng địa lý khi người dùng nhập góc la bàn điện thoại ở Việt Nam | Tưởng rằng nhà dính *Kiêm hướng* là *"hiếm gặp"* — thực tế cứ `10` hướng ngẫu nhiên có `4` hướng rơi vào vùng cảnh báo |
| Tại Hà Nội (`−1,5°`), quên trừ độ lệch từ làm **`10,00%`** hướng nhà nhảy Sơn và **`3,33%`** nhảy Cung Quái; ở `σ = 3°`, vùng gắn cờ nhảy Sơn **`31,37%`** so với chính hướng **`5,75%`** | Khi có dữ liệu trắc địa chuẩn, kiểm định sai số thực tế của la bàn điện thoại trong nhà bê tông cốt thép Việt Nam | Tin tuyệt đối một lần đo la bàn điện thoại sát ranh `15°` mà không đối chiếu bản đồ địa chính / góc Bắc thiên văn |
| Chỉ **`4/8`** cung Bát Quái chính hướng đồng nhất Ngũ hành; **`Thổ` `6`**, `Kim/Mộc` `5`, `Hỏa/Thủy` `4` | — | Coi cả `3` sơn trong một cung góc (*Tốn*, *Càn*, *Cấn*, *Khôn*) đều mang cùng một Ngũ hành |

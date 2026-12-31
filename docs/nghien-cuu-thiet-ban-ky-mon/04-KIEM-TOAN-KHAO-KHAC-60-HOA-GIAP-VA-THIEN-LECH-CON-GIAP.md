# Kiểm Toán Toàn Phần 60 Hoa Giáp Phép Khảo Khắc Thiết Bản & Thiên Lệch Con Giáp

> **Chuyên khảo 04 (Thiết Bản Thần Số — `TB6–TB7`):** Kiểm toán tất định trên trọn **60 Hoa Giáp**, **120 cặp Can–Chi mở rộng** và **64 quẻ Chu Dịch** cho bước *Khảo Khắc* sơ khắc (*Càn Khôn lưu độ số pháp* theo *Hà Lạc phối số*). Không sử dụng mô hình ngôn ngữ lớn, không chứa dữ liệu cá nhân.

---

## 1. Bối cảnh & phát hiện chính

Trong hệ thống *Thiết Bản Thần Số*, bước *Khảo Khắc* sơ khắc lập quẻ từ **trụ năm sinh** bằng phép *Hà Lạc phối số* (tổng các số **lẻ** lấy hàng đơn vị làm quái trên; tổng các số **chẵn** lấy hàng đơn vị làm quái dưới), sau đó chọn hào *Phụ Mẫu* làm con giáp dự đoán của cha mẹ rồi ánh xạ sang mật số *Càn cung* và *Khôn cung*.

Kết quả kiểm toán toàn phần trên 60 trụ năm Hoa Giáp làm lộ **4 quy luật cấu trúc bất ngờ**:

1. **Giới hạn chẵn–lẻ khóa cứng 4/8 hạ quái:** vì tổng các số chẵn chia dư cho 10 luôn thuộc `{0, 2, 4, 6, 8}`, hạ quái chỉ đạt được đúng **4/8 quái** (**Khôn**, **Cấn**, **Tốn**, **Càn**), bỏ trống hoàn toàn 4 quái (**Chấn**, **Khảm**, **Đoài**, **Ly**). Riêng **Cấn** nhận cả hai giá trị dư `8` và `0`, nên chiếm tới **25/60 (41,67%)** trụ năm.
2. **Độ phủ quẻ nén mạnh xuống 27/64 (42,19%):** ngay cả trong **32** tổ hợp quẻ hợp lệ về mặt chẵn–lẻ (`8 thượng quái × 4 hạ quái`), có **5 quẻ không bao giờ sinh ra** (*Nhu*, *Tụy*, *Đỉnh*, *Tốn*, *Kiền*). Trên bình diện bát cung, hoàn toàn **không có quẻ cung Khảm (hành Thủy = 0/60)**.
3. **Bổ sung Phục Thần cứu đủ 60/60 trụ năm nhưng 3 con giáp vẫn bằng 0:** từ hào hiện (**48/60 = 80,00%**), có 4 chi bằng 0 (*Dần*, *Mão*, *Thân*, *Dậu*). Khi bổ sung **12/60 (20,00%)** trụ năm bằng *Phục Thần*, chi **Mão** xuất hiện **3/60 (5,00%)** qua quẻ *Lữ*, nhưng ba chi **Dần, Thân, Dậu vẫn hoàn toàn bằng 0/60 (0,00%)**.
4. **Thiên lệch phân bố cực mạnh (`χ² = 36,40`, `p = 0,000145`):** riêng 3 con giáp **Tỵ (12), Ngọ (9), Hợi (9)** gom tới **30/60 (50,00%)** toàn bộ chu kỳ. Entropy quan sát chỉ đạt **3,0152 / 3,5850 bit** (**84,11%** mức cực đại đồng đều).

---

## 2. `TB6` — Phân bố 8 quái, 5 hành cung & 60 trụ năm vs 120 cặp mở rộng

### 2.1. Phân bố quái trên và quái dưới (60 Hoa Giáp)

| Thượng quái (tổng lẻ dư 10) | Số trụ | Tỷ lệ | Hạ quái (tổng chẵn dư 10) | Số trụ | Tỷ lệ |
| --- | --- | --- | --- | --- | --- |
| Khôn | 17 | 28,33% | Cấn | 25 | 41,67% |
| Cấn | 9 | 15,00% | Khôn | 12 | 20,00% |
| Chấn | 6 | 10,00% | Càn | 12 | 20,00% |
| Khảm | 6 | 10,00% | Tốn | 11 | 18,33% |
| Đoài | 6 | 10,00% | Chấn | 0 | 0,00% |
| Ly | 6 | 10,00% | Khảm | 0 | 0,00% |
| Tốn | 5 | 8,33% | Đoài | 0 | 0,00% |
| Càn | 5 | 8,33% | Ly | 0 | 0,00% |

*Giải thích lệch thượng quái:* tổng lẻ chia dư cho 10 nhận `5` tới **12/60** lần (gấp đôi các số lẻ `1, 3, 7, 9` đều bằng `6`), kết hợp `2` (`5` lần) đẩy **Khôn** lên `17/60`. Phân bố số dư chẵn là `{0: 14, 2: 12, 4: 11, 6: 12, 8: 11}` (`40` cặp số dư phân biệt).

Phân bố ngũ hành cung quẻ trên 60 Hoa Giáp: **Kim 24 (40,00%)**, **Thổ 21 (35,00%)**, **Mộc 12 (20,00%)**, **Hỏa 3 (5,00%)**, **Thủy 0 (0,00%)**.

### 2.2. Đối chiếu 12 con giáp: 60 Hoa Giáp vs 64 quẻ Chu Dịch

| Địa chi | Hào hiện (48) | Phục Thần (12) | Tổng (60) | Tỷ lệ (60) | Chọn trên 64 quẻ | Có mặt hào hiện 64 quẻ |
| --- | --- | --- | --- | --- | --- | --- |
| Tý | 2 | 1 | 3 | 5,00% | 9 | 10 |
| Sửu | 6 | 0 | 6 | 10,00% | 3 | 4 |
| Dần | 0 | 0 | 0 | 0,00% | 3 | 5 |
| Mão | 0 | 3 | 3 | 5,00% | 5 | 3 |
| Thìn | 8 | 0 | 8 | 13,33% | 4 | 8 |
| Tỵ | 6 | 6 | 12 | 20,00% | 10 | 10 |
| Ngọ | 7 | 2 | 9 | 15,00% | 6 | 4 |
| Mùi | 3 | 0 | 3 | 5,00% | 5 | 12 |
| Thân | 0 | 0 | 0 | 0,00% | 5 | 5 |
| Dậu | 0 | 0 | 0 | 0,00% | 3 | 3 |
| Tuất | 7 | 0 | 7 | 11,67% | 4 | 8 |
| Hợi | 9 | 0 | 9 | 15,00% | 7 | 10 |

- **Đối chứng mở rộng:** khi quét toàn bộ **120** cặp Can–Chi (bỏ ràng buộc chẵn–lẻ Hoa Giáp), mọi con số nhân đúng **2×** (`96` hào hiện, `24` Phục Thần, cùng **27/64** quẻ và cùng 3 chi bằng 0 là *Dần*, *Thân*, *Dậu*). Do đó, thiên lệch sinh ra từ **bản thân bảng số Hà Lạc + quy tắc chẵn/lẻ**, không phải do việc cắt 60/120 cặp.
- **Đối chứng 64 quẻ:** trên trọn **64** quẻ Chu Dịch (**54** hào hiện + **10** Phục Thần), đủ cả **12/12** con giáp (không có chi nào bằng 0).
- **Cạnh tranh đa hào hiện:** trong `48` trụ năm có hào hiện, có **35/48 (72,92%)** trường hợp có từ 2 hào *Phụ Mẫu* trở lên và **28/48 (58,33%)** trường hợp mang **ít nhất 2 con giáp khác nhau** (được phân định bằng khoảng cách gần hào *Thế* nhất). Ngược lại, cả `12` trường hợp *Phục Thần* đều duy nhất (`0` trường hợp đa hào).

### 2.3. Danh sách 12 trụ năm bổ sung bằng Phục Thần

| Trụ năm | Quẻ | Chi Phụ Mẫu | Trụ năm | Quẻ | Chi Phụ Mẫu |
| --- | --- | --- | --- | --- | --- |
| Giáp Thìn | Thái | Tỵ | Tân Mão | Dự | Tý |
| Giáp Thân | Lữ | Mão | Tân Tỵ | Quải | Tỵ |
| Giáp Tuất | Thái | Tỵ | Tân Dậu | Lữ | Mão |
| Đinh Hợi | Đại Súc | Ngọ | Nhâm Thìn | Thái | Tỵ |
| Mậu Tý | Thái | Tỵ | Nhâm Thân | Lữ | Mão |
| Kỷ Hợi | Đại Súc | Ngọ | Nhâm Tuất | Thái | Tỵ |

---

## 3. `TB7` — Cấu trúc mật số lưu độ & tỷ lệ nền khớp ngẫu nhiên

### 3.1. Tính đối xứng song song của hai bảng lưu độ

- **Càn cung (cha):** cấp số cộng `9003 + 50 × chỉ_số_chi` (từ `9003` cho *Tý* đến `9553` cho *Hợi*).
- **Khôn cung (mẹ):** cấp số cộng `9605 + 50 × chỉ_số_chi` (từ `9605` cho *Tý* đến `10155` cho *Hợi*).
- Hai dải **không giao nhau**, bước nhảy đồng nhất `50`, và chênh lệch cố định **`Khôn − Càn = 602`** trên trọn 12 con giáp.

### 3.2. Tỷ lệ nền khi đối chiếu thực tế

| Chỉ tiêu (mô hình con giáp cha mẹ độc lập đều 1/12) | Giá trị chính xác | Ý nghĩa thực tiễn |
| --- | --- | --- |
| Khớp riêng cha (hoặc riêng mẹ) | `1/12 = 8,33%` | Dù mật số lệch mạnh, xác suất trúng một phụ huynh ngẫu nhiên vẫn là `8,33%` |
| Khớp **ít nhất 1 trong 2** phụ huynh | `23/144 = 15,97%` | Khoảng 1/6 gia đình khớp ngẫu nhiên ngay ở sơ khắc dù không có cơ chế vật lý |
| Gia đình cả cha lẫn mẹ thuộc `{Dần, Thân, Dậu}` | `9/144 = 6,25%` | Xác suất khớp sơ khắc bằng **0,00%** bất kể trụ năm sinh là gì |

*Ví dụ kiểm chuẩn cổ văn:* trụ năm **Giáp Tý** lập quẻ **Thủy Địa Tỷ** (tổng lẻ `1` cho *Khảm*, tổng chẵn `12` dư `2` cho *Khôn*), hào *Phụ Mẫu* hiện tại chi **Tỵ** ánh xạ mật số cha `9253` và mẹ `9855`.

---

## 4. Ý nghĩa cải tiến sản phẩm

- Đã cập nhật ghi chú học thuật trong phản hồi *Khảo Khắc* để nêu chính xác trạng thái sau khi bổ sung *Phục Thần* (`48 + 12 = 60/60`, **Mão** đạt `3/60`, **Dần/Thân/Dậu** vẫn `0/60`, **Tỵ/Ngọ/Hợi** chiếm `50,00%`, và tỷ lệ khớp ngẫu nhiên `23/144 = 15,97%`).
- Giữ nguyên khóa giao tiếp hiện hữu để bảo toàn tương thích tuyệt đối với giao diện web và bộ kiểm thử.
- Không phóng đại vai trò dự đoán: *Khảo Khắc* sơ khắc là bước lọc quy ước truyền thống, cần minh bạch tỷ lệ nền khi người dùng đối chiếu thực tế.

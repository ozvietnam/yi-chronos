# Vật Lý Kiến Trúc 5 Đô Thị Việt Nam, La Bàn 24 Sơn & Lệch Pha Bát Trạch

> **Chuyên khảo 03 (Phong Thủy thực chứng — `PT6–PT7`):** Kiểm toán tất định trên trọn **360° phương vị × 5 đô thị Việt Nam** (*Hà Nội, Huế, Đà Nẵng, TP.HCM, Cà Mau*) và lưới **36.000 điểm (`bước 0,01°`)** của *La Bàn 24 Sơn*. Không sử dụng mô hình ngôn ngữ lớn, không chứa dữ liệu cá nhân.

---

## 1. Bốn phát hiện định lượng chính

1. **Đông Tứ áp đảo Tây Tứ tới `+44,10 → +45,62` điểm khí hậu:** trên cả 5 đô thị, trung bình điểm khí hậu của nhóm hướng **Đông Tứ** (*Khảm, Ly, Chấn, Tốn*) đạt **67,08–72,25 / 100**, vượt xa nhóm **Tây Tứ** (*Càn, Khôn, Cấn, Đoài*) chỉ đạt **22,97–26,62 / 100**. Trong khi đó, theo quy ước *Trung Cung 5 → Khôn/Cấn*, có tới **5/9 (55,56%)** số tuổi thuộc *Tây Tứ Mệnh* (ưu tiên đúng 4 hướng bất lợi khí hậu hơn) và **4/9 (44,44%)** thuộc *Đông Tứ Mệnh*.
2. **Trần điểm `90,0` & đáy dịch `7°` khỏi chính Tây:** điểm khí hậu cực đại trên cả 5 đô thị là **90,0 tại `135°` (Đông Nam)** — đồng thời là trần lý thuyết của mô hình. Điểm cực tiểu là **5,3 tại `258°`**, thấp hơn góc bức xạ Tây cực đại **`265°` (`5,8`)** do chịu thêm thành phần gió nóng Tây Nam (`225°`).
3. **Toàn Việt Nam có nắng trưa Hạ chí lệch về phía Bắc:** vì vĩ độ `< 23,44°N`, mặt trời đúng ngọ Hạ chí (ngày thứ 172) nằm ở phía **Bắc** trên cả 5 đô thị (`87,59°` tại *Hà Nội* xuống `75,74°` tại *Cà Mau*), nên tỷ lệ vươn mái hiên lý tưởng tăng dần từ Bắc vào Nam (**`0,04 → 0,25`**). Riêng dưới vĩ độ **`10,80°N`**, trọng số gió lạnh chạm sàn cố định **`0,20`**, khiến *TP.HCM* và *Cà Mau* có điểm hướng gió gần như trùng khít.
4. **Quy luật đóng của độ lệch từ trên La Bàn 24 Sơn:** khi quên hiệu chỉnh độ lệch từ `δ`, tỷ lệ hướng nhà nhảy sơn tuân đúng hệ thức **`|δ| / 15°`** (`3,33%` đến `13,33%`), còn tỷ lệ nhảy cung quái tuân đúng **`|δ| / 45°`** (`1,11%` đến `4,44%`). Theo độ đo liên tục, **40,00%** vòng tròn bị gắn cờ ranh (*Kiêm hướng* + *Đại Không Vong*); trên lưới rời rạc `0,01°` (`36.000` điểm), con số là **40,07%** do bao gồm các mút biên.

---

## 2. `PT6` — Quét `360°` vật lý kiến trúc trên 5 đô thị Việt Nam

### 2.1. Cực trị khí hậu, phân hạng góc & hình học nắng trưa

| Đô thị | Vĩ độ | Trọng số lạnh | Đỉnh / Đáy | TB `360°` | Thuận / TB / Tải cao | Hạ chí (Bắc) | Đông chí (Nam) | Mái hiên hè | Sâu nắng đông (m) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hà Nội | `21,03°N` | `0,9307` | `90,0@135°` / `5,3@258°` | `44,99` | `84 / 53 / 223` | `87,59°` | `45,53°` | `0,04` | `0,53` |
| Huế | `16,46°N` | `0,6043` | `90,0@135°` / `5,3@258°` | `47,07` | `92 / 54 / 214` | `83,02°` | `50,10°` | `0,12` | `0,39` |
| Đà Nẵng | `16,05°N` | `0,5750` | `90,0@135°` / `5,3@258°` | `47,26` | `92 / 55 / 213` | `82,61°` | `50,51°` | `0,13` | `0,37` |
| TP.HCM | `10,82°N` | `0,2014` | `90,0@135°` / `5,3@258°` | `49,64` | `103 / 115 / 142` | `77,38°` | `55,74°` | `0,22` | `0,23` |
| Cà Mau | `9,18°N` | `0,2000` | `90,0@135°` / `5,3@258°` | `49,65` | `103 / 115 / 142` | `75,74°` | `57,38°` | `0,25` | `0,19` |

*Ghi chú:* cột **Sâu nắng đông** tính cho cửa sổ hướng Nam cao `1 m` với mái hiên mặc định `0,45 m`. Ở miền Nam (*TP.HCM, Cà Mau*), số góc đạt *Thuận khí hậu* (`>= 70`) tăng từ `84°` lên **`103°`**, còn số góc *Tải nhiệt/gió cao* (`< 48`) giảm mạnh từ `223°` xuống **`142°`** nhờ ít chịu gió mùa Đông Bắc lạnh.

### 2.2. Đối chiếu 8 hướng Bát Quái: Đông Tứ vs Tây Tứ

| Đô thị | Khảm (B) | Chấn (Đ) | Tốn (ĐN) | Ly (N) | Cấn (ĐB) | Khôn (TN) | Đoài (T) | Càn (TB) | TB Đông Tứ | TB Tây Tứ | Chênh |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hà Nội | `41,8` | `66,6` | `90,0` | `69,9` | `36,4` | `15,4` | `6,7` | `33,4` | **`67,08`** | **`22,97`** | **`+44,10`** |
| Huế | `46,5` | `71,2` | `90,0` | `69,9` | `42,9` | `15,4` | `6,7` | `33,4` | **`69,40`** | **`24,60`** | **`+44,80`** |
| Đà Nẵng | `46,9` | `71,6` | `90,0` | `69,9` | `43,5` | `15,4` | `6,7` | `33,4` | **`69,60`** | **`24,75`** | **`+44,85`** |
| TP.HCM | `52,2` | `76,9` | `90,0` | `69,9` | `51,0` | `15,4` | `6,7` | `33,4` | **`72,25`** | **`26,62`** | **`+45,62`** |
| Cà Mau | `52,2` | `76,9` | `90,0` | `69,9` | `51,0` | `15,4` | `6,7` | `33,4` | **`72,25`** | **`26,62`** | **`+45,62`** |

*Lưu ý quy ước làm tròn:* ở *TP.HCM* và *Cà Mau*, hiệu chính xác từ các điểm đã làm tròn 1 chữ số thập phân là `72,25 − 26,625 = 45,625`; phép làm tròn chẵn ghi nhận **`26,62`** và **`+45,62`** (cùng *Hà Nội*: `67,075 − 22,975 = 44,10`). Năm hướng **Ly (`69,9`), Tốn (`90,0`), Khôn (`15,4`), Đoài (`6,7`), Càn (`33,4`)** giữ nguyên trên cả 5 đô thị vì không chịu thành phần gió mùa Đông Bắc lạnh.

---

## 3. `PT7` — Kiểm toán lưới `36.000` điểm của La Bàn 24 Sơn (`0,01°`)

### 3.1. Cấu trúc nội tại & phân vùng ranh sơn

- **Thành phần 24 sơn:** đúng **12 Địa chi**, **8 Thiên can** (bỏ *Mậu/Kỷ*) và **4 Quái duy** (*Càn, Khôn, Cấn, Tốn*).
- **Tam Nguyên Long:** chia đều tuyệt đối **8 Thiên · 8 Địa · 8 Nhân**; cả **24/24** cặp *Tọa–Hướng* (`+180°`) đều bảo toàn cùng một *Nguyên Long*.

| Vùng phân loại góc | Số điểm (`36.000`) | Độ tương đương | Tỷ lệ rời rạc | Ghi chú |
| --- | --- | --- | --- | --- |
| Chính hướng | `21.576` | `215,76°` | `59,93%` | Cách ranh 15° lớn hơn `3°` (liên tục: `60,00%`) |
| Kiêm hướng | `12.016` | `120,16°` | `33,38%` | Quanh ranh 15°, ngoài vùng Đại Không Vong (liên tục: `33,33%`) |
| Đại Không Vong | `2.408` | `24,08°` | `6,69%` | Cách 8 ranh Bát Quái `<= 1,5°` (liên tục: `6,67%`) |

### 3.2. Tác động quên trừ độ lệch từ tại 4 vùng Việt Nam

| Khu vực | Độ lệch từ | Số điểm đổi sơn | Tỷ lệ đổi sơn | Số điểm đổi cung quái | Tỷ lệ đổi cung |
| --- | --- | --- | --- | --- | --- |
| TP.HCM | `−0,5°` | `1.200` | `3,33%` | `400` | `1,11%` |
| Đà Nẵng | `−1,0°` | `2.400` | `6,67%` | `800` | `2,22%` |
| Hà Nội | `−1,5°` | `3.600` | `10,00%` | `1.200` | `3,33%` |
| Biên giới Bắc | `−2,0°` | `4.800` | `13,33%` | `1.600` | `4,44%` |

Mọi kết quả khớp tuyệt đối hai hệ thức đóng **`|δ| / 15°`** (đổi sơn) và **`|δ| / 45°`** (đổi cung quái), củng cố việc hiển thị song song vật lý khí hậu độc lập với *Bát Trạch* trên giao diện web.

---

## 4. Ý nghĩa cho người dùng thực tế

- Người thuộc **Tây Tứ Mệnh** (*55,56%*) không nên đánh đổi giải pháp chống nóng/thông gió thật chỉ để xoay cửa về hướng Tây (`6,7` điểm) hoặc Tây Nam (`15,4` điểm); nếu mặt tiền bắt buộc hướng Tây, ưu tiên lam dọc, kính cản nhiệt và thông gió chéo thay vì cầu may.
- Tại Việt Nam, nắng trưa mùa hè nằm ở phía **Bắc** chứ không phải phía Nam — cần che chắn cả mặt Bắc đối với công trình tại miền Trung và miền Nam.
- Luôn trừ độ lệch từ theo khu vực khi đo la bàn thật tại chỗ, nhất là ở miền Bắc (`−1,5°` đến `−2,0°`, dễ nhảy sơn tới `10,00%–13,33%`).

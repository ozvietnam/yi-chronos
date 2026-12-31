# Chuyên khảo 20 — Vật Lý Kiến Trúc 360° Tại 3 Vĩ Độ Việt Nam & Chênh Lệch Đông Tứ vs Tây Tứ Mệnh

> **Đợt 117 (`TN46–TN47`)** · Phân tích hình học Mặt Trời, mô hình khí hậu tham chiếu và đại số đối xứng **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · Tái lập tất định 100%.

---

## 1. Mục tiêu & phương pháp

Hai câu hỏi thực tiễn khi đối chiếu **kinh nghiệm nắng – gió** với **hướng hợp mệnh theo Bát Trạch** tại Việt Nam:

1. **(`TN46`) Đường cong điểm khí hậu `360°` khác nhau ra sao giữa Hà Nội (`21,03°N`), Đà Nẵng (`16,05°N`) và TP.HCM (`10,82°N`)?** Quét nguyên vòng `360°` (bước `1°`) bằng mô hình bức xạ – gió mùa tham chiếu của kho để đo góc cực trị, tỷ lệ `3` phân hạng (*Thuận khí hậu `>= 70`*, *Trung bình `48–69,9`*, *Chịu tải cao `< 48`*), độ cao Mặt Trời `4` tiết cực trị và độ xuyên nắng mùa Đông.
2. **(`TN47`) Nếu áp cứng `4` hướng *Cát* của *Đông Tứ Mệnh* so với *Tây Tứ Mệnh*, mức chênh lệch vi khí hậu mô hình lớn tới đâu?** Kiểm chứng trước tính đóng đối xứng của nhóm **`64/64`** cặp *Du Niên* (phép `XOR` `3` bit), sau đó tính trung bình điểm khí hậu của toàn bộ `180°` hướng *Cát* ở mỗi nhóm tại cả `3` thành phố.

*(Ghi chú trung thực phương pháp: điểm khí hậu `0–100` là **hàm chấm tham chiếu dựa trên góc nắng và gió mùa điển hình**, **không phải** số đo điện năng điều hòa `kWh` thực tế trong công trình.)*

---

## 2. Kết quả `TN46` — Quét `360°` & hình học Mặt Trời `4` tiết tại `3` thành phố

| Thành phố (vĩ độ) | TB `360°` | Tốt nhất | Tệ nhất | Biên độ | Thuận khí hậu (`>= 70`) | Trung bình (`48–69,9`) | Chịu tải cao (`< 48`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Hà Nội (`21,03°N`) | `44,99` | `135°` (`90,0`) | `258°` (`5,3`) | `84,7` | `84` (`23,33%`) | `53` (`14,72%`) | `223` (`61,94%`) |
| Đà Nẵng (`16,05°N`) | `47,26` | `135°` (`90,0`) | `258°` (`5,3`) | `84,7` | `92` (`25,56%`) | `55` (`15,28%`) | `213` (`59,17%`) |
| TP.HCM (`10,82°N`) | `49,64` | `135°` (`90,0`) | `258°` (`5,3`) | `84,7` | `103` (`28,61%`) | `115` (`31,94%`) | `142` (`39,44%`) |

**Độ cao Mặt Trời đúng ngọ `4` tiết cực trị (mọi thành phố Việt Nam đều `< 23,44°N`):**

| Thành phố | Xuân phân (`20/03`) | **Hạ chí (`21/06`)** | Thu phân (`22/09`) | Đông chí (`21/12`) | Nắng Đông chí vào sâu / `1 m` cửa (mái `0,45`) | Tỷ lệ vươn mái Hạ chí |
|---|---:|---:|---:|---:|---:|---:|
| Hà Nội | `68,16°` (Nam) | **`87,59°` (Bắc)** | `68,36°` (Nam) | `45,53°` (Nam) | **`0,53 m`** | `0,04` |
| Đà Nẵng | `73,14°` (Nam) | **`82,61°` (Bắc)** | `73,34°` (Nam) | `50,51°` (Nam) | `0,37 m` | `0,13` |
| TP.HCM | `78,37°` (Nam) | **`77,38°` (Bắc)** | `78,57°` (Nam) | `55,74°` (Nam) | `0,23 m` | `0,22` |

Điểm vật lý đáng chú ý nhất: vào đúng ngọ **Hạ chí (`21/06`)**, cả **`3/3`** thành phố đều đón Mặt Trời từ **phía Bắc** (như tại TP.HCM chỉ còn `77,38°`, cần mái hiên phía Bắc tỷ lệ `0,22` mới che hết nắng đứng), ngược lại mùa Đông ở Hà Nội nắng xuyên sâu gấp `2,3×` so với TP.HCM (`0,53 m` vs `0,23 m`).

---

## 3. Kết quả `TN47` — Đối chiếu `Đông Tứ Mệnh` vs `Tây Tứ Mệnh` (`Bát Trạch`)

Phép `XOR` `3` bit trên `64/64` cặp *Du Niên* có **`0`** lỗi đối xứng; mọi `8/8` Cung Phi đều chia đúng **`4` Cát / `4` Hung (`50,00%`)**, tạo `2` nhóm cố định:

- **Đông Tứ Mệnh** (*Khảm, Ly, Chấn, Tốn*): `4` hướng Cát = **`{Bắc, Đông, Đông Nam, Nam}`**.
- **Tây Tứ Mệnh** (*Càn, Khôn, Cấn, Đoài*): `4` hướng Cát = **`{Đông Bắc, Tây Nam, Tây, Tây Bắc}`**.

### Điểm khí hậu từng cung (trung bình dải `45°` / tại tâm cung)

| Cung (Nhóm) | Phương vị | Hà Nội | Đà Nẵng | TP.HCM | Tải nắng chiều | Gió mát ĐN |
|---|---|---:|---:|---:|---:|---:|
| Tốn (Đông Tứ) | Đông Nam (`135°`) | `86,14` / `90,0` | `86,84` / `90,0` | `87,56` / `90,0` | `0,0` | `100,0` |
| Ly (Đông Tứ) | Nam (`180°`) | `67,31` / `69,9` | `67,31` / `69,9` | `67,31` / `69,9` | `3,3` | `70,7` |
| Chấn (Đông Tứ) | Đông (`90°`) | `66,29` / `66,6` | `71,20` / `71,6` | `76,35` / `76,9` | `0,0` | `70,7` |
| Khảm (Đông Tứ) | Bắc (`0°`) | `40,96` / `41,8` | `45,86` / `46,9` | `51,02` / `52,2` | `0,0` | `0,0` |
| Cấn (Tây Tứ) | Đông Bắc (`45°`) | `40,25` / `36,4` | `47,18` / `43,5` | `54,47` / `51,0` | `0,0` | `0,0` |
| Càn (Tây Tứ) | Tây Bắc (`315°`) | `30,80` / `33,4` | `31,50` / `33,4` | `32,22` / `33,4` | `53,9` | `0,0` |
| Khôn (Tây Tứ) | Tây Nam (`225°`) | `19,85` / `15,4` | `19,85` / `15,4` | `19,85` / `15,4` | `68,9` | `0,0` |
| Đoài (Tây Tứ) | Tây (`270°`) | **`8,34` / `6,7`** | **`8,34` / `6,7`** | **`8,34` / `6,7`** | **`99,5`** | `0,0` |

### Chênh lệch tổng hợp giữa `2` nhóm `180°` hướng *Cát*

| Thành phố | Đông Tứ (TB dải / tâm) | Tây Tứ (TB dải / tâm) | Chênh lệch (Đông − Tây) | Dải đạt *Thuận khí hậu* (`>= 70`) | Tâm đạt `>= 70` (trên `4` cung) |
|---|---:|---:|---:|---:|---:|
| Hà Nội | `65,17` / `67,08` | `24,81` / `22,97` | **`+40,36` / `+44,10`** | **`46,67%` vs `0,00%`** | `1/4` vs `0/4` |
| Đà Nẵng | `67,80` / `69,60` | `26,72` / `24,75` | **`+41,08` / `+44,85`** | **`51,11%` vs `0,00%`** | `2/4` vs `0/4` |
| TP.HCM | `70,56` / `72,25` | `28,72` / `26,62` | **`+41,84` / `+45,62`** | **`57,22%` vs `0,00%`** | `2/4` vs `0/4` |

Kết luận sắc nét: toàn bộ `3` hướng nóng/gió bất lợi nhất trong mô hình (*Tây*, *Tây Nam*, *Tây Bắc*) cộng thêm gió mùa lạnh *Đông Bắc* đều rơi đúng vào tập *Cát* của **Tây Tứ Mệnh** — khiến **`0,00%`** trong `180°` hướng *Cát* của nhóm này đạt chuẩn *Thuận khí hậu* ở cả `3` miền Việt Nam!

---

## 4. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Trong mô hình vật lý tham chiếu, **`Đông Tứ`** vượt **`Tây Tứ`** tới **`+40,36..+41,84` điểm** (dải `45°`) và **`+44,10..+45,62` điểm** (tâm cung); *Tây Tứ* đạt **`0,00%`** *Thuận khí hậu* trên cả `3` vĩ độ | Hiệu chỉnh trọng số gió lạnh và bức xạ mái bằng dữ liệu nhiệt ẩm khí tượng Việt Nam nhiều năm để kiểm độ bền của biên độ chênh `+40` điểm | Áp cứng *"phải quay cửa về hướng Tây/Tây Nam cho hợp Tây Tứ Mệnh"* mà không bổ sung lam chắn nắng, kính cản nhiệt và thông gió chéo |
| Tại cả **`3/3`** thành phố Việt Nam (`< 23,44°N`), đúng ngọ Hạ chí Mặt Trời nằm ở **phía Bắc** (`77,38°–87,59°`) | Khi tư vấn bố trí nhà/căn hộ trên web, hiển thị song song hướng nắng Hạ chí phía Bắc và lời khuyên che nắng chiều `258°` | Nghĩ rằng ở Việt Nam mùa hè chỉ cần che nắng mặt Nam, hoặc coi mô hình chấm tham chiếu này thay thế được phép đo vi khí hậu thực địa |
| Nhóm `64/64` cặp *Du Niên* đối xứng tuyệt đối (`0` lỗi), mỗi cung đều có đúng **`4` Cát / `4` Hung (`50,00%`)** | — | Tưởng rằng `Đông Tứ` và `Tây Tứ` tương đương nhau về chất lượng nắng – gió thực tế ở miền khí hậu nhiệt đới gió mùa Việt Nam |

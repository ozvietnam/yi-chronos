# Chuyên khảo 39 — Kiểm Toán *Cách Cục*, *Thai Nguyên · Cung Mệnh* & Đối Chiếu Hai Bộ Nhận Diện Cách Đặc Biệt

> **Đợt 157 (`TN85–TN86`)** · Kiểm toán toàn bộ **`518.400` bộ Bát Tự hợp lệ** (chuẩn *Ngũ Hổ Độn* và *Ngũ Thử Độn*) trên hai đường ống cốt lõi đang chạy sống cho mọi lá số: **(1)** phân loại *Thập Cách* phổ thông và cách đặc biệt (*Hoá khí*, *Chuyên vượng*, *Tòng*), đối chiếu chéo với bộ định tuyến *Tòng Cách*; **(2)** nạp âm, *Thai nguyên* và *Cung mệnh* so với ước lượng `3.000` lá trong bảng tham chiếu hiện hành. Kèm kiểm định trên trọn **`386` dòng (`219` câu đầu)** *Trích Thiên Tủy* và **`61` lá** *Thiệu Vĩ Hoa* · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN85` — Kiểm toán *Cách cục* và độ lệch giữa hai bộ nhận diện cách đặc biệt

### 1.1. Phân bố chính xác `10` cách phổ thông trên **`518.400` bộ hợp lệ**

| Cách cục phổ thông | Số lá số | Tỷ lệ |
|---|---:|---:|
| *Chính Quan cách* | `58.032` | `11,19%` |
| *Thất Sát cách* | `57.852` | `11,16%` |
| *Chính Tài cách* | `54.324` | `10,48%` |
| *Thiên Tài cách* | `54.324` | `10,48%` |
| *Thực Thần cách* | `53.424` | `10,31%` |
| *Thương Quan cách* | `52.884` | `10,20%` |
| *Chính Ấn cách* | `50.760` | `9,79%` |
| *Thiên Ấn cách* | `50.400` | `9,72%` |
| *Kiến Lộc cách* | `43.200` | `8,33%` |
| *Kình Dương cách* | `43.200` | `8,33%` |

- Hai cách đặc thù *Kiến Lộc* và *Kình Dương* đúng tuyệt đối **`1/12` (`43.200` bộ = `8,33%`)** mỗi loại; `8` cách còn lại **không chia đều** (*Chính Quan* cao hơn *Thiên Ấn* **`1,47` điểm `%`**, tương đương `7.632` bộ, trong khi *Chính Tài* và *Thiên Tài* cân nhau tuyệt đối `54.324` bộ).
- **Gần một nửa toàn bộ lá số chạm quy ước do máy tự chọn (`243.468 / 518.400 = 46,97%`):**
  - Không có nhân nguyên nào thấu can (*«nếu không thấu thì tùy đó mà chọn»*): **`211.644` bộ (`40,83%`)**.
  - Có từ `2` nhân nguyên cùng lộ lên can (sách không nói chọn cái nào trước): **`31.824` bộ (`6,14%`)**, gồm `30.960` bộ lộ thêm `1` can (`5,97%`) và `864` bộ lộ thêm `2` can (`0,17%`).

### 1.2. Phát hiện lớn: hai bộ nhận diện cách đặc biệt gần như **không trùng nhau (`Jaccard = 0,0483`)**

| Phép đo | Số lá số (`518.400` bộ) | Tỷ lệ | Chi tiết theo nhóm |
|---|---:|---:|---|
| Bộ *Cách cục* theo *Thiệu Vĩ Hoa* | **`40.821`** | **`7,87%`** | *Tòng*: `16.728` (`3,23%`) · *Hoá khí*: `16.359` (`3,16%`) · *Chuyên vượng*: `7.734` (`1,49%`) |
| Bộ định tuyến *Tòng Cách* theo *Trích Thiên Tủy* | **`8.965`** | **`1,73%`** | *Tòng Cường*: `4.130` (`0,80%`) · *Tòng Vượng*: `2.524` (`0,49%`) · *Tòng Tài*: `1.199` (`0,23%`) · *Tòng Sát*: `1.112` (`0,21%`) |
| Trùng cả hai bộ | **`2.296`** | **`0,44%`** | Hợp hai bộ: **`47.490` bộ (`9,16%`)** → **`Jaccard = 0,0483` (`4,83%`)** |
| Chỉ bộ *Thiệu Vĩ Hoa* nhận | `38.525` | `7,43%` | Tổng `40.821` ca gấp **`4,55×`** bộ *Trích Thiên Tủy* |
| Chỉ bộ *Trích Thiên Tủy* nhận | `6.669` | `1,29%` | Trong đó `3.315` *Tòng Cường* và `2.017` *Tòng Vượng* bị bộ kia xếp là *cách thường* |

- **Đối chiếu khớp tuyệt đối với Chuyên khảo 36:** bộ định tuyến *Tòng Cách* cho đúng **`8.965` bộ** (`4.130 + 2.524 + 1.199 + 1.112`), khớp `100%` tới từng lá đơn lẻ; khẳng định tương đương `586/586` trên `200` bộ phân tầng và trọn `386` dòng *Trích Thiên Tủy*.
- **Điểm đứt gãy rõ nhất giữa hai trường phái:** nhóm *Tòng* của *Thiệu Vĩ Hoa* (`16.728` bộ) **giao đúng `0` bộ** với cả *Tòng Vượng* (`2.524`) lẫn *Tòng Cường* (`4.130`), vì hai nhánh sau gọi lá cực vượng là *Tòng* trong khi *Thiệu Vĩ Hoa* tách riêng sang *Chuyên vượng* (`7.734`) hoặc để ở *cách thường*.
- Trong `13` tên cách đặc biệt của *Thiệu Vĩ Hoa*, phổ biến nhất là *Cách tòng tài* (`8.538 = 1,65%`) và *Cách hoá thổ* (`4.980 = 0,96%`); hiếm nhất là *Cách gia tường* (`1.174 = 0,23%`) và *Cách viêm thượng* (`1.460 = 0,28%`).
- **Trên `61` lá *Thiệu Vĩ Hoa*:** bộ *Thiệu Vĩ Hoa* gắn `5` lá (`2` *Hoá*, `2` *Tòng*, `1` *Chuyên vượng*), bộ *Tòng Cách* gắn `3` lá (`2` *Tòng Cường*, `1` *Tòng Vượng*), **độ trùng đúng `0/8` (`0,00%`)**!
- **Trên `219` câu đầu *Trích Thiên Tủy*:** `25` lá chỉ bộ *Thiệu Vĩ Hoa* nhận, `10` lá chỉ bộ *Tòng Cách* nhận, `7` lá cả hai cùng nhận (`Jaccard = 7/42 = 0,1667`).

### 1.3. Kiểm định trên `386` dòng & `219` câu đầu *Trích Thiên Tủy* (`0/20` cờ đạt `p < 0,05`)

| Biến kiểm định | `386` dòng (tốt nhóm `1` vs `0`) | `Fisher p` | `219` câu đầu (tốt nhóm `1` vs `0`) | `Fisher p` |
|---|---:|---:|---:|---:|
| Có nhân nguyên thấu can (`thau`) | `135/267` (`50,56%`) vs `65/119` (`54,62%`) | `0,508491` | `88/151` (`58,28%`) vs `43/68` (`63,24%`) | `0,552270` |
| Nhiều nhân nguyên cùng lộ (`cung_lo`) | `10/23` (`43,48%`) vs `190/363` (`52,34%`) | `0,519663` | `7/15` (`46,67%`) vs `124/204` (`60,78%`) | `0,290251` |
| Cách đặc biệt (*Thiệu Vĩ Hoa*) | `30/64` (`46,88%`) vs `170/322` (`52,80%`) | `0,413297` | `19/32` (`59,38%`) vs `112/187` (`59,89%`) | `1,000000` |
| Bộ định tuyến *Tòng Cách* | `19/38` (`50,00%`) vs `181/348` (`52,01%`) | `0,865174` | `11/17` (`64,71%`) vs `120/202` (`59,41%`) | `0,799119` |
| Cả hai bộ cùng nhận cách đặc biệt | `10/20` (`50,00%`) vs `190/366` (`51,91%`) | `1,000000` | `4/7` (`57,14%`) vs `127/212` (`59,91%`) | `1,000000` |
| *Thai nguyên* sinh *Mệnh* năm | `41/79` (`51,90%`) vs `159/307` (`51,79%`) | `1,000000` | `28/48` (`58,33%`) vs `103/171` (`60,23%`) | `0,868222` |
| *Thai nguyên* khắc *Mệnh* năm | `44/83` (`53,01%`) vs `156/303` (`51,49%`) | `0,901402` | `30/49` (`61,22%`) vs `101/170` (`59,41%`) | `0,869725` |
| *Thai nguyên* gặp quý nhân (gộp) | `69/140` (`49,29%`) vs `131/246` (`53,25%`) | `0,460515` | `43/78` (`55,13%`) vs `88/141` (`62,41%`) | `0,315831` |
| *Thai nguyên* quý nhân (tứ trụ thiếu) | `34/66` (`51,52%`) vs `166/320` (`51,88%`) | `1,000000` | `21/32` (`65,62%`) vs `110/187` (`58,82%`) | `0,560028` |
| *Cung mệnh* xung một chi tứ trụ | `48/95` (`50,53%`) vs `152/291` (`52,23%`) | `0,813516` | `33/52` (`63,46%`) vs `98/167` (`58,68%`) | `0,627730` |

Kiểm định `χ²` theo `8` nhóm cách cục phổ thông (*Ấn*, *Lộc*, *Nhận*, *Quan*, *Sát*, *Tài*, *Thực*, *Thương*) cũng hoàn toàn phẳng: **`p = 0,244232`** trên `386` dòng (`37,50%–60,61%`) và **`p = 0,933787`** trên `219` câu đầu (`51,72%–66,67%`).

---

## 2. Kết quả `TN86` — Tỷ lệ nền chính xác `518.400` bộ cho *Thai nguyên* & *Cung mệnh*

| Câu sách điều kiện | Đếm chính xác (`518.400` bộ) | Tỷ lệ chính xác | Ước lượng `3.000` lá trong mã | Sai lệch |
|---|---:|---:|---:|---:|
| *Thai nguyên* sinh *Mệnh* năm | `110.880` | **`21,39%`** | `21,8%` | `−0,41` điểm `%` |
| *Thai nguyên* khắc *Mệnh* năm | `103.680` | **`20,00%`** | `19,3%` | `+0,70` điểm `%` |
| *Thai nguyên* gặp quý nhân (tất cả) | `155.520` | **`30,00%`** | `29,8%` | `+0,20` điểm `%` |
| — trong đó *tứ trụ thực sự không có* | `50.672` | **`9,77%`** | *(chưa tách riêng)* | `20,23%` đã có sẵn |
| *Cung mệnh* xung một chi tứ trụ | `155.400` | **`29,98%`** | `31,3%` | `−1,32` điểm `%` |

- **Định lý phân rã `720` cặp `(năm × tháng)` nạp âm:** ba nhánh *Thai nguyên khắc Mệnh*, *Mệnh khắc Thai nguyên* và *tỷ hòa* đều bằng đúng **`144/720` (`20,00%`)**. Riêng cặp sinh lệch đúng `±10` ô: *Thai nguyên* sinh *Mệnh* chiếm **`154/720` (`21,39%`)**, còn *Mệnh* sinh *Thai nguyên* chiếm **`134/720` (`18,61%`)** do bước nhảy của phép lấy *Thai nguyên* trên vòng `60` Hoa Giáp (`30` cặp nạp âm).
- **Đối xứng tuyệt đối của `12` *Cung mệnh*:** cả `12` chi (*Tý* đến *Hợi*) đều nhận đúng **`43.200 / 518.400` bộ (`8,33% = 1/12`)**.
- **Lưu ý hiển thị quan trọng:** câu *«trong Tứ trụ không có quý nhân nhưng địa chi thai nguyên gặp quý nhân»* thực chất chỉ đúng cho **`9,77%`** lá số (`50.672` bộ); `20,23%` lá còn lại đã có sẵn *Thiên Ất Quý Nhân* trong bốn trụ nên nếu gộp chung hiện `30,00%` (mã đang ghi `29,8%`) sẽ phóng đại gấp **`3,07×`** tỷ lệ ca đúng nghĩa câu sách.

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Trên **`518.400` bộ**, hai bộ nhận diện cách đặc biệt đang chạy sống chỉ đạt **`Jaccard = 0,0483`** (`2.296 / 47.490`); trên `61` lá *Thiệu Vĩ Hoa* độ trùng là **`0/8`**. | Nên ghi rõ nguồn trường phái bên cạnh nhãn cách đặc biệt trên giao diện để người xem không ngạc nhiên khi hai mục cùng trang gọi khác nhau. | Coi *«cách đặc biệt»* là một khái niệm duy nhất thống nhất giữa các sách — thực tế *Thiệu Vĩ Hoa* nhận `7,87%` còn định tuyến *Trích Thiên Tủy* nhận `1,73%`. |
| **`46,97%`** lá số (`243.468/518.400`) rơi vào chỗ sách để ngỏ (*không thấu* `40,83%` + *cùng lộ* `6,14%`); **`0/20`** phép cờ và **`0/2`** phép `χ²` nhóm cách đạt `p < 0,05` trên *Trích Thiên Tủy*. | Cập nhật `4` hằng tỷ lệ ước lượng `3.000` lá trong mô-đun nạp âm · cung mệnh sang số chính xác `518.400` bộ và tách rõ `9,77%` vs `30,00%`. | Đọc con số `29,8%` của quý nhân *Thai nguyên* như thể `29,8%` lá số đều thiếu quý nhân trong bốn trụ — thực tế chỉ **`9,77%`** thỏa cả hai vế. |

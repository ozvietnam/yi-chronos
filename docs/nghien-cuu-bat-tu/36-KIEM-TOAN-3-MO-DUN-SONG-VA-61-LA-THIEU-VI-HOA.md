# Chuyên khảo 36 — Kiểm Toán `3` Mô-Đun Sống Trên `518.400` Bộ, Lỗi Chính Tả `"Tỉ Kiên"` & Đối Chiếu `61` Lá *Thiệu Vĩ Hoa*

> **Đợt 150 (`TN79–TN80`)** · Kiểm toán định lượng **`3` mô-đun đang chạy sống** trên sản phẩm (`tong_cach_route`, `vuong_suy_dao_nghich`, `nu_menh`) qua quét chính xác toàn bộ **`518.400` bộ Bát Tự hợp lệ** (kèm mẫu `2.000` lá dùng phép tính độ vượng thật), đối chiếu trọn **`61` lá *Thiệu Vĩ Hoa*** (`40 + 15 + 6`) giữa *Phù ức*, *Cách đọc thứ 2*, `BANG_DIEU_HAU` (`120` ô) và *Cùng Thông Bảo Giám* (`101` ô), và kiểm định *Tòng cách* / *Vượng–Suy Điên Đảo* trên `386` / `219` dòng *Trích Thiên Tủy* · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · **Không sửa mã sản phẩm trong đợt nghiên cứu này**.

---

## 1. Kết quả `TN79` — Kiểm toán `3` mô-đun sống trên toàn bộ **`518.400` bộ hợp lệ**

### 1.1. Phát hiện lỗi thật đang chạy sống ở `nu_menh` (`"Tỉ Kiên"` vs `"Tỷ Kiên"`)

- Hàm `thap_than_of` phát ra đúng `4` nhãn: **`"Tỷ Kiên"`** (chữ `y`), `"Kiếp Tài"`, `"Thiên Ấn"`, `"Chính Ấn"`.
- Thế nhưng bộ đếm của `nu_menh` lại tra **`"Tỉ Kiên"`** (chữ `i`), `"Tỉ Kiếp"` và `"Kiêu Thần"` — cả **`3` khóa này luôn bằng `0`** trên mọi lá số!
- Hệ quả trực tiếp trên toàn bộ **`518.400` bộ hợp lệ**:

| Quy tắc `nu_menh` (`518.400` bộ chính xác) | Số bộ khớp | Tỷ lệ | Ghi chú kiểm toán |
|---|---:|---:|---|
| *Quan sát vô căn* (`< 0,5`) | `23.942` | `4,62%` | Mức báo hiếm thật |
| *Thương quan khắc Quan* | `12.817` | `2,47%` | Hiếm thật |
| ***Quan–Ấn cân bằng*** | **`178.018`** | **`34,34%`** | Rất đại trà (~`1/3` bộ — cần ghim nền chống `Barnum`) |
| *Thực thương + Tỉ kiếp + Tài* (**mã cũ bị lỗi `"Tỉ Kiên"`**) | **`13.898`** | **`2,68%`** | Đang chạy sống trên sản phẩm |
| *Thực thương + Tỷ kiếp + Tài* (**sau khi sửa sang `"Tỷ Kiên"`**) | **`50.009`** | **`9,65%`** | **Bỏ sót `36.111` bộ (`72,21%` số ca đúng!)** |

- Trên mẫu **`2.000` bộ ngẫu nhiên** có tính `tinh_do_vuong` thật: *tài giải Ấn khắc* (`nhieu_con`) chiếm **`22,50%`** (`450/2.000`), *Ấn trọng Thực Thương khinh* (`it_con`) **`8,80%`**, *Quan quá vượng thân nhược* **`5,20%`**, *nhược có Ấn không Thực* **`4,50%`**, *nhược Thực Thương vượng không Ấn* **`2,15%`**. *(Đã cập nhật sau Đợt 151 sửa `"Tỉ Kiên"` → `"Tỷ Kiên"`: `thuc_thuong_ti_kiep_tai` tăng từ `48/2.000 = 2,40%` lên **`201/2.000 = 10,05%`**, sát mức lý thuyết `9,65%` trên `518.400` bộ; ngoài `phong_luu`, lỗi cũ cũng ảnh hưởng trường tóm tắt `counts.ti_kiep`.)*

### 1.2. Tuyến *Tòng cách* (`tong_cach_route`, `518.400` bộ)

| Nhánh *Tòng* (`518.400` bộ) | Số bộ | Tỷ lệ |
|---|---:|---:|
| *Tòng cường* | `4.130` | `0,80%` |
| *Tòng vượng* | `2.524` | `0,49%` |
| *Tòng tài* | `1.199` | `0,23%` |
| *Tòng sát* | `1.112` | `0,21%` |
| **Tổng cộng (`is_tong = True`)** | **`8.965`** | **`1,73%`** |

- Do trong bảng điểm gốc của `thong_can`, mức điểm nhỏ nhất khác `0` là **`1,5`** (*Kho Mộ* / chi cùng hành), điều kiện `dm_too_weak` (`score < 1,5`) thực chất **trùng khít `score == 0,0` (vô căn hoàn toàn)**.

### 1.3. Mô-đun *Vượng–Suy Điên Đảo* (`vuong_suy_dao_nghich`, `518.400` bộ)

| Trạng thái cực đoan (`visible 1,0 + hidden 0,3`) | Số bộ | Tỷ lệ |
|---|---:|---:|
| *Thái vượng* (`support >= 65% & dm >= 35%`) | `29.716` | `5,73%` |
| *Thái suy* (`support <= 18%`) | `11.763` | `2,27%` |
| *Cực vượng* (`support >= 80% & dm >= 35%`) | `4.401` | `0,85%` |
| *Cực suy* (`support <= 10%`) | `776` | `0,15%` |
| **Tổng cộng kích hoạt** | **`46.656`** | **`9,00%`** |

- **Mâu thuẫn `3` bộ ngưỡng trong cùng một tệp:** chú thích đầu tệp ghi `>=40% / >=50% / <=10% / <=5%`, mã thực thi lại kiểm `support>=65% & dm>=35% / support>=80% / <=18% / <=10%`, còn nhãn hiển thị cho khách lại in **`">=50%"` và `">=75%"`**! Cần đồng bộ về đúng một chuẩn duy nhất trong một bản vá kỹ thuật riêng.

---

## 2. Kết quả `TN80` — Đối chiếu `61` lá *Thiệu Vĩ Hoa* & `386` / `219` dòng *Trích Thiên Tủy*

### 2.1. Trọn **`61` lá *Thiệu Vĩ Hoa*** (`40` mục Dụng thần + `15` Ch. 13 + `6` Ch. 23)

| Nhóm lá | `N` | Khớp *vượng/nhược* | *Phù ức* C1 trúng (dính kỵ) | `C1` hoặc `C2` | *Điều hầu* `120` ô trúng (dính kỵ) | Ngược *Phù ức* (`DH`) | *CTBG* `101` ô trúng (dính kỵ) | Ngược *Phù ức* (`CTBG`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Ch. 5 (`tr. 397–431`) | `40` | `21/29` (`72,41%`) | `17/40` (`42,50%`) · kỵ `7` (`17,50%`) | `31/40` (`77,50%`) | `22/40` (`55,00%`) · kỵ `3` (`7,50%`) | `15/40` (`37,50%`) | `15/37` (`40,54%`) · kỵ `9` (`24,32%`) | `19/37` (`51,35%`) |
| Ch. 13 (`tr. 181–198`) | `15` | `11/15` (`73,33%`) | `6/15` (`40,00%`) · kỵ `1` (`6,67%`) | `9/15` (`60,00%`) | `5/15` (`33,33%`) · kỵ `0` (`0,00%`) | `8/15` (`53,33%`) | `3/12` (`25,00%`) · kỵ `2` (`16,67%`) | `8/12` (`66,67%`) |
| Ch. 23 (`tr. 583–629`) | `6` | `6/6` (`100,00%`) | `2/6` (`33,33%`) · kỵ `0` (`0,00%`) | `2/6` (`33,33%`) | `4/6` (`66,67%`) · kỵ `0` (`0,00%`) | `3/6` (`50,00%`) | `0/5` (`0,00%`) · kỵ `0` (`0,00%`) | `3/5` (`60,00%`) |
| **Gộp cả `61` lá** | **`61`** | **`38/50` (`76,00%`)** | **`25/61` (`40,98%`) · kỵ `8` (`13,11%`)** | **`42/61` (`68,85%`)** | **`31/61` (`50,82%`) · kỵ `3` (`4,92%`)** | **`26/61` (`42,62%`)** | **`18/54` (`33,33%`) · kỵ `11` (`20,37%`)** | **`30/54` (`55,56%`)** |

*(Ghi chú kỹ thuật minh bạch: ở bảng này, hàm `danh_gia_nhat_chu` chạy thuần từ `4` trụ không kèm số ngày chính xác tới tiết khí nên `vn_match` ở Ch. 5 ghi `21/29` thay vì `20/30` khi lập đủ ngày giờ sinh; hợp của `C1 + C2 + DH1` phủ tới `52/61 = 85,25%` một phần vì thử tới `3` hành ứng viên trên `5` hành = mức bao phủ ngẫu nhiên rất cao! Trên `61` lá, `tong_cach_route` kích hoạt `3` lá, `vuong_suy_dao_nghich` kích hoạt `8` lá.)*

Đáng chú ý: bảng gốc **`CTBG` (`101` ô)** khi lấy cứng can đầu chỉ trùng **`18/54` (`33,33%`)**, đụng kỵ thần tới **`11/54` (`20,37%`)** — cao gấp **`4,14×`** so với bảng `BANG_DIEU_HAU` (`3/61 = 4,92%`) — và ngược phe *Phù ức* tới **`30/54` (`55,56%`)**!

### 2.2. Kiểm định *Tòng cách* & *Vượng–Suy Điên Đảo* trên *Trích Thiên Tủy* (`386` / `219` dòng)

- **Thiên lệch chọn mẫu cực đoan trong sách cổ:** trên `219` lá *Trích Thiên Tủy*, tuyến *Tòng cách* kích hoạt **`17/219` (`7,76%`)** — gấp **`4,49×`** tỷ lệ nền `1,73%`; *Vượng–Suy Điên Đảo* kích hoạt **`32/219` (`14,61%`)** — gấp **`1,62×`** tỷ lệ nền `9,00%`.
- **Cảnh báo bắt buộc về rò rỉ trong mẫu (*in-sample*):** cả hai mô-đun này vốn được **thiết kế và hiệu chỉnh trực tiếp từ chính các ví dụ Chương 17 của *Trích Thiên Tủy***, nên mọi kết quả dưới đây **chỉ phản ánh độ khớp trong mẫu trên sách cổ**, tuyệt đối **không** phải bằng chứng dự đoán ngoài mẫu!

| Mô-đun / Tập *TTT* | Số dòng (số lá) | Khớp hành đề xuất → tốt | Không khớp → tốt | Chênh lệch | `Fisher p` thô |
|---|---:|---:|---:|---:|---:|
| *Tòng cách* · `386` dòng | `38` (`17` lá) | `15/18` (`83,33%`) | `4/20` (`20,00%`) | `+63,33` điểm `%` | `0,000234` |
| *Tòng cách* · `219` câu đầu | `17` (`17` lá) | `11/14` (`78,57%`) | `0/3` (`0,00%`) | `+78,57` điểm `%` | `0,029412` |
| *Vượng–Suy Điên Đảo* · `386` dòng | `70` (`32` lá) | `17/20` (`85,00%`) | `19/50` (`38,00%`) | `+47,00` điểm `%` | `0,000463` |
| ***Vượng–Suy Điên Đảo* · `219` câu đầu** | `32` (`32` lá) | `9/11` (`81,82%`) | `11/21` (`52,38%`) | `+29,44` điểm `%` | **`0,138850`** |

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Lỗi sai dấu **`"Tỉ Kiên"` thay vì `"Tỷ Kiên"`** ở mô-đun `nu_menh` bỏ rơi **`36.111/50.009` (`72,21%`)** ca khớp `phong_luu` trên `518.400` bộ; **`3` khóa chết (`"Tỉ Kiên"`, `"Tỉ Kiếp"`, `"Kiêu Thần"`)** luôn bằng `0` | Mở PR sửa lỗi kỹ thuật riêng: **(1)** sửa `"Tỷ Kiên"` (và bỏ khóa chết `"Tỉ Kiếp"`, `"Kiêu Thần"`) ở `nu_menh`; **(2)** đồng bộ `3` bộ ngưỡng mâu thuẫn ở `vuong_suy_dao_nghich` về đúng `1` nguồn duy nhất | Nghĩ nhãn *«Quan–Ấn cân bằng»* (`34,34%`) hay *«tài giải Ấn khắc»* (`22,50%`) là tín hiệu hiếm — thực chất xuất hiện ở **`1/3` đến `1/4`** tổng số lá số |
| Trên `518.400` bộ, `tong_cach_route` kích hoạt **`1,73%`** (`8.965` bộ) và `vuong_suy_dao_nghich` kích hoạt **`9,00%`** (`46.656` bộ); *TTT* tập trung mẫu cực đoan gấp **`4,49×`** và **`1,62×`** tỷ lệ nền | Kiểm định *Tòng cách* & *Vượng–Suy Điên Đảo* trên tập dữ liệu hoàn toàn **ngoài** Chương 17 *Trích Thiên Tủy* trước khi coi là quy luật phổ quát | Lấy độ khớp `75%–85%` của *Tòng cách* / *Vượng–Suy Điên Đảo* trên chính *Trích Thiên Tủy* làm bằng chứng dự đoán ngoài mẫu (`219` câu đầu *Vượng–Suy Điên Đảo* còn `p = 0,138850`) |
| Trên trọn **`61` lá *Thiệu Vĩ Hoa***, bảng gốc **`CTBG` (`101` ô)** lấy cứng can đầu chỉ trúng **`18/54` (`33,33%`)**, đụng kỵ thần **`20,37%`** (gấp `4,14×` bảng `BANG_DIEU_HAU` `4,92%`) và ngược *Phù ức* **`55,56%`** | Đưa các phát hiện Chuyên khảo 36 vào bản tổng tập `v14.0` sau khi khép các bản vá kỹ thuật riêng | Xem con số gộp `C1 + C2 + DH1 = 52/61 (85,25%)` là "máy chính xác `85%`" khi thực chất đang chọn `3` hành trong `5` hành (độ bao phủ ngẫu nhiên vốn rất cao) |

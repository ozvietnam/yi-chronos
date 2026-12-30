# 39. Giải Phẫu Toán Học *Chiếu Đởm Kinh* (`18` Phi Tinh / `19` Sao An), Bảng `10` Cung (`203` Câu) & `36` Hình Mẫu *Thiên Quan*

Chuyên khảo này vét cạn (`exhaustive sweep`) đủ **`17.280` tổ hợp *Chiếu Đởm Kinh*** (`60` can chi năm × `12` tháng × `12` giờ × `2` giới) × `30` ngày = **`518.400` lá số** bằng chính `cast_chieu_dom_kinh()`, đồng thời kiểm toán vệ sinh hai tệp dữ liệu `chieu_dom_kinh_12cung_x_18sao.json` (`10` cung / `203` câu) và `thien_quan_36_archetypes.json` (`36 = 12 × 3`).

Mọi số liệu trích trực tiếp từ [`so-lieu-dot-75-cdk-18sao-518k.json`](so-lieu-dot-75-cdk-18sao-518k.json), tái lập `100%` bằng `scripts/tu_vi_lab/kiem_chung_dot_75_cdk_18sao_518k.py` (**`0,18 s`**, đối chứng chéo **`0 / 300` sai lệch** công thức `mod 12` ngẫu nhiên hạt giống `20261231`).

> Lưu ý cách đọc: đây là **tính chất đại số tất định** của hệ *Chiếu Đởm Kinh* tách riêng khỏi hệ `14` chính tinh (*Tử Vi Đẩu Số*). Không đánh đồng hai hệ và không phán định số phận cứng — giữ thái độ tôn trọng di sản cổ nhân.

---

## 1. Đối chiếu `18` Phi Tinh và `19` sao an trong mã nguồn

| Hạng mục | Số lượng | Chi tiết |
| --- | ---: | --- |
| Số sao do `cast_chieu_dom_kinh()` trả về | **`19`** | `12` nhóm A + `4` nhóm B + `Hình` + `Khốc` + `Diêu` |
| Số Phi Tinh chuẩn (`chieu_dom_kinh_18_phi_tinh.json`) | **`18`** | `9` Dương (`Tử, Văn, Phúc, Lộc, Ấn, Thọ, Trượng, Khố, Diêu`) + `9` Âm (`Quý, Hồng, Dị, Mao, Hư, Quán, Hình, Nhận, Khốc`) |
| Sao dư ngoài luật khớp cực | **`1`** | **`Không`** (Thiên Không — an trong nhóm A nhưng ngoài `18` cực âm/dương) |
| Biệt danh đã đối chiếu | `Loan = Hồng` | Cùng một sao *Hồng Loan*, cực Âm / Kim |
| Sao thiếu danh sách `an_position_mieu` | **`1`** | **`tu`** (`Tử` chỉ ghi `an_position: "Tý (default)"`, nên `mieu_hit = 0`) |

---

## 2. Phân bố đều & các bất biến khóa cứng theo `mod 12`

- **Phân bố đều tuyệt đối:** cả **`19` sao** và cung **`Mệnh`** đều xuất hiện đúng **`43.200` lần** ở mỗi trong `12` địa chi (`1/12 = 8,3333%`).
- **Khóa bước `-1` (`11 mod 12`):** toàn bộ `11` cặp liền kề nhóm A (`Hư−Tử`, `Quý−Hư`, …, `Lộc−Phúc`) và `3` cặp liền kề nhóm B (`Dị−Trượng`, `Mao−Dị`, `Nhận−Mao`) đều cố định bằng **`11 mod 12`** trên `518.400 / 518.400` lá.
- **Khóa `Hình–Diêu–Trượng` theo tháng sinh:**
  - `(Diêu − Hình) ≡ 4 (mod 12)` cố định `100%` (từ `Sửu` và `Dậu` cùng đi thuận theo tháng).
  - `(Hình + Trượng) ≡ 9 (mod 12)` cố định `100%` (vì `Hình` đi thuận từ `Dậu`, `Trượng` đi nghịch từ `Tý`).
- **Va chạm `Khốc`:**
  - `Khốc == Tử` xảy ra ở **`86.400 / 518.400` (`16,6667%`)** — đúng **`2`** chi năm là **`Mão`** (cùng tọa `Tuất`) và **`Dậu`** (cùng tọa `Thìn`), gấp đôi kỳ vọng ngẫu nhiên `1/12`.
  - `Khốc == Mệnh`: **`43.200 / 518.400` (`8,3333%`)**.
- **Đảo chiều Đại Hạn `100%`:** vì `STEM_POLARITY_CDK` đảo âm/dương của cả `10` thiên can (`Giáp, Bính, Mậu, Canh, Nhâm = âm`), **`518.400 / 518.400` (`100,0%`)** lá số chạy ngược chiều so với phép chính thống. Ngoài ra `an_dai_han_cdk()` hiện luôn khởi từ `menh_branch`, trong khi lời chú gốc `r010` ghi âm nam / dương nữ khởi từ cung `Thân` (chưa an `Thân` riêng).

---

## 3. Định lý đóng về số sao khớp cực (`Dương–Dương` / `Âm–Âm`)

Dù từng sao đều khớp cực đúng **`50,0%` (`259.200` lá)** khi xét lẻ, tổng số sao khớp cực `S` trong `18` Phi Tinh **KHÔNG hề phân bố nhị thức** quanh `9`:

```text
S(chi năm, tháng âm) = 6 + 4 · [chi năm ∈ {Tý, Dần, Thìn, Ngọ, Thân, Tuất}] + 2 · [tháng lẻ]
```

| Số sao khớp cực `S / 18` | Số lá (`518.400`) | Tỉ lệ (`%`) | Tổ hợp sinh ra |
| --- | ---: | ---: | --- |
| **`6`** | `129.600` | **`25,0%`** | Năm âm chi (`4` nhóm A + `0` Khốc) + tháng chẵn (`1` nhóm B + `1` Hình/Diêu) |
| **`8`** | `129.600` | **`25,0%`** | Năm âm chi (`4`) + tháng lẻ (`4`) |
| **`10`** | `129.600` | **`25,0%`** | Năm dương chi (`8`) + tháng chẵn (`2`) |
| **`12`** | `129.600` | **`25,0%`** | Năm dương chi (`8`) + tháng lẻ (`4`) |
| `0..5`, `13..18` và mọi số lẻ | **`0`** | **`0,0%`** | Bất khả về mặt đồng dư `mod 2` |

- Nhóm **`9` sao Dương**: chỉ nhận **`4` hoặc `5`** (`259.200` lá mỗi mức = `50%`).
- Nhóm **`9` sao Âm**: nhận **`2, 4, 5, 7`** (`129.600` lá mỗi mức = `25%`).
- Trung bình toán học đúng bằng **`9,0`**. Khi gộp điều kiện miễn trừ miếu (`khớp cực HOẶC an_position_mieu`), tỉ lệ dao động mạnh theo sao:
  - Thấp nhất **`50,0%` (`259.200`)**: **`Tử`** (chưa khai danh sách miếu) và **`Văn`** (cả `3` cung miếu `Dần, Ngọ, Tuất` đều là cung Dương nên nằm trọn trong tập khớp cực!).
  - Cao nhất **`75,0%` (`388.800`)**: **`Hình`**, **`Khố`**, **`Mao`**, **`Nhận`** (`3` trên `4` lá).

---

## 4. Kiểm toán vệ sinh `10` cung (`203` câu) & `36` hình mẫu *Thiên Quan*

### 4.1. `chieu_dom_kinh_12cung_x_18sao.json` (`p279..p286`)
- Có **`10` cung / `203` câu**, **`0` câu rỗng `hv`/`lg`**, **`0` trùng khóa đầy đủ `(cung, trang, line_id)`**.
- Thiếu **`3`** cung chuẩn: **`Mệnh`**, **`Tài Bạch`**, **`Phụ Mẫu`**; có **`1`** tên ngoài chuẩn `12` cung: **`Tướng Mạo`** (`38` câu — nhiều nhất; bản dịch `p286 r001/r005` chú là *Cung Tướng Mạo (Phụ Mẫu)* nên thực chất thay tên `Phụ Mẫu`; ít nhất: `Điền Trạch` `6` câu).
- **`203 / 203` (`100%`)** dòng mắc lỗi lặp tiền tố `line_id` dạng `r004-r004-l001`.
- Có **`17`** `line_id` lặp trong cùng một cung (khác trang): `Huynh Đệ` (`10`), `Tướng Mạo` (`7`), và **`8`** dòng `hv` dư (thuộc `5` tiêu đề/khẩu ngữ lặp như `'Ca viết:'`, `'Thi viết:'`, không phải `8` câu luận trùng nhau).

### 4.2. `thien_quan_36_archetypes.json` (`p268..p271`)
- Đủ **`36 / 36`** cặp `(giờ × khắc)` (`12 × 3`), **`0`** mục trống `summary_vi` (lưu ý bản ghi `Thìn`/`thượng` là chuỗi giữ chỗ chờ đọc thêm `r007+`).
- Phân bố `khac_phu_mau`: **`11`** `tiên_khắc_mẫu`, **`11`** `tiên_khắc_phụ`, **`11`** `vô_khắc_phá`, và **`3`** nhãn dị biệt cần soát lại khi đối chiếu ảnh gốc (`""`: `1` — thực tế thiếu hẳn khóa `khac_phu_mau` ở `Thìn`/`thượng`, `"(không rõ — bất đắc lực)"`: `1`, `"tiên_khắc_vô (= mẹ?)"`: `1`).

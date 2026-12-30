# Chuyên khảo 45 — Kiểm toán `Hóa Kỵ` (`hoa_ky.py × 3` bảng độ sáng), `Thân cư` và bẫy tỷ lệ nền vòng đời (`vong_doi.py`)

> **Thời gian chạy:** **`0,99 s`** trên toàn bộ **`518.400`** lá số (`60` Hoa Giáp × `12` tháng × `30` ngày × `12` giờ × `2` giới), **`5.184.000`** lượt `lá × can lưu niên`, và chu kỳ chính xác **`36 × 36 = 1.296`** cặp `(năm sinh, năm xem)` của `vong_doi.py`.
> **Đối chứng trực tiếp:** `mieu_vuong_ham.level_at()` khớp `do_sang_tan_bien.json` `0` sai lệch; `120` lá đối chứng `hoa_ky.o_la_goc()` / `o_van_han()` đạt **`0` sai lệch** (`cross_check: {charts: 120, mismatches: 0}`).
> **Số liệu gốc:** [`so-lieu-dot-89-hoaky-thancu-vongdoi-518k.json`](so-lieu-dot-89-hoaky-thancu-vongdoi-518k.json) · **Kịch bản:** [`kiem_chung_dot_89_hoaky_thancu_vongdoi_518k.py`](../../scripts/tu_vi_lab/kiem_chung_dot_89_hoaky_thancu_vongdoi_518k.py).
> **Tinh thần đọc cổ tịch:** *Mọi tỷ lệ là tần suất nền (`base rate`) để hiểu bối cảnh xác suất và độ lệch giữa các sách, không dùng để phán định số phận.*

---

## 1. Kiểm toán `engine/tu_vi/hoa_ky.py` — nhánh mã chết, lệch bảng độ sáng và câu `Đinh/Tân`

### 1.1. Hai nơi gọi trực tiếp đều không truyền `hanh_menh` (`0 / 518.400` chạy thật)
- Hàm `o_la_goc(sao, chi, hanh_menh=None)` định nghĩa nhánh `Liêm Trinh` hóa `Kỵ` tại `Hợi` + mệnh `Thủy` (**`576 / 518.400 = 0,1111%`** trên lý thuyết nếu truyền `Cục` Thủy làm hành mệnh).
- Tuy nhiên cả hai nơi gọi sống — `engine/tu_vi/highlights.py:74` và `engine/tu_vi/duyen.py:131` — **đều bỏ trống `hanh_menh`**, nên nhánh này không bao giờ kích hoạt trên đường chạy khách (`0 / 518.400`).

### 1.2. Dùng bảng `Tân Biên` để chấm câu trích từ `«Toàn Thư» quyển 2, tr. 124`

| Kết quả `o_la_goc()` (`518.400` lá, bảng Tứ Hóa mặc định) | **`Toàn Thư Hán`** | **`Tân Biên`** *(mặc định của máy)* | **`Trung Châu`** |
| :--- | :---: | :---: | :---: |
| `nhe_cho_sang` (`Thái Dương` Dần–Ngọ, `Thái Âm` Dậu–Tý) | `41.472` (`8,0000%`) | `41.472` (`8,0000%`) | `41.472` (`8,0000%`) |
| **`nang_ham`** (`sao ∈ CHO_SANG` và độ sáng = `hãm`) | **`27.072` (`5,2222%`)** | **`40.896` (`7,8889%`)** | **`31.392` (`6,0556%`)** |
| `nhe_liem_hoi_thuy` *(lý thuyết khi truyền `hanh_menh`)* | `576` (`0,1111%`) | `576` (`0,1111%`) | `576` (`0,1111%`) |
| `none` (không nêu đích danh) | `449.280` (`86,6667%`) | `435.456` (`84,0000%`) | `444.960` (`85,8333%`) |

- **Lệch `Tân Biên` vs `Toàn Thư Hán`:** **`13.824 / 518.400 = 2,6667%`** — toàn bộ đều là `TB = nang_ham` còn `TT = none`: `Thái Dương@Tuất` (`4.320`), `Thái Dương@Thân` (`3.456`), `Thái Âm@Ngọ` (`3.456`), `Thái Dương@Dậu` (`2.592`).
- **Lệch `Tân Biên` vs `Trung Châu`:** **`21.024 / 518.400 = 4,0556%`**.
- **Vận hạn `o_van_han()` (*"Kỵ tinh nhập miếu phản vi giai"*, `5.184.000` lượt `lá × can`):**
  - `Tân Biên`: **`905.472` (`17,4667%`)**
  - `Toàn Thư Hán`: **`1.002.240` (`19,3333%`)**
  - `Trung Châu`: **`1.226.880` (`23,6667%`)** — chênh **`6,20` điểm phần trăm** (`+321.408` lượt so với `Tân Biên`)!
- **Đối chiếu `5` phái Tứ Hóa:** duy nhất can **`Canh`** chia rẽ `Hóa Kỵ` (`Thiên Đồng` ở `mac_dinh`, `toan_thu_ban_dich`, `trung_chau` vs `Thái Âm` ở `toan_thu_gian_the`, `thien_luong`).
- **Câu lạ `Đinh / Tân` trong *Toàn Thư* Q2 (`hoa_ky.py:7`):** trong `data/tu_dien_co_nguon/tu_hoa_theo_sach.json`, **`0 / 21` sách** chép `Đinh → Thiên Đồng Kỵ` và **`0 / 20` sách** chép `Tân → Cự Môn Kỵ` — xác nhận quyết định không suy diễn thêm của tác giả là đúng đắn.

---

## 2. `Thân cư` (`than_cu.py`) và độ phủ `wiki.sqlite3`

Trên toàn bộ `518.400` lá số, `Thân cư` chia **đều tuyệt đối** vào `6` cung (`Mệnh`, `Phúc Đức`, `Quan Lộc`, `Thiên Di`, `Tài Bạch`, `Phu Thê`), mỗi cung đúng **`86.400` lá (`16,6667%` = `1/6`)**, và tỷ lệ cung `Thân` bị `Vô Chính Diệu` cũng đều tuyệt đối **`14.304 / 86.400 = 16,5556%`** (độc lập với vị trí `Thân cư`).

Độ phủ mục đã duyệt (`founder_verified = 1`, mở chỉ-đọc `?mode=ro`) theo đúng bộ lọc `question_text LIKE '%<key>%'`:
- `Quan Lộc`: **`7`** · `Phúc Đức`: **`6`** · `Thiên Di`: **`6`** · `Phu Thê`: **`5`** · **`Mệnh`: `1`** · **`Tài Bạch`: `1`**.
- *Nhận xét sản phẩm:* hai cung hay được người đọc quan tâm nhất (`Thân cư Mệnh`, `Thân cư Tài Bạch`) hiện chỉ có `1` mục nguồn đã duyệt — đáng ưu tiên bổ sung trích dẫn cổ tịch ở đợt dữ liệu sau.

---

## 3. Bẫy tỷ lệ nền dân gian trong `engine/tu_vi/vong_doi.py` (`lcm(12, 9) = 36`)

Chu kỳ đầy đủ của `(chi năm sinh, chi năm xem, tuổi mụ mod 9)` là **`36 × 36 = 1.296`** cặp năm (`1960–1995 × 2027–2062`):

| Chỉ số `tin_hieu_nam_xem()` | **Nam** (`1.296` cặp) | **Nữ** (`1.296` cặp) |
| :--- | :---: | :---: |
| **`≥ 1` tín hiệu `"luu_y"`** | `468` (**`36,1111%`**) | **`852` (`65,7407%`)** *(~2/3)* |
| `0` tín hiệu `"luu_y"` | `828` (`63,8889%`) | `444` (`34,2593%`) |
| `1` tín hiệu `"luu_y"` | `396` (`30,5556%`) | `612` (`47,2222%`) |
| `2` tín hiệu `"luu_y"` | `72` (`5,5556%`) | `216` (`16,6667%`) |
| `3` tín hiệu `"luu_y"` | `0` (`0,0000%`) | `24` (`1,8519%`) |
| `tam_tai` (`3/12`) | `324` (`25,0000%`) | `324` (`25,0000%`) |
| `kim_lau` (`4/9`, chỉ gắn cho nữ ở mã) | `0` (`0,0000%`) | `576` (`44,4444%`) |
| `nam_tuoi` (`1/12`) / `xung_thai_tue` (`1/12`) | `108` / `108` (`8,3333%`) | `108` / `108` (`8,3333%`) |
| **Vừa `hop_thai_tue` (tích cực) vừa `tam_tai` (lưu ý)** | **`72` (`5,5556%`)** | **`72` (`5,5556%`)** |

- **Lưu ý bẫy tâm lý:** Xác suất một phụ nữ ngẫu nhiên trong một năm ngẫu nhiên bị bật ít nhất `1` cảnh báo `"luu_y"` đã là **`65,7407%`** (gần `2` trên `3` năm — thấp nhẹ hơn phép nhân độc lập `67,59%` do ràng buộc `mod 3`). Vì vậy lời nhắc cần giữ giọng tham khảo trung lập, kèm tỷ lệ nền, tránh tạo cảm giác *"sao năm nào cũng xấu"*.
- **Va chạm tín hiệu:** `72 / 1.296` (**`5,5556%`**, xảy ra đúng ở các năm tứ mộ `Thìn, Tuất, Sửu, Mùi`) đồng thời trả cả `hop_thai_tue` (`tich_cuc`) lẫn `tam_tai` (`luu_y`).

---

## 4. Giới hạn phép kiểm

- Kết quả `hoa_ky.py` dùng `Cục` (song ánh Ngũ hành bản mệnh `Nạp Âm` theo công thức lịch) làm `hanh_menh` lý thuyết để đo `576` ca `Liêm Trinh@Hợi`; không sửa `highlights.py`/`duyen.py` trong đợt nghiên cứu này.
- Độ phủ `wiki.sqlite3` là ảnh chụp thời điểm chạy (`?mode=ro`); khi CI không có `wiki.sqlite3`, bài kiểm chỉ so sánh phần tất định trên `518.400` lá số.

# Chuyên khảo 64 — Kiểm toán `interpretation`, `cung_reading` và `deep_cung` trên `518.400` lá số

> **Phạm vi:** Đo vét cạn chính xác (*exact exhaustive enumeration*) `518.400` lá số hợp lệ (`12` tháng × `30` ngày × `12` giờ × `60` hoa giáp năm × `2` giới) cho `engine/tu_vi/interpretation.py`, đo bẫy khớp chuỗi con trên bản dịch Q3 hiện có cho `engine/tu_vi/cung_reading.py`, và kiểm toán tĩnh bộ lọc an toàn trong `engine/tu_vi/deep_cung.py`. Toàn bộ số liệu tái lập 100% từ [so-lieu-dot-148-interpretation-cung-reading.json](so-lieu-dot-148-interpretation-cung-reading.json) qua `scripts/tu_vi_lab/kiem_chung_dot_148.py`.

---

## 1. Tóm tắt điều hành (Đèn 3 Màu)

| Hạng mục | Kết quả đo thật | Ý nghĩa |
|---|---|---|
| `interpretation` — kết luận `favorable` (`>= +5`) | **`442.368 / 518.400` (`85,3333%`)** | Hơn `85%` lá số đều nhận lời tổng kết *"Nhiều bối cảnh thuận đà"* |
| `interpretation` — kết luận `challenging` (`<= -5`) | **`0 / 518.400` (`0,0000%`)** | **Mã chết (*dead code*):** điểm nhỏ nhất toàn không gian là **`-3`** |
| Điểm trung bình toàn không gian `518.400` lá | **`+23,3933`** (`min = -3`, `max = +49`) | Hệ quả cộng dồn từ thang điểm *Tân Biên* lệch dương (**`+20,5`** đều) + `Tứ Hóa` (**`+2,0`**) + phân bố không đều `14` chính tinh qua `5 cục × 30 ngày` (**`+0,8933`**) |
| **Đánh rơi `Tứ Hóa` trên phụ tinh** | **`259.200 / 518.400` (`50,0%`)** lá số | `5/10` thiên can (`Bính, Mậu, Kỷ, Tân, Nhâm`) rơi `Hóa Khoa` (**`40,0%`**) hoặc `Hóa Kỵ` (**`20,0%`**) |
| `cung_reading` — bẫy chuỗi con chi `"Thân"` (Q3) | **`2 / 2`** dòng trúng đều là dương tính giả (`100,0%`) | Khớp *"tâm thân"* và *"Thân tâm"* như thể là cung địa chi `Thân` |
| `deep_cung` — bộ lọc an toàn & hoàn xu | `cau_sach._NANG` + `bien_tap.NANG_LOI`, hoàn xu khi lỗi / `< 200` ký tự | Không gọi trực tiếp `cross_school._BENH_NANG_RE`, nhưng cơ chế hoàn xu và lọc câu nặng đang hoạt động đúng |

---

## 2. Kiểm toán `interpretation.py` (`518.400` lá số)

### 2.1. Chứng minh đóng vì sao nhánh `total_score <= -5` không bao giờ chạy

Bảng mặc định `mieu_vuong_ham.py` (theo *Tử Vi Đẩu Số Tân Biên*, trang `3–8`) có thang điểm lệch dương mạnh (`miếu = +4`, `vượng = +3`, `đắc = +2`, `bình = +1`, `hãm = -2`; mức `lạc = -1` không dùng trong bảng mặc định). Đếm đủ `14 × 12 = 168` ô:

| Mức độ sáng | Điểm | Số ô / `168` | Tổng điểm đóng góp |
|---|---:|---:|---:|
| `miếu` | `+4` | `40` | `+160` |
| `vượng` | `+3` | `37` | `+111` |
| `đắc` | `+2` | `34` | `+68` |
| `bình` | `+1` | `7` | `+7` |
| `hãm` | `-2` | `50` | `-100` |
| **Tổng** | — | **`168`** | **`+246`** |

- Trung bình mỗi ô = `246 / 168` = **`+1,4643`**. Nếu `14` chính tinh phân bố đều, tổng điểm kỳ vọng đã là `14 × 1,4643` = **`+20,5`**.
- Trung bình cộng của `Tứ Hóa` rơi lên `14` chính tinh (`HOA_POLARITY`: `Lộc +2`, `Quyền +1`, `Khoa +1`, `Kỵ -2`) = **`+2,0`** (`10×2 + 10×1 + 6×1 + 8×(-2) = +20`, chia `10` can).
- Cộng hai nguồn đã là **`+22,5`**; phần lệch thêm **`+0,8933`** để đạt **`+23,3933`** không phải do tỷ trọng Ngũ Cục không đều (cả `5` cục đều có đúng `103.680` lá = `20%`), mà đến từ việc **`14` chính tinh phân bố không đều trên `12` chi khi quét qua `5 cục × 30 ngày`** (điểm nền trung bình từng cục: `2: 19,4000`, `3: 23,3000`, `4: 22,2333`, `5: 21,6000`, `6: 20,4333`; ví dụ `Tử Vi` ở `Thìn` `17/150` so với `Tý` `7/150`).
- Áp ngưỡng đối xứng `>= +5` / `<= -5` lên phân phối có trung bình **`+23,3933`** tạo ra kết quả lệch cực đoan:

| Kết luận (`verdict`) | Số lá / `518.400` | Tỷ lệ |
|---|---:|---:|
| `favorable_ge_5` (`total_score >= +5`) | **`442.368`** | **`85,3333%`** |
| `mixed_m4_to_4` (`-4 <= total_score <= +4`) | **`76.032`** | **`14,6667%`** |
| `challenging_le_m5` (`total_score <= -5`) | **`0`** | **`0,0000%`** |

### 2.2. Phân bố nhãn từng cung (`518.400 × 12 = 6.220.800` lượt cung)

| Nhãn cung (`polarity_tag`) | Số lượt cung | Tỷ lệ |
|---|---:|---:|
| `favorable` (`>= +2`) | **`3.334.176`** | **`53,5972%`** |
| `challenging` (`<= -2`) | `1.238.112` | `19,9028%` |
| `empty` (Vô Chính Diệu) | `1.029.888` | `16,5556%` |
| `mixed` (`-1..+1`) | `618.624` | `9,9444%` |

### 2.3. Lỗi đánh rơi `Tứ Hóa` rơi vào phụ tinh (`50,0%` toàn bộ lá số)

`interpret_palace()` chỉ duyệt `chinh_at_palace`, nên mọi `Tứ Hóa` gắn vào `Văn Xương`, `Văn Khúc`, `Tả Phù`, `Hữu Bật` đều bị bỏ lặng lẽ:

| Thiên can | `Tứ Hóa` bị rơi khỏi diễn giải cung |
|---|---|
| `Bính` | `Hóa Khoa` (`Văn Xương`) |
| `Mậu` | `Hóa Khoa` (`Hữu Bật`) |
| `Kỷ` | `Hóa Kỵ` (`Văn Khúc`) |
| `Tân` | `Hóa Khoa` (`Văn Khúc`) **và** `Hóa Kỵ` (`Văn Xương`) |
| `Nhâm` | `Hóa Khoa` (`Tả Phù`) |

- Tổng cộng: **`259.200 / 518.400` (`50,0%`)** lá số mất ít nhất `1` hóa; **`207.360` (`40,0%`)** mất `Hóa Khoa`; **`103.680` (`20,0%`)** mất `Hóa Kỵ`.
- Đáng chú ý, `hoa_mean_delta_on_chinh_tinh` vẫn đúng **`+2,0`** nhờ `4` `Hóa Khoa` (`+4`) và `2` `Hóa Kỵ` (`-4`) tự triệt tiêu khi lấy trung bình `10` can — che giấu lỗi lệch từng can ở mức trung bình toàn cục.

### 2.4. Ghi chú nguồn dữ liệu trong `interpretation.py`

- Dòng chú thích cuối đầu ra (`note`) ghi *Tử Vi Đẩu Số Tân Biên* — **khớp** bảng mặc định đang nạp trong `engine/tu_vi/mieu_vuong_ham.py`.
- Tuy nhiên chú thích mã nguồn dòng `197` vẫn ghi *"bảng Q2 Thập nhị cung Miếu Vượng Lạc Hãm đồ"* (cũ trước khi chuyển sang *Tân Biên*), và khóa JSON `paradigm_note` còn tên từ nội bộ.

---

## 3. Kiểm toán `cung_reading.py` & `deep_cung.py`

### 3.1. `cung_reading.py` — bẫy khớp chuỗi con địa chi `"Thân"` trên Q3 thật

Trong tập bản dịch Q3 hiện có tại kho (`p0142–p0198`, thực tế hiện chỉ có thư mục `p0160` với tổng **`23`** dòng đã dịch, **`7`** dòng có tên chính tinh):
- Có **`2`** dòng chứa chuỗi con `"Thân"` → **cả `2 / 2` (`100,0%`) đều là dương tính giả ở mức chuỗi thô Q3** vì dùng chữ *"thân"* theo nghĩa cơ thể/tâm thân, không phải địa chi `Thân` (tuy nhiên `_scan_q3_for_palace()` ở dòng `153–155` bỏ qua cả hai trước khi tới `branch in text` vì câu không nhắc kèm tên chính tinh — chỉ lọt vào đầu ra nếu một câu dịch tương tự có kèm chính tinh):
  1. Trang `160` (`r011-r011-l002`): *«Không, Kiếp, tâm thân bất đắc ninh tĩnh»*
  2. Trang `160` (`r013-r013-l002`): *«thân tâm bất an. Thân tâm »*
- Không ghi nhận trùng `"Tý"` hay `"Mệnh"` (nhờ phân biệt chữ hoa/thường), và trong `23` dòng này chưa xuất hiện mẫu `"Cơ Nguyệt Đồng Lương"` (tuy nhiên danh sách `COMPOUND_STAR_PATTERNS` trong mã hiện cũng chưa có mẫu viết tắt `4` sao này).

### 3.2. `deep_cung.py` — rà soát tĩnh bộ lọc câu nặng & luồng xu

- `_cau_dung_duoc()` lọc qua **`cau_sach._NANG`**, **`cau_sach._KE_RIENG`** và **`bien_tap.NANG_LOI`**, kết hợp kiểm `benh_nang`, `_lac_de`, `_trai_do_sang`, `_hoa_khong_co`, `_loi_quet`.
- Mô-đun **không** gọi trực tiếp `cross_school._BENH_NANG_RE` (nên các mục chỉ khớp riêng `_BENH_NANG_RE` — như kiểm đối chiếu trên nền `HEAD` hiện tại ở nhóm `tan_bien_cung.json` hoặc *"cương liệt"* ở `toan_thu_q2.json ma=76` — cần được rà riêng nếu thống nhất một cổng an toàn chung), và không mở SQLite thô trực tiếp (`sqlite3.connect` = `False`).
- Giá cố định `10` xu (`DEEP_CUNG_XU = 10`), hoàn xu đầy đủ (`refund_deep_cung`) khi thiếu nguồn, lỗi sinh bài, hoặc bài ngắn dưới `200` ký tự.

---

## 4. Đề xuất hành động (không sửa mã nguồn trong chuyên khảo này)

1. **P1 (trung thực thống kê):** thay ngưỡng cố định `>= +5` / `<= -5` trong `interpretation.py` bằng ngưỡng chuẩn hóa theo phân phối thật (ví dụ phân vị `Q1 / Q3` quanh **`+23,39`**) để tránh gán `85,3333%` lá số là *"thuận đà"* và bỏ mã chết `<= -5`.
2. **P1 (đủ `Tứ Hóa`):** đưa cả `phu_tinh` (`Văn Xương`, `Văn Khúc`, `Tả Phù`, `Hữu Bật`) vào kiểm tra `hoa_attachments` của `interpret_palace()` để không đánh rơi `Tứ Hóa` trên **`50,0%`** lá số (`40%` `Hóa Khoa`, `20%` `Hóa Kỵ`).
3. **P2 (chính xác trích dẫn Q3):** siết đối sánh địa chi `"Thân"` trong `cung_reading.py` bằng ngữ cảnh cung/địa chi để tránh khớp nhầm *"thân tâm"* / *"bản thân"* khi câu có kèm chính tinh; bổ sung mẫu viết tắt `"Cơ Nguyệt Đồng Lương"` và dọn chú thích cũ dòng `197` của `interpretation.py`.

# 25. Đối Chiếu 3 Bản *Toàn Thư* Tứ Hóa, Bảng Chạy Của Máy & 8 Cặp Đa Biến Thể Nội Bộ

Nghiên cứu **Đợt 46** của **Viện Tử Vi Thực Chứng & Tự Điển (`yi-tu-vi`)** so sánh trực tiếp **3 bản *Tử Vi Đẩu Số Toàn Thư*** trong thư viện (`tuvidauso-zh`, `tu-vi-dau-so-toan-thu-2-1`, `tuvidausotoanthu-ban-full-dich`) cùng *Tân Biên* (`tu-vi-dau-so-tan-bien-phan-1`) với bảng Tứ Hóa mặc định trong `engine/tu_vi/an_sao.py` (`TU_HOA_TABLE`) và bảng lựa chọn phái trong `engine/tu_vi/tu_hoa_phai.py`. Đồng thời, nghiên cứu quét toàn bộ **`26` mã tệp sách** trong `data/tu_dien_co_nguon/tu_hoa_theo_sach.json` để lập danh sách đầy đủ **`8` cặp `(sách, can)` xuất hiện `>= 2` biến thể Tứ Hóa khác nhau trong cùng một cuốn sách**.

Mọi số liệu tái lập hoàn toàn bằng `scripts/tu_vi_lab/kiem_chung_dot_46_tu_hoa_tu_mau_thuan.py` và lưu tại `docs/nghien-cuu-tu-vi/so-lieu-dot-46-tu-hoa-tu-mau-thuan.json`.

> Lưu ý tôn trọng tác giả cổ tịch và hiện đại: việc một cuốn sách xuất hiện `>= 2` biến thể ở cùng một can **không mặc định là lỗi tác giả**. Nhiều sách chủ động trình bày, đối chiếu các dòng phái khác nhau trong phần bình chú (`nhac_le`). Cần phân biệt rõ *bảng an chính thức (`doc`)* với *câu trích rời thảo luận nhiều phái (`nhac_le`)*.

---

## 1. Bảng mặc định của máy (`TU_HOA_TABLE`) so với 4 ấn phẩm trụ cột

| Ấn phẩm đối chiếu | Khớp bảng mặc định | Can khác biệt | Nội dung khác biệt (Lộc – Quyền – Khoa – Kỵ) |
| --- | ---: | --- | --- |
| `tuvidauso-zh` *(chữ Hán giản thể, đã xem ảnh 300 dpi tr. 85)* | `8 / 10` | `Canh`, `Nhâm` | `Canh`: `Thiên Đồng` Khoa, `Thái Âm` Kỵ *(ngược máy)* · `Nhâm`: `Thiên Phủ` Khoa |
| `tu-vi-dau-so-toan-thu-2-1` *(lớp chữ Hán + Việt)* | `9 / 10` | `Nhâm` | `Nhâm`: `Thiên Phủ` Khoa |
| `tuvidausotoanthu-ban-full-dich` *(tr. 143 & 356)* | `9 / 10` | `Nhâm` | `Nhâm`: `Thiên Phủ` Khoa |
| `tu-vi-dau-so-tan-bien-phan-1` *(chép tay từ ảnh tr. 16–17)* | `9 / 10` | `Tân` | `Tân`: `Thiên Lương` Quyền *(máy: `Thái Dương` Quyền)* |

### Phát hiện trọng tâm giữa 3 bản *Toàn Thư*

Trong `10` thiên can, **3 bản *Toàn Thư* đồng thuận tuyệt đối `9 / 10` can** (cùng ghi `Nhâm = Thiên Lương, Tử Vi, Thiên Phủ, Vũ Khúc`, khác bảng mặc định dùng `Tả Phù` Khoa). **Điểm rẽ duy nhất giữa 3 bản *Toàn Thư* nằm ở can `Canh`:**

- `tuvidauso-zh` (bản quét Hán giản thể tr. 85, đã xem ảnh): **`庚日武同阴`** (`Thái Dương`, `Vũ Khúc`, **`Thiên Đồng` Khoa**, **`Thái Âm` Kỵ**).
- `tu-vi-dau-so-toan-thu-2-1` & `tuvidausotoanthu-ban-full-dich` (tr. 143, 356): **`庚日武阴同` / `Nhật Vũ Âm Đồng`** (`Thái Dương`, `Vũ Khúc`, **`Thái Âm` Khoa**, **`Thiên Đồng` Kỵ**).

Bảng lựa chọn phái `engine/tu_vi/tu_hoa_phai.py` hiện đã tách bạch rõ `5` phái (`mac_dinh`, `toan_thu_gian_the`, `toan_thu_ban_dich`, `trung_chau`, `thien_luong`) để người dùng tự chọn mà không áp đặt phái nào "đúng hơn". Riêng mã `tu-vi-dau-so-toan-thu-2-1` khớp hoàn toàn với `toan_thu_ban_dich` trên cả `10 / 10` can.

---

## 2. Toàn bộ `8` cặp `(sách, can)` có `>= 2` biến thể trong cùng một sách (`5` cuốn)

| Mã sách (`nguon_chu`) | Can | Số biến thể | Các biến thể và trang PDF ghi nhận |
| --- | --- | ---: | --- |
| `tam-hop-phai-quyen-1` (`gg2may`) | `Canh` | `2` | `doc` tr. `66`: `庚阳武府同` (`Thiên Phủ` Khoa, `Thiên Đồng` Kỵ) · `nhac_le` tr. `67`: `Canh Dương Vũ Đồng Âm` |
| `tu-vi-hoan-toan-khoa-hoc-tap-1` (`gg2may`) | `Canh` | `2` | `doc` tr. `190, 214` & `nhac_le` tr. `215`: `Canh Nhật Vũ Âm Đồng` · `nhac_le` tr. `216`: `Canh Nhật Vũ Đồng Âm` |
| `tu-vi-hoan-toan-khoa-hoc-tap-2` (`gg2may`) | `Mậu` | `2` | `doc` tr. `31`: `Mậu Tham Nguyệt Hữu Cơ` · `nhac_le` tr. `36, 38, 39`: `Mậu Tham Nguyệt Nhật/Dương Cơ` *(có chú thích giải nghĩa)* |
| `tu-vi-hoan-toan-khoa-hoc-tap-2` (`gg2may`) | `Canh` | **`3`** | `nhac_le`: `Phủ Đồng` (tr. `36, 38, 39`), `Đồng Âm` (tr. `13, 36, 38, 39, 40`), `Âm Đồng` (tr. `13, 14, 36, 37, 39, 40, 41`) |
| `tu-vi-hoan-toan-khoa-hoc-tap-2` (`gg2may`) | `Nhâm` | `2` | `doc` tr. `31`: `Nhâm Lương Vi Phụ Vũ` · `nhac_le` tr. `37, 38, 39`: `Nhâm Lương Vi Phủ Vũ` |
| `tu-vi-nghiem-ly-tinh-dien` (`lop_chu`) | `Nhâm` | `2` | `doc`: `Nhâm Lương Vi Phụ Vũ` · `nhac_le`: `Nhâm có Lương Vi Phủ Vũ` |
| `tu-vi-tru-me-tin` (`lop_chu`) | `Canh` | `2` | `doc` tr. `28` (cả hai dòng): `Đồng Âm` & `Âm Đồng` · `nhac_le`: `Đồng Âm` (tr. `41`), `Âm Đồng` (tr. `42, 87`) |
| `tu-vi-tru-me-tin` (`lop_chu`) | `Nhâm` | `2` | `doc` tr. `28`: `Tả Phù` Khoa · `nhac_le` tr. `42`: `Nhâm an theo Lương Vi Phủ (Thiên Phủ) Vũ` |

### Nhận xét phương pháp

- **Ghi chú đối chiếu chéo cho `tu_hoa_phai.py`:** Không có lỗi dữ liệu trong máy, song khi dẫn `tam-hop-phai-quyen-1` làm nguồn của phái `trung_chau` (`Canh = Thiên Phủ Khoa`), cần lưu ý chính cuốn này ở trang PDF `67` cũng nhắc tới biến thể `Canh Dương Vũ Đồng Âm` khi bàn so sánh các phái.
- **Độ tin cậy OCR (`nguon_chu`):** `5/8` cặp nằm ở sách đọc từ ảnh quét (`gg2may`), `3/8` nằm ở sách có lớp chữ (`lop_chu`). Cụ thể ở `tu-vi-hoan-toan-khoa-hoc-tap-2` và `tu-vi-tru-me-tin`, các dấu ngoặc giải thích (`(Nhật`, `(Phủ`, `(Thiên Phủ)`) cho thấy tác giả đang **so sánh nhiều truyền bản**, không phải nhầm lẫn vô tình.
- **Không phán định đúng/sai duy nhất:** Trong Tử Vi, phân kỳ `Mậu`, `Canh`, `Nhâm` giữa *Toàn Thư*, *Trung Châu*, *Thiên Lương* và dòng *Tân Biên* là đặc trưng lịch sử truyền bản thật; giao diện chỉ nên hiển thị rõ **đang theo bảng của phái nào** (đúng như thiết kế hiện có của `tu_hoa_phai.py`).

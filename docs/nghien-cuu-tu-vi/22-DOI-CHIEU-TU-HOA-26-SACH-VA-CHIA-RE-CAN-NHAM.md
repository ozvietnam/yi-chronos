# Đợt 37 — Đối chiếu Tứ Hóa trên 26 Sách trong Kho & Sự Chia Rẽ 11–10 ở Can Nhâm

> Dữ liệu tái lập: [`so-lieu-dot-37-tu-hoa-26-sach.json`](so-lieu-dot-37-tu-hoa-26-sach.json)  
> Kịch bản: [`scripts/tu_vi_lab/kiem_chung_dot_37_tu_hoa_26_sach.py`](../../scripts/tu_vi_lab/kiem_chung_dot_37_tu_hoa_26_sach.py)  
> Nguồn gốc: `data/tu_dien_co_nguon/tu_hoa_theo_sach.json` (`26` mã tệp sách: `22` chép đủ bảng, `4` chỉ nhắc lẻ; `9` lượt nhắc lẻ bị loại vì không trùng biến thể nào; `3` mục đã mở ảnh đối soát).

---

## 1. Bức tranh đồng thuận tổng thể (`10` Thiên Can)

- **`6 / 10` can đồng thuận tuyệt đối `100%`** giữa các mã tệp chép bảng: **`Giáp`, `Ất`, `Bính`, `Đinh`, `Kỷ`, `Quý`**.
- **`4 / 10` can phân hóa:** **`Mậu` (`2` nhánh), `Canh` (`3` nhánh), `Tân` (`4` nhánh), `Nhâm` (`2` nhánh)**.

*(Lưu ý phương pháp: số đếm theo mã tệp trong kho, chưa khử trùng các bản nhân đôi/dị bản cùng tựa — cụ thể `so-tu-vi-kinh-nghiem-thuong` và `so-tu-vi-nghiem-quyen-thuong` trùng hoàn toàn bảng/chữ ở trang 14–15; `tu-vi-nghiem-ly-cuthienluong` và `tu-vi-nghiem-ly-tinh-dien` trùng tập sao trên cả 10 can; và `3/4` tệp nhắc lẻ cùng tựa *Tử Vi Nghiệm Lý Toàn Thư*. Ngoài ra, tổng số mục ở từng can có thể khác `22` khi một tệp ghi nhiều biến thể — như `tu-vi-tru-me-tin` ghi cả hai biến thể `Canh` ngay trên cùng trang PDF `28` — hoặc khuyết dòng.)*

---

## 2. Chi tiết `4` Can Phân Hóa (Thứ tự: `Lộc – Quyền – Khoa – Kỵ`)

### 2.1. Can `Mậu` (`19` vs `1`)
- **`19` mã tệp (gồm *Toàn Thư Hán* `tuvidauso-zh`, *Toàn Thư dịch*, *Tân Biên*, mặc định của máy):** `Tham Lang – Thái Âm – Hữu Bật – Thiên Cơ`
- **`1` mã tệp (`tam-hop-phai-quyen-1`):** `Tham Lang – Thái Âm – Thái Dương – Thiên Cơ` (`Khoa: Hữu Bật → Thái Dương`)

### 2.2. Can `Canh` (`13` vs `7` vs `1` mục — `21` mục / `20` đầu mã tệp duy nhất)
- **`13` mục (gồm *Toàn Thư dịch*, bản Hán thứ hai `tu-vi-dau-so-toan-thu-2-1`, *Tân Biên*, mặc định của máy):** `Thái Dương – Vũ Khúc – Thái Âm – Thiên Đồng`
- **`7` mục (gồm *Toàn Thư Hán* `tuvidauso-zh` tr.85 đã kiểm ảnh `庚日武同阴`):** `Thái Dương – Vũ Khúc – Thiên Đồng – Thái Âm` (**đảo vị trí `Khoa` ↔ `Kỵ`** so với nhóm `13`)
- **`1` mục (`tam-hop-phai-quyen-1`):** `Thái Dương – Vũ Khúc – Thiên Phủ – Thiên Đồng` (`Khoa: Thái Âm → Thiên Phủ`)
- *(Ghi chú: `tu-vi-tru-me-tin` ghi cả biến thể nhóm `13` lẫn nhóm `7` trên cùng trang PDF `28`.)*

### 2.3. Can `Tân` (`16` vs `2` vs `1` vs `1`) — Biến thể đa dạng nhất
- **`16` mã tệp (gồm *Toàn Thư Hán*, *Toàn Thư dịch*, mặc định của máy):** `Cự Môn – Thái Dương – Văn Khúc – Văn Xương`
- **`2` mã tệp (`so-tu-vi-kinh-nghiem-thuong`, `so-tu-vi-nghiem-quyen-thuong` — khả năng cao cùng một cuốn nhân đôi):** `Thiên Cơ – Thái Dương – Văn Khúc – Văn Xương` (`Lộc: Cự Môn → Thiên Cơ`)
- **`1` mã tệp (`tu-vi-dau-so-quyen-thuong-menh-ly`, đã kiểm ảnh):** `Cự Môn – Thái Dương – Vũ Khúc – Văn Xương` (`Khoa: Văn Khúc → Vũ Khúc`)
- **`1` mã tệp (`tu-vi-dau-so-tan-bien-phan-1`, chép mắt từ ảnh bảng):** `Cự Môn – Thiên Lương – Văn Khúc – Văn Xương` (`Quyền: Thái Dương → Thiên Lương`)

### 2.4. Can `Nhâm` (`11` vs `10`) — Chia đôi gần như `50 / 50`
- **`11` mã tệp (gồm *Tân Biên*, mặc định của máy):** `Thiên Lương – Tử Vi – Tả Phù – Vũ Khúc`
- **`10` mã tệp (gồm *Toàn Thư Hán* `tuvidauso-zh`, bản Hán thứ hai `tu-vi-dau-so-toan-thu-2-1` và *Toàn Thư dịch*):** `Thiên Lương – Tử Vi – Thiên Phủ – Vũ Khúc` (`Khoa: Tả Phù → Thiên Phủ`)

---

## 3. Kết luận thực chứng (minh bạch nguồn trích dẫn)

- Trong `10` can, chỉ **`6` can** đứng vững tuyệt đối ở mọi mã tệp. Với `4` can còn lại — đặc biệt **`Nhâm` (`11` vs `10`)** và **`Canh` (`13` vs `7`, nơi `tuvidauso-zh` tr.85 ngược `Khoa/Kỵ` với bản dịch `tuvidausotoanthu-ban-full-dich` lẫn bản Hán thứ hai `tu-vi-dau-so-toan-thu-2-1`)** — **không tồn tại một bảng duy nhất "đúng tuyệt đối" ngoài quy ước của từng trường phái/ấn bản**.
- Khi xuất luận giải liên quan đến `Hóa Khoa` của `Mậu/Canh/Tân/Nhâm`, `Hóa Kỵ` của `Canh`, `Hóa Lộc` hoặc `Hóa Quyền` của `Tân`, cần **ghi rõ tên phái / sách theo chọn lựa của người đọc**, tôn trọng khác biệt học thuật giữa các tác giả cổ và cận đại.

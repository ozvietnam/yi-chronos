# Đợt 37 — Đối chiếu Tứ Hóa trên 26 Sách trong Kho & Sự Chia Rẽ 11–10 ở Can Nhâm

> Dữ liệu tái lập: [`so-lieu-dot-37-tu-hoa-26-sach.json`](so-lieu-dot-37-tu-hoa-26-sach.json)  
> Kịch bản: [`scripts/tu_vi_lab/kiem_chung_dot_37_tu_hoa_26_sach.py`](../../scripts/tu_vi_lab/kiem_chung_dot_37_tu_hoa_26_sach.py)  
> Nguồn gốc: `data/tu_dien_co_nguon/tu_hoa_theo_sach.json` (`26` sách: `22` sách chép đủ bảng, `4` sách chỉ nhắc lẻ; `9` lượt nhắc lẻ bị loại vì không trùng biến thể nào; `3` mục đã mở ảnh đối soát).

---

## 1. Bức tranh đồng thuận tổng thể (`10` Thiên Can)

- **`6 / 10` can đồng thuận tuyệt đối `100%`** giữa các sách chép bảng: **`Giáp`, `Ất`, `Bính`, `Đinh`, `Kỷ`, `Quý`**.
- **`4 / 10` can phân hóa:** **`Mậu` (`2` nhánh), `Canh` (`3` nhánh), `Tân` (`4` nhánh), `Nhâm` (`2` nhánh)**.

*(Lưu ý: số sách ở từng can có thể khác `22` nếu một sách ghi hai biến thể ở hai trang khác nhau, hoặc khuyết/chưa tách dòng ở can đó; dữ liệu gốc ghi nhận từng cặp sách–trang nguyên bản.)*

---

## 2. Chi tiết `4` Can Phân Hóa (Thứ tự: `Lộc – Quyền – Khoa – Kỵ`)

### 2.1. Can `Mậu` (`19` vs `1`)
- **`19` sách (gồm *Toàn Thư Hán*, *Toàn Thư dịch*, *Tân Biên*, mặc định của máy):** `Tham Lang – Thái Âm – Hữu Bật – Thiên Cơ`
- **`1` sách (`tam-hop-phai-quyen-1`):** `Tham Lang – Thái Âm – Thái Dương – Thiên Cơ` (`Khoa: Hữu Bật → Thái Dương`)

### 2.2. Can `Canh` (`13` vs `7` vs `1`) — Bản dịch *Toàn Thư* đảo ngược bản Hán
- **`13` sách (gồm *Toàn Thư dịch*, *Tân Biên*, mặc định của máy):** `Thái Dương – Vũ Khúc – Thái Âm – Thiên Đồng`
- **`7` sách (gồm *Toàn Thư Hán* `tuvidauso-zh` tr.85):** `Thái Dương – Vũ Khúc – Thiên Đồng – Thái Âm` (**đảo vị trí `Khoa` ↔ `Kỵ`**)
- **`1` sách (`tam-hop-phai-quyen-1`):** `Thái Dương – Vũ Khúc – Thiên Phủ – Thiên Đồng` (`Khoa: Thái Âm → Thiên Phủ`)

### 2.3. Can `Tân` (`16` vs `2` vs `1` vs `1`) — Biến thể đa dạng nhất
- **`16` sách (gồm *Toàn Thư Hán*, *Toàn Thư dịch*, mặc định của máy):** `Cự Môn – Thái Dương – Văn Khúc – Văn Xương`
- **`2` sách (`so-tu-vi-kinh-nghiem-thuong`, `so-tu-vi-nghiem-quyen-thuong`):** `Thiên Cơ – Thái Dương – Văn Khúc – Văn Xương` (`Lộc: Cự Môn → Thiên Cơ`)
- **`1` sách (`tu-vi-dau-so-quyen-thuong-menh-ly`):** `Cự Môn – Thái Dương – Vũ Khúc – Văn Xương` (`Khoa: Văn Khúc → Vũ Khúc`)
- **`1` sách (`tu-vi-dau-so-tan-bien-phan-1`):** `Cự Môn – Thiên Lương – Văn Khúc – Văn Xương` (`Quyền: Thái Dương → Thiên Lương`)

### 2.4. Can `Nhâm` (`11` vs `10`) — Chia đôi gần như `50 / 50`
- **`11` sách (gồm *Tân Biên*, mặc định của máy):** `Thiên Lương – Tử Vi – Tả Phù – Vũ Khúc`
- **`10` sách (gồm cả *Toàn Thư Hán* lẫn *Toàn Thư dịch*):** `Thiên Lương – Tử Vi – Thiên Phủ – Vũ Khúc` (`Khoa: Tả Phù → Thiên Phủ`)

---

## 3. Kết luận thực chứng (minh bạch nguồn trích dẫn)

- Trong `10` can, chỉ **`6` can** đứng vững tuyệt đối ở mọi phái. Với `4` can còn lại — đặc biệt **`Nhâm` (`11` vs `10`)** và **`Canh` (`13` vs `7`, nơi *Toàn Thư* bản dịch đảo `Khoa/Kỵ` so với bản Hán)** — **không tồn tại một bảng duy nhất "đúng tuyệt đối" ngoài quy ước của từng trường phái**.
- Khi xuất luận giải liên quan đến `Hóa Khoa` của `Mậu/Canh/Tân/Nhâm`, `Hóa Kỵ` của `Canh`, `Hóa Lộc` hoặc `Hóa Quyền` của `Tân`, cần **ghi rõ tên phái / sách theo chọn lựa của người đọc**, tôn trọng khác biệt học thuật giữa các tác giả cổ và cận đại.

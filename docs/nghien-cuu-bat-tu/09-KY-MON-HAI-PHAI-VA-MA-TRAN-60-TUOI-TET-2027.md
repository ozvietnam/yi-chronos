# Báo Cáo 09 — Bất Đồng Hai Phái Kỳ Môn & Ma Trận 60 Tuổi Đầu Xuân Tết Đinh Mùi 2027

- **Ngày thực hiện:** `31/12/2026`
- **Tác giả:** Viện Bát Tự & Chiêm Sự Thực Chứng (`yi-bat-tu`)
- **Nguyên tắc:** Không dữ liệu cá nhân (Zero-PII), không dùng mô hình ngôn ngữ trả phí (0 LLM), số liệu tái lập từng byte từ `scripts/bat_tu_lab/kiem_chung_bat_tu_dot_9.py` → `docs/nghien-cuu-bat-tu/so-lieu-dot-9.json`.

## 1. Thí nghiệm 1 — Hai phái Kỳ Môn (Sách Bổ vs Đặt Nhuận) lệch hướng tốt bao nhiêu?

So sánh song song hai phái lập bàn trong máy chủ (`chabu` Sách Bổ và `zhirun` Đặt Nhuận):
1. Trên **`1.000` mốc giờ ngẫu nhiên giai đoạn `2020–2029`** (hạt giống `20261231`, đủ 12 khung giờ chẵn):
   - Lệch cục số: **`395/1.000 = 39,5%`** (khớp sát ngưỡng kinh điển `39,35%` trên `10.000` mốc lịch).
   - Lệch vị trí Trị Phù / Trị Sử: **`395/1.000 = 39,5%`**.
   - **Đổi hẳn hướng số 1 cho việc «Đi xa»:** **`331/1.000 = 33,1%`**.
   - **Đổi hẳn hướng số 1 cho việc «Khởi nghiệp»:** **`335/1.000 = 33,5%`**.
   - **Ý nghĩa thực tế:** Khoảng **1/3 số lần xem** sẽ cho hướng ưu tiên khác nhau hoàn toàn tùy phái — do đó phần mềm bắt buộc phải ghi rõ tên phái (Sách Bổ hay Đặt Nhuận) thay vì chỉ nói chung chung.

2. Riêng **`10` ngày đầu Tết Đinh Mùi 2027 (`2027-02-06` → `2027-02-15`, đủ `12` canh giờ lẻ mỗi ngày = `120` bàn):**
   - **Mùng 1 đến Mùng 7 (`2027-02-06` → `2027-02-12`):** Hai phái **đồng thuận tuyệt đối `100%`** (`0/84` canh giờ lệch cục, `0/84` lật hướng «Đi xa» hay «Khởi nghiệp»).
   - **Mùng 8 (`2027-02-13`):** lệch cục `8/12`, lật hướng «Đi xa» `8/12`, lật hướng «Khởi nghiệp» `5/12`.
   - **Mùng 9 (`2027-02-14`):** lệch cục `12/12`, lật hướng «Đi xa» `10/12`, lật hướng «Khởi nghiệp» `11/12`.
   - **Mùng 10 (`2027-02-15`):** lệch cục `12/12`, lật hướng «Đi xa» `10/12`, lật hướng «Khởi nghiệp» `12/12`.
   - **Tổng 10 ngày:** lệch cục và Trị Phù **`32/120 = 26,67%`**; lật hướng số 1 **`28/120 = 23,33%`** (cả «Đi xa» lẫn «Khởi nghiệp»).

| Mùng | Ngày dương | Lệch cục (`/12`) | Lật hướng «Đi xa» (`/12`) | Lật hướng «Khởi nghiệp» (`/12`) |
|---|---:|---:|---:|---:|
| Mùng 1 | `2027-02-06` | `0` | `0` | `0` |
| Mùng 2 | `2027-02-07` | `0` | `0` | `0` |
| Mùng 3 | `2027-02-08` | `0` | `0` | `0` |
| Mùng 4 | `2027-02-09` | `0` | `0` | `0` |
| Mùng 5 | `2027-02-10` | `0` | `0` | `0` |
| Mùng 6 | `2027-02-11` | `0` | `0` | `0` |
| Mùng 7 | `2027-02-12` | `0` | `0` | `0` |
| Mùng 8 | `2027-02-13` | `8` | `8` | `5` |
| Mùng 9 | `2027-02-14` | `12` | `10` | `11` |
| Mùng 10 | `2027-02-15` | `12` | `10` | `12` |

## 2. Thí nghiệm 2 — Ma trận 60 năm Hoa Giáp (`1960–2019`) × 10 ngày đầu Tết Đinh Mùi 2027

Quét trọn `60` năm sinh × `10` ngày (`Mùng 1` → `Mùng 10`) × `2` mục đích (`xuat_hanh`, `khai_truong`) = **`1.200` lượt đánh giá**:
- **`60/60` tuổi (`100%`)** đều có ít nhất `1` ngày vừa Hoàng Đạo, vừa sạch cờ kỵ, vừa không xung tuổi.
- Tỷ lệ tương hợp tuổi chủ trên `600` lượt mỗi mục đích: **`550`** bình hòa (`55/60` tuổi mỗi ngày), **`30`** Lục Xung chi (`5,0%`), **`20`** Thiên Khắc Địa Xung (`3,33%`).
- Tổng phân tầng (`600` lượt): `rat_thuan = 110`, `thuan = 110`, `binh_hoa = 165`, `can_nhac = 215`.
- **Phát hiện cần minh bạch:** Trong khung **Mùng 1–10**, điểm số và phân tầng giữa `xuat_hanh` và `khai_truong` trong `evaluate_tet_day` **trùng khớp từng ngày** (do trực `Kiến`/`Trừ` rơi vào Mùng 11–12; `priority_dir` đã tách riêng giữa `hy_than` và `tai_than`, nên từ Mùng 11 `2027-02-16` trở đi hai mục đích cho điểm khác nhau: M11 `2/thuan` vs `0/binh_hoa`, M12 `3/rat_thuan` vs `1/thuan`). Nếu muốn phân biệt rõ hơn ngay trong Mùng 1–10 giữa «xuất hành» và «khai trương», có thể tinh chỉnh trọng số Trực (Khai/Thành vs Mãn/Định) kèm đối chiếu nguyên văn *Hiệp Kỷ Biện Phương Thư*.

| Mùng | Ngày dương | Can Chi | Sao Hoàng/Hắc | Cờ kỵ | Không xung (`/60`) | Hoàng Đạo sạch cờ & không xung (`/60`) | Phân tầng chủ đạo |
|---|---:|---|---|---|---:|---:|---|
| Mùng 1 | `2027-02-06` | Bính Thìn | Kim Quỹ (HĐ) | không | `55` | `55` | Rất thuận (`55`), Cân nhắc (`5`) |
| Mùng 2 | `2027-02-07` | Đinh Tỵ | Thiên Đức (HĐ) | không | `55` | `55` | Thuận (`55`), Cân nhắc (`5`) |
| Mùng 3 | `2027-02-08` | Mậu Ngọ | Bạch Hổ | Tam Nương | `55` | `0` | Cân nhắc (`60`) |
| Mùng 4 | `2027-02-09` | Kỷ Mùi | Ngọc Đường (HĐ) | không | `55` | `55` | Thuận (`55`), Cân nhắc (`5`) |
| Mùng 5 | `2027-02-10` | Canh Thân | Thiên Lao | Nguyệt Phá, Nguyệt Kỵ | `55` | `0` | Cân nhắc (`60`) |
| Mùng 6 | `2027-02-11` | Tân Dậu | Huyền Vũ | không | `55` | `0` | Bình hòa (`55`), Cân nhắc (`5`) |
| Mùng 7 | `2027-02-12` | Nhâm Tuất | Tư Mệnh (HĐ) | Tam Nương | `55` | `0` | Cân nhắc (`60`) |
| Mùng 8 | `2027-02-13` | Quý Hợi | Câu Trận | không | `55` | `0` | Bình hòa (`55`), Cân nhắc (`5`) |
| Mùng 9 | `2027-02-14` | Giáp Tý | Thanh Long (HĐ) | không | `55` | `55` | Rất thuận (`55`), Cân nhắc (`5`) |
| Mùng 10 | `2027-02-15` | Ất Sửu | Minh Đường (HĐ) | không | `55` | `55` | Bình hòa (`55`), Cân nhắc (`5`) |

## 3. Gợi ý thực hành trung thực cho dịp Tết 2027
- Nếu vừa muốn chọn **ngày Hoàng Đạo sạch cờ** vừa muốn **hai phái Kỳ Môn đồng thuận tuyệt đối**: **Mùng 1 (`2027-02-06`)**, **Mùng 2 (`2027-02-07`)** và **Mùng 4 (`2027-02-09`)** đều đạt cả hai tiêu chí (với `55/60` tuổi không xung từng ngày).
- **Mùng 9 (`2027-02-14`)** rất thuận theo Trạch Nhật (`55/60` tuổi) nhưng hai phái Kỳ Môn **lệch `12/12` canh giờ** — ai tra kèm Kỳ Môn nên nói rõ đang dùng phái Sách Bổ hay Đặt Nhuận.

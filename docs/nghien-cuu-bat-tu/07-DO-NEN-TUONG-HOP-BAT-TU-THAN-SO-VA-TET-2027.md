# Đợt 7 — Đo Nền Chống Ảo Giác Barnum Cho Tương Hợp Thần Số (`9^8`), Tương Hợp Bát Tự (`20.000` Cặp) & Bảng 10 Ngày Tết Đinh Mùi 2027

- **Dữ liệu gốc tái lập:** `docs/nghien-cuu-bat-tu/so-lieu-dot-7.json`
- **Kịch bản đo:** `scripts/bat_tu_lab/kiem_chung_bat_tu_dot_7.py`
- **Kiểm thử khóa nhất quán:** `tests/bat_tu_lab/test_kiem_chung_bat_tu_dot_7.py`
- **Nguyên tắc:** Không dữ liệu cá nhân đời tư (Zero-PII), không mô hình ngôn ngữ trả phí (0 LLM).

---

## 1. Tương hợp Thần Số Học — Tích chập giải tích toàn bộ `9^8 = 43.046.721` tổ hợp đều

Ma trận `data/than_so/master/compatibility_matrix.json` dùng 4 trọng số `[0,40; 0,25; 0,20; 0,15]` (tổng `1,0`) trên 81 cặp chữ số gốc `1..9` (`18` cặp 1 điểm, `34` cặp 2 điểm, `29` cặp 3 điểm).

- **Bẫy lấy mẫu tên nhỏ:** thử nghiệm ban đầu trên tập 12 họ tên tiếng Việt cố định từng cho `69,3/100` và `15,6%` nhóm thấp — lệch **`> 5,5σ`** so với phân bố thật.
- **Kết quả giải tích chính xác (`43.046.721` tổ hợp đều):**
  - Miền điểm: **`33–100`** (không thể đạt `< 33` điểm).
  - Trung bình lý thuyết: **`71,20/100`** (`71.1954`).
  - Phân bố nhãn: **`41,66%` Thuận khí** · **`46,86%` Cần quan sát** · **`11,49%` Ma sát hữu ích**.
  - **Hàm ý chống Barnum:** mức **`~70–72/100`** là trung bình lý thuyết của hai người bất kỳ, không phải "độ hợp hiếm". Đã tích hợp động vào `engine/than_so/compatibility.py`, `report_html.py`, `report_pdf.py` và hiển thị trực tiếp trên `ThanSoPanel.vue`.

---

## 2. Tương hợp Bát Tự — Tách biệt `Nam–Nữ` vs `Cùng giới` (`20.000` cặp × 2 seed độc lập, `1950–2009`)

Hàm `_spouse_check()` chỉ cộng tối đa `+2` điểm khi `{giới A, giới B} == {"nam", "nữ"}`, nên phân bố nền **khác nhau rõ rệt** giữa hai nhóm:

| Nhóm & Seed | Miền điểm | TB | Rất thuận | Thuận | Trung bình | Thử thách |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Nam–Nữ (`seed=2027`, `N=20.000`) | `-6..+11` | `1,9250` | `26,27%` | `29,42%` | `36,55%` | `7,76%` |
| Nam–Nữ (`seed=42`, `N=20.000`) | `-6..+11` | `1,9333` | `26,16%` | `29,48%` | `36,57%` | `7,78%` |
| Cùng giới (`seed=2027`, `N=20.000`) | `-6..+9` | `1,5299` | `21,14%` | `29,33%` | `39,23%` | `10,29%` |
| Cùng giới (`seed=42`, `N=20.000`) | `-6..+9` | `1,5426` | `21,00%` | `29,52%` | `39,51%` | `9,97%` |

- Hai seed độc lập khớp nhau trong `~0,3%` — đủ chắc để đưa vào sản phẩm (`engine/bat_tu/compatibility.py` tách rõ 2 thông điệp `overall.base_rate_note`, hiển thị trực tiếp tại `QuickTasksPanel.vue`).
- Tỷ lệ nhãn `"rất thuận"` chênh **`~5,1%`** (`26,2%` vs `21,1%`), và `"thử thách"` chênh **`~2,4%`** (`7,8%` vs `10,2%`); dùng chung 1 tỷ lệ nền cho cả hai nhóm sẽ gây hiểu lầm thống kê.

---

## 3. Quét 10 ngày đầu xuân Tết Đinh Mùi 2027 (`2027-02-06` → `2027-02-15`, mục đích Khai trương)

| Dương lịch | Âm lịch | Can Chi | Trực | Hoàng / Hắc | Đánh giá (tham khảo) | Cờ kỵ | Hỷ / Tài / Hạc Thần |
| :--- | :---: | :--- | :---: | :--- | :--- | :--- | :--- |
| `2027-02-06` | `01/01` | Bính Thìn | Mãn | Kim Quỹ (HĐ) | Rất thuận (tham khảo) | — | Tây Nam / Chính Đông / Chính Đông |
| `2027-02-07` | `02/01` | Đinh Tỵ | Bình | Thiên Đức (HĐ) | Thuận lợi (tham khảo) | — | Chính Nam / Chính Đông / Chính Đông |
| `2027-02-08` | `03/01` | Mậu Ngọ | Định | Bạch Hổ | Nên cân nhắc / ưu tiên gọn nhẹ | Tam Nương | Đông Nam / Chính Bắc / Chính Đông |
| `2027-02-09` | `04/01` | Kỷ Mùi | Chấp | Ngọc Đường (HĐ) | Thuận lợi (tham khảo) | — | Đông Bắc / Chính Nam / Chính Đông |
| `2027-02-10` | `05/01` | Canh Thân | Phá | Thiên Lao | Nên cân nhắc / ưu tiên gọn nhẹ | Nguyệt Phá, Nguyệt Kỵ | Tây Bắc / Tây Nam / Đông Nam |
| `2027-02-11` | `06/01` | Tân Dậu | Nguy | Huyền Vũ | Bình hòa | — | Tây Nam / Tây Nam / Đông Nam |
| `2027-02-12` | `07/01` | Nhâm Tuất | Thành | Tư Mệnh (HĐ) | Nên cân nhắc / ưu tiên gọn nhẹ | Tam Nương | Chính Nam / Chính Tây / Đông Nam |
| `2027-02-13` | `08/01` | Quý Hợi | Thu | Câu Trận | Bình hòa | — | Đông Nam / Tây Bắc / Đông Nam |
| `2027-02-14` | `09/01` | Giáp Tý | Khai | Thanh Long (HĐ) | Rất thuận (tham khảo) | — | Đông Bắc / Đông Nam / Đông Nam |
| `2027-02-15` | `10/01` | Ất Sửu | Bế | Minh Đường (HĐ) | Bình hòa | — | Tây Bắc / Đông Nam / Đông Nam |

*Mọi ngày đều có đúng `6/12 = 50%` giờ Hoàng Đạo — tỷ lệ nền cố định theo quy ước cổ truyền, không phải dấu hiệu "ngày đặc biệt hiếm".*

---

## 4. Tóm tắt ứng dụng thực tế

| Đã chứng minh chắc chắn | Giả thuyết mở đợt sau | Sai lầm đã loại bỏ |
| :--- | :--- | :--- |
| Thần Số `9^8` TB `71,20/100` (`min 33`, `0% < 33`); Bát Tự nam–nữ lệch `+5,1%` nhãn `rất thuận` so với cùng giới | Đo độ nhạy tỷ lệ nền khi đổi quy ước giờ Dạ Tý (`23:00–00:00`) trên `20.000` cặp | Lấy mẫu tên nhỏ cố định gây lệch `5,59σ`; dùng chung 1 tỷ lệ nền Bát Tự cho cả hai nhóm giới tính |

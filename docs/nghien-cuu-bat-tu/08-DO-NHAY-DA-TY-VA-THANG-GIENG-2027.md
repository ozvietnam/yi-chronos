# Đợt 8 — Độ Nhạy Giờ Dạ Tý (`23:00–23:59`) Lên Tương Hợp Bát Tự & Thống Kê Trọn 30 Ngày Tháng Giêng Đinh Mùi 2027

- **Dữ liệu gốc tái lập:** `docs/nghien-cuu-bat-tu/so-lieu-dot-8.json`
- **Kịch bản đo:** `scripts/bat_tu_lab/kiem_chung_bat_tu_dot_8.py`
- **Kiểm thử khóa nhất quán:** `tests/bat_tu_lab/test_kiem_chung_bat_tu_dot_8.py`
- **Nguyên tắc:** Không dữ liệu cá nhân đời tư (Zero-PII), không mô hình ngôn ngữ trả phí (0 LLM).

---

## 1. Thí nghiệm 1 — Độ nhạy của `analyze_compatibility` khi đổi quy ước Dạ Tý (`early_zi` vs `late_zi`)

Với `1.000` hồ sơ Nam sinh ngẫu nhiên trong khung **`23:00–23:59`** (`1950–2009`) ghép với `1.000` hồ sơ Nữ (`00:00–22:59`), đánh giá **`10.000` cặp** cho mỗi seed độc lập (`seed=2027` và `seed=42`):

| Chỉ số | `seed=2027` | `seed=42` | Ý nghĩa thực tế |
| :--- | :---: | :---: | :--- |
| Đổi trụ ngày (`day_pillar`) | **`100,00%`** | **`100,00%`** | Trụ ngày đổi hoàn toàn theo quy ước |
| Đổi hành Dụng thần (`dung_than_element`) | **`64,70%`** | **`65,20%`** | ~2/3 lá sinh giờ `23h` đổi hẳn Dụng thần |
| **Lật nhãn tương hợp (`overall.label`)** | **`60,78%`** | **`59,92%`** | **~6/10 cặp đổi kết luận** chỉ vì chọn quy ước `23h` |
| Nhảy `>= 2` bậc nhãn | **`16,68%`** | **`16,24%`** | ~1/6 cặp nhảy xa (vd. *rất thuận* ↔ *trung bình*) |
| Độ lệch điểm tuyệt đối TB (`|Δscore|`) | **`2,243`** | **`2,229`** | Biến thiên lớn so với miền `-6..+11` |
| Độ lệch điểm cực đại (`max |Δscore|`) | **`11`** | **`12`** | Có cặp đảo chiều gần trọn thang điểm |

**5 kiểu lật nhãn nhiều nhất (`seed=2027`, trên `10.000` cặp):**
1. `trung bình <-> thuận`: `1.097` cặp
2. `thuận <-> trung bình`: `983` cặp
3. `thuận <-> rất thuận`: `874` cặp
4. `rất thuận <-> thuận`: `743` cặp
5. `rất thuận <-> trung bình`: `578` cặp

**Kết luận sản phẩm:** Mọi cặp có người sinh **`23:00–23:59`** tuyệt đối không nên chỉ hiển thị một kết luận cứng duy nhất — việc song song trình bày hai quy ước (`early_zi` / `late_zi`) là **yêu cầu trung thực khoa học**, không phải chi tiết kỹ thuật phụ.

---

## 2. Thí nghiệm 2 — Quét trọn `30` ngày tháng Giêng Đinh Mùi 2027 (`2027-02-06` → `2027-03-07`)

| Chỉ số | Giá trị đo | Ghi chú |
| :--- | :---: | :--- |
| Tổng số ngày tháng Giêng | **`30`** | `2027-02-06` (`01/01`) → `2027-03-07` (`30/01`) |
| Ngày Hoàng Đạo | **`16/30` (`53,33%`)** | Hơi vượt `50%` do 12 thần chia chu kỳ trên 30 ngày |
| Ngày có cờ kỵ truyền thống | **`11/30` (`36,67%`)** | Hơn 1/3 tháng mang ít nhất 1 cờ kỵ |
| Ngày Hạc Thần trên trời | **`0`** | Cả 30 ngày Hạc Thần đều đóng tại mặt đất |
| Ngày Hạc Thần trùng phương Tài Thần | **`7`** | Cần lưu ý khi chọn hướng xuất hành |
| Ngày Hạc Thần trùng phương Hỷ Thần | **`5`** | Cần lưu ý khi chọn hướng xuất hành |

**3 mốc tiêu biểu:**
- **Mùng 1 Tết (`2027-02-06`, `01/01`, Bính Thìn):** Hoàng Đạo (`True`), không cờ kỵ, *Rất thuận (tham khảo)*, Hạc Thần `Chính Đông`.
- **Rằm tháng Giêng (`2027-02-20`, `15/01`, Canh Ngọ):** Hắc Đạo (`False`), không cờ kỵ, *Rất thuận (tham khảo)*, Hạc Thần `Chính Nam`.
- **Ngày 30 tháng Giêng (`2027-03-07`, `30/01`, Ất Dậu):** Hoàng Đạo (`True`), cờ `Nguyệt Phá`, *Nên cân nhắc / ưu tiên gọn nhẹ*, Hạc Thần `Tây Bắc`.

---

## 3. Phân loại khoa học

| Đã chứng minh chắc chắn | Giả thuyết mở đợt sau | Sai lầm đã bác bỏ |
| :--- | :--- | :--- |
| Quy ước `23:00–23:59` làm đổi `64,70%–65,20%` Dụng thần và lật **`59,92%–60,78%`** nhãn tương hợp (max `11–12` điểm); tháng Giêng 2027 có `16/30` ngày Hoàng Đạo (`53,33%`) | Kiểm thử cảnh báo song song `early_zi`/`late_zi` ngay trong API & giao diện Hợp tuổi hôn nhân khi một bên sinh giờ `23h` | Coi nhãn tương hợp của người sinh `23:00–23:59` là kết quả duy nhất không phụ thuộc quy ước |

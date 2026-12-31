# Chuyên Khảo 15 — 51 Kỳ Lập Xuân (2000–2050), Độ Nhạy EoT 1 Phút & 4 Mùa Thiên Văn Kepler

- **Mã thí nghiệm:** `TN36–TN37` · **Dữ liệu gốc:** `docs/nghien-cuu-bat-tu/so-lieu-dot-15.json` (`7.198 B`, SHA-256: `3183a741f629dc2c9761ae9a78058fb83ccc1c0fecdae070e118937011c24c76`)
- **Phạm vi:** `0` dữ liệu cá nhân, `0` gọi mô hình ngôn ngữ lớn trả phí, tái lập 100% từ mã nguồn thiên văn và âm lịch công cộng (`core/tiet_khi.py`, `core/lunar_calendar.py`, `core/true_solar_time.py`).

## Tóm tắt kết quả cốt lõi

1. **Trong `51` năm (`2000–2050`), Lập Xuân chia đối xứng quanh Tết Nguyên Đán:** **`25` năm (`49,02%`)** Lập Xuân đến trước Tết, **`1` năm** trùng đúng ngày Tết, và **`25` năm (`49,02%`)** đến sau Tết (chênh lệch `Tết − Lập Xuân` nằm trong `[-13, +15]` ngày).
2. **Đà Nẵng là điểm cân bằng bất ngờ vào dịp Lập Xuân, còn Điện Biên dễ lệch nhất:** vì Phương trình thời gian (`EoT`) đầu tháng 2 khoảng `-14` phút triệt tiêu gần trọn độ lệch kinh độ `+12,88` phút của Đà Nẵng, **`0/51` (`0,00%`)** năm Lập Xuân ở Đà Nẵng bị đổi Chi giờ, trong khi **Điện Biên** bị đổi **`10/51` (`19,61%`)** năm (và năm **`2042`** đổi cả ngày dương). Tính gộp cả `6` mốc, **`11/51`** năm có ít nhất `1` mốc bị lật Chi giờ Lập Xuân.
3. **So sánh `EoT` xấp xỉ 3 số hạng với Spencer (1971) / NOAA và đối chiếu lại bằng Meeus Eq. 28.3:** công thức **Spencer (1971) / NOAA** (tính theo phút làm tròn nguyên) cho `2` ca lật Chi giờ (`2004` Phú Yên `+3` → `+4` phút, `2025` Hà Nội `-11` → `-10` phút); tuy nhiên khi kiểm định lại bằng **Meeus Eq. 28.3 thật**, **`2004` Phú Yên KHÔNG lật** (`EoT = -13,8975`, tổng `+3,3025` → `+3` phút, `18:59:30`, vẫn **Dậu**), còn **`2025` Hà Nội** chỉ lật do làm tròn phút nguyên (`-10,5539` → `-11` vs `-10,4516` → `-10`; tính giây thực **`20:59:45`** vẫn **Tuất** — **`0/306`** ca lật theo giây thực).
4. **Đo `50` chu kỳ trọn (`2000–2049`), mùa Hạ dài hơn mùa Đông `5,3420` ngày (`+6,03%`):** tổng năm nhiệt đới trung bình đúng **`365,2425`** ngày, bác bỏ giả định chia đều `25%` mỗi mùa trong mọi kiểm định tỷ lệ nền Bát Tự.

---

## Thí nghiệm `TN36` — `51` kỳ Lập Xuân (`2000–2050`) qua `6` mốc kinh độ Việt Nam

### 1) Phân bố Lập Xuân so với Mùng 1 Tết
- **Lập Xuân trước Tết:** **`25/51`** (`49,02%`).
- **Lập Xuân trùng đúng ngày Tết:** **`1/51`**.
- **Lập Xuân sau Tết:** **`25/51`** (`49,02%`).
- **Khoảng chênh `Tết − Lập Xuân`:** **`-13` ngày** đến **`+15` ngày**.

### 2) Tỷ lệ năm Lập Xuân bị lật Chi giờ / ngày dương khi đổi sang Giờ Mặt Trời Thật

| Địa danh | Kinh độ (°E) | Số năm lật Chi giờ (`/51`) | Tỷ lệ | Số năm lật ngày dương | Năm tiêu biểu |
|---|---:|---:|---:|---:|---|
| Điện Biên | `103,02` | **`10`** | `19,61%` | `1` (`2042`) | `2003` (Mùi→Ngọ), `2013` (Tý→Hợi), `2014` (Mão→Dần) |
| Kinh tuyến chuẩn `105°E` | `105,00` | **`8`** | `15,69%` | `1` (`2042`) | `2003` (Mùi→Ngọ), `2013` (Tý→Hợi), `2014` (Mão→Dần) |
| Hà Nội | `105,85` | **`6`** | `11,76%` | `0` | `2003` (Mùi→Ngọ), `2014` (Mão→Dần), `2025` (Hợi→Tuất) |
| TP.HCM | `106,70` | **`5`** | `9,80%` | `0` | `2003` (Mùi→Ngọ), `2014` (Mão→Dần), `2026` (Dần→Sửu) |
| Đà Nẵng | `108,22` | **`0`** | `0,00%` | `0` | — (cân bằng `EoT ≈ -14p` vs kinh độ `+12,88p`) |
| Phú Yên | `109,30` | **`1`** | `1,96%` | `0` | `2015` (Tỵ→Ngọ, `10:58:26 → 11:01:26`) |

### 3) Kiểm định ngược sai số `EoT` (xấp xỉ 3 số hạng vs Spencer 1971 / NOAA & Meeus Eq. 28.3)
Trong `51` năm × `6` mốc = `306` phép thử Lập Xuân, công thức **Spencer (1971) / NOAA** (làm tròn phút nguyên) cho đúng **`2` trường hợp** lệch làm tròn `1` phút:
- **`2004` · Phú Yên** (`2004-02-04 18:56:12` `UTC+7`): công thức hiện hành **`+3` phút (Dậu)** vs Spencer/NOAA **`+4` phút (Tuất)**.
- **`2025` · Hà Nội** (`2025-02-03 21:10:13` `UTC+7`): công thức hiện hành **`-11` phút (Tuất)** vs Spencer/NOAA **`-10` phút (Hợi)**.

**Đính chính đối chiếu Meeus *Astronomical Algorithms* Eq. 28.3** (kiểm định `1992-10-13T00:00Z = +13,711` phút):
- **`2004` · Phú Yên:** `EoT = -13,8975`, tổng `+3,3025` → làm tròn **`+3` phút** (`18:59:30`), **vẫn Dậu (không lật)**.
- **`2025` · Hà Nội:** `EoT = -13,8516`, tổng `-10,4516` → làm tròn **`-10` phút** (Hợi), nhưng tính giây thực **`20:59:45` vẫn Tuất**.
- Tổng hợp cả `306` ca dưới Meeus Eq. 28.3: **`1/306`** lật khi làm tròn phút nguyên, **`0/306`** lật khi tính giây thực.

---

## Thí nghiệm `TN37` — Độ dài `4` mùa thiên văn (`50` chu kỳ trọn `2000–2049`, Định luật Kepler 2)

| Mùa thiên văn | Ranh tiết khí | Trung bình (ngày) | Ngắn nhất (ngày) | Dài nhất (ngày) | Tỷ trọng trong năm |
|---|---|---:|---:|---:|---:|
| **Xuân** | Lập Xuân → Lập Hạ | `90,6554` | `90,6317` | `90,6778` | `24,82%` |
| **Hạ** | Lập Hạ → Lập Thu | **`94,0025`** | `93,9898` | `94,0119` | **`25,74%`** |
| **Thu** | Lập Thu → Lập Đông | `91,9242` | `91,9021` | `91,9455` | `25,17%` |
| **Đông** | Lập Đông → Lập Xuân sau | **`88,6605`** | `88,6503` | `88,6704` | **`24,27%`** |
| **Tổng cộng** | Năm nhiệt đới | **`365,2425`** | — | — | `100,00%` |

- **Hạ − Đông:** **`+5,3420` ngày** (mùa Hạ dài hơn mùa Đông **`+6,03%`**), do Trái Đất chuyển động chậm hơn gần điểm viễn nhật (mùa Hạ Bắc bán cầu) và nhanh hơn gần điểm cận nhật (mùa Đông Bắc bán cầu).

---

## Bảng phân loại 3 cột

| 1. Đã chứng minh chắc chắn | 2. Giả thuyết mở đợt sau (kèm điều kiện bác bỏ) | 3. Ngộ nhận cần tránh |
|---|---|---|
| `2000–2050`: Lập Xuân trước Tết `25/51` (`49,02%`), trùng Tết `1/51` (`2038`), sau Tết `25/51` (`49,02%`). | Kiểm định nâng cấp hàm `EoT` trong sản phẩm sang Meeus Eq. 28.3 và giữ độ chính xác giây thực khi sát ranh giờ. | Nghĩ rằng «Tết luôn trước Lập Xuân» hoặc «giao Lập Xuân chỉ đổi ở `1` giờ thống nhất cho cả nước». |
| `11/51` năm có ít nhất `1` mốc Việt Nam lật Chi giờ Lập Xuân khi bật Giờ Mặt Trời Thật; Đà Nẵng `0/51` vs Điện Biên `10/51` (`19,61%`). | Lập bảng cảnh báo năm/giờ ranh `±15` phút ngay trên giao diện xem lá số cho sinh nhật sát Lập Xuân. | Đồng nhất chuỗi Spencer (1971) / NOAA với Meeus hoặc bỏ qua hiệu ứng làm tròn phút nguyên (`2004` Phú Yên không lật dưới Meeus; `0/306` lật theo giây thực). |
| `50` chu kỳ `2000–2049`: Hạ `94,0025` ngày vs Đông `88,6605` ngày (dài hơn `5,3420` ngày, **`+6,03%`**), tổng năm `365,2425` ngày. | Giữ hiệu chỉnh mùa không đều trong mọi phép kiểm tỷ lệ nền Chi tháng/Ngũ hành. | Giả định `4` mùa bằng nhau `25%/25%/25%/25%` khi tính xác suất nền Bát Tự. |

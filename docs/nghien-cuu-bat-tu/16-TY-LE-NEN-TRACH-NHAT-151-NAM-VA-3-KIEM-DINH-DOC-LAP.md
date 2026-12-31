# Chuyên Khảo 16 — Tỷ Lệ Nền Trạch Nhật Hiệp Kỷ (151 Năm, 55.152 Ngày) & 3 Kiểm Định Độc Lập

- **Mã thí nghiệm:** `TN38–TN39` · **Dữ liệu gốc:** `docs/nghien-cuu-bat-tu/so-lieu-dot-16.json` (`3.800 B`, SHA-256: `c3c82d5e5916c874899a727ae07daea50f85a74eb26f1bde7d2b93af77ed2e4f`)
- **Phạm vi:** `0` dữ liệu cá nhân, `0` gọi mô hình ngôn ngữ lớn trả phí, tái lập 100% từ mã nguồn Trạch Nhật công cộng (`engine/phong_thuy/trach_nhat.py`).

## Tóm tắt kết quả cốt lõi

1. **Tỷ lệ nền chính xác trên toàn bộ `151` năm (`1900–2050`, `55.152` ngày):** **`Hoàng Đạo` = `50,01%` (`27.579`)**, **có cờ kỵ = `38,06%` (`20.993`)**, **`Hoàng Đạo sạch cờ` = `30,98%` (`17.085`)**, trong đó điểm dương = `24,11%` (`13.296`). Điểm tổng hợp có trung bình hơi âm **`-0,1744`** (biên độ `[-6, +3]`), với nhãn *Thuận lợi (tham khảo)* chỉ chiếm **`6.951/55.152` (`12,60%`)**.
2. **Năm Đinh Mùi `2027` (`354` ngày) hoàn toàn bình thường về lịch Trạch Nhật:** đối chiếu với nền `151` năm cho **`z = +0,211`** (Hoàng Đạo `50,56%`), **`z = -0,191`** (cờ kỵ `37,57%`), **`z = -0,306`** (Hoàng Đạo sạch cờ `30,23%`). Không có bất kỳ dấu hiệu «năm xấu khác thường» nào (`|z| <= 0,31`).
3. **Ba lớp chọn ngày (`Hoàng Đạo`, `cờ kỵ`, `28 Tú`, `12 Trực`) độc lập thống kê gần như tuyệt đối trên `55.152` ngày:**
   - `Hoàng Đạo` vs `cờ kỵ`: `38,05%` vs `38,08%` (**`χ² = 0,004`**, `df = 1`, `φ = -0,0003`).
   - `Hoàng Đạo` vs `28 Tú` (`cat`): **`50,00%` vs `50,00%`** (**`χ² = 0,000`**, `df = 1`, `φ = 0,0000`).
   - `Hoàng Đạo` vs `12 Trực`: **`χ² = 0,21`** (`df = 11`), mọi Trực nằm sát **`49,85%..50,14%`**.

---

## Thí nghiệm `TN38` — Tỷ lệ nền `151` năm (`1900–2050`, `55.152` ngày)

| Chỉ tiêu | Số ngày (`/55.152`) | Tỷ lệ |
|---|---:|---:|
| Ngày **Hoàng Đạo** | `27.579` | **`50,01%`** |
| Ngày có ít nhất `1` **cờ kỵ truyền thống** | `20.993` | **`38,06%`** |
| — *Tam Nương* | `11.206` | `20,32%` |
| — *Nguyệt Kỵ* | `5.603` | `10,16%` |
| — *Nguyệt Phá* | `4.589` | `8,32%` |
| — *Dương Công Kỵ Nhật* | `2.024` | `3,67%` |
| Ngày **Hoàng Đạo sạch cờ** | `17.085` | **`30,98%`** |
| Ngày **Hoàng Đạo sạch cờ** và `summary_score > 0` | `13.296` | `24,11%` |
| `28 Tú` phân loại `cat` / `luu_y` | `27.576` / `27.576` | `50,00%` / `50,00%` |
| `12 Trực` (cực tiểu *Phá* → cực đại *Khai / Định*) | `4.589..4.601` | `~8,33%`/Trực |

### Phân bố điểm & nhãn tổng hợp (`summary_score ∈ [-6, +3]`, trung bình **`-0,1744`**)
- Điểm dương: **`38,62%`** · Điểm `0`: **`18,95%`** · Điểm âm: **`42,43%`**.
- Nhãn *Thuận lợi (tham khảo)*: **`6.951` (`12,60%`)** · *Bình hòa*: **`27.208` (`49,33%`)** · *Nên cân nhắc / ưu tiên việc gọn nhẹ*: **`20.993` (`38,06%`)**.

### Đối chiếu năm âm lịch Đinh Mùi `2027` (`354` ngày, Chuyên khảo 13) vs nền `151` năm

| Chỉ tiêu | Nền `151` năm | Đinh Mùi `2027` | Độ lệch chuẩn hóa `z` |
|---|---:|---:|---:|
| Hoàng Đạo | `50,01%` | `50,56%` | **`+0,211`** |
| Có cờ kỵ | `38,06%` | `37,57%` | **`-0,191`** |
| Hoàng Đạo sạch cờ | `30,98%` | `30,23%` | **`-0,306`** |

---

## Thí nghiệm `TN39` — Kiểm định độc lập thống kê (`χ²`) trên `55.152` ngày

| Cặp yếu tố | Bảng đếm / Tỷ lệ so sánh | `χ²` | Bậc tự do | Hệ số `φ` | Kết luận |
|---|---|---:|---:|---:|---|
| `Hoàng Đạo` × `Cờ kỵ` | Có cờ trên Hoàng Đạo: **`38,05%`** vs Hắc Đạo: **`38,08%`** | **`0,004`** | `1` | `-0,0003` | Độc lập |
| `Hoàng Đạo` × `28 Tú (cat)` | *Cát* trên Hoàng Đạo: **`50,00%`** vs Hắc Đạo: **`50,00%`** | **`0,000`** | `1` | `0,0000` | Độc lập tuyệt đối |
| `Hoàng Đạo` × `12 Trực` | Mọi Trực từ *Bế* **`49,85%`** đến *Chấp* **`50,14%`** | **`0,21`** | `11` | — | Độc lập |

*(Chú thích bảng `2×2`: `[Hắc sạch, Hắc cờ, Hoàng sạch, Hoàng cờ] = [17.074, 10.499, 17.085, 10.494]`; `[Hắc lưu ý, Hắc cát, Hoàng lưu ý, Hoàng cát] = [13.787, 13.786, 13.789, 13.790]`. Giá trị `χ²` sát `0` với `28 Tú` và `12 Trực` phản ánh sự triệt tiêu đại số giữa hai vòng tất định lệch pha đều mod `12` / mod `28`, không phải ngẫu nhiên lấy mẫu.)*

---

## Bảng phân loại 3 cột

| 1. Đã chứng minh chắc chắn | 2. Giả thuyết mở đợt sau (kèm điều kiện bác bỏ) | 3. Ngộ nhận cần tránh |
|---|---|---|
| Nền `151` năm (`55.152` ngày): Hoàng Đạo `50,01%`, có cờ kỵ `38,06%`, Hoàng Đạo sạch cờ `30,98%`, nhãn *Thuận lợi* `12,60%`, điểm TB `-0,1744`. | Đánh giá tỷ lệ nền riêng cho từng mục đích (*cưới hỏi*, *khai trương*, *động thổ*) xem quy tắc lọc có quá chặt (`< 5%`) hay không. | Nghĩ rằng «năm Đinh Mùi 2027 đặc biệt hiếm ngày lành» (`∣z∣ <= 0,31` so với nền `151` năm). |
| `Hoàng Đạo` hoàn toàn độc lập với `cờ kỵ` (`χ² = 0,004`), `28 Tú` (`χ² = 0,000`) và `12 Trực` (`χ² = 0,21`). | Không cần tìm mối liên hệ nội tại giữa `3` vòng lịch rời rạc; giữ nguyên hiển thị tách biệt từng lớp kèm tỷ lệ nền trên giao diện. | Tưởng rằng «chọn ngày Hoàng Đạo là tự động tránh được Tam Nương/Nguyệt Kỵ hoặc chắc chắn gặp sao Cát» (`38,05%` vẫn dính cờ kỵ, `50%` vẫn gặp sao *lưu ý*). |

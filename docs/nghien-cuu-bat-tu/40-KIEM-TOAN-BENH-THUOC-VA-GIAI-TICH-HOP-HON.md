# Chuyên khảo 40 — Kiểm Toán *Bệnh–Thuốc* (`518.400` Bộ) & Giải Tích Điểm Nền *Hợp Hôn*

> **Đợt 160 (`TN87–TN88`)** · Hoàn tất cột mốc **40 chuyên khảo** nghiên cứu thực chứng Bát Tự: **(1)** kiểm toán toàn bộ **`518.400` bộ Bát Tự hợp lệ** (chuẩn *Ngũ Hổ Độn* và *Ngũ Thử Độn*) cho bộ dò *Bệnh–Thuốc* (*Trích Thiên Tủy* chương 18: *«Hữu bệnh phương vi quý»*), đối chiếu trên **`386` dòng (`219` câu đầu)** *Trích Thiên Tủy*; **(2)** giải tích chính xác `3` tầng tĩnh của bộ chấm *Hợp Hôn* (`3.600` cặp *Nạp Âm* năm, `100` cặp *Can ngày*, `144` cặp *Chi ngày*) để giải thích bằng đại số độ lệch dương của thang điểm · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN87` — Kiểm toán *Bệnh–Thuốc* trên **`518.400` bộ** & **`386` / `219` dòng**

### 1.1. Tỷ lệ nền chính xác `4` mức đánh giá & `5` loại bệnh

| Mức đánh giá *Bệnh–Thuốc* | Số lá số (`518.400` bộ) | Tỷ lệ |
|---|---:|---:|
| *Khó đoán* (không bệnh, không thuốc) | **`357.902`** | **`69,04%`** |
| *Quý* (có bệnh và đủ thuốc) | `117.477` | `22,66%` |
| *Rất hung* (chưa đủ thuốc) | `42.082` | `8,12%` |
| *Trung bình* (có bệnh đủ thuốc nhiều hơn thiếu) | `939` | `0,18%` |

Phân bố số bệnh trên mỗi lá: `0` bệnh **`357.902` (`69,04%`)** · `1` bệnh `135.980` (`26,23%`) · `2` bệnh `20.718` (`4,00%`) · `3` bệnh `3.800` (`0,73%`).

| Loại bệnh cấu trúc | Số lá số (`518.400` bộ) | Tỷ lệ | Đã có thuốc (trên số ca mắc) |
|---|---:|---:|---:|
| *Nguyên lưu tắc mạch* | **`119.575`** | **`23,07%`** | `99.523` (`83,23%`) |
| *Hư phù* (nhật chủ không gốc) | `45.915` | `8,86%` | `32.241` (`70,22%`) |
| *Tài nhiều khắc Ấn* | `9.693` | `1,87%` | `3.500` (`36,11%`) |
| *Quan Sát vượng + Ấn vô lực* | `8.255` | `1,59%` | `5.132` (`62,17%`) |
| *Tỷ Kiếp đoạt Tài* | `5.378` | `1,04%` | `1.126` (`20,94%`) |

### 1.2. Kiểm định trên `386` dòng & `219` câu đầu *Trích Thiên Tủy* (`0/10` bệnh đạt `p < 0,05`)

| Mức đánh giá | `386` dòng (tốt / tổng) | Tỷ lệ tốt | `219` câu đầu (tốt / tổng) | Tỷ lệ tốt |
|---|---:|---:|---:|---:|
| *Quý* (đủ thuốc) | `45/88` | `51,14%` | **`26/51`** | **`50,98%`** |
| *Trung bình* | `2/3` | `66,67%` | `1/1` | `100,00%` |
| *Khó đoán* (không bệnh) | `137/262` | `52,29%` | `91/149` | `61,07%` |
| *Rất hung* (chưa thuốc) | `16/33` | `48,48%` | **`13/18`** | **`72,22%`** |
| Kiểm định `χ²` `4` mức | — | `p = 0,929403` | — | `p = 0,310667` |
| *Quý* so với phần còn lại (`Fisher`) | `−0,88` điểm `%` | `p = 0,903865` | `−11,52` điểm `%` | `p = 0,146578` |

- Không có bất kỳ loại bệnh đơn lẻ nào đạt `p < 0,05` trên cả `386` dòng lẫn `219` câu đầu: *Hư phù* (`58,82%`, `p = 0,473192` / `70,59%`, `p = 0,443771`), *Nguyên lưu tắc mạch* (`47,25%`, `p = 0,338751` / `54,72%`, `p = 0,422808`), *Quan Sát vượng + Ấn vô lực* (`72,73%`, `p = 0,223263` / `83,33%`, `p = 0,405377`), *Tài nhiều khắc Ấn* (`1/1 = 100,00%`, `p = 1,000000`), *Tỷ Kiếp đoạt Tài* (`55,56%`, `p = 1,000000` / `60,00%`, `p = 1,000000`).
- **Đáng chú ý:** ở `219` câu đầu, nhóm mang nhãn *«quý»* (`50,98%`) thậm chí còn thấp hơn cả *«khó đoán»* (`61,07%`) lẫn *«rất hung»* (`72,22%`) — chưa có bằng chứng cho thấy quy tắc chấm `quý / rất hung` hiện tại phân biệt được vận tốt theo Nhậm Thiết Tiều.

---

## 2. Kết quả `TN88` — Giải tích chính xác `3` tầng tĩnh của bộ chấm *Hợp Hôn*

| Tầng chấm điểm | Không gian đầy đủ | Phân bố chính xác | Trọng số điểm | Kỳ vọng đóng góp |
|---|---:|---|---:|---:|
| *Nạp Âm* trụ năm | `3.600` (`60 × 60`) | *Lành* `1.440` (`40,00%`) · *Trung* `720` (`20,00%`) · *Căng* `1.440` (`40,00%`) | `+2 / 0 / −1` | **`+0,40`** |
| *Can ngày* (*Nhật chủ*) | `100` (`10 × 10`) | *Hợp can* `10` (`10,00%`) · *Lành* `40` (`40,00%`) · *Trung* `20` (`20,00%`) · *Căng* `30` (`30,00%`) | `+3 / +1 / 0 / −1` | **`+0,40`** |
| *Cung phối* (chi ngày) | `144` (`12 × 12`) | `+2`: `34` (`23,61%`) · `0`: `82` (`56,94%`) · `−2`: `22` (`15,28%`) · `−4`: `6` (`4,17%`) | `±2` mỗi quan hệ | **`0,00`** |
| **Tổng `3` tầng tĩnh** | — | Chưa tính `3` tầng động cộng **không âm `[0, +4]`** *(nam–nữ; cùng giới `[0, +2]`)* | — | **`+0,80`** |

- **Hệ quả đại số đẹp mắt:** riêng tầng *Cung phối* cân bằng tuyệt đối (`(34 × 2 − 22 × 2 − 6 × 4) / 144 = 0/144 = 0,00`). Độ lệch dương bắt nguồn từ việc *Nạp Âm* thưởng `+2` nhưng chỉ phạt `−1` (`+0,40`), *Ngũ hợp can* kéo `10` cặp từ *Căng* sang `+3` (`+0,40`), cộng thêm `3` tầng động (*bổ khuyết ngũ hành*, *chung dụng thần*, *khớp sao vợ/chồng*) chỉ nhận giá trị từ `0` đến `+4` với cặp nam–nữ (và `0` đến `+2` với cặp cùng giới do không chấm *khớp sao vợ/chồng*) — lý giải trọn vẹn vì sao hơn một nửa cặp ngẫu nhiên đạt *«thuận»* hoặc *«rất thuận»*.

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| **`69,04%`** toàn bộ lá số (`357.902/518.400`) rơi vào mức *khó đoán*; **`0/10`** phép từng bệnh và **`0/2`** phép `χ²` mức đánh giá đạt `p < 0,05` trên *Trích Thiên Tủy*. | Ghi chú ngắn tỷ lệ nền `69,04%` / `22,66%` / `8,12%` cạnh nhãn *Bệnh–Thuốc* nếu mục này hiển thị trực tiếp cho người đọc. | Hiểu nhãn *«quý»* (`22,66%`) như bảo chứng vận tốt hay nhãn *«rất hung»* (`8,12%`) như điềm xấu — trên `219` câu đầu *TTT*, `rất hung` thậm chí đạt `72,22%` còn `quý` chỉ `50,98%`. |
| Ba tầng tĩnh của bộ chấm *Hợp Hôn* có kỳ vọng đúng **`+0,80`** (`+0,40` + `+0,40` + `0,00`), chưa tính dải cộng **`[0, +4]`** *(nam–nữ)* hay **`[0, +2]`** *(cùng giới)* từ `3` tầng động. | Nên giữ nguyên chú thích tỷ lệ nền ngay trong kết quả *Hợp Hôn* để chống ảo giác *«hợp hiếm»*. | Coi điểm *«thuận / rất thuận»* ở phép so `2` lá số là dấu hiệu hiếm gặp — cấu trúc thang điểm tự động đẩy kỳ vọng lên trên mốc `0`. |

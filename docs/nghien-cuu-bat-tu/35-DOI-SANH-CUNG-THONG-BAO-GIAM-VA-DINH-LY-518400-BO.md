# Chuyên khảo 35 — Đối Sánh Gốc *Cùng Thông Bảo Giám* (`101` Ô), Định Lý `518.400` Bộ & `5-fold GroupKFold`

> **Đợt 147 (`TN77–TN78`)** · Đối chiếu trực tiếp bản gốc *Cùng Thông Bảo Giám* (`101` ô) với bảng Thiệu Vĩ Hoa (`BANG_DIEU_HAU`, `120` ô), chứng minh **định lý va chạm *Lục Xung* trên cả `4` trụ** bằng quét chính xác toàn bộ **`518.400` bộ Bát Tự hợp lệ**, và chạy đấu trường ngoài mẫu `5-fold GroupKFold` (nhóm theo lá) trên `353` dòng và `202` câu đầu sạch cụm · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN77` — Tái lập nghịch lý ngay trên bản gốc *Cùng Thông Bảo Giám* & định lý `518.400` bộ

### 1.1. *Cùng Thông Bảo Giám* (`101` ô) vs `BANG_DIEU_HAU` (`120` ô)

- **Độ phủ & trùng khớp:** *Cùng Thông Bảo Giám* thiếu **`19` ô** so với `BANG_DIEU_HAU`: *Kỷ* thiếu `9` tháng (`4–12`), *Đinh* thiếu `5` tháng (`6, 8, 9, 10, 12`), *Mậu* thiếu `4` tháng (`1, 2, 11, 12`), và *Ất* thiếu `1` tháng (`12`). Trong `101` ô chung:
  - Trùng ít nhất `1` can: **`99/101` (`98,02%`)**.
  - Trùng đúng **can đầu tiên**: chỉ **`56/101` (`55,45%`)**; trùng **hành đầu tiên**: **`57/101` (`56,44%`)**.
- **Nghịch lý lặp lại y hệt trên bản gốc *Cùng Thông Bảo Giám* (`353/386` dòng thuộc `101` ô phủ — khác tập `353` dòng có *Địa chi*):**
  - Toàn tập phủ: `91/205` (`44,39%`) vs `90/148` (`60,81%`), **`−16,42` điểm `%`**, `Fisher p thô = 0,002550`.
  - **Dải cân bằng `40%–80%`:** `58/103` (`56,31%`) vs `44/76` (`57,89%`), **`−1,58` điểm `%`**, `Fisher p = 0,879253` (hoàn toàn phẳng!).
  - **Dải cực vượng `>= 80%`:** `10/42` (`23,81%`) vs `21/32` (`65,62%`), **`−41,82` điểm `%`**, `Fisher p thô = 0,000390`.
  - *Kết luận:* nghịch lý phát hiện ở Chuyên khảo 34 **không** phải do lỗi chép bảng Thiệu Vĩ Hoa, mà bắt nguồn từ xung đột nguyên lý giữa phép *Điều hầu* (*Cùng Thông Bảo Giám*) và triết lý *thuận thế* (*Trích Thiên Tủy*).

### 1.2. Định lý va chạm *Lục Xung* trên cả `4` trụ trên toàn bộ **`518.400` bộ Bát Tự**

| Mùa sinh | Xác suất chi hành *Điều hầu* chính xung `>= 1` trụ | Xác suất chọn ngẫu nhiên `1` chi | Chênh lệch (điểm `%`) |
|---|---:|---:|---:|
| **Toàn bộ `518.400` bộ** | **`33,89%`** | **`29,39%`** | **`+4,49`** *(tính trên số chưa làm tròn)* |
| **Mùa Hạ** | **`43,51%`** | `29,39%` | **`+14,12`** |
| **Mùa Đông** | **`35,81%`** | `29,39%` | **`+6,42`** |
| Mùa Xuân | `29,28%` | `29,39%` | `−0,12` *(tính trên số chưa làm tròn)* |
| Mùa Thu | `26,94%` | `29,39%` | `−2,45` |

Chỉ từ toán tổ hợp thuần túy (chưa đụng tới bất kỳ lời bình nào!), chọn một *Địa chi* thuộc hành *Điều hầu* chính vào mùa Hạ làm **tăng xác suất xung ít nhất `1` trong `4` trụ bản mệnh thêm `+14,12` điểm `%` (`43,51%` vs `29,39%`)**, mùa Đông tăng **`+6,42` điểm `%` (`35,81%` vs `29,39%`)**.

---

## 2. Kết quả `TN78` — Đấu trường ngoài mẫu `5-fold GroupKFold` (giới hạn khiêm tốn của mọi mô hình cổ điển)

| Tập / Mô hình hồi quy logistic `L2` (tách cụm theo lá) | `AUROC` | `Log-Loss` | Độ chính xác |
|---|---:|---:|---:|
| `353` dòng (`209` lá) · *Phù ức* | `0,4836` | `0,6964` | `50,99%` |
| `353` dòng · *Tòng `>= 80%`* | `0,5166` | `0,6919` | `54,96%` |
| `353` dòng · *Không Lục Xung* | `0,5494` | `0,6798` | `59,21%` |
| `353` dòng · *Không Xung + Phù ức* | `0,5652` | `0,6834` | `59,21%` |
| `353` dòng · *Không Xung + Tòng `>= 80%`* *(thăm dò)* | `0,5776` | `0,6785` | `59,21%` |
| `353` dòng · *Không Xung + Điều hầu* *(âm)* | **`0,5847`** | **`0,6762`** | `59,21%` |
| `202` câu đầu sạch cụm · *Phù ức* | `0,4870` | `0,6714` | `61,39%` |
| `202` câu đầu · *Tòng `>= 80%`* | `0,5080` | `0,6713` | `61,39%` |
| `202` câu đầu · *Không Lục Xung* | `0,5247` | `0,6622` | `58,42%` |
| `202` câu đầu · *Không Xung + Phù ức* | `0,5618` | `0,6592` | `61,88%` |
| `202` câu đầu · *Không Xung + Tòng `>= 80%`* *(thăm dò)* | `0,5506` | `0,6621` | **`65,84%`** |
| `202` câu đầu · *Không Xung + Điều hầu* *(âm)* | **`0,5767`** | **`0,6577`** | `65,35%` |

*(Cần lưu ý: ngưỡng nền lớp đa số trên `202` câu đầu là `61,39%`; cả «Phù ức» và «Tòng >= 80%» đơn lẻ đều đạt `61,39%` chủ yếu do dự báo nhãn đa số. Riêng mô hình «Không Xung + Điều hầu (âm)» học được trọng số âm cho Điều hầu ngay trong các phần huấn luyện trên Trích Thiên Tủy — phần lớn do nhóm cực vượng `>= 80%` kéo xuống — nên chỉ có giá trị mô tả trần trong bộ sách cổ này. Ngay cả tổ hợp `2` biến tốt nhất ngoài mẫu cũng chỉ đạt `AUROC = 0,55–0,58` — mức cải thiện rất khiêm tốn và hoàn toàn chưa chứng minh khả năng dự đoán đời sống thật.)*

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Trên **`518.400` bộ Bát Tự hợp lệ**, chọn chi thuộc hành *Điều hầu* chính tự đẩy xác suất xung `>= 1` trụ bản mệnh lên **`33,89%`** vs `29,39%` ngẫu nhiên (**Mùa Hạ `43,51%`**, **`+14,12` điểm `%`**; **Mùa Đông `35,81%`**, **`+6,42` điểm `%`**) | Tổng hợp thêm dữ liệu kiểm chứng **ngoài** *Trích Thiên Tủy* (ví dụ cổ thư phái *Cùng Thông Bảo Giám* hoặc *Tử Bình Chân Thuyên*) trước khi cân nhắc thay đổi thứ tự ưu tiên giữa các trường phái | Đổ lỗi nghịch lý *Điều hầu* cho lỗi in bảng Thiệu Vĩ Hoa — bản gốc *Cùng Thông Bảo Giám* (`101` ô, trùng `98,02%` ít nhất `1` can, `55,45%` can đầu) cũng cho **`44,39%` vs `60,81%`**, phẳng ở `40%–80%` (`56,31%` vs `57,89%`) và sụt **`−41,82` điểm `%`** ở `>= 80%` |
| Trên `202` câu đầu sạch cụm (`5-fold GroupKFold`), ngay cả tổ hợp `2` biến tốt nhất cũng chỉ đạt **`AUROC = 0,5506–0,5767`** (so với `0,50` tung đồng xu) | Tiếp tục ghi rõ giới hạn `AUROC ~0,55–0,58` khi biên tập ấn bản tổng tập `v13.0` | Kỳ vọng các quy tắc cổ điển đơn giản dự báo chính xác cao từng chặng vận (`> 70%–80%`) ngoài mẫu trên lá số mới |

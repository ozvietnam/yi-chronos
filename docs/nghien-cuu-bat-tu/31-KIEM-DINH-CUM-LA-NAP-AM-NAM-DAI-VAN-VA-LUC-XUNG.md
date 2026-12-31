# Chuyên khảo 31 — Kiểm Định Cụm Lá Cho *Nạp Âm Năm – Đại Vận* Đối Sánh *Lục Xung* (`269 / 199 / 144` Dòng)

> **Đợt 142 (`TN69–TN70`)** · Kiểm tra lại **giả thuyết mở duy nhất** từ Chuyên khảo 30 (*Nạp Âm Năm – Đại Vận tương khắc*, trước đó chỉ hoán vị cấp dòng `m = 2: p_Bonf = 0,0354`, `m = 5: p_Bonf = 0,0885`) bằng trọn bộ phép thử **bền vững theo cụm lá**: hoán vị **cấp lá** (`MC = 20.000`, `Bonferroni m = 3`), `bootstrap` cụm lá (`B = 10.000`), kiểm định phân tầng `CMH`, kiểm định dấu **nội lá**, phân tách `5` hướng sinh–khắc, loại từ mất mát, và `5-fold GroupKFold` (nhóm theo lá) trên *Trích Thiên Tủy Xiển Vi* · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN69` — Tín hiệu *Nạp Âm Năm – Đại Vận* qua góc nhìn cụm lá (thấy rõ hai nửa mâu thuẫn!)

### 1.1. Hoán vị cấp lá (`MC = 20.000`, `Bonferroni m = 3`) & `bootstrap` cụm lá (`B = 10.000`)

| Tập dữ liệu (đủ trụ Can–Chi) | Số lá / dòng | Có khắc → vận tốt | Không khắc → vận tốt | Chênh lệch | `MC` cấp lá `p` (`p_Bonf`) | `Bootstrap 95% CI` (`p`) |
|---|---:|---:|---:|---:|---:|---:|
| Tất cả đủ trụ (`269`) | `173 / 269` | `48/103` (`46,60%`) | `101/166` (`60,84%`) | `−14,24` điểm `%` | `0,030298` (`0,090895`) | `[−27,00; −1,10]` (`0,0326`) |
| Đơn chi đủ trụ (`199`) | `145 / 199` | `27/72` (`37,50%`) | `70/127` (`55,12%`) | `−17,62` điểm `%` | `0,028049` (`0,084146`) | `[−32,46; −2,31]` (`0,0248`) |
| Không xung hậu nghiệm (`144`) | `118 / 144` | `21/55` (`38,18%`) | `56/89` (`62,92%`) | `−24,74` điểm `%` | `0,006400` (`0,019199`) | `[−41,10; −7,65]` (`0,0044`) |
| *Đối chứng: Lục Xung (`199`)* | `145 / 199` | — | — | `−17,11` điểm `%` | — | `[−31,62; −1,66]` (`0,0272`) |

- **Trên cả hai tập tiền định (`269` và `199`):** hoán vị cấp lá (`p_Bonf = 0,090895` và `0,084146`) **chưa vượt ngưỡng `Bonferroni 0,05`**, dù `bootstrap` cụm lá có khoảng tin cậy `95%` đều nằm dưới `0` (`p = 0,0326` và `0,0248`). Riêng tập `144` dòng không có *Lục Xung* đạt `p_Bonf = 0,019199`, nhưng cần nhấn mạnh đây là **tập con hậu nghiệm** phát hiện ở Chuyên khảo 30 nên không dùng một mình để kết luận dứt điểm.
- **Kiểm định phân tầng `CMH` theo *Lục Xung* (`199` dòng):** **`χ² = 6,5411`**, **`OR = 0,4638`**, **`p = 0,010541`**.

### 1.2. Đối xứng `5` hướng sinh–khắc & kiểm tra loại từ mất mát (`199` dòng đơn chi)

- **Phân tách `5` hướng *Nạp Âm Năm – Đại Vận*:**
  - *Năm sinh Vận:* `27/43` (`62,79%`)
  - *Vận sinh Năm:* `21/40` (`52,50%`)
  - *Tỷ hòa:* `22/44` (`50,00%`)
  - *Vận khắc Năm:* `14/36` (`38,89%`)
  - *Năm khắc Vận:* `13/36` (`36,11%`)
  - Hai chiều tương khắc đối xứng gần sát nhau (`36,11%` và `38,89%`), đều thấp hơn cả ba nhóm không khắc (`50,00%–62,79%`).
- **Loại các dòng chứa từ mất mát (`亡/死/卒/不禄`):**
  - Toàn bộ `199` dòng còn `145`: `27/50` (`54,00%`) vs `69/95` (`72,63%`), chênh **`−18,63` điểm `%`**, `Fisher p thô = 0,027907` *(chưa hiệu chỉnh đa kiểm định)*.
  - Riêng nhánh không *Lục Xung* (`110` dòng): `21/39` (`53,85%`) vs `55/71` (`77,46%`), chênh **`−23,62` điểm `%`**, `Fisher p thô = 0,016925` *(chưa hiệu chỉnh đa kiểm định)*.

### 1.3. Điểm gãy quan trọng: kiểm định dấu **NỘI LÁ** sụp về `50/50`!

| Phép thử dấu nội lá (cùng một lá có cả dòng có dấu hiệu và không có) | Số lá hỗn hợp | Thắng khi không có | Thắng khi có | Hòa | Chênh trung bình nội lá | `Sign p` |
|---|---:|---:|---:|---:|---:|---:|
| *Nạp Âm Năm – Đại Vận* (`269` dòng) | **`42`** | **`17`** | **`17`** | `8` | **`0,00` điểm `%`** | **`1,0000`** |
| *Nạp Âm Năm – Đại Vận* (`199` dòng) | `18` | `5` | `6` | `7` | `−0,93` điểm `%` | `1,0000` |
| *Nạp Âm Năm – Đại Vận* (`144` không xung) | `8` | `2` | `3` | `3` | `−2,08` điểm `%` | `1,0000` |
| *Đối chứng: Lục Xung* (`199` dòng) | `25` | `8` | `3` | `14` | **`−20,00` điểm `%`** | `0,226562` |

**Đối chiếu trung thực:** khác hẳn *Lục Xung* (từ Chuyên khảo 25: trên `61` lá hỗn hợp thắng **`31` vs `9`, `p = 0,000680`**; ngay trong `199` dòng này cũng giữ hướng **`−20,00` điểm `%`**), *Nạp Âm Năm – Đại Vận* **sụp hoàn toàn về `17` vs `17` (`0,00` điểm `%`, `p = 1,0000`)** khi so sánh **trong cùng một lá**. Điều này cảnh báo khả năng chênh lệch giữa hai nhóm chủ yếu đến từ **khác biệt giữa các lá** (nhiễu chọn mẫu trong cổ thư) hoặc tín hiệu quá yếu trên các lá hỗn hợp.

---

## 2. Kết quả `TN70` — Ma trận `2×2` và `5-fold GroupKFold` (nhóm theo lá, chống rò dữ liệu)

### 2.1. Bảng tương tác `2×2` (`199` dòng đơn chi) — không cộng dồn tuyến tính!

| Tổ hợp *Lục Xung* × *Nạp Âm Năm – Đại Vận* | Vận tốt / Tổng | Tỷ lệ vận tốt |
|---|---:|---:|
| Không xung, không khắc (`0, 0`) | **`56/89`** | **`62,92%`** |
| Không xung, có *Nạp Âm* khắc (`0, 1`) | `21/55` | `38,18%` |
| Có *Lục Xung*, không khắc (`1, 0`) | `14/38` | `36,84%` |
| Có cả hai (`1, 1`) | `6/17` | `35,29%` |

Thay vì trừ điểm gấp đôi, hai cờ hoạt động giống **cổng HOẶC**: hễ không dính cờ nào tỷ lệ thuận là `62,92%`, còn dính một hoặc cả hai đều rơi xuống mặt bằng **`35,29%–38,18%`**.

### 2.2. Đối sánh ngoài mẫu `5-fold GroupKFold` (tách cụm theo lá)

| Tập / Mô hình hồi quy logistic `L2` | `AUROC` | `Log-Loss` | Độ chính xác |
|---|---:|---:|---:|
| `199` dòng · Chỉ *Lục Xung* | `0,5102` | `0,6897` | `51,26%` |
| `199` dòng · Chỉ *Nạp Âm Năm – Đại Vận* | `0,5172` | `0,6912` | `51,26%` |
| `199` dòng · **Kết hợp cả hai** | **`0,5722`** | **`0,6816`** | **`62,81%`** |
| `269` dòng · Chỉ *Lục Xung* | `0,4775` | `0,6936` | `53,90%` |
| `269` dòng · Chỉ *Nạp Âm Năm – Đại Vận* | `0,5265` | `0,6869` | `55,02%` |
| `269` dòng · Kết hợp cả hai | `0,5548` | `0,6892` | `54,65%` |

*(Ghi chú: ở mô hình `2` biến trên `199` dòng, hồi quy logistic `L2` vẫn có dạng cộng tính — dự báo ở ô `(1,1)` thấp hơn thực tế `35,29%`; mức tăng độ chính xác từ `51,26%` lên `62,81%` xảy ra vì ngưỡng cắt `0,5` rơi giữa ô sạch `(0,0)` (`62,92%`) và ba ô có cờ (`35,29%–38,18%`), nhưng biên độ `AUROC = 0,5722` vẫn khiêm tốn và chưa tái lập được ở phép thử nội lá.)*

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Kiểm định **dấu nội lá** của *Nạp Âm Năm – Đại Vận* cho kết quả **cân bằng tuyệt đối `17` vs `17` (`0,00` điểm `%`, `p = 1,0000`)** trên `42` lá hỗn hợp (`269` dòng), và `5` vs `6` trên `18` lá (`199` dòng); khác hẳn *Lục Xung* giữ hướng âm rõ trên lá hỗn hợp | **Vẫn giữ ở trạng thái giả thuyết mở (chưa đủ nâng lên quy luật thật):** tín hiệu **giữa các lá** của *Nạp Âm Năm – Đại Vận* (`CMH p = 0,010541`, `bootstrap` cụm lá loại trừ `0`, hai chiều khắc đối xứng `36,11%–38,89%`, kết hợp *Lục Xung* nâng `5-fold GroupKFold` lên `AUROC = 0,5722 / 62,81%`) cần kiểm trên **cổ thư độc lập thứ hai** ngoài *Trích Thiên Tủy* | Nâng *Nạp Âm Năm – Đại Vận tương khắc* thành luật phán vận chắc chắn trên sản phẩm chỉ từ `p` cấp dòng của Chuyên khảo 30 (khi hoán vị cấp lá toàn tập `269`/`199` vẫn `p_Bonf = 0,091 / 0,084` và phép thử nội lá bằng `0,00` điểm `%`) |
| Trên `199` dòng đơn chi, *Lục Xung* và *Nạp Âm* **không cộng dồn tuyến tính**: nhóm `(1,1)` đạt `35,29%`, gần sát `(1,0)` `36,84%` và `(0,1)` `38,18%` | Bổ sung kết quả *Chuyên khảo 31* vào ấn bản tổng tập `v12.0` cùng đợt nghiên cứu kế tiếp | Coi *"vừa xung chi vừa khắc Nạp Âm"* luôn nặng gấp đôi so với dính đơn lẻ từng yếu tố trong mẫu sách cổ này |

# Chuyên khảo 37 — Kiểm Toán `phu_uc_route` (`8` Lộ Trình) & `nguyen_luu_trace` (`518.400` Bộ, *TTT* & `61` Lá *SVH*)

> **Đợt 152 (`TN81–TN82`)** · Khép kín vòng kiểm toán toàn bộ các bộ máy con chưa soát sách trong *Viện Bát Tự Thực Chứng*: quét chính xác toàn bộ **`518.400` bộ Bát Tự hợp lệ** (kèm kiểm đồng nhất `200/200` lá với hàm sản phẩm thật) cho `phu_uc_route` (`8` lộ trình) và `nguyen_luu_trace` (chuỗi sinh xuất & điểm `cat_hung_score`), rồi đối chiếu ngoại bộ trên **`386` / `219` lời bình *Trích Thiên Tủy*** và trọn **`61` lá *Thiệu Vĩ Hoa*** · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · **Không sửa mã sản phẩm trong đợt nghiên cứu này**.

---

## 1. Kết quả `TN81` — Tỷ lệ nền chính xác trên toàn bộ **`518.400` bộ hợp lệ**

### 1.1. Phân bố `phu_uc_route` (`8` lộ trình) và `2` lỗi cấu trúc

- Phân loại độ mạnh: *trung hòa* **`239.574` (`46,21%`)**, *nhược* **`171.697` (`33,12%`)**, *vượng* **`107.129` (`20,67%`)**.

| Lộ trình `phu_uc_route` (`518.400` bộ) | Số bộ | Tỷ lệ |
|---|---:|---:|
| *Trung hòa lưu thông* | `239.574` | `46,21%` |
| *Vượng gặp Tài Quan lộ* | `69.184` | `13,35%` |
| *Nhược — Tài trùng điệp, Ấn bị khắc* | `61.649` | `11,89%` |
| *Nhược — Thực Thương tiết nhiều* | `56.839` | `10,96%` |
| *Nhược — Quan Sát vượng* | `39.216` | `7,56%` |
| *Vượng — Ấn quá nhiều* | `20.480` | `3,95%` |
| *Vượng — Tỷ Kiếp trùng điệp* | `17.465` | `3,37%` |
| *Nhược — Tài nhiều nhưng Ấn còn gốc* | `13.993` | `2,70%` |

- **Lỗi cấu trúc 1 — Trùng lặp hành trong `dung_than_elements`:** tới **`114.858 / 518.400` (`22,16%`)** bộ trả mảng hành bị lặp hai lần (ví dụ cùng một hành lặp lại khi `dung_than` có cả *Tỷ Kiên* lẫn *Kiếp Tài*); riêng `ky_than_elements` có `0` ca lặp.
- **Lỗi cấu trúc 2 — Nhánh mặc định gán nhãn sai:** **`34.662 / 518.400` (`6,69%`)** bộ *nhược* rơi vào nhánh mặc định `Tài trùng điệp, Ấn bị khắc` dù thực tế `tài <= 2,0`, trong đó có **`3.211` bộ (`0,62%`) hoàn toàn không có *Tài* (`tài = 0,0`)**!

### 1.2. Phân bố `nguyen_luu_trace` & định lý hợp nhất với Chuyên khảo 22 (`69,43%`)

| Chỉ số `nguyen_luu_trace` (`518.400` bộ) | Số bộ | Tỷ lệ | Ghi chú toán học |
|---|---:|---:|---|
| Điểm `4,0` (tắc mạch, không đích *DM/Hỉ*) | `229.520` | `44,27%` | Mức điểm phổ biến nhất |
| Điểm `5,0` (thông đủ `5` hành, không đích *DM/Hỉ*) | `127.980` | `24,69%` | — |
| Điểm `7,0` (đích là *Nhật chủ*, không phải *Hỉ*) | `111.636` | `21,53%` | — |
| Điểm `8,5` (đích trùng *Hỉ thần*) | `49.264` | `9,50%` | Dưới `1/10` số bộ |
| **Có tắc mạch (`blocked_el`)** | **`359.932`** | **`69,43%`** | **Trùng khít `100%` tỷ lệ thiếu `>= 1` hành trên `8` chữ bề mặt ở Chuyên khảo 22!** |
| **Độ dài chuỗi = `5` (lưu thông kín)** | **`158.468`** | **`30,57%`** | **Trùng khít `100%` tỷ lệ đủ cả `5` hành ở Chuyên khảo 22!** |
| Độ dài chuỗi `1 / 2 / 3 / 4` | `106.900 / 92.068 / 88.578 / 72.386` | `20,62% / 17,76% / 17,09% / 13,96%` | — |
| Đích là *Nhật chủ* (cả trùng/không trùng *Hỉ*) | `129.541` | `24,99%` | Gần đúng `1/4` không gian |

- **Ghi chú vệ sinh mã nguồn:** chú thích đầu tệp `nguyen_luu_trace` còn lưu `4` trụ ví dụ mang nhãn cá nhân (tuyệt đối không sao chép vào báo cáo này); cần thay bằng ví dụ cổ thư công cộng trong một bản dọn vệ sinh riêng.

---

## 2. Kết quả `TN82` — Đối chiếu ngoại bộ trên *Trích Thiên Tủy* (`386` / `219`) & `61` lá *Thiệu Vĩ Hoa*

### 2.1. Kiểm định trên *Trích Thiên Tủy* (`386` dòng & `219` câu đầu sạch cụm)

| Phép thử / Tập dữ liệu | Khớp nhóm `1` → tốt | Nhóm `0` → tốt | Chênh lệch / Hệ số | `p` thô |
|---|---:|---:|---:|---:|
| `phu_uc_route` · `dung_than` (`386` dòng) | `49/88` (`55,68%`) | `151/298` (`50,67%`) | `+5,01` điểm `%` | `0,466626` |
| `phu_uc_route` · `ky_than` (`386` dòng) | `28/54` (`51,85%`) | `172/332` (`51,81%`) | `+0,04` điểm `%` | `1,000000` |
| `phu_uc_route` · `dung_than` (`219` câu đầu) | `33/49` (`67,35%`) | `98/170` (`57,65%`) | `+9,70` điểm `%` | `0,249837` |
| `phu_uc_route` · `ky_than` (`219` câu đầu) | `16/26` (`61,54%`) | `115/193` (`59,59%`) | `+1,95` điểm `%` | `1,000000` |
| `nguyen_luu_trace` · điểm `8,5` vs phần còn lại (`386`) | `41/79` (`51,90%`) | `159/307` (`51,79%`) | `+0,11` điểm `%` | `1,000000` |
| `nguyen_luu_trace` · tắc mạch (`386`) | `161/313` (`51,44%`) | `39/73` (`53,42%`) | `−1,99` điểm `%` | `0,795671` |
| `nguyen_luu_trace` · `Spearman` theo `4` mức điểm (`386`) | `4,0`: `52,91%` · `5,0`: `50,94%` · `7,0`: `49,23%` · `8,5`: `51,90%` | — | **`r = −0,0170`** | **`0,738539`** |
| `nguyen_luu_trace` · `Spearman` theo `4` mức điểm (`219`) | `4,0`: `60,19%` · `5,0`: `61,29%` · `7,0`: `54,05%` · `8,5`: `62,79%` | — | **`r = −0,0009`** | **`0,989771`** |

Kết quả **phẳng tuyệt đối** ở cả hai mô-đun: thậm chí trên `386` lời bình, nhóm điểm **`4,0` (tắc mạch)** còn nhỉnh hơn nhóm điểm **`8,5` (đại cát)** (`52,91%` vs `51,90%`, **`r = −0,0170`**; trên `219` câu đầu **`r = −0,0009, p = 0,989771`**)!

### 2.2. Đối chiếu trọn **`61` lá *Thiệu Vĩ Hoa***

- Độ mạnh `phu_uc_route`: xếp **`23/50`** lá vào nhãn *trung hòa*, nên chỉ khớp chính xác *vượng/nhược* **`26/50` (`52,00%`)**.
- Hành *dụng thần* của `phu_uc_route` trùng ít nhất `1` hành sách chọn ở **`24/61` (`39,34%`)**; dính *kỵ thần* của sách chỉ **`1/61` (`1,64%`)**; *kỵ thần* của máy đụng *dụng thần* của sách **`3/61` (`4,92%`)**.
- `nguyen_luu_trace`: chỉ **`6/61` (`9,84%`)** đạt điểm `8,5` và **`43/61` (`70,49%`)** bị báo «tắc mạch» (bám sát đúng tỷ lệ nền `9,50%` và `69,43%`).

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Định lý hợp nhất: **«tắc mạch Nguyên Lưu»** trên `518.400` bộ xảy ra đúng **`359.932` lần (`69,43%`)**, trùng khít `100%` tập bộ thiếu `>= 1` hành trên `8` chữ bề mặt ở Chuyên khảo 22; lưu thông kín `5` hành đúng **`158.468` (`30,57%`)** | Mở PR kỹ thuật nhỏ sửa `phu_uc_route` (khử trùng mảng hành `22,16%`, tách nhãn dự phòng khi `tài <= 2,0`) và thay ví dụ chú thích đầu tệp `nguyen_luu_trace` | Tin vào con số điểm **`8,5 / 4,0`** của `nguyen_luu_trace` để phán cát hung — thực chứng trên *Trích Thiên Tủy* cho **`Spearman r = −0,0170` (`386` dòng) và `r = −0,0009` (`219` câu đầu, `p = 0,989771`)** |
| `phu_uc_route` có **`2` lỗi cấu trúc thật**: lặp hành ở **`114.858` (`22,16%`)** bộ và gắn nhãn mặc định *«Tài trùng điệp»* cho **`34.662` (`6,69%`)** bộ có `tài <= 2,0` (trong đó **`3.211` bộ `tài = 0,0`**) | Bổ sung kết quả Chuyên khảo `36–37` vào ấn bản tổng tập `v14.0` sau khi các PR vá lỗi hoàn tất | Coi nhãn *«tắc mạch Nguyên Lưu»* (`69,43%`) là bất lợi hiếm, hoặc coi *dụng/kỵ* của `phu_uc_route` đã qua kiểm chứng ngoài mẫu (`p = 0,466626 / 1,000000` trên `386` dòng *TTT*) |

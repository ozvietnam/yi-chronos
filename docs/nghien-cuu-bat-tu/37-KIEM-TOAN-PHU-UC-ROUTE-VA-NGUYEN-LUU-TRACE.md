# Chuyên khảo 37 — Kiểm Toán `phu_uc_route` (`8` Lộ Trình) & `nguyen_luu_trace` (`518.400` Bộ, *TTT* & `61` Lá *SVH*)

> **Đợt 152 (`TN81–TN82`) — đã đồng bộ sau `#917` & `#922`** · Khép kín vòng kiểm toán toàn bộ các bộ máy con chưa soát sách trong *Viện Bát Tự Thực Chứng*: quét chính xác toàn bộ **`518.400` bộ Bát Tự hợp lệ** (kèm kiểm đồng nhất `200/200` lá với hàm sản phẩm thật về cả `strength_tag`, `path_id`, `dung_than_elements`, `ky_than_elements`, `nguyen_element`, `luu_chain`, `diem_dich`, `cat_hung_score`) cho `phu_uc_route` (`9` lộ trình định tuyến, `8` trong `ALL_PATHS` + nhánh dự phòng trung tính `PATH_NHUOC_THIEU_TRO`) và `nguyen_luu_trace` (chuỗi sinh xuất & điểm `cat_hung_score`), rồi đối chiếu ngoại bộ trên **`386` / `219` lời bình *Trích Thiên Tủy*** và trọn **`61` lá *Thiệu Vĩ Hoa*** · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · **Dùng chung `resolve_thap_than_element()`**.

---

## 1. Kết quả `TN81` — Tỷ lệ nền chính xác trên toàn bộ **`518.400` bộ hợp lệ**

### 1.1. Phân bố `phu_uc_route` (`9` lộ trình) — đã khử `2` lỗi cấu trúc ở `#917` & `#922`

- Phân loại độ mạnh: *trung hòa* **`239.574` (`46,21%`)**, *nhược* **`171.697` (`33,12%`)**, *vượng* **`107.129` (`20,67%`)**.

| Lộ trình `phu_uc_route` (`518.400` bộ) | Số bộ | Tỷ lệ |
|---|---:|---:|
| *Trung hòa lưu thông* | `239.574` | `46,21%` |
| *Vượng gặp Tài Quan lộ* | `69.184` | `13,35%` |
| *Nhược — Thực Thương tiết nhiều* | `56.839` | `10,96%` |
| *Nhược — Quan Sát vượng* | `39.216` | `7,56%` |
| *Nhược — Thiếu trợ chung (dự phòng trung tính `#917`)* | `34.662` | `6,69%` |
| *Nhược — Tài trùng điệp, Ấn bị khắc* | `26.987` | `5,21%` |
| *Vượng — Ấn quá nhiều* | `20.480` | `3,95%` |
| *Vượng — Tỷ Kiếp trùng điệp* | `17.465` | `3,37%` |
| *Nhược — Tài nhiều nhưng Ấn còn gốc* | `13.993` | `2,70%` |

- **Đã khử lỗi 1 — Trùng lặp hành trong `dung_than_elements`:** giảm từ `114.858 / 518.400` (`22,16%`) xuống **`0 / 518.400` (`0,0%`)** ở cả `dung_than_elements` và `ky_than_elements` sau `#917` (khử trùng) và `#922` (dùng chung `resolve_thap_than_element()`).
- **Đã khử lỗi 2 — Nhánh mặc định gán nhãn sai:** **`34.662 / 518.400` (`6,69%`)** bộ *nhược* có `tài <= 2,0` (trong đó **`3.211` bộ `0,62%` có `tài = 0,0`**) đã được tách sang `NHƯỢC_THIẾU_TRỢ_CHUNG` (`PATH_NHUOC_THIEU_TRO`), thay vì gán nhầm vào `NHƯỢC_TÀI_TRÙNG_ĐIỆP_ẤN_BỊ_KHẮC` (giảm từ `61.649` xuống `26.987` bộ). *(Lưu ý: hằng `ALL_PATHS` trong `phu_uc_route.py` hiện vẫn liệt kê `8` lộ trình chính, chưa kèm `PATH_NHUOC_THIEU_TRO`.)*

### 1.2. Phân bố `nguyen_luu_trace` & định lý hợp nhất với Chuyên khảo 22 (`69,43%`)

| Chỉ số `nguyen_luu_trace` (`518.400` bộ) | Số bộ | Tỷ lệ | Ghi chú toán học |
|---|---:|---:|---|
| Điểm `4,0` (tắc mạch, không đích *DM/Hỉ*) | `229.735` | `44,32%` | Mức điểm phổ biến nhất |
| Điểm `5,0` (thông đủ `5` hành, không đích *DM/Hỉ*) | `127.980` | `24,69%` | — |
| Điểm `7,0` (đích là *Nhật chủ*, không phải *Hỉ*) | `111.636` | `21,53%` | — |
| Điểm `8,5` (đích trùng *Hỉ thần*) | `49.049` | `9,46%` | Dưới `1/10` số bộ (giảm `215` bộ sau `#917`+`#922`) |
| **Có tắc mạch (`blocked_el`)** | **`359.932`** | **`69,43%`** | **Trùng khít `100%` tỷ lệ thiếu `>= 1` hành trên `8` chữ bề mặt ở Chuyên khảo 22!** |
| **Độ dài chuỗi = `5` (lưu thông kín)** | **`158.468`** | **`30,57%`** | **Trùng khít `100%` tỷ lệ đủ cả `5` hành ở Chuyên khảo 22!** |
| Độ dài chuỗi `1 / 2 / 3 / 4` | `106.900 / 92.068 / 88.578 / 72.386` | `20,62% / 17,76% / 17,09% / 13,96%` | — |
| Đích là *Nhật chủ* (cả trùng/không trùng *Hỉ*) | `129.541` | `24,99%` | Gần đúng `1/4` không gian |

- **Vệ sinh mã nguồn (đã xong từ `#917`):** chú thích đầu tệp `nguyen_luu_trace.py` đã thay ví dụ cá nhân bằng ví dụ giả lập tổng quát.

---

## 2. Kết quả `TN82` — Đối chiếu ngoại bộ trên *Trích Thiên Tủy* (`386` / `219`) & `61` lá *Thiệu Vĩ Hoa*

### 2.1. Kiểm định trên *Trích Thiên Tủy* (`386` dòng & `219` câu đầu sạch cụm)

| Phép thử / Tập dữ liệu | Khớp nhóm `1` → tốt | Nhóm `0` → tốt | Chênh lệch / Hệ số | `p` thô |
|---|---:|---:|---:|---:|
| `phu_uc_route` · `dung_than` (`386` dòng) | `48/81` (`59,26%`) | `152/305` (`49,84%`) | `+9,42` điểm `%` | `0,135757` |
| `phu_uc_route` · `ky_than` (`386` dòng) | `26/63` (`41,27%`) | `174/323` (`53,87%`) | `−12,60` điểm `%` | `0,074004` |
| `phu_uc_route` · `dung_than` (`219` câu đầu) | `33/48` (`68,75%`) | `98/171` (`57,31%`) | `+11,44` điểm `%` | `0,183547` |
| `phu_uc_route` · `ky_than` (`219` câu đầu) | `16/30` (`53,33%`) | `115/189` (`60,85%`) | `−7,51` điểm `%` | `0,432072` |
| `nguyen_luu_trace` · điểm `8,5` vs phần còn lại (`386`) | `41/79` (`51,90%`) | `159/307` (`51,79%`) | `+0,11` điểm `%` | `1,000000` |
| `nguyen_luu_trace` · tắc mạch (`386`) | `161/313` (`51,44%`) | `39/73` (`53,42%`) | `−1,99` điểm `%` | `0,795671` |
| `nguyen_luu_trace` · `Spearman` theo `4` mức điểm (`386`) | `4,0`: `52,91%` · `5,0`: `50,94%` · `7,0`: `49,23%` · `8,5`: `51,90%` | — | **`r = −0,0170`** | **`0,738539`** |
| `nguyen_luu_trace` · `Spearman` theo `4` mức điểm (`219`) | `4,0`: `60,19%` · `5,0`: `61,29%` · `7,0`: `54,05%` · `8,5`: `62,79%` | — | **`r = −0,0009`** | **`0,989771`** |

Sau khi `#922` sửa lỗi đảo ngũ hành do khớp chuỗi con, tín hiệu của `phu_uc_route` quay về **đúng chiều lý thuyết** (`dung_than` `+9,42` điểm `%`, `p = 0,135757`; `ky_than` đổi từ `+0,04` sang **`−12,60` điểm `%`, `p = 0,074004`** trên `386` dòng — tuy nhiên vẫn chưa đạt ý nghĩa thống kê `p < 0,05`). Riêng `nguyen_luu_trace` vẫn **phẳng tuyệt đối**: nhóm điểm **`4,0` (tắc mạch)** nhỉnh hơn nhóm điểm **`8,5` (đại cát)** (`52,91%` vs `51,90%`, **`r = −0,0170`**; trên `219` câu đầu **`r = −0,0009, p = 0,989771`**)!

### 2.2. Đối chiếu trọn **`61` lá *Thiệu Vĩ Hoa***

- Độ mạnh `phu_uc_route`: xếp **`23/50`** lá vào nhãn *trung hòa*, nên chỉ khớp chính xác *vượng/nhược* **`26/50` (`52,00%`)**.
- Hành *dụng thần* của `phu_uc_route` trùng ít nhất `1` hành sách chọn ở **`23/61` (`37,70%`)** *(trước `#922`: `24/61`)*; dính *kỵ thần* của sách chỉ **`1/61` (`1,64%`)**; *kỵ thần* của máy đụng *dụng thần* của sách **`3/61` (`4,92%`)**.
- `nguyen_luu_trace`: chỉ **`6/61` (`9,84%`)** đạt điểm `8,5` và **`43/61` (`70,49%`)** bị báo «tắc mạch» (bám sát đúng tỷ lệ nền `9,46%` và `69,43%`).

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Định lý hợp nhất: **«tắc mạch Nguyên Lưu»** trên `518.400` bộ xảy ra đúng **`359.932` lần (`69,43%`)**, trùng khít `100%` tập bộ thiếu `>= 1` hành trên `8` chữ bề mặt ở Chuyên khảo 22; lưu thông kín `5` hành đúng **`158.468` (`30,57%`)** | Theo dõi kiểm định thêm nếu gộp `PATH_NHUOC_THIEU_TRO` vào `ALL_PATHS` và khi xuất bản tổng tập `v14.0` sau khi vá các lỗi P1 còn lại | Tin vào con số điểm **`8,5 / 4,0`** của `nguyen_luu_trace` để phán cát hung — thực chứng trên *Trích Thiên Tủy* cho **`Spearman r = −0,0170` (`386` dòng) và `r = −0,0009` (`219` câu đầu, `p = 0,989771`)** |
| `#917` + `#922` đã khử trọn **`114.858`** bộ trùng hành (`→ 0`), tách **`34.662`** bộ `tài <= 2,0` sang `NHƯỢC_THIẾU_TRỢ_CHUNG`, dọn ví dụ chú thích `nguyen_luu_trace.py`, và đưa `ky_than` *TTT* đổi chiều từ `+0,04` sang **`−12,60` điểm `%`** (`p = 0,074004`) | Thử kiểm chứng ngoài mẫu lớn hơn cho `phu_uc_route` để xem mức `−12,60` điểm `%` có vượt ngưỡng `p < 0,05` | Coi nhãn *«tắc mạch Nguyên Lưu»* (`69,43%`) là bất lợi hiếm, hoặc coi *dụng/kỵ* của `phu_uc_route` đã đạt chuẩn thống kê `p < 0,05` (`p = 0,135757 / 0,074004` trên `386` dòng *TTT*) |

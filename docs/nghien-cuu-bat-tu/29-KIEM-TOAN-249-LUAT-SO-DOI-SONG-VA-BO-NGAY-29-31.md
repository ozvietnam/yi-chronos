# Chuyên khảo 29 — Kiểm Toán `249` Luật *Sổ Đời Sống*: Rủi Ro *Barnum*, `29` Nhóm Điều Kiện Trùng & Bỏ Sót Ngày `29–31`

> **Đợt 135 (`TN65–TN66`)** · Đối chiếu toàn bộ **`249` luật** (`244` luật đơn + `5` luật chia nhóm nhiều vế) trong bảng tỷ lệ *Sổ Đời Sống* hiện hành (`N = 3.000` lá/giới, bỏ ngày `29–31`) với mẫu độc lập **`N = 10.000` ngày giờ sinh phân bố đều trên toàn bộ lịch thật `1930-01-01..2020-12-31`** (`33.238` ngày, gồm đủ ngày `29, 30, 31` và năm nhuận; hạt giống `20261231`) · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN65` — Phân bố *Barnum*, độ lệch hiệu chuẩn & `29` nhóm điều kiện trùng

### 1.1. Phân bố rủi ro hiệu ứng chung chung (`244` luật đơn, `N = 10.000`)

| Khoảng tỷ lệ xuất hiện (`N = 10.000`) | Số luật | Tỷ trọng / `244` | Ví dụ tiêu biểu |
|---|---:|---:|---|
| **`>= 50%`** (rất đại trà) | `1` | `0,41%` | *Chi ngày nam không Tài* (`53,45%`) |
| **`30%–49,9%`** (dễ gây ngộ nhận) | `18` | `7,38%` | *Tài lộ* (`49,18%`), *Tỷ Kiếp* (`48,46%`), *Tài tàng* (`45,42%`), *Tỷ Kiếp nhiều* (`42,47%`) |
| `10%–29,9%` | `88` | `36,07%` | — |
| `1%–9,9%` | `121` | `49,59%` | — |
| **`< 1%`** (luật hiếm) | `16` | `6,56%` | *Viêm Thượng* (`0,31%`), *Thương Quan không Tài Quan* (`0,07%`) |

*(Riêng `5` câu chia nhóm nhiều vế hiển thị tỷ lệ từng vế thay vì tổng gộp: chẳng hạn câu phân loại *Chi ngày nam* chia đều `33,13% / 33,16% / 33,71%`, không phải `100%` đại trà cho một nhãn duy nhất.)*

### 1.2. Độ lệch hiệu chuẩn giữa mẫu cũ (`N = 3.000`) và mẫu toàn lịch (`N = 10.000`)

- Có **`13/249`** luật lệch `∣Δ∣ >= 1,5` điểm `%`, **`5/249`** luật lệch `∣Δ∣ >= 2,0` điểm `%`, **`18/249`** luật đạt `∣z∣ >= 2,0` và **`2/249`** luật vượt **`∣z∣ >= 3,0`** (sai khác lớn nhất **`−2,47` điểm `%`**, **`∣z∣` cực đại `3,694`**).
- **`0`** luật dùng chung bị lệch tỷ lệ giữa hai giới *nam / nữ*.

| Mã luật (top lệch tuyệt đối & `z`) | Cũ (`3.000`) | Toàn lịch (`10.000`) | `Δ` (điểm `%`) | `z` |
|---|---:|---:|---:|---:|
| *Chi ngày xung / hình* | `40,10%` | `37,63%` | **`−2,47`** | `−2,442` |
| *Nữ ngày–giờ hình* | `11,60%` | `9,31%` | **`−2,29`** | **`−3,694`** |
| *Thực Thần trụ giờ* (và cặp trùng) | `19,40%` | `17,19%` | **`−2,21`** | `−2,782` |
| *Ngày–giờ hình* | `14,10%` | `11,95%` | **`−2,15`** | **`−3,129`** |
| *Tài tàng* (cả `2` bản) | `47,10%` | `45,42%` | `−1,68` | `−1,620` |

### 1.3. Bất định lớn ở `15` luật hiếm (`< 1%` trên mẫu cũ `N = 3.000`)

Ở `N = 3.000`, tỷ lệ **`0,1%`** chỉ ứng với khoảng **`3` lá** — khoảng tin cậy `Wilson 95%` kéo dài từ **`0,03%` đến `0,29%`** (biên độ tương đối **`9,67×`** từ đầu mút làm tròn, tức **`8,63×`** trên số chưa làm tròn!). Khi đo lại trên `N = 10.000`:

- *Cách Viêm Thượng:* cũ **`0,10%`** (`3` lá, CI `[0,03%–0,29%]`) → mới **`0,31%`** (`31` lá, CI `[0,22%–0,44%]`) — **vọt ra ngoài cận trên `95%` của mẫu cũ**!
- *Thương Quan không Tài Quan:* cũ `0,10%` → mới **`0,07%`** (`7` lá).
- *Thương Quan hợp Sát:* cũ `0,80%` → mới **`1,00%`** (`100` lá).

### 1.4. **`29` nhóm điều kiện trùng khớp `100%`** (`36` lượt lặp trong `244` luật đơn!)

Quét chữ ký nhị phân trên cả `10.000` lá phát hiện **`29` nhóm luật** có tập lá kích hoạt **trùng khít hoàn toàn** (`100%` giống nhau):

- **Nhóm lớn nhất (`6` câu cùng `1` điều kiện!):** `hn_nam_tai_nhieu`, `tc_nam_tai_nhieu_than_nhuoc`, `tc_tai_vuong_than_nhuoc`, `tv_tai_nhieu_can_an`, `tv_tai_nhieu_nha_cua`, `tv_tai_nhieu_van_ti_kiep` — tất cả cùng bám điều kiện *"Tài nhiều, thân nhược"* ở nam giới.
- **Ba nhóm `3` câu:** nhóm *Thương Quan* (`hn_thuong_quan`, `tc_thuong_quan_kieu`, `tc_thuong_quan_tai_nghe`), nhóm *Thương Quan gặp Tài*, và nhóm *Thương Quan gặp Quan*.
- **Lưu ý thực chất:** trong sách gốc, cùng một đặc điểm lá số được bình luận lặp lại ở các chương khác nhau (hôn nhân, tài vận, tính cách). Tuy nhiên, nếu giao diện liệt kê tách rời mà không gom nhóm theo điều kiện gốc, người đọc dễ hiểu nhầm là *"có `6` dấu hiệu độc lập cùng khẳng định một chuyện"*.

---

## 2. Kết quả `TN66` — Đo tác động bỏ sót ngày `29, 30, 31` (`8,01%` lịch thật)

| Chỉ số `1930-01-01..2020-12-31` | Giá trị |
|---|---:|
| Tổng số ngày thật trên lịch | **`33.238`** ngày |
| Số ngày `1–28` | `30.576` ngày |
| **Số ngày `29–31` bị bộ sinh cũ bỏ qua** | **`2.662` ngày (`8,01%`)** |
| Luật lệch `p < 0,05` thô (`day >= 29` vs `day <= 28`) | `20/249` *(kỳ vọng ngẫu nhiên: `12,45`)* |
| **Luật đạt `Bonferroni` (`α = 0,000201`)** | **`0/249`** *(nhỏ nhất: `p = 0,000924`)* |

*(Tức là: bỏ sót ngày `29–31` là lỗi lấy mẫu thật cần vá khi sinh lại bảng tỷ lệ nền, nhưng **chưa làm sai lệch hệ thống** bất kỳ luật đơn lẻ nào sau hiệu chỉnh `Bonferroni`.)*

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Bộ sinh tỷ lệ *Sổ Đời Sống* cũ **bỏ sót `8,01%` số ngày sinh (`29–31`)**; trên `10.000` ngày toàn lịch có **`13`** luật lệch `>= 1,5` điểm `%`, **`2`** luật vượt `∣z∣ >= 3,0` (cực đại `−2,47` điểm `%`, `∣z∣ = 3,694`) | Nâng cấp bộ sinh tỷ lệ lên mẫu toàn lịch **`N >= 20.000` lá/giới** (gồm đủ ngày `29–31`) ở bản cập nhật kỹ thuật riêng | Xem con số `0,1%` sinh từ `3.000` lá là tỷ lệ chính xác (thực chất biên `95%` rộng **`8,63×`–`9,67×`**, ví dụ *Viêm Thượng* nhảy từ `0,10% → 0,31%`) |
| Có **`29` nhóm điều kiện trùng khớp `100%`** (`36` lượt lặp trong `244` luật đơn, lớn nhất **`6` câu** cùng `1` điều kiện *Tài nhiều thân nhược*) và **`19` luật đơn** xuất hiện trên **`>= 30%`** lá số | Cân nhắc hiển thị nhãn gom nhóm *"cùng gốc cấu trúc"* trên giao diện *Sổ Đời Sống* để chống hiệu ứng khuếch đại *Barnum* | Đếm `6` dòng bình luận lặp lại của cùng `1` điều kiện như `6` bằng chứng độc lập trên một lá số |
| Chênh lệch giữa ngày `29–31` và ngày `1–28` cho **`0/249`** luật đạt `Bonferroni` (`α = 0,000201`); **`0`** luật dùng chung bị lệch nam / nữ | — | Cho rằng bộ đo cũ bỏ ngày `29–31` đã làm hỏng hoàn toàn thứ hạng hiếm / đại trà của `249` câu |

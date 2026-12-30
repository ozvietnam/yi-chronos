# Báo cáo Đợt 7 (`TN23–TN25`): Đo kiểm thực nghiệm Định Giờ Sinh, Song Lá Giờ Dạ Tý & Khung Kiểm Định Ẩn Danh (`Zero-PII`)

- **Ngày đo:** `2026-12-30` · **Hạt giống tái lập (`seed`):** `20261230` · **Gọi mô hình AI (`LLM`):** `0` · **Dữ liệu cá nhân (`PII`):** `0` (`Zero-PII` — hoàn toàn ẩn danh).
- **Kịch bản tái lập:** [`scripts/tu_vi_lab/kiem_chung_dot_7.py`](../../scripts/tu_vi_lab/kiem_chung_dot_7.py) · **Số liệu gốc:** [`so-lieu-dot-7.json`](so-lieu-dot-7.json) · **Kiểm thử tự động:** [`tests/tu_vi_lab/test_kiem_chung_dot_7.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_7.py).

> **Lưu ý nhận thức (`ADR-0002`):** Mọi phép đối chiếu quá khứ trong *Tử Vi Đẩu Số* là kinh nghiệm cổ nhân mang tính xác suất tham khảo, không phải phán định số phận tuyệt đối.

---

## 1. Thí nghiệm `TN23` — Giải phẫu `730` cặp Song Lá Giờ Dạ Tý (`23:30`)

Quét toàn bộ `365` ngày dương lịch năm `2023` (âm lịch Quý Mão có **tháng 2 nhuận**) × `2` giới (`nam`/`nữ`) = **`730` cặp Song Lá** qua hàm thật `dung_song_la_da_ty()` (múi giờ `Asia/Ho_Chi_Minh`):

### Phân hoạch loại trừ nhau trên `730` cặp (`128 + 2 + 600 = 730`)

| Nhóm cấu trúc | Số ca | Tỷ lệ | Đặc điểm đo thật |
|---|---:|---:|---|
| Đồng cấu trúc (`khong_can_phan_biet == True`) | `128` | **`17,53%`** | Cục, Mệnh, Thân và `14/14` chính tinh giữ nguyên → **không cần hỏi 3 câu**. |
| Lệch `0` chính tinh nhưng lệch Mệnh/Thân (`2023-05-18`, nam/nữ) | `2` | **`0,27%`** | `14/14` chính tinh giữ nguyên, Cục không đổi, nhưng Mệnh & Thân lệch (`n_q_diff = 3`). |
| Đổi toàn bộ `14/14` chính tinh (`chinh_tinh_lech = 14`) | `600` | **`82,19%`** | Dịch trọn 2 vòng cứng `Tử Vi` / `Thiên Phủ`. Gồm `598` ca `n_q_diff = 3` và `2` ca `n_q_diff = 2`. |

### Các ca biên đặc biệt đã tách riêng (không gộp nhầm)

- **Giao thừa Tết Quý Mão (`2023-01-21`, nam/nữ — `doi_nam_giao_thua = 2`):** thuộc nhóm **`600`**, lệch trọn `14/14` chính tinh, lệch Cục, lệch Mệnh/Thân, đổi Can–Chi năm và `Tứ Hóa`, đủ `3/3` câu phân biệt.
- **Lệch `0` chính tinh nhưng khác Mệnh/Thân (`2023-05-18`, nam/nữ — `1/4` vs `29/3` Quý Mão):** gộp với `128` ca đồng cấu trúc tạo đúng `chinh_tinh_lech_hist["0"] = 130`.
- **Chỉ `2/3` câu phân biệt (`2023-08-15`, nam/nữ — `1/7` vs `29/6` Quý Mão):** thuộc nhóm `600` (lệch `14/14` chính tinh), riêng câu `q3_diem_nong_tu_hoa` trùng nội dung hai vế `goi_y_a == goi_y_b`.
- **Lệch Cục (`cuc_khac_nhau`):** `12/730` (`1,64%`); lệch Mệnh/Thân: `22/730` (`3,01%`, các ngày giao đầu tháng âm).

**Định lý nhị phân phát hiện thực nghiệm:** Trong toàn bộ `730` ca, số chính tinh bị lệch chỉ nhận đúng 2 giá trị **`0` (`130` ca) hoặc `14` (`600` ca)** — không tồn tại trường hợp trung gian (`1..13` sao).

### Mô phỏng `Monte Carlo` (lặp ngẫu nhiên `6.000` lượt/mức) trên `cham_diem_hieu_chuan`

Giả định điều kiện: **áp dụng cho nhóm ca đủ `3` câu phân biệt** (`600/730` ca), khách nhớ sai với xác suất `p_err`, và có `20%` khả năng chọn `khong_ro` ở mỗi câu:

| Mức sai số trí nhớ (`p_err`) | Chọn đúng lá thật | Chọn nhầm lá đối diện | Hòa / chưa đủ dữ kiện |
|---:|---:|---:|---:|
| `0,05` (nhớ rất rõ) | **`94,68%`** | `0,67%` | `4,65%` |
| `0,15` (nhớ khá rõ) | **`84,05%`** | `5,22%` | `10,73%` |
| `0,25` (nhớ mơ hồ) | **`71,52%`** | `13,12%` | `15,37%` |
| `0,35` (nhiễu cao) | **`58,92%`** | `22,83%` | `18,25%` |

**Kết luận `TN23`:** Khi trí nhớ khách bị nhiễu `>= 25%`, xác suất kết luận nhầm vượt `13%` (và lên tới `22,83%` ở mức nhiễu `35%`). Vì vậy nhãn cảnh báo *"người dùng tự quyết lá dùng lâu dài"* là bắt buộc về mặt khoa học.

---

## 2. Thí nghiệm `TN24` — Kiểm định mù `engine/gio_sinh/tim_gio.py`

Chạy kiểm định mù trên **`120` cấu hình tổng hợp** (`1965–1995`, nam/nữ, Bắc/Nam gồm cả giai đoạn đổi giờ đồng hồ lịch sử) qua `4` chế độ phản hồi khách hàng:

| Chế độ phản hồi | `n` | `Top-1` | `Top-2` | `Top-3` | `ECE` *(sai số hiệu chuẩn)* | `Brier` *(độ lệch xác suất)* | `Entropy` *(bits bất định)* | Phân bổ mức (`nghieng_ro` / `nghieng` / `chua_tach`) |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `oracle_clean` (`12–13` khe, đúng hết) | `120` | **`100,0%`** | `100,0%` | `100,0%` | `0,1697` | `0,0709` | `0,8291` | `94 / 14 / 12` |
| `adjacent_boundary` (`2–3` khe `kieu="gan"`, **nhiễu `15%`**) | `120` | **`99,17%`** | `100,0%` | `100,0%` | `0,1904` | `0,0809` | `0,8089` | `86 / 19 / 15` |
| `noisy_20pct` (`12–13` khe, nhiễu `20%`) | `120` | **`71,67%`** | `89,17%` | `93,33%` | `0,1879` | `0,4339` | `1,9818` | `21 / 21 / 78` |
| `abstaining_40pct` (`12–13` khe, bỏ qua `40%` câu) | `120` | **`88,33%`** | `99,17%` | `100,0%` | `0,3800` | `0,3680` | `2,1092` | `15 / 23 / 82` |

- **Phát hiện quan trọng:** Cơ chế tự kìm chế của `tim_gio.py` hoạt động bảo thủ rất tốt: khi gặp `20%` nhiễu trên toàn bộ `12–13` khe, máy tự chuyển **`78/120` (`65,0%`)** ca về trạng thái `chua_tach` (mời khách mở nhiều lá cùng đối chiếu thay vì khẳng định sai). Khi thu hẹp về `2–3` khe kề giờ kèm `15%` nhiễu (`adjacent_boundary`), `Top-1` vẫn đạt `99,17%`. Ở chế độ bỏ qua `40%` câu hỏi, `ECE` tăng lên `0,3800` vì máy *tự tin thấp hơn độ chính xác thật* (an toàn, không nói quá).
- **Kiểm toán `convergence_journal` cục bộ (`Zero-PII`, chỉ-đọc `SELECT COUNT(*)`):** Lọc riêng các ca đã có kết quả (`dung`, `chua_khop`) và tách riêng `dang_theo_doi`. Máy phát triển chưa có bảng sản xuất (bảng thật nằm trên Postgres RLS tại `db/postgres/schema.sql`), `total_rows = 0`, cổng khoảng tin cậy **`Wilson 95%` tự động khóa (`fail-closed`: `SAMPLE_SIZE_TOO_SMALL`, ngưỡng tối thiểu `N >= 30`)**.

---

## 3. Thí nghiệm `TN25` — Cỡ mẫu tối thiểu (`N_min`) & Biên dừng sớm `SPRT` khi Trang Hội Tụ lên sống

Để chỉ công bố số liệu thực nghiệm khi đủ ý nghĩa thống kê sau **hiệu chỉnh đa kiểm định `Bonferroni`** (chống dương tính giả khi soi cùng lúc `6` miền sự việc: `alpha = 0,05 / 6 = 0,008333`), so với nền đoán ngẫu nhiên `p0 = 0,50` *(cỡ mẫu tính theo xấp xỉ chuẩn hai phía không hiệu chỉnh liên tục, thấp hơn nhị thức chính xác khoảng `1–5` mẫu)*:

| Mức vượt nền thật (`delta`) | Tỷ lệ mục tiêu (`p1`) | `N_min` (lực kiểm định `80%`) | `N_min` (lực kiểm định `90%`) |
|---:|---:|---:|---:|
| `+0,10` | `60%` | **`300`** | **`380`** |
| `+0,15` | `65%` | **`132`** | **`166`** |
| `+0,20` | `70%` | **`73`** | **`91`** |
| `+0,25` | `75%` | **`46`** | **`57`** |

- **Biên kiểm định tuần tự `SPRT` (Wald — dừng sớm có kiểm soát sai số)** cho cặp giả thuyết `H0: p = 0,50` so với `H1: p = 0,65` (`alpha = 0,008333`, `beta = 0,10`):
  - **Biên trên bác bỏ `H0` (`upper_reject_h0_llr`):** `+4,6821` (mỗi lượt `dung` cộng `+0,2624`).
  - **Biên dưới giữ `H0` (`lower_accept_h0_llr`):** `-2,2942` (mỗi lượt `chua_khop` trừ `-0,3567`).
- **Tách bạch kiểm định mẫu cố định với `SPRT`:** Tại `k = 26 / n = 35` lượt `dung`, phép kiểm **mẫu cố định** (nhị thức hai phía chính xác) đạt `p = 0,005988 < 0,008333` (vượt ngưỡng `Bonferroni`), trong khi tổng **LLR tuần tự `SPRT`** mới đạt **`+3,6114 < +4,6821`** (chưa vượt biên dừng sớm).

**Quy tắc xuất bản lên giao diện (`Zero-PII`):** Chỉ hiển thị tỷ lệ thực nghiệm công khai khi từng nhóm đã có kết quả (`dung` + `chua_khop`) đạt tối thiểu `N >= 30` (kèm khoảng tin cậy `Wilson 95%`), và chỉ gắn nhãn *"vượt nền ngẫu nhiên có ý nghĩa thống kê"* khi vượt ngưỡng `Bonferroni` `6` miền hoặc biên `SPRT`.

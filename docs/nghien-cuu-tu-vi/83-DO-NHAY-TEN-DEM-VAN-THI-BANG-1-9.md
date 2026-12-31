# 83. Độ Nhạy Tên Đệm Truyền Thống (`Văn` / `Thị`) Trên Bảng Số `1–9`

> **Phạm vi học thuật:** Tiếp nối [Chuyên khảo 81](81-KIEM-DINH-THIEN-LECH-NGON-NGU-BANG-1-9.md) và [Chuyên khảo 82](82-THIEN-LECH-HO-PHO-BIEN-VIET-NAM-BANG-1-9.md), chuyên khảo này lượng hóa **độ nhạy** của quy ước tên đệm truyền thống **`Văn`** (nam) và **`Thị`** (nữ) bằng công cụ `scripts/tu_vi_lab/kiem_dinh_ten_dem_viet_nam_1_9.py`. Chúng tôi **không** giả định tỷ lệ dân số cố định chưa kiểm chứng cho `Văn`/`Thị` mà quét lưới độ nhạy `p_van_thi ∈ {0,00; 0,50; 1,00}` cùng hai cực `100% Văn` và `100% Thị`. **Không** dùng dữ liệu cá nhân, **không** trích dẫn ấn phẩm đang khóa bản quyền, và **không** can thiệp giao diện người dùng.

---

## 1. Hai tập chữ số hoàn toàn rời nhau (`{1, 4, 5}` ∩ `{2, 8, 9}` = ∅)

Trong ánh xạ Pythagoras (`A=1..I=9`, `J=1..R=9`, `S=1..Z=8`):

- **`VĂN` → `VAN` → `[4, 1, 5]`** (`1` phần tử mỗi số `1, 4, 5`).
- **`THỊ` → `THI` → `[2, 8, 9]`** (`1` phần tử mỗi số `2, 8, 9`).

Vì hai tập hoàn toàn rời nhau, trên mô hình tên `3` phần dài tham chiếu `L_ref = 12,0` chữ (`w_surname = 4,5208 / 12,0 = 0,3767` theo `14` họ Bắc ở Chuyên khảo 82, `w_middle = 3,0 / 12,0 = 0,2500`, `w_given = 0,3733`), riêng khác biệt giữa tên đệm `Văn` và `Thị` tạo ra **khoảng cách biến thiên toàn phần đúng bằng `w_middle`**:

- **`TVD(100% Văn, 100% Thị) = 0,2500`** (bất biến theo phân phối nền của tên chính).
- **`KL(Văn || Thị) = 0,2064` *nats*** và chỉ cần **`N = 35` chữ cái** (khoảng `3` họ tên `12` chữ) đã đủ phân biệt nhóm `Văn` với nhóm `Thị` ở mức ý nghĩa $\alpha = 0{,}05$ — hoàn toàn từ quy ước đặt tên đệm.

## 2. Bảng phân phối chữ số `1–9` (điểm bất động `84` tệp / `177.051` chữ cái)

| Số | Chữ | `100% Văn` | `100% Thị` | `p=0,00` | `p=0,50` | `p=1,00` |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | AJS | **15,96%** | 7,62% | 10,86% | 11,32% | 11,79% |
| 2 | BKT | 5,22% | **13,55%** | 7,90% | 8,64% | 9,39% |
| 3 | CLU | 11,06% | 11,06% | 15,01% | 13,04% | 11,06% |
| 4 | DMV | **12,49%** | **4,16%** | 5,97% | 7,15% | 8,33% |
| 5 | ENW | **28,30%** | 19,96% | 23,96% | 24,04% | 24,13% |
| 6 | FOX | **4,47%** | **4,47%** | 6,83% | 5,65% | 4,47% |
| 7 | GPY | 12,53% | 12,53% | 14,75% | 13,64% | 12,53% |
| 8 | HQZ | 5,48% | **13,82%** | 8,03% | 8,84% | 9,65% |
| 9 | IR | **4,49%** | **12,83%** | 6,69% | 7,68% | 8,66% |

## 3. Xác suất báo cờ giả (`mc_length = 12`, `5.000` phép thử, `seed=20270103`)

| Cực quy ước | `TVD` vs `1/9` | `KL` (*nats*) | `N` tối thiểu ($\lambda \ge 15{,}5073$) | `P(>=1 số thiếu)` | Trội nhất số `5` (*) | Thiếu số `4` | Thiếu số `2` | Thiếu số `8` | Thiếu số `9` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `100% Văn` | `0,2483` | `0,1919` | **`37`** | `99,38%` | **`65,82%`** | `19,60%` | **`53,36%`** | **`50,00%`** | **`57,46%`** |
| `100% Thị` | `0,1713` | `0,0967` | **`86`** | `98,90%` | `43,80%` | **`60,86%`** | `17,44%` | `17,50%` | `18,62%` |

*(*) `dominant_rate_by_digit` tính mọi chữ số đồng hạng cao nhất (`cnt == max_c`) nên tổng qua 9 chữ số có thể lớn hơn `100%`.*

## 4. Kết luận khoa học

1. **Nhầm lẫn giới tính qua tên đệm:** Cùng một cơ cấu họ và tên chính, chỉ đổi tên đệm `Văn` sang `Thị` đảo chiều hoàn toàn xác suất khuyết của **`4` chữ số (`4`, `2`, `8`, `9`)**: số `4` khuyết nhảy từ **`19,60%` → `60,86%`**, còn số `9` khuyết rơi từ **`57,46%` → `18,62%`**.
2. **Đỉnh số `5` gần `2/3` nhóm `Văn`:** Trong mô hình `100% Văn` (`L=12`), số `5` đạt **`28,30%`** và trở thành chữ số trội nhất ở **`65,82%`** phép thử ngẫu nhiên.
3. **Chuẩn hiển thị bắt buộc:** Mọi diễn giải thống kê bảng `1–9` cho người Việt **phải trừ riêng thiên lệch họ (Chuyên khảo 82) lẫn quy ước tên đệm (`Văn`/`Thị`)**, tránh gắn suy diễn tính cách hay vận mệnh lên một hệ quả thuần ngôn ngữ – văn hóa.

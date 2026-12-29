# Giải Phẫu Thực Chứng Thiết Bản Thần Số (`18.767` Điều Văn, Hàm Nén Thông Tin & Bí Ẩn `"Bảng Tuổi Lệch ~1/3"`)

> **Nguồn số liệu tái lập:** [so-lieu-thiet-ban.json](file:///tmp/yi-wt-mui2-thiet-ban-ky-mon/docs/nghien-cuu-thiet-ban-ky-mon/so-lieu-thiet-ban.json) (`SEED = 20270103`, `MC_PERMS = 20.000`, đọc chỉ-đọc `?mode=ro` trên `data/yi_wiki/wiki.sqlite3`, chạy hết `1,11` giây).  
> **Kỷ luật học thuật:** Tuân thủ `ADR-0002` (không sửa sách gốc) và `Iron Rule #4/#6/#8/#9` (đọc đồng dạng, bác bỏ thẳng **BÁC BỎ** khi kiểm định thống kê thất bại).

---

## 1. Thí Nghiệm `TB1` — Giải Phẫu Kho `18.767` Điều Văn (`DB-邵乙` vs `图解`)

| Chỉ số | `DB-邵乙` (`thiet-ban-than-so`) | `图解` (`thiet-ban-than-so-tujie`) | Tổng / Đối chiếu |
| --- | ---: | ---: | ---: |
| Tổng dòng điều văn | `12.009` | `6.758` | **`18.767`** |
| Dòng có chữ Hán (`zh <> ''`) | `11.238` | `6.758` | `17.996` |
| Dòng sách để trống (`zh == ''`) | `771` | `0` | `771` |
| Đã dịch tiếng Việt (`vi`) | `6.868` | `0` | `6.868` |
| Chưa dịch (trên dòng có chữ Hán) | **`4.370`** *(gần số `4.361` trong `roadmap.md`)* | `6.758` | `11.128` |
| Có cột nhãn tuổi (`age_marks_raw`) | `4.320` | `3.914` | `8.234` |
| Độ tin cậy đánh số (`seq_confidence`) | `vi-tri-2: 10.960`, `sach-de-trong: 771`, `di-ban: 264`, `uncertain-qwen: 8`, `vi-tri-1: 5`, `mineru-only: 1` | `anchored: 6.689`, `counted: 69` | — |

- **Độ khớp giữa hai ấn bản trên `6.419` số giao nhau:**
  - Trùng khít sau bỏ dấu câu: **`3.817 / 6.419` (`59,46%`)**.
  - Khớp tiền tố / chuỗi con: `1.470 / 6.419` (`22,90%`).
  - **Bất đồng nội dung thật sự:** **`1.132 / 6.419` (`17,64%`)**.
- **Rò rỉ mật mã Lưu Độ (`9003–10155`):** `DB-邵乙` `0/964` (`0,00%`), `图解` `1/669` (`0,15%`) — bộ lọc `_flu` trong `kao_khac.py` đang chặn tốt.
- **Tỷ lệ nền cảm xúc (`Barnum Base Rate` — tỷ lệ câu trung tính/chung chung dễ khớp với bất kỳ ai):** trên `11.238` câu `DB-邵乙` có chữ Hán:
  - Trung tính: **`7.806` (`69,46%`)**
  - Chỉ tích cực: `1.520` (`13,53%`)
  - Chỉ tiêu cực: `1.596` (`14,20%`)
  - Vừa tích cực vừa tiêu cực: `316` (`2,81%`)
  - Nhắc lục thân (cha mẹ, anh em, vợ chồng, con cái): **`3.106` (`27,64%`)**

---

## 2. Thí Nghiệm `TB2` — Phẫu Thuật Hàm Nén Thông Tin (`lap_so.py`, `van_nien.py`, `kao_khac.py`)

Không gian đầu vào Bát Tự có `518.400` lá ($\log_2 518.400 = 18,9837$ bit), thêm giới tính là `1.036.800` trường hợp ($19,9837$ bit). Quét `10.000` lá lịch thật (`1900–2049`) lộ rõ các điểm thắt cổ chai toán học:

| Cơ chế trong mã nguồn | Kết quả đo thực nghiệm | Ý nghĩa khoa học |
| --- | --- | --- |
| `_tien_thien_menh_so` vs Cung Mệnh Tử Vi | **`0,0 bit`** thông tin mới | Trùng khít công thức đại số `(tháng âm + 1 - chi giờ) mod 12 + 1` với Cung Mệnh Tử Vi. |
| Bảng `NGU_AM_MAP` (`lap_so.py`) | **Trùng hàng `(3, 4) == (11, 12)`** (`True`) | Hai cặp Tiên Thiên Mệnh Số khác nhau chia sẻ cùng 1 dòng phối ngũ âm. |
| `本命数` (`lap_thiet_ban_so`) | **`750` giá trị** (`181..930`, tối đa `25 × 30 = 750`), `entropy = 9,4966` bit *(lượng thông tin hiệu dụng)* | **Hệ số nén `1.382,4 : 1`** so với `518.400 × 2` lá sinh! Mọi cặp lá cùng `(Bản mệnh số)` sẽ nhận chung khung số; độ phủ `ban_menh_dieu_van` đạt `10.000 / 10.000` (`0,00%` thiếu). |
| `basic_so` (`van_nien.py`) | **`3` chữ số `{3, 4, 6}` → `81` giá trị** (`3^4 = 81`), trần `entropy = 6,3399` bit | **Hệ số nén `6.400 : 1`** so với `518.400` lá Bát Tự! Hai phép Đại vận/Lưu niên Thiết Bản này chỉ phân biệt tối đa `81` nhóm người. |
| `kao_khac_cha_me` (`kao_khac.py`, đủ `60` Hoa Giáp trụ Năm) | **`12/60` năm (`20%`) mất `父母爻`**; **`4/12` con giáp (`Dần, Mão, Thân, Dậu`) không bao giờ xuất hiện** | Về lý thuyết thông tin, cặp tuổi cha+mẹ chỉ mang $\log_2 144 = 7,1699$ bit (một con giáp đơn chỉ $3,5850$ bit) trong khi mục tiêu `120` khắc là $6,9069$ bit → **hàm băm ngược từ lời khai gia đạo**, không phải phép suy diễn nhân quả từ giờ sinh. |

---

## 3. Thí Nghiệm `TB3` — Giải Mã Bí Ẩn `"Bảng Tuổi Lệch ~1/3"` & Kiểm Mù `N = 100` Danh Nhân

### 3.1 Giải mã triệt để độ lệch tuổi (`500` lá × `80` tuổi = `40.000` lượt lưu niên)
- **`age_marks_raw` (`21.653` lượt có nhãn tuổi rõ):**
  - Khớp chính xác tuyệt đối (`Δ = 0`): **`13.988 / 21.653` (`64,60%`)** → độ lệch tuyệt đối = **`35,40%`** *(trùng khớp con số ước lượng `"~1/3"` trong `roadmap.md`!)*.
  - Lệch **`+1` tuổi**: `2.817` lượt (`13,01%`); lệch **`-1` tuổi**: `2.177` lượt (`10,05%`).
  - **Khớp trong biên `±1` tuổi (tuổi mụ / câu song niên):** **`18.982 / 21.653` (`87,66%`)** — độ lệch ngoài `±1` chỉ còn **`12,34%`**!
- **Đối chiếu chữ Hán trực tiếp (`zh_regex_age`, `436` lượt có ghi `X岁/歲`):**
  - Khớp tuyệt đối: `277 / 436` (`63,53%`); lệch `+1`: `159 / 436` (`36,47%`).
  - **Khớp trong biên `±1` tuổi: `436 / 436` (`100,00%`)!**
- **Phân rã theo ấn bản & độ tin cậy:**
  - `DB-邵乙` (`21.574` lượt): khớp tuyệt đối `64,80%`, `±1` tuổi **`87,69%`**.
  - `图解` fallback (`79` lượt): khớp tuyệt đối `11,39%`, `±1` tuổi `79,75%`.
  - `vi-tri-1` (`32` lượt): khớp tuyệt đối **`100,00%`**; `di-ban` (`45` lượt): khớp tuyệt đối `44,44%`.
- **Quét dịch chỉ số `Δseq ∈ [-10..+10]`:** đỉnh khớp nằm sắc nét tại **`Δseq = 0` (`1.369` lượt)** so với chỉ `4–42` lượt ở mọi giá trị lệch khác → **BÁC BỎ giả thuyết bảng DB bị trôi số**! Nguyên nhân gốc của con số `"lệch ~1/3"` gồm: (1) **`23,06%`** là câu song niên / chênh lệch `±1` tuổi mụ–tuổi tròn; (2) **`12,34%`** là các câu ghi tuổi đa mốc (`+3, +10, +29, +36, +26`) và bản `di-ban` / `图解` fallback.

### 3.2 Kiểm định bác bỏ mù `N = 100` danh nhân lịch sử (`death_year <= 2015`, `Monte Carlo = 20.000` phép hoán vị dấu, `Bonferroni α = 0,025`)
- So sánh điểm cảm xúc điều văn lưu niên (`DB-邵乙`) tại **năm đỉnh cao sự nghiệp (`peak_year`)** và **năm biến cố / qua đời (`adverse_year`)**:
  - Điểm trung bình năm đỉnh cao: **`+0,0600`**
  - Điểm trung bình năm biến cố: **`+0,1200`** *(ngược chiều dự đoán!)*
  - Chênh lệch trung bình (`peak - adverse`): **`-0,0600`** (`SD = 0,9192`, `Cohen's d = -0,0653`)
  - **`p = 0,589671` (`>> α = 0,025`) → BÁC BỎ** giả thuyết điều văn lưu niên Thiết Bản phân biệt được năm đỉnh cao và năm biến cố.

---

## 4. Bảng Phân Loại 3 Cột Cho CEO Anh Thắng

| 1. Đã chứng minh chắc chắn | 2. Giả thuyết mở (kèm điều kiện bác bỏ `H0`) | 3. Mê lầm / Lỗi kỹ thuật / Cần loại bỏ |
| --- | --- | --- |
| - Kho `tabular_verses` có đủ `18.767` dòng (`DB-邵乙`: `12.009`, `图解`: `6.758`), còn `4.370` dòng `DB-邵乙` có chữ Hán chưa dịch.<br>- `Δseq = 0` (`1.369` vs `4–42`): đánh số `DB-邵乙` **không bị trôi**; `"lệch ~1/3"` (`35,40%`) phần lớn do câu `±1` tuổi (`87,66%` khớp `±1`, `100%` ở câu chữ Hán).<br>- `本命数` nén `1.382,4:1` (`750` giá trị); `basic_so` nén `6.400:1` (`81` giá trị). | - Hoàn thiện dịch `4.370` dòng `DB-邵乙` và kiểm thử phân tách `±1` tuổi mụ vs tuổi tròn trên bộ câu có cặp song niên (`H0`: không cải thiện được `12,34%` ngoài `±1`).<br>- Kiểm định độc lập biến thể `卦中取数 / 八卦滚` (`图解`) khi đã có bộ `vi` sạch (`H0`: `p >= 0,025` sau `Bonferroni`). | - **BÁC BỎ** khả năng dự báo năm đỉnh cao vs năm biến cố của chuỗi lưu niên Thiết Bản (`p = 0,5897`, chiều ngược `-0,06`).<br>- **BÁC BỎ** `考刻` sơ khắc dùng 1 cặp sinh tiêu như suy diễn nhân quả (`12/60` năm khuyết `父母爻`, `4/12` con giáp `Dần/Mão/Thân/Dậu` không bao giờ ra).<br>- Trùng hàng `NGU_AM_MAP[(3,4)] == NGU_AM_MAP[(11,12)]` và `69,46%` câu trung tính dễ gây hiệu ứng `Barnum`. |

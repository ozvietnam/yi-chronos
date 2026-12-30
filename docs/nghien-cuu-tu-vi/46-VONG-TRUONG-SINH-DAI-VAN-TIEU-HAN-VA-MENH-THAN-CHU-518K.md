# Chuyên khảo 46 — Vòng *Trường Sinh* (*Thủy–Thổ* vs *Hỏa–Thổ*), *Đại Vận*, *Tiểu Hạn* (*Trùng Phùng Thái Tuế*) và *Mệnh Chủ / Thân Chủ* trên `518.400` lá số

> **Thời gian chạy:** **`0,28 s`** vét cạn toàn bộ **`518.400`** lá số (`60` Hoa Giáp × `12` tháng × `30` ngày × `12` giờ × `2` giới).
> **Đối chứng trực tiếp `cast_la_so()`:** **`120`** lá số phân tầng (`60` Hoa Giáp × `2` giới) — **`0` sai lệch** (`cross_check: {charts: 120, mismatches: 0}`).
> **Số liệu gốc:** [`so-lieu-dot-93-lifecycle-518k.json`](so-lieu-dot-93-lifecycle-518k.json) · **Kịch bản:** [`kiem_chung_dot_93_lifecycle_518k.py`](../../scripts/tu_vi_lab/kiem_chung_dot_93_lifecycle_518k.py).
> **Tinh thần đọc cổ tịch:** *Mọi con số là định lý tổ hợp và tỷ lệ nền (`base rate`) từ công thức an sao đang chạy trong kho mã; không dùng để phán định số phận.*

---

## 1. Định lý đối xứng *Cục*, *Đại Vận* và *Vòng Trường Sinh*

- **`Cục` (`2, 3, 4, 5, 6`):** chia **đều tuyệt đối** **`103.680 / 518.400 = 20,0000%`** (`1/5`) mỗi Cục.
- **Chiều `Đại Vận` (`dai_van_direction`):** chia **đều tuyệt đối** `thuận = nghịch = 259.200` (`50,0000%`).
- **`Vòng Trường Sinh` tại `Mệnh` và `Thân`:** chia **đều tuyệt đối** **`43.200 / 518.400 = 8,3333%`** (`1/12`) cho đủ cả `12` trạng thái.
- **Đảo pha `180°` ở `Thổ Ngũ Cục` (`Tử Vi` vs `Bát Tự`):** trên đúng **`103.680` lá (`20,0000%`)**, *Tử Vi* khởi `Thân` (*Thủy–Thổ đồng cung*) còn *Bát Tự* khởi `Dần` (*Hỏa–Thổ đồng cung*), lệch đúng **`6` cung (`180°`)** — tức mọi cặp trạng thái đối xứng nhau bị lật ngược (`Trường Sinh ↔ Bệnh`, `Đế Vượng ↔ Thai`, `Lâm Quan ↔ Tuyệt`, `Quan Đới ↔ Mộ`, `Mộc Dục ↔ Tử`, `Suy ↔ Dưỡng` — mỗi chiều đúng `8.640` lá, tổng `12 × 8.640 = 103.680`).

---

## 2. Bất biến tuyệt đối của `6` vòng *Đại Vận* (`cycle_1 .. cycle_6`)

Vì `Mệnh` phủ đều `12` cung và chiều quay `±1` đối xứng `50/50`, cả `6` vòng đại vận đầu đời **có tỷ lệ nền giống hệt nhau tuyệt đối**:

| Vòng Đại Vận (`cycle_1` → `cycle_6`) | Gặp `Vô Chính Diệu` (`VCD`) | Gặp `Tuần` hoặc `Triệt` |
| :--- | :---: | :---: |
| Mỗi vòng `k ∈ {1..6}` | **`85.824` (`16,5556%`)** | **`158.400` (`30,5556%`)** |

---

## 3. Định lý bất đối xứng giới của *Tiểu Hạn == Lưu Niên* (*"Trùng Phùng Thái Tuế"*)

Hàm `tieu_han_for_age(year_branch, gender, age)` khởi tại `Thìn` (`Dần-Ngọ-Tuất`), `Tuất` (`Thân-Tý-Thìn`), `Mùi` (`Tỵ-Dậu-Sửu`), `Sửu` (`Hợi-Mão-Mùi`), rồi nam đi thuận (`+1`), nữ đi nghịch (`-1`), trong khi địa chi năm Lưu Niên luôn đi thuận (`+1`):

| Giới tính | Tổng ô `(chi năm × 12 tuổi)` | Số lần `Tiểu Hạn == Lưu Niên` | Tỷ lệ | Phân bố theo chi |
| :--- | :---: | :---: | :---: | :--- |
| **Nam** (`+1`, cùng chiều Lưu Niên) | `144` | **`0`** | **`0,0000%`** | *(rỗng — bất khả thi về đại số!)* |
| **Nữ** (`-1`, ngược chiều Lưu Niên) | `144` | **`24`** | **`16,6667%`** (`1/6`) | Đủ `12` chi, mỗi chi `2` lần |

- **Chứng minh đóng:** với **Nam**, hiệu `ln_i − th_i ≡ yb_i − start(yb_i) (mod 12)` **triệt tiêu biến tuổi** và chỉ nhận giá trị trong **`{2, 6, 10}`** (không bao giờ bằng `0`), nên **nam giới có `0%` xác suất gặp `Tiểu Hạn == Lưu Niên` suốt đời** (`0 / 259.200` lá số mọi tuổi).
- **Với Nữ**, phương trình `2 · (age − 1) ≡ start(yb_i) − yb_i ∈ {2, 6, 10} (mod 12)` luôn chẵn nên có **đúng `2` nghiệm cách nhau `6` tuổi** trên mọi chi năm sinh (`24 / 144 = 16,6667%`).

---

## 4. Phân bố *Mệnh Chủ* & *Thân Chủ* — `2` tập `7` sao tách rời và lệch tần suất `2×`

Cả hai bảng đều lấy đúng **`7` sao** và **không giao nhau** (`Mệnh Chủ ∩ Thân Chủ = ∅`), với `5` sao chiếm gấp đôi (`86.400 = 16,6667%`) và `2` sao chiếm một nửa (`43.200 = 8,3333%`):

| Nhóm | `5` sao tần suất `2×` (`86.400` lá / `16,6667%` mỗi sao) | `2` sao tần suất `1×` (`43.200` lá / `8,3333%` mỗi sao) |
| :--- | :--- | :--- |
| **`Mệnh Chủ`** *(theo chi cung `Mệnh`)* | `Lộc Tồn`, `Cự Môn`, `Văn Khúc`, `Liêm Trinh`, `Vũ Khúc` | `Tham Lang`, `Phá Quân` |
| **`Thân Chủ`** *(theo chi `năm sinh`)* | `Thiên Tướng`, `Thiên Lương`, `Thiên Đồng`, `Văn Xương`, `Thiên Cơ` | `Linh Tinh`, `Hỏa Tinh` |

- **`Mệnh Chủ` đồng cung với cung `Mệnh`:** **`39.744 / 518.400 = 7,6667%`**, thấp hơn kỳ vọng ngẫu nhiên `1/12 = 8,3333%` (`43.200`) đúng **`-3.456` lá số**. Phân rã chính xác: cặp cung **`Dần + Tuất`** (`Mệnh Chủ = Lộc Tồn`) hụt **`-2.880` lá** (`83,33%` độ lệch: riêng cung **`Tuất`** hụt `-3.600` lá vì `Lộc Tồn` không bao giờ rơi vào tứ mộ `Sửu/Thìn/Mùi/Tuất` — Chuyên khảo `44`, còn cung **`Dần`** dư `+720` lá); `5` chính tinh còn lại hụt **`-576` lá**; `Văn Khúc` đúng bằng kỳ vọng (`7.200`).
- *Ghi chú phạm vi:* `5` chính tinh (`Tử Vi`, `Thiên Phủ`, `Thái Dương`, `Thái Âm`, `Thất Sát`) **không bao giờ** xuất hiện trong bảng `Mệnh Chủ` lẫn `Thân Chủ` đang cài trong `engine/tu_vi/an_sao.py:611-651`.

---

## 5. Giới hạn phép kiểm

- Nghiên cứu kiểm chứng công thức **đang chạy trong `engine/tu_vi/an_sao.py`**; chưa khảo sát biến thể `Thân Chủ` đảo `Hỏa Tinh / Linh Tinh` ở năm `Tý / Ngọ` nếu có sách chép khác.
- Chỉ kiểm `6` vòng `Đại Vận` đầu (`cycle_1 .. cycle_6`, tương ứng khoảng tuổi `2–65`: `cuc=2: 2..61` đến `cuc=6: 6..65`); không sửa bất kỳ tệp `engine/` hay `data/` nào.

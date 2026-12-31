# Chuyên khảo 03 — Kiểm Toán Đại Số Bảng Khởi Số Thiết Bản (`749/749` Đối Cực) & Định Lý `0/144` *Cung Mệnh* Liên Môn

> **Đợt 163 (`TB4–TB5`)** · Kiểm toán trọn vẹn bộ bảng khởi số *Thiết Bản Thần Số* (hậu bản vá `#940`) không phụ thuộc cơ sở dữ liệu ngoài: **(1)** độ phủ `1.500` ô `12` tịch quái, `288` ô bí số *Bản mệnh*, và `1.600` ô lưu niên chẵn/lẻ `1..80`; **(2)** đối chiếu liên môn `60/60` *Nạp Âm*, `120` ô *Ngũ âm* và chứng minh định lý chênh lẻ **`0/144`** giữa *Tiên Thiên Mệnh Số* (*Thiết Bản*) và *Cung Mệnh* (*Bát Tự*) · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TB4` — Kiểm toán toàn vẹn bảng khởi số *Thiết Bản*

| Hạng mục bảng khởi số | Kết quả chính xác | Tỷ lệ | Nhận xét kỹ thuật |
|---|---:|---:|---|
| Giá trị *Bản mệnh số* khả dĩ | `750` (`181..930`) | `100,00%` | `25 × 30 = 750` trạng thái × `2` khắc = `1.500` ô |
| Bảng tịch quái theo `(khắc, bản mệnh)` | `1.499 / 1.500` | `99,93%` | Thiếu **đúng `1` ô** duy nhất: **`正刻\|700`** |
| Đối xứng đối cực `初刻 ↔ 正刻` | **`749 / 749`** | **`100,00%`** | Mọi cặp đều là quẻ đối cực chuẩn (`复↔姤`, `临↔遁`, `泰↔否`, `大壮↔观`, `夬↔剥`, `乾↔坤`) |
| Bảng đơn giản dự phòng (`hex_simple`) | `726 / 750` | `96,80%` | **`666/726` (`91,74%`)** trùng `初刻`, chỉ `2/726` trùng `正刻`, `58/726` lệch cả hai |
| Bản vá **`#940`** tại `正刻\|700` | `临` → **`遁`** | — | Suy trực tiếp từ đối cực của `初刻\|700 = 临`, không sửa bảng gốc |
| Bảng bí số *Bản mệnh* (`288` ô) | **`256 / 288`** đủ `4` mục | `88,89%` | `32/288` (`11,11%`) thiếu ít nhất `1` mục (`tài năng: 18`, `tài vận: 8`, `huynh đệ: 6`) |
| Bảng lưu niên `1..80` (`40` chữ cái) | **`800/800` lẻ + `800/800` chẵn** | **`100,00%`** | `20` chữ lẻ (`1..79`) & `20` chữ chẵn (`2..80`) tách rời hoàn toàn (`0` giao); dải `1..107` thiếu duy nhất tuổi `106` |

- **Lưu ý thực dụng cho người đọc:** bảng dự phòng đơn giản vốn thiên mạnh về *Sơ khắc* (`91,74%`), vì vậy việc suy quẻ đối cực trước khi dùng bảng dự phòng đã đóng kín lỗ hổng duy nhất `正刻|700`. Ngược lại, `32/288` (`11,11%`) cấu hình *Bản mệnh* vẫn còn khuyết `1` mục bí số (`18` ô thiếu *tài năng*, `8` ô thiếu *tài vận*, `6` ô thiếu *huynh đệ*) nên không nên suy đoán khi kết quả để trống.

---

## 2. Kết quả `TB5` — Đối chiếu liên môn *Thiết Bản* ↔ *Bát Tự*

| Phép đối chiếu liên môn | Kết quả đo | Ghi chú |
|---|---:|---|
| *Nạp Âm* `60` Hoa Giáp (*Thiết Bản* vs *Bát Tự*) | **`60 / 60` (`100,00%`)** | Đồng nhất tuyệt đối cả `60` cặp *Can–Chi* |
| Phân bố `120` ô *Ngũ âm* (`12` số × `10` can năm) | **`24` ô mỗi âm (`20,00%`)** | Cân bằng đều cho cả *Cung, Thương, Giác, Chủy, Vũ* |
| *Tiên Thiên Mệnh Số* (*Thiết Bản*) vs *Cung Mệnh* (*Bát Tự* tr. 291) | **`0 / 144` (`0,00%`)** | Định lý chênh lẻ `(2m − 3) mod 12` |

- **Chứng minh định lý `0/144`:** với tháng âm `m ∈ {1..12}` và chỉ số chi giờ `h ∈ {0..11}`, *Tiên Thiên Mệnh Số* của *Thiết Bản* đếm **thuận từ Dần** cho vị trí `(m + 1 − h) mod 12`, còn *Cung Mệnh* trong *Dự đoán theo Tứ trụ* (tr. 291) đếm **ngược từ Tý** cho vị trí `(4 − m − h) mod 12`. Hiệu hai công thức là **`(2m − 3) mod 12`**, luôn là **số lẻ** với mọi `m`, nên hai đại lượng cùng mang tên *«Cung Mệnh»* **không bao giờ trùng nhau** trên bất kỳ lá số nào (`0/144`).

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| **`749/749`** cặp `(初刻, 正刻)` đối cực tuyệt đối; bản vá **`#940`** sửa đúng lỗ hổng duy nhất `正刻\|700` (`临 → 遁`); bảng lưu niên `1..80` đủ **`1.600/1.600` (`100%`)**. | Khôi phục thêm `32` ô *Bản mệnh* còn thiếu (`18` *tài năng*, `8` *tài vận*, `6` *huynh đệ*) và tuổi `106` nếu có bản khắc gỗ gốc đối chiếu. | Dùng bảng dự phòng `hex_simple` cho *Chính khắc* (`91,74%` trùng *Sơ khắc*, gây lật ngược quẻ âm–dương). |
| *Nạp Âm* khớp **`60/60`**, *Ngũ âm* cân **`24/120`**, còn *Tiên Thiên Mệnh Số* và *Cung Mệnh* *Bát Tự* trùng **`0/144`** theo định lý chênh lẻ. | Nên gắn chú thích rõ quy ước đếm thuận/ngược nếu đặt *Thiết Bản* cạnh *Bát Tự* trên cùng màn hình. | Nhầm lẫn *Tiên Thiên Mệnh Số* (*Thiết Bản* / *Tử Vi*) với *Cung Mệnh* theo *Thiệu Vĩ Hoa* tr. 291 — hai phép luôn lệch số lẻ. |

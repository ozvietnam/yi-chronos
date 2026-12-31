# Giải Phẫu `am_duong_can_bang.py`: Thiên Lệch `16,00×` Nhiệt/Hàn & Hệ Quả Chẵn–Lẻ Âm/Dương

- **Ngày đo:** `2026-12-31`
- **Bản nền:** `origin/main` (sau PR `#999`)
- **Nguồn số liệu tái lập:** [so-lieu-am-duong-16x.json](so-lieu-am-duong-16x.json) · Kịch bản: `scripts/dong_y_lab/kiem_chung_am_duong_16x.py` · Kiểm thử: `tests/test_dot196_am_duong_16x.py`.
- **Ranh giới nhận thức:** Báo cáo chỉ đo các **đặc tính toán học và tỷ lệ nền** (`base rate`) của hàm `engine/dong_y/am_duong_can_bang.py` (tuyến sức khỏe Đông Y); không dùng để chẩn đoán bệnh hay đánh giá lâm sàng.

---

## 1. Thiên Lệch `16,00×` Giữa *Thiên Nhiệt* Và *Thiên Hàn* (`12⁴ = 20.736` Tổ Hợp Chi)

Hàm `evaluate_am_duong_can_bang(...)` **bỏ qua toàn bộ `4` Thiên Can** khi chấm nóng/lạnh (`ignores_heavenly_stems = true`) và chỉ đếm `4` Địa Chi qua bảng `ELEMENT_NHIET_HAN`:

- **Nhóm ấm/nóng (`nhiệt` + `ôn` = `8/12` chi, `66,67%`):** `Tỵ`, `Ngọ` (*Hỏa* — `nhiệt`), `Sửu`, `Thìn`, `Mùi`, `Tuất` (*Thổ* — `ôn`), và **`Dần`, `Mão` (*Mộc* — `ôn`)**. *(Lưu ý lệch chú thích mã nguồn: `engine/dong_y/am_duong_can_bang.py:46` ghi `# Số element nhiệt (hỏa + thổ)`, nhưng mã chạy tại dòng `82` gộp thêm cả `mộc` vào `nhiet_c`.)*
- **Nhóm mát/lạnh (`hàn` + `lương` = `4/12` chi, `33,33%`):** `Tý`, `Hợi` (*Thủy* — `hàn`) và `Thân`, `Dậu` (*Kim* — `lương`).

Với ngưỡng `abs(nhiet_c - han_c) <= 2` (`engine/dong_y/am_duong_can_bang.py:94`) trên tổng `nhiet_c + han_c = 4`:

| Kết luận `nhiet_han_balance` | Điều kiện `(nhiệt - hàn)` | Số tổ hợp / `20.736` | Tỷ lệ |
| --- | --- | ---: | ---: |
| **Cân bằng** | `-2, 0, +2` | **`16.384`** | **`79,01%`** (`64/81`) |
| **Thiên nhiệt (nóng)** | **`+4`** (`4/4` chi ấm/nóng) | **`4.096`** | **`19,75%`** (`16/81`) |
| **Thiên hàn (lạnh)** | **`-4`** (`4/4` chi mát/lạnh) | **`256`** | **`1,23%`** (`1/81`) |

→ Nhãn **`"thiên nhiệt (nóng)"` xuất hiện gấp đúng `16,00×` nhãn `"thiên hàn (lạnh)"`** (`(8/4)⁴ = 16`).

---

## 2. Hệ Quả Chẵn–Lẻ `am_duong_ratio`: `62,50%` Lá Số Bị Gắn Lệch

Trên trọn `60/60` Hoa Giáp, Thiên Can và Địa Chi luôn cùng cực tính (`hoa_giap_same_parity_of_60 = 60`). Do đó mọi lá số `4` trụ hợp lệ chỉ có `16` mẫu cực tính với `(am_count, duong_count)` **luôn chẵn** (`0-8`, `2-6`, `4-4`, `6-2`, `8-0`).

| Cặp `(Âm - Dương)` | `abs(am - duong)` | Số mẫu / `16` | Tỷ lệ | Nhãn tại ngưỡng `<= 2` (dòng `87`) |
| --- | ---: | ---: | ---: | --- |
| `4 - 4` | `0` | `6` | **`37,50%`** | `cân bằng` |
| `2 - 6` / `6 - 2` | `4` | `8` (`4 + 4`) | **`50,00%`** | `thiên dương` / `thiên âm` |
| `0 - 8` / `8 - 0` | `8` | `2` (`1 + 1`) | **`12,50%`** | `thiên dương` / `thiên âm` |

→ Vì bước nhảy của `abs(am_count - duong_count)` là bội số của `4` (`0, 4, 8`), ngưỡng `<= 2` khiến **`10/16 = 62,50%`** lá số bị gắn nhãn lệch (`31,25%` *thiên âm*, `31,25%` *thiên dương*), chỉ **`37,50%`** được xem là *cân bằng*.

---

## 3. Khuyến Nghị Kỹ Thuật (Đợt Sau)

1. Cập nhật chú thích `engine/dong_y/am_duong_can_bang.py:46` cho khớp mã thật (hoặc tách riêng `mộc` và `thổ ẩm` *Sửu/Thìn* khỏi nhóm *nhiệt*).
2. Ghi rõ tỷ lệ nền hoặc điều chỉnh thang điểm khi hiển thị cho người dùng để tránh hiểu nhầm *thiên nhiệt* `19,75%` vs *thiên hàn* `1,23%` hay *lệch âm/dương* `62,50%` là dấu hiệu bệnh lý.

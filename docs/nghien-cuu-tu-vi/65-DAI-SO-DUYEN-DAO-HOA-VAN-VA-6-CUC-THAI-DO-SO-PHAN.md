# Chuyên khảo 65 — Đại số `duyen`, `dao_hoa_van` và `4/6` cực chết trong `thai_do_so_phan` (`518.400` lá số)

> **Phạm vi:** Đo vét cạn chính xác (*exact exhaustive enumeration*) toàn bộ `518.400` lá số hợp lệ (`12` tháng × `30` ngày × `12` giờ × `60` hoa giáp năm × `2` giới) cho `engine/tu_vi/duyen.py`, `engine/tu_vi/thai_do_so_phan.py`, và kiểm kê tĩnh thẻ `nang` của `data/tu_vi/luat_van_han.json` + `data/tu_vi/ham_so_han.json`. Toàn bộ số liệu tái lập 100% từ [so-lieu-dot-153-duyen-thai-do.json](so-lieu-dot-153-duyen-thai-do.json) qua `scripts/tu_vi_lab/kiem_chung_dot_153.py`.

---

## 1. Tóm tắt điều hành (Đèn 3 Màu)

| Hạng mục | Kết quả đo thật | Ý nghĩa |
|---|---|---|
| `thai_do_so_phan` — trục `noi_ngoai > 0` | **`518.400 / 518.400` (`100,0%`)** | Mọi lá số đều nghiêng về *"Nội"* (`mean = +0,2848`) |
| `thai_do_so_phan` — cực trội (`dominant`) | **`noi_ngoai:+` `90,3889%`** · **`dinh_bien:+` `9,6111%`** | **`4 / 6` cực trội là mã chết (*dead code*, `0%`)** |
| `duyen.duyen_ca_nhan` — *"muộn / kén chọn"* | **`307.368 / 518.400` (`59,2917%`)** | Gần `3/5` dân số giả định bị gắn xu hướng *"muộn / kén chọn"* |
| `duyen.dao_hoa_van` (chu kỳ `12` năm) | **Luôn đúng `4 / 12` năm** ở cả `12/12` vị trí Mệnh | Định lý hình học: `Phu Thê = Mệnh − 2` không bao giờ đối cung `Mệnh` |
| `duyen.DAO_HOA_TINH` — khóa thừa | `['dao_hoa']` không xuất hiện trong `build_la_so_input` | Mã chuẩn của sao Đào Hoa là `ham_tri` (cũng đã có trong tập) |
| Kiểm kê `luat_van_han` & `ham_so_han` | `54` luật (`tang: 2`) & `122` luật (`benh_nang: 44`, `loi_che: 1`) | Đầy đủ cờ tách lời nặng khỏi lời thường |

---

## 2. Kiểm toán `engine/tu_vi/duyen.py` (`518.400` lá số)

### 2.1. Tỷ lệ nền của `duyen_ca_nhan()`

Phép kiểm bất biến đã xác nhận các sao thuộc `DAO_HOA_TINH` và `CO_QUA` không phụ thuộc ngày, giờ hay can năm (chỉ phụ thuộc chi năm và tháng âm lịch đối với *Thiên Diêu*). Kết quả quét trọn `518.400` lá:

| Tín hiệu (`duyen_ca_nhan`) | Số lá / `518.400` | Tỷ lệ |
|---|---:|---:|
| `xu_huong_muon_ken_chon` (*"muộn / kén chọn"*) | **`307.368`** | **`59,2917%`** |
| `xu_huong_thuan_de_co_duyen` (*"thuận / dễ có duyên"*) | `211.032` | `40,7083%` |
| `dao_hoa_ge_1` (`>= 1` sao đào hoa quanh Mệnh/Phu Thê) | **`272.400`** | **`52,5463%`** |
| `ban_doi_manh` (`Tử/Sát/Phá/Tham/Vũ` ở Phu Thê) | `172.800` | `33,3333%` |
| `co_than_qua_tu` (`Cô Thần / Quả Tú` quanh Mệnh/Phu Thê) | `172.800` | `33,3333%` |
| `phu_the_vcd` (Phu Thê Vô Chính Diệu) | `85.824` | `16,5556%` |
| `hoa_ky_phu_the` (`Hóa Kỵ` đóng Phu Thê) | `44.064` | `8,5%` |

- **Phân bố số sao đào hoa (`dao_hoa_count_dist`):** `0`: `246.000` · `1`: `151.200` · `2`: `86.400` · `3`: `31.200` · `4`: `3.600` (tổng = `518.400`).
- **Khóa không chạm tới (`dao_hoa_tinh_unreachable`):** `["dao_hoa"]` — hàm `build_la_so_input()` chỉ xuất `ham_tri`, `hong_loan`, `thien_hy`, `thien_rieu`, `dai_hao_nien`.
- **Ghi chú `dao_hoa_van()` — định lý `4 / 12` năm bất biến:** vì `Thiên Hỷ` luôn đối cung `Hồng Loan` (`(hl + 6) mod 12`) và `Phu Thê` luôn cách `Mệnh` `2` cung (`(Mệnh − 2) mod 12`, nên `Mệnh` và `Phu Thê` không bao giờ đối cung), trong bất kỳ chuỗi `12` năm liên tiếp nào, **cả `12 / 12` vị trí cung Mệnh đều nhận đúng `4` "năm có duyên"** (phân bố `{"4": 12}`).

---

## 3. Chứng minh lệch không gian `3` trục trong `engine/tu_vi/thai_do_so_phan.py`

Mô-đun `thai_do_so_phan.py` (hiện không nối API công khai, lưu như phép tính tham khảo theo sách) ánh xạ `14` chính tinh vào `3` trục (`dinh_bien`, `thu_tac`, `noi_ngoai`) với trọng số cung (`menh = 3,0`, `quan_loc/tai_bach/phu_the/phuc_duc = 1,5`, còn lại `1,0`; kiểm ở độ sáng đồng đều `brightness = 1,0` trên `12` cung chức năng, không gồm khóa `'than'`).

| Trục | Trung bình toàn không gian `518.400` lá | Tỷ lệ lá `> 0` |
|---|---:|---:|
| `dinh_bien` (`Định +` ↔ `Biến −`) | **`+0,1428`** | **`98,6111%`** |
| `thu_tac` (`Tác +` ↔ `Thụ −`) | **`+0,1403`** | **`91,6667%`** |
| `noi_ngoai` (`Nội +` ↔ `Ngoại −`) | **`+0,2848`** | **`100,0%`** |

### Phân bố cực trội (`dominant_poles`) trên `518.400` lá

| Cực trội | Số lá / `518.400` | Tỷ lệ |
|---|---:|---:|
| `noi_ngoai:+` (*"số nghiêng về TÍNH bên trong (Nội)"*) | **`468.576`** | **`90,3889%`** |
| `dinh_bien:+` (*"thiên RÈN/khoá số bằng ý chí (Định)"*) | `49.824` | `9,6111%` |
| `dinh_bien:-` (*Biến*) | `0` | `0,0000%` |
| `thu_tac:+` (*Tác*) & `thu_tac:-` (*Thụ*) | `0` | `0,0000%` |
| `noi_ngoai:-` (*Ngoại*) | `0` | `0,0000%` |

- Nguyên nhân toán học: khi cộng có trọng số cả `14` chính tinh trên một lá số, các sao mang tọa độ dương chiếm áp đảo trên cả `3` trục — đặc biệt `noi_ngoai` có **`11 / 14`** sao mang giá trị dương (`+0,5` hoặc `+1,0`), khiến trung bình bị kéo mạnh về phía dương và loại bỏ hoàn toàn `4 / 6` nhãn cực trội.
- Bài học thiết kế: trước khi dùng bất kỳ phép nhúng (*embedding*) tâm lý nào lên lá số, bắt buộc trừ giá trị trung bình toàn không gian (*mean-centering*) hoặc chuẩn hóa theo phân phối nền `518.400` lá để tránh hiệu ứng "mọi người đều giống nhau" (*Barnum*).

---

## 4. Kiểm kê tĩnh `luat_van_han.json` & `ham_so_han.json`

| Tệp nguồn | Tổng số luật | Phân bố nhãn `nang` |
|---|---:|---|
| `data/tu_vi/luat_van_han.json` (`luat_van.py`) | **`54`** | `""`: `52` · `"tang"`: `2` |
| `data/tu_vi/ham_so_han.json` (`loi_han.py`) | **`122`** | `""`: `77` · `"benh_nang"`: `44` · `"loi_che"`: `1` |

---

## 5. Đề xuất hành động (không sửa mã nguồn trong chuyên khảo này)

1. **P2 (`duyen.py`):** hiển thị kèm tỷ lệ nền thật (`59,29%` *"muộn / kén chọn"*, `52,55%` có sao đào hoa, và `4/12` năm bất biến của `dao_hoa_van`) để người đọc không hiểu nhầm đây là dấu hiệu hiếm; bỏ khóa chết `'dao_hoa'` khỏi `DAO_HOA_TINH`.
2. **P2 (`thai_do_so_phan.py`):** nếu về sau đưa trở lại giao diện, bắt buộc trừ trung bình nền (`dinh_bien − 0,1428`, `thu_tac − 0,1403`, `noi_ngoai − 0,2848`) trước khi chọn trục trội.

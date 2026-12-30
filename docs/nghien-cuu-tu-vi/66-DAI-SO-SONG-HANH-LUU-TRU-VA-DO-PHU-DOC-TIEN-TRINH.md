# Chuyên khảo 66 — Định lý song hành Lộc–Xương–Khúc (`luu_tru.py`), 76 sao bỏ sót (`per_cung_reading.py`) và độ phủ thực chứng `sao_noi_dung` (`doc_tien_trinh.py`)

> Dữ liệu tái lập: [`docs/nghien-cuu-tu-vi/so-lieu-dot-155-luu-tru-doc-tien-trinh.json`](so-lieu-dot-155-luu-tru-doc-tien-trinh.json) · Kịch bản: [`scripts/tu_vi_lab/kiem_chung_dot_155.py`](../../scripts/tu_vi_lab/kiem_chung_dot_155.py) · Kiểm thử khóa hồi quy: [`tests/tu_vi_lab/test_kiem_chung_dot_155.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_155.py).
> Lưu ý nguồn: đọc kho `wiki.sqlite3` ở chế độ chỉ-đọc (`?mode=ro`, *read-only*); các bảng cổ học được tôn trọng như kinh nghiệm cổ nhân kèm tỷ lệ nền (*base rate* — tần suất xảy ra tự nhiên) tính chính xác.

## 1. Tóm tắt phát hiện cốt lõi

1. **Định lý đồng biến hoàn toàn (`bijection` — song ánh) giữa Lưu Lộc Tồn, Lưu Văn Xương và Lưu Văn Khúc trong `engine/tu_vi/luu_tru.py`**:
   - Với **10/10 Thiên Can**: `luu_van_xuong(s) == (loc_ton(s) + 3) mod 12` và `luu_van_khuc(s) == (2 - luu_van_xuong(s)) mod 12`.
   - Hệ quả đại số: trên cả **100/100 cặp Can (Đại Vận × Lưu Niên)**, ba điều kiện hội chiếu tam phương tứ chính của `Lộc Tồn`, `Lưu Văn Xương` và `Lưu Văn Khúc` có **bảng chân trị giống hệt nhau 100%**! Do đó `song_loc_lt` và `xuong_khuc_hoi` **không phải hai tín hiệu độc lập** mà cùng là một chỉ báo duy nhất ở tỷ lệ **`1.368 / 3.600 = 38,00%`** trên toàn bộ cặp `60 × 60` Hoa Giáp.
2. **Tập con tuyệt đối & hiệu ứng trùng Hóa Kỵ theo trường phái (`60 × 60 = 3.600` cặp Đại Vận × Lưu Niên)**:
   - `Hóa Lộc trùng sao` xảy ra ở **`360 / 3.600 = 10,00%`** và luôn kéo theo `Lộc Tồn ĐV+LN` hội chiếu (`song_loc_hoa_without_lt = 0`).
   - `song_ky` đạt **`360 / 3.600 = 10,00%`** ở 3 phái (`mac_dinh`, `toan_thu_ban_dich`, `trung_chau`), nhưng tăng lên **`432 / 3.600 = 12,00%`** ở 2 phái (`toan_thu_gian_the`, `thien_luong`) vì **cả Can `Ất` lẫn Can `Canh` đều an Hóa Kỵ vào `Thái Âm`** (`+72 = 2 × 36` cặp khác Can).
   - `nien_giai_dong_chieu` đạt **`1.200 / 3.600 = 33,33%`** nhưng **liên đới chẵn–lẻ Hoa Giáp** (*parity coupling* — do `gcd(10, 12) = 2`): xác suất có điều kiện `P(Niên Giải hội | Lộc Tồn hội) = 624/1.368 = 45,61%`, cao gấp **`1,77×`** so với `P(Niên Giải hội | không hội Lộc Tồn) = 576/2.232 = 25,81%`.
   - Tổng hợp **`any_hit`** (ít nhất 1 trong 4 danh sách trùng điệp khác rỗng): **`1.944 / 3.600 = 54,00%`** (3 phái) và **`2.016 / 3.600 = 56,00%`** (2 phái trùng `Thái Âm` Kỵ).
   - `missing_tu_hoa_targets_in_luu_tru_star_pos = {}` (**0/200 ô** bị rơi sao mục tiêu trong 5 phái × 10 Can × 4 Hóa).
3. **`engine/tu_vi/per_cung_reading.py` bỏ sót `76` sao phụ/vòng**:
   - Đủ `14/14` định nghĩa chính tinh trong `concept_dict` (độ dài `31–67` ký tự, **`0` trường hợp bị cắt ở ngưỡng `[:170]`**).
   - Tuy nhiên hàm chỉ ghép `phu_tinh` (`6` sao) + `sat_tinh` (`7` sao) = `13` sao, bỏ qua **`76` sao khác** (`sao_q2: 13`, `sao_le: 27`, `thai_tue_belt: 12`, `bac_si_belt: 12`, `tuong_tinh_belt: 12`; `sao_q3: 0`). *(Lưu ý: vòng `trang_sinh` 12 sao không nằm trong cả `per_cung_reading.py` lẫn `doc_tien_trinh._stars_per_cung`.)*
4. **Độ phủ thực chứng `sao_noi_dung` trong `engine/tu_vi/doc_tien_trinh.py`** (mẫu `120` lá = `10` Can × `12` tháng, trung bình **`103,0` sao/lá**, `0` lá trùng tên sao; áp đầy đủ bộ lọc runtime `đã duyệt đối kháng = 1` **và** loại `sua_cung.ma_dong()`):
   - Bộ lọc `đã duyệt đối kháng = 1` đang chặn sạch **`165` dòng bịa (`fv = -1`: `51 cung + 33 def + 81 ket_hop`)** và `408` dòng chờ duyệt (`fv = 0`), chỉ giữ **`2.038` dòng đã duyệt** (`916 cung + 478 def + 644 ket_hop`); ngoài ra `sua_cung.ma_dong()` loại thêm **4 cặp `(sao, cung)`** khỏi tra cứu runtime (`Hóa Quyền@Tật Ách`, `Hóa Quyền@Điền Trạch`, `Quan Phù@Tật Ách`, `Thiên Mã@Điền Trạch`).
   - Độ phủ **`def`** (tính chất từng sao): **`97,09%`** trên 12 cung (`12.000/12.360`), **`97,01%`** trên 4 cung tiến trình (`3.896/4.016`); chỉ `3` sao mẫu thiếu định nghĩa đã duyệt (`Hỷ Thần`, `Quốc Ấn`, `Đại Hao đào hoa`).
   - Độ phủ **`cung`** (sao đóng tại từng cung, đúng runtime `_pull()`): **`39,79%`** trên 12 cung (`4.918/12.360`, trung bình **`65,02` mục `gaps` (`def + cung`)/lá**), **`39,94%`** trên 4 cung tiến trình (`1.604/4.016`, trung bình **`21,10` mục `gaps` (`def + cung`)/lá**). *(Do 360 lượt thiếu `def` đồng thời thiếu `cung`, một sao thiếu cả hai sẽ ghi 2 mục vào danh sách `gaps`.)*
   - Riêng **`168` ô chính tinh × 12 cung**, đã phủ **`165 / 168`** (không bị ảnh hưởng bởi `ma_dong()`); cả `3` ô khuyết đều ở cung **`Nô Bộc`**: `Thiên Tướng @ Nô Bộc` (`0` dòng), `Tử Vi @ Nô Bộc` (`0` dòng), và `Vũ Khúc @ Nô Bộc` (`1` dòng `fv = -1` đã bị chặn đúng quy tắc im-lặng-khi-thiếu-nguồn).
   - Ghi nhận kỹ thuật nhỏ: `doc_tien_trinh.py:165,226` (trên nền trước bản vá) mở `sqlite3.connect(...)` chưa gắn `?mode=ro`. *(Chuyên khảo 65 được nộp ở PR song song để giữ mạch đánh số 64 → 65 → 66.)*

## 2. Bảng song ánh 10 Thiên Can (`Lộc Tồn ↔ Lưu Văn Xương ↔ Lưu Văn Khúc`)

| Thiên Can | Lộc Tồn | Lưu Văn Xương (`+3 mod 12`) | Lưu Văn Khúc (`2 - Xương mod 12`) |
| --- | --- | --- | --- |
| Giáp | Dần | Tỵ | Dậu |
| Ất | Mão | Ngọ | Thân |
| Bính | Tỵ | Thân | Ngọ |
| Đinh | Ngọ | Dậu | Tỵ |
| Mậu | Tỵ | Thân | Ngọ |
| Kỷ | Ngọ | Dậu | Tỵ |
| Canh | Thân | Hợi | Mão |
| Tân | Dậu | Tý | Dần |
| Nhâm | Hợi | Dần | Tý |
| Quý | Tý | Mão | Hợi |

**Chứng minh nhanh:** Hai cung cách nhau độ lệch `Δ ∈ {0, 4, 6, 8} (mod 12)` bất biến dưới phép tịnh tiến (`+3`) lẫn phép phản xạ (`2 - x`). Vì vậy hai phép kiểm chiếu tam phương tứ chính của `Lộc Tồn`, `Lưu Văn Xương` và `Lưu Văn Khúc` tương đương tuyệt đối trên mọi cặp Can.

## 3. Ma trận tỷ lệ nền trùng điệp Đại Vận × Lưu Niên (`60 × 60 = 3.600` cặp)

| Trường phái Tứ Hóa | `song_loc_lt` | `song_loc_hoa` | `song_loc_any` | `song_ky` | `xuong_khuc_hoi` | `nien_giai_dong_chieu` | `any_hit` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `mac_dinh` | 1.368 (38,00%) | 360 (10,00%) | 1.368 (38,00%) | 360 (10,00%) | 1.368 (38,00%) | 1.200 (33,33%) | 1.944 (54,00%) |
| `toan_thu_ban_dich` | 1.368 (38,00%) | 360 (10,00%) | 1.368 (38,00%) | 360 (10,00%) | 1.368 (38,00%) | 1.200 (33,33%) | 1.944 (54,00%) |
| `trung_chau` | 1.368 (38,00%) | 360 (10,00%) | 1.368 (38,00%) | 360 (10,00%) | 1.368 (38,00%) | 1.200 (33,33%) | 1.944 (54,00%) |
| `toan_thu_gian_the` | 1.368 (38,00%) | 360 (10,00%) | 1.368 (38,00%) | 432 (12,00%) | 1.368 (38,00%) | 1.200 (33,33%) | 2.016 (56,00%) |
| `thien_luong` | 1.368 (38,00%) | 360 (10,00%) | 1.368 (38,00%) | 432 (12,00%) | 1.368 (38,00%) | 1.200 (33,33%) | 2.016 (56,00%) |

> **Ý nghĩa chống hiểu nhầm cho người đọc:** Khi ứng dụng báo một năm đồng thời có *"Lộc Tồn ĐV+LN"* và *"Xương–Khúc hội"*, đó thực chất chỉ là **một biến cố Thiên Can duy nhất (`38%` số năm ngẫu nhiên)** được biểu diễn qua hai cặp sao đồng biến, không phải "hai xác nhận độc lập cộng dồn". Tương tự, `54%–56%` mọi cặp (Đại Vận, Lưu Niên) đều chạm ít nhất một cờ `trung_diep`.

## 4. Khuyến nghị kỹ thuật kế tiếp (ngoài phạm vi PR tài liệu này)

- Cân nhắc gắn `?mode=ro` cho `sqlite3.connect` trong `engine/tu_vi/doc_tien_trinh.py:165,226`.
- Nếu muốn mở rộng `per_cung_reading.py`, bổ sung rõ nhãn nhóm `sao_q2`/`sao_le`/3 vòng thay vì im lặng bỏ qua `76` sao.
- Ghi chú ngắn khi hiển thị `xuong_khuc_hoi` cùng `song_loc_lt` để người dùng không nhầm hai cờ đồng biến là bằng chứng độc lập.
- Tra cứu thêm cổ thư để bù 3 ô `Nô Bộc` đang trống nguồn đã duyệt (`Thiên Tướng`, `Tử Vi`, `Vũ Khúc`).

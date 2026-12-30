# Chuyên khảo 49 — Giải phẫu đại số `phi_hoa()` (*Tự Hóa*, *Trùng Phùng* `× 5` phái) và *Thiên Thương / Thiên Sứ hội sát* trên `518.400` lá số

> **Thời gian chạy:** **`0,38 s`** (`cross_mismatches = 0` trên `60` lá đối chiếu trực tiếp với `cast_la_so()`, `phi_hoa()` và `_thuong_su_canh_bao()`).
> **Số liệu gốc:** [`so-lieu-dot-105-phi-hoa-thuong-su-518k.json`](so-lieu-dot-105-phi-hoa-thuong-su-518k.json) · **Kịch bản:** [`kiem_chung_dot_105_phi_hoa_thuong_su_518k.py`](../../scripts/tu_vi_lab/kiem_chung_dot_105_phi_hoa_thuong_su_518k.py).
> **Tinh thần đọc cổ tịch:** *Mục đích là đo tỷ lệ nền (`base rate`) để người đọc không ngộ nhận một hiện tượng xảy ra ở 70%–100% lá số là dấu hiệu hiếm hay điềm báo định mệnh.*

---

## 1. Bất biến `Tự Hóa` trên trọn `518.400` lá số × `5` phái Tứ Hóa

Trong hàm `engine/tu_vi/van_han.py:299` (`phi_hoa()`), một cung phát sinh `Tự Hóa` khi Thiên Can của chính cung đó (tính theo *Ngũ Hổ Độn*) hóa chính một ngôi sao nằm ngay trong cung ấy:

| Phái Tứ Hóa | Lá có `≥ 1` lượt `Tự Hóa` | Lá có `0` lượt `Tự Hóa` | Trung bình (lượt/lá) | Lớn nhất (lượt/lá) |
| :--- | :---: | :---: | :---: | :---: |
| `mac_dinh` | **`518.400` (`100,0%`)** | **`0`** | **`4,0111`** | **`9`** |
| `toan_thu_gian_the` | **`518.400` (`100,0%`)** | **`0`** | **`4,0089`** | **`8`** |
| `toan_thu_ban_dich` | **`518.400` (`100,0%`)** | **`0`** | **`4,0089`** | **`8`** |
| `trung_chau` | **`518.400` (`100,0%`)** | **`0`** | **`4,0078`** | **`8`** |
| `thien_luong` | **`518.400` (`100,0%`)** | **`0`** | **`4,0111`** | **`9`** |

- **Mọi lá số hợp lệ (`100,0000%`, không ngoại lệ trên cả `5` phái) đều có ít nhất `1` lượt `Tự Hóa`**, trung bình **`~4,01`** lượt `(cung, hóa)` trên `12` cung (tối đa `9` lượt, tương ứng tối đa `8` cung phân biệt ở `mac_dinh`/`thien_luong` và `7` ở `trung_chau`).
- **Tổng `Hóa Quyền = 518.400` lượt (trung bình đúng `1,0000` lượt/lá)** trên cả `5` phái (không phải mỗi lá đúng `1`: ở `mac_dinh` có `43,56%` lá mang `0` lượt `Tự Hóa Quyền`), vì cột `Quyền` giống hệt nhau ở cả `5` phái và các độ lệch tự triệt tiêu. Độ lệch nhẹ ở `Lộc` (`520.128`, chỉ gồm chính tinh), `Khoa` (`516.672–519.552`) và `Kỵ` (`521.280–522.432`) đến từ tương quan giữa `cuc_so(year_stem, menh_branch)` / phân bố không đều của `tu_vi_position` (`24.192..58.752` quanh `43.200`) với độ dịch Thiên Can cung theo can năm.

---

## 2. Xác suất nền `Trùng Phùng` (*Song Lộc*, *Lộc–Kỵ xung*, *Song Kỵ*) theo số tầng can

Trên `10 × 10 = 100` cặp `(Can 1, Can 2)` và `10 × 10 × 10 = 1.000` bộ ba `(Nguyên Cục, Đại Vận, Lưu Niên)`:

| Phái | `2` tầng: bất kỳ | `Song Lộc` | `Lộc–Kỵ xung` | `Song Kỵ` | `3` tầng: bất kỳ | `Song Lộc` | `Lộc–Kỵ xung` | `Song Kỵ` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `mac_dinh` | `74%` | `10%` | `16%` | `10%` | **`98,8%`** | `21,4%` | **`40,2%`** | `25,6%` |
| `toan_thu_gian_the` | `74%` | `10%` | `16%` | **`12%`** | **`98,8%`** | `21,4%` | `39,0%` | **`29,8%`** |
| `toan_thu_ban_dich` | `74%` | `10%` | `16%` | `10%` | **`98,8%`** | `21,4%` | **`40,2%`** | `25,6%` |
| `trung_chau` | `74%` | `10%` | `16%` | `10%` | **`99,4%`** | `21,4%` | **`40,2%`** | `25,6%` |
| `thien_luong` | `74%` | `10%` | `16%` | **`12%`** | **`98,8%`** | `21,4%` | `39,0%` | **`29,8%`** |

- **Hệ quả thực tiễn quan trọng:** Khi xếp `3` tầng thời gian (*Nguyên Cục + Đại Vận + Lưu Niên*), xác suất có **ít nhất `1` sao trùng phùng là `98,8%–99,4%`**, cứ khoảng **`2,5` năm có `1` năm `Lộc–Kỵ xung` (`39,0%–40,2%`)**, và cứ **`3,4–3,9` năm có `1` năm `Song Kỵ` (`25,6%–29,8%`)** — thuần túy là hệ quả tổ hợp (tương tự nghịch lý ngày sinh). Riêng hai phái `toan_thu_gian_the` và `thien_luong` nâng tỷ lệ `Song Kỵ` `3` tầng thêm **`+4,2` điểm %** (`25,6% → 29,8%`). *(Lưu ý: `24` bộ ba ở `mac_dinh`/`toan_thu_ban_dich`/`trung_chau` và `30` bộ ba ở `toan_thu_gian_the`/`thien_luong` có `[Lộc, Kỵ, Kỵ]` trên cùng sao được `van_han.py:322-331` xếp vào `Lộc–Kỵ xung`, không phải `Song Kỵ`.)*

---

## 3. Tỷ lệ kích hoạt `_thuong_su_canh_bao()` (*Thiên Thương / Thiên Sứ hội sát*)

Cảnh báo *"phá bại"* trong `van_han.py:153` kiểm tra `Thiên Thương` (`Nô Bộc`) và `Thiên Sứ` (`Tật Ách`) có đồng cung với ít nhất `1` trong `7` sao `_SAT_TINH_SET` (`Kình Dương, Đà La, Hỏa Tinh, Linh Tinh, Địa Không, Địa Kiếp, Bạch Hổ`) hay không:

| Phạm vi kích hoạt trên `518.400` lá | Số lá | Tỷ lệ |
| :--- | :---: | :---: |
| `Nô Bộc` (`Thiên Thương` hội sát) | **`242.760`** | **`46,8287%`** |
| `Tật Ách` (`Thiên Sứ` hội sát) | **`242.760`** | **`46,8287%`** |
| **Ít nhất `1` trong `2` cung "động"** | **`358.800`** | **`69,2130%`** |
| **Cả `2` cung cùng "động"** | **`126.720`** | **`24,4444%`** |

- Gần **`7/10` dân số (`69,2130%`)** mang ít nhất `1` cung `Thiên Thương` hoặc `Thiên Sứ` hội sát tinh ngay trên lá số gốc. Khi hiển thị vận hạn, cần trình bày tỷ lệ nền này và giữ đúng lời cổ thư (nhắc giữ gìn sức khỏe/tài chính), tránh gây lo âu quá mức.

---

## 4. Giới hạn phép kiểm

- Nghiên cứu này không sửa `engine/tu_vi/van_han.py`; lưu ý thêm hàm `_all_stars_at()` (`van_han.py:145`) hiện chưa quét vòng `bac_si_belt`, nhưng điều đó không ảnh hưởng `_thuong_su_canh_bao()` vì `7` sao của `_SAT_TINH_SET` đều nằm ở `sat_tinh` và `thai_tue_belt`.
- Xác suất `2`/`3` tầng giả định các tầng Thiên Can độc lập phân bố đều (`1/10`); thực tế `Đại Vận` dịch tuần tự qua `10` can theo chiều thuận/nghịch nên tần suất theo đời người sẽ đều hơn nữa theo chu kỳ `10` năm.

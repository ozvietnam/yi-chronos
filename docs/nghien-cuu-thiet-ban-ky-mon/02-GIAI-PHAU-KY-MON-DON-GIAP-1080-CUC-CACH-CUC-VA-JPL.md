# Giải Phẫu Thực Chứng Kỳ Môn Độn Giáp (`10.000` Thời Điểm, `JPL DE440s`, 2 Lỗi Nghiêm Trọng Trong Engine & Kiểm Mù `N = 100`)

> **Nguồn số liệu tái lập:** [so-lieu-ky-mon.json](file:///tmp/yi-wt-mui2-thiet-ban-ky-mon/docs/nghien-cuu-thiet-ban-ky-mon/so-lieu-ky-mon.json) (`SEED = 20270104`, `MC_PERMS = 20.000`, chạy `538,0` giây trên lịch `1900–2049`).  
> **Kỷ luật học thuật:** Tuân thủ `ADR-0002` và `Iron Rule #4/#6/#8/#9` (đọc đồng dạng, bác bỏ thẳng **BÁC BỎ** khi phép thử thất bại).

---

## 1. Thí Nghiệm `KM1` — Không Gian Cục, Xung Đột `拆補` vs `置閏` & Kiểm Chuẩn Thiên Văn `JPL DE440s`

| Chỉ số đo (`N = 10.000` thời điểm, `1900–2049`) | Kết quả thực nghiệm | Diễn giải |
| --- | --- | --- |
| Tổ hợp nhãn `(排局 gồm Nguyên, Can-Chi giờ)` quan sát | **`2.343`** nhãn phân biệt (`H = 11,0150` bit, `Gini = 0,2777`) | Nếu gộp bỏ `Nguyên` (`Thượng/Trung/Hạ`) sẽ về không gian lý thuyết `18 × 60 = 1.080` (`10,0768` bit); trong chuỗi `排局` thô thấy `48` cặp `(Âm/Dương, Cục 1–9, Nguyên)`. |
| Bất đồng giữa **`chabu` (Sách Bổ)** và **`zhirun` (Đặt Nhuận)** | **`3.935 / 10.000` (`39,35%`)** | Gần **2/5** số bàn Kỳ Môn cho Cục số khác nhau tùy chọn phái! Trong cửa sổ giao mùa (`Đông chí, Hạ chí, Đại tuyết, Mang chủng`): **`649 / 1.666` (`38,96%`)**. |
| Sai số tiết khí `core/tiet_khi.py` (`sxtwl`, `UTC+7`) vs **`JPL DE440s`** (`240` tiết khí, `1900–2049`) | Trung bình **`18,72` giây** (`0,312` phút); cực đại **`-57,11` giây** (Đông chí 2049) | **`100,00%`** (`240/240`) nằm trong biên **`1` phút** — độ chuẩn xác thiên văn xuất sắc (nhờ `ADR-0039` đã thống nhất `kinqimen` về `core/tiet_khi.py`). |
| Kiểm lỗi biên `hour == 23` ngày cuối tháng (`5` mốc) | **`0 / 5` lỗi** | `ephem.Date` xử lý qua tháng an toàn trên 5 mốc thử (`2024-01-31`, `2024-02-29`, `2024-04-30`, `2023-02-28`, `2024-12-31`). |

---

## 2. Thí Nghiệm `KM2` — Tỷ Lệ Nền Cách Cục & 2 Lỗi Nghiêm Trọng Trong `engine/ky_mon/`

### 2.1 Lỗi phóng đại **`5,93×`** `"Phi Điểu Trật Huyệt"` (`engine/ky_mon/cast.py:227`)
Trong `detect_cach_cuc`, điều kiện đang viết:
```python
if thien_can == "丙" and dia_can in {"戊", "己", "庚", "辛", "壬", "癸"}:
```
Thay vì chỉ khớp `dia_can == "戊"` (*Bính + Giáp Tý Mậu*), mã nguồn hiện tại biến cả **5 hung/trung cách khác** thành `"Phi Điểu Trật Huyệt (Đại cát)"`:

| Địa bàn đi cùng Thiên bàn `丙` | Số bàn bị bắt (`N = 10.000`) | Phân loại thật |
| --- | ---: | --- |
| **`戊` (Mậu)** | **`894`** (`8,94%`) | **Đúng** *Phi Điểu Trật Huyệt* (`Đại cát`) |
| `辛` (Tân) | `919` | **Gắn sai** (`Bính+Tân` hợp Thủy) |
| `己` (Kỷ) | `906` | **Gắn sai** (`Bính+Kỷ` Hỏa Bột) |
| `癸` (Quý) | `874` | **Gắn sai** (`Bính+Quý` *Hoa Cái Bội Sư* — hung!) |
| `壬` (Nhâm) | `856` | **Gắn sai** (`Bính+Nhâm` *Hỏa Nhập Thiên La* — hung!) |
| `庚` (Canh) | `855` | **Gắn sai** (`Bính+Canh` *Huỳnh Nhập Thái Bạch* — hung!) |
| **Tổng cộng hiện tại** | **`5.304` (`53,04%`)** | **Phóng đại `5,93×` (`+4.410` bàn gắn nhãn cát giả!)** |

Tỷ lệ nền các cách cục còn lại trên `10.000` bàn: `Giao Thái` **`18,44%`**, `Hình Cách` `9,23%`, `Thanh Long Đào Tẩu` `9,05%`, `Đằng Xà Yêu Dược` `8,68%`, `Bạch Hổ Xương Cuồng` `8,65%`, `Chu Tước Đầu Giang` `8,18%`.

### 2.2 Lỗi rò rỉ dữ liệu mẫu `1988` **`100,0%`** trong `engine/ky_mon/personal_reading.py`
Quét `interpret_personal_chart(state)` trên **`1.000` bàn sinh ngẫu nhiên khác nhau**, có tới **`10 / 26` mã nhận định phát nổ đúng `100,0%`** bất kể ngày giờ sinh:
- Nhóm rò rỉ nghiêm trọng (gán cứng dữ liệu lá mẫu `1988` cho mọi người dùng): `cross_ref_tu_vi` (`Thiên Đồng tại Tỵ, Vũ Khúc Kim`), `cross_ref_bat_tu` (`Dụng Mộc + Hỷ Thủy + Kỵ Kim`), `dai_van_cycle` (`age = 2026 - 1988`), `4_truc_resonance`, `cross_ref_kinh_dich`, `fingerprint_summary`.
- Nhóm nhãn nền luôn hiện: `tri_phu_cung`, `bai_cuc_birth`, `tam_dai_cat_tinh`, `than_ratio`.
- Nhóm biến thiên thật theo bàn: `truc_dong_hop_luc` (`12,3%`), `tu_thien_anh` (`11,7%`), `sinh_thien_bong` (`11,7%`), `nhat_ky_thuong_mon` (`10,5%`), `trung_cung_quy_doi` (`10,4%`), `hinh_cach` (`8,3%`), `dinh_huu_tam` (`2,0%`).

---

## 3. Thí Nghiệm `KM3` — Kiểm Định Bác Bỏ Mù `N = 100` Danh Nhân (`death_year <= 2015`)

Kiểm định hoán vị dấu `Monte Carlo = 20.000` lượt, hiệu chỉnh **`Bonferroni α = 0,0125`** (`0,05 / 4`), so sánh bàn Kỳ Môn năm đỉnh cao (`peak_year`) vs năm biến cố/qua đời (`adverse_year`):

| Chỉ số bàn Kỳ Môn | `mean_diff` (`peak - adverse`) | `SD` | `Cohen's d` | `p` (2 phía) | Kết luận |
| --- | ---: | ---: | ---: | ---: | --- |
| `composite_score` (điểm tổng hợp đã sạch lỗi Phi Điểu) | `-0,2500` | `2,4634` | `-0,1015` | **`0,335183`** | **BÁC BỎ** |
| `tri_phu_mon_score` (điểm Môn tại cung Trị Phù) | `-0,1900` | `1,6311` | `-0,1165` | **`0,272886`** | **BÁC BỎ** |
| `ky_at_cat_mon` (số Tam Kỳ rơi 3 Cát Môn) | `+0,0900` | `0,9222` | `+0,0976` | **`0,380331`** | **BÁC BỎ** |
| `cach_cuc_clean_score` (điểm Cách cục sạch) | `-0,0400` | `0,4000` | `-0,1000` | **`0,619019`** | **BÁC BỎ** |

**`0 / 4` chỉ số vượt ngưỡng `Bonferroni`** (thậm chí `3/4` chỉ số lệch nhẹ ngược chiều âm!).

---

## 4. Bảng Phân Loại 3 Cột Cho CEO Anh Thắng

| 1. Đã chứng minh chắc chắn | 2. Giả thuyết mở (kèm điều kiện bác bỏ `H0`) | 3. Mê lầm / Lỗi kỹ thuật / Cần sửa gấp |
| --- | --- | --- |
| - `core/tiet_khi.py` (`sxtwl`, `UTC+7`) chuẩn xác tới **`18,72` giây** trung bình (max `-57,11` giây) so với `JPL DE440s` trên 150 năm.<br>- `chabu` và `zhirun` bất đồng **`39,35%`** số bàn — bắt buộc hiển thị rõ phái đang dùng trên UI.<br>- `hour == 23` cuối tháng không gây lỗi sập trên 5 mốc kiểm. | - Kiểm chứng độc lập bản `pan_minute()` (*Khắc Gia Kỳ Môn*) và `gpan()` (*Kim Hàm Ngọc Kính*) trên tập sự kiện có giờ chính xác (`H0`: `p >= 0,0125`).<br>- Kiểm tra sau khi tách bỏ lỗi `Phi Điểu` và `10` insight cố định, trải nghiệm người dùng đọc đồng dạng có giảm ảo giác `Barnum` hay không. | - **LỖI P0:** `engine/ky_mon/cast.py:227` phóng đại `"Phi Điểu Trật Huyệt"` **`5,93×`** (`53,04%` vs `8,94%` thật) → cần sửa thành `dia_can == "戊"`.<br>- **LỖI P0:** `engine/ky_mon/personal_reading.py` rò rỉ **`10/26` insight cứng** (`100%` bất kể ngày sinh, dính dữ liệu lá mẫu `1988`) → cần khoá theo điều kiện thật / tách hồ sơ mẫu.<br>- **BÁC BỎ** khả năng dự báo năm đỉnh cao vs năm biến cố trên `N = 100` danh nhân (`0/4` chỉ số đạt `Bonferroni`, `p = 0,27–0,62`). |

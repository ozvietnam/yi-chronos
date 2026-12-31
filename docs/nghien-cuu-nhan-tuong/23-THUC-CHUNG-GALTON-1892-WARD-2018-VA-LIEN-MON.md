# 23 · Kiểm chứng thực chứng Galton (1892), Ward (2018) & liên môn (`t_0 ↔ t_now`)

> **Mục tiêu:** Đóng gói phép đo lặp lại bằng Python (`scripts/nhan_tuong_lab/kiem_chung_thuc_chung_galton_ward.py`) và khóa hồi quy (`tests/test_nhan_tuong_empirical_galton_ward.py`) nhằm chứng minh minh bạch ba trụ cột khoa học của **Viện Nhân Tướng Thực Chứng** (đợt 83).

## 1. Thống kê nhị thức trên số liệu Galton (1892, `N = 5.000` ngón)

| Họ vân tay | Tỷ lệ gốc (`N = 5.000`) | Ước lượng mẫu | Khoảng tin cậy Wilson `95%` |
|---|---:|---:|---:|
| Núi (`arch`) | `6,5%` | `325` | **`[5,85% ; 7,22%]`** |
| Móc (`loop`) | `67,5%` | `3.375` | **`[66,19% ; 68,78%]`** |
| Xoáy (`whorl`) | `26,0%` | `1.300` | **`[24,80% ; 27,23%]`** |

Dưới giả định đơn giản 10 ngón tay độc lập đồng phân bố (`p_whorl = 0,26`): trung bình **`2,60` hoa tay / người**, độ lệch chuẩn **`1,39`**.

| Số hoa tay (`k`) | `0` | `1` | `2` | `3` | `4` | `5` | `6` | `7` | `8` | `9–10` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Xác suất (`%`) | `4,92` | `17,30` | `27,35` | `25,63` | `15,76` | `6,64` | `1,95` | `0,39` | `0,05` | `< 0,01` |

> **Giới hạn thống kê:** Giả định độc lập đồng phân bố (`i.i.d.`) chỉ minh họa **biên dưới** của độ phân tán; trên thực tế các ngón tay của cùng một người còn có tương quan di truyền (tỷ lệ gặp `9–10` hoa tay thật cao hơn mô hình độc lập). Vì biên độ biến thiên tự nhiên lớn, số hoa tay không thể dùng để suy diễn tính cách hay năng lực (khớp kết luận gốc của Galton 1892).

## 2. Đường cong méo phối cảnh Ward và cộng sự (2018)

Hiệu chuẩn **1 điểm** trên mô hình quang học lỗ kim (`delta = 81,22 mm`, chuẩn chân dung `150 cm` → khớp `+29,70%` ở `30 cm`; **không** thay thế phép đo quang trắc đa điểm lâm sàng):

| Cự ly (`cm`) | `30` | `40` | `50` | `75` | `100` | `125` | `150` | `200` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Lệch rộng mũi (`%`) | **`+29,70`** | `+18,68` | `+12,93` | `+6,07` | `+2,95` | `+1,16` | **`0,00`** | `-1,41` |
| Cổng khóa `<= 50 cm` | Khóa | Khóa | Khóa | Mở | Mở | Mở | Mở | Mở |

## 3. Kiểm toán liên môn trên 4 hồ sơ giả lập không định danh

Chạy trực tiếp qua `engine.nhan_tuong.service.phan_tich_nhan_tuong`:

| Mẫu giả lập | Đối chiếu `t_0` | Số cầu nối | Khóa selfie | Lưu trữ | Vector sinh trắc | Thứ bậc | Rò từ cấm |
|---|---|---:|---|---|---|---|---|
| `moc_tuvi_steady` | Có (cả hai môn) | `2` | Không | `False` | `False` | `Hình < Khí < Thần < Tâm` | `0` |
| `hoa_tired_selfie` | Có (Bát Tự) | `3` | **Có** | `False` | `False` | `Hình < Khí < Thần < Tâm` | `0` |
| `thuy_calm_balanced` | Có (Tử Vi) | `1` | Không | `False` | `False` | `Hình < Khí < Thần < Tâm` | `0` |
| `kim_no_t0` | Không | `0` | Không | `False` | `False` | `Hình < Khí < Thần < Tâm` | `0` |

## 4. Lệnh tái lập

```bash
.venv/bin/python3 scripts/nhan_tuong_lab/kiem_chung_thuc_chung_galton_ward.py
.venv/bin/python3 -m pytest tests/test_nhan_tuong_empirical_galton_ward.py -q
```

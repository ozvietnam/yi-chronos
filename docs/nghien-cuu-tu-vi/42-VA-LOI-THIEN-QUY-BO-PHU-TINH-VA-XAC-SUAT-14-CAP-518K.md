# 42. Vá Lỗi `thien_quy` Bị Rơi Trong `bo_phu_tinh.py` & Xác Suất `14` Cặp Phụ Tinh Trên `518.400` Lá

Chuyên khảo này ghi nhận **lỗi thật thứ ba** phát hiện bằng phép vét cạn (`exhaustive sweep`) **`518.400` lá số hợp lệ** (sau `#60260` ở PR `#425` và `#20489` ở PR `#432`), đồng thời đo chính xác tỷ lệ nền (`base rate`) của **`14` cặp phụ tinh (`BO_PHU_TINH`)** quanh cung `Mệnh`.

Mọi số liệu trích trực tiếp từ [`so-lieu-dot-81-bo-phu-tinh-518k.json`](so-lieu-dot-81-bo-phu-tinh-518k.json), tái lập `100%` bằng `scripts/tu_vi_lab/kiem_chung_dot_81_bo_phu_tinh_518k.py` (**`0,33 s`**, đối chứng chéo **`0 / 4.200` sai lệch** trên `300` lá ngẫu nhiên cố định hạt giống `20261231` thẳng với `build_all_stars()` và `luan_bo_phu_tinh()` thật).

> Lưu ý cách đọc: tỷ lệ nền đủ cặp là **tính chất hình học tổ hợp** khi xét **`6 / 12` cung** quanh `Mệnh` (`1` đồng cung, `2` giáp, `1` xung chiếu, `2` hội chiếu — tập độ lệch `{0, 1, 4, 6, 8, 11}`). Không dùng để phán định số phận cứng; vẫn tôn trọng di sản cổ nhân.

---

## 1. Lỗi thật đã vá (`engine/tu_vi/bo_phu_tinh.py:build_all_stars`)

- **Nguyên nhân gốc:** trong `la_so_input_builder.py` (và `api/tu_vi_3layer.py`), sao **`Thiên Quý` (`thien_quy`)** chỉ được đặt vào từ điển `la_so_input["sao_nho"]` (`SAO_NHO_THEM`), không có mặt trong `phu_tinh_per_palace` hay `vong_sao_per_palace`.
- Hàm `build_all_stars()` trước đây chỉ gộp `chinh_tinh_per_palace`, `phu_tinh_per_palace` và `vong_sao_per_palace`, nên **`thien_quy` biến mất trên `518.400 / 518.400` (`100%`) lá số**, khiến cặp **`Ân Quang – Thiên Quý` (`an_quy`)** luôn trả `du_cap = False` (`0 / 518.400`) ở `output_filler_v2.py`.
- **Bản vá tối thiểu:** gộp thêm `la_so_input["sao_nho"]` (chỉ nhận giá trị nguyên, đặt vào `CHI_RING[idx % 12]`, khử trùng từng cung).
- **Kiểm chứng trước ↔ sau trên `518.400` lá:**
  - `an_quy` đủ cặp (`du_cap`): **`0 → 144.000` (`27,7778%`)**.
  - `an_quy` đồng cung cả hai tại `Mệnh`: **`0 → 7.200` (`1,3889%`)**.
  - `13` cặp còn lại: **`0` sai lệch**.

---

## 2. Xác suất nền của `14` cặp phụ tinh tại cung `Mệnh` (`518.400` lá)

| Cặp phụ tinh (`slug`) | Tên cặp | `du_cap` trước vá | `du_cap` sau vá | Tỉ lệ (`%`) | Đồng cung cả `2` tại `Mệnh` |
| --- | --- | ---: | ---: | ---: | ---: |
| `ta_huu` | Tả Phụ – Hữu Bật | `144.000` | `144.000` | `27,7778%` | `7.200` (`1,3889%`) |
| `xuong_khuc` | Văn Xương – Văn Khúc | `144.000` | `144.000` | `27,7778%` | `7.200` (`1,3889%`) |
| `khong_kiep` | Địa Không – Địa Kiếp | `144.000` | `144.000` | `27,7778%` | `7.200` (`1,3889%`) |
| `long_phuong` | Long Trì – Phượng Các | `144.000` | `144.000` | `27,7778%` | `7.200` (`1,3889%`) |
| `khoc_hu` | Thiên Khốc – Thiên Hư | `144.000` | `144.000` | `27,7778%` | `7.200` (`1,3889%`) |
| **`an_quy`** | **Ân Quang – Thiên Quý** | **`0`** | **`144.000`** | **`27,7778%`** | **`7.200` (`1,3889%`)** |
| `thai_toa` | Tam Thai – Bát Tọa | `144.000` | `144.000` | `27,7778%` | `7.200` (`1,3889%`) |
| `kinh_da` | Kình Dương – Đà La | `129.600` | `129.600` | `25,0000%` | `0` (`0,0000%`) |
| `hoa_linh` | Hỏa Tinh – Linh Tinh | `129.600` | `129.600` | `25,0000%` | `0` (`0,0000%`) |
| `thai_cao` | Thai Phụ – Phong Cáo | `129.600` | `129.600` | `25,0000%` | `0` (`0,0000%`) |
| `co_qua` | Cô Thần – Quả Tú | `129.600` | `129.600` | `25,0000%` | `0` (`0,0000%`) |
| `loc_ma` | Lộc Tồn – Thiên Mã | `125.280` | `125.280` | `24,1667%` | `4.320` (`0,8333%`) |
| `khoi_viet` | Thiên Khôi – Thiên Việt | `116.640` | `116.640` | `22,5000%` | `0` (`0,0000%`) |
| `hong_hy` | Hồng Loan – Thiên Hỉ | `86.400` | `86.400` | `16,6667%` | `0` (`0,0000%`) |

### Đối xứng đại số nổi bật
- **`7` cặp phản xạ gương** đều chạm đúng **`144.000 / 518.400` (`5/18 = 27,7778%`)** đủ cặp và **`7.200` (`1/72 = 1,3889%`)** đồng cung cả hai tại `Mệnh`.
- **`3` cặp cách cung cố định** (`kinh_da`: `2`, `thai_cao`: `4`, `co_qua`: `4`) đều chạm đúng **`129.600 / 518.400` (`1/4 = 25,0000%`)** và không bao giờ đồng cung.
- **`hoa_linh`** cũng đạt **`129.600 / 518.400` (`1/4 = 25,0000%`)**, `0` đồng cung, nhưng do **trung bình `4` tam hợp chi năm** (`(hoa − linh) mod 12 ∈ {4, 5, 10, 11}`, lần lượt cho tỉ lệ `3/12, 4/12, 3/12, 2/12`, trung bình `3/12`), không phải khoảng cách cố định.
- **`hong_hy`** luôn xung chiếu (`180°`) nên đạt đúng **`86.400` (`1/6 = 16,6667%`)**.

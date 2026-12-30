# 38. Xác Suất Thật Trên `518.400` Lá Cho `20` Cách Cục Đặt Tên & `6` Cách Cục *Chiếu Đởm Kinh*

Chuyên khảo này đo vét cạn (`exhaustive sweep`) đủ **`518.400` lá số hợp lệ** (`60` can chi năm × `12` tháng × `30` ngày × `12` giờ × `2` giới) cho:
- **`20` cách cục đặt tên trực tiếp** trong `data/tu_vi/cach_cuc_named.json` (ngoài `17` cách `THEO_SACH` đã đếm theo *Toàn Thư* ở PR `#347` và `3` mục tra cứu `null`: `loc_trung_diep`, `nguong_dien_trieu_dau`, `tu_ma`), đối chiếu trên `3` bảng Tứ Hóa (`mac_dinh`, `trung_chau`, `toan_thu_gian_the`).
- **`6` cách cục *Chiếu Đởm Kinh*** trong `data/tu_vi/chieu_dom_kinh_cach_cuc.json` (gọi trực tiếp `cast_chieu_dom_kinh` + `evaluate_cdk_cach_cuc` qua đủ `17.280` bộ `(can chi × tháng × giờ × giới)` × `30` ngày).

Mọi số liệu trích trực tiếp từ [`so-lieu-dot-74-named-cdk-518k.json`](so-lieu-dot-74-named-cdk-518k.json), tái lập `100%` bằng `scripts/tu_vi_lab/kiem_chung_dot_74_named_cdk_518k.py` (**`28,69 s`**, đối chứng chéo **`0 / 6.000` sai lệch** trên `300` lá ngẫu nhiên cố định hạt giống `20261231` với `_eval_condition()` thật).

> Lưu ý cách đọc: phần tỉ lệ hiếm–phổ biến là **sự thật tổ hợp tất định** giúp tránh hiểu nhầm rằng mọi cách cục có tên đều *"ngàn năm có một"*. Ý nghĩa truyền thống vẫn tôn trọng di sản tác giả cổ nhân và chỉ dùng làm tham chiếu xác suất, không phán định số phận cứng.

---

## 1. Bảng xác suất thật của `20` cách cục đặt tên (`cach_cuc_named.json`)

**`0 / 20` cách cục chết** ở bảng `mac_dinh`. Có **`2 / 20`** cách cục thay đổi theo bảng Tứ Hóa (`tam_hoa_lien_chau`, `hinh_ky_giap_an`).

| Cách cục (`slug`) | Tên | `mac_dinh` | `%` (`518.400`) | `trung_chau` | `toan_thu_gian_the` |
| --- | --- | ---: | ---: | ---: | ---: |
| `toai_quan_luong_pha` | Toái quân lưỡng phá | **`288`** | **`0,0556%`** | `288` | `288` |
| `ho_cu_ho_vi` | Hổ cứ hổ vị | `6.600` | `1,2731%` | `6.600` | `6.600` |
| `thien_khuyet` | Thiên khuyết | `6.912` | `1,3333%` | `6.912` | `6.912` |
| `phu_thi_ma` | Phù thi mã | `7.200` | `1,3889%` | `7.200` | `7.200` |
| `thu_hung_ma` | Thư hùng mã | `10.296` | `1,9861%` | `10.296` | `10.296` |
| `tai_da_co_quan` | Tại dã cô quân | `11.976` | `2,3102%` | `11.976` | `11.976` |
| `mo_trung_thai_toa` | Mộ trung thai tọa | `13.200` | `2,5463%` | `13.200` | `13.200` |
| `chien_ma` | Chiến mã | `13.500` | `2,6042%` | `13.500` | `13.500` |
| `tam_hoa_lien_chau` | **Tam hóa liên châu** | `13.656` | `2,6343%` | **`12.204`** | **`31.428` (`2,58×`)** |
| `kho_lo` | Khố lộ | `17.934` | `3,4595%` | `17.934` | `17.934` |
| `hinh_ky_giap_an` | **Hình kỵ giáp ấn** | `18.024` | `3,4769%` | `18.024` | **`14.520`** |
| `kho_trong` | Khố trống | `18.582` | `3,5845%` | `18.582` | `18.582` |
| `chiet_tuc_ma` | Chiết túc mã | `23.760` | `4,5833%` | `23.760` | `23.760` |
| `vcd_dac_khong` | Vô chính diệu đắc Không | `26.544` | `5,1204%` | `26.544` | `26.544` |
| `am_duong_chieu_hu_vo` | Âm dương chiếu hư vô | `31.104` | `6,0000%` | `31.104` | `31.104` |
| `ma_cung_do` | Mã cùng đồ | `33.660` | `6,4931%` | `33.660` | `33.660` |
| `tuan_ma` | Tuần mã | `52.800` | `10,1852%` | `52.800` | `52.800` |
| `hoa_khong_kim_khong` | Hỏa không / Kim không | `57.600` | `11,1111%` | `57.600` | `57.600` |
| `tu_linh` | Tứ linh | `86.400` | `16,6667%` | `86.400` | `86.400` |
| `tai_am_giap_an` | **Tài ấm giáp ấn** | **`109.152`** | **`21,0556%`** | `109.152` | `109.152` |

### Điểm đáng chú ý
1. **Cách phổ biến nhất không hề hiếm:** hơn **`1` trên `5` lá (`21,0556%`)** trúng *Tài ấm giáp ấn* (`109.152`), đúng **`1/6` (`16,6667%`)** trúng *Tứ linh* (`86.400`), và đúng **`1/9` (`11,1111%`)** trúng *Hỏa không / Kim không* (`57.600`).
2. **Cách hiếm nhất trong `20` cách trực tiếp:** *Toái quân lưỡng phá* chỉ **`288 / 518.400` (`0,0556%` — `1` trên `1.800` lá)**.
3. **Lệch trường phái cực mạnh ở `tam_hoa_lien_chau`:** dưới `toan_thu_gian_the`, tỉ lệ vọt lên **`31.428` (`6,06%`)**, gấp **`2,58×`** so với `trung_chau` (**`12.204`**) và gấp `2,30×` so với `mac_dinh` (**`13.656`**).

---

## 2. Bảng xác suất thật của `6` cách cục *Chiếu Đởm Kinh* (`chieu_dom_kinh_cach_cuc.json`)

| Mã (`id`) | Số lá (`518.400`) | Tỉ lệ (`%`) | Nhận xét cơ học |
| --- | ---: | ---: | --- |
| `tu_dau_la_vong` | **`172.800`** | **`33,3333%`** | Đúng `4/12` cung `Thìn/Tỵ/Tuất/Hợi` (`1` trên `3` lá) |
| `than_nich_giang_ho` | `61.800` | `11,9213%` | `Mệnh/Thân` tại `Hợi/Tý` + có sao chưa đắc `hy_cung` |
| `than_nhap_ban_dan` | `43.200` | `8,3333%` | Đúng `1/12` (`Thân` mặc định rơi về `Mệnh` ở `Tỵ`) |
| `ma_chuc_vi_menh` | `43.200` | `8,3333%` | Đúng `1/12` (`Nhận` đồng cung `Mệnh`) |
| `xa_nhap_long_cung` | `3.600` | `0,6944%` | Đúng `1/144` (`Mệnh` `Mão` + giờ `Mão`) |
| `menh_toa_phu_mon` | **`600`** | **`0,1157%`** | Hiếm nhất (`1` trên `864` lá) |

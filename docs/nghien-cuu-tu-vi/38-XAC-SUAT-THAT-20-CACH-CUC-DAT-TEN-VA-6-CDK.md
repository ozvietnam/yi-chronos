# 38. Xác Suất Thật Trên `518.400` Lá Cho `20` Cách Cục Đặt Tên & `6` Cách Cục *Chiếu Đởm Kinh*

Chuyên khảo này đo vét cạn (`exhaustive sweep`) đủ **`518.400` lá số hợp lệ** (`60` can chi năm × `12` tháng × `30` ngày × `12` giờ × `2` giới) cho:
- **`20` cách cục đặt tên ngoài `THEO_SACH`** (trong `40` mục của `data/tu_vi/cach_cuc_named.json`; `17` cách `THEO_SACH` đã đếm theo *Toàn Thư* ở PR `#347` và `3` mục tra cứu `null`: `loc_trung_diep`, `nguong_dien_trieu_dau`, `tu_ma`), đối chiếu trên đủ **`5` bảng Tứ Hóa** của `tu_hoa_phai.PHAI` (`mac_dinh`, `toan_thu_gian_the`, `toan_thu_ban_dich`, `trung_chau`, `thien_luong`).
  - Trong `20` cách này, **`18`** cách chạy `match_rule` trong JSON và **`2`** cách (`tai_am_giap_an`, `hinh_ky_giap_an`) được bộ máy thật **chuyển hướng sang `THEO_KHOP_LA` (`khop_la.giap_an()`)**, không đọc `match_rule` (`giap_2_ben`) trong JSON.
- **`6` cách cục *Chiếu Đởm Kinh*** trong `data/tu_vi/chieu_dom_kinh_cach_cuc.json` (gọi trực tiếp `cast_chieu_dom_kinh` + `evaluate_cdk_cach_cuc` qua đủ `17.280` bộ `(can chi × tháng × giờ × giới)` × `30` ngày).

Mọi số liệu trích trực tiếp từ [`so-lieu-dot-74-named-cdk-518k.json`](so-lieu-dot-74-named-cdk-518k.json), tái lập `100%` bằng `scripts/tu_vi_lab/kiem_chung_dot_74_named_cdk_518k.py` (**`49,13 s`**, đối chứng chéo **`0 / 6.000` sai lệch** trên `300` lá ngẫu nhiên cố định hạt giống `20261231` thẳng với `match_named_cach_cucs(inp, sach=[])` thật).

> Lưu ý cách đọc: phần tỉ lệ hiếm–phổ biến là **sự thật tổ hợp tất định** giúp tránh hiểu nhầm rằng mọi cách cục có tên đều *"ngàn năm có một"*. Ý nghĩa truyền thống vẫn tôn trọng di sản tác giả cổ nhân và chỉ dùng làm tham chiếu xác suất, không phán định số phận cứng.

---

## 1. Bảng xác suất chạy thật của `20` cách cục đặt tên (`5` bảng Tứ Hóa)

**`0 / 20` cách cục chết** ở bảng `mac_dinh`. Có **`2 / 20`** cách cục biến thiên theo bảng Tứ Hóa (`tam_hoa_lien_chau`, `hinh_ky_giap_an`).

Viết tắt cột phái: `MD` = `mac_dinh`, `TTG` = `toan_thu_gian_the`, `TTB` = `toan_thu_ban_dich`, `TC` = `trung_chau`, `TL` = `thien_luong`.

| Cách cục (`slug`) | Nguồn chạy | `MD` | `%` (`518.400`) | `TTG` | `TTB` | `TC` | `TL` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `toai_quan_luong_pha` | `match_rule` | **`288`** | **`0,0556%`** | `288` | `288` | `288` | `288` |
| `ho_cu_ho_vi` | `match_rule` | `6.600` | `1,2731%` | `6.600` | `6.600` | `6.600` | `6.600` |
| `thien_khuyet` | `match_rule` | `6.912` | `1,3333%` | `6.912` | `6.912` | `6.912` | `6.912` |
| `phu_thi_ma` | `match_rule` | `7.200` | `1,3889%` | `7.200` | `7.200` | `7.200` | `7.200` |
| `thu_hung_ma` | `match_rule` | `10.296` | `1,9861%` | `10.296` | `10.296` | `10.296` | `10.296` |
| `tai_da_co_quan` | `match_rule` | `11.976` | `2,3102%` | `11.976` | `11.976` | `11.976` | `11.976` |
| `mo_trung_thai_toa` | `match_rule` | `13.200` | `2,5463%` | `13.200` | `13.200` | `13.200` | `13.200` |
| `chien_ma` | `match_rule` | `13.500` | `2,6042%` | `13.500` | `13.500` | `13.500` | `13.500` |
| `tam_hoa_lien_chau` | `match_rule` | `13.656` | `2,6343%` | **`31.428`** | `12.300` | **`12.204`** | **`32.784`** |
| `kho_lo` | `match_rule` | `17.934` | `3,4595%` | `17.934` | `17.934` | `17.934` | `17.934` |
| `kho_trong` | `match_rule` | `18.582` | `3,5845%` | `18.582` | `18.582` | `18.582` | `18.582` |
| `chiet_tuc_ma` | `match_rule` | `23.760` | `4,5833%` | `23.760` | `23.760` | `23.760` | `23.760` |
| `vcd_dac_khong` | `match_rule` | `26.544` | `5,1204%` | `26.544` | `26.544` | `26.544` | `26.544` |
| `am_duong_chieu_hu_vo` | `match_rule` | `31.104` | `6,0000%` | `31.104` | `31.104` | `31.104` | `31.104` |
| `ma_cung_do` | `match_rule` | `33.660` | `6,4931%` | `33.660` | `33.660` | `33.660` | `33.660` |
| `tuan_ma` | `match_rule` | `52.800` | `10,1852%` | `52.800` | `52.800` | `52.800` | `52.800` |
| `hoa_khong_kim_khong` | `match_rule` | `57.600` | `11,1111%` | `57.600` | `57.600` | `57.600` | `57.600` |
| `tu_linh` | `match_rule` | `86.400` | `16,6667%` | `86.400` | `86.400` | `86.400` | `86.400` |
| `tai_am_giap_an` | **`THEO_KHOP_LA`** | **`154.368`** | **`29,7778%`** | `154.368` | `154.368` | `154.368` | `154.368` |
| `hinh_ky_giap_an` | **`THEO_KHOP_LA`** | **`157.596`** | **`30,4005%`** | **`143.796`** | `157.596` | `157.596` | **`143.796`** |

### Điểm đáng chú ý
1. **Hai cách phổ biến nhất chiếm gần `1/3` toàn bộ lá số:** trên bộ máy chạy thật, **`hinh_ky_giap_an` đứng #1 (`157.596`, `30,4005%` ở `MD`/`TTB`/`TC`; `143.796`, `27,7384%` ở `TTG`/`TL`)**, và **`tai_am_giap_an` đứng #2 (`154.368`, `29,7778%` ở cả `5` phái)**.
   - Lý do `tai_am_giap_an` bất biến qua cả `5` bảng Tứ Hóa: hàm `khop_la.giap_an()` chỉ xét **Hóa Lộc** giáp `Thiên Tướng`, mà **Hóa Lộc giống hệt nhau `100%` trên cả `5` bảng** (`hoa_loc_identical_all_5_schools: true`).
2. **Cách hiếm nhất trong `20` cách:** *Toái quân lưỡng phá* chỉ **`288 / 518.400` (`0,0556%` — `1` trên `1.800` lá)**; kế đến là *Tứ linh* chiếm đúng `1/6` (`86.400`, `16,6667%`) và *Hỏa không / Kim không* chiếm đúng `1/9` (`57.600`, `11,1111%`).
3. **Lệch trường phái cực mạnh ở `tam_hoa_lien_chau`:** dưới `thien_luong`, tỉ lệ vọt lên **`32.784` (`6,32%`)**, gấp **`2,69×`** so với `trung_chau` (**`12.204`, `2,35%`**) và **`2,40×`** so với `mac_dinh` (**`13.656`**). Dưới `toan_thu_gian_the`, đạt **`31.428` (`6,06%`)**, gấp **`2,58×`** so với `trung_chau`; `toan_thu_ban_dich` đạt **`12.300` (`2,37%`)**.

---

## 2. Chênh lệch cực lớn giữa bộ máy thật (`THEO_KHOP_LA`) và `match_rule` (`giap_2_ben`) bị bỏ qua

Vì `match_named_cach_cucs()` chuyển hướng `tai_am_giap_an` và `hinh_ky_giap_an` sang `khop_la.giap_an()`, quy tắc `giap_2_ben` nằm trong `cach_cuc_named.json` **không hề chạy**, nhưng số lượng khác xa thực tế:

| Cách cục | Phái | Chạy thật (`THEO_KHOP_LA`) | `match_rule` bị bỏ qua | Trùng cả hai | Chỉ thật | Chỉ JSON | Tổng lệch `(tỉ lệ thật/JSON)` |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `tai_am_giap_an` | Cả `5` phái | **`154.368`** | `109.152` | `80.928` | `73.440` | `28.224` | **`101.664`** |
| `hinh_ky_giap_an` | `MD` / `TTB` / `TC` | **`157.596`** | `18.024` | `18.024` | `139.572` | **`0`** | **`139.572` (`8,74×`)** |
| `hinh_ky_giap_an` | `TTG` / `TL` | **`143.796`** | `14.520` | `14.520` | `129.276` | **`0`** | **`129.276` (`9,90×`)** |

Ở `hinh_ky_giap_an`, tập JSON bị bỏ qua nằm **lọt thỏm `100%`** trong tập chạy thật (`Chỉ JSON = 0`), vì `khop_la.giap_an()` còn nhận thêm cặp kẹp `Kình–Đà` và `Hỏa–Linh` quanh `Thiên Tướng`.

---

## 3. Bảng xác suất thật của `6` cách cục *Chiếu Đởm Kinh* (`chieu_dom_kinh_cach_cuc.json`)

| Mã (`id`) | Số lá (`518.400`) | Tỉ lệ (`%`) | Nhận xét cơ học |
| --- | ---: | ---: | --- |
| `tu_dau_la_vong` | **`172.800`** | **`33,3333%`** | Đúng `4/12` cung `Thìn/Tỵ/Tuất/Hợi` (`1` trên `3` lá) |
| `than_nich_giang_ho` | `61.800` | `11,9213%` | `Mệnh/Thân` tại `Hợi/Tý` + có sao chưa đắc `hy_cung` |
| `than_nhap_ban_dan` | `43.200` | `8,3333%` | Đúng `1/12` (`Thân` mặc định rơi về `Mệnh` ở `Tỵ`) |
| `ma_chuc_vi_menh` | `43.200` | `8,3333%` | Đúng `1/12` (`Nhận` đồng cung `Mệnh`) |
| `xa_nhap_long_cung` | `3.600` | `0,6944%` | Đúng `1/144` (`Mệnh` `Mão` + giờ `Mão`) |
| `menh_toa_phu_mon` | **`600`** | **`0,1157%`** | Hiếm nhất (`1` trên `864` lá): tháng `7`, giờ `Dậu`, năm `Dậu` (qua `Hư`) hoặc `Sửu` (qua `Không`) |

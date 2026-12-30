# 33. Quét Vét Cạn `518.400` Lá Số Cho `60` Luật `the` & `100` Luật `nam` (`toan_thu_q3_sau.json`)

Nghiên cứu **Đợt 63** của **Viện Tử Vi Thực Chứng & Tự Điển (`yi-tu-vi`)** quét vét cạn toàn bộ **`518.400`** lá số hợp lệ (`60` Can-Chi × `12` tháng × `30` ngày × `12` giờ × `2` giới) cho toàn bộ `60` luật `the` (`50001–50060`) và kiểm toàn vẹn `100` luật `nam` (`51001–51100`) trong `data/tu_vi/toan_thu_q3_sau.json` (tái lập trong `2,99 s`, kiểm chứng chéo **`200 / 200`** lá khớp tuyệt đối `La.dung()` với `sach_sang="toan_thu"`). Mọi số liệu gốc lưu tại `docs/nghien-cuu-tu-vi/so-lieu-dot-63-toan-thu-q3-sau-518k.json`, tái lập bằng `scripts/tu_vi_lab/kiem_chung_dot_63_toan_thu_q3_sau_518k.py` (không dùng mô hình ngôn ngữ, không phán định số phận).

---

## 1. Tổng quan toàn vẹn `toan_thu_q3_sau.json`

| Phần | Số luật | Luật chết (`0 / 518.400`) | Lệch thứ tự trang | Toàn vẹn cơ bản |
| --- | ---: | ---: | --- | --- |
| **`the`** (`50001–50060`) | **`60`** | **`0`** *(cả `mac_dinh` & `trung_chau`)* | **`2` bước lùi:** `50050` (`p181`) → `50051` (`p180`) → `50052` (`p170`) | `9` mục gắn nhãn riêng `nang = "loi_che"`; `3` mục `khi = ""` |
| **`nam`** (`51001–51100`) | **`100`** | *(kiểm nhánh lưu niên ở Đợt 3)* | **`0`** (`p157–p163`) | `0` `chi` sai; `0` `sao` rỗng; `0` `loi` rỗng |

---

## 2. Phân bố cực trị trên `518.400` lá (`mac_dinh` vs `trung_chau`)

### `5` luật hiếm nhất (`mac_dinh`)

| Mã | Trang | Cung | Sao | Điều kiện (`khi`) | Số lá (`mac_dinh`) | Số lá (`trung_chau`) | Tỉ lệ |
| ---: | ---: | --- | --- | --- | ---: | ---: | ---: |
| `50010` | `166` | `menh` | `thien_tuong` | `gioi:F chi:ty can:quy` | **`144`** | **`144`** | `0,0278%` |
| `50012` | `166` | `menh` | `thien_tuong` | `gioi:F chi:than can:giap,canh,quy` | `288` | `288` | `0,0556%` |
| `50011` | `166` | `menh` | `thien_tuong` | `gioi:F chi:dan can:quy,ky` | `360` | `360` | `0,0694%` |
| `50001` | `164` | `menh` | `tu_vi` | `co:that_sat,hoa_quyen` | `720` | `720` | `0,1389%` |
| `50006` | `164` | `menh` | `tu_vi` | `co:pha_quan khonghoi:ta_phu,huu_bat,van_xuong,van_khuc,thien_khoi,thien_viet` | `816` | `816` | `0,1574%` |

### `5` luật rộng nhất (`mac_dinh`)

| Mã | Trang | Cung | Sao | Điều kiện (`khi`) | Số lá | Tỉ lệ |
| ---: | ---: | --- | --- | --- | ---: | ---: |
| `50051` | `180` | `phu_the` | `thien_ma` | *(rỗng)* | **`43.200`** | `8,3333%` (`1/12`) |
| `50055` | `183` | `tai_bach` | `vu_khuc` | *(rỗng)* | **`43.200`** | `8,3333%` (`1/12`) |
| `50056` | `183` | `tai_bach` | `thai_am` | *(rỗng)* | **`43.200`** | `8,3333%` (`1/12`) |
| `50053` | `171` | `thien_di` | `vu_khuc` | `hoimot:ta_phu,huu_bat,van_xuong,van_khuc,thien_khoi,thien_viet` | `33.576` | `6,4769%` |
| `50052` | `170` | `phuc_duc` | `van_xuong` | `hoi:van_khuc` | `28.800` | `5,5556%` |

- **Ghi chú đối xứng toán học cho `3` luật `khi = ""`:** cả `50051`, `50055`, `50056` đều đạt đúng `43.200 = 518.400 / 12` lá (tức mỗi sao phân bố đều tuyệt đối trên `12` cung chức năng). Với `50051` (`天马四生妻宫`), vì phép an `Thiên Mã` luôn rơi vào Tứ Sinh (`Dần/Thân/Tỵ/Hợi`), việc để trống `chi:` không làm sai lệch số lá. Với `50055`/`50056` (`武曲、太阴,多居财赋之任`), hai mục tách riêng ứng với cách đọc *"Vũ Khúc [hoặc] Thái Âm cư Tài Bạch"*.

---

## 3. Duy nhất `1 / 60` luật lệch giữa `mac_dinh` và `trung_chau`

| Mã | Cung | Sao | Điều kiện (`khi`) | `mac_dinh` | `trung_chau` | Chênh lệch |
| ---: | --- | --- | --- | ---: | ---: | ---: |
| **`50040`** | `menh` | `cu_mon` | `chi:dau co:thien_co hoimot:hoa_loc,hoa_quyen,hoa_khoa` | **`1.632`** | **`1.440`** | **`-192`** |

*(Toàn bộ `59 / 60` luật còn lại hoàn toàn đồng nhất giữa hai bảng Tứ Hóa `mac_dinh` và `trung_chau`.)*

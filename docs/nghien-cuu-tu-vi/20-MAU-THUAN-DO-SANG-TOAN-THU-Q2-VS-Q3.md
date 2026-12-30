# 20. Kiểm Toán Mâu Thuẫn Độ Sáng (`sang:/toi:`) Giữa 5 Bảng Luật & 3 Bảng Độ Sáng (Đợt 29)

- **Nguyên tắc:** 100% tái lập bằng Python (`scripts/tu_vi_lab/kiem_chung_dot_29_sang_toi_3_sach.py`), không dùng mô hình ngôn ngữ (Zero-LLM), không dữ liệu đời tư (Zero-PII).
- **Tệp số liệu gốc:** `docs/nghien-cuu-tu-vi/so-lieu-dot-29-sang-toi-3-sach.json`.
- **Phạm vi toán tử:** chỉ kiểm các dòng có `sao` là chính tinh và điều kiện cùng cung (`noi == ""`) chứa `sang`, `toi`, `sangmot`, `toimot` (tính kết hợp `chi`, `co`, `hoi` trên 12 vị trí `Tử Vi`; loại trừ đúng 1 dòng không phải chính tinh là `toan_thu_q1 #60260`, `sao=thien_khoc`, `khi=toi:*`).

## 1. Ma trận luật chết (`0/12` vị trí `Tử Vi`) khi ghép chéo 5 bảng luật × 3 bảng độ sáng

| Bảng luật | Số dòng kiểm | `tan_bien` (mặc định) | `toan_thu` (Q2) | `trung_chau` |
| --- | ---: | ---: | ---: | ---: |
| `toan_thu_q1.json` | 17 | **0** | **0** | **0** |
| `toan_thu_q2.json` | 0 | **0** | **0** | **0** |
| `toan_thu_q3.json` | 120 | **0** | **6** | **1** |
| `trung_chau_q1.json` | 99 | **0** | **3** | **0** |
| `tan_bien_cung.json` | 1 | **0** | **0** | **0** |

## 2. Những sao không có ô `toi` (`0/12`) hoặc khuyết ô trên bảng độ sáng

Cột `Số ô toi / 12` tính qua `mieu_vuong_ham.nhom_sang()` (tức có dùng bổ sung lời quyển 2 `loi_quyen_2.bu` cho 7 ô khuyết trên hình khắc Q2: ví dụ `Thiên Cơ @ Mùi` = `hãm` p. 90, `Thất Sát @ Tý/Mùi` = `vượng/miếu` p. 106), trong khi cột `Ô khuyết trên bản khắc` tính trực tiếp từ `muc_theo_sach()` (chỉ đọc hình khắc gốc).

| Sao | Bảng độ sáng | Số ô `toi` / 12 | Ô khuyết trên bản khắc |
| --- | --- | ---: | --- |
| Tử Vi | `toan_thu` | 0/12 | — |
| Tử Vi | `tan_bien` | 0/12 | — |
| Tử Vi | `trung_chau` | 0/12 | — |
| Thiên Cơ | `toan_thu` | 2/12 | Mùi |
| Thái Dương | `toan_thu` | 4/12 | Tỵ |
| Vũ Khúc | `toan_thu` | 0/12 | — |
| Thiên Phủ | `toan_thu` | 0/12 | — |
| Thiên Phủ | `tan_bien` | 0/12 | — |
| Thiên Phủ | `trung_chau` | 0/12 | — |
| Cự Môn | `toan_thu` | 1/12 | Tỵ |
| Thất Sát | `toan_thu` | 0/12 | Tý, Mùi |
| Phá Quân | `toan_thu` | 2/12 | Mùi, Thân |

## 3. Chi tiết các cặp mâu thuẫn `0/12` phát hiện được

### `toan_thu_q3.json` × `toan_thu` (6 luật `0/12`)

- **`#10018`** (tr. 127, `huynh_de` · `vu_khuc` · `toi:vu_khuc mot:kinh_duong,da_la,hoa_tinh,linh_tinh,dia_khong,dia_kiep`): chỉ một người
- **`#10341`** (tr. 133, `tai_bach` · `thien_co` · `co:thai_am toi:thien_co`): khi được khi mất
- **`#10453`** (tr. 135, `tat_ach` · `vu_khuc` · `toi:vu_khuc mot:kinh_duong,da_la,hoa_tinh,linh_tinh`): bệnh ở mắt, tay chân, trĩ, lở ngứa
- **`#10700`** (tr. 140, `quan_loc` · `vu_khuc` · `toi:vu_khuc`): ít duyên với công danh
- **`#10793`** (tr. 142, `dien_trach` · `vu_khuc` · `toi:vu_khuc`): của cũ mất đi rồi mới gây dựng được
- **`#10921`** (tr. 145, `phuc_duc` · `that_sat` · `toi:that_sat mot:kinh_duong,da_la,hoa_tinh,linh_tinh,dia_khong,dia_kiep`): nhọc lòng nhọc sức

### `toan_thu_q3.json` × `trung_chau` (1 luật `0/12`)

- **`#10341`** (tr. 133, `tai_bach` · `thien_co` · `co:thai_am toi:thien_co`): khi được khi mất

### `trung_chau_q1.json` × `toan_thu` (3 luật `0/12`)

- **`#70696`** (tr. 322, `thien_di` · `that_sat` · `toi:that_sat`): nơi xa dễ bị liên lụy, bị ép
- **`#70974`** (tr. 370, `dien_trach` · `that_sat` · `toi:that_sat`): của cha mẹ có mà cũng như không
- **`#71009`** (tr. 375, `phuc_duc` · `vu_khuc` · `toi:vu_khuc`): hay lo về cơm áo

## 4. Ý nghĩa học thuật & hệ quả kỹ thuật

1. **Tân Biên và Trung Châu tự nhất quán trên tập đã kiểm:** `tan_bien_cung.json × tan_bien` = `0` luật chết (lưu ý `n = 1` dòng có điều kiện độ sáng); `trung_chau_q1.json × trung_chau` = `0` luật chết (`n = 99`).
2. **Toàn Thư tự mâu thuẫn giữa Quyển 2 (hình độ sáng) và Quyển 3 (lời 12 cung):** `toan_thu_q3.json × toan_thu` sinh **`6` luật chết (`#10018`, `#10341`, `#10453`, `#10700`, `#10793`, `#10921`)**, chủ yếu do bảng độ sáng Q2 (kể cả phần bổ sung lời Q2) không có bất kỳ ô `toi` nào cho `Vũ Khúc` (`0/12`) và `Thất Sát` (`0/12`, 2 ô khuyết `Tý, Mùi` được lời Q2 tr. 106 xếp `vượng/miếu`).
3. **Luật `#10341` (`co:thai_am toi:thien_co` tại Tài Bạch):** cặp `Cơ + Âm` chỉ đồng cung ở `Dần` và `Thân`. Tại `Thân`, `Thiên Cơ` không `toi` ở cả 3 sách (`tan_bien`: `vượng`, `toan_thu`: `đắc`, `trung_chau`: `bình`/`""`); tại `Dần`, chỉ `tan_bien` xếp `hãm`, còn `toan_thu` (`đắc`) và `trung_chau` (`vượng`) đều `sang` → `#10341` chỉ sống với `tan_bien` và `0/12` ở cả hai bảng còn lại.

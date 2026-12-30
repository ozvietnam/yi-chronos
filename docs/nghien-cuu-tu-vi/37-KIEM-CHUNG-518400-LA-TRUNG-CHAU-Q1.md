# 37. Kiểm Chứng Vét Cạn `518.400` Lá Cho `1.173` Luật `trung_chau_q1.json` (Khép Kín `100%` Kho Luật)

Chuyên khảo này quét vét cạn (`exhaustive sweep`) đủ **`518.400` lá số hợp lệ** (`60` can chi năm × `12` tháng × `30` ngày × `12` giờ × `2` giới) cho toàn bộ **`1.173` luật** trong `data/tu_vi/trung_chau_q1.json` (`+ 13` mục `khong_the_co` đã kiểm ở chuyên khảo `26` & Đợt 54). Với chuyên khảo này, **toàn bộ `10` bảng luật vận hành chính của hệ thống Tử Vi** (`toan_thu_q1`, `toan_thu_q2`, `toan_thu_q3`, `toan_thu_q3_sau`, `trung_chau_q1`, `trung_chau_hoa_dieu`, `nguyet_do_dieu_kien`, `ham_so_han`, `tan_bien_cung`, và kiểm toán tĩnh `luat_van_han`) đều đã được quét kiểm toán xác định trên không gian `518.400` lá *(chuyên khảo `35` & `36` ở các PR `#433`, `#430`)*.

Mọi con số trích trực tiếp từ [`so-lieu-dot-72-trung-chau-q1-518k.json`](so-lieu-dot-72-trung-chau-q1-518k.json), tái lập `100%` bằng `scripts/tu_vi_lab/kiem_chung_dot_72_trung_chau_q1_518k.py` (**`34,72 s`**, theo dõi đồng bộ **`55` sao**, đối chứng chéo **`0 / 351.900` sai lệch** trên `300` lá ngẫu nhiên cố định hạt giống `20261231` với `La.dung()` thật; nền runtime mặc định của `trung_chau_q1.py` là `sang="trung_chau"`, phép đo sensitivity là kiểm một nhân tố `OAT`).

> Lưu ý cách đọc: phần xác suất, độ nhạy giữa các bảng và luật tắt về `0` là **sự thật toán học tất định** của bộ mã hiện hành. Các ý rút gọn từ *Trung Châu* thuộc di sản tham chiếu tôn trọng tác giả, không phải phán định số phận cứng.

---

## 1. Bức tranh tổng thể `1.173` luật trên `4` phái Tứ Hóa & `4` bảng độ sáng

| Phép đo | Kết quả | Ghi chú |
| --- | --- | --- |
| Luật chết dưới `trung_chau` | **`0 / 1.173`** | `dead_by_tu_hoa_school["trung_chau"] = []` |
| Luật chết dưới `toan_thu_gian_the` | **`0 / 1.173`** | `[]` |
| Luật chết dưới `mac_dinh` & `thien_luong` | **`1 / 1.173`** (`#71185`) | `hoa:thien_phu@khoa` (mở khóa ở Đợt 54, PR `#399`) |
| Đổi theo `4` bảng Tứ Hóa | **`46 / 180` (`25,56%`)** | Giữ độ sáng cố định ở `trung_chau` (`OAT`) |
| Đổi theo `4` bảng độ sáng | **`89 / 99` (`89,90%`)** | Giữ Tứ Hóa cố định ở `trung_chau` (`OAT`) |
| Bước nhảy ngược số trang (`trang`) | **`20`** | — |
| Nhóm trùng khóa `(cung, sao, khi)` | **`19`** | Khác ý rút gọn nên giữ để ghép câu |

---

## 2. Ba luật rơi về đúng `0 / 518.400` khi đổi sang độ sáng *Toàn Thư*

| Mã | Cung · Sao · `khi` | `trung_chau` (runtime) | `mac_dinh` / `tan_bien` | `toan_thu` |
| ---: | --- | ---: | ---: | ---: |
| `70696` | `thien_di` · `that_sat` · `toi:that_sat` | `3.744` | `13.824` | **`0`** |
| `70974` | `dien_trach` · `that_sat` · `toi:that_sat` | `3.744` | `13.824` | **`0`** |
| `71009` | `phuc_duc` · `vu_khuc` · `toi:vu_khuc` | `3.744` | `7.200` | **`0`** |

Biên độ lớn nhất trên bảng độ sáng vẫn là `sang:liem_trinh` (`#70173, #70504, #70848`: **`21.312`** ở *Trung Châu*, **`28.800`** ở *Tân Biên* / mặc định, **`4.896`** ở *Toàn Thư* — lệch **`5,88×`** giữa *Tân Biên* và *Toàn Thư*), theo sau là `sang:thien_co` (`#70377, #70726`: `26.208 / 36.864 / 21.888 / 36.864`, biên độ `14.976`), `toi:tham_lang` (`#70191`: `7.200 / 21.024 / 7.200 / 21.024`, biên độ `13.824`) cùng `toi:that_sat` (`#70696, #70974`, biên độ `13.824`).

---

## 3. Độ nhạy theo `4` bảng Tứ Hóa (`46 / 180` luật thay đổi)

| Mã | Cung · Sao · `khi` | `trung_chau` | `mac_dinh` | `toan_thu_gian_the` | `thien_luong` |
| ---: | --- | ---: | ---: | ---: | ---: |
| `71185` | `menh` · `thien_phu` · `hoa:thien_phu@khoa` | **`8.928`** | **`0`** | `4.464` | **`0`** |
| `70837` | `quan_loc` · `thien_dong` · `hoimot:hoa_loc,hoa_quyen,hoa_khoa` | `29.760` | `33.264` | `33.936` | `34.416` |
| `71179` | `phu_mau` · `thai_am` · `hoa:thai_am@ky` | `4.464` | `4.464` | **`8.928`** | **`8.928`** |
| `71039` | `phuc_duc` · `thai_am` · `hoa:thai_am@ky` | `4.176` | `4.176` | **`8.352`** | **`8.352`** |
| `70805` | `quan_loc` · `thien_co` · `hoimot:van_xuong,van_khuc,hoa_khoa` | `24.804` | `27.660` | `27.888` | `28.656` |

*(Cặp `#71179` và `#71039` tăng đúng gấp đôi — `2,00×` — khi chuyển từ `trung_chau`/`mac_dinh` sang `toan_thu_gian_the`/`thien_luong`.)*

---

## 4. Luật hiếm nhất & rộng nhất

- **Hiếm nhất:** `#71131` (`menh`, `vu_khuc`, `48 / 518.400 = 0,0093%`), `#71146` (`menh`, `that_sat`, `126` lá), `#71130` (`menh`, `vu_khuc`, `156` lá), `#70109` (`menh`, `tham_lang`, `204` lá), `#71141` (`menh`, `thien_tuong`, `213` lá).
- **Rộng nhất:** các câu `khi=""` của sao chính (`#70097, #70098, #70138, #70148, #70156`: đúng `43.200 = 1/12`).

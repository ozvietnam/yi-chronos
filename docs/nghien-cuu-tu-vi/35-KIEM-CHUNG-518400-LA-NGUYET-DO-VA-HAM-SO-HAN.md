# 35. Kiểm Chứng Vét Cạn `518.400` Lá Cho `371` Luật `nguyet_do_dieu_kien.json` & `122` Luật `ham_so_han.json`

Chuyên khảo này quét vét cạn (`exhaustive sweep`) đủ **`518.400` lá số hợp lệ** (`60` can chi năm × `12` tháng × `30` ngày × `12` giờ × `2` giới) cho toàn bộ **`493` luật** thuộc hai bộ dữ liệu vận hành chưa từng được quét vét cạn trước đó:
- `data/tu_vi/nguyet_do_dieu_kien.json`: **`371` luật** → **`402` cặp `(luật, cung)`** (mặc định dùng bảng độ sáng `""` / *Tân Biên*).
- `data/tu_vi/ham_so_han.json`: **`122` luật** vận hạn *Tử Vi Hàm Số* (đo cả `at_menh` lẫn `any_12` — xuất hiện ít nhất `1/12` cung khi hạn đi qua).

Mọi số liệu trích trực tiếp từ [`so-lieu-dot-69-nguyet-do-ham-so-518k.json`](so-lieu-dot-69-nguyet-do-ham-so-518k.json), tái lập `100%` bằng `scripts/tu_vi_lab/kiem_chung_dot_69_nguyet_do_ham_so.py` (**`182,67 s`**, theo dõi đồng bộ **`74` sao**, duyệt đủ cả `2` cung cho `tuan`/`triet` trong `ham_so_han.json`, đối chứng chéo **`0 / 147.900` sai lệch** trên `300` lá ngẫu nhiên cố định hạt giống `20261231` với `La.dung()` thật).

> Lưu ý cách đọc: phép đo là kiểm một nhân tố (`OAT`: đổi độ sáng giữ Tứ Hóa `mac_dinh`, đổi Tứ Hóa giữ độ sáng `""` / *Tân Biên*). Phần xác suất, bất biến vị trí sao và độ lệch giữa các bảng là **sự thật toán học tất định** của bộ mã hiện hành. Các lời kinh nghiệm cổ nhân / diễn giải video mang tính xác suất tham chiếu và tôn trọng nguồn trích dẫn, không phải phán định số phận cứng.

---

## 1. Bức tranh tổng thể (`0` luật chết trên `524` mục đánh giá)

| Bảng dữ liệu | Quy mô | Chết (`0 / 518.400`) ở bảng mặc định | Dùng Tứ Hóa (đổi theo `3` phái) | Dùng độ sáng (đổi theo `4` bảng) |
| --- | ---: | ---: | ---: | ---: |
| `nguyet_do_dieu_kien.json` | `371` luật / `402` cặp `(luật, cung)` | **`0`** | `20 / 44` (**`45,45%`**) | **`30 / 31` (`96,77%`)** |
| `ham_so_han.json` | `122` luật (`any_12`) | **`0`** | `8 / 20` (**`40,00%`**) | **`20 / 22` (`90,91%`)** |
| **Tổng cộng** | **`493` luật / `524` mục** | **`0`** | **`28 / 64` (`43,75%`)** | **`50 / 53` (`94,34%`)** |

---

## 2. Ba luật "tắt trắng `0`" khi đổi sang *Toàn Thư* / *Trung Châu*

Dù không có luật nào chết ở bảng mặc định (`""` / *Tân Biên*), có **`3` luật rơi về đúng `0 / 518.400`** ngay khi đổi bảng độ sáng:

| Bảng · Mã | Cung / Sao · `khi` | `mac_dinh` / `tan_bien` | `toan_thu` | `trung_chau` |
| --- | --- | ---: | ---: | ---: |
| `nguyet_do` `#1083253` | `menh` · `co:tham_lang,kinh_duong toi:tham_lang` | **`1.584`** (`0,3056%`) | **`0`** | **`0`** |
| `nguyet_do` `#1083397` | `phu_the` · `gioi:F co:thai_am sang:thai_duong` | **`3.744`** (`0,7222%`) | `1.296` (`0,2500%`) | **`0`** |
| `ham_so_han` `#30015` | `that_sat` · `toi:that_sat` | **`165.888`** (`32,00%`) | **`0`** | `44.928` (`8,67%`) |

Ngoài ra, biên độ chênh lệch lớn nhất theo tỉ lệ trong các luật khác `0` ở cả `4` bảng của `nguyet_do` là `#1083276` (`phu_the`, `co:thien_dong toi:thien_dong`: **`21.024`** ở *Tân Biên* / mặc định so với **`9.504`** ở *Toàn Thư* / *Trung Châu*, lệch **`2,21×`**; nếu xét cả luật rơi `0` thì `#1083397` lệch **`2,89×`** giữa `3.744` và `1.296` trước khi tắt về `0` ở *Trung Châu*), còn biên độ tuyệt đối lớn nhất là `#1083305` (`phu_the`, `toimot:*`: **`136.224`** vs **`75.744`** ở *Toàn Thư*, lệch **`60.480`** lá). Riêng `#1083278` (`menh`, `toimot:* khonghoi:hoa_loc,hoa_quyen,hoa_khoa`) đạt `38.544` vs `20.592` (*Toàn Thư*) vs `24.000` (*Trung Châu*) dưới nền Tứ Hóa `mac_dinh` *(lưu ý tương tác `OAT`: kết hợp `toan_thu_gian_the` + độ sáng `toan_thu` còn thấp hơn)*.

*(Đếm `any_12` đã duyệt đủ cả `2` cung cho `tuan`/`triet` trong `ham_so_han.json`: `#30102` `380.736 / 437.760 / 389.952 / 380.736`, `#30103` `219.456 / 144.576 / 166.464 / 219.456`, `#30104` `377.856 / 440.640 / 397.440 / 377.856`, `#30105` `206.784 / 139.968 / 158.976 / 206.784`.)*

---

## 3. Các mệnh đề nền rất rộng & đồng nhất (`tautology` `100%`)

- **`ham_so_han` `#30077` (`dieu_khach`, `hoi:tang_mon`)**: **`518.400 / 518.400` (`100,0%`)** — trong vòng `Thái Tuế`, `Điếu Khách` và `Tang Môn` luôn nằm ở hai cung tam hợp cách nhau `4` bước, nên đây là điều kiện luôn đúng (`0 bit` phân biệt).
- **`ham_so_han` `#30068` (`hoa_quyen`, `khi=""`)**, **`#30087` (`phong_cao`)**, **`#30088` (`quoc_an`)**, **`#30091` (`thai_tue`)**: **`518.400 / 518.400` (`100,0%`)** ở `any_12` (xuất hiện ở đúng `1` trong `12` cung của mọi lá; tại `Mệnh` là `42.768` với `hoa_quyen` và `43.200` với các sao vòng năm/giờ).
- **`ham_so_han` `#30113` (`thien_thuong`)**: **`6.798` (`1,3113%`)** ở `any_12`, nhưng **`at_menh = 0`** (do `Thiên Thương` cố định ở `Nô Bộc`, lệch `Mệnh` đúng `5` cung).
- **`nguyet_do` `#1083360` (`tu_tuc`)**: dòng `khi="luon"` = **`518.400` (`100,0%`)**; dòng `hoimot:an_quang,thien_quy,thien_khoi,thien_viet,thien_quan,thien_phuc` = **`446.760` (`86,1806%`)**; dòng `mot:...` `8` chính tinh = **`287.712` (`55,5%`)**.
- **`nguyet_do` `#1083292` (`menh`, `it2:tham_lang,liem_trinh,dao_hoa,hong_loan,thien_rieu,hoa_cai`)**: **`328.280` (`63,3256%`)** — hơn `63%` dân số đều chạm điều kiện này, cần đọc thận trọng trước hiệu ứng Barnum (mô tả chung chung dễ thấy đúng với đa số).

---

## 4. Độ nhạy theo `3` bảng Tứ Hóa (`28 / 64` mục thay đổi)

- **`nguyet_do` (`20 / 44` cặp đổi):** đáng chú ý nhất là `#1083257` (`co:thien_phu hoimot:hoa_khoa`):
  - `menh`: `mac_dinh` **`11.328`** → `trung_chau` **`17.280`** (`+5.952`, **`+52,54%`**) → `toan_thu_gian_the` **`14.304`** (`+2.976`).
  - `tai_bach`: `mac_dinh` **`11.568`** → `trung_chau` **`17.424`** (`+5.856`, **`+50,62%`**) → `toan_thu_gian_the` **`14.640`** (`+3.072`).
- **`ham_so_han` (`8 / 20` luật đổi):** chênh lớn nhất là `#30062` (`cu_mon`, `hoi:hoa_ky`: `mac_dinh`/`trung_chau` **`190.368`** vs `toan_thu_gian_the` **`155.808`**, `-34.560`) và `#30063` (`cu_mon`, `khonghoi:hoa_ky`: **`328.032`** vs **`362.592`**, `+34.560`); `#30043` (`thai_am`, `hoi:da_la,hoa_ky`: **`65.952`** vs **`80.640`**, `+14.688`).

---

## 5. Nhóm luật hiếm nhất (phân biệt mạnh giữa các lá)

- **`nguyet_do`:** `#1083373` (`phu_the`, `co:liem_trinh,thien_phu hoi:thien_hinh,hoa_ky` = **`480` lá, `0,0926%`**), `#1083330` (`phu_the`, `co:thien_rieu,liem_trinh,tham_lang` = **`600` lá, `0,1157%`**), `#1083358` (`phu_the`, `co:liem_trinh,tham_lang hoi:thien_hinh,hoa_ky` = **`1.092` lá, `0,2106%`**).
- **`ham_so_han` (`any_12`):** `#30055` (`thai_duong`, `toi:thai_duong hoi:tang_mon,da_la,hoa_ky` = **`5.184` lá, `1,0%`**), `#30049` (`thien_luong`, `sang:thien_luong khonghoi:...` = **`6.728` lá, `1,2978%`**), `#30113` (`thien_thuong`, `hoi:kinh_duong,hoa_tinh,thien_rieu,cu_mon` = **`6.798` lá, `1,3113%`**).

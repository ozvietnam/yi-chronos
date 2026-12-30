# 34. Kiểm Chứng Vét Cạn `518.400` Lá Cho `1.807` Luật *Toàn Thư* Q1–Q2–Q3 (`toan_thu_q1`, `toan_thu_q2`, `toan_thu_q3`)

Chuyên khảo này khép kín toàn bộ bộ luật trích sách *Tử Vi Đẩu Số Toàn Thư* quyển 1–3 (`289 + 464 + 1.054 = 1.807` luật, nối tiếp chuyên khảo `33` cho `toan_thu_q3_sau.json`), kết hợp chứng minh đại số và quét vét cạn (`exhaustive sweep`) đủ **`518.400` lá số hợp lệ** (`60` can chi năm × `12` tháng × `30` ngày × `12` giờ × `2` giới). Mọi con số dưới đây trích trực tiếp từ [`so-lieu-dot-66-toan-thu-q123-518k.json`](so-lieu-dot-66-toan-thu-q123-518k.json), tái lập `100%` bằng `scripts/tu_vi_lab/kiem_chung_dot_66_toan_thu_q123.py` (**`39,03 s`**, đối chứng chéo **`0 / 542.100` sai lệch** trên `300` lá ngẫu nhiên cố định hạt giống `20261231` với `La.dung()` thật; lưu ý `toi:*` biên dịch thành `toi_any` (`>= 1` sao chính tối), và trên `300` lá ngẫu nhiên này `#60260` chỉ gặp thế `1` sao tối nên kiểm chứng lỗi hành vi cũ `== 1` được tách riêng ở mục 4).

> Lưu ý cách đọc: phần xác suất, bất biến vị trí sao và lỗi điều kiện là **sự thật toán học xác định** của bộ mã hiện hành. Các lời kinh nghiệm cổ nhân mang giá trị di sản văn bản và xác suất tham chiếu, không phải phán định số phận cứng.

---

## 1. Bức tranh tổng thể `1.807` luật trên `518.400` lá số

| Bảng dữ liệu | Tổng luật | Chết (`0 / 518.400`) | Mã luật chết | `khi=""` | Dùng sao/cờ Tứ Hóa | Dùng `sang`/`toi` |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| `toan_thu_q1.json` | `289` | `0` | `[]` | `103` | `28` | `18` |
| `toan_thu_q2.json` (`menh`) | `393` | `2` | `175, 270` | `23` | `86` | `0` |
| `toan_thu_q2.json` (`han`, ít nhất `1/12` cung) | `71` | `0` | `[]` | `17` | `27` | `0` |
| `toan_thu_q3.json` | `1.054` | `11` | `10018, 10081, 10082, 10102, 10228, 10229, 10341, 10453, 10700, 10793, 10921` | `154` | `108` | `120` |
| **Tổng cộng** | **`1.807`** | **`13`** | — | **`297`** | **`249`** | **`138`** |

- **Luật hẹp nhất:** Q1 `#60289` (`72` lá, `0,0139%`), Q2 `menh` `#359` (`72` lá, `0,0139%`), Q2 `han` `#293` (`9.402` lá, `1,8137%`), Q3 `#10378` (`552` lá, `0,1065%`).
- **Luật rộng nhất / đồng nhất (`tautology`):**
  - **Q2 `han` `#272` (`tu_vi`, `hoimot:that_sat,pha_quan,tham_lang`)** bật trên **`518.400 / 518.400` lá (`100,0%`)** — trên cả `12/12` vị trí an `Tử Vi`, tam phương tứ chính của `Tử Vi` luôn có ít nhất một sao trong bộ `Sát/Phá/Tham` (`tv_anchors_missing_sat_pha_tham = []`). Về mặt thông tin, đây là mệnh đề luôn đúng (`0 bit` phân biệt giữa các lá).
  - **Q1 `#60223` (`hoa_ky` ở `menh`)** đạt **`44.928 / 518.400` (`8,6667%`)**, cao hơn mức đồng đều `1/12 = 43.200` (`8,3333%`) đúng `+1.728` lá (`+4,00%` tương đối) do lệch phân phối của phép chia Cục và bảng Tứ Hóa.

---

## 2. Phát hiện **`3` luật chết mới (`0 / 518.400`)** ở `toan_thu_q3.json`

Bên cạnh `4` ngoại lệ đã chứng minh ở chuyên khảo `19` (`#175, #270, #10228, #10229`) và `6` mâu thuẫn độ sáng Q2↔Q3 ở chuyên khảo `20` (`#10018, #10341, #10453, #10700, #10793, #10921`), phép quét vét cạn phát hiện thêm **`3` luật `0 / 518.400` chưa từng ghi nhận**:

| Mã Q3 | Cung · Sao | `khi` hiện hành | Nguyên văn Hán | Chứng minh đại số (`an_sao.py`) |
| ---: | --- | --- | --- | --- |
| `10081` | `huynh_de` · `van_xuong` | `chi:dan,ngo,tuat mot:dia_khong,dia_kiep` | `加空、劫全无` | `(Địa Không − Văn Xương) mod 12 ≡ 1` và `(Địa Kiếp + Văn Xương) mod 12 ≡ 9` (số lẻ, không thể chia đôi mod `12`) → **`Văn Xương` không bao giờ đồng cung `Không/Kiếp` ở bất kỳ cung nào (`0 / 12` giờ)** |
| `10082` | `huynh_de` · `van_khuc` | `chi:ngo,tuat mot:dia_khong,dia_kiep` | `加空、劫全无` | `(Địa Không + Văn Khúc) mod 12 ≡ 3` (số lẻ) và `(Văn Khúc − Địa Kiếp) mod 12 ≡ 5` → **`Văn Khúc` không bao giờ đồng cung `Không/Kiếp` ở bất kỳ cung nào (`0 / 12` giờ)** |
| `10102` | `huynh_de` · `hoa_tinh` | `co:linh_tinh` | `加廉、杀、破、铃,孤克` | Trong `an.hoa_linh_tinh()`, **`0 / 144`** cặp `(chi năm, giờ sinh)` có `Hỏa Tinh` đồng cung `Linh Tinh`. Ngoài ra chữ Hán gốc ghi *thêm Liêm, Sát, Phá, Linh* nhưng mã điều kiện chỉ giữ `co:linh_tinh` |

> Ý nghĩa văn bản học: cổ thư thường dùng `加` theo nghĩa *gặp / hội chiếu* (hoặc theo nhánh an `Hỏa/Linh` có đảo chiều âm dương nam nữ), nên ép cứng `mot:` / `co:` đồng cung khiến cả `3` luật rơi về `0 / 518.400`.

---

## 3. Chứng minh đại số **`4 / 4`** mục `khong_the_co` ở `toan_thu_q1.json`

Kiểm trên toàn bộ `12` vị trí an `Tử Vi`:

| Cặp sao | Khoảng cách `mod 12` trên đủ `12` thế an | Khẳng định sách/bảng | Kết quả |
| --- | --- | --- | --- |
| `thien_phu` ↔ `thai_duong` | `[1, 3, 5, 7, 9, 11]` (lẻ) | Không cùng cung hay chiếu nhau | **Đúng (`0` lần hội)** |
| `cu_mon` ↔ `tu_vi` | `[1, 3, 5, 7, 9, 11]` (lẻ) | Không cùng cung hay chiếu nhau | **Đúng (`0` lần hội)** |
| `thien_luong` ↔ `cu_mon` | `[2]` (hằng số) | Luôn cách đúng `2` cung | **Đúng (`0` lần hội)** |
| `pha_quan` ↔ `thien_luong` | `[5]` (lẻ, hằng số) | Không cùng cung hay chiếu nhau | **Đúng (`0` lần hội)** |

*(Do `tam phương tứ chính` `{0, 4, 8, 6}` toàn khoảng cách chẵn, mọi cặp luôn cách nhau số cung lẻ hoặc hằng số `2` đều bất khả hội chiếu trên lá gốc.)*

---

## 4. Lỗi thực thi ký tự đại diện `toi:*` ở câu Q1 `#60260` (mất **`19,39%`** số lá đúng)

`toan_thu_q1.json` `#60260` (`menh`, `thien_khoc`, `khi: "toi:*"`) là **luật duy nhất** trong toàn kho `data/tu_vi/*.json` dùng ký tự đại diện (`wildcard`) `toi:*` hoặc `sang:*`.

Trong `engine/tu_vi/nguyet_do.py` (trước Đợt 67), biểu thức `"toi": len(thay) == len(ds)` so `len(thay)` với `len(["*"]) == 1`. Khi cung `Mệnh` có **`2` sao chính đều tối** (theo bảng `toan_thu`), có đúng `4` cặp như vậy:
- `Tử Vi` ở `Sửu` → `Tỵ` (`Liêm Trinh`, `Tham Lang`)
- `Tử Vi` ở `Ngọ` → `Sửu` (`Cự Môn`, `Thiên Đồng`)
- `Tử Vi` ở `Mùi` → `Hợi` (`Liêm Trinh`, `Tham Lang`)
- `Tử Vi` ở `Hợi` → `Ngọ` (`Thiên Đồng`, `Thái Âm`)

Hệ quả trên `518.400` lá:
- Hành vi cũ (`len(thay) == 1`): chỉ bật **`5.088` lá** (`0,9815%`).
- **Rơi oan:** **`1.224` lá (`19,39%` tổng lá đáng lẽ bật)**.
- Đúng ý nghĩa (`len(thay) >= 1`): **`6.312` lá** (`1,2176%`).
*(Lỗi này được sửa dứt điểm kèm kiểm thử hồi quy ở Đợt 67 / PR `#425`. Khi đếm theo `toi_any`, `#60260` cũng nằm trong nhóm `122` luật đổi theo bảng độ sáng: `toan_thu = 6.312`, `mac_dinh` / `tan_bien = 11.352`, `trung_chau = 6.936`.)*

---

## 5. Độ nhạy theo phái Tứ Hóa (`156` luật) và bảng độ sáng (`122 / 138` luật)

### 5.1. Lệch theo `3` bảng Tứ Hóa (`mac_dinh`, `trung_chau`, `toan_thu_gian_the`)
Dù không có toán tử `hoa:`, vẫn có **`249` luật** tham chiếu sao `hoa_loc/quyen/khoa/ky` hoặc `ky:tot/xau`, và **`156` luật** đổi số lá kích hoạt giữa các phái:

| Bảng · Mã | Cung · Sao · `khi` | `mac_dinh` | `trung_chau` | `toan_thu_gian_the` |
| --- | --- | ---: | ---: | ---: |
| Q2 `#273` | `han` · `thien_co` · `hoimot:hoa_khoa,hoa_quyen,hoa_loc` | `396.768` | `351.072` (`-45.696`) | `408.960` (`+12.192`) |
| Q2 `#319` | `han` · `loc_ton` · `hoimot:hoa_khoa,hoa_quyen hoimot:ta_phu,huu_bat` | `147.156` | `123.540` (`-23.616`) | `138.828` (`-8.328`) |
| Q2 `#286` | `han` · `thien_phu` · `hoimot:hoa_khoa,hoa_quyen,hoa_loc` | `239.232` | `250.560` (`+11.328`) | `250.560` (`+11.328`) |
| Q2 `#354` | `han` · `hoa_ky` · `ky:tot` | `41.472` | `41.472` (`0`) | **`60.768` (`+19.296`)** |
| Q2 `#355` | `han` · `hoa_ky` · `ky:xau` | `476.928` | `476.928` (`0`) | **`457.632` (`-19.296`)** |
| Q2 `#267` | `menh` · `hoa_loc` · `hoimot:hoa_khoa,hoa_quyen` | `29.184` | `22.800` (`-6.384`) | `24.432` (`-4.752`) |
| Q1 `#60266` | `quan_loc` · `hoa_loc` · `hoimot:hoa_quyen,hoa_khoa` | `26.544` | `21.168` (`-5.376`) | `22.560` (`-3.984`) |

*(Trên Q2 `menh` `#348` `ky:tot`: `mac_dinh` & `trung_chau` = `3.744`, `toan_thu_gian_the` = `5.472`. Riêng `4` luật vừa phụ thuộc Tứ Hóa vừa phụ thuộc độ sáng: `60047, 60087, 10459, 10817`.)*

### 5.2. Lệch theo `4` bảng độ sáng (`122 / 138` = **`88,41%`** luật `sang`/`toi` thay đổi, gồm cả `4` luật `hoa + sang` dưới nền `mac_dinh`)

| Mã Q3 | Cung · Sao · `khi` | `toan_thu` (mặc định `doc_bang`) | `mac_dinh` (`""`) | `trung_chau` | `tan_bien` |
| ---: | --- | ---: | ---: | ---: | ---: |
| `10030, 10620, 10707` | `huynh_de / no_boc / quan_loc` · `liem_trinh` · `sang:liem_trinh` | **`4.896`** (`0,94%`) | **`28.800`** (`5,56%`) | `21.312` (`4,11%`) | **`28.800`** (`5,56%`) |
| `10713` | `quan_loc` · `thien_phu` · `sang:thien_phu` | **`43.200`** (`8,33%`) | `31.680` (`6,11%`) | `29.952` (`5,78%`) | `31.680` (`6,11%`) |
| `10219` | `tu_tuc` · `tu_vi` · `sang:tu_vi` | **`41.184`** (`7,94%`) | `31.104` (`6,00%`) | `30.816` (`5,94%`) | `31.104` (`6,00%`) |
| `10006, 10226, 10596` | `huynh_de / tu_tuc / no_boc` · `thien_co` · `sang:thien_co` | `21.888` (`4,22%`) | `36.864` (`7,11%`) | `26.208` (`5,06%`) | `36.864` (`7,11%`) |

Chênh lệch biên độ của `sang:liem_trinh` giữa *Toàn Thư* (`4.896`) và *Tân Biên* / bảng mặc định (`28.800`) lên tới **`5,88×`**, chứng minh tính nhạy cảm cực lớn của các câu luận phụ thuộc độ sáng.

---

## 6. Vệ sinh thứ tự trang & trùng khóa `(cung/loai, sao, khi)`

- **Bước nhảy ngược số trang (`trang`):** `toan_thu_q1.json` = **`18`**, `toan_thu_q2.json` = **`10`**, `toan_thu_q3.json` = **`0`** (Q3 sắp đơn điệu sạch theo trang).
- **Nhóm luật trùng khóa `(cung/loai, sao, khi)`:** `toan_thu_q1.json` = **`6`** (`60094/60104`, `60113/60116`, `60144/60145/60151`, `60179/60180`, `60233/60249`, `60255/60258`), `toan_thu_q2.json` = **`3`** (`88/93`, `110/114`, `117/122`), `toan_thu_q3.json` = **`5`** (`10122/10125`, `10266/10271`, `10267/10272`, `10286/10289`, `10291/10294`). Các nhóm này khác lời dịch/đoạn trích nên được giữ để ghép câu khi chạy thật.

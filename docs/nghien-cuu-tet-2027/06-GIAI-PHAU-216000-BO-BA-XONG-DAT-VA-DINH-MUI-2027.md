# Đợt 182 — Giải Phẫu `216.000` Bộ Ba Xông Đất (`60 × 60 × 60`) & Độ Lệch Từng Tuổi Chủ Nhà Năm Đinh Mùi `2027`

> **Nguồn số liệu:** tái lập 100% xác định từ [`engine/phong_thuy/xong_dat.py`](../../engine/phong_thuy/xong_dat.py) qua [`scripts/phong_thuy_lab/kiem_chung_xong_dat_216k.py`](../../scripts/phong_thuy_lab/kiem_chung_xong_dat_216k.py), lưu tại [`so-lieu-xong-dat-216k.json`](so-lieu-xong-dat-216k.json), khóa kiểm thử [`tests/test_dot182_xong_dat_216k.py`](../../tests/test_dot182_xong_dat_216k.py) (`0-LLM`, ẩn danh, `PUBLIC-DOMAIN`, quy ước dân gian tham khảo).

## 1. Bức Tranh Toàn Phần `60 × 60 × 60 = 216.000` Bộ Ba (`1984–2043`)

Quét đủ `60` năm Hoa Giáp đích × `60` tuổi chủ nhà × `60` tuổi khách (`216.000` bộ ba):

| Dải đánh giá | Tổng / `216.000` | Tỷ lệ | Biên dao động giữa `60` năm |
| --- | ---: | ---: | --- |
| **Không dính Lục Xung (`no_clash`)** | **`181.500`** | **`84,03%`** | **Bất biến tuyệt đối: `3.025 / 3.600`** ở cả `60/60` năm |
| Ưu tiên cao (tổng `>= 5`, không xung) | `31.888` | **`14,76%`** | **`482` (`13,39%`) → `568` (`15,78%`)** (chênh `86` cặp, `+17,84%`) |
| Khả hòa (tổng `1..4`, không xung) | `86.768` | `40,17%` | ~`2/5` không gian tổ hợp |
| Trung bình / lưu ý (tổng `<= 0`, không xung) | `62.844` | `29,09%` | Gần `3/10` không gian tổ hợp |
| Nên tránh Lục Xung | `34.500` | `15,97%` | Bất biến `575 / 3.600` (`275` xung chủ + `275` xung năm + `25` xung kép) |

- **Năm ít cặp ưu tiên cao nhất (`482` cặp):** ví dụ **`Giáp Thân 2004`** (*Thủy*).
- **Năm nhiều cặp ưu tiên cao nhất (`568` cặp):** ví dụ **`Bính Dần 1986`** (*Hỏa*).
- **Trung bình theo hành Nạp Âm năm (`12` năm/hành):** *Hỏa* **`535,33`** (`502–568`) · *Mộc* **`534,83`** (`511–547`) · *Kim* **`530,33`** (`519–546`) · *Thủy* **`529,50`** (`482–568`) · *Thổ* **`527,33`** (`482–563`).
- **Biên điểm toàn không gian:** từ **`−12`** đến **`+14`** *(riêng năm Đinh Mùi `2027` nằm trong `[−12, +12]`)*.

## 2. Giải Phẫu Sâu Năm Đinh Mùi `2027` (`3.600` Cặp)

- **Bất biến trung bình đáng kinh ngạc:** tổng điểm toàn bộ `3.600` cặp là `3.480` (`Địa Chi = 600`, `Nạp Âm = 1.440`, `Thiên Can = 1.440`), suy ra **mọi `60/60` tuổi chủ nhà đều có cùng điểm trung bình `0,967` (`58/60`)** khi quét đều `60` tuổi khách. Khác biệt giữa các tuổi chỉ nằm ở **phần đuôi** (số khách đạt ngưỡng `>= 5`).
- **Tỷ trọng 3 trục quyết định điểm (`|điểm|`):**

| Thành phần | Tổng đóng góp có dấu | TB / cặp | Tổng trị tuyệt đối | Tỷ trọng tác động | Số cặp khác `0` |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Địa Chi** (Lục/Tam hợp, Xung, Hại) | `+600` | `+0,1667` | `6.500` | **`46,47%`** | `2.275` (`63,19%`) |
| **Nạp Âm** (Sinh/Bình/Khắc) | `+1.440` | `+0,4000` | `6.048` | **`43,24%`** | `2.736` (`76,00%`) |
| **Thiên Can** (Ngũ hợp) | `+1.440` | `+0,4000` | `1.440` | **`10,29%`** | `684` (`19,00%`) |

Hai trục **Địa Chi + Nạp Âm chiếm `89,71%`** lực chấm điểm; Thiên Can chỉ đóng góp **`10,29%`**.

- **Chứng minh bất đối xứng `(chủ nhà, khách)` trên `1.770` cặp không thứ tự:** **`1.440 / 1.770` (`81,36%`)** cặp bị lệch **đúng `1` điểm** giữa `score(chủ, khách)` và `score(khách, chủ)` (`0` cặp lệch `>= 2`). Nguyên nhân duy nhất là quy ước ưu tiên chiều từ khách: *khách sinh chủ `+2`* so với *chủ sinh khách `+1`*, và *khách khắc chủ `−2`* so với *chủ khắc khách `−1`*.

## 3. Chênh Lệch `2,80×` Giữa Các Tuổi Chủ Nhà & Top Khách Năm `2027`

| Địa chi chủ nhà | Số khách sạch xung | Ưu tiên cao (min–max) | TB / tuổi |
| --- | ---: | --- | ---: |
| **Tuất** | `50` | `10–12` | **`11,40`** *(cao nhất theo chi)* |
| **Mùi** | **`55`** *(duy nhất!)* | `9–13` | `11,00` |
| **Dần** | `50` | `9–12` | `10,80` |
| **Mão** | `50` | `8–13` | `10,60` |
| **Ngọ** | `50` | `8–14` | `10,00` |
| **Hợi** | `50` | `7–12` | `9,40` |
| **Thân** | `50` | `7–10` | `8,60` |
| **Dậu** | `50` | `6–10` | `8,40` |
| **Sửu** | `50` | `6–12` | `8,00` |
| **Thìn** | `50` | `6–9` | `8,00` |
| **Tỵ** | `50` | `5–10` | `7,20` |
| **Tý** | `50` | `5–8` | **`6,20`** *(thấp nhất theo chi)* |

- **Khó chọn nhất (`5/60 = 8,33%`):** **`Nhâm Tý` (`1972`)** và **`Ất Tỵ` (`1965`)**.
- **Rộng lựa chọn nhất (`14/60 = 23,33%`, gấp `2,80×`):** **`Bính Ngọ` (`1966`)**; theo sau là **`Đinh Mùi` (`1967`, `13/60`, điểm đỉnh `12` với khách `Nhâm Ngọ`)** và **`Ất Mão` (`1975`, `13/60`)**.
- **Vì sao riêng chủ nhà tuổi Mùi có `55/60` khách sạch xung?** Bởi vì năm `2027` cũng là `Mùi`, nên `5` tuổi *Sửu* bị loại đồng thời bởi cả chủ và năm (`25` cặp xung kép trên `5` tuổi Mùi).
- **Top 5 tuổi khách bao phủ rộng nhất năm Đinh Mùi `2027`:** **`Nhâm Ngọ` (`48/60 = 80,00%` chủ nhà!)**, `Giáp Ngọ` (`39/60 = 65,00%`), `Nhâm Thân` (`37/60 = 61,67%`), `Nhâm Dần` (`37/60 = 61,67%`), `Quý Mão` (`36/60 = 60,00%`). Ở cực ngược lại, **`18/60` (`30,00%`)** tuổi khách (gồm đủ `5/5` tuổi *Sửu* xung Thái Tuế và `13` trụ khác) không đạt *Ưu tiên cao* cho bất kỳ chủ nhà nào (`0/60`).

## 4. Kiểm Toán Các Cờ Chưa Chấm Ngay Trong `548` Cặp *Ưu Tiên Cao* (`2027`)

| Cờ ẩn cần người đọc biết thêm | Số cặp / `548` | Tỷ lệ | Ý nghĩa thực tế |
| --- | ---: | ---: | --- |
| Khách tuổi **Tuất** (hình *Mùi*) | **`38`** | **`6,93%`** | Trong đó có **`3`** cặp đủ bộ **Tam Hình `Sửu–Mùi–Tuất`** |
| Khách tuổi **Mùi** (phạm *Trực Thái Tuế*) | **`21`** | **`3,83%`** | Gồm **`5`** cặp trùng đúng `Đinh Mùi` với năm |
| Trục **chủ nhà `<= 0`** nhưng năm kéo lên | **`18`** | **`3,28%`** | Khách hợp năm `2027` nhưng không thật sự cộng điểm với chủ |
| Trục **năm `<= 0`** nhưng chủ kéo lên | `8` | `1,46%` | Ngược lại với dòng trên |
| **Lục Hại với năm** (*Tý–Mùi*) | `8` | `1,46%` | Vẫn lọt *Ưu tiên cao* nếu điểm chủ đủ lớn |
| **Lục Hại với chủ nhà** | `6` | `1,09%` | Tương tự dòng trên |
| **Thiên Khắc Địa Xung** (với chủ hoặc năm) | **`0`** | **`0,00%`** | Đã bị chặn hoàn toàn trong nhóm `236` cặp loại bởi Lục Xung |

> **Lời khuyên đọc đúng:** Kết quả trên giúp phân biệt rõ ràng *một quy ước văn hóa dân gian nhất quán* (chọn người hợp vui vẻ, tránh xung) với *sự tuyệt đối hóa mê tín*. Dù tuổi chủ nhà thuộc nhóm `5/60` hay `14/60`, điểm trung bình toàn bảng vẫn hệt nhau (`0,967`), và hơn `84%` số tuổi không hề phạm Lục Xung.

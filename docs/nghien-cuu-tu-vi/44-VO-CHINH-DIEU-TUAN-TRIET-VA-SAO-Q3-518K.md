# Chuyên khảo 44 — *Vô Chính Diệu*, mượn sao đối cung, *Tuần–Triệt–Tam Không* và bất biến `sao_q3` trên `518.400` lá số

> **Thời gian chạy:** **`0,26 s`** vét cạn toàn bộ **`518.400`** lá số (`60` Hoa Giáp × `12` tháng × `30` ngày × `12` giờ × `2` giới).
> **Đối chứng trực tiếp `cast_la_so()`:** **`120`** lá số phân tầng (đủ `60` Hoa Giáp × `2` giới) — **`0` sai lệch** (`mismatches = 0`).
> **Số liệu gốc:** [`so-lieu-dot-88-vcd-tuan-triet-518k.json`](so-lieu-dot-88-vcd-tuan-triet-518k.json) · **Kịch bản:** [`kiem_chung_dot_88_vcd_tuan_triet_518k.py`](../../scripts/tu_vi_lab/kiem_chung_dot_88_vcd_tuan_triet_518k.py).
> **Tinh thần đọc cổ tịch:** *Mọi con số là tỷ lệ nền (`base rate` — tần suất xuất hiện thuần do quy luật an sao) trên không gian lá số hợp lệ, dùng để đọc kinh nghiệm cổ nhân đúng bối cảnh xác suất, không phán đoán số phận.*

---

## 1. Phân bố *Vô Chính Diệu* (`VCD`) và định lý theo vị trí *Tử Vi*

Số cung trống chính tinh (`VCD`) trong một lá số **chỉ phụ thuộc vị trí sao `Tử Vi`** (`0..11`), chỉ nhận đúng **`3` giá trị chẵn `{0, 2, 4}`**:

| Nhóm vị trí `Tử Vi` | Số cung `VCD` | Chi trống chính tinh | Số lá số (`518.400`) | Tỷ lệ |
| :--- | :---: | :--- | :---: | :---: |
| **`Dần`, `Thân`** (`2` cung) | **`0`** | *(không có)* | `89.856` | **`17,3333%`** |
| `Tý` (`Sửu, Mão`), `Sửu` (`Dần, Hợi`), `Mão` (`Thân, Dậu`), `Thìn` (`Mùi, Dậu`), `Ngọ` (`Mùi, Dậu`), `Mùi` (`Tỵ, Thân`), `Dậu` (`Dần, Mão`), `Tuất` (`Sửu, Mão`) (`8` cung) | **`2`** | `2` chi cố định | `342.144` | **`66,0000%`** |
| **`Tỵ`, `Hợi`** (`2` cung) | **`4`** | `Tỵ`: `Ngọ, Mùi, Thân, Tuất` · `Hợi`: `Tý, Sửu, Dần, Thìn` | `86.400` | **`16,6667%`** (đúng `1/6`) |

- **Lệch Cục nhẹ ở `Dần/Thân`:** `89.856 / 518.400 = 17,3333%`, cao hơn kỳ vọng đều `1/6 = 16,6667%` đúng `+3.456` lá số (hệ quả phép chia `Cục 2, 3, 4, 5, 6`).
- **Tỷ lệ nền `VCD` ở các cung trọng yếu:** `Mệnh`, `Phu Thê`, `Tài Bạch`, `Quan Lộc` và cung `Thân` đều có đúng **`85.824 / 518.400 = 16,5556%`** (thấp hơn `1/6` đúng `-576` lá số).
- **`Mệnh` và `Thân` đồng thời `VCD`:** **`26.208 / 518.400 = 5,0556%`** (~1/20 lá số).

---

## 2. *Mượn sao đối cung* ở `Mệnh VCD` (`n = 85.824`): biên độ lệch `22,48` điểm phần trăm giữa `3` bảng độ sáng

Khi cung `Mệnh` trống chính tinh, chỉ có đúng **`12` cặp chính tinh đối cung** có thể mượn:
- **Cao nhất (`7.488` lá mỗi cặp, `8,7248%` của `Mệnh VCD`):** `Thái Dương + Thái Âm`, `Cự Môn + Thiên Cơ`.
- **Trung bình (`7.200` lá mỗi cặp, `8,3893%` — `8` cặp):** `Thiên Cơ + Thái Âm`, `Cự Môn + Thái Dương`, `Thiên Lương + Thiên Đồng`, `Tham Lang + Vũ Khúc`, `Thiên Đồng + Thái Âm`, `Liêm Trinh + Tham Lang`, `Thiên Cơ + Thiên Lương`, `Tham Lang + Tử Vi`.
- **Thấp nhất (`6.624` lá mỗi cặp, `7,7181%` — `2` cặp):** `Cự Môn + Thiên Đồng`, `Thiên Lương + Thái Dương`.

Chênh lệch khi chấm độ sáng cặp sao mượn giữa **`3` sách** (`BRIGHT_LEVELS` = `miếu/vượng/đắc/lợi`; `DIM_LEVELS` = `hãm/bất đắc/lạc`). Theo ghi chú gốc `do_sang_trung_chau.json:8` (trang tệp 31: *"bình tốt hơn nhàn, cả hai ảnh hưởng không lớn"*), mức **`nhàn`** được xếp chung nhóm trung tính với `bình` (không gán là *"sao yếu"*); dòng cuối ghi thêm độ nhạy nếu coi `nhàn` là yếu (giống cách đọc *"cung nhàn"* trong một số đoạn *Toàn Thư* Q2):

| Bảng độ sáng | Cả `2` sao sáng (`all_bright`) | Có ít nhất `1` sao yếu (`any_dim`) | Pha bình/nhàn/hỗn hợp (`mixed_or_binh`) |
| :--- | :---: | :---: | :---: |
| **`Toàn Thư Hán`** (`do_sang_toan_thu_zh.json`) | `54.432` (**`63,4228%`**) | `29.376` (`34,2282%`) | `2.016` (`2,3490%`) |
| **`Tân Biên`** (`do_sang_tan_bien.json`) | `52.704` (**`61,4094%`**) | `33.120` (`38,5906%`) | `0` (`0,0000%`) |
| **`Trung Châu`** (`nhàn` xếp trung tính — chuẩn tr.31) | `35.136` (**`40,9396%`**) | **`25.056` (`29,1946%`)** | **`25.632` (`29,8658%`)** |
| *Độ nhạy `Trung Châu` nếu coi `nhàn` là yếu* | `35.136` (`40,9396%`) | *`38.016` (`44,2953%`)* | *`12.672` (`14,7651%`)* |

> **Kết luận thực chứng:** Cùng một lá số `Mệnh VCD`, nhãn *"được cặp sao đối cung sáng chiếu"* dao động **`63,42%` (*Toàn Thư Hán*) xuống `40,94%` (*Trung Châu*)** — chênh **`22,48` điểm phần trăm** thuần túy do khác bảng độ sáng. Riêng quy ước xếp mức **`nhàn`** làm đổi **`12.960` lá (`15,1007%` của `Mệnh VCD`)**, đảo ngược thứ hạng `any_dim` của *Trung Châu* từ **thấp nhất (`29,1946%`)** thành **cao nhất (`44,2953%`)**. Vì vậy, mọi nhận định *"đắc sáng / yếu đối cung"* cần nêu rõ cả tên sách lẫn cách xếp mức `nhàn`.

---

## 3. Định lý *Tuần Không*, *Triệt Không* và *Tam/Tứ Không* (`sao_q3.py`)

Cả `Tuần` lẫn `Triệt` đều phân hoạch `12` chi thành đúng **`6` cặp liền kề** `(Tý-Sửu, Dần-Mão, Thìn-Tỵ, Ngọ-Mùi, Thân-Dậu, Tuất-Hợi)`, nên **giao nhau chỉ có thể là `0` hoặc `2` chi — không bao giờ giao đúng `1` chi (`0 / 60` năm)**:

- **`Tuần` (`tuan`):** phủ đều cả `6` cặp, mỗi cặp đúng `10 / 60` năm.
- **`Triệt` (`triet`):** **`Tuất–Hợi` không bao giờ gặp `Triệt` (`0 / 60` năm, `0 / 518.400` lá số)**; `5` cặp còn lại mỗi cặp đúng `12 / 60` năm.
- **`Tuần == Triệt` (đồng cung `2` chi):** **`50` năm tách rời, đúng `10 / 60` năm trùng khít** (`Giáp Tuất`, `Kỷ Mão` ở `Thân-Dậu`; `Ất Dậu`, `Canh Dần` ở `Ngọ-Mùi`; `Bính Thân`, `Tân Sửu` ở `Thìn-Tỵ`; `Đinh Mùi`, `Nhâm Tý` ở `Dần-Mão`; `Mậu Ngọ`, `Quý Hợi` ở `Tý-Sửu`).

**Tỷ lệ nền trên `518.400` lá số (`Mệnh` và `Mệnh VCD`):**

| Tổ hợp tại cung `Mệnh` | Số lá (`518.400`) | Tỷ lệ toàn cục | Tỷ lệ trong `Mệnh VCD` (`85.824`) |
| :--- | :---: | :---: | :---: |
| `Mệnh` gặp `Tuần` | `86.400` | `16,6667%` | — |
| `Mệnh` gặp `Triệt` | `86.400` | `16,6667%` | — |
| `Mệnh` gặp **cả** `Tuần + Triệt` | `14.400` | `2,7778%` | — |
| `Mệnh` gặp `Tuần` **hoặc** `Triệt` | `158.400` | **`30,5556%`** (~3/10) | — |
| `Mệnh VCD` + `Tuần` | `14.304` | `2,7593%` | `16,6667%` |
| `Mệnh VCD` + `Triệt` | `14.688` | `2,8333%` | `17,1141%` |
| `Mệnh VCD` + `Tuần` **hoặc** `Triệt` | `26.544` | `5,1204%` | **`30,9284%`** (~3/10) |
| `Mệnh VCD` + `Tuần + Triệt` | `2.448` | `0,4722%` | `2,8523%` |
| `Mệnh VCD` + `Địa Không` | `7.152` | `1,3796%` | `8,3333%` |
| `Mệnh VCD` + `Thiên Không` | `7.152` | `1,3796%` | `8,3333%` |
| **Tam Không A:** `Mệnh VCD` + `Tuần + Triệt + Địa Không` | **`204`** | **`0,0394%`** (~1/2.541) | `0,2377%` |
| **Tam Không B:** `Mệnh VCD` + `Tuần + Triệt + Thiên Không` | **`48`** | **`0,0093%`** (đúng 1/10.800) | `0,0559%` |
| **Tứ Không:** `Mệnh VCD` + `Tuần + Triệt + Địa Không + Thiên Không` | **`4`** | **`0,0008%`** (đúng 1/129.600) | `0,0047%` |

> **Định lý duy nhất của `Thiên Không` trong `Tuần == Triệt`:** Trong `10` năm `Tuần == Triệt`, **duy nhất năm `Quý Hợi`** (`Tuần = Triệt = Tý–Sửu`, `Thiên Không = Hợi + 1 = Tý`) đưa `Thiên Không` rơi vào trong cặp `Tuần–Triệt`. Đó là lý do `Tam Không B` chỉ có đúng `48` lá và `Tứ Không` chỉ có đúng `4` lá trên toàn không gian `518.400`. *(Ghi chú: trong cổ tịch cũng có cách hiểu "Tam Không" khác nhau theo phái — phép đo ở đây kiểm rõ từng định nghĩa hiển minh.)*

---

## 4. Bất biến `sao_q3` và kiểm toán độ phủ ánh xạ `la_so_input_builder.py`

1. **`Lộc Tồn` (và gốc vòng `Bác Sĩ`):** trong `60` Hoa Giáp, **không bao giờ** đóng ở `4` cung tứ mộ **`Sửu, Thìn, Mùi, Tuất` (`0 / 60` năm)**; ngược lại đóng gấp đôi ở **`Tỵ`** (`12 / 60` — `Bính, Mậu`) và **`Ngọ`** (`12 / 60` — `Đinh, Kỷ`); `6` cung `Tý, Dần, Mão, Thân, Dậu, Hợi` đều `6 / 60`.
2. **`Giải Thần` == `Phượng Các` trên `60 / 60` năm (`100%` trùng vị trí):** theo nguyên văn *Toàn Thư* Q2 (từ `Tuất` khởi `Tý` nghịch theo chi năm).
3. **`Thiên Đức − Nguyệt Đức ≡ 4 (mod 12)` trên `60 / 60` năm:** luôn tạo góc tam hợp cố định trong bảng đang dùng ở `sao_q3.py`.
4. **Kiểm toán `5` sao `cast_la_so()["sao_le"]` chưa ánh xạ vào `la_so_input_builder.py`:** `Thiên La`, `Địa Võng`, `Đẩu Quân`, `Địa Giải`, `Văn Tinh`. Kết quả quét toàn bộ `data/tu_vi/**/*.json` (trừ `oracle_cards/`): có nhắc trong văn xuôi (`1–5` tệp: `Thiên La: 5`, `Địa Võng: 5`, `Văn Tinh: 4`, `Đẩu Quân: 2`, `Địa Giải: 1`), nhưng **`0 / 5` xuất hiện trong `match_rule`** — tức **không gây rơi luật ngầm trên đường chạy khách** (khác với lỗi `thien_quy` đã vá ở `#451`).

---

## 5. Giới hạn phép kiểm

- Nghiên cứu kiểm chứng công thức **đang chạy trong kho mã** (`an_sao.py`, `sao_q3.py`, `la_so_input_builder.py`) và `3` bảng độ sáng `data/tu_vi/do_sang_*.json`; chưa đối chiếu biến thể `Triệt` theo phái khác nếu có sách tách `Tuần`/`Triệt` không theo `6` cặp liền kề.
- Bảng `hinh` trong `do_sang_toan_thu_zh.json` có `162/168` ô (`6` ô trống và `1` ô lặp `Phá Quân` tại `Mùi`), nhưng **không ảnh hưởng** `24` ô cặp sao mượn của `Mệnh VCD` (`0` lần tra `None` — đã kiểm cưỡng bức trong kịch bản); riêng mục lời văn `loi_quyen_2.lech_hinh` có ghi nhận bất đồng ở `Thái Âm` tại `Dần` (`4.320` lá) và `Thiên Lương` tại `Thân` (`3.456` lá).
- Không sửa bất kỳ tệp `engine/` hay `data/tu_vi/tan_bien_cung.json` nào (`26` luật `tuan_khong`/`triet_khong` giữ nguyên).

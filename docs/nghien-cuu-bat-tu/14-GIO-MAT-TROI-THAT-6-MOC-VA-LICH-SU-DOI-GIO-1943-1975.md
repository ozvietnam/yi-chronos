# Chuyên Khảo 14 — Giờ Mặt Trời Thật (6 mốc kinh độ Việt Nam, 525.600 phút năm 2027) & Lịch Sử Đổi Giờ 1943–1975

- **Mã thí nghiệm:** `TN34–TN35` · **Dữ liệu gốc:** `docs/nghien-cuu-bat-tu/so-lieu-dot-14.json` (`6.187 B`, SHA-256: `8e5e82dd23825951dbaf07c723e6b454944301cf247e060b3e70f7be38cd7021`)
- **Phạm vi:** `0` dữ liệu cá nhân, `0` gọi mô hình ngôn ngữ lớn trả phí, tái lập 100% từ mã nguồn thiên văn và bảng múi giờ công cộng của YI-Chronos (`core/true_solar_time.py`, `core/doi_gio.py`).

## Tóm tắt kết quả cốt lõi

1. **Giờ Mặt Trời Thật không phải chuyện "chỉnh vài phút cho đẹp":** trong năm 2027 (`525.600` phút), riêng **Phương trình thời gian** (độ lệch do quỹ đạo elip và độ nghiêng trục Trái Đất) dao động từ **`-14,60` phút** (`2027-02-13`) đến **`+16,45` phút** (`2027-10-30`), đủ làm **`6,03%`** số phút trong năm ngay tại kinh tuyến chuẩn `105°E` đổi canh giờ. Tại **Phú Yên** (`109,30°E`), độ lệch tổng hợp lên tới **`+34` phút**, khiến **`14,34%`** số phút trong năm đổi Chi giờ và **`1,20%`** số phút đổi ranh ngày dương/mốc `23:00` Tý sớm.
2. **Tại thời điểm Lập Xuân Đinh Mùi (`2027-02-04 08:45:59`), cả `6/6` mốc Việt Nam đều giữ nguyên giờ Thìn:** do Phương trình thời gian đầu tháng 2 âm mạnh (`-14,08` phút), giờ Mặt Trời thật lùi lại ở hầu hết các tỉnh (chỉ cộng `+3` phút ở Phú Yên → `08:48:59`, vẫn cách ranh giờ Tỵ `09:00` đúng `11` phút).
3. **Lịch sử đổi giờ Việt Nam `1943–1975` (`12.053` ngày) tạo sai số lớn gấp nhiều lần kinh độ:** ở **miền Nam**, **`9.630/12.053` (`79,90%`)** số ngày đồng hồ pháp định chạy sớm `+1` hoặc `+2` tiếng (nếu quên quy đổi, trung bình **`40,66%`** khung giờ bị lệch `1` cung canh); ở **miền Bắc**, **`3.715/12.053` (`30,82%`)** số ngày chạy sớm (`16,12%` khung giờ bị lệch). Có **`5.915` ngày (`49,07%`)** hai miền dùng múi giờ khác nhau, và **`636` ngày (`5,28%`)** ở miền Nam sổ múi giờ quốc tế khác với bảng sách cổ.

---

## Thí nghiệm `TN34` — Giờ Mặt Trời Thật trên `525.600` phút năm 2027

### 1) Độ lệch Phương trình thời gian & kiểm chứng sai số xấp xỉ
- Công thức xấp xỉ 3 số hạng trong hệ thống (`core/true_solar_time.py`):
  - Cực tiểu năm 2027: **`-14,60` phút** (`2027-02-13`).
  - Cực đại năm 2027: **`+16,45` phút** (`2027-10-30`).
  - Đúng ngày Lập Xuân (`2027-02-04`): **`-14,08` phút**.
  - Đúng Mùng 1 Tết (`2027-02-06`): **`-14,28` phút**.
- So với công thức chuẩn NOAA/Meeus (5 số hạng):
  - Sai lệch tuyệt đối trung bình cả năm: **`0,45` phút**.
  - Sai lệch tuyệt đối tối đa: **`1,16` phút** (`2027-12-27`).
  - Ý nghĩa thực tiễn: đủ tin cậy cho đại đa số giờ sinh (canh `120` phút), nhưng với trường hợp sinh sát ranh `±1–2` phút, hệ thống cần nhắc người dùng kiểm tra sai số đồng hồ và ghi chú ranh giờ kép.

### 2) Bảng đối chiếu 6 mốc kinh độ dọc Việt Nam (đã kiểm chéo vòng lặp từng phút ở `6/6` mốc)

| Địa danh | Kinh độ (°E) | Lệch kinh độ (phút) | Biên độ tổng (phút) | Trung bình `∣lệch∣` (phút) | Đổi Chi giờ (phút / `%`) | Đổi ranh `00:00` / `23:00` (`%`) | Lập Xuân `08:45:59` → TST | Đổi sang Tỵ? |
|---|---:|---:|---:|---:|---:|---:|---:|:---:|
| Điện Biên | `103,02` | `-7,92` | `-23 .. +9` | `10,21` | `44.700` (`8,50%`) | `3.725` (`0,71%`) | `08:23:59` (`-22p`) | Không |
| Kinh tuyến chuẩn `105°E` | `105,00` | `0,00` | `-15 .. +16` | `7,24` | `31.692` (`6,03%`) | `2.641` (`0,50%`) | `08:31:59` (`-14p`) | Không |
| Hà Nội | `105,85` | `+3,40` | `-11 .. +20` | `7,53` | `32.964` (`6,27%`) | `2.747` (`0,52%`) | `08:34:59` (`-11p`) | Không |
| TP.HCM | `106,70` | `+6,80` | `-8 .. +23` | `8,86` | `38.796` (`7,38%`) | `3.233` (`0,62%`) | `08:38:59` (`-7p`) | Không |
| Đà Nẵng | `108,22` | `+12,88` | `-2 .. +29` | `13,09` | `57.336` (`10,91%`) | `4.778` (`0,91%`) | `08:44:59` (`-1p`) | Không |
| Phú Yên | `109,30` | `+17,20` | `+3 .. +34` | `17,21` | `75.372` (`14,34%`) | `6.281` (`1,20%`) | `08:48:59` (`+3p`) | Không |

*(Ghi chú: trong cả `6/6` mốc, vòng lặp đối chiếu trực tiếp đủ `1.440` phút ở ngày cực tiểu và ngày cực đại đều khớp chính xác công thức ranh canh giờ — `minute_loop_cross_check_ok = true`. Ở Mùng 1 Tết `2027-02-06`, độ lệch tổng hợp lần lượt là `-22`, `-14`, `-11`, `-7`, `-1`, `+3` phút.)*

---

## Thí nghiệm `TN35` — Lịch sử đổi giờ Việt Nam `1943–1975` (`12.053` ngày)

| Chỉ tiêu (`1943-01-01..1975-12-31`) | Miền Bắc | Miền Nam |
|---|---:|---:|
| Ngày giữ đúng `UTC+7` (`tru = 0`) | `8.338` | `2.423` |
| Ngày chạy sớm `+1` tiếng (`tru = 1`) | `3.544` | `9.459` |
| Ngày chạy sớm `+2` tiếng (`tru = 2`) | `171` | `171` |
| Tổng ngày bị ảnh hưởng (`tru ≥ 1`) | **`3.715` (`30,82%`)** | **`9.630` (`79,90%`)** |
| Ngày chưa chắc chắn (đa khả năng: vùng Pháp/kháng chiến, mốc chuyển tiếp, hoặc sổ múi giờ quốc tế vs sách cổ) | `3.364` (`27,91%`) | `3.376` (`28,01%`) |
| Tỷ lệ khung giờ bị lệch 1 cung nếu quên lùi giờ | **`16,12%`** | **`40,66%`** |

- **Hai miền khác nhau về múi giờ:** **`5.915 / 12.053` ngày (`49,07%`)**, tập trung từ giai đoạn `1954–1975` — chứng minh việc hỏi tỉnh sinh (miền Bắc hay miền Nam theo vĩ tuyến 17) là bắt buộc cho mọi hồ sơ `1943–1975`.
- **Cấu trúc các ngày chưa chắc chắn (`not chac`):** `2.740` ngày phân vùng Pháp kiểm soát vs kháng chiến (`1947-04-01..1954-09-30`), cộng `31` ngày chưa rõ mốc chuyển tiếp miền Bắc (`10/1954`), và `636` ngày (`17 + 576 + 43 = 5,28%`) khác biệt giữa sổ múi giờ quốc tế với bảng sách cổ miền Nam (`3.364 = 17 + 576 + 2.740 + 31`; `3.376 = 17 + 576 + 2.740 + 43`).
- **Mâu thuẫn giữa sổ múi giờ quốc tế và bảng sách cổ (*Tử Vi Hàm Số* / Vô Long) ở miền Nam:** **`636 / 12.053` ngày (`5,28%`)** — chứng minh thiết kế ghi rõ `khac` để đối chiếu song song hai giờ (thay vì đoán một) là quyết định đúng đắn về mặt phương pháp.

---

## Bảng phân loại 3 cột

| 1. Đã chứng minh chắc chắn | 2. Giả thuyết mở đợt sau (kèm điều kiện bác bỏ) | 3. Ngộ nhận cần tránh |
|---|---|---|
| Phương trình thời gian tại Việt Nam năm 2027 lệch `-14,60..+16,45` phút, làm `6,03%` số phút ở `105°E` và `14,34%` ở Phú Yên đổi Chi giờ. | Đo thực nghiệm xem công thức NOAA/Meeus thay cho xấp xỉ 3 số hạng có cải thiện đáng kể tỷ lệ phân loại giờ ranh `< 2` phút (bác bỏ nếu tỷ lệ đổi Chi giờ toàn năm khác `< 0,05%`). | Cho rằng dùng chung giờ đồng hồ `UTC+7` cho cả Điện Biên lẫn Phú Yên không ảnh hưởng Chi giờ (thực tế biên độ tối đa chênh nhau tới **`25,12` phút** kinh độ). |
| Lập Xuân `2027-02-04 08:45:59` giữ nguyên giờ Thìn ở cả `6/6` mốc kinh độ Việt Nam. | Đánh giá ảnh hưởng đồng hồ địa phương trên bảng các năm có Lập Xuân rơi sát phút `:50–:59` của giờ lẻ (`2020–2050`). | Tưởng rằng Lập Xuân 2027 rơi vào giờ Tỵ ở miền Trung/Nam Trung Bộ (thực tế `EoT = -14,08` phút kéo lùi về `08:44:59` ở Đà Nẵng và `08:48:59` ở Phú Yên). |
| `1943–1975`: miền Nam có `79,90%` ngày chạy sớm (quên lùi làm lệch `40,66%` khung giờ), `49,07%` ngày hai miền khác giờ, `5,28%` ngày sổ múi giờ quốc tế khác sách cổ. | Không mở thêm giả thuyết dữ liệu cá nhân; tiếp tục giữ bắt buộc lớp quy đổi giờ lịch sử `ADR-0040` ở mọi cổng lập lá. | Coi mọi ngày sinh `1943–1975` dùng thẳng giờ trên giấy là chính xác, hoặc tự ý chọn 1 nguồn duy nhất trong `5,28%` ngày còn bất đồng giữa sổ múi giờ quốc tế và sách cổ. |

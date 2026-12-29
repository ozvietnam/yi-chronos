# Báo Cáo Thực Chứng Đợt 3 & Tổng Kết Toàn Sứ Mệnh Viện Tử Vi (`yi-tu-vi`)

> **Pháp y `114` lá số cổ *Toàn Thư* Quyển 4 · Phả hệ văn bản 600 năm (*Đạo Tạng* `1445` → Cuối Minh `1568+` → Hiện đại) · Động lực học `Vận Hạn` (`120.000` nhân-năm) · Kiểm định mù đôi ngoài tập mẫu `W2-07`**
>
> - **Mã nguồn tái lập:** [`scripts/tu_vi_lab/kiem_chung_dot_3.py`](../../scripts/tu_vi_lab/kiem_chung_dot_3.py) (`SEED = 20261230`, `8.82s`, `EXIT=0`)
> - **Dữ liệu số gốc:** [`docs/nghien-cuu-tu-vi/so-lieu-dot-3.json`](so-lieu-dot-3.json)
> - **Kiểm thử tự động Đợt 1–3:** `32/32 passed in 6.23s` (`EXIT=0`) — [`test_kiem_chung_dot_1.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_1.py), [`test_kiem_chung_dot_2.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_2.py), [`test_kiem_chung_dot_3.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_3.py)
> - **Ranh giới dữ liệu:** `0` dữ liệu khách hàng đời tư OZ, `0` khóa bí mật, `0` tệp ngoài 3 thư mục nghiên cứu được chạm.

---

## 0. Tóm Tắt Điều Hành (`<= 30 giây` cho CEO Anh Thắng)

**Câu trả lời cuối cùng của sứ mệnh `/goal` — sự thật về "vì sao Tử Vi trông như toán học chặt chẽ và đoán rất trúng":**

Tử Vi **CÓ** một lõi toán học đồng hồ lịch pháp và đại số tổ hợp cực kỳ tinh xảo (`456.192` khuôn lá, hiệu suất mã hóa `98.66%` Shannon, nhảy vọt `264.0×` độ phân giải so với hệ 18 Phi Tinh *Đạo Tạng* `1445 CE`), **CỘNG** với bộ 14 hình mẫu tâm lý có độ đặc hiệu ngôn ngữ cao (`81.56%` so với ngẫu nhiên `7.14%`). **NHƯNG** khi tháo rời thiên kiến chọn lá (*cherry-picking*), lỗi chép mộc bản, hiệu ứng Barnum (*hiệu ứng tả chung ai nghe cũng thấy đúng mình* — `48.70%` lá tĩnh và `71.77%` năm động báo động kép cùng tốt lẫn xấu), và đưa ra **kiểm định mù đôi ngoài tập mẫu** (*double-blind out-of-sample* — chấm điểm trước khi mở nhãn kết cục thật), **không có bất kỳ phép thử dự đoán định mệnh nào vượt qua ngưỡng ý nghĩa thống kê sau hiệu chỉnh đa giả thuyết (`0/6` phép thử `p_Bonf < 0.01`)**.

### Sơ Đồ Tổng Hợp Kiến Trúc Sự Thật Của Tử Vi (`Đợt 1–3`)

```mermaid
flowchart LR
    A["Đầu vào lịch pháp<br/>Lệch giờ Mặt Trời tới 31.53%<br/>Lệch VN/TQ 3.63% ngày"] --> B["Đại số mô-đun 5 tầng<br/>CHẮC: 456.192 cấu hình<br/>18.73 bits (98.66% Shannon)"]
    B --> C["Đa phái & Độ sáng<br/>Lệch sách: TT-TB 33.5%–36.4%<br/>14–15 đảo ngược Sáng-Hãm"]
    B --> D["Động lực học Vận Hạn<br/>100% lá có Tự Hóa<br/>71.77% năm Báo động kép"]
    B --> E["Độ đặc hiệu văn bản<br/>CHẮC: 81.56% TF-IDF<br/>14 hình mẫu riêng biệt"]
    C --> F["Ảo giác chính xác cao<br/>Tự hợp lý hóa hậu nghiệm<br/>1h sai đổi 97.67% cách cục"]
    D --> F
    E --> F
    F --> G["Kiểm định mù đôi W2-07<br/>BÁC BỎ: 0/6 đạt p_Bonf < 0.01<br/>Năm biến cố thật: p = 0.6907"]
```

### Bảng Đèn 3 Màu Tổng Kết 11 Thí Nghiệm Thực Chứng (`TN1–TN11`)

| Đợt | Thí nghiệm | Kết quả lõi đo được | Phán quyết |
|---|---|---|---|
| **Đợt 1** | `TN1` Đại số `Tử Vi(d,c)` & `144` khuôn | Công thức đóng khớp `150/150`; lệch phân phối `2.4286×` làm méo `21/134` cách cục `≥20%` | 🟢 **CHẮC** (Toán học nội tại) |
| **Đợt 1** | `TN2` Độ sáng `161` ô × `20.000` hoán vị | `Toàn Thư ↔ Tân Biên` chỉ khớp `54/161` (`33.54%`); bác bỏ Ngũ hành/góc chiếu/gương Dần-Thân | 🔴 **BÁC BỎ** (Công thức vật lý độ sáng) |
| **Đợt 1** | `TN3` Đồ thị `Tứ Hóa` & `Hóa Khoa` | Chuỗi `Lộc–Quyền` chặt (`p = 0.00018`); `Hóa Khoa` trượt cả `6` giả thuyết đại số | 🟡 **MỞ / BÁC BỎ** (Khoa là ghép quy ước) |
| **Đợt 2** | `TN4` Công thức đóng `Cục` & `Shannon` | `Cục` khớp `120/120`; `456.192/518.400` khuôn (`18.7286 bits`, `98.66%` hiệu suất) | 🟢 **CHẮC** (Kiến trúc mã hóa) |
| **Đợt 2** | `TN5` Thiên văn NASA `de440s.bsp` (`55.152` ngày) | `7/7` hành tinh trượt `Tử Vi(d,c)` (`R² ≤ 0.00022`, `p_Bonf = 1.00`); giờ thật TP.HCM lệch `31.53%` | 🔴 **BÁC BỎ** (Liên hệ thiên văn trực tiếp) |
| **Đợt 2** | `TN6` Cấu trúc ẩn `SVD` độ sáng & Đằng Sơn | Bảo tồn `SVD Rank-2` (`61.4%–66.3%`) + đối xung `+6`; bác bỏ bộ ba sinh của Đằng Sơn | 🟡 **ĐA PHÁI** (Cấu trúc thẩm mỹ cổ) |
| **Đợt 2** | `TN7` Ngữ nghĩa `TF-IDF` & Hủy hoại `+1h` | Phân biệt `14` sao đạt `81.56%`; lệch `1h` phá `97.67%` cách cục nhưng vẫn bắn `2.962` cách giả | 🟢 **CHẮC** (Giải thích cơ chế ảo giác) |
| **Đợt 3** | `TN8` Pháp y `114` lá cổ *Toàn Thư* Q4 | `19/113` (`16.81%`) lỗi cấu trúc; `21/34` sai năm sinh + `1` hư cấu (*Điêu Thuyền*); mốc `≥ 1568 CE`; nhóm Phú Quý được tô hồng (`z = +4.258`, `p = 0.0001`) | 🔴 **BÁC BỎ** (Huyền thoại Trần Đoàn & độ sạch Q4) |
| **Đợt 3** | `TN9` Phả hệ văn bản `600` năm (`1445 → nay`) | *Đạo Tạng 1445*: `0/8` chính tinh cốt lõi, `0` Cục, `0` Tứ Hóa; nhảy `+7.9737 bits` (`264×`) thế kỷ 16; `4` bảng độ sáng tách `2` cụm | 🟢 **CHẮC** (Lịch sử tiến hóa thuật toán) |
| **Đợt 3** | `TN10` Động lực học `Vận Hạn` (`120.000` nhân-năm) | Lệch `1h` đổi Cục `50%` & Đại Vận tuổi 35 `90%`; `100%` lá có `Tự Hóa`; `71.77%` năm báo động kép; `100%` thập kỷ có cảnh báo | 🟢 **CHẮC** (Chứng minh Barnum thời gian) |
| **Đợt 3** | `TN11` Kiểm định mù đôi `W2-07` ngoài tập mẫu | `0/6` phép thử ngoài tập đạt `p_Bonf < 0.01`; năm thảm kịch thật có điểm hung thấp hơn `10` năm trước (`diff = -0.125`, `p = 0.6907`) | 🔴 **BÁC BỎ** (Năng lực tiên tri định mệnh) |

---

## 1. Thí Nghiệm 8 (`TN8`) — Giải Phẫu Pháp Y `114` Lá Số Mẫu Cổ *Toàn Thư* Quyển 4

### 1.1. Lỗi In Mộc Bản & Đối Chiếu OCR `14` Chính Tinh
Trên `114` lá số mẫu trong `data/tu_dien_co_nguon/la_so_mau_toan_thu_quyen4.json` kết hợp bảng nhận dạng ký tự quang học (`OCR` — đọc ảnh 12 ô) `la_so_mau_12_o_toan_thu_quyen4.json`:

| Chỉ số pháp y cấu trúc | Số đo thật | Diễn giải |
|---|---:|---|
| Tổng số lá số mẫu trong *Toàn Thư* Q4 | `114` | `1` lá khuyết dòng sinh (`#59`: `□未年九月□`), `113` lá đủ dữ kiện |
| Lá bị ghi chú phân xử lỗi (`phan_xu`) | `13 / 113` | `4` nhãn Cục **phi vật lý** (`木二局` ở `#2` Tử Lộ; `水三局` ở `#38` Chu Bột, `#96` Kỵ Thái Giám, `#102` Nạp Túc) + `9` lá lệch nhãn Cục hoặc sai dòng sinh |
| Lá vẽ lệch vị trí `Tử Vi` so với ngày sinh in (`lech_ngay`) | `6 / 113` | `#3` Nhan Hồi, `#5` Đoan Mộc Tứ, `#19` Trương Lương, `#73` Ân Luân, `#77` Hàng Khoan, `#98` Hồ Tổng Chế |
| **Tổng lá có lỗi cấu trúc (Cục / dòng sinh / ngày vẽ)** | **`19 / 113` (`16.81%`)** | Gần 1/6 tập mẫu "kinh điển" tự mâu thuẫn toán học ngay trong bản in gốc |
| Khớp `OCR 14 chính tinh` theo `dòng sinh tính lại` | `1.028 / 1.166` (`88.16%`) | `95` lá khớp `100%` các sao đọc được |
| Khớp `OCR 14 chính tinh` theo `cuc_in` | `1.012 / 1.123` (`90.12%`) | Loại trừ `4` lá có Cục phi vật lý |
| Khớp `OCR 14 chính tinh` theo **`Tử Vi vẽ trên hình`** | **`1.088 / 1.098` (`99.09%`)** | `97` lá khớp `100%` — chứng tỏ thợ khắc gỗ chép sai chữ dòng sinh/nhãn Cục nhiều hơn là vẽ sai sao vòng Tử Vi |

### 1.2. Kiểm Toán Niên Đại Lịch Sử (*terminus post quem* — mốc sớm nhất có thể biên soạn)
Đối chiếu `34` nhân vật xác định danh tính rõ trong `114` lá Q4 với **Chính Sử (*Nhị Thập Tứ Sử*)**:
- **Khớp chính xác Can-Chi năm sinh:** `5` nhân vật — nổi bật là cụm đại thần giữa–cuối nhà Minh: **`#87` Nghiêm Giới Khê (Nghiêm Tung, `1480 Canh Tý 1/22`)**, **`#90` Đàm Nhị Hoa (Đàm Luận, `1520 Canh Thìn`)**, **`#92` Bùi Ứng Chương (`1537 Đinh Dậu`, đậu Tiến sĩ năm `1568`, làm Thượng thư thập niên `1580–1590`)**, cùng `#56` Quách Tử Nghị (`697 Đinh Dậu`) và `#111` Gia Cát Lượng (`181 Tân Dậu`).
- **Khớp năm nhưng sai tháng/ngày so với sử liệu:** `3` nhân vật — `#1` **Khổng Tử** (`551 TCN Canh Tuất`; *Sử Ký / Công Dương / Cốc Lương* chép tháng 8 hoặc 10 ngày 21/27, Q4 in `11/01`!), `#3` Nhan Hồi, `#66` Lý Tự Nguyên (*Cựu Ngũ Đại Sử* chép `9/9`, Q4 in `9/5`).
- **Sai hẳn Can-Chi năm sinh so với Chính Sử:** **`21 / 34` nhân vật** — điển hình: `#18` Hạng Vũ (sử `232 TCN Kỷ Tỵ` vs Q4 `Đinh Mão`), `#20` Hàn Tín (`Canh Ngọ` vs `Giáp Tuất`), `#19` Trương Lương (`Tân Mùi` vs `Giáp Ngọ`), `#49` **Hán Quang Vũ Lưu Tú** (*Hậu Hán Thư* chép `5 TCN Ất Mão 12/6` vs Q4 `Bính Thìn 6/1`), `#50` Vương Mãng (`Bính Tý` vs `Giáp Thân`), `#51` Dương Quý Phi (`Kỷ Mùi` vs `Giáp Tý`), `#58` Lý Bạch (`Tân Sửu` vs `Bính Thìn`), `#69` Triệu Phổ (`Nhâm Ngọ` vs `Nhâm Thìn`), `#71` **Bạch Cư Dị** (*tự chép `772 Nhâm Tý 1/20`* vs Q4 `Ất Hợi 3/27`), `#75` Lữ Mông Chính, `#95` Thường Ngộ Xuân (`Canh Ngọ` vs `Tân Mão`), `#109` Lữ Thái Hậu, `#114` An Lộc Sơn (`Quý Mão` vs `Kỷ Mùi`).
- **Nhân vật hư cấu tiểu thuyết:** **`1` nhân vật — `#110` Điêu Thuyền** (không tồn tại trong *Tam Quốc Chí*, là nhân vật sáng tác trong *Tam Quốc Diễn Nghĩa*, nhưng Q4 vẫn in đủ ngày giờ sinh `Nhâm Tuất 8/23 giờ Dần` như người thật!).
- **Chưa rõ năm sinh trong Chính Sử:** `4` nhân vật (`#11` Tôn Tẫn, `#21` Triệu Cao, `#46` Dương Quốc Trung, `#67` Bạch Khởi).

> **Kết luận niên đại:** *Toàn Thư* Quyển 4 **KHÔNG** thể được viết bởi Trần Đoàn (`871–989`, Bắc Tống). Sự hiện diện của Bùi Ứng Chương (Tiến sĩ `1568`) khóa cứng mốc **`terminus post quem >= 1568 CE`** (biên tập hoàn chỉnh vào cuối thời Minh Vạn Lịch, khoảng `1570–1590+`), đồng thời việc in sai `21/34` năm sinh cổ nhân và đưa cả nhân vật hư cấu Điêu Thuyền vào cho thấy phần lớn lá cổ đại là **lá số minh họa gán ghép hậu nghiệm** để khớp cách cục trong Quyển 1.

### 1.3. Kiểm Định `Monte Carlo 20.000` Phép Lấy Mẫu — Thiên Kiến Chọn/Tô Hồng Cách Cục
Dùng phương pháp `Monte Carlo` (rút mẫu mô phỏng ngẫu nhiên lặp lại nhiều lần từ `4.000` lá nền đại diện không gian `518.400` lá) đo điểm ròng **`Cát - Hung`** (`cach_cuc_toan_thu.json`):
- **Chuẩn nền `518.400` lá:** trung bình `2.2290 ± 1.8094` (độ lệch chuẩn mẫu `1.8094`).
- **Nhóm Phú Quý / Đắc Thế Q4 (`n = 101`):** trung bình **`3.0000`** (`3.1188` cát, `0.1188` hung) — **cao hơn nền `+0.7710`, `z = +4.258`, `p = 0.0001`** (`p-value` — xác suất ngẫu nhiên xảy ra nếu không có thiên kiến chọn lá).
- **Nhóm Bần Tiện / Yểu / Kỹ Nữ Q4 (`n = 7`):** trung bình `1.5714` (`1.8571` cát, `0.2857` hung) — thấp hơn nhóm Phú Quý `1.4286` điểm (`AUROC = 0.6754`, `p_one = 0.0446`, `p_two = 0.0953`).
- **Nhóm Tăng Đạo Q4 (`n = 5`):** trung bình `2.8000` (không thấp hơn nền).
- **Nhóm danh nhân sai năm sinh lịch sử (`n = 22`) vs khớp năm sinh (`n = 8`):** `3.0000` vs `2.2500` (`+0.7500`, `AUROC = 0.5994`, `p_one = 0.2177` — cùng xu hướng tô hồng nhưng cỡ mẫu nhóm khớp nhỏ nên chưa đạt ý nghĩa riêng).

---

## 2. Thí Nghiệm 9 (`TN9`) — Phả Hệ Văn Bản `600` Năm (`1445 → 1568+ → Hiện Đại`)

### 2.1. Bằng Chứng Hóa Thạch *Chính Thống Đạo Tạng* (`1445 CE`) & Bước Nhảy `264×` Thông Tin
Quét toàn văn `163.423` ký tự của `data/restored_books/dao-tang-tu-vi-dau-so/content.md` (*Chính Thống Đạo Tạng* thời Minh Anh Tông, sớm hơn *Toàn Thư* khoảng `125` năm):
- **Hệ thuật ngữ thực có:** Đầy đủ **`18/18` sao hệ `Chiếu Đởm Kinh` (18 Phi Tinh)** (ví dụ `紅鸞: 40`, `天庫: 30`, `紫微: 27`, `天虛: 27`, `天杖: 27`, `天貴: 26`, `天刃: 24`, `天哭: 24`, `天福: 22`, `天異: 22`, `天刑: 21`, `天印: 20`, `天壽: 20`, `天姚: 20`, `天祿: 18`) cùng thuật ngữ **Tử Bình Bát Tự** (`八字: 2`, `用神: 1`, `日主: 3`, `三合: 11`, `六合: 2`, `長生: 3`).
- **Những gì VẮNG MẶT TUYỆT ĐỐI (`0` lần xuất hiện, kiểm cả phồn thể lẫn giản thể):**
  - **`8/14` chính tinh cốt lõi hệ *Toàn Thư*:** `武曲 (0)`, `天同 (0)`, `廉貞 (0)`, `天府 (0)`, `貪狼 (0)`, `巨門 (0)`, `天相 (0)`, `天梁 (0)`.
  - **Cục Nạp Âm:** `水二局 (0)`, `木三局 (0)`, `金四局 (0)`, `土五局 (0)`, `火六局 (0)`, `納音/纳音 (0)`.
  - **Tứ Hóa:** `化祿/化禄 (0)`, `化權/化权 (0)`, `化科 (0)`, `化忌 (0)`.
- **Bước nhảy thông tin `Shannon entropy` (lượng thông tin phân biệt cấu hình, đo bằng bit):**

| Hệ thống lịch sử | Số cấu hình sao phân biệt | `Shannon entropy` (bits) | So sánh độ phân giải |
|---|---:|---:|---|
| `18 Phi Tinh` (*Đạo Tạng 1445* / `Chiếu Đởm Kinh` — không dùng ngày âm, không dùng Cục) | **`1.728`** (`12 × 12 × 12`) | **`10.75489`** | Gốc sơ khai thế kỷ 15 |
| `14 Chính Tinh + Phụ Tinh` (*Toàn Thư* cuối thế kỷ 16 — thêm `Tử Vi(ngày, Cục)`) | **`456.192`** | **`18.72861`** | **`+7.97372 bits` (`264.0×` chi tiết hơn)** |

> **Ý nghĩa lịch sử:** Hệ Tử Vi 14 chính tinh mà người Việt quen dùng **không hề rơi nguyên khối từ cổ đại**. Giữa năm `1445` và `1568`, các học giả cuối thời Minh đã tạo ra một bước tiến công nghệ tổ hợp (`264×`) bằng cách ghép phép chia lấy dư `Tử Vi(ngày âm, Cục Nạp Âm)` + cặp sao đối xứng `Thiên Phủ` + bảng `Tứ Hóa`.

### 2.2. Phả Hệ `26` Sách Tứ Hóa & `4` Bảng Độ Sáng
- **`26` sách Tứ Hóa (`tu_hoa_theo_sach.json`):** `22` sách chép trọn bảng + `4` sách nhắc lẻ. Trong `13` sách máy trích đủ cả `10` can, tách thành **`6` cụm truyền bản** tính theo `Hamming distance` (số ô lệch trên `40` ô `10 can × 4 hóa`):
  - `6` can **đồng thuận tuyệt đối** ở mọi sách: `Giáp, Ất, Bính, Đinh, Kỷ, Quý`.
  - `4` can **phân nhánh lịch sử**: `Mậu` (`2` dị bản: *Hữu Bật* vs *Thái Dương*), `Canh` (`3` dị bản: *Khoa=Thái Âm/Kỵ=Thiên Đồng* vs đảo ngược *Khoa=Thiên Đồng/Kỵ=Thái Âm* vs *Thiên Phủ*), `Tân` (`4` dị bản), `Nhâm` (`2` dị bản: *Tả Phù* `11` sách vs *Thiên Phủ* `10` sách).
  - Các cụm chính so với bảng mặc định `bang_may`: `3` sách lệch `0/40`; `3` sách lệch `1/40` (`Nhâm Khoa = Thiên Phủ`); `3` sách lệch `2/40` (đảo `Canh Khoa/Kỵ`); `2` sách lệch `3/40` (cả `Canh` lẫn `Nhâm`); `1` sách lệch `3/40` (*Tam Hợp Phái*: `Mậu/Canh/Nhâm`); `1` sách lệch `1/40` (*Tân Biên*: `Tân Quyền = Thiên Lương`).
- **Ma trận phả hệ `4` bảng Độ Sáng (`do_sang_4_book_phylogeny`):**

| Cặp sách so sánh | Ô chung | Khớp chính xác | Tỷ lệ | Đảo ngược Sáng ↔ Hãm | `Spearman ρ` (tương quan thứ hạng) |
|---|---:|---:|---:|---:|---:|
| **`Tân Biên` ↔ `Luận Giải Các Chính Tinh`** | `147` | **`146`** | **`99.32%`** | `1` | **`0.9769`** |
| **`Toàn Thư Hán` ↔ `Trung Châu`** | `162` | `102` | `62.96%` | `4` | `0.8590` |
| `Toàn Thư Hán` ↔ `Tân Biên` | `162` | `59` | `36.42%` | **`14`** | `0.6016` |
| `Trung Châu` ↔ `Tân Biên` | `168` | `61` | `36.31%` | `11` | `0.6274` |
| `Trung Châu` ↔ `Luận Giải Các Chính Tinh` | `147` | `52` | `35.37%` | `10` | `0.6011` |
| `Toàn Thư Hán` ↔ `Luận Giải Các Chính Tinh` | `141` | `46` | `32.62%` | **`15`** | `0.5363` |

*(Ghi chú kỹ thuật: `Toàn Thư` trong bảng trên nạp từ `hinh` có `162` ô; chênh `1` ô so với `161` ô đã chuẩn hóa ở Đợt 1 không làm thay đổi cấu trúc tách **2 cụm hoàn toàn độc lập**: **Cụm Cổ Hán** và **Cụm Việt Nam Hiện Đại**.)*

---

## 3. Thí Nghiệm 10 (`TN10`) — Động Lực Học `Vận Hạn` & Định Lý Barnum Thời Gian

### 3.1. Chu Kỳ Đóng & Độ Nhạy Khi Lệch `1` Giờ Sinh (Quét Trọn `518.400` Lá)
- **Chu kỳ tất định:** `Đại Vận = 120 năm` (`12 cung × 10 năm`), `Lưu Niên Can-Chi = 60 năm`, vị trí cung `Lưu Niên = 12 năm`, `5 Lưu Tinh & Tứ Hóa Lưu Niên = 10 năm`.
- **Phân phối tuổi khởi `Đại Vận` (`Cục ∈ {2,3,4,5,6}`):** **đều tuyệt đối** (`103.680` lá cho mỗi Cục = `20.00%`).
- **Độ mong manh khi lệch `+1` giờ sinh:**
  - **`50.00%`** lá số bị **đổi tuổi khởi Đại Vận** (`|ΔCục| ≥ 1`).
  - **`90.00%`** lá số bị **đổi hẳn cung Đại Vận đang hành ở tuổi `35`**!

### 3.2. Mô Phỏng `120.000` Nhân-Năm (`2.000` lá × `60` năm đời người)
Kiểm chứng khớp tuyệt đối với engine gốc `van_han.py` trên `20/20` mẫu ngẫu nhiên (`phi_hoa_mismatches = 0`, `thuong_su_mismatches = 0`).

| Tín hiệu Vận Hạn | Tần suất nền (`120.000` nhân-năm) | Ý nghĩa toán học |
|---|---:|---|
| Lá số có **ít nhất `1` cung `Tự Hóa`** (nguyên cục) | **`100.00%`** | Kiểm chứng vét cạn `120/120` tổ hợp 14 chính tinh: `0` lá nào không có Tự Hóa (phân phối `1..6` cung!) |
| `Song Kỵ trùng phùng` (chồng 3 can Nguyên/Đại/Lưu) | **`28.02%`** | Khớp đúng lý thuyết xác suất trùng 3 can `1 - (10×9×8)/1000 = 28.0%` |
| `Song Lộc trùng phùng` (chồng 3 can) | **`28.02%`** | Xuất hiện **cùng xác suất** với Song Kỵ |
| `Lộc–Kỵ xung` (2 tầng hóa trái dấu cùng sao) | **`40.79%`** | Xảy ra ~4 năm trong mỗi 10 năm |
| `Lưu Kình / Lưu Đà` trùng hoặc xung bản mệnh | `26.03%` | Cứ ~4 năm gặp 1 lần |
| `Thiên Thương / Thiên Sứ` hội sát tinh | `11.26%` | Cứ ~9 năm gặp 1 lần |
| `toan_thu_q3_sau` (`nam` cảnh báo hung) / (cát) | `39.87%` / `21.08%` | Quét quy tắc cổ theo chi năm |
| `Lưu Niên Hóa Kỵ` / `Hóa Lộc` vào cung trọng yếu | `41.76%` / `41.64%` | Rơi vào Mệnh/Tật/Quan/Tài/Di hoặc Điền/Phúc |
| **Năm có `≥ 1` cảnh báo xấu (`any_warning`)** | **`90.73%`** | Hơn 9/10 năm đời người bị gắn cờ "cần đề phòng" |
| **Năm có `≥ 1` tín hiệu tốt (`any_positive`)** | **`77.14%`** | Gần 8/10 năm có dấu hiệu "thuận lợi/tài lộc" |
| **Năm BÁO ĐỘNG KÉP (cùng tốt lẫn xấu)** | **`71.77%`** | **>7/10 năm đời người cho phép thầy phán "năm nay vừa có cơ hội vừa có hao tổn/lo âu"!** |
| **Thập kỷ Đại Vận có `≥ 1` năm cảnh báo** | **`100.00%`** | Không có thập kỷ nào hoàn toàn "bình yên" |
| *Trung Châu Q2* (`2.000` nhân-năm tuổi `25–34`) | `72.90%` có luật / `3.10%` luật nặng | Phần lớn các năm đều có câu sách khớp |

> **Giải mã cảm giác "xem hạn năm nào cũng thấy đúng":** Với `71.77%` số năm đồng thời bật **cả** cờ tốt lẫn cờ xấu và `100%` lá số có `Tự Hóa`, hầu như bất kỳ sự kiện vui/buồn bình thường nào trong đời người đều khớp được với ít nhất một nhãn sao đã sẵn có trong năm đó — đây là **Hiệu ứng Barnum Thời Gian (*Temporal Barnum Effect*)** sinh ra từ xác suất chồng 3 Thiên Can, không phải bằng chứng dự báo siêu nhiên.

---

## 4. Thí Nghiệm 11 (`TN11 / W2-07`) — Kiểm Định Mù Đôi Thực Nghiệm Ngoài Tập Mẫu

Hàm kiểm định chuẩn dùng lại `run_w2_07_blind_protocol(scores, labels, n_perm=20000)` đã khóa cứng **công thức chấm điểm tiên nghiệm** (*pre-registered*, không chỉnh trọng số sau khi nhìn nhãn) gồm: `cach_cuc_net` (`Cát - Hung`), `brightness_core` (tổng điểm độ sáng Mệnh–Thân–Quan–Tài), và `aux_net` (`Lục Cát + Lộc + Hóa Cát - Lục Sát - Hóa Kỵ` hội Mệnh).

| Tập dữ liệu & Phép kiểm định | Cỡ mẫu | `AUROC` (diện tích ROC; `0.5` = tung đồng xu) | `Brier score` (thấp hơn = tốt hơn; `0.25` = đoán 50/50) | `p-value` gốc (1 phía) | `p_Bonf` (`× 6` giả thuyết) | Phán quyết (`α = 0.01`) |
|---|---:|---:|---:|---:|---:|---|
| *Nội tập tham chiếu* Q4 (`Toàn Thư`, thiên kiến chọn lá) | `113` (`101+/12-`) | `0.6654` | `0.2709` | `0.0406` (`aux_net`: `0.0117`) | *(ngoài 6 phép OOS)* | Thiên kiến nội tập |
| **OOS-1a** `40` lịch sử chuẩn vàng (`Toàn Thư`) | `40` (`20+/20-`) | `0.5975` | `0.2565` | `0.1452` | **`0.8715`** | **BÁC BỎ** |
| **OOS-1b** `40` lịch sử chuẩn vàng (`Trung Châu`) | `40` (`20+/20-`) | `0.6525` | `0.2394` | `0.0557` | **`0.3342`** | **BÁC BỎ** |
| **OOS-1c** `40` lịch sử chuẩn vàng (`Tân Biên`) | `40` (`20+/20-`) | `0.5900` (riêng độ sáng: **`0.4838`**) | `0.2686` | `0.2644` | **`1.0000`** | **BÁC BỎ** |
| **OOS-2** *Trích Thiên Tủy* Tứ Trụ nghiệm duy nhất (`1735–1835`) | `28` (`24+/4-`) | `0.6563` (riêng cách cục: **`0.4844`**) | `0.2705` | `0.1796` | **`1.0000`** | **BÁC BỎ** |
| **OOS-3** Thời gian nội cá nhân (**năm thảm kịch thật vs `10` năm trước**) | `20` người × `11` năm | *(hiệu tb = **`-0.125`**; `1.800` vs `1.925`)* | — | `0.6907` | **`1.0000`** | **BÁC BỎ MẠNH** |
| **OOS-4** `LOOCV Ridge 56` chiều (`14` sao × `4` cung) | `40` (`20+/20-`) | Acc = `0.6750` (null: `0.4894 ± 0.1046`) | — | `0.0519` | **`0.3114`** | **CHƯA ĐẠT (MỞ)** |

### Ghi Chú Thực Chứng Quan Trọng Cho CEO Anh Thắng
1. **Không gian thời gian sụp đổ hoàn toàn:** Trong `20` bi kịch lịch sử có năm ghi rõ (xử tử Nhạc Phi `1142`, Văn Thiên Tường `1283`, Vu Khiêm `1457`, Đàm Tự Đồng `1898`, Thu Cẩn `1907`, Cù Thu Bạch `1935`; tự vẫn Sùng Trinh `1644`, Nguyễn Linh Ngọc `1935`; rơi máy bay Từ Chí Ma `1931`, Đới Lạp `1946`, Lâm Bưu `1971`; ám sát Tống Giáo Nhân `1913`, Liêu Trọng Khải `1925`, Trương Tác Lâm `1928`; băng hà trẻ Thuận Trị `1661`, Hàm Phong `1861`, Đồng Trị `1875`, Quang Tự `1908`; sụp đổ Viên Thế Khải `1916`; bắt giam Phổ Nghi `1945`), **điểm hung hạn trung bình đúng năm thảm kịch (`1.800`) còn THẤP hơn trung bình 10 năm yên lành ngay trước đó (`1.925`)**!
2. **Mầm mống tín hiệu duy nhất đáng ghi nhận trung thực (cỡ mẫu còn nhỏ `N=40`):** `Trung Châu` đạt `AUROC = 0.6525` (`p_raw = 0.0557`) và `LOOCV 56 chiều` đạt `67.5%` (`p_raw = 0.0519`). **Cả hai đều CHƯA vượt `α = 0.05` hay `p_Bonf < 0.01`**, nhưng để tuyệt đối không thiên kiến, bộ máy `run_w2_07_blind_protocol` đã sẵn sàng kiểm lại ngay khi có tập dữ liệu mở lớn hơn (`N ≥ 300` nhân vật lịch sử công khai có giờ sinh xác thực hoặc khảo sát mù có đăng ký trước).

*(Ghi chú kỹ thuật minh bạch: ở `OOS-2` do bộ lọc nghiêm ngặt "chỉ giữ Tứ Trụ có đúng 1 nghiệm ngày duy nhất trong `1735–1835` để tránh bẫy trùng chu kỳ 60 năm" nên thu được `28` lá (`24+ / 4-`), mất cân bằng lớp vì sách *Trích Thiên Tủy* vốn thiên về chép mệnh quý hiển; tuy nhiên vẫn được đưa vào báo cáo đầy đủ và giữ nguyên kiểm định hoán vị không thiên vị.)*

---

## 5. Bảng Hiến Pháp Khoa Học Cuối Cùng Cho `yi-chronos` (`Đợt 1–3`)

| **[1] Đã Chứng Minh Chắc Chắn (`CHẮC — Giữ làm lõi Engine`)** | **[2] Dị Bản Lịch Sử & Độ Nhạy (`CỜ ĐA PHÁI / CẢNH BÁO SAI SỐ`)** | **[3] Mê Lầm / Ngụy Khoa Học / Đã Bác Bỏ (`LOẠI — Gạt bỏ khỏi Yi`)** |
|---|---|---|
| Công thức đóng `Tử Vi(d, c)` (`150/150`) và `Nạp Âm Cục` (`120/120`) | `4` bảng Độ Sáng tách `2` cụm (`Toàn Thư/Trung Châu` vs `Tân Biên/Luận Giải`); `Tân Biên` lệch `Toàn Thư` tới `63.6%` (`14` đảo ngược Sáng↔Hãm) | Khẳng định Tử Vi bám trực tiếp hành tinh thiên văn vật lý (`7/7` hành tinh `R² ≤ 0.00022`, `p_Bonf = 1.00`) |
| Độ phân giải `456.192` khuôn (`18.72861 bits`, `98.66%` hiệu suất Shannon) — gấp `264×` hệ 18 Phi Tinh `1445 CE` | `4/40` ô `Tứ Hóa` bất đồng giữa `22+4` sách (`Mậu/Canh/Tân/Nhâm`) | Huyền thoại *Toàn Thư* 14 chính tinh do Trần Đoàn (Bắc Tống) viết nguyên bản (mốc thật `≥ 1568 CE`, có cả Điêu Thuyền hư cấu) |
| Phân phối `144` khuôn lệch `2.4286×` (`Tý 24.192` vs `Thìn 58.752`), làm méo `21/134` cách cục | Độ mong manh lịch đầu vào: VN/TQ lệch `3.63%`, giờ Mặt Trời `1943–1975` lệch tới `31.53%`, `±1h` phá `97.67%` cách cục & đổi Đại Vận tuổi 35 ở `90%` lá | Coi độ sáng là công thức vật lý (Ngũ hành sinh-khắc, góc chiếu Nhật/Nguyệt, gương Dần-Thân đều `BÁC BỎ`) hoặc coi bộ ba sinh Đằng Sơn là "tinh chỉnh huyền diệu" (`metaphor_not_proof`) |
| `14` chính tinh là `14` hình mẫu ngôn ngữ khác biệt thật (`TF-IDF LOOCV = 81.56%` vs `7.14%`) | `101` dị bản mộc bản *Toàn Thư* có `12` (`11.88%`) lần lật cực `cát ↔ hung`; `19/113` (`16.81%`) lá mẫu Q4 tự lỗi cấu trúc | Tiên tri định mệnh cát-hung / phán tử hạn / đoán năm biến cố (`0/6` phép kiểm định mù đôi `W2-07` vượt `p_Bonf < 0.01`; năm thảm kịch thật `p = 0.6907`) |
| Chu kỳ đóng `Vận Hạn` (`120/60/12/10`) & bất biến `100%` lá có `Tự Hóa`, `71.77%` năm báo động kép | Mầm mống mở `Trung Châu` (`AUROC = 0.6525`, `p_raw = 0.0557`) & `LOOCV` (`67.5%`, `p_raw = 0.0519`) chờ kiểm lại trên mẫu lớn `N ≥ 300` | Quả quyết "năm nay vừa tốt vừa xấu" như bằng chứng siêu nhiên (thực chất là xác suất Barnum thời gian `71.77%`/năm) |

### 5 Khuyến Nghị Kiến Trúc Cụ Thể Cho `yi-chronos` (Tôn Trọng `A ∩ B = ∅` — Không Tự Sửa Repo Web)
1. **Định vị lại Độ Sáng theo nguồn rõ ràng:** Nếu dùng mặc định `Tân Biên` cho độc giả Việt Nam, bắt buộc gắn nhãn `Cụm Việt Nam Hiện Đại (khớp Luận Giải 99.32%, lệch Toàn Thư Hán 63.6%)` và cho phép bật đối chiếu `Trung Châu` / `Toàn Thư Hán`.
2. **Hiển thị cảnh báo độ nhạy giờ sinh ngay cạnh lá số:** Vì `±1` giờ sinh phá `97.67%` cách cục và làm nhảy cung Đại Vận tuổi 35 ở `90%` lá, cần hiển thị rõ chỉ số **"Độ tin cậy biên giờ sinh"** (giờ Mặt Trời thật + chênh múi giờ lịch sử `1943–1975`).
3. **Bóc tách `Tần suất nền` khỏi lời giải Vận Hạn & Cách Cục:** Mọi cảnh báo `Song Kỵ` (`28.02%`/năm), `Lộc–Kỵ xung` (`40.79%`/năm), `Tự Hóa` (`100%` lá) và `144` khuôn lệch `2.43×` cần ghi kèm **"tỷ lệ dân số gặp"** để khách không bị dọa hoặc nịnh bằng hiện tượng phổ quát.
4. **Dán nhãn niên đại thực chứng trên dữ liệu `Q4` & *Đạo Tạng*:** Ghi rõ *Đạo Tạng* (`1445 CE`) là hệ 18 Phi Tinh sơ khai và *Toàn Thư* Q4 được biên tập cuối Minh (`≥ 1568 CE`) có `19/113` lá lỗi in cùng `21/34` nhân vật sai năm sinh/hư cấu — tránh lấy Q4 làm "cơ sở dữ liệu chứng nghiệm".
5. **Giữ vững triết lý Iron Rules `#4/#6/#8/#9`:** Khai thác thế mạnh thật sự của Tử Vi là **bản đồ ngôn ngữ đồng dạng giàu sắc thái (`81.56%` phân biệt hình mẫu trên khung đại số `18.73-bit`)** để soi chiếu tâm lý và đối thoại, **tuyệt đối cấm** biến thành máy phán định mệnh hay tử hạn — và tái sử dụng trực tiếp hàm `run_w2_07_blind_protocol` khi nào mở nghiên cứu mẫu lớn `N ≥ 300`.

---

## 6. Chuẩn Phân Ranh Khoa Học & Tôn Trọng Cổ Nhân (Chỉ Đạo CEO Anh Thắng — `28/12/2026`)

> *"Không nên dùng phán định số phận, mà nên dùng là kinh nghiệm cổ nhân, tất nhiên là có xác suất đúng / gần đúng; nhưng nếu chưa chứng minh được nó sai, thì vẫn cần trích dẫn đầy đủ sách, nhưng một cách tôn trọng tác giả."* — **CEO Anh Thắng (`ADR-0002`)**

### 6.1. Ranh Giới Lực Thống Kê (`Statistical Power` — khả năng phát hiện hiệu ứng thật khi cỡ mẫu còn nhỏ)
Việc `0/6` phép thử ngoài tập mẫu `W2-07` vượt `p_Bonf < 0.01` trên **`N = 40` (`20+/20-`, `SE₀ = 0.0924`)** **CHỈ** bác bỏ được giả thuyết **tiên tri định mệnh tất định cứng (`AUROC ≥ 0.849` ở `80% power`, `α = 0.01/6`)**. Với `N = 40`:
- Muốn đủ lực `80%` (`α = 0.01/6`) để kiểm định **kinh nghiệm quan sát mang tính xác suất vừa phải**:
  - `AUROC = 0.65` cần **`N ≈ 212`** ca,
  - `AUROC = 0.60` cần **`N ≈ 476`** ca,
  - `AUROC = 0.55` cần **`N ≈ 1.902`** ca.
- Ngay cả ở mức `α = 0.05` (1 phía, chưa hiệu chỉnh đa giả thuyết), `N = 40` cũng chỉ đủ phát hiện **`AUROC ≥ 0.730`**.
- **Nguyên tắc khoa học nghiêm cẩn:** *"Chưa đủ bằng chứng bác bỏ ở ngưỡng chặt trên mẫu nhỏ"* (**not proven true**) **khác hoàn toàn** với *"đã chứng minh cổ nhân sai"* (**disproven**). Đóng góp đáng quý của cổ nhân trong quan sát tính cách, tâm lý và khuynh hướng ứng xử **chưa từng bị chứng minh sai** bởi `W2-07`.

### 6.2. 3 Nguyên Tắc Biên Tập Bắt Buộc Cho Toàn Hệ `Yi`
1. **Không phán định số phận — giữ khung "Kinh nghiệm cổ nhân có xác suất":** Mọi nhận định từ sách cổ đều trình bày như *ghi chép kinh nghiệm quan sát của tiền bối, có xác suất đúng/gần đúng tùy hoàn cảnh và sự lựa chọn của mỗi người*.
2. **Chưa chứng minh sai thì vẫn trích dẫn đầy đủ, tôn trọng tác giả:** Cấm lấy kết quả `W2-07` làm cớ cắt bỏ trích dẫn sách cổ hay dùng giọng điệu miệt thị. Mọi đoạn trích giữ rõ **tên tác giả, tên sách, quyển, số trang** (đính chính lỗi in mộc bản hoặc sai niên đại theo lối chú giải học thuật lịch sự).
3. **Đặt đa phái song song kèm hệ quy chiếu:** Khi các học giả tiền bối ghi nhận khác nhau (như bảng Độ Sáng hoặc Tứ Hóa), bày song song từng góc nhìn và ghi rõ phái/tác giả để người đọc tự chiêm nghiệm.

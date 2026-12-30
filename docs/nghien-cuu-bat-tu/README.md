# 🔥 Viện Bát Tự Thực Chứng (`yi-bat-tu`) — Tổng Hợp 11 Đợt Nghiên Cứu (`TN1–TN29`)

> **Mục tiêu:** Áp dụng phương pháp khoa học thực chứng vào toàn bộ hệ thống **Bát Tự (Tứ Trụ)**, **Bát Tự Hà Lạc**, **Tìm Giờ Sinh (`tim_gio.py`)**, và các mô-đun đời sống liên quan để tách rạch ròi giữa **quy luật toán học/thiên văn có thật**, **giả thuyết mở chưa đủ dữ liệu**, và **lỗi mã nguồn / ảo giác tỷ lệ nền (`Barnum` — hiệu ứng thấy câu mô tả chung chung cũng tưởng đúng riêng mình)**.
>
> **Khung học thuật:** `ADR-0002 (chỉ đạo 28/12 — Viện Nghiên Cứu)` (*"kinh nghiệm cổ nhân có xác suất, trích dẫn đầy đủ và tôn trọng tác giả"*) & nguyên tắc đọc đồng dạng cấu trúc (không đoán định mệnh, không phán sinh tử cá nhân).  
> **Kỷ luật dữ liệu:** `100%` danh nhân lịch sử trong mọi thí nghiệm kiểm mù đều **đã mất `<= 2015`** (`N = 36`, `N = 100`, `N = 300`); tuyệt đối không đưa ngày sinh hay lá số người thật đang sống vào kho công khai.

---

## 1. Bốn Dao Mổ Khoa Học

1. **Toán tổ hợp & cơ học thiên thể (`JPL DE440s`):** Đo không gian trạng thái thật (bằng lý thuyết thông tin `bit`) và độ méo xác suất dưới quỹ đạo elip `Kepler` (Trái Đất đi chậm mùa hạ, nhanh mùa đông).
2. **Nhiệt động lực học mùa & cấu trúc hàm:** So sánh trọng số *Tàng Can*, điểm *Vượng–Suy 360 độ* và bảng *Điều hầu* với chu kỳ bức xạ Mặt Trời và độ trễ nhiệt mùa.
3. **Phả hệ định lượng kinh điển:** Đối chiếu song song giữa *Tử Bình Chân Thuyên*, *Trích Thiên Tủy Xiển Vi*, *Cùng Thông Bảo Giám*, *Dự Đoán Theo Tứ Trụ* (Thiệu Vĩ Hoa), và *Tám Chữ Hà Lạc* (Xuân Cang).
4. **Kiểm định bác bỏ mù (`Monte Carlo >= 10.000`–`20.000` lần hoán vị + `Bonferroni` + `LOOCV`):** Mọi giả thuyết phải thắng phân phối ngẫu nhiên sau phạt đa giả thuyết (`Bonferroni` — siết ngưỡng `p` khi thử nhiều phép cùng lúc) và kiểm chéo bỏ từng mẫu (`LOOCV` — *Leave-One-Out Cross-Validation*, kiểm ngoài mẫu để chống học vẹt ngưỡng).

---

## 2. Danh mục trọn bộ 11 Đợt (`TN1–TN29`, `44` tạo phẩm + mục lục này)

| Đợt | Thí nghiệm | Báo cáo | Số liệu JSON | Kịch bản tái lập | Kiểm thử (`pytest`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Đợt 1** | `TN1–TN3`: Không gian `518.400`, `Kepler`, `Vượng–Suy`, bác bỏ `386` lời bình *TTT* | [01-GIAI-PHAU-TOAN-HOC-KHI-HAU-VA-3-PHEP-THU-BAC-BO.md](01-GIAI-PHAU-TOAN-HOC-KHI-HAU-VA-3-PHEP-THU-BAC-BO.md) | [so-lieu-dot-1.json](so-lieu-dot-1.json) | [kiem_chung_bat_tu_dot_1.py](../../scripts/bat_tu_lab/kiem_chung_bat_tu_dot_1.py) | [test_kiem_chung_bat_tu_dot_1.py](../../tests/bat_tu_lab/test_kiem_chung_bat_tu_dot_1.py) |
| **Đợt 2** | `TN4–TN7`: Độ mong manh đầu vào (`UTC+7/8`), `Barnum` thời gian, `SVD`, kiểm mù `N = 40` | [02-DO-MONG-MANH-BARNUM-THOI-GIAN-VA-KIEM-MU-LICH-SU.md](02-DO-MONG-MANH-BARNUM-THOI-GIAN-VA-KIEM-MU-LICH-SU.md) | [so-lieu-dot-2.json](so-lieu-dot-2.json) | [kiem_chung_bat_tu_dot_2.py](../../scripts/bat_tu_lab/kiem_chung_bat_tu_dot_2.py) | [test_kiem_chung_bat_tu_dot_2.py](../../tests/bat_tu_lab/test_kiem_chung_bat_tu_dot_2.py) |
| **Đợt 3** | `TN8–TN11`: Pháp y `4` sách, thác `Shannon`, `TF-IDF`, `H5–H7`, kiểm mù `N = 100` | [03-PHAP-Y-VAN-BAN-THAC-THONG-TIN-VA-TONG-KET-SU-MENH-11-THI-NGHIEM.md](03-PHAP-Y-VAN-BAN-THAC-THONG-TIN-VA-TONG-KET-SU-MENH-11-THI-NGHIEM.md) | [so-lieu-dot-3.json](so-lieu-dot-3.json) | [kiem_chung_bat_tu_dot_3.py](../../scripts/bat_tu_lab/kiem_chung_bat_tu_dot_3.py) | [test_kiem_chung_bat_tu_dot_3.py](../../tests/bat_tu_lab/test_kiem_chung_bat_tu_dot_3.py) |
| **Đợt 4** | `TN12–TN13`: Kiểm mù `tim_gio.py` (`N = 500 Oracle` + `N = 36`) & Lõi bất biến `12` canh (`39.000` lá) | [04-KIEM-MU-TIM-GIO-SINH-VA-LOI-BAT-BIEN-12-CANH.md](04-KIEM-MU-TIM-GIO-SINH-VA-LOI-BAT-BIEN-12-CANH.md) | [so-lieu-dot-4.json](so-lieu-dot-4.json) | [kiem_chung_bat_tu_dot_4.py](../../scripts/bat_tu_lab/kiem_chung_bat_tu_dot_4.py) | [test_kiem_chung_bat_tu_dot_4.py](../../tests/bat_tu_lab/test_kiem_chung_bat_tu_dot_4.py) |
| **Đợt 5** | `TN14–TN15`: Giải phẫu `Bát Tự Hà Lạc` (`20.000` lá) & kiểm bác bỏ `N = 100` | [05-GIAI-PHAU-THUC-CHUNG-BAT-TU-HA-LAC-VA-QUY-DAO-384-HAO.md](05-GIAI-PHAU-THUC-CHUNG-BAT-TU-HA-LAC-VA-QUY-DAO-384-HAO.md) | [so-lieu-dot-5.json](so-lieu-dot-5.json) | [kiem_chung_bat_tu_dot_5.py](../../scripts/bat_tu_lab/kiem_chung_bat_tu_dot_5.py) | [test_kiem_chung_bat_tu_dot_5.py](../../tests/bat_tu_lab/test_kiem_chung_bat_tu_dot_5.py) |
| **Đợt 6** | `TN16–TN17`: Lực thống kê `N = 300` cân bằng thế kỷ sinh, `Bệnh–Thuốc`, kiểm toán `12` mô-đun & `19` lá cổ | [06-KIEM-CHUNG-LUC-THONG-KE-N300-BENH-THUOC-VA-KIEM-TOAN-12-MO-DUN.md](06-KIEM-CHUNG-LUC-THONG-KE-N300-BENH-THUOC-VA-KIEM-TOAN-12-MO-DUN.md) | [so-lieu-dot-6.json](so-lieu-dot-6.json) | [kiem_chung_bat_tu_dot_6.py](../../scripts/bat_tu_lab/kiem_chung_bat_tu_dot_6.py) | [test_kiem_chung_bat_tu_dot_6.py](../../tests/bat_tu_lab/test_kiem_chung_bat_tu_dot_6.py) |
| **Đợt 7** | `TN18–TN19`: Đo nền chống `Barnum` tương hợp Thần Số (`9^8 = 43.046.721`), Bát Tự `nam–nữ` vs `cùng giới` (`20.000` cặp × 2 seed) & 10 ngày Tết 2027 | [07-DO-NEN-TUONG-HOP-BAT-TU-THAN-SO-VA-TET-2027.md](07-DO-NEN-TUONG-HOP-BAT-TU-THAN-SO-VA-TET-2027.md) | [so-lieu-dot-7.json](so-lieu-dot-7.json) | [kiem_chung_bat_tu_dot_7.py](../../scripts/bat_tu_lab/kiem_chung_bat_tu_dot_7.py) | [test_kiem_chung_bat_tu_dot_7.py](../../tests/bat_tu_lab/test_kiem_chung_bat_tu_dot_7.py) |
| **Đợt 8** | `TN20–TN21`: Độ nhạy giờ Dạ Tý `23:00–23:59` (`~60%` lật nhãn tương hợp, `~65%` đổi Dụng thần) & trọn `30` ngày tháng Giêng Đinh Mùi 2027 | [08-DO-NHAY-DA-TY-VA-THANG-GIENG-2027.md](08-DO-NHAY-DA-TY-VA-THANG-GIENG-2027.md) | [so-lieu-dot-8.json](so-lieu-dot-8.json) | [kiem_chung_bat_tu_dot_8.py](../../scripts/bat_tu_lab/kiem_chung_bat_tu_dot_8.py) | [test_kiem_chung_bat_tu_dot_8.py](../../tests/bat_tu_lab/test_kiem_chung_bat_tu_dot_8.py) |
| **Đợt 9** | `TN22–TN23`: Bất đồng hai phái Kỳ Môn (`chabu` vs `zhirun`, `39,5%` lệch cục / `33,1%–33,5%` lật hướng) & ma trận `60` tuổi × `10` ngày đầu Tết 2027 | [09-KY-MON-HAI-PHAI-VA-MA-TRAN-60-TUOI-TET-2027.md](09-KY-MON-HAI-PHAI-VA-MA-TRAN-60-TUOI-TET-2027.md) | [so-lieu-dot-9.json](so-lieu-dot-9.json) | [kiem_chung_bat_tu_dot_9.py](../../scripts/bat_tu_lab/kiem_chung_bat_tu_dot_9.py) | [test_kiem_chung_bat_tu_dot_9.py](../../tests/bat_tu_lab/test_kiem_chung_bat_tu_dot_9.py) |
| **Đợt 10** | `TN24–TN26`: Thần Số `2027` (`11/2`, `36.524` ngày), Lập Xuân vs Tết `2020–2030` & `10` Nhật Chủ × `30` ngày Giêng | [10-NAM-2027-THAN-SO-11-LAP-XUAN-VA-10-NHAT-CHU.md](10-NAM-2027-THAN-SO-11-LAP-XUAN-VA-10-NHAT-CHU.md) | [so-lieu-dot-10.json](so-lieu-dot-10.json) | [kiem_chung_bat_tu_dot_10.py](../../scripts/bat_tu_lab/kiem_chung_bat_tu_dot_10.py) | [test_kiem_chung_bat_tu_dot_10.py](../../tests/bat_tu_lab/test_kiem_chung_bat_tu_dot_10.py) |
| **Đợt 11** | `TN27–TN29`: Bát Trạch Cung Phi (`1900–2050`), Phi Tinh `2027` (`Cửu Tử` nhập Trung Cung) & tỷ lệ nền `8` hướng chu kỳ `36` năm | [11-BAT-TRACH-PHI-TINH-2027-VA-TY-LE-NEN-8-HUONG.md](11-BAT-TRACH-PHI-TINH-2027-VA-TY-LE-NEN-8-HUONG.md) | [so-lieu-dot-11.json](so-lieu-dot-11.json) | [kiem_chung_bat_tu_dot_11.py](../../scripts/bat_tu_lab/kiem_chung_bat_tu_dot_11.py) | [test_kiem_chung_bat_tu_dot_11.py](../../tests/bat_tu_lab/test_kiem_chung_bat_tu_dot_11.py) |

---

## 3. Bảng tổng kết 3 cột toàn chuỗi `TN1–TN29` (`ADR-0002 (chỉ đạo 28/12 — Viện Nghiên Cứu)`)

| 🟢 1. Đã chứng minh chắc chắn | 🟡 2. Giả thuyết mở (cần mẫu lớn hơn) | 🔴 3. Bị bác bỏ / Lỗi mã / Ảo giác tỷ lệ nền (`Barnum`) |
| :--- | :--- | :--- |
| Không gian Bát Tự thật có đúng **`518.400` bộ 8 chữ** (trần lý thuyết `18.9837 bits`; thực tế `1900–2049`: `450.835` bộ, `18.6912 bits`), lệch mùa rõ rệt theo quỹ đạo `Kepler` | Tín hiệu `tim_gio.py` chế độ `luc` (nhớ buổi sinh): `18/36 = 50.00%` vs ngẫu nhiên `32.64%` (`MC p = 0.02185`, trượt `Bonferroni = 0.00333`) — cần `N >= 150` hồ sơ hộ tịch | Quy tắc cân bằng tuyến tính trên *Trích Thiên Tủy* chỉ đạt **`201/386 = 52.07%`** (`p_Bonf = 1.0`, ngang tung đồng xu) |
| Phả hệ *Điều hầu* Thiệu Vĩ Hoa khớp **`96/101` ô** *Cùng Thông Bảo Giám* | Tách trọng số Trực giữa `xuat_hanh` và `khai_truong` trong `evaluate_tet_day` (Đợt 9 đo thấy hiện giống hệt nhau `110/110/165/215`) | Kiểm mù lịch sử **`N = 300`** cân bằng thế kỷ sinh (`Mann-Whitney p = 0.9363`, đủ lực `80%` tới **`MDE AUROC = 0.6346`**): **`0/7` mô hình qua `Bonferroni`** (`M6 = 0.5377`, `M7 = 0.5084`, `H7` đảo dấu `r = -0.0478`) |
| Công thức đóng **`60/60` Nạp Âm** song ánh với `5` Cục Tử Vi; *Thai Nguyên* & *Cung Mệnh* mang **`0.0 bit`** thông tin mới khi đã biết 4 trụ | — | Mặc định **`12:00 Ngọ`** khi thiếu giờ sinh gây sai **`50.06%`** Dụng thần, **`35.85%`** Bệnh–Thuốc, **`89.80%`** Hà Lạc Tiên Thiên, **`90.67%`** Hậu Thiên |
| **Lõi Bất Biến 12 Canh Giờ** (`00:30–22:00`): `day_nap_am 99.83%`, `year_nap_am 99.73%`, `day_pillar 99.70%`, `year_pillar 99.50%`, `dieu_hau 98.83%`, `month_pillar 96.70%`, `3/39` sao Thần sát, `32/249` câu *Sổ Đời Sống* | — | **Ghép Bát Tự/Hà Lạc vào `tim_gio.py`** làm tụt `MRR` (`0.3103 → 0.2615 / 0.2804`) và tăng sai số `Log-Loss` |
| **Định lý bất khả thi chẵn-lẻ Hà Lạc:** quái Địa không bao giờ ra `{5, 7, 9}` → **`4/64` quẻ mất vĩnh viễn** (`Cách`, `Khuê`, `Ly`, `Đoài`), `24/384` trạng thái trống, **`max/min = 14.62×`**, `Gini = 0.3582` | — | **`5` lỗi `menh_hop_cach.py`:** `TC7 = 0%` (*Thiếu nạp âm*), `TC9 = 0%` (*TODO*), `TC3 = 12/384`, `TC10` sai chú thích, `HAO_DANG_VI 17/21` → `Khanh Tướng = 0.00%`, `Không hợp cách = 66.37%` |
| **`tim_gio.py` thuần Tử Vi** tối ưu hơn ghép đa trường phái (`MRR = 0.3103`) | — | **`benh_thuoc_detector.py`:** `3/5` bệnh gán cứng `thuoc_present = False` (`Nguyên Lưu tắc mạch 38.67%`) → `"quý" = 0.00%` (`SVH`/`TTT`), `0.08%` (nền) |
| **Sổ đính chính `19` lá sách cổ** (`11` *SVH* + `8` *TTT*), trong đó **`16/19`** có ứng viên sửa đúng `1` chữ (`Hamming = 1`) | — | **`gieo_duyen.py`:** lệch biên Lập Xuân (**`9.48%`** dân số sai Năm Can-Chi, `4.76%` sai Nạp Âm, `4.24%` sai Cung Phi); bất đối xứng Tây `55.83%` / Đông `44.17%`; `marriage_years` dương **`100.00%`**; `hn_nam_chi_ngay = 100.0%` |
| **Phân bố nền chính xác chống `Barnum` (Đợt 7):** Thần Số **`9^8 = 43.046.721`** tổ hợp (`71,20/100`, `41,66% / 46,86% / 11,49%`); Bát Tự **`20.000` cặp × 2 seed** tách rõ `nam–nữ` (`26,2%` rất thuận, TB `1,93`) vs `cùng giới` (`21,1%` rất thuận, TB `1,53`) | — | **Độ nhạy giờ Dạ Tý `23:00–23:59` (Đợt 8):** đổi quy ước `23h` lật **`59,92%–60,78%`** nhãn tương hợp & **`64,70%–65,20%`** Dụng thần (đã gắn cảnh báo song song tại `#460` & `#463`) |
| **Tết Đinh Mùi 2027 (Đợt 9):** Mùng 1–7 hai phái Kỳ Môn đồng thuận **`100%` (`0/84`)**, **`60/60`** tuổi có ngày Hoàng Đạo sạch cờ & không xung | — | **Hai phái Kỳ Môn (Đợt 9):** lệch cục **`39,5%`** (`395/1.000`) & lật hướng số 1 **`33,1%–33,5%`** (`Đi xa`/`Khởi nghiệp`) |
| **Ma trận 2027 (Đợt 10):** `5/11` năm (`2020–2030`) Lập Xuân trước Tết (2027: `04/02 08:46` VN, sớm `+2` ngày); `30` ngày Giêng đối xứng `3` ngày/Thập Thần, độc lập với Hoàng Đạo (`χ² = 1,875`, `p = 0,7587`) | Chú thích Số Chủ `11/2`, `22/4`, `33/6` tùy chọn trên ô Năm Cá Nhân `2027` (`38/366 = 10,38%` bị ẩn về số đơn) | Tin rằng «sinh năm 2027 trước Mùng 1 Tết đều là Bính Ngọ trong Bát Tự» (sai ở `04–05/02/2027` sau `08:46` sáng VN) |
| **Bát Trạch × Phi Tinh 2027 (Đợt 11):** `8` ma phương `3×3`, nhóm `Z₂³` (`0` lỗi / `64` cặp); quy ước Trung Cung `5` khóa cứng **`5/9 = 55,56%`** Tây Tứ (`1900–2050`: nam `55,63%`, nữ `56,29%`); năm `2027` (`Cửu Tử`) Đông Tứ còn `12/16` hướng *Cát* sạch vs Tây Tứ `4/16`, `3` lần *Nhị Ngũ giao gia* | Gắn tỷ lệ nền **`47,22%`** (`3–5/8` hướng luôn có cờ trong chu kỳ `36` năm) cạnh bảng Phi Tinh trên web | Tưởng rằng «Tây/Đông Tứ chia `50/50`» hoặc «có năm sạch cả `8/8` hướng» (chu kỳ `lcm(9,12)=36` năm luôn có `3–5/8` hướng gắn cờ, trung bình **`3,7778/8 = 47,22%`**) |

---

## 4. Tái lập & Kiểm thử tự động

```bash
PYTHONPATH=. .venv/bin/python3 -m pytest tests/bat_tu_lab/ -q
# Kết quả chuẩn sau Đợt 11: 46 passed (EXIT=0)
```

> Lưu ý: Bộ tệp này thuần nghiên cứu thực chứng (nằm hoàn toàn trong `docs/nghien-cuu-bat-tu/`, `scripts/bat_tu_lab/`, `tests/bat_tu_lab/`), **không chỉnh sửa** bất kỳ mã nguồn chạy sản phẩm (`engine/`, `core/`, `api/`, `client/`) nào. Danh sách vá lỗi mã thật sẽ được tách thành Pull Request (yêu cầu gộp mã) kỹ thuật riêng.

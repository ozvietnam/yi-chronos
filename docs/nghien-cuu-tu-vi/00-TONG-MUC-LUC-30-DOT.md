# 00. Tổng Mục Lục & Kết Quả Thực Chứng Viện Tử Vi (Đợt 1–30)

Bản đồ tra cứu nhanh toàn bộ công trình của **Viện Tử Vi Thực Chứng & Tự Điển (`yi-tu-vi`)** — tách bạch **phần tính toán xác định / kiểm chứng toán học** với **di sản kinh nghiệm cổ nhân mang tính xác suất tham chiếu** (tôn trọng tác giả cổ tịch, không phán định số phận cứng, không dữ liệu đời tư, không dùng mô hình ngôn ngữ trong kiểm định).

---

## 1. Bức tranh tổng thể sau 30 đợt

| Mảng | Kết quả đo được |
| --- | --- |
| **Tự điển Lục Thư chữ Hán** | `148 → 342 → 2.721` chữ phồn thể chuẩn; độ phủ *Đạo Tạng 1445 CE* đạt **`99,95%`** (`26.559 / 26.572`), *Toàn Thư Việt* **`99,60%`**, `tuvidauso-zh` HTML **`100,00%`** (`2.660 / 2.660`). |
| **Tủ sách PDF `PUBLIC-DOMAIN` (nấc 6/6 xuất bản)** | `1` tổng tập + `4` ấn phẩm mới = `5` đầu sách: `tu-vi-thuc-chung-tong-hop` (`18,1 KB`, `11` tr.), `chieu-dom-nhap-cot-q4` (`31` tr.), `toan-thu-q4-phu-thi` (`48` tr.), `so-tay-phep-an-tu-vi` (`30` tr.), `cach-cuc-toan-thu-q1` (`46` tr., đang hoàn tất gộp qua PR `#335`). |
| **Lỗi thật đã vá trên nhánh chính** | Vá `POST /api/tu-vi/case-studies/match` (`bac_si_belt` Tướng Quân `0 → 1.212 nam / 1.188 nữ`, Tam Phương Tứ Chính, `Tả Phù`, `Mộc tam cục`, `Sửu/Mùi`); hồi sinh luật chết duy nhất `51047` (`0 → 408 / 3.600`); xóa `16` trường rò từ nội bộ (`t_0/t_now/t_query/XNK`) trong Lục Thư. |
| **Bằng chứng toán học mới** | Khóa `6/6` bất khả thi `khong_the_co` ở Q1; chứng minh `4` ngoại lệ `0 / 518.400` ở Q2/Q3 (`#175, #270, #10228, #10229`, đang gộp `#331`); `6` mâu thuẫn độ sáng nội tại Q2↔Q3 (`#10018, #10341, #10453, #10700, #10793, #10921`, đang gộp `#332`); chứng minh lệch dương `chart_strength` (`[-4, +45]`, `rất yếu = 0,00%`, `vượng + rất vượng = 64,00%`). |
| **Điểm giữ chờ quyết định** | Giữ nguyên `26` luật Tuần/Triệt `tan_bien_cung.json` chờ phê duyệt; giữ khóa *Florence Campbell 1931* đến `2027-01-01`. |

---

## 2. Danh mục 20 chuyên khảo (`docs/nghien-cuu-tu-vi/`)

| STT | Tệp báo cáo | Chủ đề chính | Trạng thái |
| ---: | --- | --- | --- |
| 01 | `01-GIAI-PHAU-TOAN-HOC-VA-3-PHEP-THU-BAC-BO.md` | Đại số an Tử Vi, `518.400` lá số, kiểm định Monte Carlo độ sáng & Tứ Hóa | Đã gộp |
| 02 | `02-GIAI-MA-THIEN-VAN-DAI-SO-AN-VA-DO-DAC-HIEU-NGU-NGHIA.md` | Đối chiếu thiên văn, đại số phép an và độ đặc hiệu ngữ nghĩa | Đã gộp |
| 03 | `03-PHAP-Y-114-LA-MAU-PHA-HE-DAO-TANG-VAN-HAN-VA-KIEM-MU-W2-07.md` | Pháp y `114` lá mẫu, phả hệ *Đạo Tạng*, vận hạn & kiểm mù `W2-07` | Đã gộp |
| 04 | `04-GIAI-PHAU-TO-HOP-SAO-TREN-CUNG-TRONG-LUAN-GIAI.md` | Giải phẫu tổ hợp sao trên cung trong luận giải | Đã gộp |
| 05 | `05-TAM-VONG-CHIEU-DOM-DINH-GIO-HOP-HON-VA-DOI-DAU-LIEN-VIEN.md` | Tam vòng, *Chiếu Đởm*, định giờ, hợp hôn & đối đấu liên viện | Đã gộp |
| 06 | `06-KIEM-DINH-N600-VAN-BAN-122-LUAT-VA-HOP-HON-SAU-VA.md` | Kiểm định `N=600`, `122` luật và hợp hôn sau vá | Đã gộp |
| 07 | `07-DO-KIEM-THUC-NGHIEM-DINH-GIO-VA-DA-TY.md` | Đo kiểm thực nghiệm định giờ và song lá giờ Dạ Tý | Đã gộp |
| 08 | `08-LUU-NIEN-12-THANG-DON-TET-CHONG-BARNUM.md` | Lưu niên 12 tháng âm lịch chống hiệu ứng Barnum | Đã gộp |
| 09 | `09-SO-SANH-6-PHAI-VA-HOP-TUOI-DAU-NAM.md` | So sánh 6 trường phái Tử Vi & hợp tuổi đầu năm | Đã gộp |
| 10 | `10-KE-HOACH-3-DOT-MOI-SAU-TET.md` | Lộ trình 3 đợt mở rộng sau Tết | Đã gộp |
| 11 | `11-KIEM-DINH-TONG-HOP-DOT-8-SAU-TET.md` | Kiểm định tổng hợp Đợt 8 | Đã gộp |
| 12 | `12-VONG-PHAN-HOI-AN-DANH-SPRT-WILSON95.md` | Phản hồi ẩn danh, SPRT & khoảng tin cậy Wilson 95% | Đã gộp |
| 13 | `13-KE-HOACH-DOT-11-12-VA-THUC-NGHIEM-LIEN-MON.md` | Lộ trình Đợt 11–12 & thực nghiệm liên môn | Đã gộp |
| 14 | `14-DOI-THOAI-NGANG-TRANG-HOI-TU-3-HO-SO.md` | Đối thoại ngang 3 hồ sơ chuẩn qua Trang Hội Tụ | Đã gộp |
| 15 | `15-DOI-CHIEU-101-DI-BAN-TOAN-THU-DAO-TANG.md` | Đối chiếu `101` dị bản *Toàn Thư* ↔ *Đạo Tạng 1445 CE* | Đã gộp |
| 16 | `16-KIEM-DINH-TAM-HOP-NGU-HANH-VA-Q4.md` | Kiểm định Tam Hợp, Ngũ Hành & nguồn Quyển 4 | Đã gộp |
| 17 | `17-KIEM-TOAN-THIEN-QUAN-36-VA-LUAT-VAN-HAN.md` | Kiểm toán `thien_quan_36` (`10/10` hoán vị) & `54/54` luật vận hạn | Đã gộp |
| 18 | `18-KIEM-TOAN-CASE-STUDIES-MVH-CDK-Y-TRA-LAI.md` | Kiểm toán `case_studies`, `mieu_vuong_ham`, CDK & `555/555` SHA-1 `y_tra_lai` | Đã gộp |
| 19 | `19-CHUNG-MINH-4-LUAT-BAT-KHA-THI-Q2-Q3.md` | Quét `4.117` dòng (`2.146` thực kiểm) & `4` ngoại lệ `0 / 518.400` Q2/Q3 | PR `#331` |
| 20 | `20-MAU-THUAN-DO-SANG-TOAN-THU-Q2-VS-Q3.md` | Ma trận `sang:/toi:` `5` bảng × `3` sách & `6` mâu thuẫn nội tại Q2↔Q3 | PR `#332` |

---

## 3. Tủ sách Tử Vi `PUBLIC-DOMAIN` trực tuyến (API `export-pdf`)

1. **`tu-vi-thuc-chung-tong-hop`** — Tổng tập 8 chuyên khảo đầu (`18,1 KB`, `11` trang PDF)
2. **`chieu-dom-nhap-cot-q4`** — *Chiếu Đởm Kinh & Nhập Cốt Tiên Kinh* Q4 (`63,6 KB`, `31` trang PDF)
3. **`toan-thu-q4-phu-thi`** — *Hợp Tuyển Phú Thi Quyển 4* (`111,9 KB`, `48` trang PDF)
4. **`so-tay-phep-an-tu-vi`** — *Sổ Tay Đối Chiếu 86 Quy Tắc An Sao & 23 Điểm Khác Biệt* (`45,2 KB`, `30` trang PDF)
5. **`cach-cuc-toan-thu-q1`** — *134 Cách Cục Quyển 1 & 6 Phép Chứng Minh Bất Khả Thi* (`67,6 KB`, `46` trang PDF — PR `#335`)

---

## 4. Hướng mở rộng tiếp theo (từ Đợt 31 trở đi)

1. Triển khai lại số đếm **nguyên chính xác** (bỏ làm tròn 4 chữ số có nghĩa) trong `scripts/do_hiem_cach_cuc.py` cho `cach_cuc_toan_thu.json`.
2. Quét nốt `180` mặt chữ còn lại (`219` token / `55.289`) trong *Toàn Thư Việt* để đưa cả 2 kho lớn vượt mốc `99,8%+`.
3. Xử lý `26` luật Tuần/Triệt `tan_bien_cung.json` ngay sau khi có quyết định phê duyệt (gồm sửa `bon_the`, `cau`, `cach_xem`, `dong`).

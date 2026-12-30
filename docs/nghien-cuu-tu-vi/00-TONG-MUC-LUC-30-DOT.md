# 00. Tổng Mục Lục & Kết Quả Thực Chứng Viện Tử Vi (Đợt 1–60)

Bản đồ tra cứu nhanh toàn bộ công trình của **Viện Tử Vi Thực Chứng & Tự Điển (`yi-tu-vi`)** — tách bạch **phần tính toán xác định / kiểm chứng toán học** với **di sản kinh nghiệm cổ nhân mang tính xác suất tham chiếu** (tôn trọng tác giả cổ tịch, không phán định số phận cứng, không dữ liệu đời tư, không dùng mô hình ngôn ngữ trong kiểm định).

---

## 1. Bức tranh tổng thể sau mốc `60` PR (nâng từ `53` lên `60` PR chuỗi chuyên đề Đã gộp; 2 đại tạng gom ở PR `#370` đã gộp; `#383` nằm ngoài bộ đếm; Đợt 47 là trang tổng kết `ai-memory`, không mở PR)

| Mảng | Kết quả đo được |
| --- | --- |
| **Tự điển Lục Thư chữ Hán** | `148 → 342 → 2.721` (Đợt 24) `→ 2.773` (Đợt 33, PR `#350`) `→ 2.841` (Đợt 39, PR `#359`, *Toàn Thư Việt* `99,87%`) `→ 2.891` (Đợt 40, PR `#366`, đã gộp): *Toàn Thư Việt* đạt **`99,96%`** (`55.267 / 55.289`), *Đạo Tạng 1445 CE* đạt **`99,95%`** (`26.559 / 26.572`), gộp cả hai bộ **`99,96%`**, `tuvidauso-zh` HTML **`100,00%`** (`2.660 / 2.660` theo `#324`; bản hiện tại quét được `2.662` lượt chữ Hán / `634` chữ khác nhau). Đối chiếu độc lập `109` chữ đơn `am_tung_chu` trong `han_viet.json` ↔ Lục Thư: hiện diện **`109 / 109`**, khớp âm đọc **`101 / 109` (`92,66%`)** (`#378`). |
| **Tủ sách PDF `PUBLIC-DOMAIN` trực tuyến** | Đủ **`5 / 5`** ấn phẩm mới trả `HTTP 200 application/pdf` sống trên `kinhdich.online`: `tu-vi-thuc-chung-tong-hop` (`18,1 KB` nguồn Markdown, `11` tr. PDF), `chieu-dom-nhap-cot-q4` (`31` tr. PDF), `toan-thu-q4-phu-thi` (`48` tr. PDF), `so-tay-phep-an-tu-vi` (`30` tr. PDF), `cach-cuc-toan-thu-q1` (`69,0 KB` nguồn Markdown, `47` tr. PDF, `323.196 B`, đã bỏ toàn bộ dấu `~` qua PR `#355`; đo sống xác nhận `0` dấu `~`, `0,46 s`). Đợt 42 (PR `#368`) đã đóng trùng lặp vì 2 đại tạng nhà Minh được gom trọn và đã gộp ở PR `#370` — **đã kiểm sống khớp từng byte**: `dao-tang-tu-vi-dau-so` (`1.401.973 B`, `0,52 s`) và `tu-vi-dau-so-toan-thu-viet` (`1.434.390 B`, `0,59 s`). |
| **Số đếm vét cạn & vá lỗi chạy thật** | Đã lưu số nguyên chính xác `so_la` / `so_la_bi_pha` trên toàn bộ `518.400` lá cho `134` cách cục (PR `#347`); vá `POST /api/tu-vi/case-studies/match` (`bac_si_belt` Tướng Quân `0 → 1.212 nam / 1.188 nữ`, Tam Phương Tứ Chính, `Tả Phù`, `Mộc tam cục`, `Sửu/Mùi`); hồi sinh luật chết duy nhất `51047` (`0 → 408 / 3.600`); xóa `16` trường rò từ nội bộ trong Lục Thư; đồng bộ `embedded_data/tu_vi/` cho toàn bộ `23` bộ nạp chỉ-đọc (`#344` + `#348`) và khôi phục `686` khái niệm Q1 ở `concept_dict.py` (`#349`); PR `#360` (Đã gộp, **đã xác nhận sống `孔仲尼`**) và PR `#375` (Đã gộp) xóa sạch lỗi đảo chữ `孔尼仲 → 孔仲尼` toàn kho; PR `#391` (Đợt 52, **Đã gộp**) chặn dương tính giả `'cung Phụ '` khớp nhầm `'cung Phụ Thê'` và khử trùng không phân biệt hoa/thường trong `expand_search_terms()`; PR `#399` (Đợt 54, **Đã gộp**) mở khóa `#6 tr. 216` (`hoa:thien_phu@khoa`, `ma: 71185`: `mac_dinh = 0`, `trung_chau = 8.928`); PR `#408` (Đợt 57, **Đã gộp**) bổ sung `5` tiểu mục khuyết `muc_trung_chau_q2.json` (`223 → 228`, Ch.5 **`168/168`**), áp dụng `_SUA_THEO_MA_Y` trong `mo_cua_y_da_duyet.py` (giữ `1045654` `cap = ["thai_am", "thien_dong"]`) và mở khóa `3` ý thật mới (`y_mo_cua.json: 411 → 414`); PR `#409` (Đợt 59, **Đã gộp**) tách bổ sung `polarity` & `auspiciousness` trong `nhap_cot_tien_kinh_tong_doan.json` (giữ `category` cũ). |
| **Bằng chứng toán học & văn bản (Đợt 28–60)** | `4` ngoại lệ `0 / 518.400` Q2/Q3 (`#175, #270, #10228, #10229`, `#331`); `6` mâu thuẫn độ sáng nội tại Q2↔Q3 (`#10018, #10341, #10453, #10700, #10793, #10921`, `#332`); `150/150` ô an Tử Vi, `18/123` lệch Q2↔Q3 & `114` lá mẫu Q4 (`#353`); Tứ Hóa `26` sách (`#356`) & `3` bản *Toàn Thư* chỉ rẽ ở `Canh` + `8` cặp đa biến thể (`#377`); cây phả hệ `5` bảng độ sáng (`TB↔LGCT = 146/147 = 99,32%`, `TT_Q2↔TT_Q3 = 105/123 = 85,37%`, `#378`); kiểm toán `thuat_ngu_chi_muc.json` (`106` sách, `670` mục, `1.405.840` lượt, `#375`); quét vét cạn `518.400` lá cho `18` `khong_the_co` Q1 (**`#6 tr. 216` đạt `8.928` lá dưới phái `trung_chau`**, `#382`); kiểm toán khép kín `goc_khi` – `nhan_cau_sach` – `dong_dang` (`91 + 3 + 3 = 97`, `0` lệch hai chiều, `#384`); Đợt 50 đối chiếu `85` biệt danh khai phá ↔ `star_aliases.json` (`15/18` khớp, `2` cặp trùng hoa/thường có chủ đích cho `detect_stars()`, `#386`); Đợt 51 kiểm toán Q4 *Chiếu Đởm* / *Nhập Cốt* (`203` dòng thô = `167` thuần + `20` tràn `Tử Vi` chứa `2` nhãn `Lục nhật:` + `16` tạp âm ngoài tràn, `#388`); Đợt 56 kiểm toán `muc_trung_chau_q2` & `65` luật `trung_chau_hoa_dieu` (`37/39` cặp `trung_chau`, `65/65` kích hoạt, `#407`); Đợt 58 kiểm toán dấu vân `nhan_cau_sach`/`y_mo_cua` (`9/9` `"nhân cung"` khớp sau `sua_chu_in_sai`, `3` lệch `tu-vi-ham-so`: `5834, 5903, 17760`) & quét OCR `cung Phụ Thê` (`re.I`: `10` dòng / `12` lượt, `#410`); Đợt 60 kiểm toán `6` bảng lõi (`so_luat_goc` `86/98`, `cach_cuc_named` `40/17`, `thu_vien` `59`, `10_buoc_luan` `10`, `chinh_tinh` `14`, `sao_dinh_nghia` `3+14+6`, `#412`). Tổng mục lục được cập nhật ở Đợt 43 (`#373`), Đợt 53 (`#393`) và Đợt 55 (`#405`). |
| **Điểm giữ chờ quyết định** | Giữ nguyên `26` luật Tuần/Triệt `tan_bien_cung.json` chờ phê duyệt; giữ khóa *Florence Campbell 1931* đến `2027-01-01`. |

---

## 2. Danh mục `32` chuyên khảo đã gộp (`docs/nghien-cuu-tu-vi/`)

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
| 19 | `19-CHUNG-MINH-4-LUAT-BAT-KHA-THI-Q2-Q3.md` | Quét `4.117` dòng (`2.146` thực kiểm) & `4` ngoại lệ `0 / 518.400` Q2/Q3 | Đã gộp (`#331`) |
| 20 | `20-MAU-THUAN-DO-SANG-TOAN-THU-Q2-VS-Q3.md` | Ma trận `sang:/toi:` `5` bảng × `3` sách & `6` mâu thuẫn nội tại Q2↔Q3 | Đã gộp (`#332`) |
| 21 | `21-KIEM-DINH-150-O-114-LA-MAU-Q4-VA-DO-SANG-Q3.md` | `150/150` ô an Tử Vi, `18/123` mâu thuẫn Q2↔Q3 (`7/7` khuyết/in kép) & `114` lá mẫu Q4 | Đã gộp (`#353`) |
| 22 | `22-DOI-CHIEU-TU-HOA-26-SACH-VA-CHIA-RE-CAN-NHAM.md` | Đối chiếu Tứ Hóa trên `26` mã tệp sách (`Canh` `13` vs `7`, `Nhâm` `11` vs `10`) | Đã gộp (`#356`) |
| 23 | `23-CAY-PHA-HE-5-BANG-DO-SANG-VA-DOI-CHIEU-HAN-VIET.md` | Cây phả hệ `5` bảng độ sáng (`4` đầu sách) & `han_viet.json` ↔ Lục Thư (`101/109`) | Đã gộp (`#378`) |
| 24 | `24-KIEM-TOAN-THUAT-NGU-CHI-MUC-670-MUC-106-SACH.md` | Kiểm toán `thuat_ngu_chi_muc.json` (`670` mục, `106` sách) & sửa dư lỗi `孔尼仲` Q4 | Đã gộp (`#375`) |
| 25 | `25-SO-SANH-3-BAN-TOAN-THU-TU-HOA-VA-8-CAP-DA-BIEN-THE.md` | So sánh `3` bản *Toàn Thư* Tứ Hóa (`Canh`) & `8` cặp đa biến thể nội bộ | Đã gộp (`#377`) |
| 26 | `26-KIEM-CHUNG-518400-LA-18-BAT-KHA-THI-QUYEN-1.md` | Quét vét cạn `518.400` lá cho `18` mục `khong_the_co` Q1 (`#6`: `8.928` lá `trung_chau`) | Đã gộp (`#382`) |
| 27 | `27-KIEM-TOAN-CAU-TRUC-GOC-KHI-NHAN-CAU-DONG-DANG.md` | Kiểm toán khép kín `goc_khi`, `nhan_cau_sach`, `dong_dang` (`91+3+3=97`, lệch `9,87×`) | Đã gộp (`#384`) |
| 28 | `28-DOI-CHIEU-85-BIET-DANH-CO-TICH-VA-STAR-ALIASES.md` | Đối chiếu `85` biệt danh khai phá ↔ `star_aliases.json` (`15/18` khớp, `2` cặp trùng hoa/thường) | Đã gộp (`#386`) |
| 29 | `29-KIEM-TOAN-Q4-CHIEU-DOM-KINH-VA-NHAP-COT-TIEN-KINH.md` | Kiểm toán Q4 *Chiếu Đởm* / *Nhập Cốt* (`203` = `167` thuần + `20` `Tử Vi` + `16` tạp âm) | Đã gộp (`#388`) |
| 30 | `30-KIEM-TOAN-MUC-TRUNG-CHAU-Q2-VA-HOA-DIEU.md` | Kiểm toán `muc_trung_chau_q2` (`5` mục khuyết) & `65` luật `hoa_dieu` (`518.400` lá) | Đã gộp (`#407`) |
| 31 | `31-KIEM-TOAN-NHAN-CAU-SACH-Y-MO-CUA-VA-OCR-PHU-THE.md` | Kiểm toán dấu vân `nhan_cau_sach`/`y_mo_cua` & OCR `cung Phụ Thê` (`10` dòng / `12` lượt) | Đã gộp (`#410`) |
| 32 | `32-KIEM-TOAN-6-BANG-LOI-SO-LUAT-GOC-CACH-CUC-NAMED-THU-VIEN.md` | Kiểm toán `6` bảng lõi (`so_luat_goc`, `cach_cuc_named`, `thu_vien`, `10_buoc_luan`, `chinh_tinh`, `sao_dinh_nghia`) | Đã gộp (`#412`) |

---

## 3. Tủ sách Tử Vi `PUBLIC-DOMAIN` trực tuyến (API `export-pdf`)

1. **`tu-vi-thuc-chung-tong-hop`** — Tổng tập 8 chuyên khảo đầu (`18,1 KB` nguồn Markdown, `11` trang PDF — sống HTTP `200`)
2. **`chieu-dom-nhap-cot-q4`** — *Chiếu Đởm Kinh & Nhập Cốt Tiên Kinh* Q4 (`63,6 KB` nguồn Markdown, `31` trang PDF — sống HTTP `200`)
3. **`toan-thu-q4-phu-thi`** — *Hợp Tuyển Phú Thi Quyển 4* (`111,9 KB` nguồn Markdown, `48` trang PDF — sống HTTP `200`)
4. **`so-tay-phep-an-tu-vi`** — *Sổ Tay Đối Chiếu 86 Quy Tắc An Sao & 23 Điểm Khác Biệt* (`45,2 KB` nguồn Markdown, `30` trang PDF — sống HTTP `200`)
5. **`cach-cuc-toan-thu-q1`** — *134 Cách Cục Quyển 1 & 6 Phép Chứng Minh Bất Khả Thi* (`69,0 KB` nguồn Markdown, `47` trang PDF, `323.196 B` — sống HTTP `200`, đo sống `0` dấu `~` qua PR `#355`)
6. **Hai đại tạng gốc** — `tu-vi-dau-so-toan-thu-viet` (`242` tr. PDF, `1.434.390 B`, đo sống `0,59 s`) & `dao-tang-tu-vi-dau-so` (`152` tr. PDF, `1.401.973 B`, đo sống `0,52 s`) đã đóng `#368` trùng lặp, đã gộp ở PR `#370` và **đã xác nhận sống khớp từng byte**.

---

## 4. Hướng mở rộng tiếp theo (sau mốc `60` PR)

1. Xử lý `26` luật Tuần/Triệt `tan_bien_cung.json` ngay sau khi có quyết định phê duyệt.
2. Hoàn tất gộp các PR Việt hóa Ca 301 & telemetry đang mở (`#417`, `#420`), chuyên khảo `33` quét `518.400` lá `toan_thu_q3_sau` (`#421`), và Đợt 64 (`#422`) dọn nốt `Provider:`/`Mô hình:`/`Từ mã:`.
3. Đồng nhất `5` đường dẫn module cũ trong `10_buoc_luan.json` và `Tả Phù`/`Tả Phụ` ở tầng hiển thị khi thuận tiện.

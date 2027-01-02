# 00. Tổng Mục Lục & Kết Quả Thực Chứng Viện Tử Vi (Đợt 1–100 · Mốc `100` PR)

Bản đồ tra cứu nhanh toàn bộ công trình của **Viện Tử Vi Thực Chứng & Tự Điển (`yi-tu-vi`)** — tách bạch **phần tính toán xác định / kiểm chứng toán học** với **di sản kinh nghiệm cổ nhân mang tính xác suất tham chiếu** (tôn trọng tác giả cổ tịch, không phán định số phận cứng, không dữ liệu đời tư, không dùng mô hình ngôn ngữ trong kiểm định).

---

## 1. Bức tranh tổng thể sau mốc `100` PR (nâng từ mốc `90` PR / Danh mục `45` chuyên khảo — vốn nâng từ mốc `80` PR / Danh mục `42` chuyên khảo — vốn nâng từ mốc `60` PR / Danh mục `32` chuyên khảo — lên **`100` PR chuỗi chuyên đề đã gộp** & **`47` chuyên khảo `01..47`**; 2 đại tạng gom ở PR `#370` đã gộp; `#383` và PR đính chính `#495` nằm ngoài bộ đếm; Đợt 47 là trang tổng kết `ai-memory`, không mở PR)

| Mảng | Kết quả đo được |
| --- | --- |
| **Tự điển Lục Thư chữ Hán** | `148 → 342 → 2.721` (Đợt 24) `→ 2.773` (Đợt 33, PR `#350`) `→ 2.841` (Đợt 39, PR `#359`, *Toàn Thư Việt* `99,87%`) `→ 2.891` (Đợt 40, PR `#366`) `→ 2.904` (Đợt 83, PR `#454`, **`100,00%`** `data/tu_vi/**/*.json`, `14.007 / 14.007`) `→ 2.948` (Đợt 84, PR `#456`, **`100,00%`** *Kinh Dịch Tâm Pháp*, `2.286` lượt, đã gộp): *Toàn Thư Việt* đạt **`99,96%`** (`55.267 / 55.289`), *Đạo Tạng 1445 CE* đạt **`99,95%`** (`26.559 / 26.572`), gộp cả hai bộ **`99,96%`**, `tuvidauso-zh` HTML **`100,00%`** (`2.660 / 2.660` theo `#324`; bản hiện tại quét được `2.662` lượt chữ Hán / `634` chữ khác nhau). Đối chiếu độc lập `109` chữ đơn `am_tung_chu` trong `han_viet.json` ↔ Lục Thư: hiện diện **`109 / 109`**, khớp âm đọc **`101 / 109` (`92,66%`)** (`#378`). |
| **Tủ sách PDF `PUBLIC-DOMAIN` trực tuyến** | Đủ **`5 / 5`** ấn phẩm mới trả `HTTP 200 application/pdf` sống trên `kinhdich.online`: `tu-vi-thuc-chung-tong-hop` (`18,1 KB` nguồn Markdown, `11` tr. PDF), `chieu-dom-nhap-cot-q4` (`31` tr. PDF), `toan-thu-q4-phu-thi` (`48` tr. PDF), `so-tay-phep-an-tu-vi` (`30` tr. PDF), `cach-cuc-toan-thu-q1` (`69,0 KB` nguồn Markdown, `47` tr. PDF, `323.196 B`, đã bỏ toàn bộ dấu `~` qua PR `#355`; đo sống xác nhận `0` dấu `~`, `0,46 s`). Đợt 42 (PR `#368`) đã đóng trùng lặp vì 2 đại tạng nhà Minh được gom trọn và đã gộp ở PR `#370` — **đã kiểm sống khớp từng byte**: `dao-tang-tu-vi-dau-so` (`1.401.973 B`, `0,52 s`) và `tu-vi-dau-so-toan-thu-viet` (`1.434.390 B`, `0,59 s`). |
| **Số đếm vét cạn & vá lỗi chạy thật** | Đã lưu số nguyên chính xác `so_la` / `so_la_bi_pha` trên toàn bộ `518.400` lá cho `134` cách cục (PR `#347`); vá `POST /api/tu-vi/case-studies/match` (`bac_si_belt` Tướng Quân `0 → 1.212 nam / 1.188 nữ`, Tam Phương Tứ Chính, `Tả Phù`, `Mộc tam cục`, `Sửu/Mùi`); hồi sinh luật chết duy nhất `51047` (`0 → 408 / 3.600`); xóa `16` trường rò từ nội bộ trong Lục Thư; đồng bộ `embedded_data/tu_vi/` cho toàn bộ `23` bộ nạp chỉ-đọc (`#344` + `#348`) và khôi phục `686` khái niệm Q1 ở `concept_dict.py` (`#349`); PR `#360` (Đã gộp, **đã xác nhận sống `孔仲尼`**) và PR `#375` (Đã gộp) xóa sạch lỗi đảo chữ `孔尼仲 → 孔仲尼` toàn kho; PR `#391` (Đợt 52, **Đã gộp**) chặn dương tính giả `'cung Phụ '` khớp nhầm `'cung Phụ Thê'` và khử trùng không phân biệt hoa/thường trong `expand_search_terms()`; PR `#399` (Đợt 54, **Đã gộp**) mở khóa `#6 tr. 216` (`hoa:thien_phu@khoa`, `ma: 71185`: `mac_dinh = 0`, `trung_chau = 8.928`); PR `#408` (Đợt 57, **Đã gộp**) bổ sung `5` tiểu mục khuyết `muc_trung_chau_q2.json` (`223 → 228`, Ch.5 **`168/168`**), áp dụng `_SUA_THEO_MA_Y` trong `mo_cua_y_da_duyet.py` (giữ `1045654` `cap = ["thai_am", "thien_dong"]`) và mở khóa `3` ý thật mới (`y_mo_cua.json: 411 → 414`); PR `#409` (Đợt 59, **Đã gộp**) tách bổ sung `polarity` & `auspiciousness` trong `nhap_cot_tien_kinh_tong_doan.json` (giữ `category` cũ). |
| **Bằng chứng toán học & văn bản (Đợt 28–100)** | `4` ngoại lệ `0 / 518.400` Q2/Q3 (`#175, #270, #10228, #10229`, `#331`); `6` mâu thuẫn độ sáng nội tại Q2↔Q3 (`#10018, #10341, #10453, #10700, #10793, #10921`, `#332`); `150/150` ô an Tử Vi, `18/123` lệch Q2↔Q3 & `114` lá mẫu Q4 (`#353`); Tứ Hóa `26` sách (`#356`) & `3` bản *Toàn Thư* chỉ rẽ ở `Canh` + `8` cặp đa biến thể (`#377`); cây phả hệ `5` bảng độ sáng (`TB↔LGCT = 146/147 = 99,32%`, `TT_Q2↔TT_Q3 = 105/123 = 85,37%`, `#378`); kiểm toán `thuat_ngu_chi_muc.json` (`106` sách, `670` mục, `1.405.840` lượt, `#375`); quét vét cạn `518.400` lá cho `18` `khong_the_co` Q1 (**`#6 tr. 216` đạt `8.928` lá dưới phái `trung_chau`**, `#382`); kiểm toán khép kín `goc_khi` – `nhan_cau_sach` – `dong_dang` (`91 + 3 + 3 = 97`, `0` lệch hai chiều, `#384`); Đợt 50 đối chiếu `85` biệt danh khai phá ↔ `star_aliases.json` (`15/18` khớp, `2` cặp trùng hoa/thường có chủ đích cho `detect_stars()`, `#386`); Đợt 51 kiểm toán Q4 *Chiếu Đởm* / *Nhập Cốt* (`203` dòng thô = `167` thuần + `20` tràn `Tử Vi` chứa `2` nhãn `Lục nhật:` + `16` tạp âm ngoài tràn, `#388`); Đợt 56 kiểm toán `muc_trung_chau_q2` & `65` luật `trung_chau_hoa_dieu` (`37/39` cặp `trung_chau`, `65/65` kích hoạt, `#407`); Đợt 58 kiểm toán dấu vân `nhan_cau_sach`/`y_mo_cua` (`9/9` `"nhân cung"` khớp sau `sua_chu_in_sai`, `3` lệch `tu-vi-ham-so`: `5834, 5903, 17760`) & quét OCR `cung Phụ Thê` (`re.I`: `10` dòng / `12` lượt, `#410`); Đợt 60 kiểm toán `6` bảng lõi (`so_luat_goc` `86/98`, `cach_cuc_named` `40/17`, `thu_vien` `59`, `10_buoc_luan` `10`, `chinh_tinh` `14`, `sao_dinh_nghia` `3+14+6`, `#412`). **Khép kín `100%` `10/10` bảng luật lõi trên `518.400` lá** (`#421`, `#428`, `#430`, `#433`, `#437`), mở rộng sang `20` cách cục đặt tên + `6` CDK (`#440`), `18/19` Phi Tinh *Chiếu Đởm Kinh* (`#439`), `chart_strength()` `3` bảng độ sáng (`#443`), `Đẩu Quân` / `Hỏa–Linh` / `Thiên Lương` (`#445`), `14` cặp phụ tinh (`#451`), **Tết Đinh Mùi 2027** (`#470`), ***Vô Chính Diệu* / *Tuần–Triệt–Tam Không* / `sao_q3`** (`#472`), **`hoa_ky.py` / `than_cu.py` / `vong_doi.py`** (`#473`), ***Trường Sinh* / *Đại Vận* / *Tiểu Hạn* / *Mệnh–Thân Chủ*** (`#486`, đính chính cặp `Dần + Tuất` ở `#495`), và **`hop_tuoi_dau_nam` `3.600` cặp + trục *Cương–Nhu*** (`#497`). **Năm lỗi chạy thật đã vá & gộp:** `#425` (`nguyet_do.py` `toi:*`, cứu `1.224 / 6.312` lá `#60260` = `19,39%`), `#432` (`tan_bien_cung.json` `#20489` `"toi"` → `"toi:thai_am"`, bỏ `26.208 / 43.200` dương tính giả = `60,67%`), `#451` (`bo_phu_tinh.py:build_all_stars()` gom `sao_nho`, khôi phục `an_quy` `0 → 144.000` lá `du_cap` = `27,7778%`), **`#476`** (`hoa_ky.hanh_menh_tu_la()` dùng đúng `NAP_AM_MAP`, khôi phục `Liêm Trinh@Hợi + Thủy mệnh`: `0 → 1.536` / `highlights` `0 → 528` / `duyen` `0 → 144`), và **`#496`** (`hop_hon._tu_vi_compat()` fallback `cuc_name` từ `build_la_so_input()`: đồng Cục `56 → 60`, sinh Cục `74 → 82`). Đồng bộ `5` đường dẫn module cũ + bước 8 trong `10_buoc_luan.json` (`#487`). Đính chính `an_quy` & `4183/13` (`#453`). **Việt hóa sạch UI, `Phu Thê`/`cung_sau` & OpenAPI** (`#417`, `#420`, `#422`, `#427`, `#434`, `#441`, `#449`, `#462`, `#471`, `#481`, `#482`, `#489`, `#493`, `#498`; **`0` lộ mã nội bộ trên `/tu-vi` của `/openapi.json` sống** và đã xác nhận sống `#462` trên `kinhdich.online`). Tổng mục lục được cập nhật ở Đợt 43 (`#373`), Đợt 53 (`#393`), Đợt 55 (`#405`), Đợt 65 (`#424`), Đợt 76 (`#457`), Đợt 94 (`#488`) và Đợt 101. |
| **Điểm giữ chờ quyết định** | Giữ nguyên `26` luật Tuần/Triệt `tan_bien_cung.json` chờ phê duyệt; giữ khóa *Florence Campbell 1931* đến `2027-01-01`. |

---

## 2. Danh mục `47` chuyên khảo đã gộp (`docs/nghien-cuu-tu-vi/`)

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
| 33 | `33-KIEM-CHUNG-518400-LA-TOAN-THU-Q3-SAU.md` | Quét vét cạn `518.400` lá cho `60` luật `the` & `100` luật `nam` (`toan_thu_q3_sau.json`) | Đã gộp (`#421`) |
| 34 | `34-KIEM-CHUNG-518400-LA-TOAN-THU-Q1-Q2-Q3.md` | Quét `518.400` lá `1.807` luật *Toàn Thư* Q1–Q3 (`3` luật chết mới `10081/10082/10102`, lỗi `toi:*`) | Đã gộp (`#428`) |
| 35 | `35-KIEM-CHUNG-518400-LA-NGUYET-DO-VA-HAM-SO-HAN.md` | Quét `518.400` lá `nguyet_do` (`371`) & `ham_so_han` (`122`, `3` luật tắt trắng theo bảng sáng) | Đã gộp (`#433`) |
| 36 | `36-KIEM-CHUNG-518400-LA-TAN-BIEN-VA-LUAT-VAN-HAN.md` | Quét `518.400` lá `tan_bien_cung` (`767`) & `luat_van_han` (`54`, phát hiện lỗi `#20489`) | Đã gộp (`#430`) |
| 37 | `37-KIEM-CHUNG-518400-LA-TRUNG-CHAU-Q1.md` | Quét `518.400` lá `1.173` luật `trung_chau_q1.json` — khép kín `100%` kho luật lõi | Đã gộp (`#437`) |
| 38 | `38-XAC-SUAT-THAT-20-CACH-CUC-DAT-TEN-VA-6-CDK.md` | `20` cách cục đặt tên (`THEO_KHOP_LA` & `5` bảng Tứ Hóa) + `6` CDK (`518.400` lá) | Đã gộp (`#440`) |
| 39 | `39-GIAI-PHAU-TOAN-HOC-CHIEU-DOM-KINH-18-PHI-TINH-518K.md` | Giải phẫu `18/19` Phi Tinh *Chiếu Đởm Kinh* (`S ∈ {6,8,10,12}`), `10` cung & `36` *Thiên Quan* | Đã gộp (`#439`) |
| 40 | `40-KIEM-CHUNG-CHART-STRENGTH-3-SACH-Q4-PHU-THI-VA-SUA-CUNG-518K.md` | `chart_strength()` `3` bảng độ sáng (`64% / 87,33% / 100%`), `q4_phu_thi` & `sua_cung_ham_so` | Đã gộp (`#443`) |
| 41 | `41-BA-DINH-LY-DAI-SO-DAU-QUAN-HOA-LINH-VA-THIEN-LUONG-518K.md` | Ba định lý đại số: *Đẩu Quân* (`6–6`), `3` lối *Hỏa–Linh* & phái *Thiên Lương* | Đã gộp (`#445`) |
| 42 | `42-VA-LOI-THIEN-QUY-BO-PHU-TINH-VA-XAC-SUAT-14-CAP-518K.md` | Vá `thien_quy` bị rơi (`0 → 144.000` lá `du_cap`) & tỷ lệ nền `14` cặp phụ tinh | Đã gộp (`#451`) |
| 43 | `43-LUU-NIEN-12-THANG-TET-2027-DINH-MUI-518K.md` | Lưu niên `12` tháng Tết Đinh Mùi `2027` (`2027-02-06`, `5` phái Tứ Hóa × `518.400` lá) | Đã gộp (`#470`) |
| 44 | `44-VO-CHINH-DIEU-TUAN-TRIET-VA-SAO-Q3-518K.md` | *Vô Chính Diệu*, mượn sao đối cung (`nhàn` tr.31), *Tuần–Triệt–Tam/Tứ Không* & `sao_q3` | Đã gộp (`#472`) |
| 45 | `45-HOA-KY-THAN-CU-VA-BAY-TY-LE-NEN-VONG-DOI-518K.md` | Kiểm toán `hoa_ky.py × 3` bảng (`NAP_AM_MAP`), `than_cu.py` & bẫy vòng đời (`65,7407%`) | Đã gộp (`#473`) |
| 46 | `46-VONG-TRUONG-SINH-DAI-VAN-TIEU-HAN-VA-MENH-THAN-CHU-518K.md` | *Trường Sinh* (`180°` *Thổ Ngũ Cục*), *Đại Vận*, *Tiểu Hạn* (`0%` vs `16,6667%`) & *Mệnh Chủ* (cặp `Dần + Tuất`) | Đã gộp (`#486`, đính chính `#495`) |
| 47 | `47-HOP-HON-TRUC-CUONG-NHU-VA-HOP-TUOI-3600-CAP.md` | `hop_tuoi_dau_nam` (`3.600` cặp, lệch `+0,5417`, `2,37×`), trục *Cương–Nhu* & lệch khóa `cuc` | Đã gộp (`#497`) |

---

## 3. Tủ sách Tử Vi `PUBLIC-DOMAIN` trực tuyến (API `export-pdf`)

1. **`tu-vi-thuc-chung-tong-hop`** — Tổng tập 8 chuyên khảo đầu (`18,1 KB` nguồn Markdown, `11` trang PDF — sống HTTP `200`)
2. **`chieu-dom-nhap-cot-q4`** — *Chiếu Đởm Kinh & Nhập Cốt Tiên Kinh* Q4 (`63,6 KB` nguồn Markdown, `31` trang PDF — sống HTTP `200`)
3. **`toan-thu-q4-phu-thi`** — *Hợp Tuyển Phú Thi Quyển 4* (`111,9 KB` nguồn Markdown, `48` trang PDF — sống HTTP `200`)
4. **`so-tay-phep-an-tu-vi`** — *Sổ Tay Đối Chiếu 86 Quy Tắc An Sao & 23 Điểm Khác Biệt* (`45,2 KB` nguồn Markdown, `30` trang PDF — sống HTTP `200`)
5. **`cach-cuc-toan-thu-q1`** — *134 Cách Cục Quyển 1 & 6 Phép Chứng Minh Bất Khả Thi* (`69,0 KB` nguồn Markdown, `47` trang PDF, `323.196 B` — sống HTTP `200`, đo sống `0` dấu `~` qua PR `#355`)
6. **Hai đại tạng gốc** — `tu-vi-dau-so-toan-thu-viet` (`242` tr. PDF, `1.434.390 B`, đo sống `0,59 s`) & `dao-tang-tu-vi-dau-so` (`152` tr. PDF, `1.401.973 B`, đo sống `0,52 s`) đã đóng `#368` trùng lặp, đã gộp ở PR `#370` và **đã xác nhận sống khớp từng byte**.

---

## 4. Hướng mở rộng tiếp theo (sau mốc `100` PR)

1. Xử lý `26` luật Tuần/Triệt `tan_bien_cung.json` ngay sau khi có quyết định phê duyệt.
2. Hoàn tất gộp các PR đã `ĐẠT` kiểm toán độc lập đang chạy kiểm tự động: Chuyên khảo `48` kiểm toán hệ `Phu Thê` `518.400` lá + `17.280` lá sống (`#502`) và dọn `3` chuỗi `Phu Thê` (`#503`).
3. Phối hợp tránh trùng với nhánh nội bộ đang xử lý lỗi thiếu khóa `"Kỵ"` ở `engine/tu_vi/phu_the/nen.py:182` (`0 → 35.424 / 518.400` lá = `6,8333%`), đồng thời lập phương án hiệu chỉnh `5` luật `v4` bất khả (`Q14, Q15, Q21, Q23, Q24`), lệch vòng sao `Q26` và thiên lệch `HUNG THẮNG` (`8,13×`).
4. Bổ sung nguồn đã duyệt cho `Thân cư Mệnh` và `Thân cư Tài Bạch` (`1` mục nguồn mỗi cung) và nghiên cứu chuyên sâu `van_han.py` / `do_hinh_co.py`.

---

## 5. Bổ sung Đợt 101–127 — Mốc `125` PR đã gộp & `57` chuyên khảo (`01..57`)

Giữ nguyên các mục `1–4` của mốc `100` PR ở trên để tương thích toàn bộ khóa hồi quy trước đó; dưới đây là phần nối tiếp đã gộp lên `main` (`#502..#552`, trong đó PR anh em `#507` nằm ngoài bộ đếm gốc của Viện như `#495`; cộng thêm `#508` của Đợt 101 đủ tròn `25` PR: `100 + 25 = 125`):

### 5.1. Danh mục `10` chuyên khảo mới (`48..57`)

| STT | Tệp báo cáo | Chủ đề chính | PR đã gộp |
| ---: | --- | --- | --- |
| 48 | `48-KIEM-TOAN-HE-PHU-THE-518K-VA-BAY-HUNG-THANG.md` | Kiểm toán hệ *Phu Thê* trên `518.400` lá và `17.280` lá sống (`HUNG THẮNG 8,13×`) | `#502` |
| 49 | `49-PHI-HOA-TU-HOA-TRUNG-PHUNG-VA-THIEN-THUONG-SU-518K.md` | *Phi Hóa* Tứ Hóa trùng phùng & *Thiên Thương / Thiên Sứ* trên `518.400` lá | `#509` |
| 50 | `50-NGU-HANH-SAO-TAI-CUNG-VS-3-BANG-DO-SANG-168-O.md` | Kiểm định `sao_tai_cung()` × `3` bảng độ sáng (`168` ô, `20.000` hoán vị) | `#510` |
| 51 | `51-HANH-PHU-3-SAO-SONG-HANH-VA-PHAN-RA-HUNG-THANG-Q27.md` | Bác bỏ hành phụ `3` sao song hành & phân rã thiên lệch `HUNG THẮNG` (`Q27`) | `#515` |
| 52 | `52-KIEM-DINH-4-CAU-TRUC-AN-BANG-DO-SANG-168-O.md` | Kiểm định `4` cấu trúc ẩn bảng độ sáng (`168` ô; đối cung *Tân Biên* `p=0,00005`, *Trung Châu* `p=0,0013`, *Toàn Thư* `p=0,011749`) | `#517` |
| 53 | `53-DINH-LY-TACH-DOI-NHAT-NGUYET-VA-12-SAO-168-O.md` | Định lý tách đôi *Nhật–Nguyệt* & `12` sao (`91,04%–96,0%`, `p=0,00005–0,00015`) | `#518` |
| 54 | `54-NHOM-DOI-XUNG-D12-KLEIN4-VA-15-CAP-TRUC-168-O.md` | Nhóm đối xứng `D₁₂`, `Z₂ × Z₂` (*Tân Biên*) & cặp trục *Tứ Mộ* (*Trung Châu*) | `#529` |
| 55 | `55-PHA-HE-D12-5-BANG-CHINH-TINH-VA-46-O-PHU-TINH.md` | Phả hệ `D₁₂` trên `5` bảng chính tinh & `46` ô phụ tinh (`180°`: `36/46 = 78,26%`) | `#532` |
| 56 | `56-GIAI-PHAU-DUONG-CONG-VAN-HAN-LIFE-ARC-VA-ANCHOR-15.md` | Đường cong `life_arc` (`diem_quay = 100%`, `TĨNH = 0%`) & lệch tháng âm `2026` | `#537` |
| 57 | `57-DAI-SO-LUU-NGUYET-NGU-HO-DON-VA-TRUNG-DIEP-LUU-TRU.md` | Đại số *Lưu Nguyệt* (`30/60` mất phụ tinh), đẳng thức `Z₁₂` lưu trú & *parity* `17,3333%` | `#550` |

### 5.2. Các bản vá lỗi chạy thật, cập nhật mục lục & dọn sạch phát ngôn đã gộp (`#503..#552`)

- **Vá thuật toán & dữ liệu sống:**
  - `#507` *(nhánh anh em)*: khôi phục khóa `"Kỵ"` ở `engine/tu_vi/phu_the/nen.py:182` (`0 → 35.424 / 518.400`).
  - `#531` (Đợt 117): sửa `Q26` khôi phục *Bạch Hổ* qua `thai_tue_belt`, gỡ sao lạc *Phi Xà* (`240 → 600 / 17.280`) & trung tính hóa `Q22`/`Q128`.
  - `#536` (Đợt 119): `CungPhuTheBacPhaiPanel.vue` `ruleColor()` ưu tiên `is_neutral` trước `is_cat`.
  - `#539` (Đợt 121): thống nhất ưu tiên `is_neutral` cho `Q40` (`576 → 0` lọt `diem_cat_cross`).
  - `#547` (Đợt 124): trung tính hóa nhánh cân bằng `Q103` (`3.650 → 0` cảnh báo oan trên `518.400` lá; trên `3.650` lá cân bằng, trục `HUNG THẮNG / CÁT THẮNG / HÒA`: `2.112 / 1.094 / 444 → 1.612 / 1.538 / 500`).
  - `#551` (Đợt 126): an đủ `4` phụ tinh hóa được ở `luu_nguyet_rhythm()` (`30/60 → 0/60` tháng, `36/240 → 0/240` ô mất cung đích).
  - `#552` (Đợt 127): `tu_tuc_reader.py` nhận mã chuẩn `ham_tri` (`+960 / 17.280` lá, đổi `xu_huong` `624` lá) & Việt hóa `GIAM_CON` (`6.872 → 0` rò `snake_case`).
- **Bảo mật, quyền riêng tư, mục lục & đóng `Ca 303`:**
  - `#503` (Đợt 104), `#508` (Đợt 101 — tổng mục lục mốc `100` PR & `47` chuyên khảo), `#512` (Đợt 108 — gỡ `10` ghi chú riêng), `#520` (Đợt 113), `#523` (Đợt 110), `#527` (Đợt 114 — sửa offset *Phu Thê* `−2`), `#530` (Đợt 116), `#543` (Đợt 122 — đóng trọn `2` P1 của `Ca 303`), `#545` (Đợt 123 — làm sạch `4` tệp JSON công khai Q4).
  - Các PR nối tiếp sau mốc `125` (`#554..#594`) đã được tổng hợp đầy đủ tại **Mục 6** bên dưới.

---

## 6. Mốc `145` PR & `63` Chuyên Khảo Đã Gộp (bổ sung `#554..#594`, đúng `+20` PR sau mốc `125`)

> **Quy ước kiểm đếm:** `125` (trước `#554`) `+ 20` PR đã gộp (`#554, #556, #557, #559, #561, #562, #565, #569, #570, #571, #572, #575, #576, #578, #582, #586, #590, #591, #593, #594`) `= 145` PR chuỗi chuyên đề đã gộp; **`63`** chuyên khảo (`01..63`). Các PR nối tiếp sau mốc này (`#596, #599, #603, #604, #608, #612`) đã gộp và được tổng hợp tại **Mục 7** bên dưới.

### 6.1. `6` chuyên khảo mới đã gộp (`58..63`)

| STT | Tệp báo cáo | Chủ đề & phát hiện cốt lõi | PR |
| ---: | --- | --- | --- |
| 58 | `58-KIEM-DINH-17-DINH-LY-DANG-SON-VA-4-DO-HINH-CO.md` | Kiểm định `161` ô *Toàn Thư Hán* (`N = 20.000`, `Bonferroni α₁₂ = 0,004167`: chỉ *Ngũ Hành sao × cung* `r = 0,2555`, `p = 0,00305` đạt) & `4` đồ hình cổ (*Lạc Thư* duy nhất mod `D₄`) | `#561` |
| 59 | `59-DINH-LY-TACH-CHAN-LE-TOAN-KHONG-VA-SO-DO-3-MO-DUN-GIA-DINH.md` | Định lý tách chẵn–lẻ `Z₁₂ → Z₂` trên `dang_son_truc.py` (`both_month = 0`, `both_hour = 0`, `tro + hoai <= 4`) & tỷ lệ nền `17.280` lá của `3` mô-đun gia đình | `#569` |
| 60 | `60-DAI-SO-SONG-LA-DA-TY-VA-GIO-MAT-TROI-6-TINH-VN.md` | Song lá Dạ Tý `d ↔ d+1`: chỉ `Cục 2` giữ nguyên `14` chính tinh (`336/696 = 48,2759%` cặp chẵn→lẻ); giờ Mặt Trời thật đẩy `12,54%–21,70%` giờ `23h` ra khỏi khung `23h` tại `6` tỉnh VN | `#571` |
| 61 | `61-KIEM-TOAN-BO-LOC-AN-TOAN-CAU-SACH-VA-CROSS-SCHOOL-7-CO-THU.md` | Kiểm toán `2` bộ lọc an toàn trên `4.029` mục `7` cổ thư (`co_benh_nang = 52/220`, `_NANG = 98/220`), phát hiện điểm mù `ma=71145` (*"tự hại"*) | `#575` |
| 62 | `62-KIEM-TOAN-HOP-NHAT-4-BO-LOC-AN-TOAN-VA-TOAN-THU-Q2-DONG.md` | Hợp nhất `3` bộ lọc (`union = 177`), `99/220 (45%)` khớp regex so với `121/220 (55%)` chỉ gắn thẻ tĩnh; kiểm kê `toan_thu_q2._nang()` động (`{benh_nang: 36, loi_che: 17, none: 411}`) | `#582` |
| 63 | `63-KIEM-TOAN-CASE-MATCHER-HIGHLIGHTS-VA-CUNG-SAO-MAPPING.md` | Đo vét cạn `518.400` lá: `case_matcher` khớp `133.632` (`25,7778%`), `tu_lo_dung_manh` phóng đại `6,12×` (`43.200` vs `7.056`); `highlights` `cung_ruc_ge_2 = 100,0%` & lỗi thiếu `thien_quy` từ `sao_nho`; `cung_sao_mapping` phủ `168/168` lưới chính tinh | `#593` |

### 6.2. Các bản vá an toàn, bảo mật, kỹ thuật & mục lục đã gộp (`14` PR)

- **An toàn tâm lý & đóng các ca kiểm định `303b`, `303d`, `303e`:**
  - `#556` (Đợt 129, `2d6ddbaf`): đóng `P1 #1` của `Ca 303b` — làm sạch `691 → 0` vết lộ nội bộ trên `15` JSON + `ngu_hanh_nen` (tiêu đề PR: `71+`), `/api/tu-vi/star-profiles` & `ChinhTinhLibraryPanel`.
  - `#557` (Đợt 130, `f2611362`): đóng `P1 #2` của `Ca 303b` — khôi phục dấu tiếng Việt cho `54/99` thẻ Oracle Tử Vi.
  - `#565` (Đợt 132, `ae7adb24`): gỡ đường dẫn máy cá nhân khỏi `source_image` & `source_project` trong `2` tệp `cards.json` Oracle.
  - `#572` (Đợt 137, `74369533`, `P0`): gỡ cụm từ tự sát / chết ở xứ người / định mệnh cứng ở `phu_the_partner_traits.py`.
  - `#576` (Đợt 140, `93d2709d`): bịt điểm mù `ma=71145` (*"tự hại"*) & `14` từ nặng trong `cross_school._BENH_NANG_RE` + `cau_sach._NANG`, làm mềm `cung_lien_quan.py`.
  - `#578` (Đợt 138, `b531a053`): dọn trọn `11` lỗi `P1` còn sót + `9` dòng bổ sung ở `phu_the_partner_traits.py` (`37/37` khóa).
  - `#586` (Đợt 144, `93d3fd98`): đóng `Ca 303d` (`P0/P1`) — lọc sạch từ ngữ tự sát/tự hủy/gieo mình & vết nội bộ trên trọn `91/91` sao sống của `GET /api/tu-vi/vong-sao` (bảo toàn `Tự tử = con nuôi` & Markdown `\n\n`).
  - `#590` (Đợt 141, `5a53eeca`): chặn nốt `ma=71144` (*"chán sống"* — hoàn tất `2/2` thẻ `tu_hai`), làm mềm `cung_lien_quan.py` & `lien_cung.py`.
  - `#591` (Đợt 145, `e0a89855`): đóng `Ca 303e` (`P2`) — trả `HTTP 422` tiếng Việt cho `8` cổng Tử Vi lỗi datetime (gồm cả khoảng trắng hai đầu) & lọc allowlist công khai trên `POST /api/tu-vi/safety-check`.
- **Sửa lỗi chức năng, Việt hóa & cập nhật mục lục:**
  - `#554` (Đợt 128, `7c9099a3`): dọn `P2` của `#545` và `10_buoc_luan.json`.
  - `#559` (Đợt 107, `af4d974c`): cập nhật Tổng Mục Lục mốc `125` PR & `57` chuyên khảo.
  - `#562` (Đợt 133, `5d58687b`): Việt hóa chi trong `tu_tuc_reader.py` & dọn `10_buoc_luan` / `thien_quan_36` / `chieu_dom_kinh`.
  - `#570` (Đợt 135, `c543788f`): Việt hóa nhãn sao `dao_hoa_field.mo_ta` (`1.882 → 0` rò `snake_case`).
  - `#594` (Đợt 147, `93bcded0`): vá `3` phát hiện từ Chuyên khảo `63` — `highlights._cung_sang_toi()` dùng `bo_phu_tinh.build_all_stars()` đếm đủ `thien_quy` từ `sao_nho`, `cung_sao_mapping.py` mở SQLite `?mode=ro`, và trung tính hóa đại từ `case_matcher.py`.

---

## 7. Mốc `151` PR & `65` Chuyên Khảo Đã Gộp (bổ sung `#596..#612`, đúng `+6` PR sau mốc `145`)

> **Quy ước kiểm đếm:** `145` (Mục 6) `+ 6` PR chuỗi chuyên đề đã gộp (`#596, #599, #603, #604, #608, #612`) `= 151` PR đã gộp; **`65`** chuyên khảo (`01..65`). Ghi chú nhánh anh em ngoài bộ đếm cùng cửa sổ: `#600` (`d6f03b2f`), `#602` (`04ef45e8`, vá giới hạn năm `1850–2149` & `3-layer/from-birth` trả `422` hậu `#591`), `#606` (`dee3397a`, `engine/tinh_duyen`), `#607` (`2de9c8ec`).

### 7.1. `2` chuyên khảo mới đã gộp (`64..65`)

| STT | Tệp báo cáo | Chủ đề & phát hiện cốt lõi | PR |
| ---: | --- | --- | --- |
| 64 | `64-KIEM-TOAN-INTERPRETATION-CUNG-READING-VA-DEEP-CUNG.md` | Quét vét cạn `518.400` lá ở `interpretation.py`: trước `#599` nhánh `challenging <= -5` chết (`0%`, `min = -3, max = 49, mean = +23,3933`) và rơi `Tứ Hóa` phụ tinh ở `259.200/518.400 (50,0%)` lá; `cung_reading.py` ở mức chuỗi thô Q3 `2/2` khớp nhầm chữ `"Thân"` (*tâm thân*, `_scan_q3_for_palace()` bỏ qua do không kèm chính tinh) | `#596` (`d4a68186`) |
| 65 | `65-DAI-SO-DUYEN-DAO-HOA-VAN-VA-6-CUC-THAI-DO-SO-PHAN.md` | Quét vét cạn `518.400` lá: `thai_do_so_phan.py` có `4/6` cực thống trị chết (`0%`, `noi_ngoai > 0 = 100,0%`); `duyen.py` `muộn/kén chọn = 59,2917%`, `dao_hoa_ge_1 = 52,5463%`, `dao_hoa_van` cố định `4/12` năm trên `12/12` Mệnh, phát hiện khóa chết `'dao_hoa'` | `#612` (`6d35fdcf`) |

### 7.2. `4` bản vá & mục lục đã gộp (`#599, #603, #604, #608`)

- `#599` (Đợt 149, `c24e0815`): chuẩn hóa ngưỡng `verdict` của `interpretation.py` (`<= 13 / 14..34 / >= 35` = `14,67% / 60,67% / 24,67%`), giữ đủ `4/4` `Tứ Hóa` (gồm phụ tinh `dict.fromkeys`), đồng bộ `Luan12Cung.vue:31-32`.
- `#603` (Đợt 150, `eac84b4c`): dọn `P2` từ `#590/#591/#594` — bỏ `*` thô & làm mềm câu `cung_lien_quan.py`/`lien_cung.py`, siết chặt `cung_sao_mapping.py` với `Path.resolve().as_uri() + "?mode=ro"`, chặn `<details>` rỗng ở `GhiChuLaSo.vue`.
- `#604` (Đợt 151, `5c684847`): làm sạch `cung_sau.py` (`Tứ Sát → Lục Sát`, bỏ cụm hạ thấp cổ & thẻ nội bộ), bỏ giới hạn `cung == "tat_ach"` ở `chu_de.py:90,190` (khóa hồi quy giả lập `"chán sống"` ngoài `tat_ach`), siết `cross_school._BENH_NANG_RE` (`0/10` chuỗi lành tính trong bộ test bị chặn oan).
- `#608` (Đợt 142, `125dd45c`): cập nhật Tổng Mục Lục mốc `145` PR & `63` chuyên khảo.

---

## 8. Mốc `161` PR & `69` Chuyên Khảo Đã Gộp (bổ sung `#614..#633`, đúng `+10` PR sau mốc `151`)

> **Quy ước kiểm đếm:** `151` (Mục 7) `+ 10` PR chuỗi chuyên đề đã gộp (`#614, #616, #617, #619, #620, #623, #625, #628, #629, #633`) `= 161` PR đã gộp; **`69`** chuyên khảo (`01..69`). Ghi chú nhánh anh em ngoài bộ đếm cùng cửa sổ: `#624` (`15b8f35f`, làm sạch `/api/yi-wiki/search`).

### 8.1. `4` chuyên khảo mới đã gộp (`66..69`)

| STT | Tệp báo cáo | Chủ đề & phát hiện cốt lõi | PR |
| ---: | --- | --- | --- |
| 66 | `66-DAI-SO-SONG-HANH-LUU-TRU-VA-DO-PHU-DOC-TIEN-TRINH.md` | Song ánh `Lộc Tồn ↔ Lưu Văn Xương (+3) ↔ Lưu Văn Khúc (2−Xương mod 12)` (`100/100` cặp Can, `1.368/3.600 = 38,00%`), `song_ky = 10% / 12%`, `76` sao bỏ sót ở `per_cung_reading.py`, độ phủ thực `doc_tien_trinh` (gồm `ma_dong()`): `def 97,09%`, `cung 39,79%`, `165/168` chính tinh | `#616` (`e7688fa0`) |
| 67 | `67-DAI-SO-DAU-QUAN-THIEN-LECH-VONG-DOI-GIA-DAO-VA-THAN-CU.md` | Đẳng thức Đẩu Quân `(ln + 2 − Mệnh) mod 12` (`1.728/1.728`); `vong_doi.py` có `luu_y` không kèm tích cực Nam `30,56%` / Nữ `54,63%`; `gia_dao.py` `4/12` năm & `51,47%` cặp có `≥ 1` `"cân"`; `than_cu.py` `6/6` cung (`4/6` mới có `1` nguồn) | `#619` (`223db47f`) |
| 68 | `68-DAI-SO-DV-PHU-THE-NIEN-GIAI-CHET-VA-THIEN-QUAN-36.md` | Nhánh chết chẵn–lẻ `Niên Giải` (`0/240`) trong `dai_van_luu_nien_phu_the.py`, `470.304/518.400 (90,7222%)` lá dính `≥ 1` ĐV `canh_bao` Phu Thê; `thien_quan_typology.py` `24/36` chưa định danh & `36/36` `khac_phu_mau` thô; `cdk_noi_tam.py` `19/19`; `so_sanh_6_phai` `0/240` rơi ô | `#623` (`1863995f`) |
| 69 | `69-KIEM-TOAN-SOAT-BAI-NGU-HANH-NEN-VA-BIEN-TAP.md` | `soat_bai.py` vùng mù `22/61` sao (`vi_tri()` chỉ phủ `39/61`), va chạm `'quan phu'`, `'Tam hợp Thổ'` hoa/thường (`L248`); `ngu_hanh_nen.py` `25/25`, `5/5`, `45/168` ô lệch độ sáng; `bien_tap.NANG_LOI` `4/6` chặn oan vs `1/6` | `#633` (`98e02864`) |

### 8.2. `6` bản vá an toàn, bảo mật & mục lục đã gộp (`#614, #617, #620, #625, #628, #629`)

- `#614` (Đợt 154, `009b6727`): làm mềm cổ văn `cung_sau.py`, bỏ khóa chết `'dao_hoa'` ở `duyen.py` và chú thích nhịp `4/12` năm.
- `#617` (Đợt 156, `805a89bb`): mở `sqlite3` `?mode=ro` ở `doc_tien_trinh.py`, `try/finally` ở `hoa_dieu.py`, bỏ `'dao_hoa'` ở `tu_tuc_reader.py`, dọn `lien_cung.py`.
- `#620` (Đợt 152, `053d31de`): cập nhật Tổng Mục Lục mốc `151` PR & `65` chuyên khảo, đính chính `#556` (`691 → 0`).
- `#625` (Đợt 159, `a61f3ce1`): **đóng `[QA Ca 303g]` (`P0/P1`)** — thêm `_SAFETY_REPLACEMENTS` trong `ngu_uan.py:sanitize_public_text()`, bọc `co_ban` và gỡ `27` khóa `founder_verified` trên `/api/tu-vi/star-profiles` (`33 → 0` vết tự hại, bảo toàn `'Tự tử (con nuôi)'`).
- `#628` (Đợt 160, `1b78825c`): làm sạch hiển thị `get_archetype()` của `thien_quan_typology.py` (giữ nguyên JSON thô và khóa `iron_rule_note`/`paradigm_note`) & ghi chú chẵn–lẻ `0/240` `Niên Giải`.
- `#629` (Đợt 161, `df6e5a05`): chặn `'gieo mình xuống sông'` (`linh_xuong_da_vu`) và `'thắt cổ'` (`cu_hoa_kinh`, bảo toàn `'thắt cổ chai'`) qua `sanitize_public_text()` ở `cach_cuc_sach.loi_doc()`, `analyzer.py`, `cach_cuc_named.py`.

---

## 9. Mốc `183` PR & `79` Chuyên Khảo Đã Gộp (bổ sung `#643..#698`, đúng `+22` PR & `+10` chuyên khảo sau mốc `161`)

> **Quy ước kiểm đếm:** `161` (Mục 8) `+ 22` PR đã gộp (`10` chuyên khảo `70..79` + `12` bản vá/bảo mật/mục lục) `= 183` PR; **`79`** chuyên khảo (`01..79`). Khép kín **100%** kiểm toán mã nguồn Python không bị khóa của `engine/tu_vi/` (`engine/tu_vi/*.py` + `paradigm/` + `phu_the/`); `2` tệp giữ nguyên chỉ-đọc ngoài phạm vi sửa là `psychological_safety.py` và `report_pdf.py`. Kiểm định live `d12a96c4` xác nhận **`ĐẠT ĐÓNG CA 303` (`0 P0 / 0 P1 / 0 P2`)**.

### 9.1. `10` chuyên khảo mới đã gộp (`70..79`)

| STT | Tệp báo cáo | Chủ đề & phát hiện cốt lõi | PR |
| ---: | --- | --- | --- |
| 70 | `70-KIEM-TOAN-DO-NAM-SVG-XUAT-XU-DANH-MUC-VA-CDK-CACH-CUC.md` | `do_nam_svg.py` rơi `▸ Khoa` năm Nhâm (`"Tả Phụ"` vs `"Tả Phù"`), `provenance.py` (`10` mục), `danh_muc.py` (`59` sách), `cdk_cach_cuc_matcher.py` (`19` khóa, `798/1.728 = 46,18%`) | `#647` (`895f771e`) |
| 71 | `71-KIEM-TOAN-HOA-LINH-CHU-DE-LOI-HAN-VA-DOC-SAU-NEN.md` | `hoa_linh_phai.py` (`288` ca), `chu_de.py` (`5/5` cung tay lệch tam phương), `loi_han.py` (`122` dòng, lỗi `'1990'`), `doc_sau_nen.py` (`flock` + `os.replace`) | `#649` (`a3822ee6`) |
| 72 | `72-KIEM-TOAN-PHU-THE-TRAITS-DANG-SON-TRUC-VA-FEEDBACK.md` | `phu_the_partner_traits.py` (`28/104` rỗng `"trait"`, `12` `*_X_single` bắn nhầm `468/1.728`), `dang_son_truc.py` (`144` cặp `1:1:1`), `phu_the_signals.py`, `feedback_store.py` | `#655` (`2119216b`) |
| 73 | `73-KIEM-TOAN-VIET-NAMES-ALIASES-BO-PHU-TINH-VA-VONG-SAO.md` | `viet_names.py` (`108` khóa / `114` sao), `star_aliases.py`/`bo_phu_tinh.py` mở SQLite RW, `vong_sao.py` (`14/11/45`) | `#665` (`c338bb7c`) |
| 74 | `74-KIEM-TOAN-SUA-CUNG-LUAT-VAN-VA-CONCEPT-DICT.md` | `sua_cung.py` (`7` dòng, `13` ý), `luat_van.py` (`54/54` luật, `96/144`), `concept_dict.py` (`686` mục vs docstring `"320"`, `'Tự tử'` = con nuôi) | `#668` (`2770fc52`) |
| 75 | `75-KIEM-TOAN-HOA-KY-MIEU-VUONG-HAM-VA-DEEP-PDF.md` | `hoa_ky.py` lệch `44/168` ô giữa *Toàn Thư* Q2 (nguồn trích) và *Tân Biên* (gồm `Thất Sát@Tuất` `miếu ↔ hãm`), `mieu_vuong_ham.py` (`54/161`), `deep_reading_pdf.py` thoát XSS `100%` | `#671` (`315edb13`) |
| 76 | `76-KIEM-TOAN-CAU-SACH-CHIEU-DOM-CACH-CUC-VA-FROM-BIRTH.md` | `cau_sach.py` (`56/161` lệch nhóm sáng/tối tách `7` ô `None`, hoặc `59/168` có bù `loi_quyen_2.bu`; `14` đảo cực trên `161` ô / `17` trên `168` ô, tách `6` ô `"bất đắc"`, lọt `'t\u200bự_s*át'` — đã đính chính từ bản đầu `63/168` ở `#700`), `chieu_dom_kinh_an_sao.py` (`19` sao đều `144`), `cach_cuc_sach.py` (`134` cách, `94,73%`), `from_birth.py` (thiếu `early_zi` ở Chiếu Đởm) | `#683` (`81482a95`), đính chính `#700` (`671f0681`) |
| 77 | `77-KIEM-TOAN-5-MO-DUN-GOC-CUOI-ENGINE-TU-VI.md` | Khép kín `78/80` tệp gốc: `chinh_tinh.py` (`14` sao, `12/14` trống `lac_dia`), `toan_thu_q1.py` (`289`), `toan_thu_q3_sau.py` (`60`/`100`), `tan_bien.py` (`767`), `_data_path.py` | `#686` (`7a5db0c4`) |
| 78 | `78-KIEM-TOAN-CUNG-SAU-NGU-UAN-VA-PARADIGM.md` | Định lý chẵn–lẻ `tam_hop_loc_ton` (`30/120` hình thức vs **`12/60 = 20,00%` Hoa Giáp hợp lệ**, `6` can `0/6`), `cung_sau.py` (`144/144`), `ngu_uan.py`, trọn bộ `8/8` `paradigm/` | `#694` (`855ab222`) |
| 79 | `79-KIEM-TOAN-PHU-THE-SUBPACKAGE-56-LUAT.md` | Trọn bộ `7` tệp `phu_the/` (`4.429` dòng, `56` luật `v2/v3/v4`, `1` định nghĩa `_PAIR_COMBO_MAP`), phát hiện `"dễ ngoại tình"` bắn sống **`11/32` ca `Tử-Tham`** (`trong_cung.py:172`) | `#698` (`a2c5f40f`) |

### 9.2. `12` bản vá lỗi, an toàn, bảo mật & mục lục đã gộp (`#643..#696`)

- `#643` (Đợt 163, `44bb3fe5`): mở rộng `soat_bai.vi_tri()` `39 → 60/61` sao, `re.I` `"tam hợp thổ"`, siết `bien_tap.NANG_LOI`, né va chạm `"Thiên Y"` Bát Trạch ở `phan_bien_ket_qua_user.py`.
- `#645` (Đợt 164, `f3fbf272`): cập nhật Tổng Mục Lục mốc `161` PR & `69` chuyên khảo.
- `#648` (Đợt 166, `bc60b8aa`): lọc lại `cach_cucs` từ cache cũ, `as_uri() + "?mode=ro"` cho `danh_muc.py`.
- `#659` (Đợt 169, `b4a8084d`): lấy `do_nam_svg.TU_HOA` trực tiếp từ `an_sao.TU_HOA_TABLE` (sửa rơi `▸ Khoa` năm Nhâm).
- `#662` (Đợt 170, `e9939096`): sửa crash `loi_han.cho_khoi()` năm 4 chữ số & cố định thứ tự `sorted()` ở `chu_de.py`.
- `#669` (Đợt 173, `38ff63ff`): xóa `11` điểm rò thông điệp lỗi `{e}` ở `api/tu_vi_3layer.py` & `api/tu_vi_routes.py`.
- `#674` (Đợt 175, `4dfe62ba`): khóa SQLite `?mode=ro` + `as_uri()` + `try/finally` cho `star_aliases.py`, `bo_phu_tinh.py`, `vong_sao.py`.
- `#679` (Đợt 176, `02fb5470`): khóa `*_single` đúng `len == 1` (`multi_key: 468 → 0`), sửa `Đồng-Lương 4_10 → 2_8` (`36` ca), bỏ `"trait": ""` & `v-if="t.trait"`.
- `#681` (Đợt 177, `42eaa329`): docstring `concept_dict.py` `320 → 686`, gỡ `Path` thừa & cụm nội bộ ở `dang_son_truc.py`/`feedback_store.py`.
- `#684` (Đợt 179, `3682f3b7`): `_safety_forms_all()` bịt lách kép `'t\u200bự_s*át'`, truyền `early_zi` ở `cast_chieu_dom_from_birth()`, sửa chú thích `19` sao.
- `#691` (Đợt 181, `e3b6d5da`): đồng bộ `hoa_ky.py` theo đúng *Toàn Thư* Q2 (`o_van_han`: `40 → 49` ô `miếu`; `o_la_goc` dùng `nhom_sang`).
- `#696` (Đợt 183, `8e641482`): kín `8/8` tổ hợp `_safety_forms_all()`, chặn `str(e)` ở `yi_tuvi_analyze` & chuẩn `6` nhãn log `api/tu_vi_3layer.py`.

---

## 10. Mốc `209` PR, `79` Chuyên Khảo & `20` Ấn Phẩm PDF A4 Mới Đã Gộp (bổ sung `#702..#789`, đúng `+26` PR sau mốc `183`)

> **Quy ước kiểm đếm:** `183` (Mục 9) `+ 26` PR chuỗi `yi-tu-vi` đã gộp (`#702, #705, #712, #713, #715, #720, #725, #730, #734, #739, #742, #744, #746, #749, #753, #754, #755, #756, #760, #762, #770, #772, #773, #776, #777, #789`; chưa tính các PR xen giữa `#700, #714, #729, #741, #752, #769` và các PR sau mốc `#789` như `#787, #790, #796, #797`) `= 209` PR đã gộp; **`79`** chuyên khảo (`01..79`); **`20`** ấn phẩm PDF A4 full-width mới (`Be Vietnam Pro` + `PingFang SC` + `Plangothic P1` OFL-1.1 + `.arrow-sym` `Arial`, **tổng `363` trang A4 · `9.099.894 B` ≈ `9,10 MB`** sau bản vá `#790`). **Ca 304 đã đóng sống trên `9dc86db2a`** (`#705`, `0` rò `founder_verified`/`engine/*`/`iron_rule_warning`/`paradigm`; P3 `bac-phai` đã Việt hóa ở `#753`).

### 10.1. `20` ấn phẩm PDF A4 mới đã gộp (`363` trang · `9.099.894 B`)

| STT | Tệp PDF (`data/published/`) | Trang | Dung lượng | PR gộp |
| ---: | --- | ---: | ---: | --- |
| 1 | `tu-vi-thuc-chung-tong-hop-v2.0.pdf` | 51 | `1.446.083 B` | `#715` (`a3c88d13`), nối danh mục `#742` (`088eec61`), kết xuất lại `#770` (`f138cf3c`), dọn biến nội bộ `[385-PDF-02]` |
| 2 | `tu-vi-truong-qua-tinh-tong-v1.0.pdf` | 12 | `323.839 B` | `#725` (`bd2e66f5`) |
| 3 | `tu-vi-tinh-hoc-dai-thanh-quyen-1-3-v1.0.pdf` | 12 | `251.829 B` | `#725` (`bd2e66f5`) |
| 4 | `tu-vi-tinh-hoc-dai-thanh-quyen-4-10-v1.0.pdf` | 9 | `233.593 B` | `#725` (`bd2e66f5`) |
| 5 | `cach-cuc-toan-thu-q1-v1.0.pdf` | 22 | `344.943 B` | `#730` (`f357f215`) |
| 6 | `chieu-dom-nhap-cot-q4-v1.0.pdf` | 13 | `283.001 B` | `#730` (`f357f215`) |
| 7 | `so-tay-phep-an-tu-vi-v1.0.pdf` | 14 | `210.887 B` | `#730` (`f357f215`) |
| 8 | `toan-thu-q4-phu-thi-v1.0.pdf` | 21 | `269.380 B` | `#730` (`f357f215`) |
| 9 | `kinh-dich-thuyet-van-giai-tu-v1.0.pdf` | 40 | `1.887.851 B` | `#739` (`c4152b41`) — `209/209` Ext-B/C, `0` `LastResort` |
| 10 | `kinh-dich-kinh-truyen-thich-tu-v1.0.pdf` | 30 | `974.768 B` | `#746` (`a4ac0e9f`) — `160/160` hư từ |
| 11 | `thai-at-kim-kinh-thuc-kinh-v1.0.pdf` | 14 | `476.398 B` | `#749` (`48f76ade`), kết xuất lại `#763` (`4071ccff`, `flat_dcl: 9 → 0`) |
| 12 | `luc-nham-chi-nam-dai-toan-v1.0.pdf` | 24 | `742.098 B` | `#754` (`237e583b`), vá errata `#790` (`85d6d7f1`) — `5/5` Ext-A/B |
| 13 | `hoang-cuc-kinh-the-quan-vat-v1.0.pdf` | 14 | `294.360 B` | `#755` (`56dd904e`) — `9/9` danh sách sạch |
| 14 | `chu-dich-tham-dong-khe-v1.0.pdf` | 11 | `169.898 B` | `#760` (`1731e451`) — `35/35` chương |
| 15 | `thai-huyen-kinh-81-thu-v1.0.pdf` | 31 | `255.504 B` | `#762` (`1e9cd6bb`) |
| 16 | `tiem-hu-phat-vi-luan-v1.0.pdf` | 11 | `212.055 B` | `#772` (`76a18d4a`) |
| 17 | `kinh-thi-dich-truyen-bat-cung-v1.0.pdf` | 9 | `177.763 B` | `#773` (`a083c873`) — bảng Bát Cung `64` quẻ |
| 18 | `chu-dich-luoc-le-vuong-bat-v1.0.pdf` | 7 | `166.131 B` | `#776` (`0f127442`) — `0` dấu `*` lẻ |
| 19 | `tieu-thi-dich-lam-v1.0.pdf` | 10 | `190.717 B` | `#777` (`cd642dc7`) |
| 20 | `linh-ky-kinh-125-que-v1.0.pdf` | 9 | `181.731 B` | `#789` (`682b0fcd`) — `125/125` quẻ |

### 10.2. `11` bản vá an toàn, mã nguồn, đóng gói Docker & mục lục đã gộp (`#702..#770`)

- `#702` (Đợt 185, `1098588e`): gỡ `Path` thừa & dùng chung `resolve_tu_vi_data` ở `toan_thu_q3_sau`.
- `#705` (Đợt 186, `865ca41f`): **đóng Ca 304** — lọc `founder_verified`, `iron_rule_warning`, `engine/*` & `paradigm` khỏi `POST /api/tu-vi/3-layer/from-birth` (QA xác nhận sống `0` rò trên `9dc86db2a`).
- `#712` (Đợt 187, `1db855de`): làm mềm `"dễ ngoại tình"` ở `phu_the/trong_cung.py:172`, sửa `"vân tập"` & dọn docstring.
- `#713` (Đợt 188, `044f0fb0`): cập nhật Tổng Mục Lục mốc `183` PR & `79` chuyên khảo.
- `#720` (Đợt 190, `31757ddd`): trích helper `muc_toan_thu_co_bu`, khớp nguồn độ sáng `cau_sach` & dọn chuỗi CLI.
- `#734` (Đợt 193, `6367ae21`): đồng bộ `nguon` cho `deep_cung._cau_dung_duoc` & siết test RO `bo_phu_tinh`.
- `#742` (Đợt 195, `088eec61`): đấu nối `tu-vi-thuc-chung-tong-hop-v2.0.pdf` (`50p A4`) vào danh mục Thư viện.
- `#744` (Đợt 196, `4e671083`): nhúng `21` PDF công cộng (`15,74 MB`) vào `Dockerfile`/`.dockerignore`.
- `#753` (Đợt 199, `a985978c`): Việt hóa `pattern`/`cross-bind`/`combo` ở Bắc phái Phu Thê (`P3` Ca 304).
- `#756` (Đợt 202, `fbc1f8ee`): nâng Docker lên `26` PDF công cộng (`19,76 MB`).
- `#770` (Đợt 205, `f138cf3c`): vá regex chèn dòng trống danh sách `(?:[-*]\s+|\d+\.\s+|#|>)` ở `5` script xuất bản & kết xuất lại `tu-vi-thuc-chung-tong-hop-v2.0.pdf` (`50p`, `colon_dash: 4 → 1`). *(Phần tái xuất `thai-at-kim-kinh-thuc-kinh-v1.0.pdf` `14p`, `flat_dcl: 9 → 0` thuộc `#763` `4071ccff`.)*

### 10.3. Ghi chú bản quyền & mở rộng kế tiếp
- *Florence Campbell 1931* giữ khóa sạch tới `2027-01-01T00:00:00Z` (`scripts/check_campbell_1931_gate.py`: `locked_clean`, `0` vi phạm).
- Đã tách dòng `Dockerfile` mỗi PDF `1` dòng `COPY` (`#783`) và gộp `Hoàng Đế Trạch Kinh` (`#787`), `Hám Long Kinh` (`#796`), `81 Nạn Kinh` (`#797`); tiếp tục hoàn tất các PDF & vá nối tiếp.

---

## 11. Mốc `237` PR, `79` Chuyên Khảo & `41` Ấn Phẩm PDF A4 Mới Đã Gộp (bổ sung `+28` PR `#783..#872` sau mốc `209`)

> **Quy ước kiểm đếm:** `209` (Mục 10) `+ 28` PR chuỗi `yi-tu-vi` đã gộp (`#783, #787, #796, #797, #803, #808, #809, #813, #815, #817, #824, #826, #831, #834, #840, #842, #845, #847, #849, #851, #855, #856, #857, #865, #867, #871, #872, #873`; ghi chú `#810` @ `f8dcafc7` sửa lỗi `test_w14` cho `#796`/`#797`, `#843` hợp nhất vào `#832` @ `f5ab6ca9`, `#854` @ `04d781bd` & `#859` @ `73ce1d5a` vá `/ToUnicode` Pinyin cho `#842` & `#847`) `= 237` PR đã gộp; **`79`** chuyên khảo (`01..79`); **`41`** ấn phẩm PDF A4 mới (`20` từ Mục 10 — đã lên `366` trang sau khi `#856` thêm `+3` trang chuẩn hóa bìa/phân trang `+ 21` mới `255` trang = **`621` trang A4** đo live bằng PyMuPDF trên `origin/main` @ `c2f631cde`). Riêng bộ `tests/test_w*.py` khi bật `fitz` đã sạch **`67/67`** nhờ `#832` (*Hồng Phạm*), `#855` (*Tiềm Hư*), và `#856` (*Trương Quả*, *Tinh Học Đại Thành* Q1–3 & Q4–10).

### 11.1. `21` ấn phẩm PDF A4 mới bổ sung (`255` trang · nâng tổng lên `41` PDF / `621` trang)

| STT | Tệp PDF (`data/published/`) | Trang | Dung lượng | PR gộp |
| ---: | --- | ---: | ---: | --- |
| 21 | `hoang-de-trach-kinh-v1.0.pdf` | 10 | `188.595 B` | `#787` (`5783eba7`) |
| 22 | `ham-long-kinh-duong-quan-tung-v1.0.pdf` | 10 | `190.671 B` | `#796` / `#810` (`d43eb3ca`) |
| 23 | `hoang-de-81-nan-kinh-v1.0.pdf` | 12 | `115.009 B` | `#797` / `#810` (`0d4192b1`) |
| 24 | `thanh-nang-tu-ao-ngu-to-thu-v1.0.pdf` | 6 | `144.606 B` | `#808` (`d0443401`) |
| 25 | `nghi-long-kinh-thap-van-v1.0.pdf` | 6 | `163.359 B` | `#809` (`69367c4c`) |
| 26 | `hong-pham-hoang-cuc-noi-thien-v1.0.pdf` | 10 | `109.455 B` | `#815` / `#832` (`f5ab6ca9`) |
| 27 | `thien-ngoc-kinh-tu-kho-v1.0.pdf` | 11 | `114.856 B` | `#817` (`baba25aa`) |
| 28 | `ky-mon-don-giap-dien-nghia-v1.0.pdf` | 9 | `228.832 B` | `#824` (`5a1b0eea`) |
| 29 | `thanh-nang-tang-thu-v1.0.pdf` | 18 | `209.664 B` | `#826` (`0fcfad8c`) |
| 30 | `ngu-hanh-dai-nghia-v1.0.pdf` | 10 | `109.105 B` | `#831` (`80912c98`) |
| 31 | `quy-coc-tu-toan-ban-v1.0.pdf` | 10 | `97.268 B` | `#834` (`d5614b58`) |
| 32 | `hua-chan-quan-ngoc-hap-ky-v1.0.pdf` | 12 | `118.491 B` | `#842` / `#854` (`04d781bd`) |
| 33 | `hoai-nam-tu-tu-thien-v1.0.pdf` | 12 | `119.356 B` | `#845` (`b93298e6`) |
| 34 | `thuong-han-luan-luc-kinh-v1.0.pdf` | 10 | `110.776 B` | `#847` / `#859` (`73ce1d5a`) |
| 35 | `ky-mon-thong-tong-yen-ba-v1.0.pdf` | 11 | `108.112 B` | `#849` (`f1bcf340`) |
| 36 | `hoang-de-noi-kinh-linh-khu-v1.0.pdf` | 12 | `117.094 B` | `#851` (`8a215b39`) |
| 37 | `hiep-ky-bien-phuong-ban-nguyen-v1.0.pdf` | 19 | `670.702 B` | `#857` (`a75eb270`) |
| 38 | `hiep-ky-than-sat-nghi-ky-v1.0.pdf` | 24 | `210.081 B` | `#865` (`68de641d`) |
| 39 | `luc-nham-dai-toan-quyen-3-4-v1.0.pdf` | 11 | `102.684 B` | `#871` (`920a9387`) |
| 40 | `hoang-de-noi-kinh-ngu-van-luc-khi-v1.0.pdf` | 22 | `551.383 B` | `#873` (`b23024dc`) |
| 41 | `luc-nham-dai-toan-quyen-5-6-v1.0.pdf` | 10 | `91.269 B` | `#872` (`c2f631cd`) |

### 11.2. `7` PR hạ tầng Docker, mục lục & sửa PDF thuần Việt (`#783..#867`)

- `#783` (Đợt 210 R2, `a456dbfe`): tách mỗi PDF `1` dòng `COPY` riêng trong `Dockerfile` (`24` dòng tường minh + `1` dòng glob `12` tệp = **`36` PDF duy nhất**, `23.230.941 B`).
- `#803` (Đợt 215, `3ef902c4`): cập nhật Tổng Mục Lục mốc `209` PR, `79` chuyên khảo & `20` PDF A4 mới.
- `#813` (Đợt 218, `c69cb6ef`): nhúng thêm `4` PDF (`#787/#789/#796/#797`) (`28` dòng tường minh + `1` dòng glob `12` tệp = **`40` PDF duy nhất**, `24.008.958 B`).
- `#840` (Đợt 225, `39d76130`): nhúng thêm `6` PDF (`#808/#809/#815/#817/#824/#826`) (`34` dòng tường minh + `1` dòng glob `13` tệp = **`47` PDF duy nhất**, `25.537.625 B`). *(Sau đó `#814` @ `0382d7630` gỡ glob `nhan-tuong-*.pdf` lên `52/52` PDF tường minh `25.994.100 B`; `#863` @ `ddd138ba5` giữ `52/52` nâng `bat-tu` lên `v11.0`, `26.018.877 B`.)*
- `#855` (Đợt 232, `873b39ff`): bỏ chữ Hán trên bìa *Tiềm Hư Luận* (`11` trang, `108.473 B`, `0` CJK, xanh `test_w16`).
- `#856` (Đợt 233, `0042e569`): bìa thuần Việt, bỏ `Times New Roman` và đẩy *Tinh Học Đại Thành Q4–10* đủ `10` trang (`test_w10/w12/w13` xanh `6/6`; giảm `510.795 B` tổng 3 sách sao).
- `#867` (Đợt 236, `b9399434`): nhúng tường minh thêm `3` PDF (`#849/#851/#857`) lên **`55/55` PDF công cộng** (`26.403.990 B = 25,18 MiB` tại `#867`; sau `#854`/`#859` trên `c2f631cde` là **`26.419.823 B = 25,20 MiB`**).

### 11.3. Chốt giữ khóa & hàng đợi cuối năm
- *Florence Campbell 1931* giữ khóa sạch tới `2027-01-01T00:00:00Z` (`scripts/check_campbell_1931_gate.py`: `locked_clean | violations=0`, `scanned=137` tại `c2f631cde`).
- Ấn phẩm PD cuối của cụm Lục Nhâm (*Lục Nhâm Q1–2*, `#874`), chuyên khảo 80 sẵn sàng Campbell 1931 (`#878`), và bản vá 5 chữ Hán lẻ *Lục Nhâm Chỉ Nam* (`#881`) đang mở chờ kiểm toán & CI hoàn tất.

---

## 12. Mốc `248` PR, `81` Chuyên Khảo & `43` Ấn Phẩm PDF A4 Mới Đã Gộp (bổ sung `+11` PR `#874..#910` sau mốc `237`)

> **Quy ước kiểm đếm:** `237` (Mục 11) `+ 11` PR chuỗi `yi-tu-vi` đã gộp (`#874, #876, #878, #881, #888, #893, #901, #902, #903, #906, #910`) `= 248` PR đã gộp; **`81`** chuyên khảo (`01..81`, chưa kể chính tệp mục lục `00-`); **`43`** ấn phẩm PDF A4 mới (`622` trang từ Mục 11 `+ 34 + 12 =` **`668` trang A4**, **`12.549.530 B` = `11,97 MiB`** đo live bằng PyMuPDF sau làm sạch `[382-PDF-01]` & `[385-PDF-02]`). *(Ghi chú các bản vá anh em liên quan: `#883 @ 366c29eba` Pinyin *Linh Khu*/*Tiềm Hư*, `#885 @ 539a283b4` Docker `59/59`, `#890 @ 28a7ce845` làm sạch *Lục Nhâm Q.1–2*, `#892 @ 32e53d4a3` làm sạch *Ngũ Vận Lục Khí*, `#896 @ 3b09ca9e8` đồng bộ `test_dot215`, `#887 @ 3eed0140c` & `#905 @ 54eaef78a` nâng `bat-tu` `v12 → v13`.)*

### 12.1. `2` ấn phẩm PDF A4 mới bổ sung (`46` trang · nâng tổng lên `43` PDF / `668` trang)

| STT | Tệp PDF (`data/published/`) | Trang | Dung lượng (hiện hành) | PR gộp |
| ---: | --- | ---: | ---: | --- |
| 42 | `luc-nham-dai-toan-quyen-1-2-v1.0.pdf` | 34 | `207.820 B` | `#874` (`2eb933414`) / `#890` (`28a7ce845`) |
| 43 | `phong-thuy-thoi-quan-thien-v1.0.pdf` | 12 | `95.044 B` | `#903` (`d10bc464d`) |

### 12.2. `2` chuyên khảo mới (`80–81`) & `7` PR hạ tầng / kiểm định / làm sạch PDF (`#876..#910`)

- `#876` (Đợt 242, `e28683cf6`): cập nhật Tổng Mục Lục Mục 11 mốc `237` PR, `79` chuyên khảo & `41` PDF (`621` trang).
- `#878` (Đợt 244, `ab31cbc45`): **Chuyên khảo 80** — quy trình 6 bước sẵn sàng mở khóa *Florence Campbell 1931* đúng mốc `2027-01-01T00:00:00Z` (0 trích dẫn nguyên văn).
- `#881` (Đợt 243, `e41a92fb2`): chuyển `5` dòng (`8` chuỗi chữ Hán lẻ) trong đoạn Việt của *Lục Nhâm Chỉ Nam* sang Hán-Việt (`24p`, `730.861 B`), xanh `test_kinh_truyen`.
- `#888` (Đợt 245, `c384dc64d`): nhúng tường minh `2` PDF cuối (`#873/#874`) lên **`61/61` PDF công cộng** trong Docker.
- `#893` (Đợt 246, `9f0905a92`): công cụ thống kê thuần số học `scripts/tu_vi_lab/kiem_dinh_bang_tan_suat_1_9.py` đo thiên lệch bảng tần suất `1–9` (không dùng dữ liệu cá nhân hay sách đang khóa).
- `#901` (Đợt 247, `8d9b20286`): gom `60` lệnh `COPY` PDF đơn thành `3` khối `COPY` đa tệp (`1` đơn + `3` đa tệp = `4` lệnh `COPY`, `0` glob), kéo **Stage 2 từ `92 → 35` layer (`-57` layer)**.
- `#902` (Đợt 248, `3e278e981`): **Chuyên khảo 81** — kết quả thực nghiệm thiên lệch ngôn ngữ bảng `1–9` (điểm bất động `82` tệp / `173.009` chữ cái tiếng Việt vs tiếng Anh Lewand 2000 vs `uniform_az_26` vs `uniform_1_9`) và đóng trọn `4` P3 của `#893`.
- `#906` (Đợt 250, `3de3b30e3`): xóa phông `Times-New-Roman` chân trang & nhãn `PUBLIC-DOMAIN` trên `4` PDF Tử Vi (`cach-cuc-q1`: `342.055 B`, `chieu-dom-q4`: `280.287 B`, `so-tay-phep-an`: `212.818 B`, `toan-thu-q4`: `266.418 B`).
- `#910` (Đợt 251, `e7f5a1c94`): dọn `23` mũi tên ASCII thô (`3 + 16 + 4` trên `17` dòng trích xuất) & nhãn `PUBLIC-DOMAIN` trên `3` PDF cổ điển (`hoang-cuc-quan-vat`: `295.261 B`, `thai-at-kim-kinh`: `477.622 B`, `kinh-thi-dich-truyen`: `177.534 B`).

### 12.3. Dung lượng cập nhật sau bản vá anh em & trạng thái hàng đợi
- Các tệp Mục 11 đã được làm sạch bởi PR anh em: `hoang-de-noi-kinh-linh-khu-v1.0.pdf` (`12p`, `125.034 B`, `#883`), `tiem-hu-phat-vi-luan-v1.0.pdf` (`11p`, `116.285 B`, `#883`), `hoang-de-noi-kinh-ngu-van-luc-khi-v1.0.pdf` (`22p`, `450.041 B`, `#892`).
- *Florence Campbell 1931* giữ khóa sạch tới `2027-01-01T00:00:00Z` (`scripts/check_campbell_1931_gate.py`: `locked_clean | violations=0`).
- **PR `#913`** (Đợt 252, nhúng `phong-thuy-thoi-quan-thien-v1.0.pdf` lên **`62/62` PDF công cộng**: `28.116.699 B` tại `#905` `54eaef78a`, hoặc `28.118.717 B` / `26,82 MiB` trên `add076862` sau `#900` `+2.018 B`; giữ **`35` layer Stage 2**) đã gộp vào `main` tại `b3cfec7e8` (xem Mục 13).

---

## 13. Mốc `257` PR, `85` Chuyên Khảo, `44` Ấn Phẩm PDF A4 (`805` Trang) & `70/70` PDF Docker (bổ sung `+9` PR `#913..#1022` sau mốc `248`)

> **Quy ước kiểm đếm:** `248` (Mục 12) `+ 9` PR chuỗi `yi-tu-vi` đã gộp (`#913, #919, #924, #927, #938, #1015, #1016, #1020, #1022`) `= 257` PR đã gộp; **`85`** chuyên khảo (`01..85`, chưa kể tệp mục lục `00-`); **`44`** ấn phẩm PDF A4 mới (`667` trang / `12.556.628 B` từ Mục 12 `+ 138` trang / `5.038.744 B` = **`805` trang A4**, **`17.595.372 B` = `16,78 MiB`**). Trên `origin/main @ 956918ed9`, Docker nhúng tường minh **`70` PDF công cộng** (`35.708.139 B` / `34,05 MiB`, giữ nguyên **`35` layer Stage 2**).

### 13.1. Ấn phẩm PDF song ngữ A4 mới bổ sung (`+138` trang · nâng tổng lên `44` PDF / `805` trang)

| STT | Tệp PDF (`data/published/`) | Trang | Dung lượng | Nội dung chính | PR gộp |
| ---: | --- | ---: | ---: | --- | --- |
| 44 | `tu-dien-luc-thu-hu-tu-song-ngu-v1.0.pdf` | 138 | `5.038.744 B` | Trọn bộ **2.948 chữ Hán cổ** (`248` gốc *Thuyết Văn* Q.`01–14` + `2.700` *Khang Hi* A–Z tách **Đ**) & **36 hư tự** (*Kinh Truyện Thích Từ*, 1798); nhúng trực tiếp API thư viện (`content.md` + `manifest.json`) & Docker `70` PDF | `#1020` (`1e4990e6`) |

### 13.2. `4` chuyên khảo mới (`82–85`) & `4` PR hạ tầng / kiểm định / vá hội tụ (`#913..#1022`)

- `#913` (Đợt 252, `b3cfec7e`): nhúng tường minh `phong-thuy-thoi-quan-thien-v1.0.pdf` (`#903`) lên `62/62` PDF công cộng trong Docker, giữ `35` layer Stage 2.
- `#919` (Đợt 253, `ea7c246d`): cập nhật Tổng Mục Lục Mục 12 mốc `248` PR, `81` chuyên khảo & `43` PDF A4 (`667` trang).
- `#924` (Đợt 254, `513eadf4`): Việt hóa chuỗi `"KHÔNG predict"` trong đầu ra *Hôn Nhân Song Phái* (`engine/cross_paradigm/hon_nhan_song_phai.py`).
- `#927` (Đợt 255, `88ba4581`): **Chuyên khảo 82** — thiên lệch nhân khẩu học `14` họ phổ biến Việt Nam (`89,1%` thô) trên bảng tần suất `1–9` (điểm bất động `83` tệp / `175.836` chữ cái).
- `#938` (Đợt 256, `68ea1cd5`): **Chuyên khảo 83** — phân tích độ nhạy tên đệm truyền thống `Văn` (`{1,4,5}`) vs `Thị` (`{2,8,9}`) trên bảng `1–9` (điểm bất động `84` tệp / `177.051` chữ cái).
- `#1015` (Đợt 258, `8f2a6de1`): **Chuyên khảo 84** — kiểm định độ lệch hội tụ *So Đôi* (`400` cặp: `60/182` nhãn `đồng_tham` do ép hòa trung tính thành *"thuận"*; đếm đôi `3×net` lệch `-24..+15` điểm) và *Trang Hội Tụ 12 Môn* (`96` lượt: hòa `75,0%` ở 2 môn & `25,0%` ở 3 môn, `100%` phá hòa theo `bat_tu`; bất đối xứng `can_tiet_giam`).
- `#1016` (Đợt 259, `f0a4ef54`): chặn `bool`/`nan`/`inf` trong `_pano_net` và `is_pct`; bỏ ép phiếu `"can_boi_duong"` & chặn `divergences` giả khi Bát Tự thiếu `self_party_pct`; công khai `concordance_tied` / `concordance_tied_directions` / `concordance_tie_note_vi`.
- `#1022` (Đợt 260, `956918ed`): **Chuyên khảo 85** — tỷ lệ nền *Inclusion Table* (`1–9`) trên `1.120` tổ hợp tên Việt mô phỏng chuẩn bị chống *Barnum* trước mốc `2027-01-01` (`97,49%–100,00%` thiếu `>= 1` chữ số; số `5` nổi trội `67,24%–84,99%`).

### 13.3. Trạng thái giữ khóa *Campbell 1931* & hàng đợi
- *Florence Campbell 1931* vẫn **khóa sạch** tới `2027-01-01T00:00:00Z` (`scripts/check_campbell_1931_gate.py --json`: `locked_clean | scanned_files=151 | violations=[]`).
- **PR `#1024`** (Đợt 261, đồng bộ chặn `bool`/`nan`/`inf`/`None` & nhãn `một_phía` trong `engine/cross_paradigm/ban_hoi_tu_1_trang.py`) đã gộp vào `main` tại `e285f4ac0` (xem Mục 14).

---

## 14. Mốc `266` PR, `85` Chuyên Khảo, `47` Ấn Phẩm PDF A4 (`831` Trang) & Mở Khóa *Campbell 1931* (`127/127` PDF Docker · bổ sung `+9` PR `#1024..#1327` sau mốc `257`)

> **Quy ước kiểm đếm:** `257` (Mục 13) `+ 9` PR chuỗi `yi-tu-vi` đã gộp (`#1024, #1029, #1049, #1053, #1067, #1318, #1314, #1326, #1327`) `= 266` PR đã gộp; **`85`** chuyên khảo (`01..85`, chưa kể tệp mục lục `00-`); **`47`** ấn phẩm PDF A4 mới (`805` trang / `17.595.372 B` từ Mục 13 `+ 26` trang / `257.086 B` = **`831` trang A4**, **`17.852.458 B` = `17,03 MiB`**). Trên `origin/main @ 335b8562d`, Docker nhúng tường minh **`127` PDF công cộng** (`0` glob `data/published/`, giữ nguyên **`35` layer Stage 2**; đã bao gồm `68/68` ấn phẩm `nhan-tuong` từ `#1315 @ f50097418`).

### 14.1. `3` ấn phẩm PDF A4 mới bổ sung (`+26` trang · nâng tổng lên `47` PDF / `831` trang)

| STT | Tệp PDF (`data/published/`) | Trang | Dung lượng | Nội dung chính | PR gộp |
| ---: | --- | ---: | ---: | --- | --- |
| 45 | `hoang-de-am-phu-kinh-giang-nghia-v1.0.pdf` | 10 | `76.419 B` | *Hoàng Đế Âm Phù Kinh Giảng Nghĩa* (Wave 21, 1226) — bản A4 cân trang, SHA-256 `97bdee09c555ab48…` | `#1067` (`aee14ce41`) |
| 46 | `huyen-vi-con-so-westcott-1911-v1.0.pdf` | 11 | `92.818 B` | *Huyền Vi Con Số* (Westcott 1911, Wave 21) — bản A4 cân trang, SHA-256 `e47e151e51cf32d9…` | `#1067` (`aee14ce41`) |
| 47 | `campbell-1931-inclusion-tham-chieu-viet-v1.0.pdf` | 5 | `87.849 B` | Hồ sơ mở khóa *Florence Campbell 1931* đúng mốc `2027-01-01T00:00:00Z`: dữ kiện phương pháp + tỷ lệ nền thực nghiệm chống *Barnum* (`m81/m82/m83/m85`), 0 trích dẫn giả, kèm checklist 6 bước cho `v2.0`; SHA-256 `ebc9d21b91d1884d…` | `#1314` (`5c58310a9`) |

### 14.2. `7` PR hạ tầng, chuẩn hóa Unicode NFD & minh bạch hóa hội tụ (`#1024..#1327`)

- `#1024` (Đợt 261, `e285f4ac0`): đồng bộ chặn `bool`/`nan`/`inf`/`None` & nhãn `một_phía` trong `engine/cross_paradigm/ban_hoi_tu_1_trang.py`.
- `#1029` (Đợt 262, `5a55cc4fa`): cập nhật Tổng Mục Lục Mục 13 mốc `257` PR, `85` chuyên khảo & `44` PDF A4 (`805` trang).
- `#1049` (Đợt 263, `3e714ea35`): chuẩn hóa Unicode NFD cho giới tính (`"nữ"`) tại `engine/cross_paradigm/{_common,trang_hoi_tu,service}.py` và `engine/tu_vi/an_sao.py`.
- `#1053` (Đợt 264, `8a6ed70c3`): chuẩn hóa Unicode NFD cho giới tính ở Chiếu Đởm Kinh (`engine/tu_vi/chieu_dom_kinh_an_sao.py`), chặn đảo chiều Đại Hạn 80 năm.
- `#1318` (Đợt 267, `564ef73f4`): thêm `engine/tu_vi/_gender.py:norm_gender` (không nhập ngược lên `engine/cross_paradigm/`) và chuẩn hóa 10 module còn sót trong `engine/tu_vi/`.
- `#1326` (Đợt 268, `b27e22cc3`): khép trọn chuẩn hóa giới tính Unicode NFD/hoa-thường/tab-newline cho 6 module cuối của `engine/tu_vi/` (`an_sao`, `analyzer`, `cross_school`, `khop_la:422–423`, `nguyet_do`, `vong_doi`) và khóa P2-1/P3-1/P3-3 từ `#1318`.
- `#1327` (Đợt 269, `335b8562d`): minh bạch hóa hòa trung tính & cộng đôi `3×net` ở `engine/cross_paradigm/couple_sync.py` (trường phụ additive, `old_vs_new_diffs = 0` trên 400 cặp chuẩn, tách rõ `149/400` cặp hòa trung tính và biên độ `[-24, +15]` điểm).

### 14.3. Trạng thái *Campbell 1931* sau mốc `2027-01-01` & hàng đợi
- *Florence Campbell 1931* (chỉ bản gốc Mỹ 1931) đã **mở khóa sống** từ `2027-01-01T00:00:00Z` (`scripts/check_campbell_1931_gate.py --json`: `status: "allowed" | unlocked: true | violations: []`; `tests/test_unified_library_catalog.py` xác nhận khách truy cập trả `200`, `public_domain: true`).
- **PR `#1328`** (Đợt 270, chặn `bool`/`nan`/`inf` ở `hon_nhan_song_phai._asp2_chat_luong` & chuẩn hóa NFC ở `narrate.py:384`) đã gộp vào `main` tại `842da39ef` (xem Mục 15).

## 15. Mốc `276` PR, `85` Chuyên Khảo, `47` Ấn Phẩm PDF A4 (`831` Trang) & `171` PDF Docker (bổ sung `+10` PR `#1328..#1407` — trọn bộ `0052 / 0053 / 0054`)

> **Quy ước kiểm đếm:** `266` (Mục 14) `+ 10` PR chuỗi `yi-tu-vi` đã gộp (`#1328, #1333, #1357, #1373, #1377, #1378, #1386, #1395, #1405, #1407`) `= 276` PR đã gộp; **`85`** chuyên khảo (`01..85`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`**). Trên `origin/main @ 22a447bf4`, Docker nhúng tường minh **`171` PDF công cộng** (giữ nguyên **`35` layer Stage 2**).

### 15.1. Danh sách `+10` PR mới đã gộp (`#1328..#1407`)

| PR | Đợt | Commit gộp (`main`) | Nội dung chính |
| ---: | ---: | --- | --- |
| `#1328` | 270 | `842da39ef` | Chặn `bool`/`nan`/`inf` ở `hon_nhan_song_phai._asp2_chat_luong` & chuẩn hóa NFC ở `narrate.py:384`. |
| `#1333` | 271 | `cc5542d5d` | Cập nhật Tổng Mục Lục Mục 14 mốc `266` PR, *Campbell 1931* mở khóa sống. |
| `#1357` | 272 | `46d63c62c` | Gom helper `is_finite_num`/`is_strict_int` trong `engine/cross_paradigm/_common.py`, khóa `bool`/`nan`/`inf` & tràn `float` (đóng P2 `#1327`). |
| `#1373` | 273 | `d9b58bc66` | Đảo ngược `MuoiHaiCung.vue`, `Luan12Cung.vue`, `doc_cung.py` sang **3 Tầng Đời Thường** + *Khe tỉnh thức* + lọc khẩu ngữ `Phúc Đức`/`"cái nghiệp"`. |
| `#1377` | 274 | `1802c2839` | **Lô 6 Định Lý Gốc Trung Đạo** (Khuôn 5 Tầng, ưu tiên `embedded_data/tu_vi/` via `resolve_tu_vi_data`) + chuyển trung thực `17` mục `chua_ro` (`goc_khi.json`: `khong_dan.so 97→80`, `chua_ro 35→18`). |
| `#1378` | 275 | `689d0f57d` | Tuyến công khai `GET /api/tu-vi/dinh-ly-goc` (cập nhật `api_route_inventory.txt`) + ngăn kéo đóng sẵn tải lười `DinhLyGocPanel.vue` trong `TuVi3LayerPanel.vue`. |
| `#1386` | 276 | `ae5034cce` | **Bộ tổng hợp 4 Cặp Trục Đời Thường** (`engine/tinh_hoa/cap_truc.py`) + kho `data/tu_vi/hinh_tuong_hien_dai.json` (`14` chính tinh + `13` phụ tinh/biến số + `4` trục, `0` ẩn dụ phong kiến, ưu tiên `embedded_data/tu_vi/`). |
| `#1395` | 277 | `e0b280a07` | Gắn thẻ **“Hình ảnh dễ liên tưởng”** 2027 (kèm nhãn *nét tham khảo* / *nét nổi bật*) lên đầu Tầng 1 `MuoiHaiCung.vue` & trường song song `hinh_tuong` trong `doc_cung.py`. |
| `#1405` | 278 | `5db92dc49` | Tuyến `POST /api/tu-vi/cap-truc` (tôn trọng `tu_hoa_phai`, chặn `422` mã sai, `401` khi `person_key` chưa đăng nhập) + ngăn kéo đóng sẵn tải lười `CapTrucPanel.vue` (`resolvePersonTimezone`). |
| `#1407` | 279 | `22a447bf4` | Bổ sung trung thực `4` lối dẫn `bac: "suy"` trong `goc_khi.json` (`khong_dan.so 80→76`, `chua_ro 18→15`, `nguoc 32→31`). |

### 15.2. Số liệu `goc_khi.json` & chất lượng nền sau Đợt 279–280
- `khong_dan.so`: **`97 → 76`** (`chua_ro`: `35 → 15`, `nguoc`: `32 → 31`, `so_dem`: `19`, `di_kem`: `11`; giữ trung thực `co_than`, `qua_tu`, `thien_dong|tat_ach|dạ dày, tiêu hóa` và `31` mục `nguoc` không điều kiện).
- Khắc phục trùng số trang nguồn (`"trang 29 và 29"` → `"trang 29"`) trong `engine/tinh_hoa/goc_khi.py` và làm rõ `"không hội đồng thời Vũ Khúc và Phá Quân"` ở `liem_trinh|tai_bach` tại Đợt 280.

## 16. Mốc `282` PR, `85` Chuyên Khảo, `47` Ấn Phẩm PDF A4 (`831` Trang) & `189` PDF Docker (bổ sung `+6` PR `#1423..#1458` — `42` Định Lý Gốc & *Cách Cầm Lái* `31/31`)

> **Quy ước kiểm đếm:** `276` (Mục 15) `+ 6` PR chuỗi `yi-tu-vi` đã gộp (`#1429, #1423, #1437, #1447, #1455, #1458`) `= 282` PR đã gộp; **`85`** chuyên khảo (`01..85`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`**). Trên `origin/main @ c60d029f6`, Docker nhúng tường minh **`189` PDF công cộng** (giữ nguyên **`35` layer Stage 2**).

### 16.1. Danh sách `+6` PR mới đã gộp (`#1423..#1458`)

| PR | Đợt | Commit gộp (`main`) | Nội dung chính |
| ---: | ---: | --- | --- |
| `#1429` | 281 | `bff98a483` | Sửa lỗi CI chập chờn `tests/test_m6_adr0002_polyphonic_cjk.py:362` (`<0.1s` → `<0.5s` sau đo tuyến tính `O(n)`). |
| `#1423` | 280 | `4956c42ac` | Cập nhật Tổng Mục Lục Mục 15 (`276` PR) & khử lặp `"trang 29 và 29"` ở `engine/tinh_hoa/goc_khi.py`. |
| `#1437` | 282 | `c20a91476` | Mở rộng Định Lý Gốc Trung Đạo `6 → 18` theo Khuôn 5 Tầng & cập nhật `DinhLyGocPanel.vue`. |
| `#1447` | V3 | `0b57bb0d0` | Mở rộng Định Lý Gốc Trung Đạo `18 → 24` (`+6` định lý Tử Vi độc lập). |
| `#1455` | 283–285 | `ea22d3e35` | Gộp nguyên tử `#1450` (`24→36`) + `#1453` (`36→42`) + `#1455`: đủ **42 Định Lý Gốc** (**24** Tử Vi + **18** liên môn kèm hình tượng kép 2027 `decisions/0054`), thêm chip lọc theo môn (`DinhLyGocPanel.vue`, `min-height: 36px`, `aria-pressed`) & đóng trọn P3 `#1453/#1455`. |
| `#1458` | 286 | `c60d029f6` | Hiển thị **`Cách cầm lái`** (`31/31` mục `hinh_tuong_hien_dai.json`) và **`Thiên nhiên`** (trên 4 thẻ cặp trục) tại `MuoiHaiCung.vue` & `CapTrucPanel.vue`. |

### 16.2. Trạng thái Định Lý Gốc & `goc_khi.json` sau Đợt 286
- `data/tu_vi/dinh_ly_goc_trung_dao.json`: **`42`** quy luật (`24` Tử Vi + `18` liên môn trải `13` nhãn môn, `0` `paradigm_violations()`, `0` từ khóa phán vận, `100% NFC`).
- `data/tu_vi/goc_khi.json`: `khong_dan.so = 76` (`chua_ro: 15`, `nguoc: 31`, `so_dem: 19`, `di_kem: 11`) — giữ trung thực 15 mục `chua_ro` chưa có nền nguồn gốc.
- Lưu ý đối chiếu: `#1450` (`11a53a8a9`) và `#1453` (`bbd1cdb16`) đã đóng kèm chú thích hấp thụ nguyên tử vào `#1455` (`ea22d3e35`) nhằm triển khai 1 lần duy nhất lên `kinhdich.online`.

## 17. Mốc `287` PR, `85` Chuyên Khảo, `47` Ấn Phẩm PDF A4 (`831` Trang) & `199` PDF Docker (bổ sung `+5` PR `#1465..#1489` — `42/42` Hình Tượng 2027 & Khóa Race `5/5` Bảng Tử Vi)

> **Quy ước kiểm đếm:** `282` (Mục 16) `+ 5` PR chuỗi `yi-tu-vi` đã gộp (`#1465, #1468, #1470, #1488, #1489`) `= 287` PR đã gộp; **`85`** chuyên khảo (`01..85`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`**). Trên `origin/main @ d69b4d737`, Docker nhúng tường minh **`199` PDF công cộng** (giữ nguyên **`35` layer Stage 2**).

### 17.1. Danh sách `+5` PR mới đã gộp (`#1465..#1489`)

| PR | Đợt | Commit gộp (`main`) | Nội dung chính |
| ---: | ---: | --- | --- |
| `#1465` | 287 | `df1258b09` | Cập nhật Tổng Mục Lục Mục 16 (`282` PR, `189` PDF Docker) & khóa `test_dot287_index_282.py`. |
| `#1468` | 288 | `4e2ee1a43` | Khóa race phản hồi về trễ, bấm đúp `toggleCycle` (`phienCycle`), tách `yearsError` khỏi `error`, kiểm `!resp.ok` & bổ sung watcher `tuviPersonGender`/`phaiTuHoa` tại `DaiVanPanel.vue` & `LuuNienPanel.vue`. |
| `#1470` | 289 | `53da95e2d` | Khóa race 4 lời gọi `/api/tu-vi/van-han`, xóa `arc` cũ khi đổi hồ sơ ở tab khác, tách `arcError` khỏi `error` + hủy phiên chéo tab & watcher `genderVal`/`phaiTuHoa` tại `VanHanPanel.vue`. |
| `#1488` | 290 | `cf41056fb` | Bổ sung đủ 3 trường **Cặp Hình Tượng Kép 2027** cho cả **24/24 định lý Tử Vi gốc** → **`42/42` (100%)**, khóa vô điều kiện trong `test_dot274_dinh_ly_goc_6.py`. |
| `#1489` | 291 | `4e4ace870` | Xóa chart cũ + `!resp.ok` + bỏ qua `/api/tu-vi/cast` khi thiếu `birth` tại `TuViVsCDKCompare.vue`; khóa `phien` + `watch` reset + `!r.ok` tại `CungPhuTheBacPhaiPanel.vue`. |

### 17.2. Trạng thái nền sau Đợt 291–292
- `data/tu_vi/dinh_ly_goc_trung_dao.json`: **`42/42`** mục đủ cả 5 tầng + 3 trường hình tượng 2027 (`0` `paradigm_violations()`, `0` `_CAM_PHAN_DOAN`, `0` ẩn dụ phong kiến, `100% NFC`); Đợt 292 tinh chỉnh 3 câu lặp từ nhẹ theo góp ý P3 `#1488`.
- `data/tu_vi/goc_khi.json`: `khong_dan.so = 76` (`chua_ro: 15`, `nguoc: 31`, `so_dem: 19`, `di_kem: 11`) — cả `15` mục `chua_ro` đều thiếu/mỏng nguồn gốc thực tế, không bịa liên kết.
- `data/tu_vi/hinh_tuong_hien_dai.json`: **`31/31`** mục (`14` chính tinh + `13` phụ tinh/biến số + `4` cặp trục) đủ `cach_cam_lai` và `tuong_thien_nhien`.

## 18. Mốc `294` PR, `85` Chuyên Khảo, `47` Ấn Phẩm PDF A4 (`831` Trang) & `211` PDF Docker (bổ sung `+7` PR `#1506..#1540` — Khóa Kín Race / `!res.ok` / Đổi Người Toàn Bộ Giao Diện Tử Vi)

> **Quy ước kiểm đếm:** `287` (Mục 17) `+ 7` PR chuỗi `yi-tu-vi` đã gộp (`#1506, #1522, #1535, #1536, #1537, #1538, #1540`) `= 294` PR đã gộp (riêng PR điều phối `#1529 @ bcd8ed149` nối `:timezone` trong `App.vue` không tính vào bộ đếm `yi-tu-vi`); **`85`** chuyên khảo (`01..85`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`**). Trên `origin/main @ 256574a74`, Docker nhúng tường minh **`211` PDF công cộng** (đo bằng `_extract_embedded_pdf_copies`, giữ nguyên **`35` layer Stage 2**).

### 18.1. Danh sách `+7` PR mới đã gộp (`#1506..#1540`)

| PR | Đợt | Commit gộp (`main`) | Nội dung chính |
| ---: | ---: | --- | --- |
| `#1506` | 292 | `430bf7b12` | Cập nhật Tổng Mục Lục Mục 17 (`287` PR, `199` PDF Docker), tinh chỉnh 3 câu lặp từ P3 `#1488` & khóa `test_dot292_index_287.py`. |
| `#1522` | 293 | `5def3b253` | Đóng trọn P2/P3 `#1489`: thêm prop `:timezone` + `resolvePersonTimezone` + test mount thật ở `CungPhuTheBacPhaiPanel.vue`; thêm fallback lỗi tiếng Việt + test race ở `TuViVsCDKCompare.vue` *(được `#1529 @ bcd8ed149` nối `:timezone` từ `App.vue`)*. |
| `#1535` | 294 | `7976d7dc7` | Thêm `watch` đổi người/múi giờ ADR-0040, khóa race `10` hàm tải, reset `cdkDeepInterp` + `cdkSlotKey`, khóa `copyCdkSummary()` & test 2 chiều `BULKMUICU` tại `ChieuDomKinhPanel.vue` (đạt `6/6` bảng Tử Vi). |
| `#1536` | 295 | `9ca055724` | Khóa race `phien` + `conMoi()` ở `CachCucPanel.vue`, xóa `ketQua` cũ khi lỗi ở `laso/useTheoLaSo.js`, chụp `pk` ở `laso/Luan12Cung.vue`, kiểm `r.ok` ở `GhiChuLaSo.vue` & báo lỗi `HTTP <status>` ở `PheMenhNgan.vue`. |
| `#1537` | 296 | `9dc9d5d70` | Dọn `result`/feedback, chặn HTTP `200` non-JSON (SPA fallback), khóa race `sendFeedback`/`sendTraiNghiem` (giữ chữ textarea khi HTTP `500`), đồng nhất `res.ok` trên toàn bộ `8` hàm tải tại `TuVi3LayerPanel.vue`. |
| `#1538` | 297 | `401c45a8e` | Xóa lá cũ + `hoaLinhCacLoi` khi lỗi/bấm **Xoá**, hủy cast treo, hoàn phái Tứ Hóa `phaiHopLe` khi đổi phái lỗi, đọc `reason` tại `TuViLaSoPanel.vue`; thêm `!resp.ok` tại `ThanMenhLibraryPanel.vue` & `VongSaoLibraryPanel.vue`. |
| `#1540` | 298 | `256574a74` | Gom helper `_parseAnalysisResponse(r, { allow404 })` xử lý an toàn HTTP `404` cache miss, `502` HTML và `200` non-JSON tại `client/webapp/src/stores/tuviPersonStore.js`. |

### 18.2. Kết quả rà soát dữ liệu & nền sau Đợt 298
- Quét toàn bộ `data/tu_vi/dinh_ly_goc_trung_dao.json` (**`42/42`**) và `data/tu_vi/hinh_tuong_hien_dai.json` (**`31/31`**): `0` ẩn dụ phong kiến, `0` từ khóa phán vận; toàn bộ trường `tuong_thien_nhien`, `tuong_hien_dai_thuan`, `tuong_hien_dai_qua_tai` và `cach_cam_lai` hiển thị đầy đủ trên `DinhLyGocPanel.vue`, `CapTrucPanel.vue` và `MuoiHaiCung.vue`.
- `data/tu_vi/goc_khi.json`: giữ trung thực `khong_dan.so = 76` (`chua_ro: 15`, `nguoc: 31`, `so_dem: 19`, `di_kem: 11`).
- Không còn bảng Tử Vi trọng yếu nào thiếu khóa race `phien`/`luot`, watcher đổi người/múi giờ ADR-0040 hoặc kiểm `!res.ok`.

## 19. Mốc `302` PR, `85` Chuyên Khảo, `47` Ấn Phẩm PDF A4 (`831` Trang), `50/50` Định Lý Gốc (`14` Môn `>= 2`) & `217` PDF Docker

> **Quy ước kiểm đếm:** `294` (Mục 18) `+ 8` PR chuỗi `yi-tu-vi` đã gộp (`#1549, #1550, #1552, #1553, #1557, #1563, #1564, #1565`) `= 302` PR đã gộp (đồng loạt vượt mốc `300` PR); **`85`** chuyên khảo (`01..85`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`**). Trên `origin/main @ 24c1e808a`, Docker nhúng tường minh **`217` PDF công cộng** (`_extract_embedded_pdf_copies`, giữ nguyên **`35` layer Stage 2**).

### 19.1. Danh sách `+8` PR mới đã gộp (`#1549..#1565`)

| PR | Đợt | Commit gộp (`main`) | Nội dung chính |
| ---: | ---: | --- | --- |
| `#1549` | 299 | `e0b76a7d5` | Cập nhật Tổng Mục Lục Mục 18 (`294` PR, `211` PDF Docker) & khóa `test_dot299_index_294.py`. |
| `#1550` | 300 | `78ed26c3a` | Đóng trọn P3 kiểm toán `#1536–#1540`: báo lỗi khi **Viết lại** thất bại, thêm `giaViErr` + nút **Thử lại** + `chuDeSeq`/`sauSeq`/`giaViSeq` + `.mc-sau-err`/`.quiz-err` tại `TuVi3LayerPanel.vue`; chụp `phaiGui` tại `TuViLaSoPanel.vue`; từ chối mảng JSON + ép `not_found` trên `404` tại `tuviPersonStore.js`; bỏ `GET` cache thừa khi `force` tại `PheMenhNgan.vue`. |
| `#1552` | 301 | `52e1d9bed` | Mở rộng `data/tu_vi/dinh_ly_goc_trung_dao.json` từ **`42 → 50`** (`24` Tử Vi + `26` liên môn, **14/14 nhãn môn `>= 2` mục**), cập nhật `mo_ta` `50/26`, nới `test_dot287`/`test_dot292`/`test_dot299` `>= 42` & khóa `Counter` invariant trong `test_dot274`. |
| `#1553` | 302 | `e5c7f0ea0` | Thêm `watch` múi giờ ADR-0040 + `!r.ok` tại `ChuDePanel.vue`; `!profileResp.ok` tại `ChinhTinhLibraryPanel.vue`; dọn `!hasBirth` + khóa `seq` cho `loadHistory` tại `ChanDungPanel.vue` (+ `ChuDePanel.test.js`, `TuViLibraryPanels.test.js`). |
| `#1557` | 303 | `a35be4282` | Xóa `birthRef` + opt-in `onClear` khi chuyển sang hồ sơ trống trong `stores/useActivePersonBirth.js` (chặn rò giờ sinh chéo hồ sơ ở 14 panel); truyền `onClear` tại `TuViLaSoPanel.vue`; thêm `!resp.ok` tại `NguCucLibraryPanel.vue`. |
| `#1563` | 304 | `fad92d3a2` | Xóa `history` ngay đầu `load()`, chỉ gọi `loadHistory` khi `d.ok === true`, kiểm `Array.isArray(d?.castings)` tại `ChanDungPanel.vue`; bọc `cardResp.json().catch(() => null)` tại `ChinhTinhLibraryPanel.vue` (+ `ChanDungPanel.test.js`). |
| `#1564` | 305 | `d28ad8b76` | Giữ nút **↻ Thử lại** khi `pheMenh?.error` tại `laso/PheMenhNgan.vue` (+ test 3 nhánh); thêm `phien` + bọc JSON an toàn chuyển mượt sang fallback trang `16–17` tại `PhuThaiViModal.vue`. |
| `#1565` | 306 | `24c1e808a` | Gom `3` watcher (`person_key`, `birth_datetime_local`, `timezone`) thành **1 multi-source `watch`** trong `stores/useActivePersonBirth.js` (khử gọi kép `onClear`/`onReady`), trim khoảng trắng & xóa khi sửa trắng giờ sinh cùng người. |

### 19.2. Trạng thái kho dữ liệu & làm rõ phạm vi sau Đợt 306
- `data/tu_vi/dinh_ly_goc_trung_dao.json`: **`50/50`** mục (`24` Tử Vi + `26` liên môn trải `14` nhãn môn, mỗi môn `>= 2`), đủ Khuôn 5 Tầng + `3` trường hình tượng 2027 hiển thị trên `DinhLyGocPanel.vue` (`0` ẩn dụ phong kiến, `0` từ khóa phán vận, `100% NFC`).
- `data/tu_vi/hinh_tuong_hien_dai.json`: **`31/31`** mục (`14` chính tinh + `13` phụ tinh/biến số + `4` cặp trục) đủ `3` trường hình tượng 2027 + `cach_cam_lai` hiển thị trên `MuoiHaiCung.vue` và `CapTrucPanel.vue`.
- `data/tu_vi/goc_khi.json`: `khong_dan.so = 76` (`chua_ro: 15`, `nguoc: 31`, `so_dem: 19`, `di_kem: 11`) — giữ trung thực `15` mục `chua_ro` thiếu nguồn gốc.
- Toàn bộ bảng Tử Vi theo người dùng đã khóa `phien`/`luot`, watcher đổi người/múi giờ ADR-0040 (riêng `TuViLaSoPanel` chạy qua `useActivePersonBirth` + nút submit; `4` bảng thư viện tĩnh không cần watcher) và kiểm `!res.ok` / `200` non-JSON trên các luồng tải–ghi trọng yếu (vài guard mảng/HTML phụ ở `PhuThaiViModal` & `ChinhTinhLibraryPanel` theo dõi dọn ở Đợt 308).

## 20. Mốc `310` PR, `85` Chuyên Khảo, `47` Ấn Phẩm PDF A4 (`831` Trang), `50/50` Định Lý Gốc & `219` PDF Docker

> **Quy ước kiểm đếm:** `302` (Mục 19) `+ 8` PR chuỗi `yi-tu-vi` đã gộp (`#1577, #1578, #1580, #1582, #1584, #1588, #1589, #1596`) `= 310` PR đã gộp; **`85`** chuyên khảo (`01..85`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`**). Trên `origin/main @ 542e23b59`, Docker nhúng tường minh **`219` PDF công cộng** (`_extract_embedded_pdf_copies`, giữ nguyên **`35` layer Stage 2**).

### 20.1. Danh sách `+8` PR mới đã gộp (`#1577..#1596`)

| PR | Đợt | Commit gộp (`main`) | Nội dung chính |
| ---: | ---: | --- | --- |
| `#1577` | 307 | `4569116a4` | Cập nhật Tổng Mục Lục Mục 19 (`302` PR, `50` Định Lý Gốc, `217` PDF Docker) & khóa `test_dot307_index_302.py`. |
| `#1578` | 308 | `99f429982` | Thêm `AbortController` hủy fetch treo khi đóng/`onBeforeUnmount` + chặn `[]` / vùng sai kiểu tại `PhuThaiViModal.vue`; bọc `profileResp.json()` tại `ChinhTinhLibraryPanel.vue`; lọc `null` tại `ChanDungPanel.vue`; thêm `PhuThaiViModal.test.js` & ca đối chứng sửa tay `useActivePersonBirth`. |
| `#1580` | 309 | `671d050a4` | Chặn HTTP `200` HTML non-JSON & mảng JSON `[]` tại `6` bảng: `NguCucLibraryPanel`, `ThanMenhLibraryPanel`, `VongSaoLibraryPanel`, `CungPhuTheBacPhaiPanel`, `DinhLyGocPanel`, `ChieuDomKinhPanel` (+ `dot309JsonGuards.test.js`). |
| `#1582` | 310 | `cc37b3321` | Chặn non-JSON / mảng JSON tại `TuVi3LayerPanel` (`loadThienLuong`, `loadChuDeList`, `loadGlossary`), `TuViVsCDKCompare`, `laso/GhiChuLaSo`, `laso/theAnhSao`, `laso/useTheoLaSo` (+ `dot310LastJsonGuards.test.js`). |
| `#1584` | 311 | `8190e28f1` | Chặn non-JSON / mảng JSON tại `CapTrucPanel`, `DaiVanPanel` (`3` nhánh), `LuuNienPanel` (`vanHan`, `loadDauQuan`), `VanHanPanel` (`4` nhánh), và `stores/tuviPersonStore.js` (`fetchAvailablePersons`) (+ `dot311FinalJsonGuards.test.js`). |
| `#1588` | 312 | `ebaf37571` | Chặn non-JSON / mảng JSON & khóa race (`phien*`) tại `GiaDaoPanel` (thêm `!r.ok` cho `runLuanCon`), `NguHanhDoHinh`, và `library/SachDungToiDau` (+ `dot312GiaDaoDoHinh.test.js`). |
| `#1589` | 313 | `dbae7a93c` | Chặn non-JSON / mảng JSON cho **Tự Điển & Tìm Giờ Sinh**: `composables/useLexicon.js` (`jget/jpost/jpatch/jpatch2`), `wiki/WikiLexiconSearch.vue`, `TimGioSinh.vue` (+ `dot313LexiconJsonGuards.test.js`). |
| `#1596` | 316 | `542e23b59` | Đóng P2/P3 kiểm toán `#1584`: `Array.isArray(d.years)` + `dauQuanData?.dau_quan_year` tại `LuuNienPanel`, kiểm plain object `d.block` tại `DaiVanPanel`, kiểm `typeof thang_nhuan_note === "string"` tại `VanHanPanel`, mở rộng `dot311FinalJsonGuards.test.js`. |

### 20.2. Trạng thái tổng thể sau Đợt 316
- Các bảng **Tử Vi & Tự Điển** thuộc chuỗi `#1578..#1596` (cùng `4` thư viện `*LibraryPanel.vue` và ngăn kéo tĩnh thứ `5` `DinhLyGocPanel.vue`) đã khóa HTTP `!ok` và chặn HTML non-JSON / `null` / mảng `[]` ở tầng phản hồi chính; riêng `15` tệp dùng chung `useActivePersonBirth` gồm `TuViLaSoPanel` + `14` bảng liên môn khác (không gộp `14` bảng liên môn đó vào phạm vi chốt non-JSON của Tử Vi). Vài guard phụ/sâu và `DeepReadingPanel` (bài 99 xu) đang được đóng tiếp ở `#1592`, `#1594`, `#1600`, `#1602`.
- `0` ẩn dụ phong kiến trong lớp hiện đại (`engine/tinh_hoa/`, `dinh_ly_goc_trung_dao.json`, `hinh_tuong_hien_dai.json`).
- Kho dữ liệu giữ nguyên chuẩn: `50/50` Định Lý Gốc (`24` Tử Vi + `26` liên môn, `14` môn `>= 2`), `31/31` Hình Tượng Hiện Đại (`14 + 13 + 4`), `goc_khi.json` (`76`: `chua_ro=15, nguoc=31, so_dem=19, di_kem=11`).
- Theo dõi nối tiếp ngoài mốc `310`: `#1592` (Đợt 314), `#1594` (Đợt 315), `#1600` (Đợt 317 `DeepReadingPanel` 99 xu), `#1602` (Đợt 318).

## 21. Mốc `316` PR, `85` Chuyên Khảo, `47` Ấn Phẩm PDF A4 (`831` Trang), `50/50` Định Lý Gốc & `227` PDF Docker

> **Quy ước kiểm đếm:** `310` (Mục 20) `+ 6` PR chuỗi `yi-tu-vi` đã gộp (`#1592, #1594, #1600, #1602, #1603, #1610`) `= 316` PR đã gộp; **`85`** chuyên khảo (`01..85`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`**). Trên `origin/main @ 17eb2b094`, Docker nhúng tường minh **`227` PDF công cộng** (`_extract_embedded_pdf_copies`, giữ nguyên **`35` layer Stage 2**).

### 21.1. Danh sách `+6` PR mới đã gộp (`#1592..#1610`)

| PR | Đợt | Commit gộp (`main`) | Nội dung chính |
| ---: | ---: | --- | --- |
| `#1592` | 314 | `258794247` | Đóng P2/P3 `#1578/#1580`: lọc `null`/`[]` khỏi `passages` tầng 3 + copy/null `activeCtrl` trước `.abort()` tại `PhuThaiViModal`; chặn `!Array.isArray(c)` tại `ChanDungPanel`; kiểm `nen_tang?.dinh_nghia` & `Array.isArray(profiles)` tại `ChinhTinhLibraryPanel`; mở rộng `dot309JsonGuards.test.js`. |
| `#1594` | 315 | `dadead73b` | Đóng P2/P3 `#1582`: lọc `aliases` chuỗi + reset `_termRegex = null` + `!Array.isArray(data)` tại `TuVi3LayerPanel`; tách 2 ca test thật `span.hv-term` và `useTheAnhSao` / `TuViVsCDKCompare` tại `dot310LastJsonGuards.test.js`. |
| `#1600` | 317 | `55115cbf0` | Vá lỗi rò bài **99 xu** chéo hồ sơ ở `DeepReadingPanel.vue` (`loadSeq`/`pollSeq`, siết `saved.person_key === personKey`, `pollJob` dừng `404` & `MAX_POLL_FAILS = 3`, `encodeURIComponent(jobId)`) + thêm `DeepReadingPanel.test.js` + đóng P1/P2 test `TimGioSinh`/`useLexicon` tại `dot313LexiconJsonGuards.test.js`. |
| `#1602` | 318 | `ea30655d4` | Đóng P2/P3 `#1588`: chặn `!Array.isArray(body.tong)` & kiểm plain object `theo_buoc` tại `library/SachDungToiDau.vue`; kiểm `typeof d.error === "string"` ở cả `4` handler `GiaDaoPanel.vue`; mở rộng `dot312GiaDaoDoHinh.test.js`. |
| `#1603` | 319 | `397aeae0c` | Cập nhật Tổng Mục Lục Mục 20 (`310` PR, làm rõ phạm vi `14` bảng liên môn `useActivePersonBirth`) & khóa `test_dot319_index_310.py`. |
| `#1610` | 320 | `42729f4be` | Chặn non-JSON/sai kiểu & khóa race (`secSeq`/`atomSeq`/`taiSeq`) tại `AtomVerifyPanel.vue` và `BuocDiPanel.vue` (+ `dot320AdminWorkbenchGuards.test.js`). |

### 21.2. Trạng thái sau Đợt 320
- Đóng sạch toàn bộ PR tồn (`0` PR `yi-tu-vi` mở, `0` worktree tồn tại `42729f4be`) và giữ chuẩn `50/50` Định Lý Gốc (`24` Tử Vi + `26` liên môn, `14` môn `>= 2`), `31/31` Hình Tượng Hiện Đại (`14 + 13 + 4`), `goc_khi.json` (`76`: `chua_ro=15, nguoc=31, so_dem=19, di_kem=11`), `0` ẩn dụ phong kiến trong lớp hiện đại.
- Đợt 322 theo dõi dọn 2 điểm P2/P3 nhỏ còn lại: `setLicenseFilter` tại `AtomVerifyPanel.vue` và dọn job cũ thiếu `person_key` khỏi `localStorage` tại `DeepReadingPanel.vue`.

## 22. Mốc `322` PR, `85` Chuyên Khảo, `47` Ấn Phẩm PDF A4 (`831` Trang), `63/63` Định Lý Gốc & `231` PDF Docker

> **Quy ước kiểm đếm:** `316` (Mục 21) `+ 6` PR chuỗi `yi-tu-vi` đã gộp (`#1622, #1621, #1623, #1625, #1624, #1630`) `= 322` PR đã gộp; **`85`** chuyên khảo (`01..85`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`** — kế thừa từ Mục 14–21, không đổi trong lô này). Trên `origin/main @ 74130e1b1`, Docker nhúng tường minh **`231` PDF công cộng** (`_extract_embedded_pdf_copies`, giữ nguyên **`35` layer Stage 2**).

### 22.1. Danh sách `+6` PR mới đã gộp (`#1621..#1630`)

| PR | Đợt | Commit gộp (`main`) | Nội dung chính |
| ---: | ---: | --- | --- |
| `#1622` | 322 | `6ba84e33c` | Dọn P2 `AtomVerifyPanel.vue` (`setLicenseFilter` tăng `secSeq`/`atomSeq`, reset `loading`) và `DeepReadingPanel.vue` (`resumePending()` xóa job cũ thiếu `person_key` khỏi `localStorage`). |
| `#1621` | 321 | `a0fa5df72` | Cập nhật Tổng Mục Lục Mục 21 (mốc `316` PR, `227` PDF Docker / `35` layer) & khóa `test_dot321_index_316.py`. |
| `#1623` | 323 | `56b20f6a4` | Gắn Cặp Hình Tượng Kép 2027 (`hinh_tuong_hien_dai.json`) vào `GET /api/tu-vi/star-profiles` (allowlist 4 khóa cho cả khách ẩn danh & `owner`, 14/14 chính tinh) và dựng thẻ `.ctl-hinh-tuong` trong `ChinhTinhLibraryPanel.vue` (+ `test_dot323_star_profiles_hinh_tuong.py`, `TuViLibraryPanels.test.js`). |
| `#1625` | 325 | `2a1fb777e` | Chặn HTTP `200` HTML/mảng bằng `asPlainObj()` (giữ nguyên nhịp microtask cho `WikiChuyenKhao12Phai.test.js` `9/9`) và khóa đua (`simReqSeq`, `bookReqSeq`, `searchReqSeq`) tại `WikiChuyenKhao12Phai.vue` & `RestoredLibrary.vue` (+ `dot325WikiLibraryGuards.test.js`). |
| `#1624` | 324 | `b2f7268fd` | Mở rộng `data/tu_vi/dinh_ly_goc_trung_dao.json` từ `50 → 63` mục (**24** Tử Vi + **39** liên môn = **13** nhãn × **3** mục, `0` vi phạm NFC/tiên tri/phong kiến/`paradigm_violations`), đồng bộ `mo_ta`, docstring `dinh_ly_goc.py`, `DinhLyGocPanel.{vue,test.js}`, `test_dot274` & `test_dot275`. |
| `#1630` | 326 | `74130e1b1` | Phòng thủ JSON plain-object (không thêm nhịp microtask) & khóa đua sớm tại `PheMenhNgan.vue`, `Luan12Cung.vue`, `TuViLaSoPanel.vue`; bỏ chữ tiên tri `sẽ nhẹ hơn` → `dễ nhẹ hơn` ở Tầng 1 `Luan12Cung.vue` (+ `dot326PheMenhLuan12.test.js`). |

### 22.2. Trạng thái sau Đợt 326 (`origin/main @ 74130e1b1`)
- **`63/63` Định Lý Gốc** (`24` Tử Vi + `39` liên môn, `14` nhãn, mỗi nhãn tối thiểu `3` mục); **`31/31` Hình Tượng Hiện Đại** (`14` chính tinh + `13` phụ tinh/biến số + `4` cặp trục) đã hiển thị cả trên `ChinhTinhLibraryPanel`, `CapTrucPanel`, `DinhLyGocPanel`, `MuoiHaiCung`; `goc_khi.json` giữ trung thực **`76`** mục chưa dẫn (`chua_ro=15, nguoc=31, so_dem=19, di_kem=11`); `0` ẩn dụ phong kiến trong lớp hiện đại.
- Đang theo dõi nối tiếp ngoài mốc `322`: `#1635` (Đợt 327 — dọn trọn P3 của `#1623`: `.strip()`, khóa exact allowlist 6 trường, `Vô Chính Diệu` `None`, nhánh phụ tinh `Hóa Kỵ` và 5 biên sai kiểu trên `TuViLibraryPanels.test.js`) cùng các góp ý P2/P3 nhẹ từ `#1630` (`Luan12Cung.vue` đưa `pk !== khoaNguoi()` lên trước `luu?.status === "ok"`, `TuViLaSoPanel.vue` chặn sớm `so !== luot`).

## 23. Mốc `328` PR, `85` Chuyên Khảo, `47` Ấn Phẩm PDF A4 (`831` Trang), `63/63` Định Lý Gốc & `235` PDF Docker

> **Quy ước kiểm đếm:** `322` (Mục 22) `+ 6` PR chuỗi `yi-tu-vi` đã gộp (`#1635, #1638, #1644, #1645, #1646, #1648`) `= 328` PR đã gộp; **`85`** chuyên khảo (`01..85`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`** — kế thừa từ Mục 14–22, không đổi trong lô này). Trên `origin/main @ 3537f6bd0`, Docker nhúng tường minh **`235` PDF công cộng** (`_extract_embedded_pdf_copies`, giữ nguyên **`35` layer Stage 2**).

### 23.1. Danh sách `+6` PR mới đã gộp (`#1635..#1648`)

| PR | Đợt | Commit gộp (`main`) | Nội dung chính |
| ---: | ---: | --- | --- |
| `#1635` | 327 | `0b022f4bc` | Đóng trọn P3 `#1623`: `.strip()` ở `_hinh_tuong_public()`, khóa chính xác allowlist cấp profile ẩn danh `6` trường, ca `Vô Chính Diệu` `None` & phụ tinh `Hóa Kỵ` cắt khóa thừa `ten`, `5` biên sai kiểu trên `TuViLibraryPanels.test.js`. |
| `#1638` | 328 | `118399803` | Cập nhật Tổng Mục Lục Mục 22 (mốc `322` PR, `63/63` Định Lý Gốc, `231` PDF Docker / `35` layer) & khóa `test_dot328_index_322.py`. |
| `#1644` | 329 | `9508a6f4d` | Đóng P2/P3 `#1630`: `Luan12Cung.vue` đưa `pk !== khoaNguoi()` lên trước `luu?.status === "ok"` (+ kiểm sau `hoiTheoNguoi`), `TuViLaSoPanel.vue` chặn sớm `so !== luot`, `PheMenhNgan.vue` kiểm `personKey !== khoaNguoi()` & thiếu `phe_menh`, kèm ca đối chứng dương `.cung-lib-link` ở `dot326PheMenhLuan12.test.js`. |
| `#1645` | 330 | `7aab32fbc` | Chặn HTTP `200` HTML/mảng & khóa đua cho `4` bảng Wiki (`CrossCastPanel`, `DoGiaiPanel`, `KinhDichBrowser` `detailReqSeq`, `KinhDichGraph`) + siết `2` ca P2 trong `dot330WikiJsonGuards.test.js`. |
| `#1646` | 331 | `85e831c8b` | Chặn HTTP `200` HTML/mảng & khóa đua cho `3` bảng Wiki (`HaoSpacedRepetition`, `AuspiciousDayPanel` `computeReqSeq`, `NhatKyVanPanel` `llmReqSeq` + sửa P2 `updateOutcome` & thiếu `entries`) (+ `dot331WikiJsonGuards2.test.js`). |
| `#1648` | 332 | `3537f6bd0` | Chặn HTTP `200` HTML/mảng & khóa đua sớm cho `WikiDebateGraph` và `WikiThuyetVanKinhTruyen` (+ `dot332WikiDebateTvGuards.test.js`). |

### 23.2. Trạng thái sau Đợt 332 (`origin/main @ 3537f6bd0`)
- **`63/63` Định Lý Gốc** (`24` Tử Vi + `39` liên môn, `14` nhãn, `min=3`); **`31/31` Hình Tượng Hiện Đại** (`14` chính tinh + `13` phụ tinh/biến số + `4` cặp trục); `goc_khi.json` giữ trung thực **`76`** mục chưa dẫn (`chua_ro=15, nguoc=31, so_dem=19, di_kem=11`).
- Hoàn tất cụm `9` bảng Wiki do `yi-tu-vi` phụ trách (`#1645` `4` + `#1646` `3` + `#1648` `2`); các tệp còn `.json()` ngoài cụm này thuộc `mai-hoa` (`MaiHoaCastPanel`, `LuuVanDashboard`), `LuuNguyetTimeline` (đội khác) và `WikiLexiconSearch` (đã có `.catch(() => null)` ở `#1589`).
- `0` PR `yi-tu-vi` mở tồn sau khi gộp `#1648`.

## 24. Mốc `343` PR, Chống Đoạn Kiến Toàn Cục (`holistic_verifier` + Cohort 100 `80/91`), Gia Cố Bảo Mật Job & Khép Sạch Phòng Thủ JSON Webapp

> **Quy ước kiểm đếm:** `328` (Mục 23) `+ 15` PR chuỗi `yi-tu-vi` đã gộp (`#1659, #1662, #1669, #1671, #1672, #1673, #1675, #1680, #1681, #1684, #1685, #1686, #1697, #1698, #1701`) `= 343` PR đã gộp; **`85`** chuyên khảo (`01..85`); **`47`** ấn phẩm PDF A4 mới (`831` trang); **`63/63`** Định Lý Gốc (`24` Tử Vi + `39` liên môn); **`31/31`** Hình Tượng Hiện Đại; **`243` PDF công cộng Docker** (`35` layer Stage 2). *(Ghi chú: PR `#1696` `d0108e932` từ luồng anh em `agy/tuvi3layer-dinh-ly-goc` và các PR nhúng PDF `#1637`/`#1695` nằm ngoài bộ đếm `+15` của `yi-tu-vi`.)*

### 24.1. Danh sách `+15` PR mới đã gộp (`#1659..#1701`)

| PR | Đợt | Commit gộp (`main`) | Nội dung chính |
| ---: | ---: | --- | --- |
| `#1659` | 333 | `babe06f7c` | Cập nhật Tổng Mục Lục Mục 23 (mốc `328` PR, `63/63` Định Lý Gốc, `235` PDF Docker) & khóa `test_dot333_index_328.py`. |
| `#1662` | 334 | `9edcd2f2d` | `HoiHermesPanel.vue`: chặn rò bài hội đồng chéo hồ sơ, `404`/`MAX_POLL_FAILS = 3`, `encodeURIComponent(jobId)`. |
| `#1669` | 335 | `2de66bb4d` | Bảo mật `engine/tasks/celery_app.py` (`result_extended=True`) + `api/main.py` (khóa chủ sở hữu Celery job fail-closed, UTF-8 + `hmac.compare_digest` bytes) + `authStore.js` xóa job key ở `logout`/`login`/`signup`. |
| `#1671` | 336 | `ed1fa9d83` | Chặn HTTP `200` HTML/mảng & khóa đua cho `NapXuQrModal`, `WalletModal`, `UserBadge`, `ONgaySinh`. |
| `#1672` | 337 | `61941d633` | Chặn HTTP `200` HTML/mảng & giữ biểu mẫu lỗi OCR ở `4` modal xuất bản (`OcrJobModal`, `AddBookModal`, `EditMetadataModal`, `PlanReviewModal`). |
| `#1673` | 338 | `bec64ac52` | Chặn HTTP `200` HTML/mảng & mã hóa URL ở `LibraryView` và `PublishingWorkspace`. |
| `#1675` | 339 | `63ab60948` | Chặn HTTP `200` HTML/mảng ở `userDataStore`, `RedeemCodeWidget`, `MyPublicationsPanel` (`isSyncing` reset khi đăng xuất giữa chừng). |
| `#1680` | 340 | `48cf25aa0` | Chặn HTTP `200` HTML/mảng & khóa đua cho `useSettings`, `useWiki`, `useYiResearch`, `TamThucPanel`. |
| `#1681` | 341 | `6b719d740` | Chặn HTTP `200` HTML/mảng & khóa đua thống nhất ở `KyMonPanel` và `ThietBanPanel`. |
| `#1684` | 342 | `3df129e31` | Dựng bộ kiểm chứng toàn cục chống Đoạn kiến `engine/tu_vi/holistic_verifier.py` (`0-LLM`, Zero-PII), cổng `POST /api/tu-vi/holistic-verify` (đồng bộ `birth_longitude` + ADR-0040 + chặn `bool`/`NaN`/`Inf`), và `scripts/tu_vi_lab/do_holistic_cohort_100.py`. |
| `#1685` | 344 | `34d24d034` | Siết `11/11` `.json()` + `_load()` ở `authStore.js` kèm `authSeq` và sửa P1 khóa chết `authReady` khi ngắt `/me` khởi động. |
| `#1686` | 345 | `321f69e51` | Siết `7/7` luồng gọi API + `flags`/`flags_ky` ở `PhongThuyPanel.vue`. |
| `#1697` | 346 | `27578a4d7` | Siết `23/23` `.json()`, `userDetail`, `xuOverview`, `Content-Type` PDF/CSV và `try/catch` VIP ở `AdminPanel.vue`. |
| `#1698` | 347 | `bafceb2dc` | Siết `4` điểm `.json()` cuối (`wikiTermsStore`, `WikiText`, `QuickTasksPanel`, `LifeOverviewModal`) + `isValidLifeOverview`. |
| `#1701` | 343 | `b0b345cd3` | Nối giao diện `HolisticTuViPanel.vue` vào `TuVi3LayerPanel.vue` (mặc định đóng gọn, thanh Thanh–Trọc, `5` trục `100%`, cảnh báo Giờ Mặt Trời thật, Tầng 3 gập gọn, `0` tím AI) & xóa tạm giữ `GIU` (`GIU = {}`). |

### 24.2. Số đo thực chứng Chống Đoạn kiến (`origin/main @ bafceb2dc`)
- **Cohort 100 Liên Viện (`0-LLM`, Zero-PII, `death_year <= 2015`, mặc định kinh độ Hà Nội `105.85°E`):** `91` có giờ sinh ghi nhận, `9` thiếu giờ loại trung thực; **đối trọng Thanh–Trọc đồng thời `80/91 (87.9%)`**; `tuan_triet_menh=24`, `vo_chinh_dieu_menh=17`, `solar_shifted_hour_branch=3`, `solar_boundary_risk=10`.
- So sánh theo lĩnh vực (ngưỡng nền `n=300`: `mean=0.59, p25=0.49, p75=0.70`): `van_nghe (n=48) mean=0.6567 (sd=0.1756)` vs `quan_chinh_khoa (n=43) mean=0.6529 (sd=0.2034)` (`tro_luc_troi=40, can_bang_dan_xen=34, ma_sat_troi=17`).
- Rà soát trung thực `data/tu_vi/goc_khi.json`: **`76`** mục chưa dẫn (`chua_ro=15, nguoc=31, so_dem=19, di_kem=11`); kiểm nguyên văn `tu-vi-toan-thu-han` trong `wiki.sqlite3 ?mode=ro` không đủ chứng cứ để hạ bất kỳ mục `chua_ro` nào nên giữ nguyên `15/15`.
- Ngoài các tệp thuộc đội anh em (`BatTuPanel`, `NhanTuongPanel`, `TrangHoiTuPanel`, `LuuVanDashboard`; cùng các điểm có sẵn `try/catch` bao ngoài ở `HoangCucPanel`, `MaiHoaClock3D`, `wiki/LuuNguyetTimeline`, `nhanTuong/ClassicalMonographShelf`) và `lib/dongHo.js` (đã `.catch()`), không còn lệnh `.json()` trần trong toàn bộ cụm do `yi-tu-vi` phụ trách.

## 25. Mốc `353` PR, Tái Lập Nền `n=1000`, Chọn Tỉnh/Thành Giờ Mặt Trời, Khóa Biên 3-Layer & Đồng Bộ Bộ Test `tu_vi_lab`

> **Quy ước kiểm đếm:** `343` (Mục 24) `+ 10` PR chuỗi `yi-tu-vi` đã gộp (`#1713, #1715, #1721, #1728, #1734, #1737, #1742, #1743, #1744, #1747`) `= 353` PR đã gộp; **`85`** chuyên khảo (`01..85`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`** — kế thừa từ Mục 14–24). Trên `origin/main @ dbf01e922`, Docker nhúng tường minh **`257` PDF công cộng** (`_extract_embedded_pdf_copies`, giữ nguyên **`35` layer Stage 2**). *(Các PR anh em `#1712` @ `893c463dd` và `#1733` @ `2187ef8ea` nằm ngoài bộ đếm chuỗi `yi-tu-vi`.)*

### 25.1. Danh sách `+10` PR mới đã gộp (`#1713..#1747`)

| PR | Đợt | Commit gộp (`main`) | Nội dung chính |
| ---: | ---: | --- | --- |
| `#1713` | 348 | `59d03bf15` | Cập nhật Tổng Mục Lục Mục 24 (mốc `343` PR, Cohort 100 `80/91`, `243` PDF Docker) & khóa `test_dot348_index_343.py`. |
| `#1715` | 349 | `bd780c74b` | Siết P2/P3 hiển thị & kiểu số chặt tại `HolisticTuViPanel.vue` (`thanh_ratio` trong `[0,1]`, ẩn badge rỗng), `AdminPanel.vue` (`xu_vnd`/`xu`), `WikiText.vue` (không lưu đệm kết quả rỗng `[{}]`). |
| `#1721` | 350 | `d7e422318` | Thêm kịch bản tái lập nền dân số `scripts/tu_vi_lab/tai_lap_nguong_thanh_troc.py` (`n=1000, seed=2027, 1950..2020`, `0-LLM`, Zero-PII) & `test_dot350_nguong_thanh_troc.py`. |
| `#1728` | 351 | `581a4217e` | Chuẩn hóa nhãn giả định kinh độ trung thực `default_none_for_cast_105.85E_display` trong `tai_lap_nguong_thanh_troc.py` và `do_holistic_cohort_100.py`. |
| `#1734` | 352 | `d165412f4` | Khóa biên `TuViCastRequest.birth_longitude` (`[-180, 180]`, chặn `bool`, `NaN`, `Inf`) trong `api/schemas.py` & `test_dot352_cast_longitude_guard.py`. |
| `#1737` | 353 | `65f8294c6` | Thêm chọn 20 tỉnh/thành hiệu chỉnh Giờ Mặt Trời thật (`{ label: 'TP. Hồ Chí Minh', value: 'Hồ Chí Minh' }`) & Cặp Hình Tượng Kép 2027 (`HINH_TUONG_TRUC_2027`) ở `HolisticTuViPanel.vue`, chuyển `birth_province` qua `_HolisticVerifyRequest`. |
| `#1742` | 354 | `5211e4f26` | Khóa biên Pydantic trong `api/tu_vi_3layer.py` (`FeedbackInput` `max_length`, `atom_id` `[0, 2^63-1]` chặn `bool`, `answer` `{"dung","chua","khong"}`, `others <= 20`, `birth* <= 64`, `ten* <= 100`) & chuẩn hóa `HTTP 422` + log Zero-PII ở `cung_sau_endpoint`. |
| `#1743` | 355 | `2fb0bef20` | Gỡ nhãn nội bộ `0-LLM` khỏi docstring OpenAPI của `POST /api/tu-vi/holistic-verify`, mở xanh `tests/test_dot78_openapi_zero_leaks_full.py`. |
| `#1744` | 356 | `ff11e7d84` | Sửa `core/true_solar_time.py:_norm()` (xử lý `[-–—.,/]+` trước `.encode("ascii", "ignore")`, bỏ tiền tố hành chính, thêm alias `"hcm"`), nâng độ phủ tra cứu tên tỉnh/thành chính thức từ `1/16` lên `16/16` (giữ `Tỉnh Quảng Trị` miền `None`). |
| `#1747` | 357 | `dbf01e922` | Đồng bộ 3 dòng trạng thái cũ của PR đã gộp (`#913` `b3cfec7e8`, `#1024` `e285f4ac0`, `#1328` `842da39ef`) & hạ ngưỡng PDF `#856` (`84.818 B`, 10 trang sạch) trong `test_dot191_pd_star_pdfs.py` để xanh 7 test `tests/tu_vi_lab/`. |

### 25.2. Số liệu tái lập & trạng thái sau Đợt 357 (`origin/main @ dbf01e922`)
- **Nền dân số `n=1000` (`tai_lap_nguong_thanh_troc.py`, `seed=2027`, `1950-01-01..2020-12-31`, `default_none_for_cast_105.85E_display`):** `mean_thanh_ratio=0.5929`, `sd=0.1655`, `p25=0.4956`, `p50=0.5928`, `p75=0.7065`, `counterbalance_pct=90.8%`, `vo_chinh_dieu_menh_pct=16.8%`, `tuan_triet_menh_pct=27.2%`.
- **`data/tu_vi/goc_khi.json`:** giữ trung thực **`76`** mục chưa dẫn (`chua_ro=15, nguoc=31, so_dem=19, di_kem=11`); **`63/63`** Định Lý Gốc (`14` nhãn, `min=3`); **`31/31`** Hình Tượng Hiện Đại (`14` + `13` + `4`); **`GIU = {}`**.
- **Độ sạch kiểm thử:** `0` dòng trạng thái tạm của PR cũ tồn đọng trong toàn tệp; `tests/test_dot78_openapi_zero_leaks_full.py` xanh trở lại; `3` snapshot lịch sử cũ (`dot_4`, `dot_49`, `dot_98`) giữ nguyên làm chứng cứ mốc trước (chênh lệch thực tế đều theo hướng cải thiện: `goc_khi` `465 -> 487`, `cuc_delta_missed` `4 -> 0`).

## 26. Mốc `360` PR, Đồng Bộ Giờ Mặt Trời Toàn Cầu, Sanitize 422 Toàn App & Xác Thực Sống `kinhdich.online`

> **Quy ước kiểm đếm:** `353` (Mục 25) `+ 7` PR chuỗi `yi-tu-vi` đã gộp (`#1752, #1753, #1754, #1759, #1765, #1766, #1769`) `= 360` PR đã gộp; **`85`** chuyên khảo (`01..85`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`** — kế thừa từ Mục 14–25). Trên `origin/main @ 0e26ee13f`, Docker nhúng tường minh **`265` PDF công cộng** (`_extract_embedded_pdf_copies`, giữ nguyên **`35` layer Stage 2**).

### 26.1. Danh sách `+7` PR mới đã gộp (`#1752..#1769`)

| PR | Đợt | Commit gộp (`main`) | Nội dung chính |
| ---: | ---: | --- | --- |
| `#1752` | 358 | `03cbd492d` | Cập nhật Tổng Mục Lục Mục 25 (mốc `353` PR, `257` PDF Docker, nền `n=1000`) & khóa `test_dot358_index_353.py`. |
| `#1753` | 359 | `e13b1660a` | Đồng bộ Giờ Mặt Trời thật & `ADR-0040` cho `POST /api/tu-vi/cap-truc` qua `_BirthGeoRequest` dùng chung với `/holistic-verify` (`1990-08-14T10:50` Phú Yên đổi đúng sang `Tham Lang và Vũ Khúc`). |
| `#1754` | 360 | `c4ca4429d` | Chuẩn hóa khoảng trắng/ký tự ẩn/dấu gạch nối Unicode (`\u00a0`, `\u200b`, `\u2010-\u2015`, `\u2212`, `\uff0c/\uff0e/\uff0f`) ở `core/true_solar_time.py:_norm()` (`10/10` mẫu sao chép Word/PDF/Zalo). |
| `#1759` | 361 | `2aabd2f2d` | Sửa `holistic_verifier.py` không neo nhầm kinh độ Hà Nội `105.85°E` khi múi giờ quốc tế thiếu địa lý (xóa lệch giả tới `±11` giờ cho `UTC`, `Asia/Tokyo`, `Etc/GMT-8`, `America/New_York`). |
| `#1765` | 362 | `4b7f145e2` | Đồng bộ tỉnh/thành chọn ở `HolisticTuViPanel.vue` sang `CapTrucPanel.vue` qua `TuVi3LayerPanel.vue` (guard trim no-op, retry `503`, `alive` unmount, test emit trực tiếp). |
| `#1766` | 363 | `c98dfa2c8` | Handler `RequestValidationError` toàn cục ở `api/main.py`: sanitize trước `jsonable_encoder`, chặn `NaN`/`Infinity`/`-Infinity`, non-UTF-8 `bytes`/`bytearray`, dict key `NaN`, lồng sâu `> 64` → trả `HTTP 422` thay vì `500`. |
| `#1769` | 364 | `0e26ee13f` | `_std_meridian_for_gio()` trong `core/true_solar_time.py` ưu tiên `dt.utcoffset()`, bọc `doi_gio.mui_dung(dt, tz)` xanh cổng `ADR-0040`, quấn kinh độ quanh `180°` (sửa lệch `2` giờ `Asia/Tokyo` + `139.69°E` `Mùi -> Ngọ` và `1` giờ `Etc/GMT-8` + `109.3°E` `Ngọ -> Tỵ`). |

### 26.2. Xác thực sống trên `https://kinhdich.online` & bàn giao liên viện
- **`/api/health`:** `200`; **`POST /api/tu-vi/holistic-verify` (`birth_longitude: NaN`):** `422` (`#1766`).
- **`POST /api/tu-vi/holistic-verify` (`1965-05-15T10:30`, `"TP. Hồ Chí Minh"`):** `lon_deg=106.7, solar_datetime=1965-05-15T09:40` (`#1737` + `#1744`).
- **`POST /api/tu-vi/holistic-verify` (`1990-08-14T10:50`, `"America/New_York"`):** `lon_deg=-60.0, longitude_offset_min=0.0, Tỵ` (`#1759`).
- **`POST /api/tu-vi/holistic-verify` (`1990-08-14T10:50`, `"Asia/Tokyo"`, `139.69°E`):** `solar_datetime=1990-08-14T11:03, std_meridian_deg=135.0, longitude_offset_min=18.76, Ngọ` (`#1769`); **`"Etc/GMT-8"`, `109.3°E`:** `solar_datetime=1990-08-14T10:02, std_meridian_deg=120.0, Tỵ` (`#1769`).
- **`POST /api/tu-vi/cap-truc` (`1990-08-14T10:50`, `"Tỉnh Phú Yên"`):** `Mệnh và Thân đồng cung (Tham Lang và Vũ Khúc)` (`#1753`).
- **Frontend `assets/index-89VfeClS.js` → `TuVi3LayerPanel-UjD1EUeW.js`:** xác nhận chứa `htv-province`, `province-change`, `birth_province`, `Đỉnh núi đá đứng riêng` (`#1765`).
- **`data/tu_vi/goc_khi.json`:** giữ trung thực **`76`** mục chưa dẫn (`chua_ro=15, nguoc=31, so_dem=19, di_kem=11`); **`63/63`** Định Lý Gốc (`14` nhãn, `min=3`); **`31/31`** Hình Tượng Hiện Đại (`14` + `13` + `4`); **`GIU = {}`**.
- **Bàn giao liên viện `[NO-ACK]`:** đã báo `oz/yi-bat-tu` 2 lỗi nền ngoài phạm vi `yi-tu-vi`: `engine/bat_tu/holistic_verifier.py:157` (đã được `#1773` `8f523e189` quấn vòng trên `main` trước `#1769`), còn `engine/bat_tu/cast.py:96` chưa qua `gio_mat_troi()`.

## 27. Mốc `369` PR, Khóa Zero-PII Logger, Chuẩn Hóa Múi Giờ ASEAN/VN & Chặn Quirk ISO Python 3.14

> **Quy ước kiểm đếm:** `360` (Mục 26) `+ 9` PR chuỗi `yi-tu-vi` đã gộp (`#1778, #1780, #1782, #1783, #1786, #1797, #1799, #1800, #1802`) `= 369` PR đã gộp; **`85`** chuyên khảo (`01..85`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`** — kế thừa từ Mục 14–26). Trên `origin/main @ 2203e0a50`, Docker nhúng tường minh **`269` PDF công cộng** (`_extract_embedded_pdf_copies`, giữ nguyên **`35` layer Stage 2**).

### 27.1. Danh sách `+9` PR mới đã gộp (`#1778..#1802`)

| PR | Đợt | Commit gộp (`main`) | Nội dung chính |
| ---: | ---: | --- | --- |
| `#1778` | 365 | `a832d9abf` | Cập nhật Tổng Mục Lục Mục 26 (mốc `360` PR, `265` PDF Docker, đính chính `#1773` `8f523e189`, kiểm sống `#1769`). |
| `#1780` | 367 | `4ba15be56` | Xóa `11` chỗ ghi `str(exc)` thô trong `logger.warning` ở `api/tu_vi_3layer.py` và `api/tu_vi_routes.py`; sửa `tests/test_dot183_safety_and_api_polish.py`. |
| `#1782` | 366 | `c2e8d0b29` | `_is_vn_default_tz()` ở `engine/tu_vi/holistic_verifier.py`: chỉ fallback `105.85°E` Hà Nội cho `Asia/Ho_Chi_Minh`, `Asia/Saigon`, `Etc/GMT-7`; `Bangkok`/`Jakarta`/`Phnom_Penh`/`Vientiane` và `Etc/GMT-8` lịch sử neo `105.0°E`. |
| `#1783` | 368 | `9d4457fd1` | `normalize_aware_birth_local()` ở `engine/tu_vi/from_birth.py` & `song_la_gio_ty.py`: sửa lệch `7` giờ ISO có offset (`Z`, `z`, `+09:00`) khi thiếu kinh độ và giữ mốc `+07:00` lịch sử VN (`12/1942`, `1943–1975`). |
| `#1786` | 369 | `7c2f12998` | `_chuan_mui()` & hậu tố `'z'` trong `core/doi_gio.py`, xóa lệch khoảng trắng/hoa-thường bí danh múi VN giữa `holistic_verifier.py` và `doi_gio.py`. |
| `#1797` | 372 | `715ed9770` | `_ISO_Z_RE` và `_norm_iso_z()` trong `core/true_solar_time.py`, hỗ trợ `'z'` thường và chặn quirk Python 3.14 với `...zz`, `... z`, `1990-08-14z`/`Z`. |
| `#1799` | 370 | `f42fd55d6` | `holistic_verifier.py` tái dùng `normalize_aware_birth_local()`, sửa nhảy `+1h` (`1970` `+07:00`/`z`), lùi đúp `-2h` (`1975-06-13T00:30+08:00`), chuẩn hóa `timezone="   "`. |
| `#1800` | 371 | `7c496ce2c` | `POST /api/tu-vi/cast` chuẩn hóa ISO có offset (bọc `try/except ValueError` trả `422` Zero-PII) + bỏ `exc_info=True` (`L348`) & `print(f"...{e}")` (`L494`) ở `api/tu_vi_3layer.py` + siết AST `test_dot367`. |
| `#1802` | 374 | `2203e0a50` | Siết `_ISO_Z_RE` (hỗ trợ dấu phẩy `,123456z`) và xử lý `timezone="   "` trong `engine/tu_vi/from_birth.py`. |

### 27.2. Trạng thái bất biến & bàn giao liên viện
- **`data/tu_vi/goc_khi.json`:** giữ trung thực **`76`** mục chưa dẫn (`chua_ro=15, nguoc=31, so_dem=19, di_kem=11`); **`63/63`** Định Lý Gốc (`14` nhãn, `min=3`); **`31/31`** Hình Tượng Hiện Đại (`14` + `13` + `4`); **`GIU = {}`**.
- **Bàn giao liên viện `[NO-ACK]`:** đã báo `oz/yi-bat-tu` lỗi `api/bat_tu_holistic.py:103` fallback cứng `105.85°E` cho mọi múi giờ (`01a2d179-227a-70b1-b937-9c033c6afa8b`), song song ghi nhận `engine/bat_tu/cast.py:96`.

## 28. Mốc `376` PR, Đồng Nhất `ISO_Z_RE` (`re.ASCII`), Canary Zero-PII & Xác Thực Sống `kinhdich.online`

> **Quy ước kiểm đếm:** `369` (Mục 27) `+ 7` PR chuỗi `yi-tu-vi` đã gộp (`#1801, #1807, #1808, #1809, #1819, #1820, #1821`) `= 376` PR đã gộp; **`85`** chuyên khảo (`01..85`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`** — kế thừa từ Mục 14–27). Trên `origin/main @ 9471fd022`, Docker nhúng tường minh **`275` PDF công cộng** (`_extract_embedded_pdf_copies`, giữ nguyên **`35` layer Stage 2**).

### 28.1. Danh sách `+7` PR mới đã gộp (`#1801..#1821`)

| PR | Đợt | Commit gộp (`main`) | Nội dung chính |
| ---: | ---: | --- | --- |
| `#1801` | 373 | `af7499ea9` | Siết `_ISO_Z_RE` (`\A...\Z`, `[.,]`) dùng `.match()` trong `core/doi_gio.py`, chặn quirk Python 3.14 và tránh trùng chuỗi con `"llm"` trong `test_khong_goi_may_viet`. |
| `#1807` | 375 | `6053b20d2` | Xóa sạch `7` lời gọi `logger.exception(...)` cuối cùng rò traceback/PII ở `api/tu_vi_3layer.py` (`5`) & `api/tu_vi_routes.py` (`2`); siết cổng AST `test_dot367`. |
| `#1808` | 376 | `25e574b18` | Đồng bộ `_ISO_Z_RE` (`\A...\Z`, `[.,]`) ở `core/true_solar_time.py` và siết `test_dot372` dùng `Etc/GMT-8` bắt hồi quy naive-parse. |
| `#1809` | 377 | `b20151f03` | Cập nhật Tổng Mục Lục Mục 27 (mốc `369` PR, `269` PDF Docker) & khóa `test_dot377_index_369.py`. |
| `#1819` | 378 | `a31ca8ad1` | Gom **một hằng duy nhất** `ISO_Z_RE` (`re.ASCII`, `\A...\Z`, `[.,]`) + `norm_iso_z()` tại `core/doi_gio.py` dùng chung 4 tệp (`doi_gio`, `true_solar_time`, `from_birth`, `api/tu_vi_routes`). |
| `#1820` | 379 | `4574e9939` | Khóa kiểm thử canary runtime vĩnh viễn cho `yi_tuvi_cdk_luan_noi_tam` Zero-PII (`HTTP 422`, `exc_info is None`) và cập nhật docstring `test_dot183_safety_and_api_polish.py`. |
| `#1821` | 380 | `9471fd022` | Nhãn mặc định tỉnh/thành động theo múi giờ ở `HolisticTuViPanel.vue` (chỉ hiện `105,85°E Hà Nội` cho múi VN) và bỏ hậu tố `(Vô Chính Diệu)` khỏi tiêu đề T1 `vo_chinh_dieu`. |

### 28.2. Xác thực sống trên `https://kinhdich.online` & khép bàn giao liên viện
- **`Asia/Bangkok`, `1990-08-14T10:50`:** `lon_deg=105.0, longitude_offset_min=0.0, solar_datetime=1990-08-14T10:44` (`#1782` sống).
- **`Asia/Ho_Chi_Minh`, `1970-06-15T07:30+07:00`:** `clock_datetime=1970-06-15T07:30, solar_datetime=1970-06-15T07:33, Thìn` (`#1799` sống).
- **`Etc/GMT-8`, `1975-06-13T00:30+08:00`:** `clock_datetime=1975-06-12T23:30, solar_datetime=1975-06-12T23:30, Tý` (`#1799` sống).
- **`Asia/Ho_Chi_Minh`, `1990-08-14T03:50:00z`:** `clock_datetime=1990-08-14T10:50, solar_datetime=1990-08-14T10:48, Tỵ`; chuỗi lỗi `03:50:00zz` & `1990-08-14z` trả `HTTP 422` (`#1783/#1797/#1800/#1801/#1802/#1808` sống).
- **Khép bàn giao liên viện `[NO-ACK]`:** cả 2 mục báo sang `oz/yi-bat-tu` ở Mục 27 đã được sửa trên `main` (`engine/bat_tu/cast.py:96` qua `#1779` `a25139806`; `api/bat_tu_holistic.py:103` qua `#1784` `14225721e`).
- **Bất biến:** **`63/63`** Định Lý Gốc (`14` nhãn, `min=3`); **`31/31`** Hình Tượng Hiện Đại (`14` + `13` + `4`); `goc_khi.json` giữ trung thực **`76`** mục chưa dẫn (`chua_ro=15, nguoc=31, so_dem=19, di_kem=11`); **`GIU = {}`**.

## 29. Mốc `388` PR, Tuổi Mụ Âm Lịch Thật Quanh Tết, Quét Sạch Zero-PII & `63/63` Tiêu Đề Tầng 1

> **Quy ước kiểm đếm:** `376` (Mục 28) `+ 12` PR chuỗi `yi-tu-vi` đã gộp (`#1827, #1828, #1830, #1832, #1833, #1836, #1837, #1838, #1842, #1844, #1847, #1849`; các PR làn QA `ca*` như `#1806`, `#1831` vẫn tách riêng theo quy ước Mục 25–28) `= 388` PR đã gộp; **`85`** chuyên khảo (`01..85`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`** — kế thừa từ Mục 14–28). Trên `origin/main @ 1e31abcf5`, Docker nhúng tường minh **`281` PDF công cộng** (`_extract_embedded_pdf_copies`, giữ nguyên **`35` layer Stage 2**).

### 29.1. Danh sách `+12` PR mới đã gộp (`#1827..#1849`)

| PR | Đợt | Commit gộp (`main`) | Nội dung chính |
| ---: | ---: | --- | --- |
| `#1827` | 381 | `167ee3b47` | Cập nhật Tổng Mục Lục Mục 28 (mốc `376` PR, `275` PDF Docker) & khóa `test_dot381_index_376.py`. |
| `#1828` | 382 | `23a12ea80` | Gỡ `22` hậu tố ngoặc thuật ngữ cổ khỏi tiêu đề T1 Định Lý Gốc Tử Vi (giữ `(tổng bù trừ = 0)` của `tu_hoa_tong_khong`). |
| `#1830` | 383 | `b4e778fe0` | Chuyển `hop_hon`, `duyen_ca_nhan_endpoint`, `gia_dao` sang `nam_am_lich(birth, tz)` + `nam_am_lich_hien_tai()` (sửa lệch `+1` tuổi và năm bắt đầu trên `2027-01-01`), thêm `.strip()` và `422` Zero-PII. |
| `#1832` | 384 | `17324c702` | Xóa sạch `logger.exception` (gồm `person_key`), biến lỗi thô và `str(e)` trong `run_all` ở `engine/tu_vi/analyzer.py` & `doc_sau_nen.py`. |
| `#1833` | 385 | `7164bc31f` | Chuyển `engine/tu_vi/phu_the/cung_lien_quan.py` & `api/tu_vi_routes.py:1211` sang năm âm lịch, chặn `bool` & năm `<= 0`, thêm `.strip()` và đổi `_error` sang `type(e).__name__`. |
| `#1836` | 386 | `fe2d38d42` | `normalize_aware_birth_local()` trả `clean` đã `.strip()` cho chuỗi naive hợp lệ (bảo toàn `"1990-08-14 10:30"` và chuỗi sai định dạng theo Đợt 368). |
| `#1837` | 387 | `9a470448d` | Gỡ nốt `39` hậu tố lặp `(Môn · ...)` ở các mục liên môn trong `data/tu_vi/dinh_ly_goc_trung_dao.json` (`63/63` tiêu đề T1 sạch thuật ngữ cổ). |
| `#1838` | 388 | `23e55ad0b` | Xóa nốt `str(e)` trả ra ở `phe_menh()` (`L864`) & `_phe_menh_sau_batch_call()` (`L980`), thêm cổng AST động theo mọi `ast.ExceptHandler.name`. |
| `#1842` | 389 | `53a1d153e` | Quét sạch `str(e)` ở `deep_cung.py`, `phu_the/nen.py`, `van_han.py`, `concept_dict.py` và bổ sung `encoding="utf-8"` cho `cdk_cach_cuc_matcher.py`. |
| `#1844` | 390 | `89c621b9a` | Xóa sạch `6/6` điểm `logger.exception`/biến lỗi thô ở `api/sync.py` (`L322, 611, 669, 836, 879, 1297`), kèm canary `sync_tu_vi_van_han` & `duyen_tho_bridge`. |
| `#1847` | 391 | `41a09b6aa` | Đổi log `hermes_deep_reading_enqueue` (`api/main.py:4152`) sang `type(e).__name__` và sửa patch `api.auth.require_owner` trong `tests/test_thietban_sync_admin_err_masking.py`. |
| `#1849` | 392 | `1e31abcf5` | Thêm giải nghĩa đời thường ngay trên 2 nhãn `HolisticTuViPanel.vue` (`Mệnh Vô Chính Diệu (ô Bản mệnh không có sao chính · đọc kèm ô đối diện)` và `Có Tuần/Triệt tại Mệnh (nhịp chững & lọc lại)`). |

### 29.2. Bất biến dữ liệu & lưu ý kiểm chứng sống
- **Bất biến:** **`63/63`** Định Lý Gốc (`14` nhãn, `min=3`, `62` mục không dấu ngoặc + `tu_hoa_tong_khong` chỉ giữ `(tổng bù trừ = 0)`); **`31/31`** Hình Tượng Hiện Đại (`14` + `13` + `4`); `goc_khi.json` giữ trung thực **`76`** mục chưa dẫn (`chua_ro=15, nguoc=31, so_dem=19, di_kem=11`); **`GIU = {}`**.
- **Lưu ý xác thực sống `kinhdich.online`:** `/api/health` trả `200`, frontend mới `assets/index-KxYuMSHr.js` đã lên; `POST /api/tu-vi/duyen` đang tạm chạm trần `tuvi_cast` `120` lần/`3600s` (HTTP `429`), cần kiểm tra lại sau khi cửa sổ reset để xác nhận `1990-05-15` trả `tuoi_mu: 37, tu_nam: 2026`.

## 30. Mốc `400` PR, Sạch `.exception()` Toàn `engine/tu_vi/` & Xác Thực Sống `#1830`/`#1849`

> **Quy ước kiểm đếm:** `388` (Mục 29) `+ 12` PR chuỗi `yi-tu-vi` đã gộp (`#1854, #1855, #1856, #1857, #1858, #1864, #1865, #1866, #1867, #1868, #1873, #1874`) `= 400` PR đã gộp; **`85`** chuyên khảo (`01..85`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`** — kế thừa từ Mục 14–29). Trên `origin/main @ f8b76e336`, Docker nhúng tường minh **`285` PDF công cộng** (`_extract_embedded_pdf_copies`, giữ nguyên **`35` layer Stage 2**).

### 30.1. Danh sách `+12` PR mới đã gộp (`#1854..#1874`)

| PR | Commit gộp (`main`) | Nội dung chính |
| ---: | --- | --- |
| `#1854` | `76f2b9742` | Xóa biến lỗi thô ở `hermes_council_enqueue` (`api/main.py:4108`) sang `type(e).__name__` (Đợt 394). |
| `#1855` | `2eecdc634` | Cập nhật Tổng Mục Lục Mục 29 (mốc `388` PR, `281` PDF Docker) & khóa `test_dot393_index_388.py` (Đợt 393). |
| `#1856` | `c4ef47697` | Xóa `6` lời gọi `logger.exception` ở `api/admin.py`, `api/hoang_cuc.py`, `api/thiet_ban.py`, `api/wiki_strata12.py` và sửa `tests/test_dot99_thiet_ban_error_hide.py` (Đợt 395). |
| `#1857` | `ba69fe550` | Che mảng `detail` Pydantic thô thay vì `JSON.stringify` trên `TuVi3LayerPanel.vue` (Đợt 397). |
| `#1858` | `f5163f46e` | Xóa `str(e)` còn sót ở `engine/tinh_duyen/batu_process.py`, `engine/atomization/` và `engine/tinh_hoa/soan.py` (Đợt 396). |
| `#1864` | `258cc7a65` | Xóa `2` lời gọi `_log.exception` ở `api/topup.py:276,308` và `exc_info=True` ở `api/buoc_di.py:48`, kèm AST gate chặt. |
| `#1865` | `30faa36d8` | Xóa biến lỗi thô `{e}` & `person_id!r` khỏi `4` cảnh báo `logger.warning` ở `api/auth.py:478,600,1079,1085`. |
| `#1866` | `99383db14` | Bỏ địa chỉ email `to`, `resp.text[:300]` và biến lỗi thô khỏi nhật ký `engine/email/resend_client.py:77,88,92`. |
| `#1867` | `b35b066f1` | Xóa biến lỗi thô & đường dẫn khỏi `4` cảnh báo `api/admin.py:430,622,769,803` và sửa `tests/test_dot92_download_nosniff.py` xanh `3/3`. |
| `#1868` | `a681cf289` | Cắt `.trim()` thông báo lỗi khoảng trắng ở `TuVi3LayerPanel.vue` và bo góc nhãn `HolisticTuViPanel.vue` (`border-radius: 10px`, `line-height: 1.35`). |
| `#1873` | `2454f9579` | Xóa biến lỗi thô, `tu_hoa_phai` thô & `.exception()` ở `6` nhật ký khách hàng trên `api/main.py` (`4064,4075,4197,6874,6915,6921`). |
| `#1874` | `f8b76e336` | Xóa điểm `.exception()` cuối cùng trong toàn bộ `engine/tu_vi/` tại `engine/tu_vi/cach_cuc_named.py:301` (`0` `.exception`/`exc_info`/`traceback` còn lại). |

### 30.2. Xác thực sống trên `https://kinhdich.online` (`2027-01-01`) & bất biến
- **`POST /api/tu-vi/duyen` (`#1830` sống):** `birth="1990-05-15T10:00"` (`Asia/Ho_Chi_Minh`) trả `tuoi_mu: 37` (đã hết lệch `+1` tuổi); `birth="1990-01-15T10:00"` (trước Tết Canh Ngọ) trả `tuoi_mu: 38`.
- **Frontend live `assets/index-BJxeRvCC.js` / `TuVi3LayerPanel-F-HNslVc.js` (`#1849` sống):** đã hiện giải nghĩa `ô Bản mệnh không có sao chính` và `nhịp chững & lọc lại`.
- **Quét sạch Zero-PII mốc `400` PR:** `engine/tu_vi/` đạt **`0`** `.exception()` / `exc_info` / `stack_info` / `format_exc` / `print_exc`; toàn bộ `api/*.py` ngoài `api/main.py` đạt **`0`** `.exception()` / `exc_info=True`.
- **Bất biến:** **`63/63`** Định Lý Gốc (`14` nhãn, `min=3`, `62` mục không dấu ngoặc + `tu_hoa_tong_khong` chỉ giữ `(tổng bù trừ = 0)`); **`31/31`** Hình Tượng Hiện Đại (`14` + `13` + `4`); `goc_khi.json` giữ trung thực **`76`** mục chưa dẫn (`chua_ro=15, nguoc=31, so_dem=19, di_kem=11`); **`GIU = {}`**.

## 31. Mốc `416` PR, Khóa Toàn Kho `0` `.exception()` & `0` `traceback.*`, Chuẩn Năm Âm `2026`

> **Quy ước kiểm đếm:** `400` (Mục 30) `+ 16` PR chuỗi `yi-tu-vi` đã gộp (`#1876, #1882, #1884, #1885, #1888, #1890, #1896, #1897, #1898, #1899, #1901, #1905, #1907, #1908, #1909, #1911`) `= 416` PR đã gộp; **`85`** chuyên khảo (`01..85`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`** — kế thừa từ Mục 14–30). Trên `origin/main @ 9311acf7a`, Docker nhúng tường minh **`291` PDF công cộng** (`_extract_embedded_pdf_copies`, giữ nguyên **`35` layer Stage 2**).

### 31.1. Danh sách `+16` PR mới đã gộp (`#1876..#1911`)

| PR | Commit gộp (`main`) | Nội dung chính |
| ---: | --- | --- |
| `#1876` | `8a7668ec8` | Xóa biến lỗi thô cuối cùng ngoài `api/main.py` tại `api/trang_hoi_tu_routes.py:318`. |
| `#1882` | `97c56b8a2` | Che `str(res.result)` ở `2` endpoint job Celery (`api/main.py:4122,4166`) & nâng log 500 `yi_wiki_life_overview`. |
| `#1884` | `0064a9012` | Cập nhật Tổng Mục Lục Mục 30 mốc `400` PR (`#1854..#1874`) & khóa `test_dot400_index_400.py`. |
| `#1885` | `2c886f30f` | Che `str(res.result)` ở `3` endpoint poll job Celery trong `api/sync.py:631,689,908`. |
| `#1888` | `a7145c04b` | Xóa `7` `_log.exception` ở `engine/atomization/output_filler_v2.py` & `exc_info=True` ở `engine/cross_paradigm/plain_tiers.py:336`. |
| `#1890` | `4e334b41b` | Xóa `.exception()`, lỗi thô & nguy cơ lộ token Telegram trong `kanban_council.py` và `telegram_bridge.py`. |
| `#1896` | `4cf08dcd5` | Xóa `5` điểm `.exception()` cuối cùng trong `engine/yi_publishing/` (`0` còn lại toàn `engine/` & `core/`). |
| `#1897` | `d60a698ea` | Xóa `10` điểm `.exception()` / `exc_info` / lỗi thô phần `< 8000` của `api/main.py`. |
| `#1898` | `801f2bb38` | Tắt `httpx`/`httpcore` `INFO` lộ URL token & bỏ PII/token suffix trong `telegram_bridge.py`. |
| `#1899` | `0b32cdcf1` | Che `JSON.stringify(data).slice(0, 200)` & mảng `detail` Pydantic khi bulk API lỗi ở `ChieuDomKinhPanel.vue`. |
| `#1901` | `33898ee58` | Dùng `nam_am_lich_hien_tai()` cho `luu_nien_gan` trong `engine/tinh_duyen/reading.py:770` (hết rớt `2026`). |
| `#1905` | `2f3562651` | Xóa biến lỗi thô `ProviderError` trong log `engine/yi_hermes/chat.py:564`. |
| `#1907` | `6de8c27f0` | Xóa `10` `.exception()` cuối cùng toàn kho (`api/main.py` publishing) & khóa AST gate `test_repo_zero_exception_logging.py`. |
| `#1908` | `405261990` | Gom helper `cdkCleanErrText(data)` & bỏ rò `txt.slice(0, 200)` khi non-JSON trên `ChieuDomKinhPanel.vue`. |
| `#1909` | `b82c07386` | Xóa `traceback.print_exc()` cuối cùng toàn kho (`engine/yi_research/_runner.py`), sửa `test_dot173_api_err_no_leak.py` & khóa AST gate `test_repo_zero_traceback.py`. |
| `#1911` | `9311acf7a` | Đổi `_age_now()` và `_asp3_ung_ky()` trong `engine/cross_paradigm/hon_nhan_song_phai.py` sang `tuoi_mu()` & `nam_am_lich_hien_tai()`. |

### 31.2. Khóa toàn kho Zero-PII & bất biến dữ liệu
- **Khóa AST toàn bộ `api/`, `engine/`, `core/`:** **`0`** lời gọi `.exception()` / `exc_info` / `stack_info` (`test_repo_zero_exception_logging.py`); **`0`** lệnh `import traceback` / `traceback.*` (`test_repo_zero_traceback.py`); **`0`** biến ngoại lệ thô trong `api/*.py` ngoài `api/main.py`.
- **Chuẩn năm âm lịch trước Tết Đinh Mùi (`2027-01-01` → âm `2026` Bính Ngọ):** đã đồng bộ `engine/tinh_duyen/reading.py` (`#1901`) và `engine/cross_paradigm/hon_nhan_song_phai.py` (`#1911`), giữ đúng tuổi mụ và mốc `2026`.
- **Bất biến:** **`63/63`** Định Lý Gốc (`14` nhãn, `min=3`, `62` mục không dấu ngoặc + `tu_hoa_tong_khong` chỉ giữ `(tổng bù trừ = 0)`); **`31/31`** Hình Tượng Hiện Đại (`14` + `13` + `4`); `goc_khi.json` giữ trung thực **`76`** mục chưa dẫn (`chua_ro=15, nguoc=31, so_dem=19, di_kem=11`); **`GIU = {}`**.

## 32. Mốc `426` PR, Sạch Toàn Bộ Log Lỗi Thô & `goc_khi.json` `chua_ro` `15 → 10`

> **Quy ước kiểm đếm:** `416` (Mục 31) `+ 10` PR chuỗi `yi-tu-vi` đã gộp (`#1915, #1916, #1918, #1919, #1920, #1924, #1927, #1928, #1929, #1933`) `= 426` PR đã gộp; **`85`** chuyên khảo (`01..85`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`** — kế thừa từ Mục 14–31).

### 32.1. Danh sách `+10` PR mới đã gộp (`#1915..#1933`)

| PR | Commit gộp (`main`) | Nội dung chính |
| ---: | --- | --- |
| `#1915` | `1baee2d74` | Bỏ hardcode `2026` ở `_AnalyzeRequest`, `/api/tu-vi/dau-quan`, `/api/tu-vi/analyze/*` và `engine/tu_vi/phu_the/trong_cung.py`. |
| `#1916` | `470709592` | Gắn `field(repr=False)` cho `TelegramConfig.token` và khôi phục mức log `httpx`/`httpcore` trong `finally`. |
| `#1918` | `5e59055c3` | Che biến lỗi thô `{e}` ở nhánh `catalog_sync` trong `engine/yi_research/_runner.py:60`. |
| `#1919` | `b27036a81` | Cập nhật Tổng Mục Lục Mục 31 mốc `416` PR (`#1876..#1911`) & khóa `test_dot416_index_416.py`. |
| `#1920` | `e5608b9a6` | Làm sạch `resp.statusText`, `cdkXuBlocked` & `loadDeepInterpAll` kèm kiểm thử runtime mocked `fetch` trên `ChieuDomKinhPanel.vue`. |
| `#1924` | `3597ece06` | Xóa nốt hardcode `2026` ở `GET /api/tu-vi/luu-nguyet`, `POST /api/tu-vi/van-han` và `TuViAnalyzer.run_all`. |
| `#1927` | `2fabb9ad1` | Xóa `13` biến ngoại lệ thô trong logger `core/` & đường khách hàng (`digest.py` bỏ `uid`, `trang_hoi_tu.py` bỏ `case_label`, `cau_sach.py:247`). |
| `#1928` | `9a38e12e9` | Xóa `9` biến ngoại lệ thô & `5` `cache_dir` trong logger `engine/yi_wiki/strata12_{grounding,research}.py`. |
| `#1929` | `0725a1592` | Xóa `24` biến lỗi thô & `text[:200]` trong logger `engine/yi_publishing/` (`translator.py:786`, `five_layer_page.py:327`, AST đệ quy `DEEP_SCAN_HITS=0`). |
| `#1933` | `cfa1112e8` | Bổ sung trung thực `5` lối dẫn `bac="suy"` trong `data/tu_vi/goc_khi.json` (`khong_dan.so` `76 → 71`, `chua_ro` `15 → 10`, **0 bịa nguồn**). |

### 32.2. Bất biến dữ liệu sau Mục 32
- **Chuẩn năm âm lịch `2026` toàn tuyến Tử Vi:** hoàn tất `#1901`, `#1911`, `#1915`, `#1924` (giữ `2026` trước Tết Đinh Mùi `2027-02-06`, tự động sang `2027` sau Tết).
- **Bảo mật logger `core/` + `engine/` + `api/`:** `0` `.exception()` / `exc_info` / `stack_info` (`#1907`), `0` `traceback.*` (`#1909`), sạch `46` điểm biến lỗi thô (`#1927`, `#1928`, `#1929`).
- **Bất biến:** **`63/63`** Định Lý Gốc (`14` nhãn, `min=3`, `62` mục không dấu ngoặc + `tu_hoa_tong_khong` chỉ giữ `(tổng bù trừ = 0)`); **`31/31`** Hình Tượng Hiện Đại (`14` + `13` + `4`); `goc_khi.json` giảm trung thực xuống **`71`** mục chưa dẫn (`chua_ro=10, nguoc=31, so_dem=19, di_kem=11`); **`GIU = {}`**.

## 33. Mốc `435` PR, `86` Chuyên Khảo & Khóa Cứng `3` Bất Biến Zero-PII Vào Cổng CI (`361 → 363`)

> **Quy ước kiểm đếm:** `426` (Mục 32) `+ 9` PR chuỗi `yi-tu-vi` đã gộp (`#1931, #1942, #1949, #1950, #1951, #1956, #1962, #1964, #1967`) `= 435` PR đã gộp; **`86`** chuyên khảo (`01..86`, mới thêm `86-KIEM-DINH-DA-BIEN-HOLISTIC-N600-WIKIDATA.md`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`** — kế thừa từ Mục 14–32).

### 33.1. Danh sách `+9` PR mới đã gộp (`#1931..#1967`)

| PR | Commit gộp (`main`) | Nội dung chính |
| ---: | --- | --- |
| `#1931` | `f0ba75f3e` | Khóa cứng **`3` bất biến AST Zero-PII toàn kho** (`0` `.exception()`/`exc_info`/`stack_info`, `0` `traceback.*`, `0` biến lỗi thô đệ quy kèm chặn `type(e, kw=...)`) vào cổng CI `scripts/ci/gate.sh` (`361 → 363`). |
| `#1942` | `1cf7caa9d` | Xóa `6` `cache_dir` còn sót ở logger `engine/yi_wiki/strata12_research.py` & thêm bí danh định tuyến `"cung cộng sự"`. |
| `#1949` | `df67621ba` | Xóa `16` lệnh log `str(e)[:...]` cuối cùng toàn kho (`expert_context.py`, `la_cho_sage.py`, `chan_dung.py`) & thêm cổng AST đệ quy `test_repo_zero_raw_logger_all.py`. |
| `#1950` | `98aad8b02` | Cập nhật Tổng Mục Lục Mục 32 mốc `426` PR (`#1915..#1933`) & khóa `test_dot426_index_426.py`. |
| `#1951` | `7ab822b11` | Thêm `ba_tang_nam` và `ba_tang_thang` (3 tầng đời thường) cho Vận Năm Đinh Mùi 2027 & 12 tháng Lưu Nguyệt, đổi hiển thị `"Nô Bộc" → "Cộng Sự"`. |
| `#1956` | `c86fc8936` | Che nội dung `job.query` khỏi stdout trong `engine/yi_research/_runner.py:18` (chỉ ghi `query_len`). |
| `#1962` | `0d94429cd` | **Chuyên khảo 86:** kiểm định đa biến `holistic_verifier` trên `N = 600` nhân vật lịch sử Wikidata (`20.000` hoán vị có **refit** `LOEO` unit-centroid, `7.200` lá số xoay 12 giờ; `0/7` đạt `q < 0,05`, phát hiện Jaccard Tầng 1 `0,6754` và lệch nền `thuc_te = 16/600`). |
| `#1964` | `9b9f6612f` | Bỏ rò `output_text[:300]` & đường dẫn đầy đủ trong `engine/yi_publishing/image_redraw_gemini.py`. |
| `#1967` | `f02fdbc17` | Che `str(e)`/`Full msg`/đường dẫn đầy đủ trong `engine/ai/precast.py`, `image_redraw_openrouter.py` & `strata12_research.py` (PDF). |

### 33.2. Bất biến hệ thống sau Mục 33
- **Cổng chặn CI (`scripts/ci/gate.sh`):** **`EXPECTED_FILES=363`** gồm đủ `tests/test_repo_zero_exc_and_tb.py` và `tests/test_dot173_api_err_no_leak.py` (quét `>= 600` tệp `.py` trong `api/`, `engine/`, `core/`).
- **Kho tri thức & hiển thị:** **`86`** chuyên khảo (`01..86`); **`63/63`** Định Lý Gốc (`14` nhãn, `min=3`); **`31/31`** Hình Tượng Hiện Đại (`14` + `13` + `4`); `goc_khi.json` giữ trung thực **`71`** mục chưa dẫn (`chua_ro=10, nguoc=31, so_dem=19, di_kem=11`); **`GIU = {}`**.
- **Giao diện trực tiếp:** `#1920` đã xác nhận hoạt động trên `kinhdich.online` (`ChieuDomKinhPanel-jw71Cgg8.js`, không còn `statusText` thô).

## 34. Mốc `444` PR, `86` Chuyên Khảo & Khép Trọn 4 Trụ `decisions/0057`

> **Quy ước kiểm đếm:** `435` (Mục 33) `+ 9` PR chuỗi `yi-tu-vi` đã gộp (`#1961, #1973, #1976, #1977, #1978, #1979, #1982, #1983, #1984`) `= 444` PR đã gộp; **`86`** chuyên khảo (`01..86`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`** — kế thừa từ Mục 14–33). Trên `origin/main @ 2060f4ee0`, cổng CI đạt **`EXPECTED_FILES=393`** (tăng `363 → 393` từ lô anh em `#1957` `3711caadc`, ngoài bộ đếm `+9`) và Docker nhúng tường minh **`299` PDF công cộng** (`_extract_embedded_pdf_copies`, **`35` layer Stage 2**; phần tăng `291 → 299` gồm 4 cặp sách `#117..#120` từ `#1886` `db41baaf5`, `#1889` `1e5a468da`, `#1895` `bd1618151`, `#1906` `9a74a0627`).

### 34.1. Danh sách `+9` PR mới đã gộp (`#1961..#1984`)

| PR | Commit gộp (`main`) | Nội dung chính |
| ---: | --- | --- |
| `#1961` | `fbf843fb2` | Khép đầu-cuối Đinh Mùi 2027: cổng `GET /api/tu-vi/luu-nien-12-thang` (khóa `_validate_timezone`, `normalize_gender_nfc`, chặn ngày thiếu giờ), `getLuuNien12Thang()` & ngăn 3 tầng đời thường trong `LuuNguyet2027Card.vue` (`GIU = {}`). |
| `#1973` | `221bedab6` | Che `{exc}` WeasyPrint ở `engine/yi_library/restored_books.py` và gỡ lỗi ngẫu nhiên chuỗi hex `"1990"` trong `TrangChu.test.js`. |
| `#1976` | `657d09697` | **`holistic_verifier` V2** (`verifier_revision: 2`): cân bằng mật độ sao nhóm `Thực tế & kỷ luật` (`16/600 → 103/600`), nâng entropy (`2,1206 → 2,2896` bit), hạ Jaccard Tầng 1 trên `N = 600` từ **`0,6754 → 0,4432`** (`-34,4%`, trùng y hệt `3,773% → 0,163%`, `0` từ chuyên môn/tiên tri). |
| `#1977` | `1265c8db1` | Cập nhật Tổng Mục Lục Mục 33 mốc `435` PR & `86` chuyên khảo (`#1931..#1967`) & khóa `test_dot435_index_435.py`. |
| `#1978` | `a0d919102` | `HolisticTuViPanel.vue`: ưu tiên hiển thị `tier1_plain_vi.lines` chống Barnum (lọc trùng `headline` và `solar.summary_vi`, lùi về `thanh_troc.signals_vi` khi thiếu). |
| `#1979` | `0a711c912` | Dựng `client/webapp/src/lib/namAmLich.js` (`146` mốc Tết Việt Nam `UTC+7` từ `1900..2045`, dịch `+1h` giờ `Tý` `23:00`, đối chiếu `438/438` khớp `solar_to_lunar`), gắn vào `ChieuDomKinhPanel.vue` & `TuViLaSoPanel.vue`. |
| `#1982` | `d814184a8` | Dọn `5` điểm `P2/P3` sau `#1976..#1978` (câu `area_line` mượt, phủ đủ `14/14` chính tinh trong `test_dot432`, nới `EXPECTED_FILES >= 363` ở `test_dot435`, đường dẫn tuyệt đối `_WIKI_DB` ở `engine/tu_vi/van_han.py`). |
| `#1983` | `ca9338b88` | Đồng bộ `namAmLichHienTai()` (`UTC+7`) thay năm dương lịch tại `DangSonPanel.vue` & `HoangCucPanel.vue`. |
| `#1984` | `2060f4ee0` | Truyền `:gender="activePerson?.gender || 'nam'"` từ dải Tết Đinh Mùi 2027 trên `TrangChu.vue` vào `<LuuNguyet2027Card>`. |

### 34.2. Khép trọn 4 trụ `decisions/0057` & bất biến dữ liệu
- **4 trụ thực chiến** *(theo chỉ đạo `0057` của chiến dịch Tử Vi — lưu ý tệp `docs/decisions/0057-phong-tu-soi-cuc-bo-va-dung-mo-sach-sau-240.md` trên kho là ADR của làn Nhân Tướng)*: **(1)** `goc_khi.json` giảm trung thực `76 → 71` (`chua_ro: 15 → 10`, không bịa trích dẫn, `#1933`); **(2)** kiểm định đa biến chống Barnum `N = 600` (`#1962`) + `holistic_verifier` V2 (`#1976`, `#1978`, `#1982`); **(3)** `321` thẻ biên dịch qua đủ `12/12` môn (`#491` `daa2801e1`) & bí danh định tuyến `"cung cộng sự"` (`#1942` `1cf7caa9d`); **(4)** Vận Năm Đinh Mùi 2027 & 12 tháng Lưu Nguyệt 3 tầng đời thường đầu-cuối (`#1951`, `#1961`, `#1979`, `#1983`, `#1984`).
- **Cổng CI & bất biến trên `origin/main @ 2060f4ee0`:** **`EXPECTED_FILES=393`** (`3` bất biến AST Zero-PII toàn kho); **`299` PDF công cộng Docker** (`35` layer Stage 2); **`86`** chuyên khảo (`01..86`); **`63/63`** Định Lý Gốc (`14` nhãn, `min=3`); **`31/31`** Hình Tượng Hiện Đại (`14` + `13` + `4`); **`goc_khi.json = 71`** (`chua_ro=10, nguoc=31, so_dem=19, di_kem=11`); **`GIU = {}`**.
- **Lưu ý kiểm chứng sống:** tại thời điểm mở Mục 34 (`2060f4ee0`), `kinhdich.online` đang phục vụ gói `assets/index-Cn1HfB-4.js`; cổng `/api/tu-vi/luu-nien-12-thang` trả `404` do Coolify chưa dựng xong bản sau `#1961` — sẽ rà lại sau khi triển khai hoàn tất.

## 35. Mốc `450` PR, Đồng Bộ Đằng Sơn · Đại Vận · Lưu Nguyệt 2027 & Phủ Sạch Nhãn `"Cộng sự"`

> **Quy ước kiểm đếm:** `444` (Mục 34) `+ 6` PR chuỗi `yi-tu-vi` đã gộp (`#1992, #1993, #1994, #1996, #2001, #2002`) `= 450` PR đã gộp; **`86`** chuyên khảo (`01..86`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`** — kế thừa từ Mục 14–34). Trên `origin/main @ 1fb69b0bd`, cổng CI đạt **`EXPECTED_FILES=474`** (tăng `393 → 474`, `+81` từ 3 lô sách cổ anh em `#1986` `792d0d807`, `#1968` `96694c97b`, `#1974` `6751253bf`, ngoài bộ đếm `+6`) và Docker nhúng tường minh **`299` PDF công cộng** (`_extract_embedded_pdf_copies`, **`35` layer Stage 2**).

### 35.1. Danh sách `+6` PR mới đã gộp (`#1992..#2002`)

| PR | Commit gộp (`main`) | Nội dung chính |
| ---: | --- | --- |
| `#1992` | `a0d09f4ab` | Cập nhật Tổng Mục Lục Mục 34 mốc `444` PR & `86` chuyên khảo (`test_dot444_index_444.py`, tách rõ nguồn `EXPECTED_FILES=393`, `299` PDF Docker, `321` thẻ `#491` và chỉ đạo `0057`). |
| `#1993` | `bea403eda` | `LuuNguyet2027Card.vue`: thêm cờ khử trùng request đang bay `baTangDangTaiCho` + kiểm URL `gender=`/lỗi `500`/retry; `engine/tu_vi/van_han.py:85` dùng `p.resolve().as_uri() + "?mode=ro"`; `test_dot432` phủ đủ `5/5` nhánh `area_line`. |
| `#1994` | `487cc93d2` | `client/webapp/src/lib/api.js`: `getNatalUniverse()` nay truyền tham số `year` (khớp `api/main.py:762`) để `namAmLichHienTai()` (`2026` trước Tết Đinh Mùi) có hiệu lực thật; `DangSonPanel.vue` thêm `watch([activePersonKey, activeBirthDatetime, () => muiCua(activeBirthDatetime.value)], ...)` (`ADR-0040` + chặn rò hồ sơ trùng giờ sinh), khóa race `dataLuot`/`rhythmLuot`, kiểm chặt plain-object, `role="alert"`, nhãn `"Nô Bộc" → "Cộng sự"`, kèm `DangSonPanel.test.js` (`4` ca). |
| `#1996` | `a3e208212` | Đổi `2` nhãn hiển thị còn sót `no_boc` → `'Cộng sự'` tại `TuVi3LayerPanel.vue:676` và `ChanDungPanel.vue:66` (giữ khóa nội bộ `no_boc`), kèm ca kiểm tại `ChanDungPanel.test.js`. |
| `#2001` | `facca0e68` | Khép sạch `P3` sau `#1993/#1994/#1996`: reset `baTangMo = false` khi `!moiSinh`, test race đổi `gender` đang bay, dọn `nhoMui` ở `DangSonPanel.test.js`, ca kiểm `no_boc → Cộng sự` tại `TuVi3LayerPanel.test.js` (`26/26` test xanh). |
| `#2002` | `1fb69b0bd` | `DaiVanPanel.vue`: thay `3` chỗ `HTTP ${resp.status}` sang `loiDeHieu(resp.status)` + `_errMsg(e)`, thêm `tenCung()` (`"Nô Bộc" → "Cộng sự"`), guard `litHoa()` (`Array.isArray`, `typeof h.cung === "string"`), thêm `activePersonKey` vào `watch`, kèm test mới (`8/8` test xanh). |

### 35.2. Bất biến hệ thống sau Mục 35 (`origin/main @ 1fb69b0bd`)
- **Cổng CI & Docker:** **`EXPECTED_FILES=474`** (timeout job `gate` trên `deploy.yml` đã nâng `15 → 25` phút tại `#1997` `5847f3626`); **`299` PDF công cộng Docker** (`35` layer Stage 2).
- **Kho tri thức & hiển thị:** **`86`** chuyên khảo (`01..86`); **`63/63`** Định Lý Gốc (`14` nhãn, `min=3`); **`31/31`** Hình Tượng Hiện Đại (`14` + `13` + `4`); **`goc_khi.json = 71`** (`chua_ro=10, nguoc=31, so_dem=19, di_kem=11`); **`GIU = {}`**.
- **Lưu ý kiểm chứng sống:** tại thời điểm mở Mục 35 (`1fb69b0bd`), `kinhdich.online` đang phục vụ `assets/index-Cn1HfB-4.js`; cổng `/api/tu-vi/luu-nien-12-thang` trả `404` do các PR anh em liên tục gộp làm hủy chồng workflow dựng image — tiếp tục rà lại sau khi lượt deploy hoàn tất.

## 36. Mốc `455` PR, Xác Thực Sống `kinhdich.online` (`12` Tháng 3 Tầng), `AtomVerifyPanel` & Mở Xanh OpenAPI

> **Quy ước kiểm đếm:** `450` (Mục 35) `+ 5` PR chuỗi `yi-tu-vi` đã gộp (`#2005, #2011, #2017, #2029, #2035`) `= 455` PR đã gộp; **`86`** chuyên khảo (`01..86`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`** — kế thừa từ Mục 14–35). Trên `origin/main @ ad5800cfa`, cổng CI đạt **`EXPECTED_FILES=534`** (tăng `474 → 534`, `+60` từ 4 lô sách cổ anh em `#1981` `e8d186f85` `+27`, `#1985` `a04234f2d` `+5`, `#1980` `35a819962` `+27`, `#2036` `ad5800cfa` `+1`, ngoài bộ đếm `+5`) và Docker nhúng tường minh **`299` PDF công cộng** (`_extract_embedded_pdf_copies`, **`35 layer Stage 2`**).

### 36.1. Danh sách `+5` PR mới đã gộp (`#2005..#2035`)

| PR | Commit gộp (`main`) | Nội dung chính |
| ---: | --- | --- |
| `#2005` | `4e51dcff9` | Cập nhật Tổng Mục Lục Mục 35 mốc `450` PR (`#1992..#2002`) & khóa `test_dot450_index_450.py`. |
| `#2011` | `7e680b9d4` | Nâng `timeout-minutes` của cả `ci.yml:15` & `deploy.yml:40` từ **`25 → 40` phút** (cứu `#2029` xanh ở phút `26` khi `gate.sh` vượt `500` tệp). |
| `#2017` | `e6c1da0fc` | Hiển thị trọn **`12` tháng Lưu Nguyệt 3 tầng đời thường** (`van_12_thang[*].ba_tang_thang`) & ghi chú tháng nhuận (`gan_thang_truoc`/`gan_thang_sau` qua `tenCung()`) ngay trong `LuuNguyet2027Card.vue` (**0 gọi thêm API, 0 LLM, thuần `--read-*`**). |
| `#2029` | `a817b1a0b` | `AtomVerifyPanel.vue`: sửa tên dịch giả `"Vũ Tài Lộc" → "Vũ Tài Lục"` (`0` sót toàn kho), chốt `targetSec`/`targetSeq` chống cộng nhầm bộ đếm khi đổi mục, cờ `bulkBusy`, `role="group"` + `:aria-pressed`. |
| `#2035` | `bdefbeefd` | `api/atomization.py`: khóa biên `int64`, `list[StrictInt]` (`max_length=500`), short-circuit `[]`, khử trùng `dict.fromkeys` trên `verify_atom`/`verify_bulk` (chặn `HTTP 500` SQLite); `api/tu_vi_routes.py:181`: gỡ `0-LLM`/`ADR-` khỏi docstring OpenAPI, mở xanh lại `55/55` route `test_dot78_openapi_zero_leaks_full.py`. |

### 36.2. Xác thực sống `https://kinhdich.online` & bất biến sau Mục 36
- **Live `assets/index-D_fccbcR.js` (`#2017`):** `ln27-bt-months=1`, `phuong_an_nhuan=1`.
- **Live API `#1951`/`#1961`:** `GET /api/tu-vi/luu-nien-12-thang?at=1990-05-15T10:00:00&gender=nam&year=2027` → **`200`**, `nam_am_lich=2027`, `can_chi_nam="Đinh Mùi"`, `tet_solar_date="2027-02-06"`, đủ `ba_tang_nam` + `12` tháng `van_12_thang`, `0` `"Nô Bộc"` trong văn xuôi; `tz="A"*256 → 422`, `at=1990-05-15 → 422`.
- **Live API `#1976`/`#1978`:** `POST /api/tu-vi/holistic-verify` → **`verifier_revision=2`**, `tier1_plain_vi.lines=6`.
- **Live chunks trước `#2017`:** `namAmLich-BbsY6NMi.js` (`2027-02-06=1`), `DangSonPanel-BR8Fk4P6.js` (`Cộng sự=1`), `ChanDungPanel-CxVF-o2Z.js` (`Cộng sự=1`, `Nô Bộc=0`).
- **Bất biến trên `origin/main @ ad5800cfa`:** **`EXPECTED_FILES=534`** (`40m` timeout); **`299` PDF công cộng Docker** (`35 layer Stage 2`); **`86`** chuyên khảo (`01..86`); **`63/63`** Định Lý Gốc (`14` nhãn, `min=3`); **`31/31`** Hình Tượng Hiện Đại (`14` + `13` + `4`); **`goc_khi.json = 71`** (`chua_ro=10, nguoc=31, so_dem=19, di_kem=11`); **`GIU = {}`**.

## 37. Mốc `462` PR, Phủ `13/13` Cổ Thư Công Cộng (Đợt Trước W210 · `+73` Thẻ AST), `128` Định Lý Gốc & Đồng Bộ `635/635` Thẻ Thực Nghiệm

> **Quy ước kiểm đếm:** `455` (Mục 36) `+ 7` PR chuỗi `yi-tu-vi` đã gộp (`#2039, #2040, #2041, #2049, #2078, #2080, #2099`) `= 462` PR đã gộp; **`86`** chuyên khảo Markdown (`01..86`); **`47`** ấn phẩm PDF A4 mới (`831` trang, **`17.852.458 B`** — kế thừa từ Mục 14–36). Trên `origin/main @ fb8babd0c`, cổng CI đạt **`EXPECTED_FILES=539`** (tăng `534 → 539`, `+5` từ 5 lô sách cổ anh em `W206 #2042` `853583e81`, `W207 #2051` `76e378c36`, `W208 #2057` `3ac1ba395`, `W209 #2062` `11eb6861c`, `W210 #2082` `50f9948f9`, ngoài bộ đếm `+7`) và Docker nhúng tường minh **`299` PDF công cộng** (`35 layer Stage 2`).

### 37.1. Danh sách `+7` PR mới đã gộp (`#2039..#2099`)

| PR | Commit gộp (`main`) | Nội dung chính |
| ---: | --- | --- |
| `#2039` | `82c37dfa9` | Cập nhật Tổng Mục Lục Mục 36 mốc `455` PR & khóa `test_dot455_index_455.py`. |
| `#2040` | `05d37995e` | Khóa biên `int64` `FPath` cho `GET /api/atomization/atom/{atom_id}` & chuẩn OpenAPI `StrictInt`/`maxItems=500` cho `verify-bulk`. |
| `#2041` | `68ad1ad19` | Khép sạch `P3` trên 3 panel (`LuuNguyet2027Card.vue`, `DaiVanPanel.vue`, `AtomVerifyPanel.vue`): `.trim()`, `statsSeq`/`busyAtoms`, `type="button"`, `:disabled`, thêm kiểm thử biên. |
| `#2049` | `1dd648d0e` | Gói `pack_tu_vi_la_hong_tien_pd.json`: **`+5` chuyên khảo & `+5` thẻ AST** từ *Tử Vi Đẩu Số Toàn Thư* (La Hồng Tiên 1550, `PUBLIC-DOMAIN`). |
| `#2078` | `7fb427d14` | Mở rộng `dinh_ly_goc_trung_dao.json`: **`63 → 128`** mục (`14/14` nhãn môn `>= 8`, giữ nguyên `24` Tử Vi, 5 tầng + Cặp Hình Tượng Kép 2027); thăng **`5/10` `chua_ro`** nguyên văn sang `bac="sach", quyen=3` Toàn Thư Q3 (`goc_khi.json`: `71 → 66`, `chua_ro: 10 → 5`, `269 Q1 + 5 Q3` đều `0` lệch). |
| `#2080` | `5fa280b2c` | Gói `pack_tu_vi_pd_tinh_menh.json` + `pack_tu_vi_pd_dai_thanh_chieu_dom.json`: **`+32` chuyên khảo & `+50` thẻ AST `when_ast: EQ`** phủ **9 cổ thư công cộng** (Tinh Học Đại Thành Q1–30, Trương Quả Tinh Tông, Đạo Tạng Chiếu Đởm, Diễn Cầm, Linh Đài, Tinh Mệnh Tô Nguyên, Gia Luật Thuần). |
| `#2099` | `fb8babd0c` | Gói `pack_tu_vi_pd_thien_van_dao_tang.json`: **`+12` chuyên khảo & `+18` thẻ AST `when_ast: EQ`** phủ nốt `3` cổ thư công cộng đợt trước W210 (Cầm Đường Bích Áo, Sử Ký/Tấn Thư Thiên Văn Chí, Đạo Tạng Thông Chiêm); sửa lỗi chính tả `source_url` `星學大書成 → 星學大成` tại `manifest.json` Q11–30; siết kiểm nội dung dòng URN (`_is_content()`). |

### 37.2. Xác thực sống `https://kinhdich.online` & đồng bộ `635/635` thẻ
- **Live `GET /api/health`:** **`200`**.
- **Live `#2049`:** `GET /api/wiki-12-tang/monographs/tu-vi-lht-tu-tinh-bien-hoa-khong-phi-tinh` → **`200`**.
- **Live `/openapi.json` (`#2035`/`#2040`):** `atom_id` khóa `minimum: 1`, `maximum: 9223372036854775807`; docstring `/api/tu-vi/luu-nien-12-thang` sạch `0-LLM`/`ADR-`.
- **Đồng bộ thực nghiệm `base_rate_empirical.json` (gộp cả `+135` thẻ từ `#2097` `d1d962c9f`):** **`335/335` chuyên khảo, `635/635` thẻ AST (`chua_do: 0`, tái lập tất định 100%)**; riêng `tu_vi`: **`79/79` chuyên khảo** (`103` thẻ trong `6` gói `pack_tu_vi*.json`: `18+12+5+25+25+18`); dải `{'hiem': 38, 'thuong_gap': 172, 'pho_bien_nen': 125, 'chua_do': 0}`.
- **Bất biến trên `origin/main @ fb8babd0c`:** **`EXPECTED_FILES=539`** (`40m` timeout); **`299` PDF công cộng Docker** (`35 layer Stage 2`); **`86`** chuyên khảo (`01..86`); **`128/128`** Định Lý Gốc (`14/14` nhãn, `min=8`); **`31/31`** Hình Tượng Hiện Đại (`14` + `13` + `4`); **`goc_khi.json = 66`** (`chua_ro=5, nguoc=31, so_dem=19, di_kem=11`); **`GIU = {}`**.
- **Lưu ý độ phủ cổ thư PD & triển khai sống:** `13/13` cổ thư PD ở trên tính cho đợt trước W210 (`1` La Hồng Tiên + `9` `#2080` + `3` `#2099`); trên `origin/main @ fb8babd0c` còn `tu-vi-truong-qua-tinh-tong-trinh-do-tinh-an-q584-585-pd` (vừa nạp ở `W210 #2082`) và dị bản `tu-vi-dau-so-toan-thu-viet` (bản Hán-Việt 107 trang của La Hồng Tiên) chưa đóng gói vào `packs/`. Tại thời điểm chốt Mục 37, `/api/tu-vi/dinh-ly-goc` trên `kinhdich.online` còn trả `63` (chờ lượt `deploy.yml` không bị hủy chồng sau `#2078/#2080/#2099`).

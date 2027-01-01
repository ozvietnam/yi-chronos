# Bát Tự Thực Chứng — Tổng Tập 40 Chuyên Khảo (v15.0)

> **Phạm vi bản quyền & phương pháp:** Toàn bộ nội dung trong ấn bản này là **báo cáo nghiên cứu thực chứng tự chủ** của YI-Chronos (tái lập 100% từ mã nguồn kiểm chứng và bộ số liệu thực chứng, dựa trên lịch thiên văn `JPL DE440s`/`sxtwl` và quy tắc cổ điển thuộc phạm vi công cộng; không trích dẫn hay phát hành lại bản dịch tiếng Việt hiện đại có bản quyền).


# Tổng Quan Phương Pháp Luận

> **Mục tiêu:** Áp dụng phương pháp khoa học thực chứng vào toàn bộ hệ thống **Bát Tự (Tứ Trụ)**, **Bát Tự Hà Lạc**, **Tìm Giờ Sinh (bộ đối chiếu giờ sinh)**, và các mô-đun đời sống liên quan để tách rạch ròi giữa **quy luật toán học/thiên văn có thật**, **giả thuyết mở chưa đủ dữ liệu**, và **lỗi mã nguồn / ảo giác tỷ lệ nền (`Barnum` — hiệu ứng thấy câu mô tả chung chung cũng tưởng đúng riêng mình)**.
> **Khung học thuật:** chuẩn học thuật trích dẫn minh bạch (*"kinh nghiệm cổ nhân có xác suất, trích dẫn đầy đủ và tôn trọng tác giả"*) & nguyên tắc đọc đồng dạng cấu trúc (không đoán định mệnh, không phán sinh tử cá nhân).
> **Kỷ luật dữ liệu:** `100%` danh nhân lịch sử trong mọi thí nghiệm kiểm mù đều **đã mất `<= 2015`** (`N = 36`, `N = 100`, `N = 300`); tuyệt đối không đưa ngày sinh hay lá số người thật đang sống vào kho công khai.

---

## 1. Bốn Dao Mổ Khoa Học

1. **Toán tổ hợp & cơ học thiên thể (`JPL DE440s`):** Đo không gian trạng thái thật (bằng lý thuyết thông tin `bit`) và độ méo xác suất dưới quỹ đạo elip `Kepler` (Trái Đất đi chậm mùa hạ, nhanh mùa đông).
2. **Nhiệt động lực học mùa & cấu trúc hàm:** So sánh trọng số *Tàng Can*, điểm *Vượng–Suy 360 độ* và bảng *Điều hầu* với chu kỳ bức xạ Mặt Trời và độ trễ nhiệt mùa.
3. **Phả hệ định lượng kinh điển:** Đối chiếu song song giữa *Tử Bình Chân Thuyên*, *Trích Thiên Tủy Xiển Vi*, *Cùng Thông Bảo Giám*, *tài liệu Tứ Trụ hiện đại* (học giả hiện đại), và *Tám Chữ Hà Lạc* (học giả hiện đại).
4. **Kiểm định bác bỏ mù (`Monte Carlo >= 10.000`–`20.000` lần hoán vị + `hiệu chỉnh đa giả thuyết` + `kiểm chéo từng mẫu`):** Mọi giả thuyết phải thắng phân phối ngẫu nhiên sau phạt đa giả thuyết (`hiệu chỉnh đa giả thuyết` — siết ngưỡng `p` khi thử nhiều phép cùng lúc) và kiểm chéo bỏ từng mẫu (`kiểm chéo từng mẫu` — *Leave-One-Out Cross-Validation*, kiểm ngoài mẫu để chống học vẹt ngưỡng).

---

## 2. Danh mục trọn bộ 40 Chặng (`TN1–TN88`, `160` tạo phẩm + mục lục này)

| Chặng | Thí nghiệm | Báo cáo | Tệp số liệu | Kịch bản tái lập | Kiểm thử |
|:--- |:--- |:--- |:--- |:--- |:--- |
| **Chặng 1** | `TN1–TN3`: Không gian `518.400`, `Kepler`, `Vượng–Suy`, bác bỏ `386` lời bình *TTT* | Chuyên khảo 01 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 2** | `TN4–TN7`: Độ mong manh đầu vào (`UTC+7/8`), `Barnum` thời gian, `SVD`, kiểm mù `N = 40` | Chuyên khảo 02 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 3** | `TN8–TN11`: Pháp y `4` sách, thác `Shannon`, `TF-IDF`, `H5–H7`, kiểm mù `N = 100` | Chuyên khảo 03 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 4** | `TN12–TN13`: Kiểm mù bộ đối chiếu giờ sinh (`N = 500 Oracle` + `N = 36`) & Lõi bất biến `12` canh (`39.000` lá) | Chuyên khảo 04 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 5** | `TN14–TN15`: Giải phẫu `Bát Tự Hà Lạc` (`20.000` lá) & kiểm bác bỏ `N = 100` | Chuyên khảo 05 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 6** | `TN16–TN17`: Lực thống kê `N = 300` cân bằng thế kỷ sinh, `Bệnh–Thuốc`, kiểm toán `12` mô-đun & `19` lá cổ | Chuyên khảo 06 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 7** | `TN18–TN19`: Đo nền chống `Barnum` tương hợp Thần Số (`9^8 = 43.046.721`), Bát Tự `nam–nữ` vs `cùng giới` (`20.000` cặp × 2 hạt giống ngẫu nhiên) & 10 ngày Tết 2027 | Chuyên khảo 07 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 8** | `TN20–TN21`: Độ nhạy giờ Dạ Tý `23:00–23:59` (`~60%` lật nhãn tương hợp, `~65%` đổi Dụng thần) & trọn `30` ngày tháng Giêng Đinh Mùi 2027 | Chuyên khảo 08 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 9** | `TN22–TN23`: Bất đồng hai phái Kỳ Môn (`chabu` vs `zhirun`, `39,5%` lệch cục / `33,1%–33,5%` lật hướng) & ma trận `60` tuổi × `10` ngày đầu Tết 2027 | Chuyên khảo 09 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 10** | `TN24–TN26`: Thần Số `2027` (`11/2`, `36.524` ngày), Lập Xuân vs Tết `2020–2030` & `10` Nhật Chủ × `30` ngày Giêng | Chuyên khảo 10 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 11** | `TN27–TN29`: Bát Trạch Cung Phi (`1900–2050`), Phi Tinh `2027` (`Cửu Tử` nhập Trung Cung) & tỷ lệ nền `8` hướng chu kỳ `36` năm | Chuyên khảo 11 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 12** | `TN30–TN31`: Đối sánh `3` công thức Đường Đời (`mod 9` bất biến) & phân bố nền Thần Số `1900–2050` (`55.152` ngày) | Chuyên khảo 12 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 13** | `TN32–TN33`: Toàn cảnh `354` ngày năm âm lịch Đinh Mùi `2027` (`107` Hoàng Đạo sạch) & đối xứng `3.600` cặp xông đất | Chuyên khảo 13 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 14** | `TN34–TN35`: Giờ Mặt Trời thật (`525.600` phút `2027`, `6` mốc VN) & lịch sử đổi giờ `1943–1975` (`12.053` ngày) | Chuyên khảo 14 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 15** | `TN36–TN37`: `51` kỳ Lập Xuân `2000–2050` qua `6` mốc VN & độ dài `4` mùa Kepler (`50` chu kỳ) | Chuyên khảo 15 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 16** | `TN38–TN39`: Tỷ lệ nền Trạch Nhật Hiệp Kỷ `151` năm (`55.152` ngày) & `3` kiểm định độc lập `χ²` | Chuyên khảo 16 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 17** | `TN40–TN41`: Tỷ lệ nền `3` mục đích Tết (`10` năm, `3.653` ngày) & bất đối xứng `8` hướng *Hỷ–Tài–Hạc* | Chuyên khảo 17 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 18** | `TN42–TN43`: Độ dài `12` Tiết Kepler (`2000–2049`, `600` khoảng), tuổi khởi vận `2027` (`8.760` lượt) & kiểm định McNemar `55` lá sách | Chuyên khảo 18 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 19** | `TN44–TN45`: Hình học `360°` La bàn `24` Sơn (`36.000` điểm), độ lệch từ VN & nhiễu Gauss la bàn (`20.000` mẫu/mức) | Chuyên khảo 19 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 20** | `TN46–TN47`: Vật lý kiến trúc `360°` tại `3` vĩ độ VN & đối chiếu trực diện *Đông Tứ* vs *Tây Tứ Mệnh* | Chuyên khảo 20 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 21** | `TN48–TN49`: Đại số *Vòng Trường Sinh `12` cung*, tương quan *Tàng Can `30°`* & đảo pha *Hỏa–Thổ* vs *Thủy–Thổ* | Chuyên khảo 21 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 22** | `TN50–TN51`: Phân bố chính xác *Thập Thần* & *Khuyết Ngũ Hành* trên toàn bộ `518.400` bộ hợp lệ | Chuyên khảo 22 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 23** | `TN52–TN53`: *Khuyết Ngũ Hành* (`8` chữ gốc vs *Tàng Can `30°`*) & *Tuần Không Vong* trên `518.400` bộ | Chuyên khảo 23 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 24** | `TN54–TN55`: Tỷ lệ nền chính xác *Lục Xung/Hợp/Hại*, *Tam Hợp/Hội*, *Tự Hình*, *Ngũ Hợp* & *Thuần Dương/Âm* (`518.400` bộ) | Chuyên khảo 24 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 25** | `TN56–TN58`: Kiểm định `MC = 20.000` (`hiệu chỉnh đa giả thuyết m = 16`) *Không Vong*, *Tam Hợp/Hội*, *Lục Xung* & *Vòng Trường Sinh* trên `386` lời bình *TTT* | Chuyên khảo 25 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 26** | `TN59–TN60`: Giải phẫu cơ chế *Lục Xung Đại Vận* (`CMH`, `6` cặp, *Phù ức*) & đối chiếu ngoài mẫu `5-fold` cụm lá (`353`/`283` dòng) | Chuyên khảo 26 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 27** | `TN61–TN62`: Kiểm định *Thiên Khắc Địa Xung*, *Phục Ngâm*, *Tam Hình* (`MC = 20.000`) & tỷ lệ nền *«phạm Thái Tuế»* Đinh Mùi `2027` (`518.400` bộ) | Chuyên khảo 27 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 28** | `TN63–TN64`: Kiểm định `8` sao *Thần Sát* nổi tiếng (`MC = 20.000`) & tỷ lệ nền *Thông Căn* (`Lộc / Trường Sinh / Kho Mộ`, `518.400` bộ) | Chuyên khảo 28 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 29** | `TN65–TN66`: Kiểm toán `249` luật *Sổ Đời Sống* trên `N = 10.000` ngày toàn lịch (`1930–2020`), `29` nhóm trùng & lỗi bỏ ngày `29–31` | Chuyên khảo 29 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 30** | `TN67–TN68`: Khép kín `36/36` sao *Thần Sát* phi giới tính (`hiệu chỉnh đa giả thuyết m = 36`) & kiểm định *Nạp Âm* trên `518.400` bộ / `386` lời bình | Chuyên khảo 30 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 31** | `TN69–TN70`: Kiểm định cụm lá (`MC` cấp lá, `bootstrap B = 10.000`, `CMH`, dấu nội lá, `5-fold GroupKFold`) cho *Nạp Âm Năm – Đại Vận* vs *Lục Xung* | Chuyên khảo 31 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 32** | `TN71–TN72`: Thiên lệch độ dài ghi chép (`cỡ mẫu đầy đủ = 0..3`, từ mất mát), `CMH` phân tầng, bỏ-từng-hành *Nạp Âm* & thứ tự lời bình trên `386` dòng | Chuyên khảo 32 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 33** | `TN73–TN74`: Đấu trường `4` quy tắc cổ điển sạch cụm (`219 / 202` câu đầu, `7` lát cắt) & xác thực thứ tự tiểu sử (`chỉ số mục = 0, 1, 2+`) | Chuyên khảo 33 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 34** | `TN75–TN76`: Giải mã trọn vẹn nghịch lý *Điều hầu* (`4` mùa, `5` hành, `3` dải độ vượng, `CMH` kép) & định lý va chạm *Nguyệt lệnh* (`120` ô + `40` lá học giả hiện đại) | Chuyên khảo 34 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 35** | `TN77–TN78`: Đối sánh bản gốc *Cùng Thông Bảo Giám* (`101` ô), định lý va chạm `4` trụ trên `518.400` bộ & đấu trường `5-fold GroupKFold` | Chuyên khảo 35 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 36** | `TN79–TN80`: Kiểm toán `3` mô-đun sống trên `518.400` bộ (`nhóm quy tắc Tòng Cách`, `đảo nghịch vượng–suy`, `nữ mệnh`), lỗi `"Tỉ Kiên"` & đối chiếu trọn `61` lá *học giả hiện đại* | Chuyên khảo 36 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 37** | `TN81–TN82`: Kiểm toán `nhóm quy tắc Phù Ức` (`8` lộ trình) & `dấu vết Nguyên Lưu` trên `518.400` bộ, *Trích Thiên Tủy* (`386/219`) và `61` lá *học giả hiện đại* | Chuyên khảo 37 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 38** | `TN83–TN84`: Kiểm định *Cái đầu / Tiết cước* (`60` Hoa Giáp, `269` dòng), `tqgq` / `qsht` (`518.400` bộ) & `sức Dụng thần` | Chuyên khảo 38 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 39** | `TN85–TN86`: Kiểm toán *Cách cục* (`Jaccard = 0,0483` vs *Tòng Cách*), *Thai nguyên* & *Cung mệnh* trên `518.400` bộ | Chuyên khảo 39 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |
| **Chặng 40** | `TN87–TN88`: Kiểm toán *Bệnh–Thuốc* (`518.400` bộ, `386/219` *TTT*) & giải tích `3` tầng tĩnh *Hợp Hôn* (`3.600 / 100 / 144`) | Chuyên khảo 40 | bộ số liệu thực chứng | kịch bản đo thực chứng | bộ kiểm thử tự động |

---

## 3. Bảng tổng kết 3 cột toàn chuỗi `TN1–TN88` (chuẩn học thuật trích dẫn minh bạch)

| 🟢 1. Đã chứng minh chắc chắn | 🟡 2. Giả thuyết mở (cần mẫu lớn hơn) | 🔴 3. Bị bác bỏ / Lỗi mã / Ảo giác tỷ lệ nền (`Barnum`) |
|:--- |:--- |:--- |
| Không gian Bát Tự thật có đúng **`518.400` bộ 8 chữ** (trần lý thuyết `18.9837 bits`; thực tế `1900–2049`: `450.835` bộ, `18.6912 bits`), lệch mùa rõ rệt theo quỹ đạo `Kepler` | Tín hiệu bộ đối chiếu giờ sinh chế độ `luc` (nhớ buổi sinh): `18/36 = 50.00%` vs ngẫu nhiên `32.64%` (`MC p = 0.02185`, trượt `hiệu chỉnh đa giả thuyết = 0.00333`) — cần `N >= 150` hồ sơ hộ tịch | Quy tắc cân bằng tuyến tính trên *Trích Thiên Tủy* chỉ đạt **`201/386 = 52.07%`** (`p hiệu chỉnh = 1.0`, ngang tung đồng xu) |
| Phả hệ *Điều hầu* học giả hiện đại khớp **`96/101` ô** *Cùng Thông Bảo Giám* | Tách trọng số Trực giữa `xuất hành` và `khai trương` trong `hàm đánh giá ngày Tết` (Chặng 9 đo thấy hiện giống hệt nhau `110/110/165/215`) | Kiểm mù lịch sử **`N = 300`** cân bằng thế kỷ sinh (`Mann-Whitney p = 0.9363`, đủ lực `80%` tới **`MDE độ phân biệt ROC = 0.6346`**): **`0/7` mô hình qua `hiệu chỉnh đa giả thuyết`** (`M6 = 0.5377`, `M7 = 0.5084`, `H7` đảo dấu `r = -0.0478`) |
| Công thức đóng **`60/60` Nạp Âm** song ánh với `5` Cục Tử Vi; *Thai Nguyên* & *Cung Mệnh* mang **`0.0 bit`** thông tin mới khi đã biết 4 trụ | — | Mặc định **`12:00 Ngọ`** khi thiếu giờ sinh gây sai **`50.06%`** Dụng thần, **`35.85%`** Bệnh–Thuốc, **`89.80%`** Hà Lạc Tiên Thiên, **`90.67%`** Hậu Thiên |
| **Lõi Bất Biến 12 Canh Giờ** (`00:30–22:00`): `Nạp Âm ngày 99.83%`, `Nạp Âm năm 99.73%`, `trụ ngày 99.70%`, `trụ năm 99.50%`, `Điều hầu 98.83%`, `trụ tháng 96.70%`, `3/39` sao Thần sát, `32/249` câu *Sổ Đời Sống* | — | **Ghép Bát Tự/Hà Lạc vào bộ đối chiếu giờ sinh** làm tụt `MRR` (`0.3103 → 0.2615 / 0.2804`) và tăng sai số `Log-Loss` |
| **Định lý bất khả thi chẵn-lẻ Hà Lạc:** quái Địa không bao giờ ra `{5, 7, 9}` → **`4/64` quẻ mất vĩnh viễn** (`Cách`, `Khuê`, `Ly`, `Đoài`), `24/384` trạng thái trống, **`max/min = 14.62×`**, `Gini = 0.3582` | — | **`5` lỗi bộ xét hợp cách Hà Lạc:** `TC7 = 0%` (*Thiếu nạp âm*), `TC9 = 0%` (*chưa cài đặt*), `TC3 = 12/384`, `TC10` sai chú thích, `hào đương vị 17/21` → `Khanh Tướng = 0.00%`, `Không hợp cách = 66.37%` |
| **Bộ đối chiếu giờ sinh thuần Tử Vi** tối ưu hơn ghép đa trường phái (`MRR = 0.3103`) | — | **bộ nhận diện bệnh–thuốc:** `3/5` bệnh gán cứng `không có thuốc` (`Nguyên Lưu tắc mạch 38.67%`) → `"quý" = 0.00%` (`SVH`/`TTT`), `0.08%` (nền) |
| **Sổ đính chính `19` lá sách cổ** (`11` *SVH* + `8` *TTT*), trong đó **`16/19`** có ứng viên sửa đúng `1` chữ (`Hamming = 1`) | — | **bộ gieo duyên hợp tuổi:** lệch biên Lập Xuân (**`9.48%`** dân số sai Năm Can-Chi, `4.76%` sai Nạp Âm, `4.24%` sai Cung Phi); bất đối xứng Tây `55.83%` / Đông `44.17%`; `năm kết hôn` dương **`100.00%`**; `hôn nhân theo chi ngày nam = 100.0%` |
| **Phân bố nền chính xác chống `Barnum` (Chặng 7):** Thần Số **`9^8 = 43.046.721`** tổ hợp (`71,20/100`, `41,66% / 46,86% / 11,49%`); Bát Tự **`20.000` cặp × 2 hạt giống ngẫu nhiên** tách rõ `nam–nữ` (`26,2%` rất thuận, TB `1,93`) vs `cùng giới` (`21,1%` rất thuận, TB `1,53`) | — | **Độ nhạy giờ Dạ Tý `23:00–23:59` (Chặng 8):** đổi quy ước `23h` lật **`59,92%–60,78%`** nhãn tương hợp & **`64,70%–65,20%`** Dụng thần |
| **Tết Đinh Mùi 2027 (Chặng 9):** Mùng 1–7 hai phái Kỳ Môn đồng thuận **`100%` (`0/84`)**, **`60/60`** tuổi có ngày Hoàng Đạo sạch cờ & không xung | — | **Hai phái Kỳ Môn (Chặng 9):** lệch cục **`39,5%`** (`395/1.000`) & lật hướng số 1 **`33,1%–33,5%`** (`Đi xa`/`Khởi nghiệp`) |
| **Ma trận 2027 (Chặng 10):** `5/11` năm (`2020–2030`) Lập Xuân trước Tết (2027: `04/02 08:46` VN, sớm `+2` ngày); `30` ngày Giêng đối xứng `3` ngày/Thập Thần, độc lập với Hoàng Đạo (`χ² = 1,875`, `p = 0,7587`) | Chú thích Số Chủ `11/2`, `22/4`, `33/6` tùy chọn trên ô Năm Cá Nhân `2027` (`38/366 = 10,38%` bị ẩn về số đơn) | Tin rằng «sinh năm 2027 trước Mùng 1 Tết đều là Bính Ngọ trong Bát Tự» (sai ở `04–05/02/2027` sau `08:46` sáng VN) |
| **Bát Trạch × Phi Tinh 2027 (Chặng 11):** `8` ma phương `3×3`, nhóm `Z₂³` (`0` lỗi / `64` cặp); quy ước Trung Cung `5` khóa cứng **`5/9 = 55,56%`** Tây Tứ (`1900–2050`: nam `55,63%`, nữ `56,29%`); năm `2027` (`Cửu Tử`) Đông Tứ còn `12/16` hướng *Cát* sạch vs Tây Tứ `4/16`, `3` lần *Nhị Ngũ giao gia* | Gắn tỷ lệ nền **`47,22%`** (`3–5/8` hướng luôn có cờ trong chu kỳ `36` năm) cạnh bảng Phi Tinh trên web | Tưởng rằng «Tây/Đông Tứ chia `50/50`» hoặc «có năm sạch cả `8/8` hướng» (chu kỳ `lcm(9,12)=36` năm luôn có `3–5/8` hướng gắn cờ, trung bình **`3,7778/8 = 47,22%`**) |
| **Thần Số `1900–2050` (Chặng 12, `55.152` ngày):** `0/55.152` lệch số đơn `1..9` (`mod 9` bất biến); `20,90%` lệch ít nhất `1` cách tắt đều do Số Chủ `11/22/33`; `33` *Decoz A* chiếm `0,61%` (`339` ngày); `C3 = 1` tới `25,95%` vs `C3 = 8` chỉ `0,62%` | Hiển thị nền **`25,20%`** cạnh nhãn *Bài học kèm* (`13/14/16/19`) và nền `C3` trên báo cáo web | Tưởng «*Bài học kèm* là hiếm» (`25,20%` dân số!) hoặc «cộng ngang 8 chữ số cho đúng số `33`» (`1.708` vs `110` ngày, lệch `15,5×`) |
| **Toàn cảnh Đinh Mùi `2027` (Chặng 13):** `354` ngày (`6` đủ / `6` thiếu, `0` nhuận, kết `29` Chạp `2028-01-25`), `107/354 = 30,23%` Hoàng Đạo sạch cờ (`7–11`/tháng); mọi `12/12` con giáp có điểm xông đất TB bằng nhau **`0,967`**, tuổi *Mùi* sạch xung `91,67%` | Bổ sung lịch `12` ngày sạch nổi bật theo tháng âm lịch `2027` lên trang Trạch Nhật | Nghĩ «khó chọn ngày lành» (`30,23%` Hoàng Đạo sạch!) hoặc «có tuổi ít khách xông đất hợp» (`10,33%–19,00%` *Ưu tiên cao* ở mọi chi) |
| **Giờ Mặt Trời thật & đổi giờ `1943–1975` (Chặng 14):** `EoT −14,60..+16,45` phút làm `6,03%` số phút ở `105°E` và `14,34%` ở Phú Yên đổi Chi giờ; miền Nam `1943–1975` có `79,90%` ngày chạy sớm (quên lùi lệch `40,66%` khung giờ), `49,07%` ngày hai miền khác giờ, `5,28%` ngày sổ múi giờ quốc tế khác bảng sách cổ miền Nam | Hiện cảnh báo động trên giao diện Bát Tự cho hồ sơ `1943–1975` và nơi sinh sát ranh giờ lẻ | Coi giờ đồng hồ `UTC+7` chính xác đều toàn quốc hoặc giữ nguyên giờ trên giấy giai đoạn `1943–1975` |
| **`51` kỳ Lập Xuân `2000–2050` & `4` mùa Kepler (Chặng 15):** trước Tết `25/51` (`49,02%`), trùng Tết `1/51`, sau Tết `25/51` (`49,02%`); Đà Nẵng `0/51` lật Chi giờ vs Điện Biên `10/51` (`19,61%`); dưới phương trình chuẩn Meeus Eq. 28.3 chỉ `1/306` ca lật khi làm tròn phút (`0/306` liên tục); Hạ `94,0025` vs Đông `88,6605` ngày (`+5,3420` ngày / `+6,03%`) | Tiếp tục giữ phương trình thời gian liên tục cho các ca sát ranh `±1` phút | Nghĩ «Tết luôn trước Lập Xuân» hoặc «`4` mùa chia đều `25%` mỗi mùa» |
| **Trạch Nhật Hiệp Kỷ `151` năm (Chặng 16, `55.152` ngày):** Hoàng Đạo `50,01%`, có cờ kỵ `38,06%`, sạch cờ `30,98%`, *Thuận lợi* `12,60%`, điểm TB `−0,1744`; Đinh Mùi `2027` bình thường (`∣z∣ <= 0,31`); Hoàng Đạo độc lập với cờ kỵ (`χ² = 0,004`), `28 Tú` (`χ² = 0,000`), `12 Trực` (`χ² = 0,21`) | Không cần ghép giả các vòng lịch rời rạc; luôn hiển thị tách lớp kèm tỷ lệ nền | Tưởng «ngày Hoàng Đạo tự tránh Tam Nương / chắc gặp sao Cát» hoặc «`2027` đặc biệt ít ngày lành» |
| **`3` mục đích Tết & *Hỷ–Tài–Hạc* (Chặng 17):** *Rất thuận* `19,60%–23,84%` (`10` năm), trùng bậc cả `3` là `81,25%` (*Khai trương* vs *Mở hàng* `89,71%`); *Hỷ Thần* chỉ `5/8` hướng (`0%` Bắc/Tây/Đông), *Tài Thần* `7/8` hướng (`0%` Đông Bắc); *Hạc Thần* đụng độ `23,33%–23,45%` (`83/83` có cảnh báo) | Hiện ghi chú nền `5/8` / `7/8` / `23,45%` ngay trên màn hình phương vị Tết | Tưởng «*Hỷ Thần* và *Tài Thần* chia đều `12,5%` cho `8` hướng» hoặc «*Mở hàng* và *Khai trương* chọn ngày khác hẳn nhau» |
| **`12` Tiết Kepler & tuổi khởi vận `55` lá (Chặng 18):** tháng Ngọ `31,4250` d vs Tý `29,4696` d (`+1,9554` d / `+7,80` tháng khởi vận); `2027` (`8.760` lượt) có `31,28%` lệch `1` tuổi, `0,94%` (`82`) ca lối cả hai đầu chạm `11` tuổi; McNemar `55` lá **`p = 0,019211` (`4` vs `15`)** | Cân nhắc kẹp trần `min(10,...)` đồng bộ hoặc ghi chú rõ mốc `11` tuổi ở lối đếm cả hai đầu | Nghĩ «mọi tháng cùng trần `10` tuổi» hoặc coi tuổi khởi vận chính xác tuyệt đối tới từng ngày |
| **La bàn `24` Sơn `360°` & từ thiên (Chặng 19):** `40,00%` (`144°`) thuộc vùng cờ (*Kiêm hướng* `33,33%`, *Đại Không Vong* `6,67%`); đối xứng `180° 100%`; Hà Nội `−1,5°` nhảy `10,00%` Sơn; Gauss `σ = 3°` nhảy `31,37%` vùng cờ vs `5,75%` chính hướng | Đã gắn gợi ý độ lệch từ Việt Nam & tỷ lệ nền `40,00%` lên giao diện Dương Trạch | Coi nhà dính *Kiêm hướng* là hiếm hoặc tin tuyệt đối `1` lần đo la bàn điện thoại sát ranh `15°` |
| **Vật lý kiến trúc `360°` & *Đông/Tây Tứ* (Chặng 20):** cả `3/3` thành phố VN đón nắng Hạ chí từ **phía Bắc** (`77,38°–87,59°`); trong mô hình tham chiếu, *Đông Tứ* vượt *Tây Tứ* **`+40,36..+41,84` điểm** (*Tây Tứ* **`0,00%`** *Thuận khí hậu*) | Hiệu chỉnh thêm trọng số nhiệt ẩm khí tượng Việt Nam nhiều năm | Áp cứng hướng *Tây/Tây Nam* theo mệnh mà bỏ lam chắn nắng, kính cản nhiệt và thông gió chéo |
| ***Vòng Trường Sinh `12` cung* (Chặng 21):** Dương Can khớp *Tàng Can `30°`* (`R² = 46,65%`) nhưng Âm Can nghịch hành tụt `10,6×` xuống **`4,42%`** (*Ất `0,00%`*, *Đinh `0,44%`*, *Quý `1,20%`*); *Hỏa–Thổ* vs *Thủy–Thổ* đảo dấu **`12/12` (`100%`)** trụ *Mậu/Kỷ* tự tọa | Kiểm ngoài mẫu xem bỏ nghịch hành Âm Can có cải thiện dự đoán trên `386` lời bình vận hay không | Dùng thẳng điểm *Trường Sinh* nghịch hành thay *Tàng Can* ở *Ất, Đinh, Quý* hoặc coi nhãn *Mậu/Kỷ* bất biến giữa hai dòng sách |
| ***Thập Thần* & *Khuyết Ngũ Hành* `518.400` bộ (Chặng 22):** *Thập Thần* chia đều toàn cục **`10,00%`** (`χ² = 0,00`) nhưng theo từng *Nhật can*, `2` thần ở *Thời can* gấp **`2,00×`** (`16,67%`); **`69,43%`** (`359.932`) thiếu `>= 1` hành trên `8` chữ gốc (`30,57%` đủ `5`); *Thổ* chỉ thiếu **`7,72%`** (`2,58×` hiếm hơn `4` hành kia, **`χ² = 115.200,00`**), tối đa `Kim/Mộc = 6`, thuần `1` hành chỉ `21` lá | Đã gắn tỷ lệ nền *Khuyết Ngũ Hành* lên giao diện Bát Tự | Nói *"khuyết hành bề mặt là dấu hiệu hiếm"* hoặc mặc định `5` hành cùng xác suất thiếu `16,78%` |
| ***Tàng Can `30°`* & *Tuần Không Vong* `518.400` bộ (Chặng 23):** cộng *Tàng Can* kéo tỷ lệ thiếu `>= 1` hành từ **`69,43% → 18,71%`** (`81,29%` đủ `5`, `0` lá thuần `1` hành), cứu **`73,05%`** (`262.915/359.932`) ca bề mặt (*Thổ* xuống **`0,44%`**, cứu `94,24%`); **`42,13%`** (`218.400`) có `>= 1` trụ *Không Vong* (`16,67%`/trụ) | Kiểm định *Không Vong* trụ Tháng/Giờ trên `386` lời bình vận cổ điển xem có vượt nền `16,67%` hay không | Phán *"khuyết hành hoàn toàn"* chỉ từ `8` chữ bề mặt hoặc coi *"gặp Không Vong"* là hiếm |
| ***Xung–Hợp–Hại, Tam Hợp & Ngũ Hợp* `518.400` bộ (Chặng 24):** *Lục Xung = Lục Hợp = Lục Hại* = **`40,34%`** (`209.100`, liền kề `22,97%`); **`64,35%`** có `>= 1` *Xung/Hại*, sạch cả hai **`35,65%`**; *Tam Hợp = Tam Hội* = **`4,86%`** (`25.200`); *Tự Hình* `14,70%`; *Ngũ Hợp* **`46,29%`** (`239.976`, `−0,01` điểm `%` so với `46,30%`); *Thuần Dương/Âm* **`12,50%`** (`64.800`) | Kiểm định *Tam Hợp / Tam Hội đủ `3`* trên `386` lời bình vận xem có vượt nền `4,86%` hay không | Dọa người xem trước *Lục Xung / Lục Hại / Ngũ Hợp*, hoặc xem *Thuần Dương/Âm* (`12,50%`) và *Tự Hình* (`14,70%`) là cực hiếm |
| **Kiểm định `386` lời bình *Trích Thiên Tủy* (Chặng 25):** ***Đại Vận Lục Xung* bản mệnh** là tín hiệu duy nhất qua `hiệu chỉnh đa giả thuyết m = 16` (**`−18,48` điểm `%`**, `p hiệu chỉnh = 0,025599`; vận đơn chi **`−29,14` điểm `%`**, `p = 0,000006`; bỏ chữ `"冲"` vẫn `−27,43`; nội lá `31` vs `9`, `p = 0,000680`). Lệch chọn mẫu trên `219` lá cổ: *Thuần Dương/Âm* `20,09%`, *Tự Hình* `22,37%`, *Tam Hội đủ `3`* `9,59%` | Kiểm chứng độc lập quy luật *Lục Xung* ngoài cổ thư Nhậm Thiết Tiều (không đồng nhất nhân quả đời thực) | Đổi Âm Can *Vòng Trường Sinh* sang đi thuận (`59,00%` vs `54,17%`, `McNemar p = 0,671811`) hoặc tin *Không Vong / Tam Hợp* dự báo xấu (`p hiệu chỉnh = 1,00`) |
| **Cơ chế *Lục Xung* & `5-fold` cụm lá (Chặng 26):** `CMH` đơn chi **`χ² = 23,1169, OR = 0,2380, p = 0,000002`** (vùng `>= 80%`: **`0/12 = 0,00%`**); cả `6/6` cặp `< 37%`; luật *chỉ tránh Xung* đạt **`61,48%`** vs *Phù ức* `49,82%` (**`McNemar p = 0,006053`**); `5-fold` cụm lá `độ phân biệt ROC = 0,5881` vs `0,4931` | Kiểm tra lại giả thuyết xung trúng *Dụng thần gốc* khi có mẫu lớn hơn (hiện `20` ca đơn chi, `p = 0,324561`) | Tin *"Tứ Khố xung mở kho phát tài"* (`36,00%` < `56,41%` nền), *"xung Kỵ thần tốt"* theo *Phù ức* (`26,98% vs 28,00%`), hoặc dùng `độ phân biệt ROC` *kiểm chéo từng mẫu* đơn biến (`0,3452`) |
| ***TKĐX / Phục Ngâm* & nền *Đinh Mùi 2027* (Chặng 27):** đồng nhất cực tính `TKĐX` trên `60` Hoa Giáp; **`0/5`** phép thử `TN61` qua `hiệu chỉnh đa giả thuyết`. Năm **Đinh Mùi `2027`** (`518.400` bộ): trụ Năm **`33,33%`**; cả `4` trụ *Phục Ngâm* **`6,29%`**, *TKĐX* **`12,63%`**, *Trực/Xung/Hại* **`29,39%`**, *Xung/Hại* **`51,77%`**, gộp `4` chi **`80,25%`** (bất biến `60` Hoa Giáp: `68,36% / 80,25% / 88,42%`) | Gắn nền *Thái Tuế `2027`* (`33,33% / 80,25% / 12,63% / 6,29%`) lên giao diện xem năm `2027` | Dọa khách về *Phục Ngâm* (`50%–60%` thuận), *Lục Hại* (`p hiệu chỉnh = 1,00`), hay *«phạm Thái Tuế `2027` hiếm gặp»* (`1/3` theo tuổi, `4/5` theo `4` trụ) |
| **`8` sao *Thần Sát* & *Thông Căn* (Chặng 28):** `68,36%` có `>= 1` gốc, **`31,64%` (`164.025`) *vô căn***; *Mộc/Kim* gặp *Lộc* **`35,81%`** vs *Hỏa/Thổ/Thủy* **`22,97%`** (`1,56×`); `7/8` sao *Thần Sát* `p hiệu chỉnh = 1,00`, tổng sao lành/dữ vô hiệu (`p = 0,6257 / 0,3252`); xung trúng gốc vs chi thường giống hệt nhau (**`27,27%`**) | Kiểm *xung trúng Lộc* khi mẫu lớn hơn (`n = 12`, `p = 0,4996`) | Hoảng sợ trước lá số *"vô căn"* (`~1/3` dân số), đếm sao lành chấm điểm lá số, hoặc mặc định `10` Nhật can cùng xác suất *Lộc* |
| **Kiểm toán `249` luật *Sổ Đời Sống* (Chặng 29):** bộ đo cũ bỏ `2.662/33.238 = 8,01%` ngày (`29–31`, nhưng `0/249` đạt `hiệu chỉnh đa giả thuyết`); **`19`** luật đơn `>= 30%`, **`29` nhóm điều kiện trùng khớp `100%`** (`36` lượt lặp, lớn nhất `6` câu); **`2`** luật vượt `∣z∣ >= 3,0` (*Viêm Thượng* nhảy `0,10% → 0,31%`, đã vá bộ sinh lên `15.000` lá/giới toàn lịch) | Gom nhãn *"cùng gốc cấu trúc"* cho `29` nhóm trùng trên giao diện *Sổ Đời Sống* | Xem `0,1%` trên mẫu `3.000` là chính xác (biên `95%` rộng `8,63×–9,67×`) hoặc đếm `6` câu trùng là `6` bằng chứng độc lập |
| **Trọn bộ `36/36` *Thần Sát* & *Nạp Âm* (Chặng 30):** **`0/36`** sao phi giới tính đạt `hiệu chỉnh đa giả thuyết` (`m = 36`, `2/35` thô vs `1,75` kỳ vọng; *Kiếp Sát* về **`p hiệu chỉnh = 0,2016`**). *Nạp Âm* chia đều `20% / 40% / 40%`, **trực giao `100%` với *Lục Xung***; bản mệnh *Năm – Ngày* vô hiệu (`−0,53` điểm `%`, `p hiệu chỉnh = 1,00`) | *Nạp Âm Năm – Đại Vận* đơn chi (`199` dòng: `37,50% vs 55,12%`, `m = 2: p hiệu chỉnh = 0,0354`, `m = 5: p hiệu chỉnh = 0,0885`; không xung `−24,74` điểm `%`, `p = 0,005735`, hoán vị cấp dòng) cần kiểm chéo ngoài *TTT* | Dựa vào bất kỳ sao *Thần Sát* nào (kể cả *Kiếp Sát*) để chấm vận, hoặc dọa *"hai mệnh Nạp Âm Năm – Ngày khắc nhau"* (`40%` tự nhiên!) |
| **Kiểm định cụm lá *Nạp Âm Năm – Đại Vận* (Chặng 31):** dấu nội lá sụp hoàn toàn về **`17` vs `17` (`0,00` điểm `%`, `p = 1,0000`)** trên `42` lá hỗn hợp; *Lục Xung* × *Nạp Âm* dạng cổng HOẶC (`(0,0) 62,92%` vs ba ô có cờ `35,29%–38,18%`) | Giữ ở **giả thuyết mở**: `MC` cấp lá `269`/`199` chưa vượt `hiệu chỉnh đa giả thuyết` (`p hiệu chỉnh = 0,090895 / 0,084146`), dù `bootstrap` loại trừ `0` và `CMH p = 0,010541` | Nâng *Nạp Âm Năm – Đại Vận* thành luật sản phẩm chỉ từ `p` cấp dòng hoặc cho rằng hai cờ cộng dồn gấp đôi |
| **Thiên lệch độ dài & thứ tự lời bình (Chặng 32):** `cỡ mẫu đầy đủ >= 2` đạt `74,29%` tốt (`2/70 = 2,86%` mất mát) vs `cỡ mẫu đầy đủ <= 1 46,84%` (`p = 0,000034`); câu đầu `59,82%` vs câu sau `41,32%` (`p = 0,000330`); `CMH` theo `cỡ mẫu đầy đủ` giữ ý nghĩa (`Lục Xung p = 0,000052`, *Nạp Âm* `p = 0,008688`), `5/5` bỏ hành âm | Mọi phân tích sau bắt buộc phân tầng `cỡ mẫu đầy đủ` và kiểm riêng `219` câu đầu mỗi lá (nơi *Nạp Âm* `109` dòng trượt `p = 0,303825`) | Gộp chung `cỡ mẫu đầy đủ = 0..3` rồi suy diễn nhân quả (ở `cỡ mẫu đầy đủ >= 2` *Lục Xung* phẳng về `0,00` điểm `%`) |
| **Đấu trường `4` quy tắc sạch cụm & thứ tự tiểu sử (Chặng 33):** từ mất mát tăng **`15,98% → 32,74% → 42,59%`** (`+19,95` điểm `%`, `p = 0,000009`); *Điều hầu* tra thô dưới `50%` ở cả `7/7` lát cắt (`42,49%` / `41,10%` / `40,59%`); *Không Lục Xung* dẫn đầu `353 dòng theo chi` (`59,21%`), `202 dòng đầu` (`62,38%`), `cỡ mẫu đầy đủ = 0` (`73,81%`) | Ngưỡng *Tòng `>= 80%`* vẫn là **giả thuyết mở** (`76` dòng `+19,00`, `p = 0,152714`; `36` câu đầu `+16,67`, `p = 0,481498`); kiểm *Điều hầu* đúng câu gốc *Cùng Thông Bảo Giám* ngoài *TTT* | Dùng bảng *Điều hầu* tra thô để chấm vận hoặc suy diễn ngược *"cứ trái Điều hầu là tốt"* |
| **Giải mã nghịch lý *Điều hầu* & xung *Nguyệt lệnh* (Chặng 34):** `2` cơ chế tạo cú sụt `−14,94` điểm `%`: cực vượng `>= 80%` (**`11,43% vs 70,73%`**, **`−59,30` điểm `%`**, `MC p = 0,000050`, `83,33%` đánh ngược phe mình) & `120` ô `bảng Điều hầu` đẩy xung *Nguyệt lệnh* lên **`14,17%`** (Hạ **`26,67%`**, Đông **`16,67%`**), kéo *Lục Xung* thực tế **`27,81% → 42,77%`** (`p = 0,003644`). Bỏ `>= 80%` và kiểm soát *Lục Xung*: **`OR = 0,9726, p = 0,909033`** (trung tính tuyệt đối!). Mẫu *học giả hiện đại* `15/40` (`37,50%`) xung đột với *Phù ức* | Kiểm trên cổ thư chuyên phái *Cùng Thông Bảo Giám* ngoài Nhậm Thiết Tiều xem *Điều hầu* có vượt trung tính trên dải `40%–80%` hay không | Nói *"cứ đi ngược Điều hầu là tốt"* hoặc áp cứng bảng *Điều hầu* lên lá cực vượng mà bỏ qua xung đột thế lá |
| ***Cùng Thông Bảo Giám* gốc & định lý `518.400` bộ (Chặng 35):** trùng `98,02%` ít nhất `1` can (`55,45%` can đầu) và lặp lại y hệt nghịch lý (`44,39% vs 60,81%`; `40%–80%` phẳng `56,31% vs 57,89%`; `>= 80%` sụt **`−41,82` điểm `%`**). Toán tổ hợp **`518.400` bộ**: chọn chi thuộc hành *Điều hầu* chính đẩy xung `>= 1` trụ từ `29,39% →` **`33,89%`** (Hạ **`43,51%`**, `+14,12` điểm `%`; Đông **`35,81%`**, `+6,42` điểm `%`). `5-fold GroupKFold 202` câu đầu chỉ đạt **`độ phân biệt ROC = 0,5506–0,5767`** | Cần thêm tập kiểm chứng ngoài *Trích Thiên Tủy* trước khi thay đổi thứ tự ưu tiên trường phái; giữ giới hạn `độ phân biệt ROC ~0,55–0,58` công khai | Đổ lỗi nghịch lý cho lỗi in bảng đối chiếu hiện đại hoặc kỳ vọng quy tắc cổ đơn giản dự báo `> 70%–80%` ngoài mẫu |
| **Kiểm toán `3` mô-đun sống & `61` lá *SVH* (Chặng 36):** trên `518.400` bộ, `nhóm quy tắc Tòng Cách` **`1,73%`**, `đảo nghịch vượng–suy` **`9,00%`** (lệch `3` bộ ngưỡng, đã đồng bộ); lỗi sai dấu `"Tỉ Kiên"` bỏ sót **`36.111/50.009` (`72,21%`)** ca `phong lưu` (mẫu `2.000` lá: `48 → 201 = 10,05%` sau sửa). Trọn `61` lá *SVH*: *CTBG* gốc lấy can đầu chỉ **`18/54` (`33,33%`)**, dính kỵ **`20,37%`** (gấp `4,14× bảng Điều hầu 4,92%`) | Kiểm *Tòng cách* & *Vượng–Suy Điên Đảo* ngoài Chương 17 *Trích Thiên Tủy* trước khi coi là quy luật phổ quát (`219` câu đầu *Vượng–Suy*: `p = 0,138850`) | Dùng độ khớp trong mẫu `75%–85%` của *Tòng cách* / *Vượng–Suy* trên *TTT* làm bằng chứng ngoài mẫu, hoặc coi *Quan–Ấn cân bằng* (`34,34%`) là hiếm |
| **Kiểm toán `nhóm quy tắc Phù Ức` & `dấu vết Nguyên Lưu` (Chặng 37):** định lý hợp nhất **`359.932/518.400` (`69,43%`)** tắc mạch ≡ thiếu `>= 1` hành bề mặt (Ch. 22); `nhóm quy tắc Phù Ức` lặp hành **`22,16%`** (`114.858`) & fallback *Tài* sai **`6,69%`** (`34.662`, `3.211` bộ `tài = 0` — đã vá) | Kiểm thêm trên cổ thư ngoài *Trích Thiên Tủy* trước khi dùng *Phù ức* / *Nguyên Lưu* như tín hiệu dự báo độc lập | Tin điểm `8,5 / 4,0` của *Nguyên Lưu* (`Spearman r = −0,0170` trên `386` dòng, **`r = −0,0009, p = 0,989771`** trên `219` câu đầu *TTT*) |
| **Kiểm định *Cái đầu / Tiết cước*, `tqgq`, `qsht` & `sức Dụng thần` (Chặng 38):** `60` Hoa Giáp đều `12/60 = 20,00%`; tính cả *Tàng Can* làm `tqgq` phình **`9,78×`** (`5,40% → 52,86%`) và `qsht` phình **`9,60×`** (`5,42% → 52,00%`); **`0/16`** phép `TN84` đạt `p < 0,05` | Giữ *Tỷ hòa* (`50/73 = 68,49%`, `p thô = 0,008936`) và khắc nội bộ đại vận (`173` câu đầu: `p thô = 0,047077`) ở nhóm giả thuyết mở chờ tập ngoài *TTT* | Phán *«Cái đầu / Tiết cước chắc xấu»* (`p hiệu chỉnh = 0,909754 / 0,097696`) hoặc dọa người xem trước `tqgq` / `qsht` tính cả *Tàng Can* (`> 52%` toàn bộ lá số!) |
| **Kiểm toán *Cách cục* & *Thai nguyên · Cung mệnh* (Chặng 39):** hai bộ nhận diện cách đặc biệt chỉ trùng **`Jaccard = 0,0483`** (`2.296 / 47.490`, *SVH* `61`: `0/8`); **`46,97%`** chạm chỗ sách để ngỏ (`40,83%` không thấu + `6,14%` cùng lộ); `quý nhân` đúng nghĩa thiếu `4` trụ chỉ **`9,77%`** (`50.672/518.400`, vs `30,00%` gộp); `720` cặp `154/144/134/144/144`; `12` cung mệnh đều `43.200` | Đã vá hằng `tỷ lệ phần trăm` sang `518.400` bộ chính xác & ghi chú UI `4,83%` / `46,97%` | Coi *«cách đặc biệt»* là khái niệm thống nhất giữa các sách (`7,87%` vs `1,73%`) hoặc đọc `29,8%` như tỷ lệ thiếu quý nhân trong bốn trụ |
| **Kiểm toán *Bệnh–Thuốc* & giải tích *Hợp Hôn* (Chặng 40):** `69,04%` (`357.902/518.400`) rơi vào *khó đoán*, `22,66%` *quý*, `8,12%` *rất hung*, `0,18%` *trung bình*; `3` tầng tĩnh *Hợp Hôn* có kỳ vọng **`+0,80`** (`+0,40` + `+0,40` + `0,00`) chưa kể dải động `[0,+4]` *(nam–nữ)* / `[0,+2]` *(cùng giới)* | Giữ công khai tỷ lệ nền cạnh kết quả *Hợp Hôn* và *Bệnh–Thuốc* | Coi nhãn *«quý»* (`22,66%`) bảo đảm vận tốt (trên `219` câu đầu *TTT*: *quý* **`50,98%`** vs *rất hung* **`72,22%`**, `χ² p = 0,310667`, `0/10` bệnh đạt `p < 0,05`) |

---


# Chương 1 — Giải Phẫu Toán Học, Khí Hậu & 3 Phép Thử Bác Bỏ

- **Quy ước thiên văn:** Lịch thiên văn chuẩn `JPL DE440s`, múi giờ `UTC+7` cố định (bỏ qua đổi đồng hồ lịch sử `1943–1975` để đo thuần cơ học quỹ đạo Mặt Trời–Trái Đất).

---

## Tóm tắt điều hành (Đọc `<= 30` giây)

1. **Toán học & thiên văn (CHẮC):** Không gian hợp lệ khóa ở đúng **`518.400` bộ** (`18,9837 bit` — dung lượng thông tin tối đa). Định luật `Kepler` (quy luật quỹ đạo elip khiến Trái Đất chạy chậm mùa hạ, nhanh mùa đông) làm mùa Hạ dài hơn mùa Đông **`5,3669` ngày (`1,06054×`, `p = 3,83e-70`)**.
2. **Bẫy tỷ lệ nền (`Base Rate` — tỷ lệ xuất hiện sẵn trong toàn bộ dân số) (CHẮC):** Mỗi lá mang trung bình **`11,238`** trên `39` Thần sát; có tới **`17/39` sao (`43,6%`)** rơi vào vùng `>= 30%` dân số dễ gây ảo giác `Barnum` (ảo giác đọc lời chung chung tưởng nói riêng về mình).
3. **Đụng độ giữa 3 trường phái Dụng thần (CHẮC):** Trên `20.000` lá ngẫu nhiên theo lịch thật, `Phù ức` và `Điều hầu` chỉ trùng **`26,45%`** (`Cohen's κ = 0,0805` — mức đồng thuận ngoài ngẫu nhiên gần như bằng `0`), và **mâu thuẫn trực diện** (phái này gọi `Dụng`, phái kia gọi `Kỵ`) ở **`23,48%`** số lá. Cả `3` phái chỉ đồng thuận trọn vẹn **`17,12%`**.
4. **3 phép thử bác bỏ trên `386` lời bình *Trích Thiên Tủy* (`Monte Carlo 20.000` — mô phỏng xáo ngẫu nhiên `20.000` lần; `hiệu chỉnh đa giả thuyết` — phạt ngưỡng chặt khi thử nhiều giả thuyết cùng lúc):**
   - `(H1)` Phù ức tuyến tính: **`BÁC BỎ`** (`201/386 = 52,07%`, `p hiệu chỉnh (×4) = 1,0`).
   - `(H2)` Ngưỡng lật pha Cực vượng: **GIẢ THUYẾT MỞ** — có tín hiệu trong mẫu (`p cực đại (6 mốc) = 0,00095`, `p hiệu chỉnh (×4) = 0,0038`), nhưng khi **kiểm chéo ngoài mẫu (`out-of-fold CV` — học mốc trên một phần lá rồi chấm mù trên phần lá chưa từng thấy)**, mốc tối ưu dồn về **`85%`** (không phải `80%` ở Vòng 8) và **`p hiệu chỉnh (×4) = 0,023988`** (chưa qua ngưỡng chặt `0,01`).
   - `(H3)` Điều hầu Hàn–Noãn theo mùa: **`BÁC BỎ`** (thậm chí chạy ngược kỳ vọng: trùng `hành đầu` chỉ khen `43,02%` vs `54,33%`, `p hiệu chỉnh (×4) = 0,2688`).
   - `(H4)` Tương tác `Xung/Hợp/Hình/Hại` của Địa chi Đại vận với Nguyệt lệnh & Nhật chi: **`BÁC BỎ`** sau hiệu chỉnh (`min p hiệu chỉnh (×8) = 0,114792`; gộp `Xung/Hình/Hại` bất kỳ: `52,31%` vs `53,16%`, `p = 0,9103`).

---

## Kiểm định nền: `JPL DE440s` đối chiếu bộ tính tiết khí (`sxtwl`)

- So sánh **`1.812` mốc tiết** (đầu 12 tháng Can Chi) trong `1900–2050`: sai lệch tuyệt đối trung bình **`15,77` giây**, trung vị **`13,76` giây**, bách phân vị 99 **`55,24` giây**, cực đại **`58,55` giây** (năm `2050`, `chỉ số tiết khí = 23` — tiết Kinh trập).
- Kiểm chứng mốc ngày `Giáp Tý` (`1984-01-31` = index `0`): **`6/6` ngày khớp `0` sai lệch** với `sxtwl`.

---

## Thí nghiệm 1 — Không gian `518.400` bộ, `Kepler 2` & Bẫy tỷ lệ nền (`Base Rate`)

### 1.1. Phân bố độ dài 12 tháng tiết khí (`1900–2049`, `JPL DE440s`)

Do Định luật `Kepler 2` (vận tốc góc Trái Đất trên quỹ đạo elip chậm nhất quanh viễn điểm mùa hạ, nhanh nhất quanh cận điểm mùa đông):

| Mùa | Tổng ngày trung bình | Chi tháng dài nhất / ngắn nhất | Độ dài trung bình (ngày) |
|---|---|---|---|
| **Xuân** (`Dần–Mão–Thìn`) | `90,6944` | `Dần` / `Thìn` | `29,75640` / `30,72948` |
| **Hạ** (`Tỵ–Ngọ–Mùi`) | **`94,0154`** | `Ngọ` (dài nhất năm) | **`31,42981 ± 0,00432`** |
| **Thu** (`Thân–Dậu–Tuất`) | `91,8845` | `Thân` / `Tuất` | `31,11566` / `30,12479` |
| **Đông** (`Hợi–Tý–Sửu`) | **`88,6485`** | `Tý` (ngắn nhất năm) | **`29,46526 ± 0,00395`** |

- Chênh lệch tháng dài nhất vs ngắn nhất: **`1,96455` ngày (`1,06667×`)**.
- Chênh lệch mùa Hạ vs mùa Đông: **`5,3669` ngày (`1,06054×`)**.
- Kiểm định `χ²` (đo mức lệch so với giả thuyết 12 tháng đều nhau):
  - Tính trên đơn vị **canh giờ thật** (`657.444` điểm trong `1900–2049`): **`χ² = 358,51`**, **`p = 3,83e-70`** (chắc chắn tuyệt đối do cơ học thiên thể).
  - Tính trên tổng đơn vị **ngày** (`df = 11`): `χ² = 29,93`, `p = 0,001624` (bảo thủ hơn vì đơn vị đếm thô gấp `12` lần).

### 1.2. Có bao nhiêu trong `518.400` bộ **chưa từng xuất hiện** trong `150` năm?

Quét trọn vẹn từng canh giờ (`12` canh/ngày: `00:00, 02:00,..., 22:00 UTC+7`):

| Cửa sổ lịch | Số ngày | Số canh giờ | Bộ chưa xuất hiện (`count = 0`) | Kỳ vọng ngẫu nhiên `Poisson` | Lệch năm Can Chi (`max/min`) | Tỷ lệ `Hạ/Đông` (canh giờ) |
|---|---:|---:|---:|---:|---:|---:|
| **`1900–2019`** (`120` năm = 2 chu kỳ 60) | `43.829` | `525.948` | **`129.922` (`25,0621%`)** | `187.952,1` (`36,2562%`) | **`1,0002×`** | `1,06059×` |
| **`1900–2049`** (`150` năm tròn) | `54.787` | `657.444` | **`67.565` (`13,0334%`)** | `145.842,8` (`28,1333%`) | **`1,5002×`** | `1,06047×` |
| **`1900–2050`** (`151` năm gộp 2 đầu) | `55.152` | `661.824` | **`65.489` (`12,6329%`)** | `144.615,8` (`27,8966%`) | **`1,5002×`** | `1,06048×` |

**Bóc tách 3 nguyên nhân (không đổ lỗi nhầm cho `Kepler`):**
1. **Cơ chế lịch tất định làm số bộ thiếu *ít hơn một nửa* ngẫu nhiên `Poisson`:** Ở `1900–2049`, `67.565` thấp hơn kỳ vọng ngẫu nhiên `145.842,8` tới **`78.277,8` bộ** (`phân bố tần suất`: `0` lần: `67.565`; `1` lần: `250.169`; `2` lần: `194.723`; `3` lần: `5.943`; `>= 4` lần: `0`).
2. **Hiệu ứng cửa sổ `2,5` chu kỳ năm (`1,5002×`):** Lệch lớn nhất trong `150` năm là do `30` năm Can Chi lặp `3` lần và `30` năm lặp `2` lần (`13.149` vs `8.765` canh giờ). Khi cắt tròn `120` năm (`1900–2019`), tỷ lệ đó rơi về **`1,0002×`**.
3. **Hiệu ứng `Kepler 2` thuần túy sau khi khử chu kỳ năm:** Trung bình số ngày cho mỗi bộ (năm, tháng) ở `1900–2049` vẫn lệch từ **`73,6833` ngày (`Tý`)** lên **`78,5764` ngày (`Ngọ`)** — tỷ số **`1,06641×`**.

### 1.3. Tỷ lệ nền (`Base Rate`) Cách cục & `39` Thần sát (quét đủ `657.444` canh giờ)

- **Cách cục phổ thông:** `10` cách chia khá đều từ `8,376%` (`Kiến Lộc`) đến `11,199%` (`Chính Quan`); `59,304%` lá có tàng can chi tháng thấu lên can. Đáng chú ý có lệch mùa do quy tắc bảng tra: **`Kình Dương` và `Kiến Lộc` tăng gấp đôi từ mùa Đông (`~6,67%`) lên mùa Hạ (`~13,31%`, `+6,65` điểm %)**; ngược lại `Chính Ấn`/`Thiên Ấn` giảm `-4,762`/`-4,368` điểm %.
- **Phân bố độ vượng & Cách cục đặc biệt (`30.000` lá phân tầng lịch thật `1900–2049`):**
  - `tỷ lệ phe mình` trung bình **`49,013% ± 22,139%`** (trung vị **`49,1%`**, `p90 = 78,7%`, `p95 = 85,4%`). Vì mốc `40%` của học giả hiện đại thấp hơn trung vị gần `9` điểm %, có tới **`64,09%` lá bị gọi là "Vượng"**, **`23,95%` rơi vào khoảng xám `40%–55%`**, **`8,987%` đạt `>= 80%`**, chỉ **`0,463%` là "độc vượng" tuyệt đối**.
  - Cách cục đặc biệt chỉ chiếm **`7,967%`** (`92,033%` phổ thông): đứng đầu là `Cách tòng tài` (`1,733%`), `Cách hoá thổ` (`1,013%`), `Cách tòng nhi` (`0,873%`), `Cách tòng sát` (`0,723%`).
- **`39` Thần sát — cảnh báo vùng ảo giác `Barnum`:**
  - Trung bình mỗi lá mang **`11,238` sao khác nhau**. `36/39` sao bất biến tuyệt đối theo giới tính (kiểm chéo `500` lá); `3` sao (`Cấu`, `Giảo`, `Nguyên Thần`) chỉ đổi chéo nhẹ (`22,966%–22,975%`).
  - **`2` sao siêu đại trà (`> 70%`):** **`Thái Cực Quý Nhân` (`79,832%`)**, **`Thiên Ất Quý Nhân` (`70,026%`)**.
  - **`15` sao vùng `Barnum 30%–70%`:** `Phúc Tinh` (`69,569%`), `Đức Quý Nhân` (`66,066%`), `Tú Quý Nhân` (`64,936%`, lệch mùa **`-16,668` điểm %**: `53,095%` Hạ vs `69,763%` Đông), `Văn Xương` (`50,694%`), `Quốc Ấn` (`46,5%`), `Học Đường` (`45,359%`), `Không Vong` (`42,122%`), `Tướng Tinh` (`38,581%`), `Hoa Cái` (`38,551%`), `Đào Hoa` (`38,488%`), `Kiếp Sát` (`38,483%`), `Dịch Mã` (`36,549%`), `Nguyệt Đức` (`34,503%`), `Thiên Đức` (`31,079%`), `Kình Dương` (`30,721%`).
  - Một số sao thật sự hiếm (`< 5%`): `Vong Thần` (`0,461%`), `Tam Kỳ` (`0,577%`), `Củng Lộc` (`0,694%`), `Thiên Xá` (`1,666%`), `Cô Loan` (`2,916%`), `Tứ Phế` (`3,337%`).

---

## Thí nghiệm 2 — Giải phẫu `Tàng Can`, `Vượng–Suy 360°`, `Điều hầu` & Xung đột 3 Trường phái

### 2.1. Khớp sóng điều hòa (`R²` — tỷ lệ phương sai được giải thích bởi hàm sin/cos kinh độ Mặt Trời)

| Đối tượng đo | Hành | `R²` bậc 1 | `R²` bậc 2 | Đỉnh sóng bậc 1 (kinh độ) | Độ nhảy quy ước lớn nhất |
|---|---|---:|---:|---:|---|
| **`Tàng Can 12 Chi`** (`bảng Tàng Can theo độ hoàng đạo`) | Mộc | `0,3905` | `0,6265` | `348,43°` | `21/30` (`Mão→Thìn`) |
| **`Tàng Can 12 Chi`** | Hỏa | `0,4107` | `0,6253` | `75,82°` | `18/30` (`Thìn→Tỵ`) |
| **`Tàng Can 12 Chi`** | **Thổ** | **`0,0534`** | **`0,0724`** | `104,21°` | `18/30` (`Mão→Thìn`) |
| **`Tàng Can 12 Chi`** | Kim | `0,3905` | `0,6265` | `168,43°` | `21/30` (`Dậu→Tuất`) |
| **`Tàng Can 12 Chi`** | Thủy | `0,4400` | `0,7296` | `263,54°` | `21/30` (`Tuất→Hợi`) |
| **Bảng `Điều hầu`** (`120` ô) | **Thủy** (mát) | **`0,7186`** | **`0,8838`** | **`91,55°`** (Hạ chí `+1,55°`) | — |
| **Bảng `Điều hầu`** (`120` ô) | **Hỏa** (ấm) | **`0,4460`** | **`0,7216`** | **`281,44°`** (Đông chí `+11,44°`) | — |

- **`Tàng Can 12 Chi`** khớp tập hợp `12/12` với quy tắc sinh lại theo *Tam Mệnh Thông Hội*, nhưng **về trọng số độ (`30°`) nó là hàm bậc thang quy ước** (bước nhảy tới `70%` tổng trọng số giữa 2 tháng kề nhau; riêng `Thổ` không tuân sóng mùa, `R² = 0,0534`).
- **Bảng `Điều hầu`** phản ánh rõ khí hậu mùa trên trục **Nóng–Lạnh (`Thủy`/`Hỏa`)**, nhưng đỉnh sóng chỉ trễ **`+1,55°`** (Thủy sau Hạ chí) và **`+11,44°`** (Hỏa sau Đông chí) — ngắn hơn độ trễ nhiệt khí quyển Đông Á thực tế (`~25°–35°`). Điều đó cho thấy bảng được neo sát tiết lệnh thiên văn (bức xạ) hơn là nhiệt độ cực đại ngoài thực địa.
- **Phả hệ `Điều hầu` vs *Cùng Thông Bảo Giám* (`101` ô so được):** **`96/101 = 95,05%`** khớp (20.000 hoán vị ngẫu nhiên trung bình **`38,22`**, max **`57`**, **`p = 0,00005`**).
- **Giải phẫu hàm `Vượng–Suy 360°` (`20.000` lá):**
  - Chỉ dùng sóng điều hòa kinh độ Mặt Trời: **`R² = 0,0541`**.
  - Chỉ dùng **1 biến đếm chữ thô** `(số can phe mình + 1 + số chi phe mình + số chi tháng phe mình) / 9`: **`R² = 0,6344`** (`4` biến đếm thô: **`R² = 0,6536`**). Gần **`2/3`** kết quả chấm `360°` thực chất đến từ phép đếm chữ đơn giản.
  - **Nhảy bậc quy ước tại mốc `18` ngày cuối tháng Thổ** (`1.000` lá tháng Thổ): biên độ nhảy trung bình **`4,685` điểm %**, `p95 = 10,8` điểm %, **`66,5%` lá nhảy `> 2` điểm %**, **`43,1%` nhảy `> 5` điểm %**, cá biệt **nhảy `80,0` điểm %** khi đổi lệnh kéo theo cục ngũ hợp lật pha.

### 2.2. Ma trận đồng thuận vs mâu thuẫn trực diện giữa 3 trường phái Dụng thần

| Tập dữ liệu | Cỡ mẫu | `Phù ức` vs `Điều hầu` đồng thuận | **Mâu thuẫn trực diện** (`Dụng` phái A = `Kỵ` phái B) | `Cohen's κ` | Ghi chú `Tòng / Đặc biệt` & `Thông quan` |
|---|---:|---:|---:|---:|---|
| **Mẫu lịch thật `1900–2049`** | `20.000` | **`26,45%`** | **`23,48%`** | **`0,0805`** | Cách đặc biệt (`8,08%`): mâu thuẫn `Phù ức` **`58,48%`** (`945/1.616`), mâu thuẫn `Điều hầu` **`43,38%`**; Thông quan (`36,39%`): mâu thuẫn `Phù ức` **`34,25%`**; cả `3` phái cùng trùng chỉ **`17,12%`**, cả `3` khác nhau **`22,29%`** |
| **Lá *Trích Thiên Tủy*** (bộ 219) | `219` | `28,77%` (`63/219`) | `17,81%` (`39/219`) | `0,1061` | `32` lá đặc biệt, `17` lá đối nghịch `Phù ức` |
| **SVH `40` lá tự luận** (so với nhãn sách) | `40` | `27,5%` (`11/40`) | `12` lá máy gọi `Kỵ` trúng `Dụng` sách | `0,0786` | `Phù ức` trùng `47,5%` (`κ=0,170`); `Điều hầu` trùng `55,0%` (`κ=0,358`); hợp `3` cách phủ `77,5%` |
| **SVH `61` lá** (`40 + ch23 + ch13`) | `61` | `24,59%` (`15/61`) | `15` lá máy gọi `Kỵ` trúng `Dụng` sách | `0,0678` | `Phù ức 45,9%` (`κ=0,213`); `Điều hầu 50,82%` (`κ=0,336`); hợp `3` cách phủ `77,05%` |
| **TTT `86` lá Dụng thần** (so với nhãn sách) | `86` | `30,23%` (`26/86`) | `18` lá máy gọi `Kỵ` trúng `Dụng` sách | `0,1071` | `Phù ức 38,37%` (`κ=0,222`); `Điều hầu 34,88%` (`κ=0,166`); riêng **Vượng nhược `34` lá** khớp **`32/34 = 94,12%`** |

*(Ghi chú phả hệ 4 nguồn: `Tam Mệnh Thông Hội` đóng góp công thức `Ngũ Hổ Độn`/`Ngũ Thử Độn`/`Tàng Can 12/12`; `Cùng Thông Bảo Giám` là gốc `96/101` của bảng `Điều hầu`; `Trích Thiên Tủy` viết độc lập với `học giả hiện đại` nhưng vẫn chỉ đồng thuận Dụng thần `38,37%`. kho tư liệu cổ tịch chưa có bộ lá dán nhãn riêng của `Tử Bình Chân Thuyên` nên không dựng số giả cho nguồn này.)*

---

## Thí nghiệm 3 — Kiểm định bác bỏ `Monte Carlo 20.000` & `Out-of-Fold CV` trên `386` lời bình vận *Trích Thiên Tủy Xiển Vi*

- **Bộ dữ liệu:** `386` lời bình vận (`200` tốt = **`51,81%`** tỷ lệ nền đoán đại, `186` xấu) trên **`219` lá duy nhất** (`353` dòng có Địa chi trong mốc vận; `283` dòng chỉ có đúng `1` chi vận).
- **Ngưỡng phạt `hiệu chỉnh đa giả thuyết` khai báo trước khi đo:**
  - Họ `4` giả thuyết chính (`α nhóm = 0,01 / 4 = 0,0025`).
  - Bảo thủ toàn bộ `16` phép kiểm con (`α chặt = 0,01 / 16 = 0,000625`).

### 3.1. `(H1)` Phù ức tuyến tính (mạnh ghìm, yếu đỡ) — **`BÁC BỎ`**

- Ngưỡng `50%` (Vòng 8): **`201/386 = 52,07%`** (`CI 95%: 47,09%–57,01%`), `p hoán vị nhãn = 0,273486`, `p hoán vị phe cấp lá = 0,338233`, **`p hiệu chỉnh (×4) = 1,0`**.
- Ngưỡng `40%` (học giả hiện đại): **`200/386 = 51,81%`** (`CI 95%: 46,84%–56,76%`), `p = 0,319634`, **`p hiệu chỉnh (×16) = 1,0`**.
- Tương quan `Spearman` (tương quan thứ hạng) của độ vượng với tỷ lệ vận tốt: khi vận phe mình `ρ = +0,1021` (`p = 0,349452`, `n = 86`); khi vận phe kia `ρ = -0,0871` (`p = 0,214141`, `n = 205`) — đều không có ý nghĩa thống kê.

| Khoảng phe mình | Vận phe mình tốt | Vận phe kia tốt | Hiệu (mình − kia) | `Fisher p` |
|---|---:|---:|---:|---:|
| **`0–20%`** | `5/10` (`50,0%`) | `15/23` (`65,22%`) | `-15,22%` | `0,461068` |
| **`20–40%`** | `12/26` (`46,15%`) | `17/37` (`45,95%`) | `+0,21%` | `1,000000` |
| **`40–60%`** | `9/20` (`45,0%`) | `28/45` (`62,22%`) | `-17,22%` | `0,278313` |
| **`60–80%`** | `4/13` (`30,77%`) | `41/61` (`67,21%`) | `-36,44%` | `0,025991` |
| **`80–100%`** | **`13/17` (`76,47%`)** | **`14/39` (`35,90%`)** | **`+40,57%`** | **`0,008297`** |

**Vì sao vùng lá yếu (`< 40%`, `n = 96`) nhiễu ngang `50/50` (`17/36 = 47,22%` vs `32/60 = 53,33%`, `p = 0,673936`)?**
1. **Trộn lẫn `Tòng yếu` với `Nhược thường`:** Trong `24` dòng bị engine gắn cách đặc biệt (`Tòng`), vận phe mình chỉ tốt **`2/8` (`25,0%`)** vs phe kia **`9/16` (`56,25%`)**, `diff = -31,25%` (`p = 0,2108`); còn `72` dòng nhược thường là **`15/28` (`53,57%`)** vs **`23/44` (`52,27%`)**, `diff = +1,30%` (`p = 1,0`).
2. **Thiếu lực thống kê (`Statistical Power`):** Với `n = 36` và `n = 60`, hiệu ứng tối thiểu (`MDE`, công suất `80%`, `α = 0,05`) có thể phát hiện đáng tin là **`29,51` điểm %**. Cỡ mẫu hiện tại không đủ phát hiện các hiệu ứng `10%–20%`.

### 3.2. `(H2)` Ngưỡng lật pha Cực vượng & `Out-of-Fold Group CV` — **`GIẢ THUYẾT MỞ`**

- Hiệu ứng đảo chiều trong mẫu theo từng mốc: `55%: -0,1258` · `60%: +0,2833` · `65%: +0,2873` · `70%: +0,5224` · `75%: +0,6627` · **`80%: +0,7341`** · **`85%: +0,7890`** · **`90%: +0,9091`**.
- `max-statistic permutation` (`20.000` lần xáo cấp lá):
  - Lưới `6` mốc (như Vòng 8): `max = 0,7890`, **`p mô phỏng = 0,00095`** (`p hiệu chỉnh (×4) = 0,0038`, `p hiệu chỉnh (×16) = 0,0152`).
  - Lưới rộng `8` mốc (`55–90`): `max = 0,9091`, **`p mô phỏng = 0,0047`** (`p hiệu chỉnh (×16) = 0,0752`).
- **Kiểm chéo ngoài mẫu theo cụm `219` lá (`GroupKFold` — cấm rò rỉ cùng 1 lá sang cả tập học lẫn tập chấm):**

| Kiểu kiểm chéo | Mốc tối ưu được chọn | Hiệu ứng đảo chiều ngoài mẫu | Độ chính xác ngoài mẫu (`2` chế độ vs tuyến tính) | Chênh vs tuyến tính |
|---|---|---:|---:|---:|
| **`5-fold` × `40` lần** (`200` fold) | **`85%`: `158`**, `80%`: `38`, `75%`: `4` | `0,6948` (`p05–p95: 0,6152–0,7890`) | **`56,39% ± 0,42%`** vs `52,07%` | **`+4,32` điểm %** |
| **`10-fold` × `20` lần** (`200` fold) | **`85%`: `171`**, `80%`: `29` | `0,6687` (`p05–p95: 0,6207–0,7161`) | **`56,26% ± 0,40%`** vs `52,07%` | **`+4,18` điểm %** |
| **`LOCO`** (`219` fold, bỏ từng lá) | **`85%`: `217`**, `80%`: `2` | `0,6207` | **`56,22%`** vs `52,07%` | **`+4,15` điểm %** |

- **Phép thử hoán vị `5-fold` cố định (`2.000` lượt xáo độ vượng cấp lá):** độ chính xác ngoài mẫu `56,22%` có `11/2.000` lượt ngẫu nhiên đạt bằng hoặc vượt → **`p mô phỏng = 0,005997`**, **`p hiệu chỉnh (×4) = 0,023988`**, **`p hiệu chỉnh (×16) = 0,095952`**.
- **Kết luận trung thực:** Mốc cứng `80%` ở Vòng 8 là **nghiên cứu hậu nghiệm chưa tối ưu** (trong kiểm chéo ngoài mẫu, thuật toán tự đẩy sang **`85%`** ở **`79%–99%`** số fold!). Hiệu ứng lật pha là có dấu hiệu thật (`+4,15%` đến `+4,32%` ngoài mẫu), **chưa đủ ngưỡng phạt `hiệu chỉnh đa giả thuyết < 0,01`**. Đáng chú ý, trên tập con engine gọi là cách đặc biệt, vận trùng đúng hành `Dụng thần` đạt **`7/7 (100%)`** vs ngược **`23/57 (40,35%)`** — cỡ mẫu `n = 7` còn quá nhỏ, chỉ ghi làm giả thuyết Chặng 2.

### 3.3. `(H3)` Điều hầu Hàn–Noãn theo mùa sinh — **`BÁC BỎ`**

| Phép thử | Nhóm khớp | Nhóm không khớp | Hiệu | `p mô phỏng` (2 phía) | `p hiệu chỉnh` |
|---|---:|---:|---:|---:|---:|
| Trùng `hành đầu` bảng SVH | `37/86` (`43,02%`) | `163/300` (`54,33%`) | `-11,31%` | `0,067197` | `0,268788` (`m=4`) |
| Trùng `top-3` *Cùng Thông Bảo Giám* | `91/205` (`44,39%`) | `90/148` (`60,81%`) | **`-16,42%`** | `0,002950` | `0,047200` (`m=16`) |
| Hạ+Thủy vs Hạ+Hỏa | `11/36` (`30,56%`) | `7/13` (`53,85%`) | `-23,29%` | `0,181791` | `1,000000` (`m=16`) |
| Đông+Hỏa vs Đông+Thủy | `8/26` (`30,77%`) | `4/10` (`40,00%`) | `-9,23%` | `0,695565` | `1,000000` (`m=16`) |
| Gộp hợp mùa nhiệt vs ngược mùa | `19/62` (`30,65%`) | `11/23` (`47,83%`) | `-17,18%` | `0,197340` | `0,789360` (`m=4`) |

Tương quan `Spearman` trọng số `hành đầu` với vận tốt: **`ρ = -0,0762`, `p = 0,134848`**. Trên tập lời bình của Nhậm Thiết Tiều, Điều hầu **không những không tăng tỷ lệ khen mà còn đi ngược chiều giả thuyết** (có thể do thiên lệch chọn lá đặc biệt/cực vượng trong sách ví dụ — cần kiểm tra lại trên bộ dữ liệu đời thật).

### 3.4. `(H4)` Tương tác `Xung / Hợp / Hình / Hại` giữa Địa chi Đại vận với Nguyệt lệnh & Nhật chi — **`BÁC BỎ`**

Trên `353` dòng có Địa chi trong mốc vận (và kiểm phụ `283` dòng chỉ có `1` chi vận):

| Cặp quan hệ | Có chạm (`đủ 353 dòng`) | Không chạm (`đủ 353 dòng`) | `p mô phỏng` (2 phía) | `p hiệu chỉnh (×8)` | Riêng `1` chi vận (`n=283`) |
|---|---:|---:|---:|---:|---|
| **Nguyệt lệnh × Xung** | `18/48` (`37,50%`) | `168/305` (`55,08%`) | `0,030248` | `0,241984` | **`6/33` (`18,18%`) vs `128/250` (`51,20%`), `p=0,0003`** |
| **Nguyệt lệnh × Hợp** | `31/44` (`70,45%`) | `155/309` (`50,16%`) | `0,014949` | `0,119592` | `21/31` (`67,74%`) vs `113/252` (`44,84%`), `p=0,0214` |
| Nguyệt lệnh × Hình | `31/56` (`55,36%`) | `155/297` (`52,19%`) | `0,769812` | `1,000000` | `23/47` (`48,94%`) vs `111/236` (`47,03%`), `p=0,8732` |
| Nguyệt lệnh × Hại | `22/46` (`47,83%`) | `164/307` (`53,42%`) | `0,529374` | `1,000000` | `17/36` (`47,22%`) vs `117/247` (`47,37%`), `p=1,0000` |
| Nhật chi × Xung | `19/44` (`43,18%`) | `167/309` (`54,05%`) | `0,199440` | `1,000000` | `11/32` (`34,38%`) vs `123/251` (`49,00%`), `p=0,1375` |
| Nhật chi × Hợp | `24/41` (`58,54%`) | `162/312` (`51,92%`) | `0,506425` | `1,000000` | `15/27` (`55,56%`) vs `119/256` (`46,48%`), `p=0,4162` |
| Nhật chi × Hình | `33/50` (`66,00%`) | `153/303` (`50,50%`) | `0,050397` | `0,403176` | `20/35` (`57,14%`) vs `114/248` (`45,97%`), `p=0,2763` |
| Nhật chi × Hại | **`23/31` (`74,19%`)** | `163/322` (`50,62%`) | **`0,014349`** | **`0,114792`** | `15/22` (`68,18%`) vs `119/261` (`45,59%`), `p=0,0470` |

- Gộp **bất kỳ `Xung/Hình/Hại`**: `102/195` (`52,31%`) vs `84/158` (`53,16%`), **`p = 0,910304`, `p hiệu chỉnh (×4) = 1,0`**.
- Gộp **bất kỳ `Lục hợp`**: `47/76` (`61,84%`) vs `139/277` (`50,18%`), `p hiệu chỉnh (×4) = 0,357184`.
- Kiểm biến nhiễu (`confounder`): tỷ lệ `Xung Nguyệt lệnh` hơi lệch giữa vận phe mình (`15,07%`) và vận phe kia (`11,89%`).
- Đáng chú ý: `Nhật chi × Hại` (`74,19%` tốt!) và `Nhật chi × Hình` (`66,00%` tốt!) đi **ngược hẳn** lời răn cổ truyền "Hình/Hại là xấu", còn riêng `Nguyệt lệnh × Xung` trên nhóm `1` chi vận (`6/33 = 18,18%`, `p = 0,0003`) lại là tín hiệu đáng theo dõi ở Chặng 2 (phải kiểm soát phe vận và biến cụm lá trước khi tin!).

---

## Giới hạn phương pháp (Nói thẳng)

- Bộ `386` lời bình đến từ **một tác giả** (*Trích Thiên Tủy Xiển Vi*) viết hồi cứu khi đã biết trước kết quả đời người. Ngay cả tín hiệu vượt ngưỡng ở bộ này cũng chỉ chứng minh **quy luật đọc văn của tác giả**, **không chứng minh** Bát Tự dự đoán được đời người thật.
- Do đó, mọi kết luận dương tính về khí/vận đều giữ ranh giới học thuật rõ ràng, không dùng ngôn ngữ tiên đoán.

---

## Bảng Phân Loại 3 Cột Tổng Hợp

| [1. Đã chứng minh chắc chắn] | [2. Giả thuyết mở Chặng 2 (kèm điều kiện bác bỏ `H0`)] | [3. Mê lầm / lỗi ngưỡng hậu nghiệm / lỗi mã / ảo giác tỷ lệ nền] |
|---|---|---|
| **Không gian `518.400` bộ** (`18,9837 bit`), khóa bởi `Ngũ Hổ Độn` & `Ngũ Thử Độn` (`4%` của `12.960.000`). | **Đảo chiều cực vượng (`>= 85%`) & `Tòng cách`:** `H0`: độ chính xác ngoài mẫu trên tập lời bình mới (khác *Trích Thiên Tủy*) hoặc dữ liệu độc lập không vượt tỷ lệ nền đoán đại với `p hiệu chỉnh < 0,01`. | Lời đồn **`12.960.000` lá Bát Tự** khác nhau (sai `25×`). |
| **`JPL DE440s` khớp `sxtwl`** (`1.812` tiết, lệch max `58,55` giây); **`Kepler 2`** làm mùa Hạ dài hơn Đông **`5,3669` ngày (`1,06054×`, `p = 3,83e-70`)** và gây lệch `1,06641×` giữa tháng `Ngọ` và `Tý`. | **`Nguyệt lệnh × Xung` & `Lục hợp` (riêng vận đơn chi):** `H0`: sau khi kiểm soát phe vận, cụm lá và kiểm ngoài mẫu `N >= 150` vận `Xung`, tỷ lệ khen không khác vận không chạm (`p hiệu chỉnh < 0,01`). | **Lấy mốc cứng `80%` làm chân lý** từ Vòng 8 (hậu nghiệm; `Group CV` dồn `79%–99%` sang **`85%`** và `p hiệu chỉnh (×4) = 0,024`). |
| **`67.565` bộ (`13,03%`) vắng mặt** trong `1900–2049` (nhỏ hơn một nửa `Poisson = 145.842,8`); lệch `1,5002×` do cửa sổ `2,5` chu kỳ `60` năm (`120` năm còn `1,0002×`). | **Phân tách `Tòng yếu` vs `Nhược thường` vùng `< 40%`:** `H0`: với cỡ mẫu đủ phát hiện hiệu ứng `>= 15` điểm % (power `80%`), nhóm `nhược thường` vẫn không khác `50/50`. | **Phù ức tuyến tính đơn lẻ** (`201/386 = 52,07%`, `p hiệu chỉnh (×4) = 1,0`) và **chọn Dụng thần bằng 1 phái duy nhất như sự thật tuyệt đối** (`Phù ức` vs `Điều hầu κ = 0,0805`, mâu thuẫn `23,48%`; `Tòng` mâu thuẫn `58,48%`). |
| **Tỷ lệ nền & `Barnum`:** `17/39` Thần sát `>= 30%` (`Thái Cực 79,832%`, `Thiên Ất 70,026%`); trung bình `11,238` sao/lá; `Kiến Lộc`/`Kình Dương` gấp đôi mùa Hạ vs Đông. | **Điều hầu trên nguồn độc lập với *Trích Thiên Tủy*:** `H0`: trên các lá không rơi vào cực vượng/phản cục, vận trùng `hành đầu` không có tỷ lệ khen cao hơn (`p hiệu chỉnh < 0,01`). | **Thuyết đại trà "Quý nhân hiếm gặp"** (`70%–80%` người đều có), **phủ sóng `18` ngày cuối tháng Thổ như đường cong vật lý trơn** (thực chất bước nhảy quy ước tới `80` điểm %), **xem `Tàng Can Thổ` như sóng mùa** (`R² = 0,0534`), và **ẩn dụ lượng tử/năng lượng bí ẩn**. |
| **Phả hệ `Điều hầu`:** **`96/101` (`95,05%`)** khớp *Cùng Thông Bảo Giám* (`p = 0,00005`); `Thủy` (`R²₁ = 0,7186`, đỉnh `91,55°`) & `Hỏa` (`R²₁ = 0,4460`, đỉnh `281,44°`) bám sát trục mùa thiên văn. | **Kiểm chứng đời thật mù (cỡ mẫu lớn có kết cục khách quan):** `H0`: hai lá giống nhau/khác nhau theo `Bát Tự` không khác phân phối thống kê về biến đời sống độc lập sau khi kiểm soát mùa sinh & năm sinh. | **Áp quy tắc `Hình/Hại` tự động là xấu** (`có bất kỳ Xung, Hình hoặc Hại`: `52,31%` vs `53,16%`, `p = 0,9103`; `Nhật chi × Hại` thậm chí tốt `74,19%`) và **Điều hầu tự đoán vận khen chê** (`43,02%` vs `54,33%`, bác bỏ). |
| **Giải phẫu `Vượng–Suy 360°`:** gần `2/3` phương sai (`R² = 0,6344`) chỉ là đếm thô số chữ Can/Chi; `Tàng Can` khớp tập chữ `12/12` *Tam Mệnh Thông Hội*. | — | Coi **lệch `1,5` tháng `Điều hầu` là độ trễ nhiệt đầy đủ Đông Á** (thực tế chỉ trễ `+1,55°` / `+11,44°`, ngắn hơn độ trễ `25°–35°` của khí quyển). |


# Chương 2 — Độ Mỏng Manh Barnum Thời Gian & Kiểm Mù Lịch Sử

- **Nguồn thiên văn:** `JPL DE440s` (`1900–2050`); `sxtwl` cho mốc trước `1850` (đã đối chiếu Chặng 1 lệch cực đại `58,55` giây).

---

## Tóm tắt điều hành (Đọc `<= 30` giây)

1. **Độ mong manh đầu vào & Sụp đổ im lặng (`TN4`, CHẮC):**
   - Cùng `1` thời điểm sinh vật lý (`1.323.648` điểm lưới `1900–2050`), khác múi giờ `VN (UTC+7)` vs `Trung Quốc (UTC+8)` làm lật **`50,0%` trụ giờ, `4,1667%` trụ ngày**, khiến **`8,8%` lật Vượng/Nhược** và **`19,57%` đổi Dụng thần**.
   - Thời `1943–1975` (cộng giờ Mặt Trời thật), lấy thẳng giờ đồng hồ trên giấy làm sai trụ tại **TP.HCM `38,27%`** (`16,8%` đổi Dụng thần), **Đà Nẵng `34,87%`**, Điện Biên `23,58%`, Hà Nội `19,47%`.
   - Sai `+1` canh giờ (`+2h`) gây **Sụp đổ im lặng (`Silent Collapse` — hệ thống vẫn in ra kết quả tự tin dù đầu vào sai)**: **`49,0%` đổi Dụng thần**, `Jaccard` (độ trùng lặp) `Sổ Đời Sống` tụt còn **`0,5013`**, nhưng lá sai vẫn in **`28,61` câu** và **`11,38` Thần sát**.
   - **Bẫy trùng ngày sinh *Trích Thiên Tủy* (`1725–1935`):** **`32.499 / 42.990` (`75,6%`)** bộ 3 trụ `(Năm, Tháng, Ngày)` lặp `>= 2` lần; **`167/219` (`76,26%`)** lá có `>= 2` nghiệm ngày sinh (`51` lá duy nhất).
2. **`Barnum` (hiệu ứng đọc lời chung tưởng nói riêng mình) Tĩnh & Thời Gian (`TN5`, CHẮC):**
   - **Tĩnh (`1.200` lá):** **`100,0%` lá** vừa có câu khen vừa có câu dặn dè chừng (`28,68` câu/lá); **`68,92%`** mâu thuẫn ngay trong mục Hôn nhân; **`37,75%`** bật `cách đọc thứ hai`.
   - **Thời gian (`120.000` nhân-năm):** **`86,23%`** năm có cảnh báo xấu, **`81,03%`** năm có tín hiệu tốt, **`68,5%`** năm **báo động kép (vừa tốt vừa xấu)**; **`100,0%`** thập kỷ có dấu hiệu `năm hạn`.
   - **Phân rã `SVD` (tách trục thông tin chính) & *Đạo Tạng 1445*:** Trục chính bảng `Điều hầu` (`Rank-1 = 70,56%`, `p = 0,029149`) tách rạch ròi **`Thủy (-0,7102)` ↔ `Hỏa (+0,653)`**; `abs(cos v1) = 0,6314` so với *Cùng Thông Bảo Giám*.
3. **Bác bỏ 4 giả thuyết mở Chặng 1 (`TN6`, `hiệu chỉnh đa giả thuyết M = 6`, `α = 0,001667`):**
   - `5/6` phép kiểm **`BÁC BỎ`** (`H2` chuyển giao `>= 85%` tụt điểm trên cả SVH `61` lẫn TTT `86`, `kiểm chéo từng mẫu độ phân biệt ROC = 0,541`; `H1` bộ định tuyến `12-path` vùng yếu `< 40%` đoán ngược `độ phân biệt ROC = 0,3586`; `H3` Điều hầu trên `277` lá thường đạt `54,84%` vs `54,88%`, **`p = 1,0`**).
   - **Bất ngờ duy nhất (trong văn của 1 tác giả *Trích Thiên Tủy*):** Sau kiểm soát biến nhiễu phân tầng `Mantel-Haenszel`, **`Nguyệt lệnh × Xung` trên vận đơn chi (`n = 283`)** vẫn đạt `6/33` (**`18,18%`**) vs `128/250` (**`51,2%`**), **`tỷ số chênh hiệu chỉnh = 0,24`**, **`p hiệu chỉnh (×6) = 0,0015 < 0,01`**. (Cần kiểm chứng trên tác giả thứ hai trước khi coi là quy luật chung).
4. **Kiểm định mù đôi bài kiểm định lịch sử ngoài đời thực trên `40` danh nhân lịch sử công khai đã mất (`TN7`):**
   - **`0/6` phép thử vượt ngưỡng `hiệu chỉnh đa giả thuyết < 0,01` — TẤT CẢ `p hiệu chỉnh (×6) = 1,0`!** (Cả năm thành tựu lẫn biến cố, tập có giờ sinh ghi chép `n = 31`, tráo lá `40×40`, và dự đoán nghề `văn nghệ` vs `quân/chính/khoa`).

---

## `TN4` — Độ Mong Manh Đầu Vào, Sụp Đổ Im Lặng & Pháp Y Giải Ngược Tứ Trụ

### 4.1. `VN (UTC+7)` vs `Trung Quốc (UTC+8)` (`1900–2050`, `1.323.648` mốc `JPL DE440s`)

| Kịch bản so sánh | Lệch Trụ Năm | Lệch Trụ Tháng | Lệch Trụ Ngày | Lệch Trụ Giờ | Lệch `>= 1` trụ |
|---|---:|---:|---:|---:|---:|
| **Cùng thời điểm vật lý `UTC`** (`giờ Tý sớm 23:00`) | `0,0%` | `0,0%` | **`4,1667%`** | **`50,0%`** | **`50,0%`** |
| **Cùng chuỗi giờ ghi trên giấy** (`UTC+7` vs `UTC+8`) | `0,0114%` | `0,1369%` | `0,0%` | `0,0%` | — |

Trên mẫu `4.000` thời điểm (kịch bản cùng `UTC`): **`8,8%` lật Vượng↔Nhược**, **`8,88%` đổi Cách cục**, **`19,57%` đổi hành Dụng thần** chỉ do lệch `1` múi giờ.

### 4.2. Giờ đồng hồ lịch sử `1943–1975` & Giờ Mặt Trời thật (`12.000` mẫu/kỷ nguyên)

| Địa phương | Kỷ nguyên `1943–1975` (đổi giờ + Mặt Trời) | Đối chứng `1976–2025` (chỉ Mặt Trời) |
|---|---:|---:|
| **TP.HCM** (`106,70°E`, miền Nam) | **`38,27%`** (Giờ `38,23%`, Ngày `3,16%`, Tháng `0,12%`) | `7,17%` (Giờ `7,17%`, Ngày `0,57%`) |
| **Đà Nẵng** (`108,22°E`, miền Nam) | **`34,87%`** (Giờ `34,82%`, Ngày `2,88%`, Tháng `0,12%`) | **`10,76%`** (Giờ `10,76%`, Ngày `0,91%`) |
| **Điện Biên** (`103,02°E`, miền Bắc) | `23,58%` (Giờ `23,57%`, Ngày `1,91%`, Tháng `0,03%`) | `8,88%` (Giờ `8,88%`, Ngày `0,8%`) |
| **Hà Nội** (`105,85°E`, miền Bắc) | `19,47%` (Giờ `19,46%`, Ngày `1,57%`, Tháng `0,03%`) | `6,49%` (Giờ `6,49%`, Ngày `0,5%`) |

Tác động lõi trên `1.500` lá TP.HCM (`1943–1975`): **`7,47%` lật Vượng↔Nhược** và **`16,8%` đổi hành Dụng thần**.

### 4.3. Sụp đổ im lặng (`+1` canh giờ = `+2h`, `1.200` lá) & Hai lối đếm Tuổi Khởi Đại Vận

- Khi lệch `+2h`: **`9,75%` lật Trụ Ngày**, **`21,83%` lật Vượng↔Nhược**, **`19,67%` đổi Cách cục**, **`49,0%` đổi Dụng thần**, `2,75%` đổi tuổi khởi vận, `0,17%` đổi trụ Đại vận tuổi 35.
- Độ tương đồng `Jaccard` (số mục chung chia tổng số mục) tụt còn **`0,6526`** (`Thần sát`) và **`0,5013`** (`Sổ Đời Sống`). Dù sai lệch lớn, **lá sai vẫn xuất bản bình thường `28,61` câu Sổ Đời Sống và `11,38` Thần sát**.
- **Hai lối đếm Tuổi Khởi Đại Vận của cùng tài liệu đối chiếu hiện đại:** trên `55` lá mẫu, đếm trọn giờ khớp **`37/55` (`67,27%`)**, đếm cả hai đầu khớp **`48/55` (`87,27%`)**; trên `1.200` lá lịch thật, **`30,92%`** lá bị lệch `1` tuổi giữa hai lối.

### 4.4. Pháp y giải ngược ngày sinh bộ *Trích Thiên Tủy* (`sxtwl`)

| Cửa sổ lịch sử | Bộ 3 trụ `(Năm, Tháng, Ngày)` lặp `>= 2` lần | Phân phối nghiệm `219` lá (`0 / 1 / 2 / 3 / 4+`) | Đa nghiệm (`>= 2` ngày) `219` lá | Đa nghiệm `86` lá Dụng thần |
|---|---:|---:|---:|---:|
| **`1735–1835`** (`36.889` ngày) | `7.829 / 29.060` (**`26,94%`**) | `44 / 103 / 72 / 0 / 0` | **`32,88%`** | `24,42%` |
| **`1725–1935`** (`77.065` ngày) | **`32.499 / 42.990` (`75,6%`)** | `1 / 51 / 159 / 8 / 0` | **`76,26%`** | **`69,77%`** |

Hệ quả phương pháp luận: tuyệt đối cấm gán bừa `1` ngày Dương lịch khi chỉ biết `4` trụ cổ mà chưa lọc nghiệm duy nhất hoặc neo thêm sử liệu!

---

## `TN5` — `Barnum` Tĩnh, `Barnum` Thời Gian (`120.000` Nhân-Năm), `SVD` & *Đạo Tạng 1445*

### 5.1. `Barnum` tĩnh trên `Sổ Đời Sống` (`1.200` lá = `600` nam + `600` nữ)
- Trung bình **`28,68` câu/lá** (`23,67` câu chính + `5,01` câu rộng `> 35%`).
- **`100,0%` lá số (`1.200/1.200`)** chứa đồng thời cả câu **khen** lẫn câu **dặn dè chừng**.
- Mâu thuẫn khen + dặn **ngay trong cùng một mục**: Hôn nhân **`68,92%`** (`99,58%` có câu), Tài vận **`46,5%`** (`100,0%` có câu), Bệnh tật **`17,92%`**, Quan vận **`6,08%`**, Tính cách `0,0%`.
- **`37,75%`** lá bật `cách đọc thứ hai` (thêm trung bình `0,89` câu).

### 5.2. `Barnum` thời gian trên `120.000` nhân-năm (`2.000` lá × `60` tuổi `15–74`)
- Phân phối `verdict` Lưu niên: `thuận` **`28,12%`**, `thuận nhẹ` **`19,85%`**, `thử thách` **`27,98%`**, `hỗn tạp` **`8,05%`**, `trung tính 15,99%`.
- Tần suất bật cờ hàng năm: `>= 1` dấu hiệu `số năm hạn` **`48,78%`** (cao nhất: `giao vận 20,0%`, `Dụng thần bị khắc 12,72%`, `năm bản mệnh 8,33%`, `nhập mộ 8,33%`, `phản/phục ngâm 5,0%`, `vận xung đề cương 4,86%`, `thiên khắc địa xung 3,33%`, `ngày xung khắc năm 3,33%`, `tuế vận cùng gặp 1,68%`); `Xung/Hình/Hại` **`67,82%`**; `Hợp/Tam hợp/Bán hợp` **`57,4%`**.
- **Hội chứng Báo động kép:** **`86,23%`** năm có cảnh báo xấu, **`81,03%`** năm có tín hiệu tốt, **`68,5%`** năm **vừa tốt vừa xấu cùng lúc**. Ở cấp thập kỷ (`12.000` thập kỷ): **`100,0%`** có `số năm hạn`, **`98,43%`** có năm `thử thách`, **`100,0%`** có báo động kép.
- Trên **`39.420`** nhân-năm có `cách đọc thứ hai`: **`85,45%`** đổi `verdict` và **`25,83%`** lật ngược **`thuận ↔ thử thách`**.

### 5.3. Phân rã `SVD` bảng `Điều hầu` & Pháp y *Chính Thống Đạo Tạng* (`1445 CE`)
- Ma trận `12 tháng × 5 hành` của bảng `Điều hầu`: phương sai **`Rank-1 = 70,56%`** (`p mô phỏng = 0,029149`), **`Rank-2 = 90,92%`** (`p mô phỏng = 0,016099`). Vector `v1` là trục nhiệt đối lập thuần túy: **`Thủy (-0,7102)` ↔ `Hỏa (+0,653)`**; vector `v2` tách **`Mộc (+0,8278)`**.
- So sánh `101` ô chung với *Cùng Thông Bảo Giám*: **`abs(cos v1) = 0,6314`**, **`|cos v2| = 0,681`** (tương đồng cấu trúc vừa–mạnh ở không gian `5` hành).
- **Pháp y *Chính Thống Đạo Tạng* (`1445 CE`, `163.423` ký tự):** Xuất hiện `9/20` thuật ngữ (`36` lượt: `流年=17`, `格局=9`, `日主=3`, `八字=2`, `用神=1`, `七殺=1`, `印綬=1`, `羊刃=1`, `大運=1`), nhưng **`0` lượt** với `四柱`, `正官`, `正財`, `偏財`, `食神`, `傷官`, `建祿`, `調候`.

---

## `TN6` — Kiểm Định Bác Bỏ `4` Giả Thuyết Mở Chặng 1 (`hiệu chỉnh đa giả thuyết M = 6`, `α = 0,001667`)

| Phép thử | Kết quả đo | `p` gốc (`MC 20.000`) | `p hiệu chỉnh (×6)` | Phán quyết |
|---|---|---:|---:|---|
| **`H2a` Chuyển giao lật pha `>= 85%` → `SVH 61` lá** | `R0 = 45,9%` (`28/61`) → `R2 = 42,62%` (`26/61`, `-3,28 pp`); `>= 85%` thuận thế `3/6` | `0,935903` | **`1,0`** | **`BÁC BỎ`** |
| **`H2b` Chuyển giao lật pha `>= 85%` → `TTT 86` lá** | `R0 = 38,37%` (`33/86`) → `R2 = 36,05%` (`31/86`, `-2,33 pp`); `>= 85%` thuận thế `2/3` | `1,0` | **`1,0`** | **`BÁC BỎ`** |
| **`H2c kiểm chéo từng mẫu Logistic` (`386` lời bình / `219` lá)** | `OOF độ phân biệt ROC = 0,541` (`1.000` hoán vị) | `0,048951` | **`0,293706`** | **`BÁC BỎ`** |
| **`H4 Nguyệt lệnh × Xung` (phân tầng `n = 283` vận đơn chi)** | `6/33` (**`18,18%`**) vs `128/250` (**`51,2%`**), **`tỷ số chênh hiệu chỉnh = 0,24`**, `obs−exp = -9,794` | **`0,00025`** | **`0,0015`** | **ỦNG HỘ (*1 tác giả*)** |
| **`H1` Bộ định tuyến `12-path` (`Phù Ức` + `Tòng Cách`)** | Toàn mẫu `386`: `54,15%` (`độ phân biệt ROC = 0,5664`, `38` lá Tòng); vùng yếu `< 40%` (`n=120`): **`43,33%` (`độ phân biệt ROC = 0,3586`)** | `0,035548` / `0,966152` | **`0,213288`** / **`1,0`** | **`BÁC BỎ`** |
| **`H3` Điều hầu trên `277` lá thường (`< 80%`, không đặc biệt)** | `34/62` (`54,84%`) vs `118/215` (`54,88%`), `diff = -0,0005` | `1,0` | **`1,0`** | **`BÁC BỎ`** |

*(Ghi nhận phụ kiểm soát nhiễu `TN6`: trên đủ `353` dòng có chi vận, `Nguyệt lệnh × Xung` là `18/48 = 37,5%` vs `168/305 = 55,08%`, `tỷ số chênh hiệu chỉnh = 0,518`, `p = 0,026499`. `Nguyệt lệnh × Hợp` đơn chi là `21/31 = 67,74%` vs `113/252 = 44,84%`, `tỷ số chênh hiệu chỉnh = 2,385`, `p = 0,010149`. `Nhật chi × Hại` vẫn ngược chiều lời răn cổ: `23/31 = 74,19%` vs `163/322 = 50,62%`, `tỷ số chênh hiệu chỉnh = 2,493`, `p = 0,022899`.)*

**Nhận xét khoa học trung thực về `Nguyệt lệnh × Xung`:** Đây là quy luật nội bộ **mạnh nhất** còn sống sót qua kiểm định phân tầng `Mantel-Haenszel` + `hiệu chỉnh đa giả thuyết M = 6` (`p hiệu chỉnh (×6) = 0,0015 < 0,01`) trong bộ lời bình của *Trích Thiên Tủy Xiển Vi* (`1` tác giả). Tuy nhiên, kết quả này **không** chứng minh được quy luật dự đoán đời thật (xem `TN7` bên dưới), và cần kiểm chéo trên một bộ lời bình của tác giả độc lập thứ hai.

---

## `TN7` — Kiểm Định Mù Đôi bài kiểm định lịch sử Trên `40` Danh Nhân Lịch Sử Công Khai Đã Mất

- **Tập mẫu tiền-đăng-ký:** `40` nhân vật công khai đã mất (sinh **`1749–1920`**, mất muộn nhất **`2014`**; `20 văn nghệ` + `20 quan chính khoa`; **`31`** nhân vật có giờ sinh ghi chép công khai). Chỉ so năm thành tựu (`năm thành tựu`) vs năm biến cố bất lợi (`năm biến cố`) trước khi qua đời.
- **Kết quả (`MC 20.000` hoán vị, `hiệu chỉnh đa giả thuyết M = 6`, `α = 0,001667`):** **`0/6` phép thử vượt ngưỡng!**

| Phép thử mù đôi bài kiểm định lịch sử | Cỡ mẫu | Kết quả đo | `p` gốc (1 phía) | `p hiệu chỉnh (×6)` | Phán quyết |
|---|---:|---|---:|---:|---|
| **`T1` Hiệu `peak − adverse` (`verdict`, TB `12` canh giờ)** | `40` | `mean = -0,21563` (`13+ / 20− / 7 hòa`) | `0,959652` | **`1,0`** | **`BÁC BỎ`** |
| **`T2` Hiệu `adverse − peak` (`số năm hạn`, TB `12` canh giờ)** | `40` | `mean = -0,25` (`12+ / 21− / 7 hòa`) | `0,871106` | **`1,0`** | **`BÁC BỎ`** |
| **`T3` Riêng tập có giờ sinh ghi chép (`verdict`)** | `31` | `mean = -0,32258` (`9+ / 14− / 8 hòa`) | `0,945103` | **`1,0`** | **`BÁC BỎ`** |
| **`T4` Tráo chéo lá Bát Tự `40×40` (đường chéo vs ngẫu nhiên)** | `40` | Đúng người `-0,21563` vs ngẫu nhiên `-0,00644 ± 0,11977` | `0,960902` | **`1,0`** | **`BÁC BỎ`** |
| **`T5a` Nghề nghiệp `hỏa/mộc` (`Phù ức`, tr. 26)** | `20/20` | `văn nghệ 40,0%` vs `quan chính khoa 51,67%` (`-11,67 pp`) | `0,870906` | **`1,0`** | **`BÁC BỎ`** |
| **`T5b` Nghề nghiệp `hỏa/mộc` (`Điều hầu`, tr. 26)** | `20/20` | `văn nghệ 45,0%` vs `quan chính khoa 35,0%` (`+10,0 pp`) | `0,362382` | **`1,0`** | **`BÁC BỎ`** |

*(Kiểm phụ `số năm hạn` trên `31` người có giờ sinh ghi chép: `mean = -0,09677`, `8+ / 10− / 13 hòa`, `p = 0,692965`.)*

### Phụ lục thực chứng: Cặp cùng ngày sinh lịch sử `1809-02-12` (Abraham Lincoln & Charles Darwin)
- Cả hai có chung `3` trụ: **`Kỷ Tỵ | Bính Dần | Kỷ Mùi`** (đã kiểm chéo `sxtwl`).
- Qua cả `12` canh giờ của ngày `1809-02-12`, máy đều gọi Vượng (`12/12`, `tỷ lệ phe mình` từ `56,9%` đến `84,0%`), `2` Cách cục (`Chính Quan`, `Chính Ấn`) và `2` Dụng thần (`mộc`, `kim`), nhưng hai quỹ đạo sự kiện thật khác hẳn nhau (Lincoln: `peak 1860 / adverse 1832`; Darwin: `peak 1859 / adverse 1851`).

---

## Đối Sánh Liên Viện: `Viện Bát Tự Thực Chứng` (Chặng 1–2) ↔ `Viện Tử Vi Thực Chứng` (`TN1–TN11`)

| Trục đối sánh | `Viện Bát Tự Thực Chứng` (Chặng 1–2) | `Viện Tử Vi Thực Chứng` (`TN1–TN11`) |
|---|---|---|
| **Không gian nền** | `518.400` bộ (`18,9837 bit`), méo `Kepler 2` (`1,06054×`) | `518.400` khe (`18,7286 bit` thực), méo `144` khuôn (`2,4286×`) |
| **Lệch `VN↔TQ` & `1943–1975`** | `UTC+7/8`: `50,0%` giờ, `4,1667%` ngày; TP.HCM `1943–1975`: **`38,27%`** | `VN/TQ`: `3,632%` ngày; TP.HCM `1943–1975`: `31,53%` |
| **Bẫy `Barnum` thời gian** | **`68,5%`** năm báo động kép; **`100,0%`** thập kỷ có `số năm hạn` | `71,77%` năm báo động kép; `100,0%` thập kỷ có cảnh báo |
| **Phả hệ *Đạo Tạng 1445*** | Có `9/20` thuật ngữ Bát Tự (`36` lượt, `流年=17`, `格局=9`) | `18/18` Phi Tinh, `0/8` chính tinh cốt lõi *Toàn Thư*, `0` Tứ Hóa |
| **Mâu thuẫn liên phái** | `Phù ức ↔ Điều hầu`: `26,45%` (`κ=0,0805`) | `Toàn Thư ↔ bản hiện đại đối chiếu`: `33,54%`–`36,42%` |
| **Kiểm định mù đôi bài kiểm định lịch sử** | **`0/6`** phép thử vượt `p hiệu chỉnh < 0,01` (tất cả `p hiệu chỉnh (×6) = 1,0`) | **`0/6`** phép thử vượt `p hiệu chỉnh < 0,01` |

---

## Bảng Phân Loại 3 Cột Tổng Hợp (Chặng 1 + Chặng 2)

| [1. Đã chứng minh chắc chắn] | [2. Giả thuyết mở (cần dữ liệu ngoài *Trích Thiên Tủy*)] | [3. Đã bị bác bỏ / Mê lầm / Ngụy khoa học cần bỏ] |
|---|---|---|
| Không gian `518.400` bộ (`18,9837 bit`); `JPL DE440s` khớp `sxtwl` (`max 58,55s`); `Kepler 2`: Hạ dài hơn Đông `5,3669` ngày (`1,06054×`). | **`Nguyệt lệnh × Xung` trên vận đơn chi** (`p hiệu chỉnh (×6) = 0,0015`, `tỷ số chênh hiệu chỉnh = 0,24` trong văn *Trích Thiên Tủy*): `H0`: trên tác giả độc lập thứ hai hoặc mẫu đời thật `N >= 300`, không giảm tỷ lệ khen (`p hiệu chỉnh < 0,01`). | Mốc cứng `80%` cực vượng & chuyển giao quy tắc `>= 85%` (`SVH 61`: `-3,28 pp`; `TTT 86`: `-2,33 pp`; `kiểm chéo từng mẫu độ phân biệt ROC = 0,541`, `p hiệu chỉnh (×6) = 0,2937`). |
| Độ mong manh đầu vào: `UTC+7/8` lệch `50,0%` trụ giờ (`4,1667%` ngày); `1943–1975` TP.HCM lệch **`38,27%`**; `+2h` đổi Dụng thần **`49,0%`** (`Jaccard` còn `0,5013`). | **Kiểm định mù đôi cỡ mẫu lớn `N >= 300` người thật ẩn danh:** `H0`: hiệu điểm `peak − adverse` và tần suất `số năm hạn` không thắng hoán vị ngẫu nhiên (`p hiệu chỉnh < 0,01`). | **Năng lực dự báo sự kiện lịch sử/nghề nghiệp (bài kiểm định lịch sử):** `0/6` phép thử đạt (`p hiệu chỉnh (×6) = 1,0` trên `40` danh nhân, `31` giờ ghi chép, tráo lá `40×40`). |
| `Barnum` tĩnh & thời gian: **`100,0%`** lá vừa khen vừa dặn; **`68,5%`** năm báo động kép; **`100,0%`** thập kỷ có `số năm hạn`; `17/39` Thần sát `>= 30%`. | — | **Phù ức tuyến tính (`52,07%`), bộ định tuyến `12-path` vùng yếu (`độ phân biệt ROC = 0,3586`), Điều hầu trên lá thường (`54,84%` vs `54,88%`, `p = 1,0`), `Nhật chi × Hại` là xấu (thực tế ngược `74,19%`).** |
| Phả hệ: `Điều hầu` khớp *Cùng Thông Bảo Giám* `96/101` (`abs(cos v1)=0,6314`), `SVD Rank-1 = 70,56%` tách trục `Thủy↔Hỏa`; *Đạo Tạng 1445* có `9/20` thuật ngữ Bát Tự. | — | Gán `1` ngày sinh duy nhất cho bộ 4 trụ cổ *Trích Thiên Tủy* (`76,26%` đa nghiệm trong `1725–1935`); tuyên bố `12.960.000` lá khác nhau; ẩn dụ năng lượng bí ẩn. |

---

## 5 Khuyến Nghị Kiến Trúc Tổng Hợp

1. **Cảnh báo biên giờ sinh & lịch sử `1943–1975` ngay trên giao diện:** Vì `+2h` làm `49,0%` đổi Dụng thần và TP.HCM `1943–1975` lệch `38,27%`, bắt buộc nhắc rõ "chưa lùi giờ đồng hồ / chưa đổi giờ Mặt Trời thật" và hiển thị song song hai khả năng khi sinh sát biên canh giờ.
2. **Hiển thị tần suất nền cạnh `số năm hạn` và `Sổ Đời Sống`:** Không để khách hiểu nhầm "năm hạn" là hiếm khi `48,78%` năm và **`100,0%` thập kỷ** đều bật cờ, **`68,5%`** năm báo động kép, và **`100,0%`** lá vừa khen vừa dặn.
3. **Ngừng dùng `nhóm quy tắc Phù Ức` / `nhóm quy tắc Tòng Cách` để khẳng định hướng tốt/xấu ở vùng lá yếu (`< 40%`):** Phép chấm mù cho `độ phân biệt ROC = 0,3586` (ngược dưới mức ngẫu nhiên `0,5`).
4. **Dán nhãn rõ "cấu trúc tham chiếu cổ thư" thay vì dự đoán:** bài kiểm định lịch sử đạt `0/6` (`p hiệu chỉnh (×6) = 1,0`) trên `40` danh nhân lịch sử và `Phù ức ↔ Điều hầu` chỉ trùng `26,45%` (`κ = 0,0805`). Giữ đúng tinh thần đọc đồng dạng.
5. **Gắn cờ "từ 2 lối đếm" cho Tuổi Khởi Đại Vận & `cách đọc thứ hai`:** `30,92%` lá lệch `1` tuổi khởi vận giữa hai trang cùng bộ sách, và `25,83%` nhân-năm có `cách đọc thứ hai` lật ngược `thuận ↔ thử thách`.


# Chương 3 — Pháp Y Văn Bản, Thác Thông Tin & Tổng Kết 11 Thí Nghiệm

---

## Tóm tắt Điều hành (`≤ 30 giây`)

- **Không gian & cấu trúc toán học thật:** Bát Tự chứa đúng `518.400` bộ 8 chữ (`18,9837` bit lý thuyết; `18,6912` bit thực tế trên `657.444` canh giờ `1900–2049`). **Nạp Âm 60 Hoa Giáp** khớp 100% (`60/60`, `0` lỗi) một công thức modulo đóng và **song ánh 1-1** với `Ngũ Hành Cục` của Tử Vi. `Thai Nguyên` và `Cung Mệnh` có đúng **`0,0` bit** thông tin mới (thuần hàm xác định từ 4 trụ).
- **Nén thông tin & ảo giác cá nhân hóa:** Đi từ 4 trụ gốc (`18,6912` bit) xuống `Dụng thần` 5 hành (`2,3169` bit) làm **bốc hơi `87,604%` thông tin** (so mẫu `20.000` lá: `83,762%`). Trên cầu nối **Bát Tự Hà Lạc** (`1.500` lá), **`93,067%`** có ít nhất 1 trong 3 nhãn khen (`Hóa Công` / `Thiên Nguyên Khí` / `Địa Nguyên Khí`). Bộ ghép đôi tương hợp (`10.000` cặp) chấm **`55,93%`** là `"rất thuận"` / `"thuận"` so với chỉ **`7,44%`** `"thử thách"`, và lệch giờ nam `+2` tiếng làm lật nhãn **`17,7%`** cặp đôi.
- **Kẻ sống sót duy nhất của Chặng 2 đã bị giải phẫu:** `Nguyệt lệnh × Xung` từng sống sót ở nhóm đơn chi (`6/33 = 18,18%` tốt so với `128/250 = 51,2%`, `Fisher p = 0,000331`). Khi soi sang nhóm đa chi (`n = 70`), tỷ lệ đảo chiều hẳn sang **`12/15 = 80,0%`** tốt so với `40/55 = 72,73%` (`p = 0,743811`); khi gộp cả `353` dòng còn `18/48 = 37,5%` vs `168/305 = 55,08%` (`p = 0,029052`), trong khi tỷ lệ tốt tổng thể giữa đơn chi và đa chi chênh tới **`47,35%` vs `74,286%`** (`Fisher p = 0,000052`). Đây là **tạo tác phân đoạn câu chuyện** (tác giả kể từng vận khi gặp biến cố, gộp nhiều vận khi đời yên ổn), **không phải** quy luật nhân quả.
- **Phán quyết kiểm mù đôi `100` danh nhân lịch sử (`TN11`, `50` văn nghệ / `50` quân chính-khoa học, mất `≤ 2014`):** **`0/6` phép thử vượt `hiệu chỉnh đa giả thuyết` (`α = 0,001667`)** — toàn bộ **`BÁC BỎ`**. Kể cả `M3` (`Nguyệt lệnh × Xung` ngoài đời thật: `Δ Đại Vận = +0,005`, `Δ Lưu Niên = 0,0`, `p hiệu chỉnh (×6) = 1,0`) và mô hình máy học **`M6 Ridge Hat Matrix kiểm chéo từng mẫu` 25 chiều** (`độ phân biệt ROC = 0,6212`, `p gốc = 0,022799`, `p hiệu chỉnh (×6) = 0,136793`).
- **Kết luận toàn sứ mệnh `TN1–TN11`:** Bát Tự là **một cấu trúc lịch pháp – khí hậu – văn học triết lý cổ đáng tôn trọng** (`0` bằng chứng dự báo tương lai hay phân biệt năng khiếu trên `100` cuộc đời thật đã khép lại).

---

## Phần 1 · `TN8` — Pháp y Văn bản & Bán kính Ảnh hưởng 6 Dị biệt Trường phái

### 1.1 `TN8a` — Công thức đóng Nạp Âm `60/60`, song ánh Cục Tử Vi & `0` bit của trụ phụ
- **Công thức vòng đóng:** đặt `vòng Nạp Âm = ('kim', 'thủy', 'hỏa', 'thổ', 'mộc')`, với chỉ số thiên can `c` (`0..9`) và địa chi `z` (`0..11`) thỏa `(c - z) % 2 == 0`:
  `hành nạp âm = vòng Nạp Âm[(⌊c/2⌋ + (⌊z/2⌋ mod 3)) mod 5]`
- Kiểm định cả **`60/60` cặp Hoa Giáp**: **`0` lỗi** so với `Nạp Âm của hàm lấy cung`, **`0` lỗi** so với `bảng Nạp Âm của bộ tương hợp`, mỗi hành chiếm đúng **`12` cặp**.
- **Song ánh 1-1 (`bijection` — ánh xạ hai chiều không trùng)** với `Ngũ Hành Cục` trong Tử Vi: `kim → 4 (Kim tứ cục)`, `thủy → 2 (Thủy nhị cục)`, `hỏa → 6 (Hỏa lục cục)`, `thổ → 5 (Thổ ngũ cục)`, `mộc → 3 (Mộc tam cục)`.
- **Entropy có điều kiện (`conditional entropy` — lượng thông tin mới còn lại khi đã biết 4 trụ gốc):** trên `10.000` lá thật (`9.937` bộ 4 trụ duy nhất), `Thai Nguyên` có `0` khóa mơ hồ (**`0,0` bit mới**) và `Cung Mệnh` có `0` khóa mơ hồ (**`0,0` bit mới**). Hai trụ này chỉ là cách viết lại toán học của chính 4 trụ sinh.
- **Tỷ lệ nền (`Base Rate` — xác suất tự nhiên gặp không cần xét tài giỏi) của 4 câu `lấy cung` trên `10.000` lá:**

| Câu điều kiện trong `lấy cung` | Đếm (`n = 10.000`) | Đo thật (`%`) | Khoảng tin cậy `95%` | Ghi trong mã (`%`) | Lệch (`pp`) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `Thai nguyên sinh mệnh` | `2.125` | **`21,25%`** | `20,459–22,063` | `21,8%` | `-0,55` |
| `Thai nguyên khắc mệnh` | `2.011` | **`20,11%`** | `19,336–20,907` | `19,3%` | `+0,81` |
| `quý nhân` | `2.982` | **`29,82%`** | `28,931–30,724` | `29,8%` | `+0,02` |
| `Cung mệnh xung` | `2.896` | **`28,96%`** | `28,079–29,857` | `31,3%` | `-2,34` |

### 1.2 `TN8b` — Thống kê lỗi in sách gốc & kiểm chéo 4 sách phục dựng
- **Tổng số lỗi/mâu thuẫn nội tại đã được mã hóa kiểm chứng trong mô-đun kiểm chứng Bát Tự:** **`40` mục lỗi in / sách lệch** (`bảng độ vượng (chỗ sách lệch) = 9`, `bảng cách cục (chỗ sách lệch) = 10`, `bảng cách cục đặc biệt (chỗ sách lệch) = 7`, `bảng Dụng thần (chỗ sách lệch) = 5`, `bảng thần sát (lỗi in) = 9`), cộng thêm **`9` sao đã gỡ bỏ** (`các sao đã gỡ bỏ`: Hồng Loan, Thiên Hỷ, Văn Khúc, Lưu Hà, Tang Môn, Điếu Khách, Bạch Hổ, Phục Ngâm, Phản Ngâm) ⇒ tổng **`49` điểm xử lý văn bản**.
- **Quét chỉ-đọc 4 sách phục dựng** (sau khi tách riêng dãy Đại vận tiến/lùi `±1`, dòng `> 4` cặp Can-Chi và câu liệt kê quy tắc để chỉ giữ **lá Tứ Trụ thật** vi phạm `60 Hoa Giáp`, `Ngũ Hổ Độn` hoặc `Ngũ Thử Độn`):

| Sách phục dựng (kho sách phục dựng) | Lá hợp lệ xuôi / ngược | Lá duy nhất | Bỏ qua ĐV/`>4` cặp | Bỏ qua luật / lặp | Dòng lỗi OCR thô | **Dòng lá sai lịch thật** |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `du-doan-tu-tru-thieu-vy-hoa` | `70 / 2` | `67` | `45` | `0 / 1` | `117` | **`11`** |
| `du-bao-theo-tu-binh` | `8 / 0` | `8` | `42` | `6 / 0` | `63` | **`0`** |
| `tu-xem-van-menh-theo-tu-tru` | `0 / 0` | `0` | `10` | `1 / 0` | `5` | **`0`** |
| `trich-thien-tuy-binh-chu-nham-thiet-tieu` | `344 / 1` | `339` | `470` | `2 / 8` | `63` | **`8`** |

  - Mẫu lỗi thật tiêu biểu ở học giả hiện đại: `L7330` (`Bính Dần | Tân Hợi | Giáp Thân | Kỷ Tỵ`, sai `Ngũ Hổ Độn`), `L11569` (sai cả `Ngũ Hổ` lẫn `Ngũ Thử`), `L15821/15958/15970/16422/17154` (chứa cặp không thuộc `60 Hoa Giáp`).
  - Mẫu lỗi thật tiêu biểu ở *Trích Thiên Tủy*: `L2448`, `L3781` (`#207`), `L3786` (`#208`) sai `60 Hoa Giáp`; `L5013` (`#287`), `L5734` (`#346`) sai `Ngũ Hổ Độn`; `L6251` (`#390`), `L7073`, `L7088` sai `Ngũ Thử Độn`.
- **Ma trận trùng lặp (đo bằng chỉ số `Jaccard` — giao chia hợp):**
  - `bộ 219 lá Trích Thiên Tủy` vs `bộ 61 lá mẫu đối chiếu`: giao **`0` lá** (`Jaccard = 0,0`) — hai kho lá hoàn toàn độc lập.
  - `bộ 219 lá Trích Thiên Tủy` vs `trich-thien-tuy-binh-chu-nham-thiet-tieu` (`339` lá trích được): giao **`143` lá** (`Jaccard = 0,34458`, độ chứa `mức trùng tối thiểu = 0,65297`).
  - Cụm **5-gram chữ Việt** (chuỗi 5 từ liên tiếp đo mức chép văn): *học giả hiện đại* giao với *Tự xem vận mệnh theo Tứ trụ* đạt `6.267` cụm (`mức trùng tối thiểu = 0,07932`), với *Dự báo theo Tử Bình* đạt `4.977` cụm (`mức trùng tối thiểu = 0,04207`); trong khi *Trích Thiên Tủy* hầu như tách biệt hoàn toàn với cả 3 sách hiện đại (`mức trùng tối thiểu` chỉ `0,00257–0,00668`).

### 1.3 `TN8c` — Bán kính ảnh hưởng khi lật 6 công tắc dị biệt (bảng dị biệt sách cổ, `10.000` lá thật: `5.000` nam / `5.000` nữ)

| Điểm bất đồng kinh điển (sách chuẩn vs sách khác) | Phạm vi ảnh hưởng | Mức đảo kết quả đo được |
| --- | ---: | --- |
| 1. **Trường Sinh can âm** (đi nghịch vs đi thuận như can dương) | `4.960` lá âm (`49,6%` tổng lá) | **`100,0%`** đổi nhãn cả 4 trụ; **`92,278%`** đổi điểm; **`38,286%`** lá âm (**`18,99%`** mọi lá) **đảo dấu hẳn `+ ↔ -`** |
| 2. **Thiên Ất can Canh** (`Dần/Ngọ` vs `Sửu/Mùi`) | `1.919` lá có Canh (`19,19%`) | **`57,895%`** lá Canh (**`11,11%`** mọi lá) đảo có/không; **`80,146%`** đổi tập trụ trúng |
| 3. **Bỏ Hình & Hại** (theo *Trích Thiên Tủy*) | Toàn bộ `10.000` lá | **`72,87%`** lá mất ít nhất 1 cặp (`Hình 55,5%`, `Hại 39,98%`) |
| 4. **Sao Cha** (`Thiên Tài` vs `Ấn`) | Toàn bộ `10.000` lá | **`29,42%`** đảo có/không trong lá; **`54,85%`** đảo lộ can |
| 5. **Sao Con lá nam** (`Quan Sát` vs `Thực Thương`) | `5.000` lá nam | **`8,96%`** đảo có/không; **`59,64%`** đảo lộ can |
| 6. **Sao Chồng lá nữ** (`Quan Sát` vs `Dụng thần`) | `5.000` lá nữ | **`63,7%`** **trật hẳn ngũ hành sao chồng**; `5,76%` đảo có/không |

> **Ý nghĩa thực tiễn:** Chỉ cần đổi bản dịch hoặc sách tham khảo, từ **`1/5` đến gần `3/4`** lá số bị lật kết luận cơ bản — chưa kể bất đồng nội tại giữa `Phù ức` và `Điều hầu` (`73,55%` không đồng thuận ở Chặng 1).

---

## Phần 2 · `TN9` — Thác Thông tin `Shannon`, `TF-IDF`, Cầu nối `Hà Lạc` & Kiểm toán Ghép đôi

### 2.1 `TN9a` — Thác `Shannon entropy` (`L0 → L4`, đo lượng thông tin theo đơn vị `bit`)
- Trên toàn bộ `657.444` canh giờ (`1900–2049`):
  - Trần lý thuyết đều trên `518.400` bộ: **`18,9837` bit**.
  - **`L0` (4 trụ gốc đầy đủ):** `450.835` trạng thái quan sát, **`18,6912` bit**.
  - **`L1` (`120` cặp Can ngày × Chi tháng):** `120` trạng thái, **`6,9065` bit** (rớt `11,7847` bit ngay tầng đầu).
- Trên mẫu `20.000` lá thật:
  - `L0 (mẫu)` (`19.806` duy nhất) = **`14,2683` bit** → `L3` (`5×2×10×5×5` cốt lõi, `498` trạng thái) = **`7,7878` bit** → `L2` (`DM×Tháng×Cách cục`, `222` trạng thái) = **`7,4677` bit** → `L1 (mẫu)` (`120`) = **`6,902` bit** → **`L4` (`5` hành Dụng thần)** = **`2,3169` bit**.
  - **Tổng thông tin mất từ `L0 (toàn bộ) → L4`: `87,604%`** (so trong mẫu `20.000`: **`83,762%`**).
  - **`NMI` (thông tin tương hỗ chuẩn hóa, `0` = độc lập, `1` = trùng khít):** `NMI(L1, L2) = 0,9606` (Cách cục hầu như chỉ lặp lại Can ngày × Tháng!), `NMI(L2, L4) = 0,0755`, `NMI(L3, L4) = 0,4586`.
- **Chữ ký nhị phân trên `3.000` lá thật (`1.500` nam / `1.500` nữ):** `39 Thần sát` tạo **`2.981/3.000`** chữ ký khác nhau (`11,5376` bit), `Sổ Đời Sống` (11 mục) tạo **`2.999/3.000`** chữ ký (`11,5501` bit, trung bình **`28,649`** câu/lá) — giải thích vì sao người đọc thấy *"lá số nào cũng riêng biệt cho mình"* dù thực chất chỉ là tổ hợp `Barnum` dày đặc.
- **Cầu nối `Bát Tự Hà Lạc` (`1.500` lá thật):**
  - Chỉ còn **`328` cặp quẻ Tiên–Hậu** (`8,0081` bit) và **`328` cặp Tiên–Nguyên Đường** (`8,0081` bit).
  - Tỷ lệ nền thực tế: `Hóa Công` **`64,6%`** (mã ghi `63%`), `Thiên Nguyên Khí` **`60,867%`** (mã `59%`), `Địa Nguyên Khí` **`62,333%`** (mã `63%`), `Phú Quý song toàn` (cả TNK & ĐNK) **`40,133%`** (mã `40%`), **ít nhất `1` trong `3` nhãn khen: `93,067%`**, không có gì chỉ **`6,933%`** (mã `8%`).
  - **Đối chiếu 3 danh sĩ đã mất (bộ hồ sơ danh sĩ cổ):** khớp **`3/3`** (`Tản Đà`: `Mông / Khiêm / Phục`; `Nguyễn Hiền Lê`: `Quán / Thái / Bác`; `Tô Hoài`: `Đại Quá / Tiểu Súc / Kiền`).

### 2.2 `TN9b` — Phân loại văn bản `TF-IDF kiểm chéo từng mẫu Nearest-Centroid` trên `249` câu `Sổ Đời Sống`
*(Kiểm chứng `kiểm chéo từng mẫu` — bỏ từng câu ra để đoán lại bằng trọng tâm từ vựng `TF-IDF`; kiểm tra xem lời sách khác biệt bằng nội dung chủ đề hay chỉ lặp từ khóa cố định)*

| Bài toán (`249` câu, `10.000` hoán vị) | Nền đa số | `kiểm chéo từng mẫu` độ đúng | `Macro-F1` | TB ngẫu nhiên | `p-value` |
| --- | ---: | ---: | ---: | ---: | ---: |
| 11 mục (`muc`) — nguyên văn (`622` từ) | `18,072%` | **`72,691%`** | `0,71527` | `11,061%` | `0,0001` |
| 11 mục (`muc`) — che từ khóa miền (`588` từ) | `18,072%` | **`59,036%`** | `0,52347` | `11,025%` | `0,0001` |
| 3 sắc thái (`khen/dan/ta`) — nguyên văn (`622` từ) | `40,161%` | **`70,683%`** | `0,69422` | `33,803%` | `0,0001` |
| 3 sắc thái (`khen/dan/ta`) — che từ khóa (`597` từ) | `40,161%` | **`65,462%`** | `0,64355` | `33,741%` | `0,0001` |

### 2.3 `TN9c` — Kiểm toán bộ ghép đôi tương hợp (`10.000` cặp nam–nữ ngẫu nhiên, `1943–2025`)
- **Phân phối điểm:** trung bình **`+1,9385`**, độ lệch chuẩn `2,4512`, `min = -6`, `median = 2,0`, `max = 11` (sai số phân rã tuyến tính tối đa = **`0,0`**).
- **Lệch ngọt (`Positivity Bias`):** `"rất thuận"` **`26,0%`** + `"thuận"` **`29,93%`** = **`55,93%`** cặp ngẫu nhiên được khen thuận, `"trung bình"` **`36,63%`**, và chỉ **`7,44%`** rơi vào `"thử thách"`.
- **Phân rã phương sai chính xác (`tỷ trọng phương sai chính xác`, tổng = `100%`):** `Cung Phối` (**`35,384%`**) · `Nạp Âm` (**`30,297%`**) · `Day Master` (**`19,884%`**) · `Kiểm tra cung phối` (`7,977%`) · `Ngũ Hành Dynamics` (`6,457%`).
- **Độ nhạy sai số giờ sinh:**
  - Lệch nam **`+2` tiếng** (`1.000` cặp): lật nhãn **`17,7%`**, chênh trung bình `|Δđiểm| = 0,534`, tương quan `r = 0,8983`.
  - Lệch múi giờ lịch sử **TP.HCM `1943–1975`** (`500` cặp, `486` cặp có ít nhất 1 bên nằm trong giai đoạn hiệu lực UTC+8): lật nhãn **`7,6%`**, `|Δđiểm| = 0,212`.

---

## Phần 3 · `TN10` — Phân rã Tạo tác Phân đoạn & 3 Quy tắc Phụ *Trích Thiên Tủy* (`hiệu chỉnh đa giả thuyết M = 5`, `α = 0,002`)

| Mã kiểm định | Nội dung & Cỡ mẫu | Con số chính | `p gốc` | `p hiệu chỉnh (×5)` | Phán quyết |
| --- | --- | --- | ---: | ---: | --- |
| **`P1`** | Tạo tác phân đoạn `Nguyệt lệnh × Xung` (đơn chi `n=283` vs đa chi `n=70`) | Đơn chi: `6/33` (**`18,18%`**) vs `128/250` (`51,2%`, `Δ=-33,018 pp`); Đa chi: `12/15` (**`80,0%`**) vs `40/55` (`72,73%`, `Δ=+7,273 pp`); Tương tác `Δ = -40,29 pp` | `0,015599` | `0,077996` | **`BÁC BỎ`** |
| **`P2`** | Kho sách độc lập ngoài TTT (*học giả hiện đại* + *Dự báo theo Tử Bình*) | `n = 9` ca có đủ ĐV + kết quả rõ (`0` ca Xung, `3/9` không Xung, `CI 95% = 12,06–64,58%`) | `1,0` | `1,0` | **`KHÔNG ĐỦ LỰC`** |
| **`H5`** | Cái đầu / Tiết cuốc (`199` dòng đủ 1 trụ vận; gộp `269`) | `199` dòng: `27/70` (`38,57%`) vs `70/129` (`54,26%`), `tỷ số chênh Mantel–Haenszel = 0,5194` (`269` dòng: `48/99` vs `101/170`, `p = 0,099145`) | `0,039148` | `0,19574` | **`BÁC BỎ`** |
| **`H6`** | Chữ bị chặn (`chữ bị chặn`, `199` dòng) | Tốt bị chặn: `38/88` (`43,18%`) vs Xấu bị chặn: `8/32` (**`25,0%`**, *ngược kỳ vọng!*) | `0,092945` | `0,464727` | **`BÁC BỎ`** |
| **`H7`** | Sức Dụng thần (`sức Dụng thần`, `190` dòng / `143` lá, hoán vị theo cụm lá) | `r = +0,2552` (`mạnh và sạch`: `32/46 = 69,57%` vs `72/144 = 50,0%`) | `0,00215` | `0,010749` | **`BÁC BỎ`** |

> **Giải mã sâu kẻ sống sót duy nhất của Chặng 2 (`P1`):** Khi gộp trọn `353` dòng có chi Đại vận (`283 + 70`), tỷ lệ tốt của `Nguyệt lệnh × Xung` là `18/48 = 37,5%` vs `168/305 = 55,08%` (`Δ = -17,582 pp`, `Fisher p = 0,029052` — trượt ngưỡng `hiệu chỉnh đa giả thuyết`). Quan trọng hơn, **tỷ lệ bình tốt tổng thể của dòng đơn chi chỉ là `134/283 = 47,35%` nhưng ở dòng đa chi vọt lên `52/70 = 74,286%` (`Fisher p = 0,000052`)**. Đó là dấu vân tay rõ ràng của **thiên lệch cách kể chuyện**: lúc gặp vận xấu/xung, cổ nhân tách riêng từng vận để bình chi tiết; lúc đời thuận buồm xuôi gió, họ gộp 2–3 vận làm một câu (`67` dòng `2` chi, `3` dòng `3` chi), khiến nhóm đa chi mang `80,0%` kết cục tốt ngay cả khi có xung Nguyệt lệnh.

---

## Phần 4 · `TN11` — Kiểm định Mù đôi `100` Danh nhân Lịch sử (`hiệu chỉnh đa giả thuyết M = 6`, `α = 0,001667`)

Mở rộng nguyên vẹn **`40` danh nhân Chặng 2** (giữ nguyên byte-for-byte) cộng thêm **`60` danh nhân mới** (`30` văn nghệ + `30` quân chính/khoa học; **tất cả đã mất `≤ 2014`**, không trùng ID, tuổi đỉnh/biến cố đều nằm trong `[17, tuổi mất)`). Kết quả trung bình qua `12` canh giờ:

| Mã | Phép thử bác bỏ (`MC = 20.000`) | Số đo thực nghiệm | `p gốc` | `p hiệu chỉnh (×6)` | Phán quyết |
| --- | --- | --- | ---: | ---: | --- |
| **`M1`** | Nội cá nhân: điểm `Dụng/Kỵ` năm đỉnh vs năm biến cố | `Δ = -0,12292` (*hơi ngược chiều!*) | `0,107645` | `0,64587` | **`BÁC BỎ`** |
| **`M2`** | Nội cá nhân: số dấu hiệu `số năm hạn` năm biến cố vs năm đỉnh | `Δ = -0,1275` (*ngược chiều!*) | `0,304085` | `1,0` | **`BÁC BỎ`** |
| **`M3`** | **Ngoài đời thật:** `Nguyệt lệnh × Xung` (Đại vận & Lưu niên) | `Δ ĐV = +0,005` (`p=0,911104`); `Δ LN = 0,0` (`p=1,0`) | `0,979951` | `1,0` | **`BÁC BỎ`** |
| **`M4`** | Hoán đổi chéo `100×100` lá số (đường chéo thật vs lệch người) | Thật `-0,12292` vs Lệch `-0,0008` | `0,958752` | `1,0` | **`BÁC BỎ`** |
| **`M5`** | Nghề văn nghệ vs quân chính/khoa học có tỷ lệ `Hỏa/Mộc` cao hơn | `Phù ức`: `0,4567` vs `0,3833`; `Điều hầu`: `0,4783` vs `0,4617` | `0,574971` | `1,0` | **`BÁC BỎ`** |
| **`M6`** | Máy học `Ridge Hat Matrix kiểm chéo từng mẫu` 25 chiều (`λ = 10,0`) đoán lĩnh vực | `acc = 62,0%`, **`độ phân biệt ROC = 0,6212`** (nền hoán vị `TB = 0,461`, `p95 = 0,5956`) | `0,022799` | `0,136793` | **`BÁC BỎ`** |

*(Ghi chú minh bạch kỹ thuật: công thức đóng `Ridge Hat Matrix kiểm chéo từng mẫu` được kiểm tra đối chiếu trực tiếp với vòng lặp rời từng người 100 lần cho sai số tuyệt đối **`0,0`** cả về `accuracy` lẫn `độ phân biệt ROC`. Dù `M6` đạt `p gốc = 0,0228`, sau `hiệu chỉnh đa giả thuyết` 6 phép thử `p hiệu chỉnh (×6) = 0,1368` — vẫn **không** vượt chuẩn bác bỏ, và có thể bị nhiễu bởi phân bố thập kỷ/thế kỷ sinh giữa nhóm nhạc sĩ–văn hào thế kỷ 19 và chính khách–nhà khoa học thế kỷ 18–20.)*

---

## Phần 5 · So sánh Hiệp đồng Liên Viện (`🔥 Viện Bát Tự Thực Chứng` vs `🔮 Viện Tử Vi Thực Chứng`)

| Trục kiểm định | `🔥 Viện Bát Tự (Viện Bát Tự Thực Chứng)` | `🔮 Viện Tử Vi (Viện Tử Vi Thực Chứng)` | Điểm giao thoa / Bài học chung |
| --- | --- | --- | --- |
| **Không gian trạng thái** | `518.400` bộ 8 chữ (`18,98` bit); thiếu `67.565` bộ (`13,03%`) trong `150` năm | `518.400` lá âm lịch *(hội tụ cùng bậc lớn từ ràng buộc lịch pháp)* | Không phải hàng chục triệu khả năng tự do |
| **Cầu nối toán học** | Nạp Âm `60/60` theo vòng mod `5` | `Ngũ Hành Cục` (`2, 3, 4, 5, 6`) | **Song ánh 1-1 hoàn hảo** (`kim↔4, thủy↔2, hỏa↔6, thổ↔5, mộc↔3`) |
| **Thiên văn & khí hậu** | `Kepler 2`: Hạ/Đông `1,0605×` (`p = 3,83e-70`); `SVD Rank-1` Điều hầu `70,56%` | Âm lịch + tháng nhuận (giãn nở mùa) | Cả hai hệ đều mang dấu vết vật lý thiên văn trong lịch pháp |
| **Ảo giác `Barnum` & độ mỏng manh** | `17/39` Thần sát `≥ 30%`; `93,07%` Hà Lạc có nhãn khen; `+2h` lật `49%` Dụng thần | Mật độ sao/lời bình dày đặc, nhạy ranh giờ Tý/tháng nhuận | Dễ tạo cảm giác "đúng với mình" dù không có lực phân biệt |
| **Dự báo đời thật (kiểm mù)** | **`0/6`** (`n=40`, Chặng 2) và **`0/6`** (`n=100`, Chặng 3) — **toàn bộ `BÁC BỎ`** | Kết quả bác bỏ tương đồng khi kiểm mù có `hiệu chỉnh đa giả thuyết` | **Không dùng làm công cụ đoán vận / định mệnh** |

---

## Phần 6 · Bảng Tổng kết 3 Cột Toàn Sứ mệnh `TN1–TN11`

| [1] Đã chứng minh chắc chắn (Toán học · Thiên văn · Văn bản) | [2] Chưa đủ lực thống kê / Giới hạn dữ liệu mở | [3] Đã **`BÁC BỎ`** thực nghiệm / Ảo giác `Barnum` & Tạo tác |
| --- | --- | --- |
| **`TN1`:** Không gian thật đúng `518.400` bộ; `Kepler 2` kéo dài mùa Hạ gấp `1,06047×` mùa Đông (`p=3,83e-70`); `1900–2049` vắng `67.565` bộ (`13,0334%`). | **`TN10 P2`:** Kho sách độc lập ngoài TTT (*học giả hiện đại* + *Dự báo theo Tử Bình*) mới trích tự động được `n = 9` ca có ĐV + kết quả rõ (`0` ca Xung) — **chưa đủ lực kiểm định**. | **`TN3` & `TN6`:** `H1` Phù ức tuyến tính (`52,07%`), `H2` ngưỡng cực vượng `80%→85%` (hụt khi chuyển tác giả `-3,28 pp` SVH, `-2,33 pp` TTT), `H3` Điều hầu sạch (`54,84%` vs `54,88%`), `H1` 12 nhánh vùng yếu (`độ phân biệt ROC=0,3586`). |
| **`TN2`:** `Tàng Can` khớp `12/12` Tam Mệnh; `Phù ức` vs `Điều hầu` chỉ đồng thuận `26,45%` (`κ=0,0805`). | **`TN10 H7` (`Sức Dụng thần`):** `r = +0,2552`, `p gốc = 0,00215`, `p hiệu chỉnh (×5) = 0,010749` (sát ngưỡng `0,01`, mới trên 1 tác giả TTT — cần mẫu độc lập khác để kiểm chứng lại nếu muốn). | **`TN10 P1`:** Kẻ sống sót duy nhất Chặng 2 (`Nguyệt lệnh × Xung` đơn chi `18,18%`) **đảo chiều sang `80,0%` tốt** ở đa chi; gộp `353` dòng trượt `hiệu chỉnh đa giả thuyết`; tỷ lệ tốt đơn chi `47,35%` vs đa chi `74,286%` (`p=0,000052`) ⇒ **tạo tác phân đoạn câu chuyện**. |
| **`TN4` & `TN8c`:** Độ mong manh khổng lồ — lệch `+2h` lật `49,0%` Dụng thần và `17,7%` nhãn ghép đôi; lật 6 dị biệt sách làm đảo `18,99%` dấu Trường Sinh và `63,7%` hành sao chồng. | **`TN11 M6` (`Ridge 25D`):** `độ phân biệt ROC = 0,6212` (`p gốc = 0,0228`, `p hiệu chỉnh (×6) = 0,1368`) — trượt `hiệu chỉnh đa giả thuyết` nhưng đáng lưu ý kiểm soát **nhiễu thế kỷ sinh** nếu nghiên cứu lịch sử xã hội học sau này. | **`TN10 H5/H6`:** Cái đầu/Tiết cuốc (`p hiệu chỉnh (×5) = 0,19574`) và Chữ bị chặn (`p hiệu chỉnh (×5) = 0,464727`, ngược chiều) — **`BÁC BỎ`**. |
| **`TN5`:** `SVD Rank-1` bảng Điều hầu đạt `70,56%` (trục nhiệt Thủy `-0,71 ↔ Hỏa +0,65`); *Đạo Tạng 1445* có `9/20` thuật ngữ Bát Tự (`36` lần). | **Dữ liệu giờ sinh chính xác ngoài đời:** Bộ `100` danh nhân dùng trung bình `12` canh giờ vì giờ sinh lịch sử hiếm ghi chính xác đến phút (làm giảm nhẹ lực thống kê trụ Giờ, nhưng **không** cứu được trụ Năm–Tháng–Ngày). | **`TN7` (`n=40`) & `TN11` (`n=100`):** **`0/6`** và **`0/6`** phép thử vượt `hiệu chỉnh đa giả thuyết` trên đời thật (`M1–M6` đều `BÁC BỎ`, kể cả `M3 Nguyệt lệnh × Xung Δ ĐV=+0,005, Δ LN=0,0, p hiệu chỉnh (×6)=1,0`). |
| **`TN8a/b`:** Nạp Âm `60/60` công thức đóng song ánh Cục Tử Vi; `Thai Nguyên`/`Cung Mệnh` = `0,0` bit mới; `40` lỗi in/sách lệch + `9` sao gỡ bỏ; `11` lỗi lá thật ở SVH & `8` lỗi ở TTT; `3/3` danh sĩ Hà Lạc khớp. | — | **Ảo giác `Barnum` & lệch ngọt:** `17/39` Thần sát `≥ 30%`, `93,067%` Hà Lạc có nhãn khen, `55,93%` cặp hàm tương hợp được khen thuận vs `7,44%` thử thách. |
| **`TN9a/b`:** Thác `Shannon` mất **`87,604%`** bit từ `L0 → L4`; `39` Thần sát / `Sổ Đời Sống` tạo chữ ký gần duy nhất (`11,55` bit); `TF-IDF` phân biệt chủ đề `Sổ Đời Sống` rõ (`72,69%` raw / `59,04%` masked). | — | — |

### Khuyến nghị thực dụng cho `YI-Chronos` (`kinhdich.online`)
1. **Giữ định vị đúng nguyên tắc đọc đồng dạng & khung liên viện chuẩn học thuật trích dẫn minh bạch (nguyên tắc học thuật):** không dùng Bát Tự & Hà Lạc để phán định số phận cứng, mà trình bày như **“kinh nghiệm cổ nhân có xác suất”** — trích dẫn đầy đủ **tác giả, sách, quyển, trang** một cách tôn trọng đối với mọi nhận định chưa chứng minh được là sai.
2. **Hiển thị minh bạch xác suất nền, lực thống kê & độ bất định:** cạnh mỗi nhãn `Thần sát`, `lấy cung`, `Hà Lạc` và bộ tính tương hợp, luôn ghi kèm tỷ lệ nền (ví dụ `93,1%` lá có ít nhất 1 trong 3 nhãn khen Hà Lạc; `55,9%` cặp ngẫu nhiên được chấm thuận) và cảnh báo nhảy kết luận khi lệch giờ sinh hoặc đổi trường phái. Đồng thời ghi rõ giới hạn lực thống kê (`statistical power`): ở `N = 100` (`50/50`, `SE0 = 0,0580`, `hiệu chỉnh đa giả thuyết α = 0,001667` hai phía, lực `80%`), `TN11` đủ bác bỏ tiên tri cứng (**`độ phân biệt ROC ≥ 0,7313`**), còn tín hiệu xác suất vừa phải (`độ phân biệt ROC = 0,55–0,65`) cần **`N ≈ 236–2.119`** (nên không dùng `TN11` để phủ nhận sạch hay cắt bỏ trích dẫn của tiền nhân).
3. **Sửa lỗi đầu vào trước khi luận:** bắt buộc chuẩn hóa múi giờ lịch sử (`1943–1975` miền Nam UTC+8) và đính chính các dòng lá sai lịch trong kho tài liệu phục dựng (`11` dòng ở SVH, `8` dòng ở TTT).

---

*Báo cáo khép lại trọn vẹn sứ mệnh 11 thí nghiệm (`TN1–TN11`) của `🔥 Viện Bát Tự Thực Chứng`.*


# Chương 4 — Kiểm Mù Tìm Giờ Sinh & Lời Bất Biến 12 Canh

> **Viện nghiên cứu:** `🔥 Viện Bát Tự Thực Chứng`
> **Khung học thuật:** chuẩn học thuật trích dẫn minh bạch (*"kinh nghiệm cổ nhân có xác suất, trích dẫn đầy đủ và tôn trọng tác giả"*) & nguyên tắc đọc đồng dạng (không phán sinh tử cá nhân; `100%` nhân vật lịch sử đã mất `<= 2015`).

---

## Tóm tắt điều hành (đọc <= 30 giây)

| Thí nghiệm | Câu hỏi kiểm chứng | Kết quả định lượng | Kết luận thực chứng |
|:--- |:--- |:--- |:--- |
| **`TN12A`** | Nếu người dùng trả lời khớp 100% theo sách (`Oracle`), bộ đối chiếu giờ sinh tách được giờ sinh không? | `khong`: `Top-1 = 92.00%`, `Top-2 = 100.00%`, `ECE = 0.6232` (`488/500 = 97.60%` ngày có cặp giờ đồng nhất đáp án) · `gan`: `Top-1 = 99.80%`, `ECE = 0.1267` | **HỆ SỐ ĐỘ DỐC = 0.21 QUÁ NHẠT Ở `khong`**: xác suất trung bình chỉ `29.68%` dù thực trúng `92.00%` (thiếu tự tin khi `Oracle` trả lời đủ `12.57` câu) |
| **`TN12B`** | Kiểm mù bộ đối chiếu giờ sinh trên **`N = 36` danh nhân lịch sử đã mất (`<= 2015`)** có giờ sinh ghi chép rõ | `khong`: `5/36 = 13.89%` (ngẫu nhiên `7.69%`, `MC p = 0.13944`) · `luc`: `18/36 = 50.00%` (ngẫu nhiên `32.64%`, `MC p = 0.02185`, trượt `đa giả thuyết = 0.00333`) · `gan`: `20/36 = 55.56%` (ngẫu nhiên `46.30%`, `MC p = 0.16884`) | **CHƯA BÁC BỎ `H0`**: khi chỉ dùng dữ kiện tiểu sử khách quan (`ngôi thứ gia đình`, `biên độ vận tốt–xấu`), tín hiệu ở `luc` nhích nhẹ danh nghĩa (`p = 0.02185`) nhưng **chưa qua `hiệu chỉnh đa giả thuyết`** |
| **`TN12C`** | Cộng thêm `Bát Tự lưu niên` hoặc `Hà Lạc vận năm` vào bộ đối chiếu giờ sinh có tăng độ chính xác không? | `chỉ Tử Vi`: **`5/36 = 13.89%` (`MRR = 0.3103`, `LL = 2.5166`)** vs `+Bát Tự`: `3/36 = 8.33%` (`MRR = 0.2615`) vs `+Hà Lạc`: `3/36 = 8.33%` (`MRR = 0.2804`) vs `cả 3`: `4/36 = 11.11%` (`MRR = 0.2825`) | **BÁC BỎ VIỆC GHÉP ĐA TRƯỜNG PHÁI VÀO bộ đối chiếu giờ sinh**: Bát Tự và Hà Lạc riêng lẻ chỉ đạt `2/36 = 5.56%` (thấp hơn đoán mò `7.69%`), ghép vào chỉ thêm nhiễu! |
| **`TN13`** | Nếu không nhớ giờ sinh mà mặc định `12:00 Ngọ` trên **`39.000` lá thật (`3.000` ngày × `13` khe)** thì sai bao nhiêu? | **Sai số `12:00 Ngọ` (12 khe `00:30–22:00`):** `Dụng thần` **`50.06%`** · `Bệnh–Thuốc` **`35.85%`** · `Vượng/Nhược` **`24.71%`** · `Hà Lạc Tiên Thiên` **`89.80%`** · `Hậu Thiên` **`90.67%`** | **CẤM GIẢ ĐỊNH `12:00 Ngọ`**: chỉ có **`5` lớp nền + `Điều hầu` (`98.83%`) + `3/39 Thần sát` + `32/249 Sổ Đời Sống`** đủ bất biến để hiện chắc chắn khi thiếu giờ sinh |

---

## 1. `TN12A` — Giải phẫu lý thuyết thông tin & hiệu chuẩn của bộ đối chiếu giờ sinh

Chạy mô phỏng `Oracle` (người trả lời giả định khớp 100% với quy tắc sách) và `Noisy Respondent` (người trả lời có tỷ lệ nhầm lẫn tự nhận thức) trên **`500` ngày sinh ngẫu nhiên (`1930–1995`)** với `biến năm âm hiện tại = 2026`.

- **Cấu trúc câu hỏi:** trung bình **`12.57` câu** ở chế độ `khong` (`13` khe ứng viên do giờ Tý bị nửa đêm cắt đôi thành `00:30` và `23:30`).
- **Điểm mù cấu trúc (cặp giờ đồng nhất vector đáp án):** **`488 / 39000` cặp (`1.251%`)**, xuất hiện trên **`488 / 500` ngày (`97.60%`)** — tức gần như mọi ngày đều tồn tại đúng 1 cặp giờ mà bộ câu hỏi hiện tại không thể phân biệt tuyệt đối kể cả khi người dùng trả lời hoàn hảo.
- **Ngưỡng động cơ hiện hành:** `hệ số độ dốc = 0.21`, trần cứng `trần xác suất = 0.92`, `ngưỡng rõ ràng = 0.80`, `ngưỡng nghiêng = 0.65`.

### Bảng 1.1 — Hiệu năng `Oracle` theo 3 chế độ `prior` (giả định ban đầu về giờ sinh)

| Chế độ `prior` | Số ứng viên TB | `Top-1` | `Top-2` | `Top-3` | `MRR` (thứ hạng nghịch đảo TB) | `Brier` (`Top-1`) | `ECE` (sai số hiệu chuẩn) | Xác suất dự đoán TB |
|:--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `khong` (không biết gì) | `13.00` | `0.9200` | `1.0000` | `1.0000` | `0.9600` | `0.4554` | **`0.6232`** | `0.2968` |
| `luc` (nhớ buổi sinh) | `3.16` | `0.9200` | `1.0000` | `1.0000` | `0.9600` | `0.0566` | `0.1175` | `0.8025` |
| `gan` (giấy tờ `±1h`) | `2.85` | `0.9980` | `0.9980` | `0.9980` | `0.9980` | `0.0191` | `0.1267` | `0.8713` |

### Bảng 1.2 — Độ suy giảm theo nhiễu tự nhận thức (chế độ `khong`)

| Mức nhiễu câu chủ quan | `Top-1` | `Top-2` | `Top-3` | `Brier` (`Top-1`) | `ECE` | Dự đoán TB | Nhãn mức tin cậy (`tiers`) |
|:--- | ---: | ---: | ---: | ---: | ---: | ---: |:--- |
| `0%` (`sai số 0%`) | `0.920` | `1.000` | `1.000` | `0.4554` | `0.6232` | `0.2968` | `chưa tách` (`500/500`) |
| `15%` (`sai số 15%`) | `0.802` | `0.960` | `0.978` | `0.4560` | `0.5595` | `0.2425` | `chưa tách` (`500/500`) |
| `30%` (`sai số 30%`) | `0.562` | `0.758` | `0.842` | `0.3626` | `0.3658` | `0.1962` | `chưa tách` (`500/500`) |
| `50%` (`sai số 50%`) | `0.236` | `0.408` | `0.530` | `0.1788` | `0.0747` | `0.1613` | `chưa tách` (`500/500`) |

> **Nhận xét kỹ thuật:** Ở chế độ `khong`, **`100%` (`500/500`) ca đều bị dán nhãn `"chưa tách"`** dù người dùng trả lời chuẩn `100%`! Nguyên nhân là hệ số softmax `hệ số độ dốc = 0.21` được tinh chỉnh cho `gan` (`2–3` khe giờ), khi mở rộng ra `13` khe thì khối xác suất bị dàn mỏng. Đây là thiết kế an toàn (chống phán quá chắc), nhưng giao diện nên giải thích rõ cho người dùng khi chọn *"Không biết gì"*.

---

## 2. `TN12B` & `TN12C` — Kiểm mù lịch sử (`N = 36`, đã mất `<= 2015`) & đối đầu đa trường phái

Để tránh thiên kiến hậu nghiệm (biết trước giờ sinh rồi điền tính cách vừa vặn), `TN12B` **chỉ điền dữ kiện tiểu sử khách quan kiểm chứng được**: `ngôi thứ gia đình` (con cả / con thứ theo phả hệ công khai) và `biên độ vận tốt–xấu` (đối chiếu `năm thành tựu` / `năm biến cố` không chồng lấp), đồng thời **ghim `biến năm âm hiện tại = giá trị nhỏ hơn giữa năm mất và năm sinh cộng 80`** để không hỏi đại vận sau khi nhân vật đã mất. Kiểm định `hiệu chỉnh đa giả thuyết M = 3` (`α hiệu chỉnh = 0.00333`, `MC = 20.000`).

| Chế độ `prior` | `n` | Khe TB | Câu có tín hiệu TB | Trúng khe `Top-1` (KTC Wilson 95%) | Ngẫu nhiên khe | Trúng Địa chi `Top-1` | `MRR` | `Log-Loss` (Đều) | `MC p` (`Top-1`) | `MC p` (`MRR`) | Qua `đa giả thuyết`? |
|:--- | ---: | ---: | ---: |:--- | ---: | ---: | ---: |:--- | ---: | ---: |:---: |
| `khong` | `36` | `13.00` | `1.86` | `5/36` (`13.89%`, `[6.08%–28.66%]`) | `7.69%` | `6/36` (`16.67%`) | `0.3103` | `2.5166` (`2.5649`) | `0.13944` | `0.06335` | ❌ |
| `luc` | `36` | `3.08` | `2.08` | `18/36` (`50.00%`, `[34.47%–65.53%]`) | `32.64%` | `20/36` (`55.56%`) | `0.6944` | `1.0845` (`1.1226`) | `0.02185` | `0.03040` | ❌ |
| `gan` | `36` | `2.22` | `2.11` | `20/36` (`55.56%`, `[39.58%–70.46%]`) | `46.30%` | `20/36` (`55.56%`) | `0.7546` | `0.7573` (`0.7833`) | `0.16884` | `0.22049` | ❌ |

> **Đọc trung thực:** Dù ở cả 3 chế độ, tỷ lệ trúng thực tế đều cao hơn xác suất đoán mò từ `+9.3` đến `+17.4` điểm phần trăm (`luc`: `50.00%` vs `32.64%`), **không chế độ nào vượt ngưỡng `hiệu chỉnh đa giả thuyết α = 0.00333`** trên `N = 36` với riêng 2 biến khách quan. Muốn kiểm định dứt khoát tín hiệu nhỏ ở `luc` cần mẫu lớn hơn (`N >= 150`) có giờ sinh hộ tịch và tiểu sử được mã hóa mù độc lập.

### Bảng 2.2 — Đối đầu đa trường phái (`TN12C`, chế độ `khong`, `N = 36`)

| Cấu hình mô hình | Trọng số `(TV, BT, HL)` | `Top-1` khe | `Top-3` khe | `Top-1` Địa chi | `MRR` | `Log-Loss` |
|:--- |:--- | ---: | ---: | ---: | ---: | ---: |
| **`chỉ Tử Vi`** (hiện hành) | `(1.00, 0.00, 0.00)` | **`5/36` (`13.89%`)** | **`33.33%`** | **`16.67%`** | **`0.3103`** | **`2.5166`** |
| `chỉ Bát Tự` | `(0.00, 0.50, 0.00)` | `2/36` (`5.56%`) | `13.89%` | `8.33%` | `0.1940` | `2.7258` |
| `chỉ Hà Lạc` | `(0.00, 0.00, 0.50)` | `2/36` (`5.56%`) | `19.44%` | `8.33%` | `0.2410` | `2.6397` |
| `Tử Vi + Bát Tự` | `(1.00, 0.35, 0.00)` | `3/36` (`8.33%`) | `27.78%` | `8.33%` | `0.2615` | `2.6123` |
| `Tử Vi + Hà Lạc` | `(1.00, 0.00, 0.35)` | `3/36` (`8.33%`) | `30.56%` | `11.11%` | `0.2804` | `2.5478` |
| `gộp cả 3 môn` | `(1.00, 0.25, 0.25)` | `4/36` (`11.11%`) | `25.00%` | `16.67%` | `0.2825` | `2.5886` |

**Quyết định kỹ thuật dứt khoát:** Giữ nguyên bộ đối chiếu giờ sinh thuần Tử Vi — **tuyệt đối KHÔNG ghép thêm điểm lưu niên Bát Tự hay quẻ năm Hà Lạc** vào bộ tìm giờ sinh, vì cả hai đều dưới mức ngẫu nhiên (`5.56%` < `7.69%`) và làm tụt `MRR` + tăng `Log-Loss`.

---

## 3. `TN13` — Lõi Bất Biến 12 Canh Giờ (`3.000` ngày × `13` khe = `39.000` lá thật, `1900–2049`)

Trong `3.000` ngày lấy mẫu phân tầng trên `150` năm lịch thiên văn `JPL DE440s`, có **`99` ngày (`3.30%`)** xảy ra giao tiết đổi Trụ Tháng ngay giữa ngày. Bảng dưới đo tỷ lệ bất biến tuyệt đối (`Exact Day-Invariance`), **sai số im lặng nếu mặc định `12:00 Ngọ`** (`Noon-12:00 Error`), và độ bất định `Shannon Entropy (bits)` cho cả **12 khe (`00:30–22:00`)** lẫn **13 khe (tính thêm `23:30` Tý đêm)**.

| Tầng đầu ra | Bất biến `12` khe | Sai số `12:00` (`12` khe) | Entropy `12` khe (bits) | Bất biến `13` khe | Sai số `12:00` (`13` khe) | Khuyến nghị hiển thị khi thiếu giờ |
|:--- | ---: | ---: | ---: | ---: | ---: |:--- |
| `Nạp Âm ngày` (Nạp Âm Ngày) | **`99.83%`** | `0.01%` | `0.001` | `51.13%` | `3.76%` | 🟢 Hiện chắc chắn (ghi chú mốc `23:00`) |
| `Nạp Âm năm` (Nạp Âm Năm) | **`99.73%`** | `0.08%` | `0.002` | **`99.73%`** | `0.08%` | 🟢 Hiện chắc chắn (lưu ý giao Lập Xuân) |
| `trụ ngày` (Trụ Ngày) | **`99.70%`** | `0.03%` | `0.001` | `1.47%` | `7.58%` | 🟢 Hiện chắc chắn nếu sinh trước `23:00` |
| `trụ năm` (Trụ Năm) | **`99.50%`** | `0.14%` | `0.004` | **`99.50%`** | `0.14%` | 🟢 Hiện chắc chắn (lưu ý giao Lập Xuân) |
| `hành đầu Điều hầu` (Điều hầu) | **`98.83%`** | `0.30%` | `0.009` | `43.27%` | `4.62%` | 🟢 Hiện chắc chắn nếu sinh trước `23:00` |
| `trụ tháng` (Trụ Tháng) | **`96.70%`** | `0.91%` | `0.026` | **`96.63%`** | `0.97%` | 🟢 Hiện kèm cảnh báo `3.30%` ngày giao tiết |
| `cực vượng (≥ 80%)` (`>= 80%`) | `69.70%` | `10.00%` | `0.202` | `64.70%` | `10.66%` | 🟡 Hiện phân phối xác suất theo `12` canh |
| `cách đặc biệt` (Cách đặc biệt) | `61.50%` | `10.95%` | `0.258` | `57.37%` | `11.33%` | 🟡 Hiện phân phối xác suất theo `12` canh |
| `cách cục chính` (Cách cục chính) | `50.67%` | `10.84%` | `0.302` | `0.73%` | `17.53%` | 🟡 Hiện phân phối xác suất theo `12` canh |
| `vượng/nhược (ngưỡng 40%)` (Vượng/Nhược) | `38.93%` | **`24.71%`** | `0.463` | `30.63%` | `26.33%` | 🔴 CẤM chốt đơn bằng `12:00 Ngọ` |
| `bậc Bệnh–Thuốc` (Bệnh–Thuốc) | `17.33%` | **`35.85%`** | `0.699` | `11.57%` | `36.76%` | 🔴 CẤM chốt đơn bằng `12:00 Ngọ` |
| `hành Dụng thần` (Dụng thần) | **`5.90%`** | **`50.06%`** | `1.204` | `3.50%` | `51.74%` | 🔴 CẤM chốt đơn bằng `12:00 Ngọ` |
| `bậc hợp cách Hà Lạc` | `1.00%` | **`38.52%`** | `0.900` | `0.60%` | `39.19%` | 🔴 CẤM chạy mặc định `12:00 Ngọ` |
| `hào Nguyên Đường` (Hào NĐ) | `0.00%` | **`77.53%`** | `2.250` | `0.00%` | `77.08%` | 🔴 CẤM chạy mặc định `12:00 Ngọ` |
| `quẻ Tiên Thiên` (Quẻ Tiên Thiên) | `0.00%` | **`89.80%`** | `3.416` | `0.00%` | `90.45%` | 🔴 CẤM chạy mặc định `12:00 Ngọ` |
| `quẻ Hậu Thiên` (Quẻ Hậu Thiên) | `0.00%` | **`90.67%`** | `3.415` | `0.00%` | `91.37%` | 🔴 CẤM chạy mặc định `12:00 Ngọ` |

### Thống kê tập hợp `39 Thần sát` & `249` câu `Sổ Đời Sống`
- **`39 Thần sát`:** `độ trùng Jaccard trọn ngày = 0.3122` (`12` khe) / `0.1995` (`13` khe); trung bình **`19.24`** sao thay đổi theo giờ (`22.74` nếu gồm `23:30`). **Chỉ đúng `3/39` sao bất biến `>= 99%`** (`Âm Dương Xô Lệch`, `Thập Ác Đại Bại`, `Khôi Cương`), `7` sao bán nhạy, và **`29/39` sao nhạy giờ**.
- **`249` câu `Sổ Đời Sống`:** `độ trùng Jaccard trọn ngày = 0.1636` (`12` khe) / `0.0517` (`13` khe); trung bình **`71.04`** câu nhạy giờ (`90.19` nếu gồm `23:30`). **Chỉ `32/249` câu bất biến `>= 99%`**, còn **`217/249` câu nhạy giờ**!

---

## Kiến nghị 3 cột cho `YI-Chronos` (chuẩn học thuật trích dẫn minh bạch)

1. **Đã chứng minh chắc chắn:** **Bộ Lõi Bất Biến 12 Canh Giờ** (`trụ năm`, `trụ tháng`, `trụ ngày`, `Nạp Âm năm`, `Nạp Âm ngày`, `hành đầu Điều hầu`, `3` sao Thần sát ngày, `32` câu Sổ Đời Sống) đủ chuẩn hiển thị ở chế độ *"Không nhớ giờ sinh"*. Bát Tự và Hà Lạc **không** cải thiện bộ đối chiếu giờ sinh.
2. **Giả thuyết mở cần mẫu lớn hơn:** Tín hiệu `luc` (`50.00%` vs `32.64%`, `MC p = 0.02185`) trên bộ đối chiếu giờ sinh cần kiểm trên mẫu hộ tịch `N >= 150`.
3. **Thói quen sai cần loại bỏ ngay:** **Mặc định `12:00 Ngọ` khi thiếu giờ sinh** gây sai **`50.06%`** Dụng thần, **`89.80%`** quẻ Tiên Thiên Hà Lạc và **`90.67%`** quẻ Hậu Thiên. Phải khóa hẳn chế độ Hà Lạc khi thiếu giờ sinh và chuyển `Dụng thần` / `Vượng–Nhược` sang thanh phân phối xác suất `pₖ` trên 12 canh giờ!


# Chương 5 — Giải Phẫu Thực Chứng Bát Tự Hà Lạc & Quỹ Đạo 384 Hào

> **Viện nghiên cứu:** `🔥 Viện Bát Tự Thực Chứng`
> **Khung đạo đức:** Chỉ đối chiếu `100` danh nhân đã mất (`<= 2015`) cùng `3` danh sĩ Việt Nam đã mất trong bộ hồ sơ danh sĩ cổ (`Tản Đà` 1939, `Nguyễn Hiền Lê` 1984, `Tô Hoài` 2014). Tuyệt đối không đưa dữ liệu người đang sống.

---

## Tóm tắt điều hành (đọc <= 30 giây)

| Thí nghiệm | Phát hiện cốt lõi | Con số thực chứng | Kết luận |
|:--- |:--- |:--- |:--- |
| **`TN14`** (Không gian `20.000` lá Hà Lạc) | **Định lý bất khả thi chẵn-lẻ:** quái Địa không bao giờ bằng `5`, `7` (`Đoài`), `9` (`Ly`)! | Đúng **`4/64` quẻ mất vĩnh viễn** (`Cách`, `Khuê`, `Ly`, `Đoài`); **`24/384` trạng thái trống**; `Khôn` (`994`, `4.97%`) gấp **`14.62×`** `Phệ Hạp` (`68`, `0.34%`); `Gini = 0.3582`; `Entropy = 5.6726 / 6.000 bits` | **PHÂN PHỐI MÉO CỰC NẶNG** — bản chất số học chẵn-lẻ Hà Đồ cấm tuyệt đối 4 quẻ Tiên Thiên! |
| **`TN14`** (Kiểm toán bộ xét hợp cách Hà Lạc) | **5 khiếm khuyết mã nguồn** làm hạng `Khanh Tướng (8–10)` bất khả đạt! | `TC7 = 0.00%` (`"Thiếu nạp âm"`) · `TC9 = 0.00%` (*chưa cài đặt*) · `TC3 = 2.65%` (`12/384` hào) · `TC10` sai chú thích kỹ thuật · `hào đương vị` có `17/21` mục · `Khanh Tướng = 0.00%` (`max = 6/10`) · `Không hợp cách = 66.37%` | **BÁO ĐỘNG ĐỎ MÃ NGUỒN**: cả 3 danh sĩ Tản Đà (`2`), Nguyễn Hiến Lê (`2`), Tô Hoài (`1`) đều bị chấm `"Không hợp cách"`! |
| **`TN14`** (Biên Đông Chí / Hạ Chí) | `cờ sau Đông Chí` lật chiều `Hào Nguyên Đường` ở `Bảng 13b/13c` | **`50.00%`** trên quẻ Thuần Càn / Thuần Khôn (`4.97%` dân số); khi giao tiết rơi giữa canh giờ (`9/12` sự kiện `2020–2025`), **4 trụ Bát Tự giữ nguyên 100%** nhưng Hà Lạc vẫn có thể lật toàn bộ quỹ đạo | **ĐIỂM GÃY ẨN** riêng của Hà Lạc khác hẳn Bát Tự |
| **`TN15`** (Kiểm bác bỏ trên `N = 100` danh nhân `<= 2015`) | Kiểm đồng loạt `HL1..HL5` (`hiệu chỉnh đa giả thuyết M = 5`, `α = 0.002`) | `HL1` MHC vs nền: `1.98` vs `2.036` (`p = 0.63782`) · `HL2 vận năm`: `+0.10` (`p = 0.30158`) · `HL3` chéo `100×100`: `p = 0.06880` · `HL4` lĩnh vực: `độ phân biệt ROC = 0.5530` (`p = 0.36348`) · **`HL5` Ridge kiểm chéo từng mẫu: `độ phân biệt ROC = 0.4960` (`p = 0.45718`)** | **CHƯA BÁC BỎ `H0` Ở CẢ `5/5` PHÉP THỬ** — quỹ đạo và điểm số Hà Lạc không vượt ngẫu nhiên |

---

## 1. `TN14` — Định lý bất khả thi chẵn-lẻ & méo tổ hợp trên `20.000` lá thật (`1900–2049`)

Quét `20.000` lá lịch thật (`10.000` Nam + `10.000` Nữ):
- **Trị số thô:** `tổng thô Tiên Thiên` (tổng lẻ) trong `[4, 62]`, TB `28.079` (`σ = 8.158`); `tổng thô Địa` (tổng chẵn) trong `[10, 68]`, TB `37.848` (`σ = 8.160`).
- **Rút gọn mã số (`số rút gọn Tiên Thiên` ngưỡng `25`, `số rút gọn Địa` ngưỡng `30`):**
  - `số rút gọn Tiên Thiên` phủ đủ `1..9`, kích hoạt mã số `5` (Luật Tam nguyên) ở **`12.50%`** lá số.
  - **`số rút gọn Địa` = `0.0%` tại `5`, `0.0%` tại `7`, `0.0%` tại `9`!** Vì `tổng thô Địa` luôn chẵn và `ngưỡng Địa = 30` cũng chẵn nên hiệu luôn chẵn; quy tắc *"bỏ số 0 ở bội 10"* chỉ sinh `{1, 2, 3, 4, 6}` (ngoài `{2, 4, 6, 8}` trực tiếp), **tuyệt đối không bao giờ ra `5`, `7` (`Đoài`) hay `9` (`Ly`)**.
- **Hệ quả tất yếu — Định lý `4` quẻ mất vĩnh viễn:** Vì quái Địa không thể là `Đoài` hoặc `Ly`, đúng **`4` quẻ Tiên Thiên** tạo bởi `(Đoài/Ly × Đoài/Ly)` là **`Cách`, `Khuê`, `Ly`, `Đoài`** có xác suất **`0.00%` tuyệt đối** trong không gian Hà Lạc!
- **Phân phối `64` quẻ Tiên Thiên:** chỉ quan sát **`60/64`** quẻ; `Entropy = 5.6726 / 6.0000 bits` (hiệu suất `94.54%`); `Gini = 0.3582`; tỷ lệ **`max / min = 14.62×`** (`Khôn`: `994` = `4.970%`, `Bác`: `825` = `4.125%`, `Quán`: `759` = `3.795%`, `Thăng`: `682` = `3.410%`, `Bĩ`: `638` = `3.190%` vs `Phệ Hạp`: `68` = `0.340%`, `Tùy`/`Quy Muội`: `73` = `0.365%`, `Phong`: `74` = `0.370%`, `Khốn`: `92` = `0.460%`).
- **Không gian `384` trạng thái `(Tiên Thiên, Nguyên Đường)`:** quan sát **`360/384`** (`24` trạng thái trống hoàn toàn), `Entropy = 8.1779 / 8.5850 bits` (`Gini = 0.4064`).

### 1.1 Kiểm toán `Hóa Công / Nguyên Khí` (tự đối chiếu số khai báo trong mã nguồn)

| Chỉ dấu | Đo thực nghiệm (`20.000` lá) | Khai báo trong bộ tính hóa công | Chênh lệch |
|:--- | ---: | ---: | ---: |
| `hóa công` | `62.19%` | `63.00%` | `-0.81%` |
| `Thiên nguyên khí` | `60.01%` | `59.00%` | `+1.01%` |
| `Địa nguyên khí` | `61.53%` | `63.00%` | `-1.47%` |
| `cả hai` (Phú Quý song toàn) | **`38.82%`** | `40.00%` | `-1.18%` |
| `không có gì` | `7.90%` | `8.00%` | `-0.10%` |

*(Nhận xét: số khai báo trong bộ tính hóa công khá sát thực tế, nhưng **`cả hai = 38.82%`** là nhãn đại trà rất dễ tạo ảo giác `Barnum` nếu không ghim tỷ lệ nền rõ ràng!)*

### 1.2 Kiểm toán `10` tiêu chuẩn bộ xét hợp cách Hà Lạc & `5` khiếm khuyết mã nguồn

| Tiêu chuẩn | Tỷ lệ `+1` | Tỷ lệ `-1` | Ghi chú kiểm toán mã nguồn |
|:--- | ---: | ---: |:--- |
| `TC1 (tên quẻ)` | `23.59%` | `0.00%` | `danh sách quẻ tên tốt` ghi trùng `"Hàm"`, `"Phong"` (thực chất `16` quẻ tốt, `12` quẻ xấu) |
| `TC2 (vị trí Nguyên Đường)` | `33.56%` | `0.00%` | Bình thường |
| `TC3 (lời hào Nguyên Đường)` | **`2.65%`** | `0.00%` | Dữ liệu khởi tạo `lời hào` mới phủ **`12/384` hào** (`Càn`, `Khôn`; thiếu **`372` hào**!) |
| `TC4 (nguyệt lệnh)` | `1.97%` | `0.00%` | Rất hiếm |
| `TC5 (yểm trợ)` | `53.08%` | `0.00%` | Hơn nửa dân số đạt |
| `TC6 (số âm dương)` | `22.38%` | `0.00%` | Bình thường |
| **`TC7 (hành mệnh)`** | **`0.00%`** | `0.00%` | **LỖI THẦM LẶNG:** `hàm tách tứ trụ` không trả `Nạp Âm`/`element` nên bộ lập lá số luôn truyền giá trị rỗng → `"Thiếu nạp âm"`! Khi đối chứng phòng lab truyền đủ `bảng tra Nạp Âm`, tỷ lệ đạt bật lên **`42.69%`**! |
| `TC8 (đương vị)` | `50.79%` | `0.00%` | `hào đương vị` chỉ có **`17` mục** dù chú thích ghi `21` (`bảng hào không đương vị` đủ `14`) |
| **`TC9 (can năm)`** | **`0.00%`** | `0.00%` | **CHƯA CÀI ĐẶT:** gán cứng `0` (`"chưa đối chiếu Thiên Nguyên Khí từ phần hóa công"`) |
| `TC10 (quần chúng)` | `19.93%` | `3.97%` | **SAI chú thích kỹ thuật:** ghi chỉ `+1` khi NĐ trùng hào chủ, thực tế code trả `1` cho cả `Phục hào 1` lẫn `Phục hào 2`! |

- **Hệ quả phân hạng (hiện hành vs đối chứng sửa `TC7`):**
  - Hiện hành: `score ∈ [-1, 6]`, TB `2.0395` (`σ = 1.1756`); **`Khanh Tướng = 0.00%`**, `Phú Quý = 1.77%`, `Trung bình = 31.85%`, **`Không hợp cách = 66.37%`**.
  - Khi sửa riêng `TC7` (lab control): **`Khanh Tướng = 0.00%`**, `Phú Quý = 6.22%`, `Trung bình = 41.42%`, `Không hợp cách = 52.35%`.
- **Biên Đông Chí / Hạ Chí (`2020–2025`, `12` sự kiện):** Có **`9/12`** sự kiện giờ giao tiết nằm gọn trong 1 canh giờ nên `4` trụ Bát Tự giữ nguyên `100%` (riêng `3` kỳ Đông Chí `2020–2022` rơi sát ranh giờ lẻ `HH:00` làm đổi cả trụ Giờ); riêng với quẻ `Thuần Càn`/`Thuần Khôn` (`4.97%` dân số), `Bảng 13b/13c` lật `Hào Nguyên Đường` ở **`50.00%`** trường hợp dù Tứ Trụ không đổi.
- **Mâu thuẫn sách gốc (`vận năm.chỗ sách lệch`):** Ví dụ tr. 45 (năm 1969 của Hoàng Hoa Cúc) ghi `Đại Súc` (hào chủ `2`), trái với hình tr. 43 của chính sách ghi năm 1968 là `Đại Súc`, năm 1969 là `Bí`.

---

## 2. `TN15` — Kiểm định bác bỏ `Bát Tự Hà Lạc` trên `N = 100` danh nhân lịch sử (`<= 2015`)

Kiểm định `Monte Carlo = 20.000` hoán vị, **`hiệu chỉnh đa giả thuyết M = 5` (`α hiệu chỉnh = 0.002`)**.

| Phép thử | Chỉ số đo chính | Giá trị quan sát | Đối chứng / Nền | `MC p` | Kết luận (`α = 0.002`) |
|:--- |:--- | ---: | ---: | ---: |:--- |
| **`HL1`** (`bộ xét hợp cách Hà Lạc` vs nền ghép giới/tháng) | Điểm TB (`N = 100`) · riêng có giờ (`n = 91`) | `1.9800` · `2.0330` | `2.0360` (`Δ = -0.0560`) | `0.63782` (`t-test n=91: 0.98087`) | **CHƯA BÁC BỎ `H0`** |
| **`HL2`** (`vận năm` nội nhân `peak - adverse`) | Cực tính tên quẻ · Đáng vị | `+0.1000` (`54` ca ≠ 0) · `-0.0100` (`14` ca ≠ 0) | `0.0000` | `0.30158` · `1.00000` | **CHƯA BÁC BỎ `H0`** |
| **`HL3`** (Hoán vị chéo quỹ đạo `100 × 100`) | Đường chéo vs ngoài đường chéo | `0.1000` vs `0.0030` (`Δ = +0.0970`) | `0.0000` | `0.06880` | **CHƯA BÁC BỎ `H0`** |
| **`HL4`** (Phân biệt `văn nghệ` vs `quan chính khoa`) | `độ phân biệt ROC` (`MHC` · `TC10` · `HCNK`) | `0.5530` · `0.5348` · `0.5138` | `0.5000` | `0.36348` | **CHƯA BÁC BỎ `H0`** |
| **`HL5`** (`Ridge Hat kiểm chéo từng mẫu`, `32` đặc trưng hoạt động) | `kiểm chéo từng mẫu độ phân biệt ROC` (`λ = 10.0`) | **`0.4960`** | `0.5000` | `0.45718` | **CHƯA BÁC BỎ `H0`** |

### Bảng 2.1 — Kết quả thực tế trên `3` danh sĩ Việt Nam đã mất (`<= 2015`) trong bộ hồ sơ danh sĩ cổ

| ID | Năm mất | Quẻ Tiên Thiên | Hào NĐ | Quẻ Hậu Thiên | Điểm `MHC` | Hạng hiện hành |
|:--- | ---: |:--- | ---: |:--- | ---: |:--- |
| `Tản Đà` | `1939` | `Mông` | `2` | `Khiêm` | `2` | `không hợp cách` |
| `Nguyễn Hiền Lê` | `1984` | `Quán` | `4` | `Thái` | `2` | `không hợp cách` |
| `Tô Hoài` | `2014` | `Đại Quá` | `6` | `Tiểu Súc` | `1` | `không hợp cách` |

> **Tổng kết thực chứng:** Trong `N = 100` danh nhân thế giới & Việt Nam, có đúng **`70` người bị xếp `"không hợp cách"`**, `29` người `"trung bình"`, chỉ `1` người `"phú quý"` và `0` người `"khanh tướng"`. Bộ xét hợp cách Hà Lạc cần được sửa ngay `TC7`, `TC9`, `TC10`, `hào đương vị`, phủ dữ liệu khởi tạo `TC3` và gắn cảnh báo tỷ lệ nền trước khi bày điểm số ra trước người dùng!


# Chương 6 — Kiểm Chứng Thống Kê N=300, Bệnh–Thuốc & Kiểm Toán 12 Mô-đun

> **Viện nghiên cứu:** `🔥 Viện Bát Tự Thực Chứng`
> **Khung đạo đức:** `100%` (`300/300`) danh nhân lịch sử đã mất `<= 2015`, không trùng `id`, cân bằng tầng thế kỷ sinh (`Mann-Whitney p = 0.9363`).

---

## Tóm tắt điều hành (đọc <= 30 giây)

| Thí nghiệm | Câu hỏi cốt lõi | Kết quả định lượng | Kết luận |
|:--- |:--- |:--- |:--- |
| **`TN16A`** (`H7` & `Bệnh–Thuốc`) | `sức Dụng thần` & bộ nhận diện bệnh–thuốc có khác nền ngẫu nhiên và có lỗi mã không? | `61 lá mẫu` (`17.608%`) vs nền `10.000` lá (`17.486%`), **`MW p = 0.66751`** · **`3/5` bệnh gán cứng `không có thuốc`** → `"quý"` hiện hành **`0.00%` (`SVH`/`TTT`)**, **`0.08%` (nền)**; đối chứng sửa lỗi → **`5.27%`** (`65×`!) | **LỖI MÃ NGUỒN ĐÃ CHỨNG MINH** (`Nguyên Lưu tắc mạch` chiếm `38.67%` mọi lá mà không bao giờ có thuốc!) |
| **`TN16B`** (`N = 300`, cân bằng thế kỷ sinh) | Khi nâng lực thống kê từ `N = 100` (`MDE 0.7339`) lên **`N = 300` (`MDE 0.6346`)**, có mô hình nào vượt `hiệu chỉnh đa giả thuyết M = 7` (`α = 0.001429`)? | **`0/7` mô hình vượt ngưỡng**: `M1 = -0.0550` (`p = 0.399`), `M2` swap (`p = 0.760`), `M3 = 0.5086`, `M4 = +0.0300`, **`M5 H7` đảo dấu `r = -0.0478` (`p = 0.409`)**, `M6` Ridge `26d = 0.5377` (`p phân tầng = 0.14969`), `M7` BT+HL `49d = 0.5084` (`p phân tầng = 0.37948`) | **KHÔNG TÌM THẤY TÍN HIỆU DỰ BÁO ĐỜI THỰC** ở ngưỡng `độ phân biệt ROC >= 0.6346` (chuẩn học thuật trích dẫn minh bạch) |
| **`TN17`** (Mô-đun đời sống & bộ gieo duyên hợp tuổi) | Có lệch lịch Lập Xuân, bất đối xứng Bát Trạch hay thiên kiến xu nịnh không? | `gieo duyên`: **`9.48%`** dân số (`5.194/6.000` ngày đầu năm `1900–2049`) bị **sai Năm Can-Chi**, `4.76%` sai Nạp Âm, `4.24%` sai Cung Phi · **Tây Tứ Mệnh `55.83%` vs Đông `44.17%`** · `năm kết hôn` dương **`100.00%`** · `hôn nhân theo chi ngày nam = 100.0%` · `sức khỏe` luôn báo đúng **`2`** cảnh báo (`200/200`) | **CẦN VÁ LỖI LẬP XUÂN & GẮN CẢNH BÁO `BASE RATE`** trước khi mở rộng người dùng |
| **`TN17`** (Sổ đính chính `19` lá sách cổ) | Bao nhiêu trong `19` lá in sai (`11` SVH + `8` TTT) có ứng viên sửa `1` chữ? | **`16 / 19` (`84.21%`)** lá có ứng viên sửa đúng `1` chữ (`Hamming = 1`) khôi phục trọn `60 Giáp Tý + Ngũ Hổ Độn + Ngũ Thử Độn` | Sẵn sàng bàn giao để hiệu đính bản phục dựng (không tự sửa tệp gốc) |

---

## 1. `TN16A` — Kiểm chứng độc lập `H7` (`sức Dụng thần`) & bộ nhận diện bệnh–thuốc

| Bộ lá số | `n` | `sức Dụng thần` TB (`σ`) | Tỷ lệ thấu / có gốc | `Bệnh–Thuốc` hiện hành (`quý` / `TB` / `khó đoán` / `rất hung`) | Đối chứng sửa lỗi lab (`quý` / `TB` / `khó đoán` / `rất hung`) |
|:--- | ---: |:--- |:--- |:--- |:--- |
| `61 lá mẫu` (độc lập ngoài TTT) | `61` | `17.608%` (`16.525%`) | `40.98%` / `90.16%` | **`0.00%`** / `0.00%` / `50.82%` / `49.18%` | `4.92%` / `0.00%` / `50.82%` / `44.26%` |
| `219 lá Trích Thiên Tủy` (tham chiếu) | `219` | `20.928%` (`21.577%`) | `53.42%` / `91.32%` | **`0.00%`** / `0.00%` / `49.77%` / `50.23%` | `4.57%` / `0.00%` / `49.77%` / `45.66%` |
| Nền lịch thật (`1900–2049`) | `10.000` | `17.486%` (`15.101%`) | — | **`0.08%`** / `0.00%` / `54.44%` / `45.48%` | **`5.27%`** / `0.30%` / `54.44%` / `39.99%` |

- **Kiểm định `61 lá mẫu` vs nền `10.000` lá (`sức Dụng thần`):** `Mann-Whitney p = 0.66751` (không khác biệt).
- **Xác nhận lỗi gán cứng `không có thuốc` trên `10.000` lá:**
  - `Nguyên Lưu tắc mạch`: **`3.867` lá (`38.67%`)** — `tỷ lệ có thuốc thô = 0.00%`.
  - `Hư Phù (DM không có gốc)`: `860` lá (`8.60%`) — `tỷ lệ có thuốc thô = 0.00%`.
  - `Tài nhiều khắc Ấn`: `170` lá (`1.70%`) — `tỷ lệ có thuốc thô = 40.59%`.
  - `Quan Sát vượng + Ấn vô lực`: `165` lá (`1.65%`) — `tỷ lệ có thuốc thô = 0.00%`.
  - `Tỷ Kiếp đoạt Tài`: `101` lá (`1.01%`) — `tỷ lệ có thuốc thô = 20.79%`.

---

## 2. `TN16B` — Kiểm mù lịch sử **`N = 300`** cân bằng thế kỷ sinh (chuẩn học thuật trích dẫn minh bạch)

### 2.1 Cân bằng thời đại & Đường cong lực thống kê (`Statistical Power`)
- **Cân bằng năm sinh:** `văn nghệ` TB `1826.28` vs `quan chính khoa` TB `1822.07`, **`Mann-Whitney p = 0.9363`** (không có biến nhiễu thế kỷ sinh!).
  - Phân tầng: `<1750` (`16` vs `23`), `1750–1799` (`18` vs `18`), `1800–1849` (`45` vs `35`), `1850–1889` (`42` vs `43`), `1890–1930` (`29` vs `31`).
- **Lực thống kê (`hiệu chỉnh đa giả thuyết M = 7`, `α từng phép kiểm = 0.001429`, hai phía):**
  - `N = 100` cũ: `SE0 = 0.05802`, `MDE độ phân biệt ROC (80% power) = 0.7339`.
  - **`N = 300` mới:** **`SE0 = 0.03339`**, **`MDE độ phân biệt ROC (80% power) = 0.6346`** — đủ lực phát hiện khuynh hướng xác suất vừa (`0.60–0.65`) theo đúng chuẩn học thuật trích dẫn minh bạch!

### 2.2 Kết quả đồng loạt `7` mô hình (`MC = 20.000`)

| Mô hình | Chỉ số đo chính | Giá trị | `MC p` (tự do) | `MC p` (khóa tầng năm sinh) | Qua `đa giả thuyết` (`0.001429`)? |
|:--- |:--- | ---: | ---: | ---: |:---: |
| **`M1`** Bát Tự nội nhân (`peak − adverse`) | Chênh lệch điểm TB | `-0.0550` | `0.39893` | — | ❌ |
| **`M2`** Hoán vị chéo Bát Tự `300 × 300` | Đường chéo TB | `-0.0550` | `0.75976` | — | ❌ |
| **`M3`** Thực Thương vs Quan Sát | `độ phân biệt ROC` | `0.5086` | `0.84616` | — | ❌ |
| **`M4`** Hà Lạc `vận năm` nội nhân (`n = 300`) | Chênh lệch điểm TB | `+0.0300` | `0.63097` | — | ❌ |
| **`M5`** `H7 sức Dụng thần` & `Bệnh–Thuốc` | `Spearman r` · `độ phân biệt ROC BT` | **`-0.0478`** · `0.5833` | `0.40904` | — | ❌ |
| **`M6`** Ridge Hat kiểm chéo từng mẫu Bát Tự (`26d`, `λ=10`) | `kiểm chéo từng mẫu độ phân biệt ROC` | **`0.5377`** | `0.14759` | `0.14969` | ❌ |
| **`M7`** Ridge Hat kiểm chéo từng mẫu BT + HL (`49d`, `λ=10`) | `kiểm chéo từng mẫu độ phân biệt ROC` | **`0.5084`** | `0.38133` | `0.37948` | ❌ |

> **Bài học tái lập vàng:** Hai tín hiệu mong manh nhất ở các đợt trước đều **tự tan biến khi mở rộng mẫu cân bằng**:
> - `H7` (`sức Dụng thần`) từng đạt `r = +0.2552` nội bộ trong *Trích Thiên Tủy* (`TN10`), sang `N = 300` lịch sử thực thì **đảo dấu về `r = -0.0478` (`p = 0.40904`)**.
> - `M6` (Ridge `26d`) từng nhích `0.594` ở `N = 100`, sang `N = 300` cân bằng thế kỷ sinh thì **hồi quy về `0.5377` (`p phân tầng = 0.14969`)**.

---

## 3. `TN17` — Kiểm toán `12` mô-đun đời sống & Sổ đính chính `19` lá sách cổ

1. **bảng tỷ lệ sổ đời sống (`249` mục):**
   - `1` câu nổ **`100.0%`** (`hôn nhân theo chi ngày nam` cho mọi lá nam), `2` câu nổ `>= 50%`, `15` câu hiếm `< 1%`, `24` câu chỉ dành cho nam, `13` câu chỉ dành cho nữ.
2. **bộ gieo duyên hợp tuổi (`G1–G4`):**
   - **Lỗi lệch biên Lập Xuân (`1900–2049`, quét `6.000` ngày `01/01–09/02`):** có **`5.194` ngày** lệch Năm Can-Chi so với `hàm lập lá số Bát Tự` → tương đương **`9.48%` dân số cả năm** bị gán sai Năm Can-Chi, **`4.76%`** sai hành Nạp Âm, và **`4.24%`** sai nhóm Đông/Tây Tứ Mệnh!
   - **Bất đối xứng Bát Trạch (`1920–2039`):** do gập cung `5 → Khôn(2)/Cấn(8)`, nhóm **Tây Tứ Mệnh chiếm `134/240 = 55.83%`** (lý thuyết `55.56%`) còn **Đông Tứ Mệnh chỉ chiếm `106/240 = 44.17%`** (lý thuyết `44.44%`).
   - **Thiên kiến tích cực (`2.000` hồ sơ):** `các năm tương hợp` luôn trả đúng `6.0` năm tốt (`Hợp: 7.165`, `Hòa hợp: 4.353`, `Rất hợp: 482`, `0` năm xấu); `năm kết hôn` đạt tỷ lệ năm dương **`100.00%`** (`Hòa hợp: 2.723`, `Hợp: 930`, `Rất hợp: 77`, `0` năm thử thách).
3. **bộ luận sức khỏe & bộ gợi ý điều hòa:**
   - bộ luận sức khỏe: **`200/200 = 100.00%`** lá luôn nhận đúng **`2` cảnh báo tạng phủ** (hành nhiều nhất + hành ít nhất) bất kể lá cân bằng đến đâu.
   - bộ gợi ý điều hòa: `Tam Sát` khóa cố định **`3/12 = 25.0%`** phương vị mỗi năm.
4. **Sổ Đính Chính `19` Lá Sách Cổ (`sổ đính chính cổ thư`):**
   - Tổng cộng **`19` lá** (`du-doan-tu-tru-thieu-vy-hoa`: **`11` lá** · `trich-thien-tuy-binh-chu-nham-thiet-tieu`: **`8` lá**).
   - **`16 / 19` (`84.21%`)** lá có ứng viên sửa đúng `1` chữ (`Hamming = 1`) khôi phục trọn tính hợp lệ toán học (`60 Giáp Tý + Ngũ Hổ Độn + Ngũ Thử Độn`). Toàn bộ danh sách dòng và ứng viên sửa nằm trong `mục sổ đính chính các lá sách cổ` của bộ số liệu thực chứng.

---

## Bảng tổng kết 3 cột toàn chuỗi Chặng 4–6 (`TN12–TN17`, chuẩn học thuật trích dẫn minh bạch)

| 🟢 1. Đã chứng minh chắc chắn (giữ & nâng cấp sản phẩm) | 🟡 2. Giả thuyết mở (cần mẫu hộ tịch lớn hơn) | 🔴 3. Lỗi mã / Cần lưu ý tỷ lệ nền / Lệch chuẩn cần sửa ngay |
|:--- |:--- |:--- |
| Lõi Bất Biến 12 Canh Giờ (`Nạp Âm ngày 99.83%`, `Điều hầu 98.83%`, `3/39` sao, `32/249` câu) | Tín hiệu bộ đối chiếu giờ sinh chế độ `luc` (`50.00%` vs `32.64%`, `p = 0.02185` trên `N = 36`) | Mặc định `12:00 Ngọ` khi thiếu giờ (sai `50.06%` Dụng thần, `89.80%` Hà Lạc Tiên Thiên) |
| Định lý `4` quẻ Hà Lạc bất khả thi (`Cách`, `Khuê`, `Ly`, `Đoài` = `0%`) & méo `14.62×` | Kiểm chứng đa nguồn với dữ liệu người sinh có giờ hộ tịch `N >= 150` cho bộ đối chiếu giờ sinh | Ghép Bát Tự/Hà Lạc vào bộ đối chiếu giờ sinh (tụt `MRR` từ `0.3103` xuống `0.2615–0.2825`) |
| Bộ đối chiếu giờ sinh thuần Tử Vi tối ưu hơn ghép đa trường phái | — | bộ xét hợp cách Hà Lạc (`TC7 = 0%`, `TC9 = 0%`, `TC3 = 12/384`, `TC10` sai chú thích kỹ thuật, `hào đương vị 17/21`) |
| Sổ đính chính `19` lá cổ (`16/19` sửa được bằng `1` chữ) | — | bộ nhận diện bệnh–thuốc (3/5 bệnh gán cứng `không có thuốc` → `"quý" = 0.08%`) |
| Khung xác suất chuẩn học thuật trích dẫn minh bạch: không thấy hiệu ứng dự báo `>= 0.6346` trên `N = 300` cân bằng thế kỷ | — | bộ gieo duyên hợp tuổi lệch Lập Xuân (`9.48%` sai Can-Chi), bất đối xứng `55.83%`/`44.17%`, dương `100%` |


# Chương 7 — Phân Bố Nền Tương Hợp Bát Tự, Thần Số & Tết 2027

---

## 1. Tương hợp Thần Số Học — Tích chập giải tích toàn bộ `9^8 = 43.046.721` tổ hợp đều

Ma trận tương hợp Thần Số dùng 4 trọng số `[0,40; 0,25; 0,20; 0,15]` (tổng `1,0`) trên 81 cặp chữ số gốc `1..9` (`18` cặp 1 điểm, `34` cặp 2 điểm, `29` cặp 3 điểm).

- **Bẫy lấy mẫu tên nhỏ:** thử nghiệm ban đầu trên tập 12 họ tên tiếng Việt cố định từng cho `69,3/100` và `15,6%` nhóm thấp — lệch **`> 5,5σ`** so với phân bố thật.
- **Kết quả giải tích chính xác (`43.046.721` tổ hợp đều):**
  - Miền điểm: **`33–100`** (không thể đạt `< 33` điểm).
  - Trung bình lý thuyết: **`71,20/100`** (`71.1954`).
  - Phân bố nhãn: **`41,66%` Thuận khí** · **`46,86%` Cần quan sát** · **`11,49%` Ma sát hữu ích**.
  - **Hàm ý chống Barnum:** mức **`~70–72/100`** là trung bình lý thuyết của hai người bất kỳ, không phải "độ hợp hiếm". Đã tích hợp động vào bộ tính và xuất báo cáo tương hợp Thần Số và hiển thị trực tiếp trên màn hình Thần Số học.

---

## 2. Tương hợp Bát Tự — Tách biệt `Nam–Nữ` vs `Cùng giới` (`20.000` cặp × 2 hạt giống ngẫu nhiên độc lập, `1950–2009`)

Hàm `bước đối chiếu cung phối` chỉ cộng tối đa `+2` điểm khi `{giới A, giới B} == {"nam", "nữ"}`, nên phân bố nền **khác nhau rõ rệt** giữa hai nhóm:

| Nhóm & Hạt giống ngẫu nhiên | Miền điểm | TB | Rất thuận | Thuận | Trung bình | Thử thách |
|:--- |:---: |:---: |:---: |:---: |:---: |:---: |
| Nam–Nữ (`hạt giống ngẫu nhiên 2027`, `N=20.000`) | `-6..+11` | `1,9250` | `26,27%` | `29,42%` | `36,55%` | `7,76%` |
| Nam–Nữ (`hạt giống ngẫu nhiên 42`, `N=20.000`) | `-6..+11` | `1,9333` | `26,16%` | `29,48%` | `36,57%` | `7,78%` |
| Cùng giới (`hạt giống ngẫu nhiên 2027`, `N=20.000`) | `-6..+9` | `1,5299` | `21,14%` | `29,33%` | `39,23%` | `10,29%` |
| Cùng giới (`hạt giống ngẫu nhiên 42`, `N=20.000`) | `-6..+9` | `1,5426` | `21,00%` | `29,52%` | `39,51%` | `9,97%` |

- Hai hạt giống ngẫu nhiên độc lập khớp nhau trong `~0,3%` — đủ chắc để đưa vào sản phẩm (bộ tính tương hợp Bát Tự hiển thị rõ tỷ lệ nền trực tiếp trên giao diện luận giải).
- Tỷ lệ nhãn `"rất thuận"` chênh **`~5,1%`** (`26,2%` vs `21,1%`), và `"thử thách"` chênh **`~2,4%`** (`7,8%` vs `10,2%`); dùng chung 1 tỷ lệ nền cho cả hai nhóm sẽ gây hiểu lầm thống kê.

---

## 3. Quét 10 ngày đầu xuân Tết Đinh Mùi 2027 (`2027-02-06` → `2027-02-15`, mục đích Khai trương)

| Dương lịch | Âm lịch | Can Chi | Trực | Hoàng / Hắc | Đánh giá (tham khảo) | Cờ kỵ | Hỷ / Tài / Hạc Thần |
|:--- |:---: |:--- |:---: |:--- |:--- |:--- |:--- |
| `2027-02-06` | `01/01` | Bính Thìn | Mãn | Kim Quỹ (HĐ) | Rất thuận (tham khảo) | — | Tây Nam / Chính Đông / Chính Đông |
| `2027-02-07` | `02/01` | Đinh Tỵ | Bình | Thiên Đức (HĐ) | Thuận lợi (tham khảo) | — | Chính Nam / Chính Đông / Chính Đông |
| `2027-02-08` | `03/01` | Mậu Ngọ | Định | Bạch Hổ | Nên cân nhắc / ưu tiên gọn nhẹ | Tam Nương | Đông Nam / Chính Bắc / Chính Đông |
| `2027-02-09` | `04/01` | Kỷ Mùi | Chấp | Ngọc Đường (HĐ) | Thuận lợi (tham khảo) | — | Đông Bắc / Chính Nam / Chính Đông |
| `2027-02-10` | `05/01` | Canh Thân | Phá | Thiên Lao | Nên cân nhắc / ưu tiên gọn nhẹ | Nguyệt Phá, Nguyệt Kỵ | Tây Bắc / Tây Nam / Đông Nam |
| `2027-02-11` | `06/01` | Tân Dậu | Nguy | Huyền Vũ | Bình hòa | — | Tây Nam / Tây Nam / Đông Nam |
| `2027-02-12` | `07/01` | Nhâm Tuất | Thành | Tư Mệnh (HĐ) | Nên cân nhắc / ưu tiên gọn nhẹ | Tam Nương | Chính Nam / Chính Tây / Đông Nam |
| `2027-02-13` | `08/01` | Quý Hợi | Thu | Câu Trận | Bình hòa | — | Đông Nam / Tây Bắc / Đông Nam |
| `2027-02-14` | `09/01` | Giáp Tý | Khai | Thanh Long (HĐ) | Rất thuận (tham khảo) | — | Đông Bắc / Đông Nam / Đông Nam |
| `2027-02-15` | `10/01` | Ất Sửu | Bế | Minh Đường (HĐ) | Bình hòa | — | Tây Bắc / Đông Nam / Đông Nam |

*Mọi ngày đều có đúng `6/12 = 50%` giờ Hoàng Đạo — tỷ lệ nền cố định theo quy ước cổ truyền, không phải dấu hiệu "ngày đặc biệt hiếm".*

---

## 4. Tóm tắt ứng dụng thực tế

| Đã chứng minh chắc chắn | Giả thuyết mở đợt sau | Sai lầm đã loại bỏ |
|:--- |:--- |:--- |
| Thần Số `9^8` TB `71,20/100` (`min 33`, `0% < 33`); Bát Tự nam–nữ lệch `+5,1%` nhãn `rất thuận` so với cùng giới | Đo độ nhạy tỷ lệ nền khi đổi quy ước giờ Dạ Tý (`23:00–00:00`) trên `20.000` cặp | Lấy mẫu tên nhỏ cố định gây lệch `5,59σ`; dùng chung 1 tỷ lệ nền Bát Tự cho cả hai nhóm giới tính |


# Chương 8 — Độ Nhạy Giờ Dạ Tý 23h & Tháng Giêng Đinh Mùi 2027

---

## 1. Thí nghiệm 1 — Độ nhạy của `hàm phân tích tương hợp` khi đổi quy ước Dạ Tý (`giờ Tý sớm` vs `giờ Tý muộn`)

Với `1.000` hồ sơ Nam sinh ngẫu nhiên trong khung **`23:00–23:59`** (`1950–2009`) ghép với `1.000` hồ sơ Nữ (`00:00–22:59`), đánh giá **`10.000` cặp** cho mỗi hạt giống ngẫu nhiên độc lập (`hạt giống ngẫu nhiên 2027` và `hạt giống ngẫu nhiên 42`):

| Chỉ số | `hạt giống ngẫu nhiên 2027` | `hạt giống ngẫu nhiên 42` | Ý nghĩa thực tế |
|:--- |:---: |:---: |:--- |
| Đổi trụ ngày (`trụ ngày`) | **`100,00%`** | **`100,00%`** | Trụ ngày đổi hoàn toàn theo quy ước |
| Đổi hành Dụng thần (`hành Dụng thần`) | **`64,70%`** | **`65,20%`** | ~2/3 lá sinh giờ `23h` đổi hẳn Dụng thần |
| **Lật nhãn tương hợp (`overall.label`)** | **`60,78%`** | **`59,92%`** | **~6/10 cặp đổi kết luận** chỉ vì chọn quy ước `23h` |
| Nhảy `>= 2` bậc nhãn | **`16,68%`** | **`16,24%`** | ~1/6 cặp nhảy xa (vd. *rất thuận* ↔ *trung bình*) |
| Độ lệch điểm tuyệt đối TB (`∣Δscore∣`) | **`2,243`** | **`2,229`** | Biến thiên lớn so với miền `-6..+11` |
| Độ lệch điểm cực đại (`max ∣Δscore∣`) | **`11`** | **`12`** | Có cặp đảo chiều gần trọn thang điểm |

**5 kiểu lật nhãn nhiều nhất (`hạt giống ngẫu nhiên 2027`, trên `10.000` cặp):**
1. `trung bình <-> thuận`: `1.097` cặp
2. `thuận <-> trung bình`: `983` cặp
3. `thuận <-> rất thuận`: `874` cặp
4. `rất thuận <-> thuận`: `743` cặp
5. `rất thuận <-> trung bình`: `578` cặp

**Kết luận sản phẩm:** Mọi cặp có người sinh **`23:00–23:59`** tuyệt đối không nên chỉ hiển thị một kết luận cứng duy nhất — việc song song trình bày hai quy ước (`giờ Tý sớm` / `giờ Tý muộn`) là **yêu cầu trung thực khoa học**, không phải chi tiết kỹ thuật phụ.

---

## 2. Thí nghiệm 2 — Quét trọn `30` ngày tháng Giêng Đinh Mùi 2027 (`2027-02-06` → `2027-03-07`)

| Chỉ số | Giá trị đo | Ghi chú |
|:--- |:---: |:--- |
| Tổng số ngày tháng Giêng | **`30`** | `2027-02-06` (`01/01`) → `2027-03-07` (`30/01`) |
| Ngày Hoàng Đạo | **`16/30` (`53,33%`)** | Hơi vượt `50%` do 12 thần chia chu kỳ trên 30 ngày |
| Ngày có cờ kỵ truyền thống | **`11/30` (`36,67%`)** | Hơn 1/3 tháng mang ít nhất 1 cờ kỵ |
| Ngày Hạc Thần trên trời | **`0`** | Cả 30 ngày Hạc Thần đều đóng tại mặt đất |
| Ngày Hạc Thần trùng phương Tài Thần | **`7`** | Cần lưu ý khi chọn hướng xuất hành |
| Ngày Hạc Thần trùng phương Hỷ Thần | **`5`** | Cần lưu ý khi chọn hướng xuất hành |

**3 mốc tiêu biểu:**
- **Mùng 1 Tết (`2027-02-06`, `01/01`, Bính Thìn):** Hoàng Đạo, không cờ kỵ, *Rất thuận (tham khảo)*, Hạc Thần `Chính Đông`.
- **Rằm tháng Giêng (`2027-02-20`, `15/01`, Canh Ngọ):** Hắc Đạo, không cờ kỵ, *Rất thuận (tham khảo)*, Hạc Thần `Chính Nam`.
- **Ngày 30 tháng Giêng (`2027-03-07`, `30/01`, Ất Dậu):** Hoàng Đạo, cờ `Nguyệt Phá`, *Nên cân nhắc / ưu tiên gọn nhẹ*, Hạc Thần `Tây Bắc`.

---

## 3. Phân loại khoa học

| Đã chứng minh chắc chắn | Giả thuyết mở đợt sau | Sai lầm đã bác bỏ |
|:--- |:--- |:--- |
| Quy ước `23:00–23:59` làm đổi `64,70%–65,20%` Dụng thần và lật **`59,92%–60,78%`** nhãn tương hợp (max `11–12` điểm); tháng Giêng 2027 có `16/30` ngày Hoàng Đạo (`53,33%`) | Kiểm thử cảnh báo song song `giờ Tý sớm`/`giờ Tý muộn` ngay trong API & giao diện Hợp tuổi hôn nhân khi một bên sinh giờ `23h` | Coi nhãn tương hợp của người sinh `23:00–23:59` là kết quả duy nhất không phụ thuộc quy ước |


# Chương 9 — Kỳ Môn Hai Phái & Ma Trận 60 Hoa Giáp Tết 2027

- **Tác giả:** Viện Bát Tự & Chiêm Sự Thực Chứng (`Viện Bát Tự Thực Chứng`)

## 1. Thí nghiệm 1 — Hai phái Kỳ Môn (Sách Bổ vs Đặt Nhuận) lệch hướng tốt bao nhiêu?

So sánh song song hai phái lập bàn trong máy chủ (`chabu` Sách Bổ và `zhirun` Đặt Nhuận):
1. Trên **`1.000` mốc giờ ngẫu nhiên giai đoạn `2020–2029`** (hạt giống `20261231`, đủ 12 khung giờ chẵn):
   - Lệch cục số: **`395/1.000 = 39,5%`** (khớp sát ngưỡng kinh điển `39,35%` trên `10.000` mốc lịch).
   - Lệch vị trí Trị Phù / Trị Sử: **`395/1.000 = 39,5%`**.
   - **Đổi hẳn hướng số 1 cho việc «Đi xa»:** **`331/1.000 = 33,1%`**.
   - **Đổi hẳn hướng số 1 cho việc «Khởi nghiệp»:** **`335/1.000 = 33,5%`**.
   - **Ý nghĩa thực tế:** Khoảng **1/3 số lần xem** sẽ cho hướng ưu tiên khác nhau hoàn toàn tùy phái — do đó phần mềm bắt buộc phải ghi rõ tên phái (Sách Bổ hay Đặt Nhuận) thay vì chỉ nói chung chung.

2. Riêng **`10` ngày đầu Tết Đinh Mùi 2027 (`2027-02-06` → `2027-02-15`, đủ `12` canh giờ lẻ mỗi ngày = `120` bàn):**
   - **Mùng 1 đến Mùng 7 (`2027-02-06` → `2027-02-12`):** Hai phái **đồng thuận tuyệt đối `100%`** (`0/84` canh giờ lệch cục, `0/84` lật hướng «Đi xa» hay «Khởi nghiệp»).
   - **Mùng 8 (`2027-02-13`):** lệch cục `8/12`, lật hướng «Đi xa» `8/12`, lật hướng «Khởi nghiệp» `5/12`.
   - **Mùng 9 (`2027-02-14`):** lệch cục `12/12`, lật hướng «Đi xa» `10/12`, lật hướng «Khởi nghiệp» `11/12`.
   - **Mùng 10 (`2027-02-15`):** lệch cục `12/12`, lật hướng «Đi xa» `10/12`, lật hướng «Khởi nghiệp» `12/12`.
   - **Tổng 10 ngày:** lệch cục và Trị Phù **`32/120 = 26,67%`**; lật hướng số 1 **`28/120 = 23,33%`** (cả «Đi xa» lẫn «Khởi nghiệp»).

| Mùng | Ngày dương | Lệch cục (`/12`) | Lật hướng «Đi xa» (`/12`) | Lật hướng «Khởi nghiệp» (`/12`) |
|---|---:|---:|---:|---:|
| Mùng 1 | `2027-02-06` | `0` | `0` | `0` |
| Mùng 2 | `2027-02-07` | `0` | `0` | `0` |
| Mùng 3 | `2027-02-08` | `0` | `0` | `0` |
| Mùng 4 | `2027-02-09` | `0` | `0` | `0` |
| Mùng 5 | `2027-02-10` | `0` | `0` | `0` |
| Mùng 6 | `2027-02-11` | `0` | `0` | `0` |
| Mùng 7 | `2027-02-12` | `0` | `0` | `0` |
| Mùng 8 | `2027-02-13` | `8` | `8` | `5` |
| Mùng 9 | `2027-02-14` | `12` | `10` | `11` |
| Mùng 10 | `2027-02-15` | `12` | `10` | `12` |

## 2. Thí nghiệm 2 — Ma trận 60 năm Hoa Giáp (`1960–2019`) × 10 ngày đầu Tết Đinh Mùi 2027

Quét trọn `60` năm sinh × `10` ngày (`Mùng 1` → `Mùng 10`) × `2` mục đích (`xuất hành`, `khai trương`) = **`1.200` lượt đánh giá**:
- **`60/60` tuổi (`100%`)** đều có ít nhất `1` ngày vừa Hoàng Đạo, vừa sạch cờ kỵ, vừa không xung tuổi.
- Tỷ lệ tương hợp tuổi chủ trên `600` lượt mỗi mục đích: **`550`** bình hòa (`55/60` tuổi mỗi ngày), **`30`** Lục Xung chi (`5,0%`), **`20`** Thiên Khắc Địa Xung (`3,33%`).
- Tổng phân tầng (`600` lượt): `rất thuận = 110`, `thuan = 110`, `bình hòa = 165`, `cân nhắc = 215`.
- **Phát hiện cần minh bạch:** Trong khung **Mùng 1–10**, điểm số và phân tầng giữa `xuất hành` và `khai trương` trong `hàm đánh giá ngày Tết` **trùng khớp từng ngày** (do trực `Kiến`/`Trừ` rơi vào Mùng 11–12; `hướng ưu tiên` đã tách riêng giữa `Hỷ Thần` và `Tài Thần`, nên từ Mùng 11 `2027-02-16` trở đi hai mục đích cho điểm khác nhau: M11 `2 / thuận` vs `0 / bình hòa`, M12 `3 / rất thuận` vs `1 / thuận`). Nếu muốn phân biệt rõ hơn ngay trong Mùng 1–10 giữa «xuất hành» và «khai trương», có thể tinh chỉnh trọng số Trực (Khai/Thành vs Mãn/Định) kèm đối chiếu nguyên văn *Hiệp Kỷ Biện Phương Thư*.

| Mùng | Ngày dương | Can Chi | Sao Hoàng/Hắc | Cờ kỵ | Không xung (`/60`) | Hoàng Đạo sạch cờ & không xung (`/60`) | Phân tầng chủ đạo |
|---|---:|---|---|---|---:|---:|---|
| Mùng 1 | `2027-02-06` | Bính Thìn | Kim Quỹ (HĐ) | không | `55` | `55` | Rất thuận (`55`), Cân nhắc (`5`) |
| Mùng 2 | `2027-02-07` | Đinh Tỵ | Thiên Đức (HĐ) | không | `55` | `55` | Thuận (`55`), Cân nhắc (`5`) |
| Mùng 3 | `2027-02-08` | Mậu Ngọ | Bạch Hổ | Tam Nương | `55` | `0` | Cân nhắc (`60`) |
| Mùng 4 | `2027-02-09` | Kỷ Mùi | Ngọc Đường (HĐ) | không | `55` | `55` | Thuận (`55`), Cân nhắc (`5`) |
| Mùng 5 | `2027-02-10` | Canh Thân | Thiên Lao | Nguyệt Phá, Nguyệt Kỵ | `55` | `0` | Cân nhắc (`60`) |
| Mùng 6 | `2027-02-11` | Tân Dậu | Huyền Vũ | không | `55` | `0` | Bình hòa (`55`), Cân nhắc (`5`) |
| Mùng 7 | `2027-02-12` | Nhâm Tuất | Tư Mệnh (HĐ) | Tam Nương | `55` | `0` | Cân nhắc (`60`) |
| Mùng 8 | `2027-02-13` | Quý Hợi | Câu Trận | không | `55` | `0` | Bình hòa (`55`), Cân nhắc (`5`) |
| Mùng 9 | `2027-02-14` | Giáp Tý | Thanh Long (HĐ) | không | `55` | `55` | Rất thuận (`55`), Cân nhắc (`5`) |
| Mùng 10 | `2027-02-15` | Ất Sửu | Minh Đường (HĐ) | không | `55` | `55` | Bình hòa (`55`), Cân nhắc (`5`) |

## 3. Gợi ý thực hành trung thực cho dịp Tết 2027
- Nếu vừa muốn chọn **ngày Hoàng Đạo sạch cờ** vừa muốn **hai phái Kỳ Môn đồng thuận tuyệt đối**: **Mùng 1 (`2027-02-06`)**, **Mùng 2 (`2027-02-07`)** và **Mùng 4 (`2027-02-09`)** đều đạt cả hai tiêu chí (với `55/60` tuổi không xung từng ngày).
- **Mùng 9 (`2027-02-14`)** rất thuận theo Trạch Nhật (`55/60` tuổi) nhưng hai phái Kỳ Môn **lệch `12/12` canh giờ** — ai tra kèm Kỳ Môn nên nói rõ đang dùng phái Sách Bổ hay Đặt Nhuận.


# Chương 10 — Năm 2027: Thần Số 11/2, Lập Xuân vs Tết & 10 Nhật Chủ

- **Dữ liệu số:** bộ dữ liệu kiểm chứng (`12.146 B`, tất định khớp từng byte qua 2 lần chạy)
- **Kiểm thử:** bộ dữ liệu kiểm chứng
- **Phạm vi:** `0` dữ liệu người thật, `0` mô hình ngôn ngữ trả phí; gọi trực tiếp các mô-đun sống của kho (bộ tính chu kỳ Thần Số, bộ tính tiết khí, bộ lịch xuất hành Tết, bộ tính Thập Thần).

---

## 1. Thần Số Học Năm Thế Giới `2027` (`11` vs `2`) — Độ ẩn Số Chủ trong Năm Cá Nhân

Năm dương lịch **`2027`** có tổng chữ số **`2 + 0 + 2 + 7 = 11`**: đây là **Số Chủ (`Master Number`)** khi giữ nguyên (`rút gọn số(2027, giữ số chủ = đúng) == 11`), nhưng rút gọn về **`2`** theo chế độ số đơn (`giữ số chủ = sai`).

`Hàm tính năm cá nhân (ngày, tháng, 2027)` hiện tính `tổng thô = rút gọn số(tháng) + rút gọn số(ngày) + rút gọn số(2027)` (vẫn giữ `11` ở đầu vào) rồi ép kết quả hiển thị bằng `rút gọn số(tổng thô, giữ số chủ = sai)`.

| Tập đo | Tổng mẫu | Số mẫu đạt `11/22/33` nếu giữ Số Chủ | Tỷ lệ bị ẩn về số đơn | Phân rã `11 / 22 / 33` |
|---|---|---|---|---|
| Toàn bộ `(tháng, ngày)` sinh (gồm `29/02`) | `366` | **`38`** | **`10,38%`** | `9` ngày `11` · **`27` ngày `22`** · `2` ngày `33` |
| Một thế kỷ dương lịch `1900–1999` (`1900` không nhuận) | `36.524` | **`3.800`** | **`10,40%`** | Đồng nhất với tổ hợp `366` ngày |

Phân bố `366` tổ hợp khi **rút về số đơn** (`1..9`) gần như đều tuyệt đối (`39–42` ngày mỗi số):
`1: 39`, `2: 40`, `3: 39`, `4: 41`, `5: 42`, `6: 42`, `7: 42`, `8: 40`, `9: 41`.
Khi **giữ Số Chủ** (`11, 22, 33`): số `4` tụt mạnh từ **`41 → 14`** (nhường `27` ngày cho `22`), số `2` tụt từ **`40 → 31`** (nhường `9` ngày cho `11`), số `6` tụt từ **`42 → 40`** (nhường `2` ngày cho `33`).

> **Ý nghĩa cho người dùng:** Nếu có người hỏi vì sao ứng dụng hiện Năm Cá Nhân `2027` là số `4` (thay vì `22/4`), khác biệt nằm hoàn toàn ở quy ước hiển thị có giữ Số Chủ hay không — giá trị `raw` vẫn được bảo toàn.

---

## 2. Biên Lịch `Lập Xuân` vs `Mùng 1 Tết Âm Lịch` (`2020–2030`)

Trên `11` năm liên tiếp **`2020–2030`**, có **`5/11` năm** (`2021`, `2024`, `2026`, `2027`, `2029`) tiết **Lập Xuân** (kinh độ Mặt Trời `315°`, quy đổi từ giờ Bắc Kinh `+08:00` trong bộ tính tiết khí về giờ Việt Nam `+07:00` bằng cách trừ 1 giờ) đến **trước** Mùng 1 Tết âm lịch:

| Năm | Lập Xuân (giờ VN, `UTC+7`) | Mùng 1 Tết | Độ lệch (`Tết − Lập Xuân`) | Lập Xuân trước Tết? |
|---|---|---|---|---|
| 2020 | `2020-02-04 16:03:12` | `2020-01-25` | `-10` ngày | Không |
| 2021 | `2021-02-03 21:58:39` | `2021-02-12` | `+9` ngày | Có |
| 2022 | `2022-02-04 03:50:35` | `2022-02-01` | `-3` ngày | Không |
| 2023 | `2023-02-04 09:42:20` | `2023-01-22` | `-13` ngày | Không |
| 2024 | `2024-02-04 15:26:53` | `2024-02-10` | `+6` ngày | Có |
| 2025 | `2025-02-03 21:10:13` | `2025-01-29` | `-5` ngày | Không |
| 2026 | `2026-02-04 03:01:51` | `2026-02-17` | `+13` ngày | Có |
| **2027** | **`2027-02-04 08:45:59`** | **`2027-02-06`** | **`+2` ngày** | **Có** |
| 2028 | `2028-02-04 14:30:53` | `2028-01-26` | `-9` ngày | Không |
| 2029 | `2029-02-03 20:20:25` | `2029-02-13` | `+10` ngày | Có |
| 2030 | `2030-02-04 02:08:04` | `2030-02-03` | `-1` ngày | Không |

> **Lưu ý thực tế cho Tết Đinh Mùi 2027:** Khoảng **`08:46` sáng ngày `04/02/2027` đến hết ngày `05/02/2027` (giờ VN)** là **2 ngày giao thời**: theo Lịch Âm vẫn là cuối năm **Bính Ngọ**, nhưng theo Bát Tự tiết khí đã sang năm **Đinh Mùi**! (Chi tiết `thời điểm Lập Xuân ISO` gốc `+08:00` lưu trong bộ số liệu thực chứng là `2027-02-04T09:45:59.933853+08:00`.)

---

## 3. Ma Trận `10` Nhật Chủ × `30` Ngày Tháng Giêng Đinh Mùi 2027 (`2027-02-06..2027-03-07`)

- **Đối xứng chính xác:** `30` ngày liên tiếp phủ đúng `3` chu kỳ `10` Thiên Can, nên **mỗi trong `10` Nhật Chủ (`Giáp..Quý`) nhận đúng `3` ngày cho mỗi loại Thập Thần** (`10 × 3 = 30`).
- **Phân bố Hoàng/Hắc Đạo & cờ kỵ:** **`16/30` (`53,33%`) ngày Hoàng Đạo**, **`11/30` (`36,67%`) ngày dính cờ kỵ**.
- **Kiểm định chi-bình phương (`χ²`, `df = 4`) giữa Ngũ Hành Thiên Can ngày và trạng thái Hoàng Đạo:**

| Ngũ hành Thiên Can ngày | Tổng số ngày | Số ngày Hoàng Đạo | Kỳ vọng theo độc lập |
|---|---|---|---|
| Mộc | `6` | `4` | `3,20` |
| Hỏa | `6` | `4` | `3,20` |
| Thổ | `6` | `3` | `3,20` |
| Kim | `6` | `3` | `3,20` |
| Thủy | `6` | `2` | `3,20` |

Kết quả: **`χ² = 1,875`**, **`p = 0,7587`** (phép tính chính xác cho `df = 4`: `p = e^(-χ²/2) × (1 + χ²/2)`). **Không bác bỏ giả thuyết độc lập (`H0`)** — tức là lịch Hoàng/Hắc Đạo (phụ thuộc Địa Chi và tháng) vận hành độc lập với Thập Thần Thiên Can ngày. Người tra lịch không nên hiểu lầm rằng có một hành nào tự động «tốt hơn» trong Tháng Giêng 2027.

---

## 4. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở tiếp theo | Mê lầm / ngộ nhận cần tránh |
|---|---|---|
| Năm `2027` có `38/366` (`10,38%`) ngày sinh và `3.800/36.524` (`10,40%`) ngày thế kỷ `1900–1999` đạt Số Chủ `11/22/33` nếu không rút gọn | Bổ sung chú thích `22/4`, `11/2`, `33/6` tùy chọn trên thẻ Năm Cá Nhân `2027` khi `raw` khớp Số Chủ | Khẳng định «người sinh năm 2027 trước Mùng 1 Tết đều là tuổi Bính Ngọ trong Bát Tự» (sai ở `04–05/02/2027` sau `08:46` sáng VN) |
| Giai đoạn `2020–2030` có `5/11` năm Lập Xuân đến trước Mùng 1 Tết (2027 lệch `+2` ngày) | Đánh dấu tự động ngày giao thời Lập Xuân–Tết trên biểu mẫu nhập ngày sinh | Tin rằng hành Mộc hay Hỏa tự động có tỷ lệ ngày Hoàng Đạo vượt trội trong Tháng Giêng 2027 (`χ² = 1,875`, `p = 0,7587`) |


# Chương 11 — Bát Trạch Cung Phi, Phi Tinh 2027 & Tỷ Lệ Nền 8 Hướng

> **Số liệu gốc:** bộ số liệu thực chứng (`23.175 B`, SHA-256 `e475c1089bc14476431ae96fb023d5c4133e0745b905297c6259ef47440ecdea`)
> **Kiểm thử tự động:** đã qua kiểm thử tự động
> **Kỷ luật dữ liệu:** `100%` toán tổ hợp và quy tắc cổ điển phạm vi công cộng (*Bát Trạch Minh Cảnh*, ma phương *Lạc Thư*, *Huyền Không Phi Tinh*). Không chứa dữ liệu cá nhân, không gọi mô hình ngôn ngữ trả phí.

---

## 1. Tóm tắt điều hành (3 phát hiện chính)

1. **`TN27` — Đối xứng toán học `Z₂³` hoàn hảo nhưng dân số lệch cố định `5/9` Tây Tứ vs `4/9` Đông Tứ:** Trong toàn bộ `9! = 362.880` hoán vị `1..9`, chỉ có đúng **`8`** ma phương `3×3` tổng `15` (định thức `det = 360`). Bảng `8×8 = 64` cặp *Du Niên* có **`0`** lỗi đối xứng (`4 Cát / 4 Hung = 50,00%` cho mọi cung). Tuy nhiên vì quy ước cổ ánh xạ Trung Cung `5 → Khôn` (nam) và `5 → Cấn` (nữ), **cả hai giới đều rơi vào Tây Tứ Mệnh với tỷ lệ nền đúng `5/9 = 55,56%`** (trên `1900–2050`: nam **`84/151 = 55,63%`**, nữ **`85/151 = 56,29%`**).
2. **`TN28` — Nghịch lý phân hóa Đông–Tây năm Đinh Mùi `2027` (`Cửu Tử Hỏa` nhập Trung Cung, Vận `9`):** Đúng **`4/8 = 50,00%`** hướng ngoài bị gắn cờ truyền thống (`Bắc`: *Ngũ Hoàng năm*; `Tây`: *Tam Sát + Nhị Hắc năm*; `Tây Nam`: *Thái Tuế*; `Đông Bắc`: *Tuế Phá*). Do 3/4 hướng đó thuộc nhóm **Tây Tứ**, người thuộc **Tây Tứ Mệnh** chỉ còn **`4/16 = 25,00%`** cặp *Cát* sạch cờ (`1/4` hướng mỗi quái), trong khi **Đông Tứ Mệnh** còn **`12/16 = 75,00%`** (`3/4` hướng mỗi quái). Đồng thời **`4/8 = 50,00%`** hướng *Sinh Khí* đụng trực diện cờ năm `2027`, và có đúng **`3` lần `Nhị Ngũ giao gia`** (tháng tiết khí `3`, `9`, `12`).
3. **`TN29` — Tỷ lệ nền sợ hãi (`Fear Base Rate`) qua trọn chu kỳ `lcm(9, 12) = 36` năm (`2020–2055`):** Không một năm nào có ít hơn **`3/8`** hướng bị gắn cờ truyền thống, cũng không năm nào vượt quá **`5/8`** hướng. Trung bình **`3,7778 / 8 = 47,22%`** phương hướng luôn mang ít nhất 1 cờ cảnh báo mỗi năm (`3` hướng: `15/36` năm; `4` hướng: `14/36` năm; `5` hướng: `7/36` năm). Điều này chứng tỏ lời khuyên «tránh tuyệt đối mọi hướng có sao xấu» là bất khả thi về mặt tổ hợp — chỉ nên dùng như gợi ý sắp xếp gọn gàng, sạch thoáng và giảm ồn.

---

## 2. Kết quả chi tiết `TN27` — Đối xứng `Z₂³` & phân bố Cung Phi `1900–2050`

- **Chứng minh đại số:**
  - Số ma phương bình thường `3×3` trong `9! = 362.880` hoán vị: **`8`** (nhóm đối xứng nhị diện D₄ của *Lạc Thư*).
  - Định thức *Lạc Thư*: **`360`**, tổng mọi hàng/cột/đường chéo: **`15`**.
  - Ma trận *Du Niên* (`8×8 = 64` cặp): **`0`** lỗi đối xứng (`mọi quẻ đều đủ 4 hướng cát và 4 hướng hung`, tỷ lệ nền ngẫu nhiên **`50,00%`**).
- **Chu kỳ đúng 9 năm (`2020–2028`):** cả nam và nữ đều lặp chính xác **`5` Tây / `4` Đông (`55,56%` / `44,44%`)**.
- **Quét `1900–2050` (`151` năm, `17` năm Trung Cung mỗi giới):**

| Giới tính | Tây Tứ Mệnh | Đông Tứ Mệnh | `χ²` so với `50/50` | `p`-value | Quái tăng gấp đôi do Trung Cung `5` |
|:--- |:---: |:---: |:---: |:---: |:--- |
| **Nam** | `84/151` (`55,63%`) | `67/151` (`44,37%`) | `1,9139` | `0,16653` | **Khôn: `33`** (các quái khác `16–17`) |
| **Nữ** | `85/151` (`56,29%`) | `66/151` (`43,71%`) | `2,3907` | `0,122057` | **Cấn: `34`** (các quái khác `16–17`) |

> **Lưu ý thống kê trung thực:** Ở cỡ mẫu `n = 151`, kiểm định `χ²` chưa xuống dưới `0,05` vì biên độ lệch chỉ `+5,56` điểm phần trăm (`5/9 - 1/2`), nhưng đây là **hệ quả đại số tất định** của ánh xạ Trung Cung `5` (`Khôn`/`Cấn`) chứ không phải biến động ngẫu nhiên.

---

## 3. Kết quả chi tiết `TN28` — Phi Tinh Đinh Mùi `2027` × `8` Cung Phi

Trong năm `2027` (*Đinh Mùi*, **Vận `9`**, sao **Cửu Tử (`9`)** nhập Trung Cung):
- **`4` hướng sạch cờ:** `Đông Nam` (sao `8`), `Nam` (sao `4`), `Đông` (sao `7`), `Tây Bắc` (sao `1`).
- **`4` hướng có cờ truyền thống:** `Bắc` (sao `5` — *Ngũ Hoàng năm*), `Tây` (sao `2` — *Tam Sát*, *Nhị Hắc năm*), `Tây Nam` (sao `6` — *Thái Tuế*), `Đông Bắc` (sao `3` — *Tuế Phá*).
- **Tổng hợp `32` cặp `(Cung Phi, hướng Cát)`:** **`16/32` (`50,00%`)** gặp cờ năm `2027`; **`4/8` (`50,00%`)** hướng *Sinh Khí* bị gắn cờ.

| Cung Phi | Nhóm | Hướng *Sinh Khí* (sao `2027`) | Cờ trên *Sinh Khí* | Số hướng *Cát* sạch cờ / 4 |
|:--- |:---: |:--- |:--- |:---: |
| **Khảm** | Đông Tứ | Đông Nam (`8`) | — | **`3/4`** (`Đông`, `Đông Nam`, `Nam`) |
| **Chấn** | Đông Tứ | Nam (`4`) | — | **`3/4`** (`Đông`, `Đông Nam`, `Nam`) |
| **Ly** | Đông Tứ | Đông (`7`) | — | **`3/4`** (`Đông`, `Đông Nam`, `Nam`) |
| **Tốn** | Đông Tứ | Bắc (`5`) | *Ngũ Hoàng năm* | **`3/4`** (`Đông`, `Đông Nam`, `Nam`) |
| **Cấn** | Tây Tứ | Tây Nam (`6`) | *Thái Tuế* | **`1/4`** (`Tây Bắc`) |
| **Khôn** | Tây Tứ | Đông Bắc (`3`) | *Tuế Phá* | **`1/4`** (`Tây Bắc`) |
| **Đoài** | Tây Tứ | Tây Bắc (`1`) | — | **`1/4`** (`Tây Bắc`) |
| **Càn** | Tây Tứ | Tây (`2`) | *Tam Sát*, *Nhị Hắc năm* | **`1/4`** (`Tây Bắc`) |

- **`3` lần `Nhị Ngũ giao gia` trong `12` tháng tiết khí `2027`:**
  1. Tháng tiết khí `3` — cung `7` (**Tây**): niên tinh `2` × nguyệt tinh `5`.
  2. Tháng tiết khí `9` — cung `1` (**Bắc**): niên tinh `5` × nguyệt tinh `2`.
  3. Tháng tiết khí `12` — cung `7` (**Tây**): niên tinh `2` × nguyệt tinh `5`.

---

## 4. Kết quả chi tiết `TN29` — Tỷ lệ nền cảnh báo `8` hướng chu kỳ `36` năm (`2020–2055`)

Do `lcm(9, 12) = 36`, toàn bộ tổ hợp *(Niên tinh × Địa chi năm)* lặp lại đúng sau `36` năm:
- **Thấp nhất:** **`3/8`** hướng bị gắn cờ (**`15/36` năm** = `41,67%`).
- **Phổ biến thứ hai:** **`4/8`** hướng bị gắn cờ (**`14/36` năm** = `38,89%`).
- **Cao nhất:** **`5/8`** hướng bị gắn cờ (**`7/36` năm** = `19,44%`).
- **Trung bình dài hạn:** **`3,7778/8` (`47,22%`)** hướng luôn mang cờ; trung bình chỉ còn **`4,2222/8` (`52,78%`)** hướng sạch hoàn toàn.

| Năm | Địa chi | Sao Trung Cung | Hướng có cờ / 8 | Hướng sạch / 8 | Các hướng có cờ |
|:---: |:---: |:---: |:---: |:---: |:--- |
| `2020` | Tý | `7` | `3/8` | `5/8` | Bắc, Nam, Đông |
| `2021` | Sửu | `6` | `5/8` | `3/8` | Bắc, Tây Nam, Đông, Đông Bắc, Đông Nam |
| `2022` | Dần | `5` | `3/8` | `5/8` | Bắc, Tây Nam, Đông Bắc |
| `2023` | Mão | `4` | `3/8` | `5/8` | Tây, Tây Bắc, Đông |
| `2024` | Thìn | `3` | `4/8` | `4/8` | Nam, Tây, Tây Bắc, Đông Nam |
| `2025` | Tỵ | `2` | `4/8` | `4/8` | Tây Bắc, Đông, Đông Bắc, Đông Nam |
| `2026` | Ngọ | `1` | `3/8` | `5/8` | Bắc, Nam, Tây Bắc |
| **`2027`** | **Mùi** | **`9`** | **`4/8`** | **`4/8`** | **Bắc, Tây, Tây Nam, Đông Bắc** |
| `2028` | Thân | `8` | `3/8` | `5/8` | Nam, Tây Nam, Đông Bắc |
| `2029` | Dậu | `7` | `3/8` | `5/8` | Nam, Tây, Đông |
| `2030` | Tuất | `6` | `3/8` | `5/8` | Bắc, Tây Bắc, Đông Nam |
| `2031` | Hợi | `5` | `4/8` | `4/8` | Tây, Tây Bắc, Tây Nam, Đông Nam |

---

## 5. Bảng phân loại 3 cột cho người đọc Tết Đinh Mùi `2027`

| 🟢 1. Đã chứng minh chắc chắn | 🟡 2. Giả thuyết mở (cần lưu ý ứng dụng) | 🔴 3. Ngộ nhận / ảo giác tỷ lệ nền cần bỏ |
|:--- |:--- |:--- |
| Chỉ có **`8`** ma phương `3×3` tổng `15`; `Du Niên` lập nhóm đối xứng `Z₂³` (`0` lỗi trên `64` cặp, nền **`50%`** Cát) | Có thể hiển thị trực tiếp tỷ lệ nền **`47,22%`** (`3–5/8` hướng luôn mang cờ) cạnh bảng Phi Tinh trên web để tránh gây lo lắng quá mức | Tin rằng «hướng Tây Tứ / Đông Tứ chia đúng `50/50` dân số» (thực tế quy ước Trung Cung `5` khóa cứng **`5/9 = 55,56%`** Tây Tứ) |
| Năm `2027` (`Cửu Tử` nhập Trung Cung): Đông Tứ còn **`3/4`** hướng *Cát* sạch cờ (`12/16`), Tây Tứ chỉ còn **`1/4`** (`4/16`, duy nhất `Tây Bắc`) | Kiểm tra đối chiếu hướng nắng/gió/nhiệt thực tế (mô hình vật lý kiến trúc) cho các phòng nằm hướng `Tây`, `Tây Nam`, `Đông Bắc`, `Bắc` | Hoang mang khi thấy hướng *Sinh Khí* của mình dính cờ năm (`4/8 = 50%` Cung Phi đều gặp cảnh này năm `2027`) hoặc tưởng có năm sạch hết `8/8` hướng |


# Chương 12 — Thần Số Học 1900–2050: 3 Công Thức & Phân Bố Nền

> **Số liệu gốc:** bộ số liệu thực chứng (`8.647 B`, SHA-256 `102509f8abc1b8ecfb1974e1e997453e9e851d947fdec65b4084dd518fcb53e4`)
> **Kỷ luật dữ liệu:** Toàn bộ **`55.152` ngày dương lịch** giai đoạn `1900-01-01..2050-12-31`, `100%` tất định, không chứa dữ liệu cá nhân, không gọi mô hình ngôn ngữ trả phí.

---

## 1. Tóm tắt điều hành (3 phát hiện chính)

1. **`TN30` — Đồng dư `mod 9` bất biến (`0` ngày lệch số đơn) nhưng `20,90%` dân số lệch công thức Đường Đời:** Trên đủ **`55.152`** ngày (`1900–2050`), **không có ngày nào (`0/55.152 = 0,00%`)** khác biệt giữa chuẩn **Decoz cách A** (rút gọn riêng tháng/ngày/năm) và 2 cách tính tắt (*cộng ngang 8 chữ số* và *cộng nguyên tháng+ngày+năm*) sau khi rút về số đơn `1..9`. Toàn bộ **`7.440/55.152` (`13,49%`)** ca lệch với cộng ngang và **`6.554/55.152` (`11,88%`)** ca lệch với cộng nguyên đều phát sinh **100% từ Số Chủ `11/22/33`** (`11.525/55.152 = 20,90%` lệch ít nhất 1 cách).
2. **`TN30` — *Bài học kèm (`13/14/16/19`)* lệch tới `22,56%–22,69%` giữa các công cụ:** Theo chuẩn Decoz, **`13.900/55.152` (`25,20%`, hơn 1/4 dân số)** mang 1 *Bài học kèm*. Cách cộng ngang cho kết quả khác ở **`12.441` ngày (`22,56%`)**, cách cộng nguyên khác ở **`12.515` ngày (`22,69%`)**, và **`5.958` ngày (`10,80%`)** có mặt ở Decoz nhưng bị **cả hai cách tắt bỏ sót**.
3. **`TN31` — Bẫy hiếm-giả của *Số Chủ* và *Thách Thức Chính (`C3`)*:** Đường Đời **`33`** theo chuẩn Decoz thực sự rất hiếm (**`339/55.152 = 0,61%`**), trong khi cộng ngang tạo ra `33` giả ở **`1.708`** ngày đổi từ `6` (chênh gấp **`15,5` lần** so với `110` ngày chiều ngược lại). Ở *Thách Thức Chính `C3`* (thang `0..8`), **`C3 = 1` chiếm tới `25,95%`** (`14.310` ngày), gộp `{0, 1, 2}` chiếm **`61,42%`** dân số, còn **`C3 = 8`** chỉ **`0,62%`** (`343` ngày — hiếm hơn `C3 = 1` tới **`41,7` lần**).

---

## 2. Kết quả chi tiết `TN30` — So sánh 3 công thức Đường Đời (`55.152` ngày)

| Chỉ tiêu đo lường (`1900–2050`, `n = 55.152`) | Số ngày | Tỷ lệ | Ý nghĩa toán học |
|:--- |:---: |:---: |:--- |
| Lệch số đơn (`1..9`, kiểm `mod 9`) | **`0`** | **`0,00%`** | Đồng dư mô-đun `9` bất biến giữa 3 cách cộng |
| Lệch *Decoz A* vs *cộng ngang 8 chữ số* | **`7.440`** | **`13,49%`** | `100%` (`7.440/7.440`) chỉ lệch ở Số Chủ `11/22/33` |
| Lệch *Decoz A* vs *cộng nguyên tháng+ngày+năm* | **`6.554`** | **`11,88%`** | `100%` (`6.554/6.554`) chỉ lệch ở Số Chủ `11/22/33` |
| Lệch *Decoz A* với ít nhất `1` cách tắt | **`11.525`** | **`20,90%`** | Hơn `1/5` ngày sinh đổi nhãn khi đổi trang web tra cứu |
| Mang *Bài học kèm* `13/14/16/19` (*Decoz A*) | **`13.900`** | **`25,20%`** | Cứ `4` ngày sinh lại có `1` ngày mang nhãn này |
| Lệch nhãn *Bài học kèm* vs *cộng ngang* | **`12.441`** | **`22,56%`** | Nhãn rất nhạy với thứ tự rút gọn trung gian |
| Lệch nhãn *Bài học kèm* vs *cộng nguyên* | **`12.515`** | **`22,69%`** | Tương đương mức nhạy của cộng ngang |
| Có ở *Decoz A* nhưng cả `2` cách tắt bỏ sót | **`5.958`** | **`10,80%`** | Giải thích vì sao hai báo cáo khác nhau thường xuyên |

- **Phân rã `7.440` ngày lệch giữa *Decoz A* và *cộng ngang 8 chữ số*:**
  - `Decoz 2` vs `Cộng ngang 11`: **`1.709`** ngày (`Decoz 11` vs `2`: **`1.172`** ngày).
  - `Decoz 6` vs `Cộng ngang 33`: **`1.708`** ngày (`Decoz 33` vs `6`: **`110`** ngày — **gấp `15,5` lần**).
  - `Decoz 4` vs `Cộng ngang 22`: **`1.687`** ngày (`Decoz 22` vs `4`: **`1.054`** ngày).

---

## 3. Kết quả chi tiết `TN31` — Phân bố nền chính xác (`1900–2050`, `55.152` ngày)

### 3.1. Số Đường Đời (*Decoz cách A*) — Tổng Số Chủ `11/22/33`: **`5.582` (`10,12%`)**

| Đường Đời | `1` | `2` | `3` | `4` | `5` | `6` | `7` | `8` | `9` | `11` | `22` | `33` |
|:---: |:---: |:---: |:---: |:---: |:---: |:---: |:---: |:---: |:---: |:---: |:---: |:---: |
| **Số ngày** | `6.129` | `2.676` | `6.126` | `4.333` | `6.127` | `5.789` | `6.129` | `6.130` | `6.131` | `3.450` | `1.793` | `339` |
| **Tỷ lệ** | `11,11%` | **`4,85%`** | `11,11%` | **`7,86%`** | `11,11%` | `10,50%` | `11,11%` | `11,11%` | `11,12%` | **`6,26%`** | **`3,25%`** | **`0,61%`** |

- **Phân bố *Bài học kèm* (`13.900` ngày = `25,20%`):** `13`: **`3.583` (`6,50%`)** · `14`: **`3.554` (`6,44%`)** · `16`: **`3.674` (`6,66%`)** · `19`: **`3.089` (`5,60%`)**.

### 3.2. Bốn *Thách Thức* (`C1–C4`, thang `0..8`) — Bất đối xứng mạnh ở `C3`

| Số | `C1` | `C2` | **`C3` (Chính)** | `C4` |
|:---: |:---: |:---: |:---: |:---: |
| **`0`** | `6.228` (`11,29%`) | `6.137` (`11,13%`) | **`8.566` (`15,53%`)** | `6.148` (`11,15%`) |
| **`1`** | `11.174` (`20,26%`) | `10.882` (`19,73%`) | **`14.310` (`25,95%`)** | `10.762` (`19,51%`) |
| **`2`** | `9.060` (`16,43%`) | `9.503` (`17,23%`) | **`11.000` (`19,94%`)** | `9.276` (`16,82%`) |
| **`3`** | `7.701` (`13,96%`) | `8.093` (`14,67%`) | `7.866` (`14,26%`) | `7.696` (`13,95%`) |
| **`4`** | `6.493` (`11,77%`) | `6.742` (`12,22%`) | `5.819` (`10,55%`) | `6.675` (`12,10%`) |
| **`5`** | `5.436` (`9,86%`) | `5.507` (`9,99%`) | `3.816` (`6,92%`) | `5.590` (`10,14%`) |
| **`6`** | `4.530` (`8,21%`) | `4.160` (`7,54%`) | `2.415` (`4,38%`) | `4.542` (`8,24%`) |
| **`7`** | `3.020` (`5,48%`) | `2.748` (`4,98%`) | `1.017` (`1,84%`) | `2.961` (`5,37%`) |
| **`8`** | `1.510` (`2,74%`) | `1.380` (`2,50%`) | **`343` (`0,62%`)** | `1.502` (`2,72%`) |

- Ở **`P1` (`Đỉnh Cao 1`)**: số `2` tụt xuống `3,56%` (`1.963`) vì nhường `4.228` (`7,67%`) cho Số Chủ `11`; `P1 = 22` chiếm `0,55%` (`302`), `P1 = 33` chiếm `0,27%` (`151`).
- Ở **`P2` (`Đỉnh Cao 2`)**: `11` chiếm `8,48%` (`4.675`), `22` chiếm `0,29%` (`162`), `33` chiếm `0,45%` (`247`).

---

## 4. Bảng phân loại 3 cột cho người đọc Thần Số Học

| 🟢 1. Đã chứng minh chắc chắn | 🟡 2. Gợi ý ứng dụng tiếp theo | 🔴 3. Ngộ nhận / ảo giác hiếm-giả cần bỏ |
|:--- |:--- |:--- |
| **`0/55.152`** ngày lệch số đơn `1..9` giữa 3 cách cộng Đường Đời (`mod 9` bất biến); toàn bộ **`20,90%`** khác biệt chỉ đến từ Số Chủ `11/22/33` | Có thể gắn dòng tỷ lệ nền ngắn cho nhãn *Bài học kèm* (`25,20%` dân số) và *Thách Thức Chính `C3 = 1`* (`25,95%`) ngay trên báo cáo web | Cho rằng «mang Bài học kèm `13/14/16/19` là nghiệp hiếm» (thực tế **`1/4`** dân số đều có) hoặc coi `Thách Thức 1` là dấu hiệu đặc biệt (`25,95%` gặp!) |
| *Đường Đời `33`* thực sự hiếm (**`0,61%`**) theo chuẩn *Decoz A*; cách cộng ngang 8 chữ số thổi phồng mạnh `33` (lệch `1.708` vs `110` ngày) | Luôn ghi rõ **chuẩn Decoz A** cạnh mỗi báo cáo để người đọc tự đối chiếu khi thấy khác các công cụ cộng ngang | Hoảng hốt hoặc thấy «bài viết sai hết» khi hai trang cho khác nhau giữa `33` và `6`, hoặc `11` và `2` — đó là hệ quả quy ước cộng chứ không phải lỗi số học đơn |


# Chương 13 — Toàn Cảnh 354 Ngày Đinh Mùi 2027 & 3.600 Cặp Xông Đất

> **Số liệu gốc:** bộ số liệu thực chứng (`8.502 B`, SHA-256 `a5be0a434da291c05366ecc98d32b811f4dd6f09909eb1481ce41fbb6846ac34`)
> **Kỷ luật dữ liệu:** `100%` tất định từ lịch thiên văn chuẩn (múi giờ Việt Nam, UTC+7) và bảng cổ điển phạm vi công cộng. Không chứa dữ liệu cá nhân, không gọi mô hình ngôn ngữ trả phí.

---

## 1. Tóm tắt điều hành (3 phát hiện chính)

1. **`TN32` — Cấu trúc trọn năm âm lịch Đinh Mùi `2027` (`2027-02-06` → `2028-01-25`):** Đúng **`354` ngày**, **`6` tháng đủ (`30` ngày)**, **`6` tháng thiếu (`29` ngày)** và **`0` tháng nhuận** (Tết Mậu Thân `2028` rơi vào **`2028-01-26`**; tháng Chạp `2027` cũng là tháng thiếu `29` ngày).
2. **`TN32` — Tỷ lệ nền Hoàng Đạo và cờ kỵ cả năm:** Toàn năm có **`179/354` (`50,56%`)** ngày *Hoàng Đạo*, **`133/354` (`37,57%`)** ngày mang ít nhất `1` cờ kỵ dân gian (*Tam Nương* `72`, *Nguyệt Kỵ* `36`, *Nguyệt Phá* `29`, *Dương Công Kỵ Nhật* `13`), và **`107/354` (`30,23%`)** ngày **Hoàng Đạo sạch cờ** (cứ `~3,3` ngày lại có `1` ngày, trong đó `79` ngày có điểm tổng dương).
3. **`TN33` — Đối xứng tuyệt đối `12` Địa chi gia chủ trên `60×60 = 3.600` cặp xông đất `2027`:** Điểm trung bình của **mọi `12/12` con giáp gia chủ đều bằng đúng `0,967`** (`min = max = 0,967`). Riêng tuổi **Mùi** (trùng địa chi năm `2027`) có **`275/300` (`91,67%`)** khách sạch xung (chỉ tránh `1` chi *Sửu*), trong khi `11` tuổi còn lại đều có đúng **`250/300` (`83,33%`)** — cộng tổng chính xác **`3.025/3.600` (`84,03%`)**.

---

## 2. Kết quả chi tiết `TN32` — Toàn bộ `12` tháng âm lịch năm Đinh Mùi `2027`

| Tháng ÂL | Loại | Số ngày | Dương lịch | Hoàng Đạo | Có cờ kỵ | Hoàng Đạo sạch cờ | Ngày sạch nổi bật (điểm) |
|:---: |:---: |:---: |:---: |:---: |:---: |:---: |:---: |
| **`1`** | đủ | `30` | `2027-02-06` → `2027-03-07` | `16` | `11` | `11` | `2027-02-24` (`3`) |
| **`2`** | đủ | `30` | `2027-03-08` → `2027-04-06` | `14` | `12` | `7` | `2027-03-17` (`3`) |
| **`3`** | thiếu | `29` | `2027-04-07` → `2027-05-05` | `15` | `11` | `10` | `2027-04-08` (`3`) |
| **`4`** | đủ | `30` | `2027-05-06` → `2027-06-04` | `15` | `10` | `8` | `2027-05-15` (`3`) |
| **`5`** | thiếu | `29` | `2027-06-05` → `2027-07-03` | `13` | `10` | `7` | `2027-06-29` (`3`) |
| **`6`** | thiếu | `29` | `2027-07-04` → `2027-08-01` | `15` | `10` | `11` | `2027-07-07` (`3`) |
| **`7`** | đủ | `30` | `2027-08-02` → `2027-08-31` | `15` | `12` | `9` | `2027-08-11` (`3`) |
| **`8`** | thiếu | `29` | `2027-09-01` → `2027-09-29` | `15` | `11` | `9` | `2027-09-04` (`3`) |
| **`9`** | thiếu | `29` | `2027-09-30` → `2027-10-28` | `16` | `13` | `8` | `2027-10-07` (`3`) |
| **`10`** | đủ | `30` | `2027-10-29` → `2027-11-27` | `14` | `10` | `9` | `2027-11-01` (`3`) |
| **`11`** | đủ | `30` | `2027-11-28` → `2027-12-27` | `16` | `11` | `10` | `2027-12-06` (`3`) |
| **`12`** | thiếu | `29` | `2027-12-28` → `2028-01-25` | `15` | `12` | `8` | `2028-01-05` (`3`) |
| **Tổng** | `6` đủ / `6` thiếu | **`354`** | `2027-02-06` → `2028-01-25` | **`179` (`50,56%`)** | **`133` (`37,57%`)** | **`107` (`30,23%`)** | `79` ngày điểm dương |

- **Phân rã lượt cờ kỵ (một ngày có thể trùng nhiều cờ):** *Tam Nương* **`72`** · *Nguyệt Kỵ* **`36`** · *Nguyệt Phá* **`29`** · *Dương Công Kỵ Nhật* **`13`**.
- **Phân bố `12` Kiến Trừ:** đều từ `28` đến `31` ngày (*Chấp/Khai/Định*: `31`; *Bình/Thành*: `30`; *Bế/Mãn/Nguy/Phá/Trừ*: `29`; *Kiến/Thu*: `28`).

---

## 3. Kết quả chi tiết `TN33` — Đối xứng `3.600` cặp Hoa Giáp xông đất năm `2027`

- **Phân tầng tổng thể (`3.600` cặp):** *Không xung* **`3.025` (`84,03%`)** · *Ưu tiên cao* (`>= 5` điểm, sạch xung) **`548` (`15,22%`)** · *Khá hòa* **`1.417` (`39,36%`)** · *Trung bình / lưu ý* **`1.060` (`29,44%`)** · *Nên tránh xung* **`575` (`15,97%`)**.

| Chi gia chủ | Số cặp | Sạch xung / `300` | Tỷ lệ sạch xung | `Ưu tiên cao` (`>= 5` đ) | Điểm TB |
|:---: |:---: |:---: |:---: |:---: |:---: |
| **Tý** | `300` | `250` | `83,33%` | `31` (`10,33%`) | `0,967` |
| **Sửu** | `300` | `250` | `83,33%` | `40` (`13,33%`) | `0,967` |
| **Dần** | `300` | `250` | `83,33%` | `54` (`18,00%`) | `0,967` |
| **Mão** | `300` | `250` | `83,33%` | `53` (`17,67%`) | `0,967` |
| **Thìn** | `300` | `250` | `83,33%` | `40` (`13,33%`) | `0,967` |
| **Tỵ** | `300` | `250` | `83,33%` | `36` (`12,00%`) | `0,967` |
| **Ngọ** | `300` | `250` | `83,33%` | `50` (`16,67%`) | `0,967` |
| **Mùi** | `300` | **`275`** | **`91,67%`** | `55` (`18,33%`) | `0,967` |
| **Thân** | `300` | `250` | `83,33%` | `43` (`14,33%`) | `0,967` |
| **Dậu** | `300` | `250` | `83,33%` | `42` (`14,00%`) | `0,967` |
| **Tuất** | `300` | `250` | `83,33%` | `57` (`19,00%`) | `0,967` |
| **Hợi** | `300` | `250` | `83,33%` | `47` (`15,67%`) | `0,967` |

---

## 4. Bảng phân loại 3 cột cho người đọc năm `2027`

| 🟢 1. Đã chứng minh chắc chắn | 🟡 2. Gợi ý ứng dụng tiếp theo | 🔴 3. Ngộ nhận cần bỏ |
|:--- |:--- |:--- |
| Năm Đinh Mùi `2027` có **`354` ngày** (`6` đủ / `6` thiếu, `0` nhuận, kết thúc `29` Chạp ngày `2028-01-25`) và **`107` ngày Hoàng Đạo sạch cờ (`30,23%`)** | Có thể bổ sung lịch tóm tắt `12` ngày nổi bật nhất theo từng tháng âm lịch `2027` lên trang Trạch Nhật | Nghĩ rằng «cả năm khó tìm ngày lành» (thực tế mỗi tháng đều có **`7–11`** ngày Hoàng Đạo sạch cờ!) |
| Mọi `12/12` con giáp gia chủ có **điểm xông đất trung bình bằng hệt nhau (`0,967`)**; tuổi *Mùi* có **`91,67%`** khách sạch xung nhờ trùng chi năm | Dùng bảng đối xứng khi tư vấn gia đình có nhiều thế hệ tránh hiểu nhầm có tuổi «khắc cả làng» | Tưởng rằng «năm `2027` chỉ một vài tuổi có khách xông đất đẹp» (tỷ lệ *Ưu tiên cao* đạt `10,33%–19,00%` ở mọi chi!) |


# Chương 14 — Giờ Mặt Trời Thật 2027 & Lịch Sử Đổi Giờ 1943–1975

- **Mã thí nghiệm:** `TN34–TN35` · **Dữ liệu gốc:** bộ dữ liệu kiểm chứng (`6.187 B`, SHA-256: `8e5e82dd23825951dbaf07c723e6b454944301cf247e060b3e70f7be38cd7021`)
- **Phạm vi:** `0` dữ liệu cá nhân, `0` gọi mô hình ngôn ngữ lớn trả phí, tái lập 100% từ mã nguồn thiên văn và bảng múi giờ công cộng của YI-Chronos (bộ dữ liệu kiểm chứng, bộ dữ liệu kiểm chứng).

## Tóm tắt kết quả cốt lõi

1. **Giờ Mặt Trời Thật không phải chuyện "chỉnh vài phút cho đẹp":** trong năm 2027 (`525.600` phút), riêng **Phương trình thời gian** (độ lệch do quỹ đạo elip và độ nghiêng trục Trái Đất) dao động từ **`-14,60` phút** (`2027-02-13`) đến **`+16,45` phút** (`2027-10-30`), đủ làm **`6,03%`** số phút trong năm ngay tại kinh tuyến chuẩn `105°E` đổi canh giờ. Tại **Phú Yên** (`109,30°E`), độ lệch tổng hợp lên tới **`+34` phút**, khiến **`14,34%`** số phút trong năm đổi Chi giờ và **`1,20%`** số phút đổi ranh ngày dương/mốc `23:00` Tý sớm.
2. **Tại thời điểm Lập Xuân Đinh Mùi (`2027-02-04 08:45:59`), cả `6/6` mốc Việt Nam đều giữ nguyên giờ Thìn:** do Phương trình thời gian đầu tháng 2 âm mạnh (`-14,08` phút), giờ Mặt Trời thật lùi lại ở hầu hết các tỉnh (chỉ cộng `+3` phút ở Phú Yên → `08:48:59`, vẫn cách ranh giờ Tỵ `09:00` đúng `11` phút).
3. **Lịch sử đổi giờ Việt Nam `1943–1975` (`12.053` ngày) tạo sai số lớn gấp nhiều lần kinh độ:** ở **miền Nam**, **`9.630/12.053` (`79,90%`)** số ngày đồng hồ pháp định chạy sớm `+1` hoặc `+2` tiếng (nếu quên quy đổi, trung bình **`40,66%`** khung giờ bị lệch `1` cung canh); ở **miền Bắc**, **`3.715/12.053` (`30,82%`)** số ngày chạy sớm (`16,12%` khung giờ bị lệch). Có **`5.915` ngày (`49,07%`)** hai miền dùng múi giờ khác nhau, và **`636` ngày (`5,28%`)** ở miền Nam sổ múi giờ quốc tế khác với bảng sách cổ.

---

## Thí nghiệm `TN34` — Giờ Mặt Trời Thật trên `525.600` phút năm 2027

### 1) Độ lệch Phương trình thời gian & kiểm chứng sai số xấp xỉ
- Công thức xấp xỉ 3 số hạng trong hệ thống (bộ dữ liệu kiểm chứng):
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
| Điện Biên | `103,02` | `-7,92` | `-23.. +9` | `10,21` | `44.700` (`8,50%`) | `3.725` (`0,71%`) | `08:23:59` (`-22p`) | Không |
| Kinh tuyến chuẩn `105°E` | `105,00` | `0,00` | `-15.. +16` | `7,24` | `31.692` (`6,03%`) | `2.641` (`0,50%`) | `08:31:59` (`-14p`) | Không |
| Hà Nội | `105,85` | `+3,40` | `-11.. +20` | `7,53` | `32.964` (`6,27%`) | `2.747` (`0,52%`) | `08:34:59` (`-11p`) | Không |
| TP.HCM | `106,70` | `+6,80` | `-8.. +23` | `8,86` | `38.796` (`7,38%`) | `3.233` (`0,62%`) | `08:38:59` (`-7p`) | Không |
| Đà Nẵng | `108,22` | `+12,88` | `-2.. +29` | `13,09` | `57.336` (`10,91%`) | `4.778` (`0,91%`) | `08:44:59` (`-1p`) | Không |
| Phú Yên | `109,30` | `+17,20` | `+3.. +34` | `17,21` | `75.372` (`14,34%`) | `6.281` (`1,20%`) | `08:48:59` (`+3p`) | Không |

*(Ghi chú: trong cả `6/6` mốc, vòng lặp đối chiếu trực tiếp đủ `1.440` phút ở ngày cực tiểu và ngày cực đại đều khớp chính xác công thức ranh canh giờ — `đã đối chiếu chéo vòng lặp từng phút`. Ở Mùng 1 Tết `2027-02-06`, độ lệch tổng hợp lần lượt là `-22`, `-14`, `-11`, `-7`, `-1`, `+3` phút.)*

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
- **Mâu thuẫn giữa sổ múi giờ quốc tế và bảng sách cổ (*sách đối chiếu* / Vô Long) ở miền Nam:** **`636 / 12.053` ngày (`5,28%`)** — chứng minh thiết kế ghi rõ `khac` để đối chiếu song song hai giờ (thay vì đoán một) là quyết định đúng đắn về mặt phương pháp.

---

## Bảng phân loại 3 cột

| 1. Đã chứng minh chắc chắn | 2. Giả thuyết mở đợt sau (kèm điều kiện bác bỏ) | 3. Ngộ nhận cần tránh |
|---|---|---|
| Phương trình thời gian tại Việt Nam năm 2027 lệch `-14,60..+16,45` phút, làm `6,03%` số phút ở `105°E` và `14,34%` ở Phú Yên đổi Chi giờ. | Đo thực nghiệm xem công thức NOAA/Meeus thay cho xấp xỉ 3 số hạng có cải thiện đáng kể tỷ lệ phân loại giờ ranh `< 2` phút (bác bỏ nếu tỷ lệ đổi Chi giờ toàn năm khác `< 0,05%`). | Cho rằng dùng chung giờ đồng hồ `UTC+7` cho cả Điện Biên lẫn Phú Yên không ảnh hưởng Chi giờ (thực tế biên độ tối đa chênh nhau tới **`25,12` phút** kinh độ). |
| Lập Xuân `2027-02-04 08:45:59` giữ nguyên giờ Thìn ở cả `6/6` mốc kinh độ Việt Nam. | Đánh giá ảnh hưởng đồng hồ địa phương trên bảng các năm có Lập Xuân rơi sát phút `:50–:59` của giờ lẻ (`2020–2050`). | Tưởng rằng Lập Xuân 2027 rơi vào giờ Tỵ ở miền Trung/Nam Trung Bộ (thực tế `EoT = -14,08` phút kéo lùi về `08:44:59` ở Đà Nẵng và `08:48:59` ở Phú Yên). |
| `1943–1975`: miền Nam có `79,90%` ngày chạy sớm (quên lùi làm lệch `40,66%` khung giờ), `49,07%` ngày hai miền khác giờ, `5,28%` ngày sổ múi giờ quốc tế khác sách cổ. | Không mở thêm giả thuyết dữ liệu cá nhân; tiếp tục giữ bắt buộc lớp quy đổi giờ lịch sử chuẩn học thuật trích dẫn minh bạch ở mọi cổng lập lá. | Coi mọi ngày sinh `1943–1975` dùng thẳng giờ trên giấy là chính xác, hoặc tự ý chọn 1 nguồn duy nhất trong `5,28%` ngày còn bất đồng giữa sổ múi giờ quốc tế và sách cổ. |


# Chương 15 — 51 Kỳ Lập Xuân (2000–2050) & 4 Mùa Kepler

- **Mã thí nghiệm:** `TN36–TN37` · **Dữ liệu gốc:** bộ dữ liệu kiểm chứng (`7.198 B`, SHA-256: `3183a741f629dc2c9761ae9a78058fb83ccc1c0fecdae070e118937011c24c76`)
- **Phạm vi:** `0` dữ liệu cá nhân, `0` gọi mô hình ngôn ngữ lớn trả phí, tái lập 100% từ mã nguồn thiên văn và âm lịch công cộng (bộ tính tiết khí, bộ dữ liệu kiểm chứng, bộ dữ liệu kiểm chứng).

## Tóm tắt kết quả cốt lõi

1. **Trong `51` năm (`2000–2050`), Lập Xuân chia đối xứng quanh Tết Nguyên Đán:** **`25` năm (`49,02%`)** Lập Xuân đến trước Tết, **`1` năm** trùng đúng ngày Tết, và **`25` năm (`49,02%`)** đến sau Tết (chênh lệch `Tết − Lập Xuân` nằm trong `[-13, +15]` ngày).
2. **Đà Nẵng là điểm cân bằng bất ngờ vào dịp Lập Xuân, còn Điện Biên dễ lệch nhất:** vì Phương trình thời gian (`EoT`) đầu tháng 2 khoảng `-14` phút triệt tiêu gần trọn độ lệch kinh độ `+12,88` phút của Đà Nẵng, **`0/51` (`0,00%`)** năm Lập Xuân ở Đà Nẵng bị đổi Chi giờ, trong khi **Điện Biên** bị đổi **`10/51` (`19,61%`)** năm (và năm **`2042`** đổi cả ngày dương). Tính gộp cả `6` mốc, **`11/51`** năm có ít nhất `1` mốc bị lật Chi giờ Lập Xuân.
3. **So sánh `EoT` xấp xỉ 3 số hạng với Spencer (1971) / NOAA và đối chiếu lại bằng Meeus Eq. 28.3:** công thức **Spencer (1971) / NOAA** (tính theo phút làm tròn nguyên) cho `2` ca lật Chi giờ (`2004` Phú Yên `+3` → `+4` phút, `2025` Hà Nội `-11` → `-10` phút); tuy nhiên khi kiểm định lại bằng **Meeus Eq. 28.3 thật**, **`2004` Phú Yên KHÔNG lật** (`EoT = -13,8975`, tổng `+3,3025` → `+3` phút, `18:59:30`, vẫn **Dậu**), còn **`2025` Hà Nội** chỉ lật do làm tròn phút nguyên (`-10,5539` → `-11` vs `-10,4516` → `-10`; tính giây thực **`20:59:45`** vẫn **Tuất** — **`0/306`** ca lật theo giây thực).
4. **Đo `50` chu kỳ trọn (`2000–2049`), mùa Hạ dài hơn mùa Đông `5,3420` ngày (`+6,03%`):** tổng năm nhiệt đới trung bình đúng **`365,2425`** ngày, bác bỏ giả định chia đều `25%` mỗi mùa trong mọi kiểm định tỷ lệ nền Bát Tự.

---

## Thí nghiệm `TN36` — `51` kỳ Lập Xuân (`2000–2050`) qua `6` mốc kinh độ Việt Nam

### 1) Phân bố Lập Xuân so với Mùng 1 Tết
- **Lập Xuân trước Tết:** **`25/51`** (`49,02%`).
- **Lập Xuân trùng đúng ngày Tết:** **`1/51`**.
- **Lập Xuân sau Tết:** **`25/51`** (`49,02%`).
- **Khoảng chênh `Tết − Lập Xuân`:** **`-13` ngày** đến **`+15` ngày**.

### 2) Tỷ lệ năm Lập Xuân bị lật Chi giờ / ngày dương khi đổi sang Giờ Mặt Trời Thật

| Địa danh | Kinh độ (°E) | Số năm lật Chi giờ (`/51`) | Tỷ lệ | Số năm lật ngày dương | Năm tiêu biểu |
|---|---:|---:|---:|---:|---|
| Điện Biên | `103,02` | **`10`** | `19,61%` | `1` (`2042`) | `2003` (Mùi→Ngọ), `2013` (Tý→Hợi), `2014` (Mão→Dần) |
| Kinh tuyến chuẩn `105°E` | `105,00` | **`8`** | `15,69%` | `1` (`2042`) | `2003` (Mùi→Ngọ), `2013` (Tý→Hợi), `2014` (Mão→Dần) |
| Hà Nội | `105,85` | **`6`** | `11,76%` | `0` | `2003` (Mùi→Ngọ), `2014` (Mão→Dần), `2025` (Hợi→Tuất) |
| TP.HCM | `106,70` | **`5`** | `9,80%` | `0` | `2003` (Mùi→Ngọ), `2014` (Mão→Dần), `2026` (Dần→Sửu) |
| Đà Nẵng | `108,22` | **`0`** | `0,00%` | `0` | — (cân bằng `EoT ≈ -14p` vs kinh độ `+12,88p`) |
| Phú Yên | `109,30` | **`1`** | `1,96%` | `0` | `2015` (Tỵ→Ngọ, `10:58:26 → 11:01:26`) |

### 3) Kiểm định ngược sai số `EoT` (xấp xỉ 3 số hạng vs Spencer 1971 / NOAA & Meeus Eq. 28.3)
Trong `51` năm × `6` mốc = `306` phép thử Lập Xuân, công thức **Spencer (1971) / NOAA** (làm tròn phút nguyên) cho đúng **`2` trường hợp** lệch làm tròn `1` phút:
- **`2004` · Phú Yên** (`2004-02-04 18:56:12 UTC+7`): công thức hiện hành **`+3` phút (Dậu)** vs Spencer/NOAA **`+4` phút (Tuất)**.
- **`2025` · Hà Nội** (`2025-02-03 21:10:13 UTC+7`): công thức hiện hành **`-11` phút (Tuất)** vs Spencer/NOAA **`-10` phút (Hợi)**.

**Đính chính đối chiếu Meeus *Astronomical Algorithms* Eq. 28.3** (kiểm định `1992-10-13T00:00Z = +13,711` phút):
- **`2004` · Phú Yên:** `EoT = -13,8975`, tổng `+3,3025` → làm tròn **`+3` phút** (`18:59:30`), **vẫn Dậu (không lật)**.
- **`2025` · Hà Nội:** `EoT = -13,8516`, tổng `-10,4516` → làm tròn **`-10` phút** (Hợi), nhưng tính giây thực **`20:59:45` vẫn Tuất**.
- Tổng hợp cả `306` ca dưới Meeus Eq. 28.3: **`1/306`** lật khi làm tròn phút nguyên, **`0/306`** lật khi tính giây thực.

---

## Thí nghiệm `TN37` — Độ dài `4` mùa thiên văn (`50` chu kỳ trọn `2000–2049`, Định luật Kepler 2)

| Mùa thiên văn | Ranh tiết khí | Trung bình (ngày) | Ngắn nhất (ngày) | Dài nhất (ngày) | Tỷ trọng trong năm |
|---|---|---:|---:|---:|---:|
| **Xuân** | Lập Xuân → Lập Hạ | `90,6554` | `90,6317` | `90,6778` | `24,82%` |
| **Hạ** | Lập Hạ → Lập Thu | **`94,0025`** | `93,9898` | `94,0119` | **`25,74%`** |
| **Thu** | Lập Thu → Lập Đông | `91,9242` | `91,9021` | `91,9455` | `25,17%` |
| **Đông** | Lập Đông → Lập Xuân sau | **`88,6605`** | `88,6503` | `88,6704` | **`24,27%`** |
| **Tổng cộng** | Năm nhiệt đới | **`365,2425`** | — | — | `100,00%` |

- **Hạ − Đông:** **`+5,3420` ngày** (mùa Hạ dài hơn mùa Đông **`+6,03%`**), do Trái Đất chuyển động chậm hơn gần điểm viễn nhật (mùa Hạ Bắc bán cầu) và nhanh hơn gần điểm cận nhật (mùa Đông Bắc bán cầu).

---

## Bảng phân loại 3 cột

| 1. Đã chứng minh chắc chắn | 2. Giả thuyết mở đợt sau (kèm điều kiện bác bỏ) | 3. Ngộ nhận cần tránh |
|---|---|---|
| `2000–2050`: Lập Xuân trước Tết `25/51` (`49,02%`), trùng Tết `1/51` (`2038`), sau Tết `25/51` (`49,02%`). | Kiểm định nâng cấp hàm `EoT` trong sản phẩm sang Meeus Eq. 28.3 và giữ độ chính xác giây thực khi sát ranh giờ. | Nghĩ rằng «Tết luôn trước Lập Xuân» hoặc «giao Lập Xuân chỉ đổi ở `1` giờ thống nhất cho cả nước». |
| `11/51` năm có ít nhất `1` mốc Việt Nam lật Chi giờ Lập Xuân khi bật Giờ Mặt Trời Thật; Đà Nẵng `0/51` vs Điện Biên `10/51` (`19,61%`). | Lập bảng cảnh báo năm/giờ ranh `±15` phút ngay trên giao diện xem lá số cho sinh nhật sát Lập Xuân. | Đồng nhất chuỗi Spencer (1971) / NOAA với Meeus hoặc bỏ qua hiệu ứng làm tròn phút nguyên (`2004` Phú Yên không lật dưới Meeus; `0/306` lật theo giây thực). |
| `50` chu kỳ `2000–2049`: Hạ `94,0025` ngày vs Đông `88,6605` ngày (dài hơn `5,3420` ngày, **`+6,03%`**), tổng năm `365,2425` ngày. | Giữ hiệu chỉnh mùa không đều trong mọi phép kiểm tỷ lệ nền Chi tháng/Ngũ hành. | Giả định `4` mùa bằng nhau `25%/25%/25%/25%` khi tính xác suất nền Bát Tự. |


# Chương 16 — Trạch Nhật Hiệp Kỷ 151 Năm (55.152 Ngày) & 3 Kiểm Định Độc Lập

- **Mã thí nghiệm:** `TN38–TN39` · **Dữ liệu gốc:** bộ dữ liệu kiểm chứng (`3.800 B`, SHA-256: `c3c82d5e5916c874899a727ae07daea50f85a74eb26f1bde7d2b93af77ed2e4f`)
- **Phạm vi:** `0` dữ liệu cá nhân, `0` gọi mô hình ngôn ngữ lớn trả phí, tái lập 100% từ mã nguồn Trạch Nhật công cộng (bộ dữ liệu kiểm chứng).

## Tóm tắt kết quả cốt lõi

1. **Tỷ lệ nền chính xác trên toàn bộ `151` năm (`1900–2050`, `55.152` ngày):** **`Hoàng Đạo` = `50,01%` (`27.579`)**, **có cờ kỵ = `38,06%` (`20.993`)**, **`Hoàng Đạo sạch cờ` = `30,98%` (`17.085`)**, trong đó điểm dương = `24,11%` (`13.296`). Điểm tổng hợp có trung bình hơi âm **`-0,1744`** (biên độ `[-6, +3]`), với nhãn *Thuận lợi (tham khảo)* chỉ chiếm **`6.951/55.152` (`12,60%`)**.
2. **Năm Đinh Mùi `2027` (`354` ngày) hoàn toàn bình thường về lịch Trạch Nhật:** đối chiếu với nền `151` năm cho **`z = +0,211`** (Hoàng Đạo `50,56%`), **`z = -0,191`** (cờ kỵ `37,57%`), **`z = -0,306`** (Hoàng Đạo sạch cờ `30,23%`). Không có bất kỳ dấu hiệu «năm xấu khác thường» nào (`|z| <= 0,31`).
3. **Ba lớp chọn ngày (`Hoàng Đạo`, `cờ kỵ`, `28 Tú`, `12 Trực`) độc lập thống kê gần như tuyệt đối trên `55.152` ngày:**
   - `Hoàng Đạo` vs `cờ kỵ`: `38,05%` vs `38,08%` (**`χ² = 0,004`**, `df = 1`, `φ = -0,0003`).
   - `Hoàng Đạo` vs `28 Tú` (`cat`): **`50,00%` vs `50,00%`** (**`χ² = 0,000`**, `df = 1`, `φ = 0,0000`).
   - `Hoàng Đạo` vs `12 Trực`: **`χ² = 0,21`** (`df = 11`), mọi Trực nằm sát **`49,85%..50,14%`**.

---

## Thí nghiệm `TN38` — Tỷ lệ nền `151` năm (`1900–2050`, `55.152` ngày)

| Chỉ tiêu | Số ngày (`/55.152`) | Tỷ lệ |
|---|---:|---:|
| Ngày **Hoàng Đạo** | `27.579` | **`50,01%`** |
| Ngày có ít nhất `1` **cờ kỵ truyền thống** | `20.993` | **`38,06%`** |
| — *Tam Nương* | `11.206` | `20,32%` |
| — *Nguyệt Kỵ* | `5.603` | `10,16%` |
| — *Nguyệt Phá* | `4.589` | `8,32%` |
| — *Dương Công Kỵ Nhật* | `2.024` | `3,67%` |
| Ngày **Hoàng Đạo sạch cờ** | `17.085` | **`30,98%`** |
| Ngày **Hoàng Đạo sạch cờ** và `điểm tổng hợp > 0` | `13.296` | `24,11%` |
| `28 Tú` phân loại `cat` / `lưu ý` | `27.576` / `27.576` | `50,00%` / `50,00%` |
| `12 Trực` (cực tiểu *Phá* → cực đại *Khai / Định*) | `4.589..4.601` | `~8,33%`/Trực |

### Phân bố điểm & nhãn tổng hợp (`điểm tổng hợp ∈ [-6, +3]`, trung bình **`-0,1744`**)
- Điểm dương: **`38,62%`** · Điểm `0`: **`18,95%`** · Điểm âm: **`42,43%`**.
- Nhãn *Thuận lợi (tham khảo)*: **`6.951` (`12,60%`)** · *Bình hòa*: **`27.208` (`49,33%`)** · *Nên cân nhắc / ưu tiên việc gọn nhẹ*: **`20.993` (`38,06%`)**.

### Đối chiếu năm âm lịch Đinh Mùi `2027` (`354` ngày, Chuyên khảo 13) vs nền `151` năm

| Chỉ tiêu | Nền `151` năm | Đinh Mùi `2027` | Độ lệch chuẩn hóa `z` |
|---|---:|---:|---:|
| Hoàng Đạo | `50,01%` | `50,56%` | **`+0,211`** |
| Có cờ kỵ | `38,06%` | `37,57%` | **`-0,191`** |
| Hoàng Đạo sạch cờ | `30,98%` | `30,23%` | **`-0,306`** |

---

## Thí nghiệm `TN39` — Kiểm định độc lập thống kê (`χ²`) trên `55.152` ngày

| Cặp yếu tố | Bảng đếm / Tỷ lệ so sánh | `χ²` | Bậc tự do | Hệ số `φ` | Kết luận |
|---|---|---:|---:|---:|---|
| `Hoàng Đạo` × `Cờ kỵ` | Có cờ trên Hoàng Đạo: **`38,05%`** vs Hắc Đạo: **`38,08%`** | **`0,004`** | `1` | `-0,0003` | Độc lập |
| `Hoàng Đạo` × `28 Tú (cat)` | *Cát* trên Hoàng Đạo: **`50,00%`** vs Hắc Đạo: **`50,00%`** | **`0,000`** | `1` | `0,0000` | Độc lập tuyệt đối |
| `Hoàng Đạo` × `12 Trực` | Mọi Trực từ *Bế* **`49,85%`** đến *Chấp* **`50,14%`** | **`0,21`** | `11` | — | Độc lập |

*(Chú thích bảng `2×2`: `[Hắc sạch, Hắc cờ, Hoàng sạch, Hoàng cờ] = [17.074, 10.499, 17.085, 10.494]`; `[Hắc lưu ý, Hắc cát, Hoàng lưu ý, Hoàng cát] = [13.787, 13.786, 13.789, 13.790]`. Giá trị `χ²` sát `0` với `28 Tú` và `12 Trực` phản ánh sự triệt tiêu đại số giữa hai vòng tất định lệch pha đều mod `12` / mod `28`, không phải ngẫu nhiên lấy mẫu.)*

---

## Bảng phân loại 3 cột

| 1. Đã chứng minh chắc chắn | 2. Giả thuyết mở đợt sau (kèm điều kiện bác bỏ) | 3. Ngộ nhận cần tránh |
|---|---|---|
| Nền `151` năm (`55.152` ngày): Hoàng Đạo `50,01%`, có cờ kỵ `38,06%`, Hoàng Đạo sạch cờ `30,98%`, nhãn *Thuận lợi* `12,60%`, điểm TB `-0,1744`. | Đánh giá tỷ lệ nền riêng cho từng mục đích (*cưới hỏi*, *khai trương*, *động thổ*) xem quy tắc lọc có quá chặt (`< 5%`) hay không. | Nghĩ rằng «năm Đinh Mùi 2027 đặc biệt hiếm ngày lành» (`∣z∣ <= 0,31` so với nền `151` năm). |
| `Hoàng Đạo` hoàn toàn độc lập với `cờ kỵ` (`χ² = 0,004`), `28 Tú` (`χ² = 0,000`) và `12 Trực` (`χ² = 0,21`). | Không cần tìm mối liên hệ nội tại giữa `3` vòng lịch rời rạc; giữ nguyên hiển thị tách biệt từng lớp kèm tỷ lệ nền trên giao diện. | Tưởng rằng «chọn ngày Hoàng Đạo là tự động tránh được Tam Nương/Nguyệt Kỵ hoặc chắc chắn gặp sao Cát» (`38,05%` vẫn dính cờ kỵ, `50%` vẫn gặp sao *lưu ý*). |


# Chương 17 — 3 Mục Đích Tết (10 Năm) & Bất Đối Xứng Hỷ–Tài–Hạc Thần

- **Mã thí nghiệm:** `TN40–TN41` · **Dữ liệu gốc:** bộ dữ liệu kiểm chứng (`7.461 B`, SHA-256: `7614d5776d930a386d3e1fe1a7a96b9dfc7b337dddbc0a18e93cb4d6cc12a100`)
- **Phạm vi:** `0` dữ liệu cá nhân, `0` gọi mô hình ngôn ngữ lớn trả phí, tái lập 100% từ bộ tính ngày Tết công cộng (bộ lịch xuất hành Tết).

## Tóm tắt kết quả cốt lõi

1. **Ba mục đích Tết (`Xuất hành`, `Khai trương`, `Mở hàng`) không hề lọc quá chặt (`< 5%`):** trên **`10` năm (`2020–2029`, `3.653` ngày)**, nhãn *Rất thuận (tham khảo)* chiếm **`19,60%–23,84%`** (năm Đinh Mùi `2027`: **`20,90%–25,99%`**, tương đương **`74–92/354`** ngày — gần `1/4` cả năm).
2. **Ba mục đích trùng bậc phân loại tới `81,25%` (`2.968/3.653` ngày; `82,20%` năm `2027`):** riêng *Khai trương* và *Mở hàng* trùng nhau **`89,71%`** (`90,68%` năm `2027`); bậc *Nên cân nhắc* khóa cứng giống hệt nhau ở đúng **`37,94%`** (`1.386/3.653`) / **`37,57%`** (`133/354`) do cùng dùng `4` cờ kỵ truyền thống.
3. **Hướng *Hỷ Thần* và *Tài Thần* bất đối xứng mạnh trên `8` phương (không phải `12,5%` đều nhau):**
   - **Hỷ Thần** chỉ xuất hiện ở **`5/8` hướng** (`12/60 = 20,00%` mỗi hướng); **`Chính Bắc`, `Chính Tây`, `Chính Đông` bằng `0,00%` vĩnh viễn** (`0/60`, `0/354`).
   - **Tài Thần** chỉ xuất hiện ở **`7/8` hướng** (**`Đông Bắc` bằng `0,00%` vĩnh viễn**); `Chính Đông`, `Tây Nam`, `Đông Nam` gấp đôi (`12/60 = 20,00%`) so với `4` hướng còn lại (`6/60 = 10,00%`).
4. **Gần `1/4` số ngày trong năm, *Hạc Thần* đóng trùng phương *Hỷ Thần* hoặc *Tài Thần*:** **`14/60` (`23,33%`)** trên một vòng Hoa Giáp và **`83/354` (`23,45%`)** trong năm Đinh Mùi `2027` (trong đó `6` ngày trùng cùng lúc cả hai phương). Bộ cảnh báo trùng phương khớp chính xác **`83/83` (`100%`)**.

---

## Thí nghiệm `TN40` — Tỷ lệ nền `3` mục đích chọn ngày Tết

### 1) So sánh `354` ngày năm Đinh Mùi `2027` vs `3.653` ngày (`2020–2029`)

| Mục đích | *Rất thuận* (`2027`) | *Rất thuận* (`10` năm) | Hoàng Đạo sạch & *Rất thuận* (`2027` / `10` năm) | *Thuận* (`2027` / `10` năm) | *Bình hòa* (`2027` / `10` năm) | *Nên cân nhắc* (`2027` / `10` năm) | Điểm TB (`2027` / `10` năm) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Xuất hành đầu xuân** | `92` (`25,99%`) | `871` (`23,84%`) | `58` (`16,38%`) / `619` (`16,94%`) | `13,56%` / `15,88%` | `22,88%` / `22,34%` | `37,57%` / `37,94%` | `+0,3588` / `+0,3340` |
| **Khai trương đầu năm** | `79` (`22,32%`) | `730` (`19,98%`) | `53` (`14,97%`) / `518` (`14,18%`) | `12,43%` / `15,14%` | `27,68%` / `26,94%` | `37,57%` / `37,94%` | `+0,0367` / `+0,0022` |
| **Mở hàng lấy vía** | `74` (`20,90%`) | `716` (`19,60%`) | `52` (`14,69%`) / `506` (`13,85%`) | `17,80%` / `17,11%` | `23,73%` / `25,35%` | `37,57%` / `37,94%` | `+0,1836` / `+0,1686` |

- **Độ đồng thuận bậc giữa `3` mục đích:** trùng cả `3` ở **`291/354` (`82,20%`)** năm `2027` và **`2.968/3.653` (`81,25%`)** giai đoạn `10` năm; riêng *Khai trương* vs *Mở hàng* trùng **`321/354` (`90,68%`)** và **`3.277/3.653` (`89,71%`)**.
- **Biên độ điểm:** `[-7, +5]` trên năm `2027` và `[-8, +5]` trên `10` năm (`2020–2029`).

---

## Thí nghiệm `TN41` — Bất đối xứng `8` hướng & đụng độ *Hỷ – Tài – Hạc Thần*

### 1) Tần suất chính xác từng phương trên `60` ngày Hoa Giáp & `354` ngày năm `2027`

| Phương vị | *Hỷ Thần* (`60` ngày / `2027`) | *Tài Thần* (`60` ngày / `2027`) | *Hạc Thần* (`60` ngày / `2027`) |
|---|---:|---:|---:|
| **Chính Bắc** | **`0`** (`0,00%`) / `0` | `6` (`10,00%`) / `36` | `5` (`8,33%`) / `30` |
| **Chính Nam** | `12` (`20,00%`) / `71` | `6` (`10,00%`) / `36` | `5` (`8,33%`) / `30` |
| **Chính Tây** | **`0`** (`0,00%`) / `0` | `6` (`10,00%`) / `35` | `5` (`8,33%`) / `30` |
| **Chính Đông** | **`0`** (`0,00%`) / `0` | **`12`** (`20,00%`) / `72` | `5` (`8,33%`) / `29` |
| **Tây Bắc** | `12` (`20,00%`) / `70` | `6` (`10,00%`) / `35` | `6` (`10,00%`) / `36` |
| **Tây Nam** | `12` (`20,00%`) / `71` | **`12`** (`20,00%`) / `70` | `6` (`10,00%`) / `36` |
| **Đông Bắc** | `12` (`20,00%`) / `71` | **`0`** (`0,00%`) / `0` | `6` (`10,00%`) / `31` |
| **Đông Nam** | `12` (`20,00%`) / `71` | **`12`** (`20,00%`) / `70` | `6` (`10,00%`) / `36` |
| **Tại Thiên (lên trời)** | — | — | **`16`** (`26,67%`) / `96` (`27,12%`) |

### 2) Tần suất đụng độ *Hạc Thần* với *Hỷ Thần* / *Tài Thần*
- Trùng **Hỷ Thần**: **`7/60` (`11,67%`)** · năm `2027`: **`41/354` (`11,58%`)**.
- Trùng **Tài Thần**: **`8/60` (`13,33%`)** · năm `2027`: **`48/354` (`13,56%`)**.
- Trùng **ít nhất 1 trong 2**: **`14/60` (`23,33%`)** · năm `2027`: **`83/354` (`23,45%`)** (trong đó `1/60` ngày và `6/354` ngày trùng cùng lúc cả *Hỷ* lẫn *Tài*).
- **Kiểm chứng ghi chú cảnh báo:** `số ngày có cảnh báo trùng phương` khớp tuyệt đối **`14/14`** (`60` ngày) và **`83/83`** (`354` ngày).

---

## Bảng phân loại 3 cột

| 1. Đã chứng minh chắc chắn | 2. Giả thuyết mở đợt sau (kèm điều kiện bác bỏ) | 3. Ngộ nhận cần tránh |
|---|---|---|
| Cả `3` mục đích Tết đều có **`19,60%–23,84%`** ngày *Rất thuận* (`10` năm), trùng bậc **`81,25%`**, *Nên cân nhắc* cố định **`37,94%`**. | Kiểm thêm xem người dùng có hiểu nhầm tỷ lệ *Rất thuận* `~20–26%` là «ngày hiếm» nếu giao diện chưa ghi chú nền. | Nghĩ rằng «chọn ngày *Mở hàng* và *Khai trương* sẽ cho bảng hoàn toàn khác nhau» (thực tế trùng **`89,71%–90,68%`**). |
| *Hỷ Thần* chỉ có **`5/8`** hướng (`0%` ở Bắc/Tây/Đông), *Tài Thần* chỉ có **`7/8`** hướng (`0%` ở Đông Bắc); *Hạc Thần* đụng độ *Hỷ/Tài* **`23,33%–23,45%`** số ngày. | Bổ sung chú thích nền ngay trên màn hình phương vị Tết để giải thích vì sao có hướng không bao giờ là *Hỷ Thần* hay *Tài Thần*. | Tưởng rằng «*Hỷ Thần* và *Tài Thần* chia đều `12,5%` cho `8` hướng» hoặc «*Hạc Thần* hiếm khi trùng phương xuất hành» (gần `1/4` số ngày bị trùng). |


# Chương 18 — 12 Tiết Kepler, Tuổi Khởi Đại Vận & Kiểm Định McNemar 55 Lá

> **Chặng 114 (`TN42–TN43`)** · Thực chứng thiên văn **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · Tái lập tất định 100% từ lịch thiên văn `sxtwl` và bộ hàm tuổi khởi đại vận hiện hành.

---

## 1. Mục tiêu & phương pháp

Ba câu hỏi thực chứng chưa từng được đo đầy đủ trong chuyên ngành Bát Tự:

1. **(`TN42a`) Định luật Kepler 2 ảnh hưởng đến tuổi khởi đại vận tối đa như thế nào?** Đo trọn **`50` năm (`2000–2049`, `600` khoảng liên tiếp giữa `12` Tiết mở đầu tháng)** — *Lập xuân* qua *Kinh trập*, …, đến *Tiểu hàn* về *Lập xuân* — để tìm biên độ thực tế của phép quy đổi *"3 ngày = 1 tuổi, 1 ngày = 4 tháng, 1 canh giờ = 10 ngày"*.
2. **(`TN42b`) Hai lối đếm tuổi khởi vận lệch nhau bao nhiêu và có hở trần `10` tuổi hay không?** Quét toàn bộ năm **`2027` (`365` ngày × `12` mốc giữa canh giờ `00:00, 02:00, …, 22:00` × `2` chiều thuận/nghịch = `8.760` lượt, `múi giờ Việt Nam (Hồ Chí Minh, UTC+7)`)**, đối chiếu lối đếm **trọn giờ** (tr. 277) với lối đếm **cả hai đầu** (tr. 120).
3. **(`TN43`) Trên `55` lá ví dụ in sẵn tuổi khởi vận của học giả hiện đại, chênh lệch `37/55` vs `48/55` có ý nghĩa thống kê không, và có nhạy với múi giờ Việt Nam vs Bắc Kinh không?** Chạy **kiểm định chính xác McNemar hai phía** (phép thử nhị thức trên các cặp hai lối cho kết quả khác nhau) dưới cả hai múi giờ Việt Nam (kèm quy đổi lịch sử) và Bắc Kinh (`UTC+8`).

---

## 2. Kết quả `TN42a` — Độ dài `12` Tiết trên `50` năm (`2000–2049`, `600` khoảng)

Tổng độ dài trung bình cả `12` tháng tiết khí là **`365,2426` ngày/năm** (khớp năm nhiệt đới). Do quỹ đạo elip của Trái Đất (đi chậm ở viễn điểm mùa Hạ, đi nhanh ở cận điểm mùa Đông):

- **Tháng dài nhất:** **Ngọ** (*Mang chủng → Tiểu thử*) trung bình **`31,4250` ngày** (cực đại **`31,4288` ngày** → tuổi khởi vận chưa làm tròn **`10,4763`**, chi tiết **`10` tuổi `5` tháng `21` ngày = `125,70` tháng**).
- **Tháng ngắn nhất:** **Tý** (*Đại tuyết → Tiểu hàn*) trung bình **`29,4696` ngày** (cực tiểu **`29,4658` ngày**, cực đại **`29,4731` ngày** → chi tiết **`9` tuổi `9` tháng `27` ngày = `117,90` tháng**).
- **Biên độ mùa Hạ − mùa Đông:** **`+1,9554` ngày (`+6,64%`)**, tạo chênh lệch **`+7,80` tháng** (`~0,65` năm) về tuổi khởi đại vận tối đa. Có **`8/12` tháng** (*Mão → Tuất*) vượt mốc **`10,00` tuổi** theo phép chia chính xác, riêng **`4` tháng** (*Dần, Hợi, Tý, Sửu*) luôn dưới **`10,00` tuổi**.

| Tháng | Chi | Khoảng Tiết | Cực tiểu (ngày) | Trung bình (ngày) | Cực đại (ngày) | Cực đại / 3 | Cực đại chi tiết (tuổi–tháng–ngày) | Tổng tháng |
|---:|---|---|---:|---:|---:|---:|---|---:|
| 1 | Dần | Lập xuân → Kinh trập | `29,7408` | `29,7466` | `29,7525` | `9,9175` | `9–11–0` | `119,00` |
| 2 | Mão | Kinh trập → Thanh minh | `30,1855` | `30,1943` | `30,2027` | `10,0676` | `10–0–24` | `120,80` |
| 3 | Thìn | Thanh minh → Lập hạ | `30,7054` | `30,7145` | `30,7225` | `10,2408` | `10–2–27` | `122,90` |
| 4 | Tỵ | Lập hạ → Mang chủng | `31,1605` | `31,1678` | `31,1745` | `10,3915` | `10–4–21` | `124,70` |
| 5 | Ngọ | Mang chủng → Tiểu thử | `31,4202` | `31,4250` | `31,4288` | `10,4763` | `10–5–21` | `125,70` |
| 6 | Mùi | Tiểu thử → Lập thu | `31,4049` | `31,4097` | `31,4135` | `10,4712` | `10–5–20` | `125,67` |
| 7 | Thân | Lập thu → Bạch lộ | `31,1193` | `31,1262` | `31,1335` | `10,3778` | `10–4–16` | `124,53` |
| 8 | Dậu | Bạch lộ → Hàn lộ | `30,6503` | `30,6586` | `30,6663` | `10,2221` | `10–2–20` | `122,67` |
| 9 | Tuất | Hàn lộ → Lập đông | `30,1313` | `30,1394` | `30,1482` | `10,0494` | `10–0–18` | `120,60` |
| 10 | Hợi | Lập đông → Đại tuyết | `29,7007` | `29,7069` | `29,7141` | `9,9047` | `9–10–26` | `118,87` |
| 11 | Tý | Đại tuyết → Tiểu hàn | `29,4658` | `29,4696` | `29,4731` | `9,8244` | `9–9–27` | `117,90` |
| 12 | Sửu | Tiểu hàn → Lập xuân | `29,4804` | `29,4840` | `29,4865` | `9,8288` | `9–9–28` | `117,93` |

---

## 3. Kết quả `TN42b` — Quét năm `2027` (`8.760` lượt) & bất đối xứng trần `10` tuổi

| Chỉ số đo trên `8.760` lượt năm `2027` | Số lượt | Tỷ lệ |
|---|---:|---:|
| Làm tròn thô ra `0` được nâng lên `1` tuổi (sát giờ giao tiết) | `432` | `4,93%` |
| Làm tròn thô `>= 11` bị cắt xuống `10` tuổi (đếm trọn giờ) | `0` | `0,00%` |
| **Lối đếm cả hai đầu vọt lên `11` tuổi (chưa kẹp trần `10`)** | **`82`** | **`0,94%`** |
| Hai lối đếm cho hai tuổi khác nhau (`chênh = +1` tuổi) | **`2.740`** | **`31,28%`** |
| — Chiều thuận (`4.380` lượt) | `1.468` | `33,52%` |
| — Chiều nghịch (`4.380` lượt) | `1.272` | `29,04%` |
| Hai lối đếm trùng nhau (`chênh = 0` tuổi) | `6.020` | `68,72%` |

**Phát hiện kỹ thuật đáng lưu ý:**

- Với lối **trọn giờ**, **`0/8.760`** ca vượt `10` tuổi vì ngưỡng làm tròn `11` cần `31,50` ngày — lớn hơn cực đại thiên văn hiện tại (`31,4288` ngày). Do đó phân bố tuổi `3..9` phẳng gần như tuyệt đối (`861–864` lượt/tuổi), riêng tuổi **`1`** dồn **`1.296` lượt** (vì gộp cả `432` ca làm tròn `0` nâng lên `1`) và tuổi **`10`** chỉ có **`558` lượt**.
- Ngược lại, lối **cả hai đầu** cộng thêm `1` ngày lịch nên có thể chạm `32` ngày ở các tháng mùa Hạ (`>= 31,50` ngày) và **nhảy lên `11` tuổi (`82/8.760 = 0,94%`)** vì chưa kẹp trần `10` tuổi như nhánh chính (phân bố: tuổi `1` là `1.008`, tuổi `10` là `770`, tuổi `11` là **`82`**).
- Tỷ lệ bất đồng theo tháng dương lịch dao động từ **`21,67%`** (tháng `9`, `156/720`) đến **`37,90%`** (tháng `1`, `282/744`), tùy pha giữa giờ giao tiết với mốc nửa đêm dương lịch.

---

## 4. Kết quả `TN43` — Kiểm định chính xác McNemar trên `55` lá sách in sẵn

Đối chiếu toàn bộ `55` lá ví dụ công khai trong tài liệu đối chiếu hiện đại dưới hai cấu hình múi giờ: Việt Nam (có quy đổi giờ lịch sử) và Bắc Kinh (`UTC+8`). Kết quả **khớp tuyệt đối giữa hai múi giờ (`0/55` ca lệch tuổi trọn giờ, `0/55` ca lệch tuổi cả hai đầu, `0/55` ca đổi chiều vận)** và khớp nguyên vẹn mốc nền của kho.

| Lối đếm | Khớp đúng tuổi sách in | Khớp sai số `∣dự đoán − sách∣ <= 1` năm | Sai số tuyệt đối TB (`MAE`, năm) | Cặp bất đồng thắng |
|---|---:|---:|---:|---:|
| Đếm trọn giờ (tr. 277) | `37/55` (`67,27%`) | `54/55` (`98,18%`) | `0,4727` | `4` |
| Đếm cả hai đầu (tr. 120) | **`48/55` (`87,27%`)** | `54/55` (`98,18%`) | **`0,2727`** | **`15`** |

- Phân rã `55` lá: cả hai cùng đúng **`33`**, chỉ trọn giờ đúng **`4`**, chỉ cả hai đầu đúng **`15`**, cả hai cùng sai **`3`**. Tổng cặp bất đồng giữa hai lối là **`19/55` (`34,55%`)**.
- **Kiểm định chính xác McNemar hai phía (`4` vs `15`, `n = 19`):** **`p = 0,019211` (`< 0,05`)**. Có bằng chứng thống kê rõ ràng rằng các ví dụ in trong sách thiên về lối đếm **bao gồm cả ngày đầu lẫn ngày cuối** (tr. 120), bất chấp chính cuốn sách ghi quy tắc thành văn ở tr. 277 là đếm trọn đủ giờ.

---

## 5. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Quỹ đạo elip Kepler làm tháng **Ngọ** (`31,4250` ngày) dài hơn tháng **Tý** (`29,4696` ngày) đúng **`+1,9554` ngày (`+6,64%`)**, kéo tuổi khởi vận cực đại chênh **`+7,80` tháng** | Cân nhắc kẹp trần đồng bộ `min(10,...)` hoặc ghi chú rõ mốc `11` tuổi ở `82/8.760` (`0,94%`) ca mùa Hạ của lối đếm cả hai đầu (trong PR kỹ thuật riêng) | Cho rằng mọi tháng đều có tuổi khởi vận tối đa `10` tuổi tròn như nhau hoặc quy kết lối đếm cả hai đầu là *"sai hoàn toàn"* so với bản in sách |
| Năm `2027`, hai lối đếm lệch đúng `+1` tuổi ở **`2.740/8.760` (`31,28%`)** lượt; `0/8.760` ca trọn giờ vượt `10` tuổi nhưng `82/8.760` (`0,94%`) ca cả hai đầu vọt lên `11` tuổi | Kiểm chứng thêm trên tập ví dụ từ *Trích Thiên Tủy* hoặc các bản in khác để xem tỷ lệ ưu tiên đếm cả hai đầu có lặp lại ngoài tài liệu đối chiếu hiện đại hay không | Diễn giải **`p = 0,019211`** như bằng chứng thiên văn rằng đếm cả hai đầu *"đúng hơn"* — thực chất nó chỉ chứng minh **bất nhất nội tại** giữa quy tắc văn bản và ví dụ in tay trong sách |
| Trên `55` lá sách, McNemar hai phía bác bỏ giả thuyết cân bằng giữa hai lối (`4` vs `15`, **`p = 0,019211`**), và đổi múi giờ Việt Nam ↔ Bắc Kinh cho **`0/55`** sai khác | — | Coi tuổi khởi đại vận là một ngày ranh giới tuyệt đối chính xác từng giờ (trong khi sai số quy ước đã là **`1` năm** ở `31,28%–34,55%` số trường hợp) |


# Chương 19 — La Bàn 24 Sơn 360° & Xác Suất Nhảy Sơn Do Từ Thiên

> **Chặng 115 (`TN44–TN45`)** · Thực chứng hình học & mô phỏng **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · Tái lập tất định 100% (`hạt giống ngẫu nhiên 42`, bước lưới `0,01°`).

---

## 1. Mục tiêu & phương pháp

Hai câu hỏi thực tiễn cho người xem hướng nhà và bố trí không gian đón Tết trên La bàn 24 Sơn:

1. **(`TN44`) Tỷ lệ nền thật của nhãn *Kiêm hướng* và *Đại Không Vong* trên trọn vòng `360°` là bao nhiêu?** Quét `36.000` điểm cách đều `0,01°`, đối chiếu với giá trị giải tích chính xác, kiểm tra đối xứng `Tọa = Hướng + 180°` và phân bố Ngũ hành / Tam Nguyên Long / loại ký hiệu của `24` sơn.
2. **(`TN45`) Không hiệu chỉnh độ lệch từ địa phương tại Việt Nam hoặc tự đo bằng la bàn điện thoại dễ làm *nhảy Sơn* (khác `15°`) và *nhảy Cung Quái* (khác `45°`) tới mức nào?** Tính song song cả kịch bản dịch chuyển cố định theo độ lệch từ (`−0,5°` đến `−5,0°`) lẫn mô phỏng **Monte Carlo** (`20.000` mẫu/mức với nhiễu Gauss `σ = 1°, 2°, 3°, 5°`, cố định hạt giống `42`).

---

## 2. Kết quả `TN44` — Hình học `360°` (`36.000` điểm) & cấu trúc `24` sơn

Với nửa dải cảnh báo **Kiêm hướng `±3,0°`** quanh mỗi ranh `15°` và **Đại Không Vong `±1,5°`** quanh `8` ranh cung Bát Quái `45°`:

| Trạng thái phương vị | Số điểm / `36.000` | Tỷ lệ lưới | Góc giải tích | Tỷ lệ giải tích |
|---|---:|---:|---:|---:|
| Chính hướng | `21.576` | `59,93%` | `216,0°` | `60,00%` |
| Kiêm hướng (riêng, ngoài Đại Không Vong) | `12.016` | `33,38%` | `120,0°` | `33,33%` |
| Đại Không Vong | `2.408` | `6,69%` | `24,0°` | `6,67%` |
| **Tổng vùng gắn cờ ranh giới** | **`14.424`** | **`40,07%`** | **`144,0°`** | **`40,00%`** |

*(Ghi chú sai số rời rạc hóa: bước `0,01°` đóng biên `≤ 1,5°` và `≥ 4,5°` lệch so với độ dài giải tích liên tục: Đại Không Vong `+8` điểm [`2.408` vs `2.400`, 8 ranh cung × `+1`], Kiêm hướng (riêng) `+16` điểm [`12.016` vs `12.000`, 16 ranh sơn thường đóng 2 đầu], tổng vùng gắn cờ `+24` điểm [`14.424` vs `14.400`], và Chính hướng `−24` điểm [`21.576` vs `21.600`].)*

**Đối xứng & bất đối xứng nội tại của `24` sơn:**

- **Đối xứng `Tọa = Hướng + 180°`:** khớp **`100,00%`** ở cả nhãn trạng thái ranh giới lẫn *Tam Nguyên Long*.
- **Cân bằng tuyệt đối:** *Tam Nguyên Long* chia đều **`8` Nhân / `8` Thiên / `8` Địa**; ký hiệu gồm **`12` Địa Chi, `8` Thiên Can, `4` Quái Duy**.
- **Bất đối xứng Ngũ hành:** **`Thổ 6`**, **`Kim 5`**, **`Mộc 5`**, **`Hỏa 4`**, **`Thủy 4`** (không phải `4,8` đều mỗi hành).
- **Đồng nhất hành trong `8` cung Bát Quái:** chỉ **`4/8` cung chính hướng** (*Khảm* thủy, *Chấn* mộc, *Ly* hỏa, *Đoài* kim) đồng nhất một hành; **`4/8` cung góc** pha `2–3` hành (*Cấn*: mộc/thổ; *Khôn*: kim/thổ; *Tốn*: hỏa/mộc/thổ; *Càn*: kim/thổ/thủy).

---

## 3. Kết quả `TN45` — Độ nhạy nhảy Sơn (`24`) và nhảy Cung Quái (`8`)

### 3.1. Dịch chuyển cố định do độ lệch từ địa phương (`36.000` điểm)

| Kịch bản / địa danh | Độ lệch từ | Nhảy Sơn / `36.000` | Tỷ lệ lưới (giải tích) | Nhảy Quái / `36.000` | Tỷ lệ lưới (giải tích) |
|---|---:|---:|---:|---:|---:|
| TP.HCM | `−0,5°` | `1.200` | `3,33%` (`3,33%`) | `400` | `1,11%` (`1,11%`) |
| Đà Nẵng | `−1,0°` | `2.400` | `6,67%` (`6,67%`) | `800` | `2,22%` (`2,22%`) |
| Hà Nội | `−1,5°` | `3.600` | **`10,00%`** (`10,00%`) | `1.200` | `3,33%` (`3,33%`) |
| Cao Bằng / Lạng Sơn | `−2,0°` | `4.800` | **`13,33%`** (`13,33%`) | `1.600` | `4,44%` (`4,44%`) |
| Tham chiếu lệch `3°` | `−3,0°` | `7.200` | `20,00%` (`20,00%`) | `2.400` | `6,67%` (`6,67%`) |
| Tham chiếu lệch `5°` | `−5,0°` | `12.000` | `33,33%` (`33,33%`) | `4.000` | `11,11%` (`11,11%`) |

### 3.2. Nhiễu ngẫu nhiên Gauss khi đo thực địa (`20.000` mẫu/mức, hạt giống `42`)

| Độ lệch chuẩn `σ` | Nhảy Sơn (mô phỏng / lý thuyết) | Nhảy Quái (mô phỏng / lý thuyết) | Nhảy Sơn khi ở vùng gắn cờ | Nhảy Sơn khi ở chính hướng |
|---:|---:|---:|---:|---:|
| `1,0°` | `5,30%` / `5,32%` (`1.061`) | `1,83%` / `1,77%` (`366`) | **`13,29%`** | **`0,01%`** |
| `2,0°` | `10,40%` / `10,64%` (`2.080`) | `3,60%` / `3,55%` (`720`) | **`23,83%`** | **`1,32%`** |
| `3,0°` | **`15,95%`** / `15,96%` (`3.189`) | `5,50%` / `5,32%` (`1.099`) | **`31,37%`** | **`5,75%`** |
| `5,0°` | **`26,47%`** / `26,60%` (`5.294`) | `8,65%` / `8,87%` (`1.730`) | **`39,32%`** | **`17,76%`** |

*(Xấp xỉ lý thuyết khi đuôi phân bố nhỏ: `√(2/π) · σ / W` với `W = 15°` cho Sơn và `W = 45°` cho Cung Quái.)*

---

## 4. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Đúng **`40,00%`** (`144°/360°`, lưới `40,07%`) vòng La bàn 24 Sơn nằm trong vùng *Kiêm hướng* hoặc *Đại Không Vong*; đối xứng `Tọa–Hướng` và `Tam Nguyên Long` (`8/8/8`) đạt **`100,00%`** | Tích hợp nhắc quy đổi độ lệch từ theo vùng địa lý khi người dùng nhập góc la bàn điện thoại ở Việt Nam | Tưởng rằng nhà dính *Kiêm hướng* là *"hiếm gặp"* — thực tế cứ `10` hướng ngẫu nhiên có `4` hướng rơi vào vùng cảnh báo |
| Tại Hà Nội (`−1,5°`), quên trừ độ lệch từ làm **`10,00%`** hướng nhà nhảy Sơn và **`3,33%`** nhảy Cung Quái; ở `σ = 3°`, vùng gắn cờ nhảy Sơn **`31,37%`** so với chính hướng **`5,75%`** | Khi có dữ liệu trắc địa chuẩn, kiểm định sai số thực tế của la bàn điện thoại trong nhà bê tông cốt thép Việt Nam | Tin tuyệt đối một lần đo la bàn điện thoại sát ranh `15°` mà không đối chiếu bản đồ địa chính / góc Bắc thiên văn |
| Chỉ **`4/8`** cung Bát Quái chính hướng đồng nhất Ngũ hành; **`Thổ 6`**, `Kim/Mộc 5`, `Hỏa/Thủy 4` | — | Coi cả `3` sơn trong một cung góc (*Tốn*, *Càn*, *Cấn*, *Khôn*) đều mang cùng một Ngũ hành |


# Chương 20 — Vật Lý Kiến Trúc 360° & Chênh Lệch Đông Tứ vs Tây Tứ

> **Chặng 117 (`TN46–TN47`)** · Phân tích hình học Mặt Trời, mô hình khí hậu tham chiếu và đại số đối xứng **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · Tái lập tất định 100%.

---

## 1. Mục tiêu & phương pháp

Hai câu hỏi thực tiễn khi đối chiếu **kinh nghiệm nắng – gió** với **hướng hợp mệnh theo Bát Trạch** tại Việt Nam:

1. **(`TN46`) Đường cong điểm khí hậu `360°` khác nhau ra sao giữa Hà Nội (`21,03°N`), Đà Nẵng (`16,05°N`) và TP.HCM (`10,82°N`)?** Quét nguyên vòng `360°` (bước `1°`) bằng mô hình bức xạ – gió mùa tham chiếu của kho để đo góc cực trị, tỷ lệ `3` phân hạng (*Thuận khí hậu `>= 70`*, *Trung bình `48–69,9`*, *Chịu tải cao `< 48`*), độ cao Mặt Trời `4` tiết cực trị và độ xuyên nắng mùa Đông.
2. **(`TN47`) Nếu áp cứng `4` hướng *Cát* của *Đông Tứ Mệnh* so với *Tây Tứ Mệnh*, mức chênh lệch vi khí hậu mô hình lớn tới đâu?** Kiểm chứng trước tính đóng đối xứng của nhóm **`64/64`** cặp *Du Niên* (phép `XOR 3` bit), sau đó tính trung bình điểm khí hậu của toàn bộ `180°` hướng *Cát* ở mỗi nhóm tại cả `3` thành phố.

*(Ghi chú trung thực phương pháp: điểm khí hậu `0–100` là **hàm chấm tham chiếu dựa trên góc nắng và gió mùa điển hình**, **không phải** số đo điện năng điều hòa `kWh` thực tế trong công trình.)*

---

## 2. Kết quả `TN46` — Quét `360°` & hình học Mặt Trời `4` tiết tại `3` thành phố

| Thành phố (vĩ độ) | TB `360°` | Tốt nhất | Tệ nhất | Biên độ | Thuận khí hậu (`>= 70`) | Trung bình (`48–69,9`) | Chịu tải cao (`< 48`) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Hà Nội (`21,03°N`) | `44,99` | `135°` (`90,0`) | `258°` (`5,3`) | `84,7` | `84` (`23,33%`) | `53` (`14,72%`) | `223` (`61,94%`) |
| Đà Nẵng (`16,05°N`) | `47,26` | `135°` (`90,0`) | `258°` (`5,3`) | `84,7` | `92` (`25,56%`) | `55` (`15,28%`) | `213` (`59,17%`) |
| TP.HCM (`10,82°N`) | `49,64` | `135°` (`90,0`) | `258°` (`5,3`) | `84,7` | `103` (`28,61%`) | `115` (`31,94%`) | `142` (`39,44%`) |

**Độ cao Mặt Trời đúng ngọ `4` tiết cực trị (mọi thành phố Việt Nam đều `< 23,44°N`):**

| Thành phố | Xuân phân (`20/03`) | **Hạ chí (`21/06`)** | Thu phân (`22/09`) | Đông chí (`21/12`) | Nắng Đông chí vào sâu / `1 m` cửa (mái `0,45`) | Tỷ lệ vươn mái Hạ chí |
|---|---:|---:|---:|---:|---:|---:|
| Hà Nội | `68,16°` (Nam) | **`87,59°` (Bắc)** | `68,36°` (Nam) | `45,53°` (Nam) | **`0,53 m`** | `0,04` |
| Đà Nẵng | `73,14°` (Nam) | **`82,61°` (Bắc)** | `73,34°` (Nam) | `50,51°` (Nam) | `0,37 m` | `0,13` |
| TP.HCM | `78,37°` (Nam) | **`77,38°` (Bắc)** | `78,57°` (Nam) | `55,74°` (Nam) | `0,23 m` | `0,22` |

Điểm vật lý đáng chú ý nhất: vào đúng ngọ **Hạ chí (`21/06`)**, cả **`3/3`** thành phố đều đón Mặt Trời từ **phía Bắc** (như tại TP.HCM chỉ còn `77,38°`, cần mái hiên phía Bắc tỷ lệ `0,22` mới che hết nắng đứng), ngược lại mùa Đông ở Hà Nội nắng xuyên sâu gấp `2,3×` so với TP.HCM (`0,53 m` vs `0,23 m`).

---

## 3. Kết quả `TN47` — Đối chiếu `Đông Tứ Mệnh` vs `Tây Tứ Mệnh` (`Bát Trạch`)

Phép `XOR 3` bit trên `64/64` cặp *Du Niên* có **`0`** lỗi đối xứng; mọi `8/8` Cung Phi đều chia đúng **`4` Cát / `4` Hung (`50,00%`)**, tạo `2` nhóm cố định:

- **Đông Tứ Mệnh** (*Khảm, Ly, Chấn, Tốn*): `4` hướng Cát = **`{Bắc, Đông, Đông Nam, Nam}`**.
- **Tây Tứ Mệnh** (*Càn, Khôn, Cấn, Đoài*): `4` hướng Cát = **`{Đông Bắc, Tây Nam, Tây, Tây Bắc}`**.

### Điểm khí hậu từng cung (trung bình dải `45°` / tại tâm cung)

| Cung (Nhóm) | Phương vị | Hà Nội | Đà Nẵng | TP.HCM | Tải nắng chiều | Gió mát ĐN |
|---|---|---:|---:|---:|---:|---:|
| Tốn (Đông Tứ) | Đông Nam (`135°`) | `86,14` / `90,0` | `86,84` / `90,0` | `87,56` / `90,0` | `0,0` | `100,0` |
| Ly (Đông Tứ) | Nam (`180°`) | `67,31` / `69,9` | `67,31` / `69,9` | `67,31` / `69,9` | `3,3` | `70,7` |
| Chấn (Đông Tứ) | Đông (`90°`) | `66,29` / `66,6` | `71,20` / `71,6` | `76,35` / `76,9` | `0,0` | `70,7` |
| Khảm (Đông Tứ) | Bắc (`0°`) | `40,96` / `41,8` | `45,86` / `46,9` | `51,02` / `52,2` | `0,0` | `0,0` |
| Cấn (Tây Tứ) | Đông Bắc (`45°`) | `40,25` / `36,4` | `47,18` / `43,5` | `54,47` / `51,0` | `0,0` | `0,0` |
| Càn (Tây Tứ) | Tây Bắc (`315°`) | `30,80` / `33,4` | `31,50` / `33,4` | `32,22` / `33,4` | `53,9` | `0,0` |
| Khôn (Tây Tứ) | Tây Nam (`225°`) | `19,85` / `15,4` | `19,85` / `15,4` | `19,85` / `15,4` | `68,9` | `0,0` |
| Đoài (Tây Tứ) | Tây (`270°`) | **`8,34` / `6,7`** | **`8,34` / `6,7`** | **`8,34` / `6,7`** | **`99,5`** | `0,0` |

### Chênh lệch tổng hợp giữa `2` nhóm `180°` hướng *Cát*

| Thành phố | Đông Tứ (TB dải / tâm) | Tây Tứ (TB dải / tâm) | Chênh lệch (Đông − Tây) | Dải đạt *Thuận khí hậu* (`>= 70`) | Tâm đạt `>= 70` (trên `4` cung) |
|---|---:|---:|---:|---:|---:|
| Hà Nội | `65,17` / `67,08` | `24,81` / `22,97` | **`+40,36` / `+44,10`** | **`46,67%` vs `0,00%`** | `1/4` vs `0/4` |
| Đà Nẵng | `67,80` / `69,60` | `26,72` / `24,75` | **`+41,08` / `+44,85`** | **`51,11%` vs `0,00%`** | `2/4` vs `0/4` |
| TP.HCM | `70,56` / `72,25` | `28,72` / `26,62` | **`+41,84` / `+45,62`** | **`57,22%` vs `0,00%`** | `2/4` vs `0/4` |

Kết luận sắc nét: toàn bộ `3` hướng nóng/gió bất lợi nhất trong mô hình (*Tây*, *Tây Nam*, *Tây Bắc*) cộng thêm gió mùa lạnh *Đông Bắc* đều rơi đúng vào tập *Cát* của **Tây Tứ Mệnh** — khiến **`0,00%`** trong `180°` hướng *Cát* của nhóm này đạt chuẩn *Thuận khí hậu* ở cả `3` miền Việt Nam!

---

## 4. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Trong mô hình vật lý tham chiếu, **`Đông Tứ`** vượt **`Tây Tứ`** tới **`+40,36..+41,84` điểm** (dải `45°`) và **`+44,10..+45,62` điểm** (tâm cung); *Tây Tứ* đạt **`0,00%`** *Thuận khí hậu* trên cả `3` vĩ độ | Hiệu chỉnh trọng số gió lạnh và bức xạ mái bằng dữ liệu nhiệt ẩm khí tượng Việt Nam nhiều năm để kiểm độ bền của biên độ chênh `+40` điểm | Áp cứng *"phải quay cửa về hướng Tây/Tây Nam cho hợp Tây Tứ Mệnh"* mà không bổ sung lam chắn nắng, kính cản nhiệt và thông gió chéo |
| Tại cả **`3/3`** thành phố Việt Nam (`< 23,44°N`), đúng ngọ Hạ chí Mặt Trời nằm ở **phía Bắc** (`77,38°–87,59°`) | Khi tư vấn bố trí nhà/căn hộ trên web, hiển thị song song hướng nắng Hạ chí phía Bắc và lời khuyên che nắng chiều `258°` | Nghĩ rằng ở Việt Nam mùa hè chỉ cần che nắng mặt Nam, hoặc coi mô hình chấm tham chiếu này thay thế được phép đo vi khí hậu thực địa |
| Nhóm `64/64` cặp *Du Niên* đối xứng tuyệt đối (`0` lỗi), mỗi cung đều có đúng **`4` Cát / `4` Hung (`50,00%`)** | — | Tưởng rằng `Đông Tứ` và `Tây Tứ` tương đương nhau về chất lượng nắng – gió thực tế ở miền khí hậu nhiệt đới gió mùa Việt Nam |


# Chương 21 — Vòng Trường Sinh 12 Cung, Tàng Can 30° & Đảo Pha Thổ

> **Chặng 118 (`TN48–TN49`)** · Giải phẫu đại số và tương quan thống kê **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · Tái lập tất định 100% trên toàn bộ `10 × 12 = 120` ô *Can × Chi* và `60` Hoa Giáp.

---

## 1. Mục tiêu & phương pháp

Hai kiểm định trực diện đối với **Vòng Trường Sinh 12 cung** trong thực hành Bát Tự:

1. **(`TN48`) Thang điểm Vòng Trường Sinh (`+4` đến `−4`) có thực sự phản ánh lực trợ giúp mùa vụ của bảng *Tàng Can `30°`* hay không?** Tính hệ số tương quan **Pearson `r`** và hệ số xác định **`R²`** trên đủ `120` ô *Thiên Can × Địa Chi*, tách riêng `5` Dương Can (đi thuận) và `5` Âm Can (đi nghịch theo quy ước *"Âm tử Dương sinh"*). Điểm trợ lực *Tàng Can* cộng `+1` cho hành đồng loại / sinh nhật chủ và trừ `−1` cho hành khắc / sinh xuất / bị khắc.
2. **(`TN49`) Bất đồng trường phái giữa *Hỏa–Thổ đồng cung* (`Mậu → Dần, Kỷ → Dậu`) và *Thủy–Thổ đồng cung* (`Mậu → Thân, Kỷ → Mão`) làm đảo ngược kết luận tới mức nào?** Quét cả `120` ô *Can × Chi* lẫn `12` trụ *Mậu/Kỷ* trong `60` Hoa Giáp tự tọa.

---

## 2. Kết quả `TN48` — Hình học `12` cung & sụp đổ tương quan ở Âm Can

### 2.1. Tính chất đại số của thang `12` giai đoạn

- **Không đối xứng quanh `0`:** tổng `12` điểm là **`+3`**, trung bình **`+0,2500`** (`6` giai đoạn dương, `1` bằng `0` là *Suy*, `5` giai đoạn âm).
- **Không có đỉnh *Đế Vượng* ở *Tứ Khố*:** trên `10` Thiên Can, **`0/10`** can đạt *Đế Vượng* ở `Thìn, Tuất, Sửu, Mùi` (chỉ có *Mộ* dồn đủ `10/10` lượt: *Sửu `3`, Tuất `3`, Thìn `2`, Mùi `2`*). Đúng **`5/10`** *Dương Can* đạt *Đế Vượng* tại *Tứ Chính* (*Tý, Ngọ, Mão, Dậu*), còn `5/10` *Âm Can* lại đạt *Đế Vượng* tại *Tứ Trường Sinh* (*Dần, Tỵ, Thân, Hợi*).
- **Tỷ lệ nền trên `60` Hoa Giáp tự tọa (nhật trụ):** `30` trụ dương (`50,00%`), `4` trụ bằng `0`, `26` trụ âm; điểm trung bình **`+0,3667`**. Riêng hai nhãn nhạy cảm **Mộ** (`6`) và **Tuyệt** (`4`) chiếm **`10/60 = 16,67%`** — trung bình gần `1/6` số trụ tự nhiên.

### 2.2. Tương quan *Vòng Trường Sinh* vs *Tàng Can `30°`*

| Nhóm / Thiên Can | Âm / Dương | Hành | Khởi *Trường Sinh* | `Pearson r` | **`R²`** |
|---|---|---|---|---:|---:|
| **Toàn bộ `120` ô** | — | — | — | `+0,4466` | `19,95%` |
| **Gộp `5` Dương Can (`60` ô)** | Dương (thuận) | — | — | **`+0,6830`** | **`46,65%`** |
| **Gộp `5` Âm Can (`60` ô)** | Âm (nghịch) | — | — | **`+0,2103`** | **`4,42%`** |
| Giáp | Dương | Mộc | Hợi | `+0,7512` | `56,43%` |
| Canh | Dương | Kim | Tỵ | `+0,7167` | `51,37%` |
| Nhâm | Dương | Thủy | Thân | `+0,6866` | `47,14%` |
| Bính | Dương | Hỏa | Dần | `+0,6423` | `41,25%` |
| Mậu | Dương | Thổ | Dần | `+0,6318` | `39,92%` |
| Kỷ | Âm | Thổ | Dậu | `+0,5346` | `28,58%` |
| Tân | Âm | Kim | Tý | `+0,4977` | `24,77%` |
| Quý | Âm | Thủy | Mão | **`+0,1094`** | **`1,20%`** |
| Ất | Âm | Mộc | Ngọ | **`+0,0064`** | **`0,00%`** |
| Đinh | Âm | Hỏa | Dậu | **`−0,0664`** | **`0,44%`** |

Phát hiện nổi bật: mọi **`5/5` Dương Can** đều giải thích tốt lực *Tàng Can `30°`* (`R² = 39,92%–56,43%`), nhưng khi áp quy ước nghịch hành *"Âm tử Dương sinh"*, hệ số xác định của nhóm Âm Can **rơi `10,6×`** (từ `46,65%` xuống **`4,42%`**) — đặc biệt **Ất (`0,00%`)**, **Đinh (`0,44%`)** và **Quý (`1,20%`)** gần như mất hoàn toàn liên hệ với mùa vụ thực!

---

## 3. Kết quả `TN49` — Đảo pha `180°` giữa *Hỏa–Thổ* và *Thủy–Thổ đồng cung*

- Trên toàn bộ `120` ô *Can × Chi*, đổi quy ước Thổ làm thay đổi đúng **`24/120` (`20,00%`)** ô (toàn bộ `Mậu` và `Kỷ`), trượt chính xác **`6` bước (`mod 12`)** tức đối xung **`180°`**.
- Có **`20/24` (`83,33%`)** ô *Thổ* bị **đảo dấu điểm (`+ ↔ −`)**, biên độ lệch cực đại **`∣Δ∣ = 7`** điểm (giữa *Đế Vượng `+4`* và *Thai `−1`*, *Trường Sinh `+3`* và *Bệnh `−2`*, *Quan Đới `+2`* và *Mộ `−1`*, hay *Lâm Quan* và *Tuyệt* lệch cực đại `7` điểm trên các ô ngoài tự tọa).
- Riêng trên **`12` trụ *Mậu/Kỷ* trong `60` Hoa Giáp tự tọa**, **`12/12` (`100,00%`)** bị đảo dấu hoàn toàn:

| Trụ | *Hỏa–Thổ đồng cung* (điểm) | *Thủy–Thổ đồng cung* (điểm) | Đảo dấu |
|---|---|---|---:|
| Mậu Thìn | Quan Đới (`+2`) | Mộ (`−1`) | Có |
| Kỷ Tỵ | Đế Vượng (`+4`) | Thai (`−1`) | Có |
| Mậu Dần | Trường Sinh (`+3`) | Bệnh (`−2`) | Có |
| Kỷ Mão | Bệnh (`−2`) | Trường Sinh (`+3`) | Có |
| Mậu Tý | Thai (`−1`) | Đế Vượng (`+4`) | Có |
| Kỷ Sửu | Mộ (`−1`) | Quan Đới (`+2`) | Có |
| Mậu Tuất | Mộ (`−1`) | Quan Đới (`+2`) | Có |
| Kỷ Hợi | Thai (`−1`) | Đế Vượng (`+4`) | Có |
| Mậu Thân | Bệnh (`−2`) | Trường Sinh (`+3`) | Có |
| Kỷ Dậu | Trường Sinh (`+3`) | Bệnh (`−2`) | Có |
| Mậu Ngọ | Đế Vượng (`+4`) | Thai (`−1`) | Có |
| Kỷ Mùi | Quan Đới (`+2`) | Mộ (`−1`) | Có |

---

## 4. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Ở **`5/5` Dương Can**, *Vòng Trường Sinh* khớp mạnh với *Tàng Can `30°`* (`r = +0,6830`, `R² = 46,65%`); nhưng ở **`Âm Can`** tụt `10,6×` xuống **`R² = 4,42%`** (*Ất `0,00%`*, *Đinh `0,44%`*, *Quý `1,20%`*) | Kiểm chứng ngoài mẫu xem tách riêng *trường sinh dương hành* (bỏ nghịch hành Âm Can) có cải thiện độ chính xác trên `386` lời bình vận cổ điển hay không | Dùng thẳng điểm *Vòng Trường Sinh* nghịch hành thay cho phân tích lệnh tháng và *Tàng Can* khi xét độ vượng nhật chủ *Ất, Đinh, Quý* |
| Đổi *Hỏa–Thổ* sang *Thủy–Thổ đồng cung* trượt đúng `6` bước ở **`24/120` (`20,00%`)** ô, đảo dấu **`20/24` (`83,33%`)** ô và **`12/12` (`100,00%`)** trụ *Mậu/Kỷ* tự tọa (`∣Δ∣` tối đa `7`) | Ghi rõ quy ước *Hỏa–Thổ* đang dùng trên giao diện chi tiết *Vòng Trường Sinh* đối với hồ sơ nhật chủ *Mậu, Kỷ* | Trình bày nhãn *Đế Vượng / Thai / Mộ / Tuyệt* của nhật chủ *Mậu, Kỷ* như sự thật bất biến khi hai dòng sách cổ đang đảo dấu `100%` |
| Trên `60` Hoa Giáp tự tọa, **`10/60` (`16,67%`)** trụ tự nhiên mang *Mộ* hoặc *Tuyệt*; **`0/10`** can đạt *Đế Vượng* ở *Tứ Khố* | — | Đồng nhất nhãn chữ *Mộ / Tuyệt* với kết luận xấu tuyệt đối hay coi đó là tình trạng hiếm gặp |


# Chương 22 — Phân Bố Thập Thần & Khuyết Ngũ Hành Trên 518.400 Bộ

> **Chặng 121 (`TN50–TN51`)** · Đếm tổ hợp chính xác tuyệt đối (`0` sai số lấy mẫu) **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · Tái lập tất định 100% trên toàn bộ `60 × 12 × 60 × 12 = 518.400` bộ hợp lệ.

---

## 1. Mục tiêu & phương pháp

Hai câu hỏi về **tỷ lệ nền** thường gây ngộ nhận *"hiệu ứng chung chung"* khi đọc lá số Bát Tự:

1. **(`TN50`) Khóa *Ngũ Hổ Độn* và *Ngũ Thử Độn* có làm lệch phân bố `10` *Thập Thần* ở *Niên can*, *Nguyệt can* và *Thời can* không?** Đếm chính xác toàn bộ `518.400` bộ (`60` trụ năm × `12` tháng × `60` trụ ngày × `12` giờ) và tách riêng từng *Nhật can* trên `12` giờ sinh.
2. **(`TN51`) Bao nhiêu phần trăm trong `518.400` bộ bị *"khuyết ngũ hành"* (`0` chữ ở `1` hành trong `8` chữ gốc: `4` Can + `4` Chi)?** Gộp chính xác biểu đồ tần suất `720` cặp *(Năm, Tháng)* với `720` cặp *(Ngày, Giờ)* để ra số lượng từng hành (`0..8`) không qua lấy mẫu ngẫu nhiên.

---

## 2. Kết quả `TN50` — Phân bố *Thập Thần* (bác bỏ lệch toàn cục, lộ lệch `2×` theo từng *Nhật can*)

- **Trên toàn bộ `518.400` lá (`Niên can`, `Nguyệt can`, `Thời can` và gộp `3` can `1.555.200` lượt):** cả `10` *Thập Thần* đều **bằng nhau tuyệt đối `51.840` lá/thần (`10,00%`)**, tỷ lệ `lớn nhất / nhỏ nhất = 1,0000`, **`χ² = 0,00` (`df = 9`)**. Phép dịch vòng của *Ngũ Hổ Độn* và *Ngũ Thử Độn* triệt tiêu hoàn toàn độ lệch khi cộng gộp `10` *Nhật can*.
- **Tuy nhiên, khi cố định từng *Nhật can* (ma trận `12` giờ sinh của *Thời can*):** **luôn có đúng `2` *Thập Thần* xuất hiện `2/12` (`16,67%`) giờ — gấp đôi (`2,00×`) so với `8` thần còn lại (`1/12 = 8,33%`)!** Cặp nhân đôi quay vòng đều theo *Nhật can*:

| *Nhật can* | Cặp *Thập Thần* xuất hiện `2/12` giờ sinh (`16,67%` mỗi thần) | `8` thần còn lại |
|---|---|---:|
| Giáp, Quý | *Tỷ Kiên*, *Kiếp Tài* | `1/12` (`8,33%`) |
| Ất, Bính | *Thực Thần*, *Thương Quan* | `1/12` (`8,33%`) |
| Đinh, Mậu | *Thiên Tài*, *Chính Tài* | `1/12` (`8,33%`) |
| Kỷ, Canh | *Thất Sát*, *Chính Quan* | `1/12` (`8,33%`) |
| Tân, Nhâm | *Thiên Ấn*, *Chính Ấn* | `1/12` (`8,33%`) |

---

## 3. Kết quả `TN51` — *"Khuyết Ngũ Hành"* trên `518.400` lá (`4.147.200` chữ gốc)

### 3.1. Bẫy tỷ lệ nền: gần `7/10` lá tự nhiên thiếu ít nhất `1` hành!

| Số hành bị khuyết (trong `8` chữ gốc) | Số lá / `518.400` | Tỷ lệ chính xác |
|---|---:|---:|
| Đủ cả `5` hành (`khuyết 0`) | `158.468` | **`30,57%`** |
| **Thiếu ít nhất `1` hành (`>= 1`)** | **`359.932`** | **`69,43%`** |
| — Thiếu đúng `1` hành | `271.481` | `52,37%` |
| — Thiếu đúng `2` hành | `84.030` | `16,21%` |
| — Thiếu đúng `3` hành | `4.400` | `0,85%` |
| — Thiếu `4` hành (thuần một hành) | **`21`** | `0,00%` |

*(Ghi chú: `21` lá thuần một hành gồm `16` lá thuần **Thổ**, `4` lá thuần **Thủy**, `1` lá thuần **Hỏa**, và **`0` lá thuần *Kim* hay *Mộc***! Tỷ lệ `21/518.400 ≈ 0,0041%`.)*

### 3.2. Bất đối xứng giữa *Thổ* và `4` hành còn lại (so với kỳ vọng đều `0,8⁸ = 16,78%`)

Vì `4/12` Địa chi (`33,33%`) mang hành **Thổ** so với `2/12` (`16,67%`) ở mỗi hành kia, tỷ trọng hành *Thổ* trong `8` chữ gốc vọt lên **`26,67%`** so với **`18,33%`** ở `4` hành còn lại (**`χ² = 115.200,00`** so với phân bố đều `20%`):

| Hành | Tỷ lệ trong `12` Chi | Tỷ trọng `8` chữ | Số lá khuyết (`0` chữ) | Tỷ lệ khuyết | Số lá `>= 4` chữ | Tỷ lệ `>= 4` chữ | Số chữ tối đa khả dĩ |
|---|---:|---:|---:|---:|---:|---:|---:|
| Kim | `16,67%` | `18,33%` | `105.600` | **`20,37%`** | `21.552` | `4,16%` | **`6`** |
| Mộc | `16,67%` | `18,33%` | `105.600` | **`20,37%`** | `21.552` | `4,16%` | **`6`** |
| Thủy | `16,67%` | `18,33%` | `102.400` | `19,75%` | `24.276` | `4,68%` | `8` (`4` lá) |
| Hỏa | `16,67%` | `18,33%` | `99.225` | `19,14%` | `21.019` | `4,05%` | `8` (`1` lá) |
| **Thổ** | **`33,33%`** | **`26,67%`** | **`40.000`** | **`7,72%`** | **`68.496`** | **`13,21%`** | **`8` (`16` lá)** |

Các điểm cấu trúc đáng kinh ngạc:

- Xác suất khuyết `4` hành kia trung bình gấp **`2,58×`** (*`2,5802×`*) so với khuyết *Thổ* (`7,72%`).
- Ngược lại, tỷ lệ có **`>= 4` chữ *Thổ*** (`13,21%`) cao gần gấp **`3×`** so với `4` hành kia (`4,05%–4,68%`).
- Dù *Kim, Mộc, Thủy, Hỏa* có cùng tỷ lệ `2/10` Can và `2/12` Chi, xác suất khuyết của chúng vẫn tách bậc (`Kim/Mộc 105.600 > Thủy 102.400 > Hỏa 99.225`) và **tổ hợp `7` hay `8` chữ *Kim* hoặc *Mộc* bất khả thi tuyệt đối (`tối đa = 6`)** do ràng buộc *Ngũ Hổ Độn* và *Ngũ Thử Độn*!

---

## 4. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| **`69,43%`** (`359.932/518.400`) lá Bát Tự tự nhiên **khuyết ít nhất `1` hành**; chỉ **`30,57%`** đủ cả `5` hành (chưa kể *Tàng Can*) | Gắn tỷ lệ nền **`69,43%`** và tách rõ *"khuyết bề mặt `8` chữ"* với *"khuyết cả Tàng Can"* trên báo cáo lá số | Nói với khách *"lá này bị khuyết hành, cần mua vật phẩm bù ngay"* như thể đó là dấu hiệu hiếm — thực tế gần `7/10` người sinh đều gặp |
| Khuyết **Thổ** chỉ chiếm **`7,72%`** (`40.000` lá) so với `19,14%–20,37%` ở `4` hành kia (**`2,58×`**); **`>= 4` chữ Thổ** tới **`13,21%`**; **không tồn tại** lá `7–8` chữ *Kim* hoặc *Mộc* | Đo tiếp tỷ lệ *"khuyết sau khi tính đủ Tàng Can"* trên `518.400` bộ để đối chiếu với số liệu `8` chữ gốc | Mặc định `5` hành có xác suất thiếu ngang nhau (`16,78%`) hoặc coi *Thổ vượng bề mặt* là hiếm gặp |
| Trên toàn cục `518.400` lá, `10` *Thập Thần* ở `3` can lộ chia đều **`10,00%`** (`χ² = 0,00`); riêng với từng *Nhật can* cố định, `2` thần ở *Thời can* luôn cao gấp **`2,00×`** (`16,67%` vs `8,33%`) | — | Kết luận *"Thời can có phân bố lệch toàn cục"* (đã bác bỏ: `10,00%` đều khi gộp `10` *Nhật can*) |


# Chương 23 — Khuyết Ngũ Hành (Tàng Can 30°) & Tuần Không Vong

> **Chặng 124 (`TN52–TN53`)** · Đếm tổ hợp chính xác tuyệt đối (`0` sai số lấy mẫu) **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · Tái lập tất định 100% trên toàn bộ `518.400` lá Bát Tự hợp lệ.

---

## 1. Mục tiêu & phương pháp

Hai phép kiểm tỷ lệ nền bổ sung trực tiếp cho Chuyên khảo 22:

1. **(`TN52`) Trong `359.932` lá (`69,43%`) bị gọi là *"khuyết ngũ hành"* trên `8` chữ gốc (`4` Can + `4` Chi), có bao nhiêu lá thực ra ĐÃ CÓ đủ cả `5` hành nếu tính thêm *Tàng Can `30°`* bên trong `4` Địa chi?** Nén từng cặp *(Năm, Tháng)* và *(Ngày, Giờ)* thành mặt nạ `5` bit để đếm chính xác tuyệt đối cả `518.400` bộ.
2. **(`TN53`) Xác suất chính xác của *Tuần Không Vong* (`6` tuần *Giáp* × `2` chi trống tính từ trụ Ngày) rơi vào trụ *Năm*, trụ *Tháng*, trụ *Giờ* là bao nhiêu?** So sánh trực tiếp với kỳ vọng độc lập `1 − (10/12)³ = 42,13%`.

---

## 2. Kết quả `TN52` — `73,05%` ca *"khuyết hành bề mặt"* thực chất đủ `5` hành trong *Tàng Can*

| Chỉ số trên toàn bộ `518.400` lá | `8` chữ gốc (bề mặt) | Có cộng *Tàng Can `30°`* |
|---|---:|---:|
| Đủ cả `5` hành (`khuyết 0`) | `158.468` (`30,57%`) | **`421.383` (`81,29%`)** |
| Thiếu ít nhất `1` hành (`>= 1`) | **`359.932` (`69,43%`)** | **`97.017` (`18,71%`)** |
| — Thiếu đúng `1` hành | `271.481` (`52,37%`) | `92.757` (`17,89%`) |
| — Thiếu đúng `2` hành | `84.030` (`16,21%`) | `4.150` (`0,80%`) |
| — Thiếu đúng `3` hành | `4.400` (`0,85%`) | `110` (`0,02%`) |
| — Thiếu `4` hành (thuần `1` hành) | `21` (`0,00%`) | **`0` (`0,00%`)** |

- Có tới **`262.915` lá (`50,72%` toàn bộ dân số mô hình!)** trông như thiếu hành trên `8` chữ gốc nhưng **thực chất đầy đủ cả `5` hành** khi mở *Tàng Can* — tức **`262.915 / 359.932 = 73,05%`** lời chẩn đoán *"khuyết ngũ hành bề mặt"* bị *Tàng Can* bác bỏ!
- Không tồn tại bất kỳ lá nào trong `518.400` bộ chỉ có duy nhất `1` hành khi tính đủ *Tàng Can* (`khuyết 4 = 0`).

### So sánh từng hành (`8` chữ gốc vs *Tàng Can `30°`*)

| Hành | Khuyết ở `8` chữ gốc | Khuyết cả *Tàng Can* | Được *Tàng Can* bổ sung | Tỷ lệ *"cứu sống"* trên ca bề mặt |
|---|---:|---:|---:|---:|
| Kim | `105.600` (`20,37%`) | `25.120` (`4,85%`) | `80.480` | `76,21%` |
| Mộc | `105.600` (`20,37%`) | `25.905` (`5,00%`) | `79.695` | `75,47%` |
| Thủy | `102.400` (`19,75%`) | `24.649` (`4,75%`) | `77.751` | `75,93%` |
| Hỏa | `99.225` (`19,14%`) | `23.409` (`4,52%`) | `75.816` | `76,41%` |
| **Thổ** | `40.000` (`7,72%`) | **`2.304` (`0,44%`)** | `37.696` | **`94,24%`** |

Vì `8/12` Địa chi đều chứa **Thổ** trong *Tàng Can* (chỉ `Tý`, `Mão`, `Dậu`, `Hợi` không có Thổ), tỷ lệ **thực sự khuyết Thổ hoàn toàn** rơi xuống còn **`0,44%`** (`2.304/518.400`), tức *Tàng Can* xóa bỏ **`94,24%`** số ca tưởng khuyết *Thổ*!

---

## 3. Kết quả `TN53` — Tỷ lệ nền *Tuần Không Vong* trên `518.400` bộ

Mỗi trong `6` tuần *Giáp* có đúng `2` chi trống (*Giáp Tý*: Tuất–Hợi; *Giáp Tuất*: Thân–Dậu; *Giáp Thân*: Ngọ–Mùi; *Giáp Ngọ*: Thìn–Tỵ; *Giáp Thìn*: Dần–Mão; *Giáp Dần*: Tý–Sửu):

| Số trụ phạm *Không Vong* (trong Năm, Tháng, Giờ) | Số lá / `518.400` | Tỷ lệ chính xác |
|---|---:|---:|
| `0` trụ (sạch *Không Vong*) | `300.000` | `57,87%` |
| `1` trụ | `180.000` | `34,72%` |
| `2` trụ | `36.000` | `6,94%` |
| `3` trụ (cả Năm, Tháng, Giờ) | `2.400` | `0,46%` |
| **Ít nhất `1` trụ (`>= 1`)** | **`218.400`** | **`42,13%`** |

- Từng trụ riêng lẻ (*Năm*, *Tháng*, *Giờ*) đều đúng **`86.400/518.400 = 16,67%`** (`2/12 = 1/6`).
- Tổng tỷ lệ ít nhất `1` trụ dính *Không Vong* là **`42,13%`**, khớp tuyệt đối kỳ vọng độc lập **`1 − (10/12)³ = 42,13%`** (ràng buộc *Ngũ Hổ Độn / Ngũ Thử Độn* chỉ khóa Thiên can nên không làm lệch xác suất *Không Vong* theo Địa chi).

---

## 4. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Khi tính đủ *Tàng Can `30°`*, tỷ lệ khuyết ít nhất `1` hành sụt từ **`69,43%`** xuống **`18,71%`**; **`73,05%`** (`262.915/359.932`) ca *"khuyết bề mặt"* thực chất đã đủ cả `5` hành; khuyết *Thổ* hoàn toàn chỉ **`0,44%`** | Bổ sung tỷ lệ *Tàng Can* `18,71%` (và `42,13%` *Không Vong*) vào bảng tỷ lệ nền trên báo cáo web / PDF tổng tập `v9.0` | Dựa vào `8` chữ bề mặt để phán *"lá này thiếu hành hoàn toàn"* (sai bản chất ở **`73,05%`** số ca!) |
| Đúng **`42,13%`** (`218.400/518.400`) lá Bát Tự tự nhiên có ít nhất `1` trụ (*Năm/Tháng/Giờ*) rơi vào *Tuần Không Vong*; từng trụ là **`16,67%`** | Kiểm định trên `386` lời bình vận cổ điển xem *Không Vong* ở trụ Tháng/Giờ có mang thông tin vượt tỷ lệ nền `16,67%` hay không | Xem nhãn *"gặp Không Vong"* như dấu hiệu hiếm gặp hay bất thường — thực tế cứ `10` lá có hơn `4` lá mang sẵn |
| Không tồn tại bất kỳ lá nào trong `518.400` bộ chỉ có `1` hành khi mở *Tàng Can* (`0/518.400`) | — | Hiểu nhầm *"cách cục thuần một hành"* nghĩa là `0` dấu vết của cả `4` hành còn lại trong *Tàng Can* |


# Chương 24 — Tỷ Lệ Nền Xung–Hợp–Hại, Tam Hợp, Tự Hình & Ngũ Hợp

> **Chặng 125 (`TN54–TN55`)** · Đếm tổ hợp chính xác tuyệt đối (`0` sai số lấy mẫu) · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · Tái lập tất định 100% trên đủ `12⁴ = 20.736` bộ `4` Địa chi (nhân `25` = `518.400` lá) và `518.400` tổ hợp `4` Thiên can.

---

## 1. Mục tiêu & phương pháp

Hai kiểm chứng tỷ lệ nền trực diện chống ảo giác *"cấu trúc hiếm"* khi luận `4` trụ:

1. **(`TN54`) Bao nhiêu phần trăm lá số tự nhiên mang *Lục Xung*, *Lục Hợp*, *Lục Hại*, *Tam Hợp đủ 3*, *Tam Hội đủ 3* hoặc *Tự Hình*?** Vì cả `518.400` bộ chiếu đều lên `20.736` bộ `4` Địa chi (đúng `25` lá/bộ), quét vét cạn `20.736` bộ cho kết quả chính xác tuyệt đối.
2. **(`TN55`) Ràng buộc *Ngũ Hổ Độn* và *Ngũ Thử Độn* có làm lệch tỷ lệ *Ngũ Hợp Thiên Can* khỏi nền `4` Thiên can độc lập đều (`4.630/10.000 = 46,30%`), và tỷ lệ *Thuần Dương / Thuần Âm* (`4` trụ cùng cực) khỏi `12,50%` hay không?** *(Lưu ý: xấp xỉ `1 − 0,9⁶ = 46,86%` không chính xác vì `6` cặp `C(4,2)` có chung đỉnh trên `K₄` nên không độc lập lẫn nhau.)*

---

## 2. Kết quả `TN54` — Quan hệ `4` Địa chi trên `20.736` tổ hợp (`518.400` lá)

| Quan hệ Địa chi | Tổ hợp / `20.736` | Số lá / `518.400` | Tỷ lệ chính xác |
|---|---:|---:|---:|
| *Lục Xung* (bất kỳ cặp nào) | `8.364` | `209.100` | **`40,34%`** |
| *Lục Xung* (chỉ cặp liền kề) | `4.764` | `119.100` | `22,97%` |
| *Lục Hợp* (bất kỳ cặp nào) | `8.364` | `209.100` | **`40,34%`** |
| *Lục Hợp* (chỉ cặp liền kề) | `4.764` | `119.100` | `22,97%` |
| *Lục Hại* (bất kỳ cặp nào) | `8.364` | `209.100` | **`40,34%`** |
| **Đồng thời có cả *Lục Xung* lẫn *Lục Hợp*** | `3.384` | `84.600` | **`16,32%`** |
| **Sạch cả *Lục Xung* lẫn *Lục Hại*** | `7.392` | `184.800` | **`35,65%`** |
| *Tam Hợp* đủ `3` chi | `1.008` | `25.200` | **`4,86%`** |
| *Tam Hội* đủ `3` chi | `1.008` | `25.200` | **`4,86%`** |
| *Tự Hình* (`Thìn/Ngọ/Dậu/Hợi` lặp `>= 2`) | `3.048` | `76.200` | **`14,70%`** |
| Cả `4` Địa chi khác nhau hoàn toàn | `11.880` | `297.000` | `57,29%` |

- **Đẳng cấu ghép cặp hoàn hảo:** vì *Lục Xung*, *Lục Hợp* và *Lục Hại* đều chia `12` chi thành `6` cặp rời nhau, xác suất gặp bất kỳ một phép nào đều **bằng nhau tuyệt đối `40,34%`** (liền kề `22,97%`); tương tự *Tam Hợp* và *Tam Hội* đều đúng **`4,86%`**.
- **Hệ quả thực tế:** tới **`64,35%`** lá Bát Tự (`100% − 35,65%`) tự nhiên có ít nhất `1` cặp *Xung* hoặc *Hại*! Phân bố số chi khác nhau: `1` chi **`12`** (`0,06%`), `2` chi **`924`** (`4,46%`), `3` chi **`7.920`** (`38,19%`), `4` chi **`11.880`** (`57,29%`).

---

## 3. Kết quả `TN55` — *Ngũ Hợp Thiên Can* & *Thuần Dương / Thuần Âm* (`518.400` lá)

| Chỉ số Thiên can trên `518.400` lá | Số lá | Tỷ lệ chính xác | Kỳ vọng độc lập |
|---|---:|---:|---:|
| *Ngũ Hợp* (bất kỳ cặp nào trong `6` cặp) | `239.976` | **`46,29%`** | `46,30%` (`−0,01` điểm) |
| *Ngũ Hợp* (chỉ cặp liền kề) | `140.472` | `27,10%` | `27,10%` |
| *Thuần Dương* (`4` trụ cùng Dương) | `32.400` | `6,25%` | `6,25%` |
| *Thuần Âm* (`4` trụ cùng Âm) | `32.400` | `6,25%` | `6,25%` |
| **Gộp *Thuần Dương* hoặc *Thuần Âm*** | **`64.800`** | **`12,50%`** | `12,50%` |

*(So với nền chính xác `4` Thiên can độc lập đều `4.630/10.000 = 46,3000%`, ràng buộc Ngũ Hổ Độn × Ngũ Thử Độn chỉ tạo mức lệch cực nhỏ **`−0,0083` điểm `%` (`−0,01` điểm `%`)** — không phải `−0,56` điểm `%` như khi dùng xấp xỉ sai `1 − 0,9⁶ = 46,8559%` vốn bỏ qua tương quan chung đỉnh. Cả hai quy tắc giữ nguyên tỷ lệ cùng cực `50%` và ánh xạ các cặp Ngũ Hợp khác cực lên cùng chu kỳ `12` can; riêng cực tính âm/dương của `4` trụ vẫn độc lập `1/8 = 12,50%`.)*

---

## 4. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Mỗi quan hệ *Lục Xung*, *Lục Hợp*, *Lục Hại* xuất hiện ở **`40,34%`** lá (`209.100/518.400`, liền kề **`22,97%`**); **`64,35%`** lá có ít nhất `1` *Xung* hoặc *Hại*; *Ngũ Hợp* đạt **`46,29%`** | Gắn tỷ lệ nền **`40,34%` / `4,86%` / `12,50%`** vào bảng tổng hợp đối chiếu trong ấn bản `v9.0` | Dọa người xem khi lá số có *Lục Xung*, *Lục Hại* hoặc *Ngũ Hợp* — `~4–5/10` tổ hợp hợp lệ (không gian đều `518.400` bộ) đều mang sẵn |
| Chỉ *Tam Hợp đủ `3`* và *Tam Hội đủ `3`* (**`4,86%`** mỗi loại) cùng *đồng thời `4` chi giống hệt* (**`0,06%`**) mới thực sự hiếm | Kiểm chứng trên `386` lời bình vận cổ điển xem *Tam Hợp / Tam Hội đủ `3`* có tỷ lệ ứng nghiệm cao hơn tỷ lệ nền `4,86%` hay không | Xem *Thuần Dương / Thuần Âm* (**`12,50%`**, cứ `8` lá có `1` lá) hay *Tự Hình* (**`14,70%`**) như trường hợp đặc biệt cực hiếm |
| So với nền `4` can độc lập đều chính xác **`46,30%`** (`4.630/10.000`), *Ngũ Hổ Độn × Ngũ Thử Độn* chỉ làm lệch **`−0,01` điểm `%`** (`46,29%`, chính xác `−0,0083` điểm `%`) và giữ nguyên **`12,50%`** *Thuần Dương / Âm* | — | Dùng xấp xỉ sai `1 − 0,9⁶ = 46,86%` (bỏ qua tương quan chung đỉnh giữa `6` cặp) rồi quy mức chênh `−0,56` điểm `%` cho *Ngũ Hổ Độn / Ngũ Thử Độn* |


# Chương 25 — Kiểm Định Không Vong, Tam Hợp, Lục Xung & Trường Sinh

> **Chặng 128 (`TN56–TN58`)** · `Monte Carlo = 20.000` hoán vị (`hạt giống ngẫu nhiên 20261231`) + hiệu chỉnh đa giả thuyết **`hiệu chỉnh đa giả thuyết` (`m = 16`, `α = 0,003125`)** · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · Kiểm thử trực tiếp `3` giả thuyết mở từ Chuyên khảo 21, 23 và 24 trên `219` lá / `386` lời bình vận (*`353`* dòng có Địa chi Đại Vận, *`33`* dòng chỉ ghi Thiên can; tỷ lệ vận thuận nền **`200/386 = 51,81%`**).

---

## 1. Phạm vi & cảnh báo học thuật

- Mọi kết luận dưới đây chỉ đo **hệ thống bình chú cổ điển của Nhậm Thiết Tiều** (*Trích Thiên Tủy Xiển Vi*, văn bản lịch sử), **không** đồng nhất với xác suất sự kiện đời thực của người đương đại.
- Để chống dò ngưỡng hậu nghiệm (*p-hacking*), toàn bộ `16` phép thử chính được khai báo trước khi chạy; các phép tách sâu biến nhiễu cho đại vận có Lục Xung bản mệnh ở mục 3.3 được ghi tách rõ là **kiểm tra độ nhạy hậu nghiệm** (không tính vào `m = 16`).

---

## 2. Kết quả `TN56` — *Tuần Không Vong* (không lệch chọn mẫu, `0` sức dự báo)

| Kiểm tra | Mẫu sách (`219` lá / `386` dòng) | Chuẩn nền / nhóm đối chứng | Chênh lệch | Giá trị `p` (`hiệu chỉnh đa giả thuyết`) |
|---|---:|---:|---:|---:|
| Lệch chọn mẫu: `>= 1` trụ *Không Vong* | `87/219` (`39,73%`) | `42,13%` (`518.400` bộ) | `−2,40` điểm `%` | `0,4942` (nhị thức) |
| Lệch chọn mẫu: *Năm / Tháng / Giờ* | `18,26%` / `14,16%` / `17,81%` | `16,67%` mỗi trụ | `+1,60 / −2,51 / +1,14` | `0,5255 / 0,3645 / 0,6502` |
| Bản mệnh `>= 1` trụ *Không Vong* → vận tốt | `72/136` (`52,94%`) | `128/250` (`51,20%`) | `+1,74` điểm `%` | `0,7190` (`1,0000`) |
| Bản mệnh *Tháng/Giờ* dính *Không Vong* | `51/95` (`53,68%`) | `149/291` (`51,20%`) | `+2,48` điểm `%` | `0,6387` (`1,0000`) |
| *Đại Vận* chạm *Không Vong* (`353` dòng) | `33/61` (`54,10%`) | `153/292` (`52,40%`) | `+1,70` điểm `%` | `0,8921` (`1,0000`) |

**Kết luận:** **Bác bỏ hoàn toàn** giả thuyết *Tuần Không Vong* dự báo vận xấu hơn tỷ lệ nền trong *Trích Thiên Tủy Xiển Vi* (`p hiệu chỉnh = 1,00` ở cả `3/3` phép thử).

---

## 3. Kết quả `TN57` — *Xung–Hợp–Hại, Tam Hợp/Hội, Tự Hình & Thuần Dương/Âm*

### 3.1. Lệch chọn mẫu rõ rệt trong `219` lá cổ so với toàn không gian `518.400` bộ

| Đặc điểm bản mệnh | `219` lá sách | Nền `518.400` bộ | Chênh lệch | `p` nhị thức |
|---|---:|---:|---:|---:|
| ***Thuần Dương / Thuần Âm*** | `44/219` (**`20,09%`**) | `12,50%` | **`+7,59` điểm `%`** | **`0,001421`** (`1,61×`) |
| ***Tự Hình*** | `49/219` (**`22,37%`**) | `14,70%` | **`+7,68` điểm `%`** | **`0,002185`** (`1,52×`) |
| ***Tam Hội* đủ `3`** | `21/219` (**`9,59%`**) | `4,86%` | **`+4,73` điểm `%`** | **`0,003881`** (`1,97×`) |
| *Tam Hợp* đủ `3` | `17/219` (`7,76%`) | `4,86%` | `+2,90` điểm `%` | `0,057026` |
| *Sạch Xung và Hại* | `95/219` (`43,38%`) | `35,65%` | `+7,73` điểm `%` | `0,019719` |
| *Ngũ Hợp* | `84/219` (`38,36%`) | `46,29%` | `−7,94` điểm `%` | `0,021026` |
| *Lục Xung / Lục Hợp / Lục Hại* | `36,53%` / `36,07%` / `33,79%` | `40,34%` | `−3,81 / −4,26 / −6,55` | `0,2706 / 0,2152 / 0,0536` |

Tác giả cổ điển ưu tiên tuyển chọn những lá số có cấu trúc **cực đoan và dễ bàn** (*Tam Hội*, *Tự Hình*, *Thuần Dương/Âm* cao gấp `1,52×–1,97×` tỷ lệ nền tự nhiên).

### 3.2. `8` phép thử chính trên lời bình vận (`Monte Carlo = 20.000`, `m = 16`)

| Phép thử | Nhóm có dấu hiệu | Nhóm không có | Chênh lệch | `MC p` | `p hiệu chỉnh` |
|---|---:|---:|---:|---:|---:|
| Bản mệnh *Tam Hợp* đủ `3` | `15/30` (`50,00%`) | `185/356` (`51,97%`) | `−1,97` điểm `%` | `0,8211` | `1,0000` |
| Bản mệnh *Tam Hội* đủ `3` | `16/38` (`42,11%`) | `184/348` (`52,87%`) | `−10,77` điểm `%` | `0,1891` | `1,0000` |
| Bản mệnh sạch *Xung và Hại* | `101/175` (`57,71%`) | `99/211` (`46,92%`) | `+10,79` điểm `%` | `0,0217` | `0,3472` |
| Bản mệnh *Thuần Dương / Âm* | `42/67` (`62,69%`) | `158/319` (`49,53%`) | `+13,16` điểm `%` | `0,0245` | `0,3920` |
| *Đại Vận* ghép đủ *Tam Hợp* | `16/29` (`55,17%`) | `170/324` (`52,47%`) | `+2,70` điểm `%` | `0,8485` | `1,0000` |
| *Đại Vận* ghép đủ *Tam Hội* | `5/11` (`45,45%`) | `181/342` (`52,92%`) | `−7,47` điểm `%` | `0,7578` | `1,0000` |
| *Đại Vận Lục Hợp* bản mệnh | `62/109` (`56,88%`) | `124/244` (`50,82%`) | `+6,06` điểm `%` | `0,3016` | `1,0000` |
| ***Đại Vận Lục Xung* bản mệnh (DUY NHẤT ĐẠT)** | **`50/123` (`40,65%`)** | **`136/230` (`59,13%`)** | **`−18,48` điểm `%`** | **`0,001600`** | **`0,025599`** |

### 3.3. Kiểm tra độ nhạy hậu nghiệm cho ***Đại Vận Lục Xung* bản mệnh** (khử biến nhiễu văn bản & ghép vận)

- **Vận đơn chi (`283` dòng):** ***Lục Xung*** tụt còn **`24/88 = 27,27%`** so với **`110/195 = 56,41%`** (**`−29,14` điểm `%`**, `Fisher p = 0,000006`!). Ngược lại, trong cùng tập `283` dòng, *Lục Hợp* (`+6,31` điểm `%`, `p = 0,3557`) và *Lục Hại* (`+2,26` điểm `%`, `p = 0,7984`) **đều vô hiệu**.
- **Vì sao gộp toàn bộ `353` dòng chỉ còn `−18,48` điểm `%`?** Nhóm vận ghép `2` chi (`67` dòng) thường gộp khen cả đoạn `20` năm tốt (`23/32 = 71,88%` vs `26/35 = 74,29%`, `p = 1,0000`), và `3/3` dòng ghép `3` chi đều thuận — làm loãng tín hiệu đơn chi.
- **Loại sạch chữ Hán `"冲"` trong lời bình** (kiểm tra chống vòng lặp đọc văn bản): còn **`20/65 = 30,77%`** vs **`110/189 = 58,20%`** (**`−27,43` điểm `%`**, `p = 0,000165`)! (*Chữ `"冲"` xuất hiện ở `23` dòng có xung và `6` dòng không xung.*)
- **Loại sạch các từ tang sự (`亡 / 死 / 卒 / 不禄`)** trên vận đơn chi: **`24/46 = 52,17%`** vs **`109/154 = 70,78%`** (**`−18,61` điểm `%`**, `p = 0,021729`).
- **So cặp ngay trong cùng một lá số** (loại bỏ hoàn toàn khác biệt giữa người này với người kia): trên `61` lá có cả vận xung lẫn vận không xung → **`31` lá kém hơn vs `9` lá tốt hơn** (`21` hòa, `TB −31,97` điểm `%`, `sign p = 0,000680`); riêng vận đơn chi (`37` lá) → **`18` kém vs `3` tốt** (`16` hòa, `TB −39,64` điểm `%`, `sign p = 0,001490`).
- **Phân rã theo trụ bị xung (`353` dòng):** trụ *Tháng* `−17,58` điểm `%` (`p = 0,029052`), trụ *Ngày* `−10,86` (`p = 0,198498`), trụ *Năm* `−10,68` (`p = 0,326107`), trụ *Giờ* `−2,96` (`p = 0,853171`).

---

## 4. Kết quả `TN58` — *Vòng Trường Sinh `12` cung* (đồng thuận *không* ủng hộ đổi Âm Can sang đi thuận)

| Kiểm tra trên dòng có Địa chi Đại Vận | `n` | `r` (`R²`) | Đúng dấu (`score ≠ 0`) | `MC p` | `p hiệu chỉnh` |
|---|---:|---:|---:|---:|---:|
| Toàn bộ — Chuẩn cổ điển (Âm nghịch, *Hỏa–Thổ*) | `353` | `+0,0523` (`0,27%`) | `168/326` (`51,53%`) | `0,3314` | `1,0000` |
| Toàn bộ — Đồng hành thuận cả Âm Can | `353` | `+0,0169` (`0,03%`) | `161/322` (`50,00%`) | `0,7536` | `1,0000` |
| Toàn bộ — Điểm trợ lực *Tàng Can `30°`* | `353` | `−0,0714` (`0,51%`) | `163/352` (`46,31%`) | `0,1802` | `1,0000` |
| **Âm Can — Chuẩn cổ điển (nghịch hành)** | `108` | **`+0,2134` (`4,55%`)** | **`59/100` (`59,00%`)** | `0,028049` | `0,4488` |
| **Âm Can — Đồng hành thuận** | `108` | `+0,0893` (`0,80%`) | `52/96` (`54,17%`) | `0,3621` | `1,0000` |
| Dương Can — Chuẩn cổ điển (mô tả) | `245` | `−0,0165` (`0,03%`) | `109/226` (`48,23%`) | `0,7973` | — |
| *Mậu/Kỷ* — *Hỏa–Thổ* vs *Thủy–Thổ* (mô tả) | `55` | `−0,0158` vs `+0,0320` | `50,00%` vs `51,02%` | `0,9315 / 0,8138` | — |

- **McNemar ghép cặp trên Âm Can (`50` cặp lệch):** chuẩn cổ điển đúng riêng `27`, đồng hành thuận đúng riêng `23` (`p = 0,671811`). **Không có bằng chứng** rằng bỏ quy tắc nghịch hành Âm Can làm dự báo tốt hơn — thậm chí điểm số thô còn nghiêng ngược về chuẩn cổ điển (`59,00%` vs `54,17%`).
- **McNemar trên *Mậu/Kỷ* (`46` cặp lệch):** *Hỏa–Thổ* đúng riêng `22`, *Thủy–Thổ* đúng riêng `24` (`p = 0,882996`) — hòa ngang tung đồng xu.

---

## 5. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Trong *Trích Thiên Tủy Xiển Vi*, ***Đại Vận Lục Xung* bản mệnh là tín hiệu duy nhất qua `hiệu chỉnh đa giả thuyết m = 16`** (`40,65%` vs `59,13%`, **`−18,48` điểm `%`**, `p hiệu chỉnh = 0,025599`); tách vận đơn chi còn **`−29,14` điểm `%`** (`p = 0,000006`), trụ vững sau khi bỏ chữ `"冲"` (`−27,43` điểm `%`), bỏ từ tang sự (`−18,61` điểm `%`) và so cặp ngay trong cùng lá (`31` vs `9`, `p = 0,000680`) | Kiểm chứng độc lập quy luật *Đại Vận Lục Xung* trên tập tiểu sử lịch sử ngoài sách (*`N >= 300`*, kiểm mù hoàn toàn) để phân biệt quy ước bình chú của Nhậm Thiết Tiều với tương quan thực tế | Áp máy móc *"vận xung chắc chắn xấu"* lên đời thực — đây mới là phát hiện trên **văn bản cổ điển**, chưa phải bằng chứng nhân quả đời sống |
| Bộ `219` lá sách cổ có **lệch chọn mẫu thật**: *Thuần Dương/Âm* (`20,09%` vs `12,50%`, `p = 0,001421`), *Tự Hình* (`22,37%` vs `14,70%`, `p = 0,002185`), *Tam Hội đủ `3`* (`9,59%` vs `4,86%`, `p = 0,003881`) | Cập nhật tỷ lệ nền `Xung/Hợp/Hại` (`40,34%`), `Tam Hợp/Hội` (`4,86%`) và lưu ý độ lệch mẫu cổ thư khi dựng ấn bản `v10.0` | Coi `219` lá *Trích Thiên Tủy* là mẫu đại diện ngẫu nhiên cho dân số |
| *Tuần Không Vong* (`p hiệu chỉnh = 1,00`), *Tam Hợp / Tam Hội* (`p hiệu chỉnh = 1,00`), *Vòng Trường Sinh* toàn bộ (`p hiệu chỉnh = 1,00`), và đổi *Hỏa–Thổ ↔ Thủy–Thổ* (`p = 0,8830`) **đều vô hiệu** trên `386` lời bình | Giữ nguyên quy ước hiển thị cổ điển của *Vòng Trường Sinh* (chỉ ghi chú tương quan *Tàng Can* thấp cho *Ất/Đinh/Quý*) | Sửa mã *Vòng Trường Sinh* sang bỏ nghịch hành Âm Can chỉ dựa trên tương quan tĩnh với *Tàng Can* — thực nghiệm bác bỏ giả thuyết đó (`27` vs `23`, `p = 0,6718`) |


# Chương 26 — Giải Phẫu Cơ Chế Lục Xung Đại Vận & Kiểm Chứng Ngoài Mẫu

> **Chặng 129 (`TN59–TN60`)** · Nối tiếp phát hiện *Lục Xung Đại Vận* ở Chuyên khảo 25 trên `353` dòng có Địa chi Đại Vận (`209` lá; riêng vận đơn chi là **`283` dòng / `193` lá**) · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · Kiểm chứng ngoài mẫu cả `5-fold` theo cụm lá lẫn bỏ từng lá một (*Leave-One-Chart-Out*), **chỉ mô tả quy ước bình chú cổ điển** (*Trích Thiên Tủy Xiển Vi*, không đồng nhất nhân quả đời thực).

---

## 1. Câu hỏi nghiên cứu

Sau khi Chuyên khảo 25 thấy *Đại Vận Lục Xung* với bản mệnh làm giảm mạnh tỷ lệ vận thuận (`−18,48` điểm `%` toàn bộ, `−29,14` điểm `%` ở vận đơn chi), Chuyên khảo 26 đặt `4` câu hỏi cơ chế:

1. **Có phải do nhiễu cường độ lá số?** Phân tầng theo `3` vùng phe mình (`< 40%`, `40–80%`, `>= 80%`) bằng kiểm định `Cochran–Mantel–Haenszel` (*CMH*).
2. **Nhóm *Tứ Khố* (*Thìn–Tuất, Sửu–Mùi*) có thật sự tốt lên nhờ *"xung khai mộ khố"* không?** So sánh `3` nhóm và đủ `6` cặp *Lục Xung*.
3. **Quan niệm *"xung khứ Kỵ thần thì tốt"* có đúng trên văn bản này không?** Đối chiếu cả phép cân bằng *Phù ức* lẫn nhãn *Dụng thần* gốc của Nhậm Thiết Tiều (`85/386` dòng khớp, tức `80/353` dòng có Địa chi).
4. **Một luật siêu đơn giản *«tránh Lục Xung»* so với *Phù ức* và ngưỡng lật `80%` thì thắng hay thua khi kiểm ngoài mẫu?**

---

## 2. Kết quả `TN59` — Tín hiệu *Lục Xung* xuyên suốt mọi tầng, không tuân *Phù ức*

### 2.1. Phân tầng theo cường độ bản mệnh (`CMH`)

| Vùng phe mình | Toàn bộ (`353` dòng): Xung vs Không | Chênh lệch (`p`) | Vận đơn chi (`283` dòng): Xung vs Không | Chênh lệch (`p`) |
|---|---:|---:|---:|---:|
| Nhược (`< 40%`) | `8/32` (`25,00%`) vs `47/81` (`58,02%`) | `−33,02` (`0,001762`) | **`3/24` (`12,50%`)** vs `35/66` (`53,03%`) | **`−40,53` (`0,000593`)** |
| Trung bình – vượng (`40–80%`) | `36/71` (`50,70%`) vs `65/103` (`63,11%`) | `−12,40` (`0,119226`) | `21/52` (`40,38%`) vs `57/90` (`63,33%`) | `−22,95` (`0,009184`) |
| **Cực vượng (`>= 80%`)** | `6/20` (`30,00%`) vs `24/46` (`52,17%`) | `−22,17` (`0,114063`) | **`0/12` (`0,00%`)** vs `18/39` (`46,15%`) | **`−46,15` (`0,004058`)** |
| **Tổng hợp phân tầng `CMH`** | `χ² = 12,0758`, **`OR = 0,4359`** | **`p = 0,000511`** | **`χ² = 23,1169`, `OR = 0,2380`** | **`p = 0,000002`** |

Bất kể lá số **nhược, cân bằng hay cực vượng**, *Đại Vận Lục Xung* đơn chi đều kéo tỷ lệ vận thuận sụt mạnh (`−22,95` đến `−46,15` điểm `%`); riêng vùng cực vượng `>= 80%` gặp xung đơn chi cho **`0/12` (`0,00%`)** ca thuận lợi.

### 2.2. Nhóm cặp *Lục Xung*, cả `6` cặp chi tiết và độ lặp

| Phân nhóm / cặp *Lục Xung* | Toàn bộ (`353` dòng) | Vận đơn chi (`283` dòng) |
|---|---:|---:|
| *Không xung* (đối chứng) | `136/230` (`59,13%`) | `110/195` (`56,41%`) |
| *Tứ Chính* (*Tý–Ngọ, Mão–Dậu*) | `17/47` (`36,17%`) | `8/31` (`25,81%`) |
| *Tứ Sinh* (*Dần–Thân, Tỵ–Hợi*) | `24/52` (`46,15%`) | `7/32` (`21,88%`) |
| *Tứ Khố* (*Thìn–Tuất, Sửu–Mùi*) | `15/31` (`48,39%`) | `9/25` (`36,00%`) |
| — *Mão–Dậu* / *Dần–Thân* / *Tỵ–Hợi* | `25,00%` / `46,67%` / `45,45%` | **`8,33%`** (`1/12`) / `21,05%` (`4/19`) / `23,08%` (`3/13`) |
| — *Thìn–Tuất* / *Sửu–Mùi* / *Tý–Ngọ* | `50,00%` / `46,15%` / `44,44%` | `35,71%` (`5/14`) / `36,36%` (`4/11`) / `36,84%` (`7/19`) |
| Xung `1` chi vs `>= 2` chi bản mệnh | `37/96` (`38,54%`) vs `13/27` (`48,15%`) | `21/74` (`28,38%`) vs `3/14` (`21,43%`) |

Cả **`6/6` cặp *Lục Xung*** trên vận đơn chi đều nằm dưới `37%` thuận lợi (thấp hơn nền *không xung* `56,41%`). *Tứ Khố* chỉ bớt gắt hơn *Tứ Sinh / Tứ Chính* (`36,00%` so với `21,88%–25,81%`), **không hề** mang nghĩa *"xung mở kho là tốt"* như lời truyền miệng.

### 2.3. Thử bác bỏ *"xung khứ Kỵ thần là tốt"*

- **Theo công thức *Phù ức*:**
  - Toàn bộ `353` dòng: xung *Kỵ* **`36/86` (`41,86%`)** vs xung *Dụng* **`13/36` (`36,11%`)**, chênh `+5,75` điểm `%` (`p = 0,686017`).
  - Vận đơn chi `283` dòng: xung *Kỵ* **`17/63` (`26,98%`)** vs xung *Dụng* **`7/25` (`28,00%`)**, chênh **`−1,02` điểm `%`** (`p = 1,000000`).
- **Theo nhãn *Dụng thần* gốc của Nhậm Thiết Tiều** (mẫu nhỏ, chưa đủ lực thống kê): toàn bộ `30` ca có xung → trúng *Dụng* `2/7` (`28,57%`) vs không trúng `14/23` (`60,87%`, `p = 0,203985`); riêng đơn chi (`20` ca) → `1/6` (`16,67%`) vs `7/14` (`50,00%`, `p = 0,324561`).

---

## 3. Kết quả `TN60` — Kiểm chứng ngoài mẫu (`5-fold` theo cụm lá & `McNemar`)

### 3.1. Đối chiếu trực tiếp các quy tắc không tham số

| Quy tắc dự đoán | Toàn bộ (`353` dòng) | Vận đơn chi (`283` dòng) | `McNemar` so với *chỉ tránh Xung* (đơn chi) |
|---|---:|---:|---:|
| *Phù ức* tuyến tính (`50%`) | `186/353` (`52,69%`) | `141/283` (`49,82%`) | **`85` vs `52`, `p = 0,006053`** |
| Ngưỡng lật cực vượng `80%` | `194/353` (`54,96%`) | `152/283` (`53,71%`) | `77` vs `55`, `p = 0,067170` |
| **Chỉ tránh *Lục Xung*** (`0` nếu xung, `1` nếu không) | **`209/353` (`59,21%`)** | **`174/283` (`61,48%`)** | *(Chuẩn đối chiếu)* |

*(Lưu ý kỹ thuật cho vùng `>= 80%`: trên vận đơn chi, quy tắc «đoán thuận theo phe mình» đúng `9/12` ở nhóm có xung chủ yếu vì `0/12` ca xung vốn đều xấu; ở nhóm không xung chỉ đạt `22/39 = 56,41%`.)*

### 3.2. Hồi quy *logistic* ngoài mẫu (`5-fold` theo cụm lá, `209` / `193` lá)

| Mô hình (đo ngoài mẫu `5-fold` cụm lá) | Toàn bộ (`353` dòng): Đúng / `độ phân biệt ROC` / `Log-Loss` / `Brier` | Vận đơn chi (`283` dòng): Đúng / `độ phân biệt ROC` / `Log-Loss` / `Brier` |
|---|---|---|
| **Chỉ *Lục Xung*** | **`59,21%`** / `0,5360` / **`0,6854`** / **`0,2460`** | **`61,48%`** / `0,5881` / **`0,6586`** / **`0,2331`** |
| Chỉ *Phù ức* | `49,58%` / `0,4765` / `0,6972` / `0,2520` | `53,00%` / `0,4931` / `0,6926` / `0,2497` |
| Kết hợp *Lục Xung* + *Phù ức* | `59,21%` / `0,5527` / `0,6864` / `0,2465` | `60,78%` / **`0,6216`** / `0,6583` / `0,2328` |

*(Cảnh báo phương pháp đo: khi bỏ đúng `1` lá mỗi lượt trên đặc trưng nhị phân đơn lẻ, `độ phân biệt ROC` bị đảo hạng giả tạo xuống `0,3452` / `0,3644` do tâm phân bố lớp bị lệch ngược — vì vậy bảng chính dùng `5-fold` theo cụm lá kết hợp `Log-Loss` và `Brier`; giá trị `độ phân biệt ROC` trong mẫu của Lục Xung là `0,5842` và `0,6252`.)*

---

## 4. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Trên *Trích Thiên Tủy Xiển Vi*, hiệu ứng *Lục Xung* đơn chi bền vững qua mọi tầng cường độ (**`CMH χ² = 23,1169`, `OR = 0,2380`, `p = 0,000002`**); cả **`6/6` cặp *Lục Xung*** đều dưới `37%` thuận lợi (`Mão–Dậu` thấp nhất `1/12 = 8,33%`) | Kiểm tra giả thuyết xung trúng *Dụng thần gốc* của Nhậm Thiết Tiều khi có mẫu lớn hơn (hiện mới có `20` ca đơn chi, `p = 0,324561`) | Tin truyền miệng *"Tứ Khố xung nhau là mở kho phát tài"* (`36,00%` thuận lợi trên đơn chi, vẫn thấp hơn `56,41%` nền không xung) |
| Luật đơn giản *chỉ tránh Lục Xung* đạt **`61,48%`** trên vận đơn chi, vượt *Phù ức* (`49,82%`, **`McNemar p = 0,006053`**); thêm *Phù ức* vào hồi quy `5-fold` hầu như không giảm `Log-Loss` (`0,6586 → 0,6583`) | Đối chiếu chéo với một bộ cổ thư Bát Tự độc lập khác (ngoài Nhậm Thiết Tiều) và tập danh nhân lịch sử để xác định đây là đặc trưng chung của môn học hay riêng tác giả | Dùng thẳng `độ phân biệt ROC` của *Leave-One-Out* trên một biến nhị phân duy nhất (`0,3452`) để bác bỏ mô hình — đó là lỗi đảo hạng thống kê kinh điển |
| Một phần thành tích vùng cực vượng `>= 80%` ở báo cáo cũ có dấu ấn của *Lục Xung*: toàn bộ **`12/12`** ca đơn chi cực vượng có xung đều xấu (`0,00%`) | — | Xem *Phù ức* là bộ giải thích đủ cho cả ca *Lục Xung*: xung *Kỵ* (`26,98%`) và xung *Dụng* (`28,00%`) gần như bằng nhau (`p = 1,00`) |


# Chương 27 — Kiểm Định TKĐX, Phục Ngâm & Nền Thái Tuế Đinh Mùi 2027

> **Chặng 131 (`TN61–TN62`)** · Kiểm định bác bỏ `Monte Carlo = 20.000` hoán vị (`hạt giống ngẫu nhiên 20261231`, `hiệu chỉnh đa giả thuyết m = 5`, `α = 0,01`) trên `353` dòng có Địa chi Đại Vận (`269` dòng đủ trụ Can–Chi; vận đơn chi `283` dòng / `199` dòng đủ trụ) của *Trích Thiên Tủy Xiển Vi*, kết hợp đếm tổ hợp chính xác trên toàn bộ **`518.400` bộ Bát Tự** cho năm **Đinh Mùi 2027** và kiểm bất biến trên cả **`60` Hoa Giáp** · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN61` — Các tín hiệu *"nặng ký"* truyền miệng đều không qua `hiệu chỉnh đa giả thuyết m = 5`

> **Định lý đồng nhất cực tính (phát hiện phụ):** Trong vòng `60` Hoa Giáp hợp lệ, mọi trụ đều có *Thiên can* và *Địa chi* cùng cực (cùng dương hoặc cùng âm), và mọi cặp *Lục Xung* cũng nối hai chi cùng cực. Vì thế, khi đã có *Lục Xung* địa chi, điều kiện *«khắc can cùng cực»* và *«khắc can bất kỳ»* (khắc `2` chiều) là **trùng khít 100%** (trên cả `269` dòng sách cổ lẫn `518.400` bộ hợp lệ).

### 1.1. `5` phép thử chính trên lời bình vận (`Monte Carlo = 20.000`, `m = 5`)

| Tín hiệu Đại Vận so với bản mệnh | Toàn bộ (`353` chi / `269` đủ trụ): Có vs Không (`MC p`, `p hiệu chỉnh`) | Vận đơn chi (`283` chi / `199` đủ trụ): Có vs Không (`MC p`, `p hiệu chỉnh`) |
|---|---|---|
| ***Thiên Khắc Địa Xung*** | `31/60` (`51,67%`) vs `118/209` (`56,46%`) — `−4,79` (`0,5607`, `1,0000`) | `9/32` (`28,12%`) vs `88/167` (`52,69%`) — `−24,57` (`0,0130`, `0,0652`) |
| ***Phục Ngâm*** (trùng hệt `1` trụ) | `15/25` (`60,00%`) vs `134/244` (`54,92%`) — `+5,08` (`0,6758`, `1,0000`) | `6/12` (`50,00%`) vs `91/187` (`48,66%`) — `+1,34` (`1,0000`, `1,0000`) |
| ***Tự Hình*** (*Thìn/Ngọ/Dậu/Hợi*) | `19/32` (`59,38%`) vs `167/321` (`52,02%`) — `+7,35` (`0,4653`, `1,0000`) | `12/24` (`50,00%`) vs `122/259` (`47,10%`) — `+2,90` (`0,8285`, `1,0000`) |
| ***Tương / Tam Hình*** | `76/124` (`61,29%`) vs `110/229` (`48,03%`) — `+13,26` (`0,0196`, `0,0982`) | `49/91` (`53,85%`) vs `85/192` (`44,27%`) — `+9,58` (`0,1638`, `0,8192`) |
| ***Lục Hại*** | `67/123` (`54,47%`) vs `119/230` (`51,74%`) — `+2,73` (`0,6556`, `1,0000`) | `44/90` (`48,89%`) vs `90/193` (`46,63%`) — `+2,26` (`0,7967`, `1,0000`) |

### 1.2. *Thiên Khắc Địa Xung* có nặng hơn *Lục Xung* địa chi thuần không?

Chỉ xét riêng các dòng đủ trụ Can–Chi **đang có *Lục Xung***:

- **Toàn bộ (`90` dòng):** *Thiên Khắc Địa Xung* **`31/60` (`51,67%`)** vs chỉ xung địa chi **`15/30` (`50,00%`)** — chênh **`+1,67` điểm `%`**, `Fisher p = 1,000000`.
- **Vận đơn chi (`55` dòng):** *Thiên Khắc Địa Xung* **`9/32` (`28,12%`)** vs chỉ xung địa chi **`11/23` (`47,83%`)** — chênh **`−19,70` điểm `%`**, `Fisher p = 0,163024` *(chưa đủ lực thống kê để tách khỏi tín hiệu Lục Xung đơn thuần ở Chuyên khảo 25–26)*.

---

## 2. Kết quả `TN62` — Tỷ lệ nền chính xác *«phạm năm Đinh Mùi 2027»* trên `518.400` bộ

Năm **Đinh Mùi `2027`** có chi xung **`Sửu`**, chi hại **`Tý`**, và hai chi hình **`Sửu, Tuất`** (hợp nhất `4` chi *Trực–Xung–Hại–Hình*: **`Mùi, Sửu, Tý, Tuất`**). Hai trụ *Thiên Khắc Địa Xung* với *Đinh Mùi* là **`Quý Sửu`** và **`Tân Sửu`**.

### 2.1. Chỉ xét trụ Năm (*tuổi*) vs xét bất kỳ trụ nào trong `4` trụ

| Nhãn phổ biến năm *Đinh Mùi 2027* | Chỉ xét trụ Năm (tuổi) | Có ít nhất `1` trong `4` trụ (`518.400` lá) | Tỷ lệ chính xác | Công thức đóng |
|---|---:|---:|---:|---:|
| *Phục Ngâm* (trùng hệt *Đinh Mùi*) | `1,67%` | `32.591` | **`6,29%`** | — |
| ***Thiên Khắc Địa Xung*** (*Quý/Tân Sửu*) | `3,33%` | `65.471` | **`12,63%`** | — |
| *Trực Thái Tuế* (`Mùi`) | `8,33%` | `152.375` | **`29,39%`** | `1 − (11/12)⁴` |
| *Xung Thái Tuế* (`Sửu`) | `8,33%` | `152.375` | **`29,39%`** | `1 − (11/12)⁴` |
| *Hại Thái Tuế* (`Tý`) | `8,33%` | `152.375` | **`29,39%`** | `1 − (11/12)⁴` |
| *Hình* (`Sửu/Tuất`) hoặc *Xung/Hại* (`Sửu/Tý`) | `16,67%` | `268.400` | **`51,77%`** | `1 − (10/12)⁴` |
| **Gộp *Trực / Xung / Hại / Hình*** (`4` chi) | **`33,33%`** (`1/3`) | **`416.000`** | **`80,25%`** (`4/5`) | `1 − (8/12)⁴` |

*(Ghi chú: riêng nhãn Trực/Xung/Hại chỉ lấy ở trụ Năm đã trúng **`1/4` dân số**; tính thêm Hình (`Tuất`) lên **`33,33%`**, tức cứ **`3` người Việt có `1` người** mang nhãn "phạm Thái Tuế" theo tuổi! Nếu quét cả `4` trụ thì tới **`4/5` (`80,25%`)** lá số đều có ít nhất `1` trụ dính `Mùi/Sửu/Tý/Tuất`.)*

### 2.2. Kiểm chứng tính bất biến trên cả `60` Hoa Giáp

- ***Phục Ngâm* (`>= 1` trụ):** dao động rất hẹp từ **`6,29%` đến `6,56%`** trên `60` năm (lệch nhẹ `0,27` điểm `%` do *Ngũ Hổ Độn / Ngũ Thử Độn*).
- ***Thiên Khắc Địa Xung* (`>= 1` trụ):** dao động rất hẹp từ **`12,63%` đến `12,89%`** (gần **`1/8`** lá số mọi năm đều dính!).
- **Gộp *Trực / Xung / Hại / Hình* (`>= 1` trong `4` trụ):** đúng **`3` mức rời rạc** tùy năm có `3`, `4` hay `5` chi liên quan: **`68,36%`** (`1 − (9/12)⁴`), **`80,25%`** (`1 − (8/12)⁴` — như *Đinh Mùi 2027*), và **`88,42%`** (*gần `9/10` người!*).

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Trong năm **Đinh Mùi `2027`**, **`33,33%`** người sinh trúng nhãn *Trực/Xung/Hại/Hình* theo tuổi; tính cả `4` trụ là **`80,25%`** (`416.000/518.400`), *Xung/Hại* là **`51,77%`**, *Thiên Khắc Địa Xung* là **`12,63%`**, *Phục Ngâm* là **`6,29%`** | Gắn dòng tỷ lệ nền **`33,33% / 80,25% / 12,63%`** lên màn hình xem năm `2027` để tránh tâm lý lo âu vô cớ dịp Tết | Hù dọa khách *"năm nay phạm Thái Tuế hay Thiên Khắc Địa Xung là hiếm và đáng sợ"* — thực tế cứ `3` người có `1` người phạm theo tuổi, và cứ `8` lá có `1` lá *TKĐX* trong cả `4` trụ |
| *Phục Ngâm* (`50,00%–60,00%` thuận lợi, `p hiệu chỉnh = 1,00`), *Tự Hình* (`p hiệu chỉnh = 1,00`), *Lục Hại* (`p hiệu chỉnh = 1,00`), và *Tam Hình* (`+9,58..+13,26` điểm `%` ngược hướng, `p hiệu chỉnh = 0,098–0,819`) **đều vô hiệu** trên *Trích Thiên Tủy* | Thử lại xem *Thiên Khắc Địa Xung* có nặng hơn *Lục Xung* địa chi thuần không trên mẫu lớn hơn (hiện trên `55` dòng đơn chi có xung: `28,12%` vs `47,83%`, `p = 0,163024`) | Coi *"khắc can cùng cực"* và *"khắc can bất kỳ"* là hai điều kiện khác nhau trên cặp *Lục Xung* — chúng trùng khít 100% do định lý cùng cực của `60` Hoa Giáp |
| `0/5` phép thử `TN61` đạt ý nghĩa sau `hiệu chỉnh đa giả thuyết` | — | Phán *Phục Ngâm* hay *Lục Hại* chắc chắn mang điềm xấu khi chưa kiểm nền |


# Chương 28 — Kiểm Định 8 Sao Thần Sát & Thông Căn Trên 518.400 Bộ

> **Chặng 134 (`TN63–TN64`)** · Kiểm định bác bỏ `Monte Carlo = 20.000` hoán vị **cấp lá** (`hạt giống ngẫu nhiên 20261231`, `hiệu chỉnh đa giả thuyết m = 8`, `α = 0,00625`) trên `219` lá / `386` lời bình *Trích Thiên Tủy Xiển Vi*, kết hợp đếm tổ hợp chính xác trên toàn bộ **`518.400` bộ Bát Tự** · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN63` — `8` sao *Thần Sát* nổi tiếng & tổng số sao *"lành / dữ"*

### 1.1. Từng sao (`4` sao lành + `4` sao dữ/trung tính, hoán vị cấp lá `MC = 20.000`)

| Sao *Thần Sát* | Lá có sao / `219` | Có sao → vận tốt | Không có → vận tốt | Chênh lệch | `MC p` (`p hiệu chỉnh`) |
|---|---:|---:|---:|---:|---:|
| *Thiên Ất Quý Nhân* (lành) | `135` (`61,64%`) | `121/232` (`52,16%`) | `79/154` (`51,30%`) | `+0,86` điểm `%` | `0,8559` (`1,0000`) |
| *Thiên Đức Quý Nhân* (lành) | `42` (`19,18%`) | `32/69` (`46,38%`) | `168/317` (`53,00%`) | `−6,62` điểm `%` | `0,2626` (`1,0000`) |
| *Văn Xương* (lành) | `96` (`43,84%`) | `91/167` (`54,49%`) | `109/219` (`49,77%`) | `+4,72` điểm `%` | `0,3219` (`1,0000`) |
| *Lộc Thần* (lành) | `86` (`39,27%`) | `73/151` (`48,34%`) | `127/235` (`54,04%`) | `−5,70` điểm `%` | `0,2356` (`1,0000`) |
| *Kình Dương* (dữ) | `85` (`38,81%`) | `86/167` (`51,50%`) | `114/219` (`52,05%`) | `−0,56` điểm `%` | `0,9123` (`1,0000`) |
| ***Kiếp Sát* (dữ — NGƯỢC DẤU)** | `59` (`26,94%`) | **`69/111` (`62,16%`)** | **`131/275` (`47,64%`)** | **`+14,53` điểm `%`** | **`0,0061` (`0,0488`)** |
| *Đào Hoa* (trung tính) | `87` (`39,73%`) | `84/169` (`49,70%`) | `116/217` (`53,46%`) | `−3,75` điểm `%` | `0,4340` (`1,0000`) |
| *Cô Thần* (dữ) | `36` (`16,44%`) | `31/64` (`48,44%`) | `169/322` (`52,48%`) | `−4,05` điểm `%` | `0,5339` (`1,0000`) |

- **`7/8` sao** (gồm cả *Thiên Ất Quý Nhân*, *Thiên Đức*, *Văn Xương*, *Lộc Thần*, *Kình Dương*, *Đào Hoa*, *Cô Thần*) đều hoàn toàn **vô hiệu** (`p hiệu chỉnh = 1,0000`).
- **Nghịch lý *Kiếp Sát*:** sao thường bị gán nhãn dữ lại cho tỷ lệ vận thuận **cao hơn `+14,53` điểm `%`** (`MC p = 0,006100`, sát ngưỡng `p hiệu chỉnh = 0,048798`; `Fisher p = 0,013109`). Kết quả ngược chiều và sát biên này cần được kiểm chứng lại trên tập ngoài cổ thư, **tuyệt đối không** xem là bằng chứng *Kiếp Sát* mang lại may mắn.

### 1.2. Tổng số sao *"lành"* và *"dữ"* không phân biệt được vận tốt / xấu

- **Trung bình số sao *"lành"*:** nhóm vận tốt **`6,285`** vs nhóm vận xấu **`6,403`** (`Mann–Whitney p = 0,625725`).
- **Trung bình số sao *"dữ"*:** nhóm vận tốt **`1,850`** vs nhóm vận xấu **`1,742`** (`Mann–Whitney p = 0,325177`).

---

## 2. Kết quả `TN64` — *Thông Căn* (`Lộc`, `Trường Sinh`, `Kho Mộ`) trên `518.400` bộ & `386` lời bình

### 2.1. Tỷ lệ nền chính xác trên `518.400` bộ (quy ước *Hỏa–Thổ* đồng cung)

| Trạng thái gốc *Nhật chủ* (`4` Địa chi) | Số lá / `518.400` | Tỷ lệ chính xác | Kỳ vọng đều |
|---|---:|---:|---:|
| Có *Lộc* | `145.720` | `28,11%` | `29,39%` |
| Có *Trường Sinh* | `159.030` | `30,68%` | `29,39%` |
| Có *Kho Mộ* | `152.375` | `29,39%` | `29,39%` |
| **Có ít nhất `1` trong `3` gốc** | **`354.375`** | **`68,36%`** | `68,36%` |
| **Hoàn toàn *vô căn* (`0` gốc)** | **`164.025`** | **`31,64%`** (`~1/3`) | `31,64%` |
| Có đủ cả `3` gốc | `6.300` | `1,22%` | — |

**Bất đối xứng ẩn theo *Nhật can*:** nhóm **Mộc / Kim** (*Giáp, Ất, Canh, Tân*) có tỷ lệ gặp *Lộc* tới **`35,81%`** — cao gấp **`1,56×`** nhóm **Hỏa / Thổ / Thủy** (*Bính, Đinh, Mậu, Kỷ, Nhâm, Quý*: **`22,97%`**), vì chỉ `4` trụ *Giáp Dần, Ất Mão, Canh Thân, Tân Dậu* mới *tự ngồi trên Lộc*! Tương tự, `5` can (*Ất, Bính, Mậu, Tân, Nhâm*) có gốc đạt **`71,88%`**, còn `5` can (*Giáp, Đinh, Kỷ, Canh, Quý*) đạt **`64,84%`**.

### 2.2. Kiểm định trên `386` lời bình & câu hỏi *«xung trúng gốc Nhật chủ»*

| Kiểm tra | Có dấu hiệu | Không có | Chênh lệch | `p` (`p hiệu chỉnh`) |
|---|---:|---:|---:|---:|
| Bản mệnh có ít nhất `1` gốc | `134/273` (`49,08%`) | `66/113` (`58,41%`) | `−9,32` điểm `%` | `0,0807` (`0,1614`) |
| Bản mệnh có *Lộc* | `73/151` (`48,34%`) | `127/235` (`54,04%`) | `−5,70` điểm `%` | `0,2349` (`0,4699`) |
| **Vận đơn chi *Lục Xung*: trúng gốc vs chi thường** | **`6/22` (`27,27%`)** | **`18/66` (`27,27%`)** | **`0,00` điểm `%`** | `1,0000` (Fisher) |
| Vận đơn chi *Lục Xung*: trúng *Lộc* vs chi thường | `2/12` (`16,67%`) | `22/76` (`28,95%`) | `−12,28` điểm `%` | `0,4996` (Fisher) |

Trên `88` vận đơn chi có *Lục Xung*, việc chi bị xung là **gốc *Nhật chủ*** hay **chi thường** đều cho đúng tỷ lệ vận thuận **`27,27%`** (`0,00` điểm `%` khác biệt).

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| **`31,64%`** (`164.025/518.400`) lá Bát Tự tự nhiên *vô căn* (`0` *Lộc / Trường Sinh / Kho Mộ*); nhóm *Mộc/Kim* gặp *Lộc* **`35,81%`** vs *Hỏa/Thổ/Thủy* **`22,97%`** (`1,56×`) | Đối chiếu thêm `28` sao *Thần Sát* còn lại hoặc đưa độ lệch *Lộc `1,56×`* vào chú thích học thuật khi biên tập tổng tập `v11.0` | Hoảng sợ khi nghe lá số *"vô căn"* (gần `1/3` dân số!) hoặc mặc định `10` Nhật can có cùng xác suất gặp *Lộc* |
| **`7/8` sao *Thần Sát*** nổi tiếng (`p hiệu chỉnh = 1,00`) và **tổng số sao *"lành / dữ"*** (`p = 0,6257 / 0,3252`) đều **không** phân biệt được vận tốt / xấu trong *Trích Thiên Tủy* | Kiểm chứng lại tín hiệu **ngược dấu** của *Kiếp Sát* (`62,16%` vs `47,64%`, `p hiệu chỉnh = 0,0488`) trên nguồn độc lập ngoài Nhậm Thiết Tiều | Đếm số lượng *"sao lành"* để chấm điểm lá số cao thấp, hoặc dọa người xem khi dính *Kình Dương / Cô Thần* |
| Trên `88` vận đơn chi có *Lục Xung*, xung trúng gốc (`27,27%`) và xung chi thường (`27,27%`) **giống hệt nhau (`p = 1,00`)** | Kiểm riêng *xung trúng Lộc* khi có mẫu lớn hơn (`n = 12`, `p = 0,4996`) | Khẳng định *"xung trúng gốc Nhật chủ luôn nặng hơn xung chi khác"* dựa trên tập hiện có |


# Chương 29 — Kiểm Toán 249 Luật Sổ Đời Sống & Lỗi Bỏ Ngày 29–31

> **Chặng 135 (`TN65–TN66`)** · Đối chiếu toàn bộ **`249` luật** (`244` luật đơn + `5` luật chia nhóm nhiều vế) trong bảng tỷ lệ *Sổ Đời Sống* hiện hành (`N = 3.000` lá/giới, bỏ ngày `29–31`) với mẫu độc lập **`N = 10.000` ngày giờ sinh phân bố đều trên toàn bộ lịch thật `1930-01-01..2020-12-31`** (`33.238` ngày, gồm đủ ngày `29, 30, 31` và năm nhuận; hạt giống `20261231`) · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN65` — Phân bố *Barnum*, độ lệch hiệu chuẩn & `29` nhóm điều kiện trùng

### 1.1. Phân bố rủi ro hiệu ứng chung chung (`244` luật đơn, `N = 10.000`)

| Khoảng tỷ lệ xuất hiện (`N = 10.000`) | Số luật | Tỷ trọng / `244` | Ví dụ tiêu biểu |
|---|---:|---:|---|
| **`>= 50%`** (rất đại trà) | `1` | `0,41%` | *Chi ngày nam không Tài* (`53,45%`) |
| **`30%–49,9%`** (dễ gây ngộ nhận) | `18` | `7,38%` | *Tài lộ* (`49,18%`), *Tỷ Kiếp* (`48,46%`), *Tài tàng* (`45,42%`), *Tỷ Kiếp nhiều* (`42,47%`) |
| `10%–29,9%` | `88` | `36,07%` | — |
| `1%–9,9%` | `121` | `49,59%` | — |
| **`< 1%`** (luật hiếm) | `16` | `6,56%` | *Viêm Thượng* (`0,31%`), *Thương Quan không Tài Quan* (`0,07%`) |

*(Riêng `5` câu chia nhóm nhiều vế hiển thị tỷ lệ từng vế thay vì tổng gộp: chẳng hạn câu phân loại «Chi ngày nam» chia đều `33,13% / 33,16% / 33,71%`, không phải `100%` đại trà cho một nhãn duy nhất.)*

### 1.2. Độ lệch hiệu chuẩn giữa mẫu cũ (`N = 3.000`) và mẫu toàn lịch (`N = 10.000`)

- Có **`13/249`** luật lệch `∣Δ∣ >= 1,5` điểm `%`, **`5/249`** luật lệch `∣Δ∣ >= 2,0` điểm `%`, **`18/249`** luật đạt `∣z∣ >= 2,0` và **`2/249`** luật vượt **`∣z∣ >= 3,0`** (sai khác lớn nhất **`−2,47` điểm `%`**, **`∣z∣` cực đại `3,694`**).
- **`0`** luật dùng chung bị lệch tỷ lệ giữa hai giới *nam / nữ*.

| Mã luật (top lệch tuyệt đối & `z`) | Cũ (`3.000`) | Toàn lịch (`10.000`) | `Δ` (điểm `%`) | `z` |
|---|---:|---:|---:|---:|
| *Chi ngày xung / hình* | `40,10%` | `37,63%` | **`−2,47`** | `−2,442` |
| *Nữ ngày–giờ hình* | `11,60%` | `9,31%` | **`−2,29`** | **`−3,694`** |
| *Thực Thần trụ giờ* (và cặp trùng) | `19,40%` | `17,19%` | **`−2,21`** | `−2,782` |
| *Ngày–giờ hình* | `14,10%` | `11,95%` | **`−2,15`** | **`−3,129`** |
| *Tài tàng* (cả `2` bản) | `47,10%` | `45,42%` | `−1,68` | `−1,620` |

### 1.3. Bất định lớn ở `15` luật hiếm (`< 1%` trên mẫu cũ `N = 3.000`)

Ở `N = 3.000`, tỷ lệ **`0,1%`** chỉ ứng với khoảng **`3` lá** — khoảng tin cậy `Wilson 95%` kéo dài từ **`0,03%` đến `0,29%`** (biên độ tương đối **`9,67×`** từ đầu mút làm tròn, tức **`8,63×`** trên số chưa làm tròn!). Khi đo lại trên `N = 10.000`:

- *Cách Viêm Thượng:* cũ **`0,10%`** (`3` lá, CI `[0,03%–0,29%]`) → mới **`0,31%`** (`31` lá, CI `[0,22%–0,44%]`) — **vọt ra ngoài cận trên `95%` của mẫu cũ**!
- *Thương Quan không Tài Quan:* cũ `0,10%` → mới **`0,07%`** (`7` lá).
- *Thương Quan hợp Sát:* cũ `0,80%` → mới **`1,00%`** (`100` lá).

### 1.4. **`29` nhóm điều kiện trùng khớp `100%`** (`36` lượt lặp trong `244` luật đơn!)

Quét chữ ký nhị phân trên cả `10.000` lá phát hiện **`29` nhóm luật** có tập lá kích hoạt **trùng khít hoàn toàn** (`100%` giống nhau):

- **Nhóm lớn nhất (`6` câu cùng `1` điều kiện!):** `hôn nhân nam tài nhiều`, `tài chính nam tài nhiều thân nhược`, `tài chính tài vượng thân nhược`, `tư vấn tài nhiều cần ấn`, `tư vấn tài nhiều nhà cửa`, `tư vấn tài nhiều vận tỷ kiếp` — tất cả cùng bám điều kiện *"Tài nhiều, thân nhược"* ở nam giới.
- **Ba nhóm `3` câu:** nhóm *Thương Quan* (`hôn nhân Thương Quan`, `tài chính Thương Quan kiêu`, `tài chính Thương Quan tài nghệ`), nhóm *Thương Quan gặp Tài*, và nhóm *Thương Quan gặp Quan*.
- **Lưu ý thực chất:** trong sách gốc, cùng một đặc điểm lá số được bình luận lặp lại ở các chương khác nhau (hôn nhân, tài vận, tính cách). Tuy nhiên, nếu giao diện liệt kê tách rời mà không gom nhóm theo điều kiện gốc, người đọc dễ hiểu nhầm là *"có `6` dấu hiệu độc lập cùng khẳng định một chuyện"*.

---

## 2. Kết quả `TN66` — Đo tác động bỏ sót ngày `29, 30, 31` (`8,01%` lịch thật)

| Chỉ số `1930-01-01..2020-12-31` | Giá trị |
|---|---:|
| Tổng số ngày thật trên lịch | **`33.238`** ngày |
| Số ngày `1–28` | `30.576` ngày |
| **Số ngày `29–31` bị bộ sinh cũ bỏ qua** | **`2.662` ngày (`8,01%`)** |
| Luật lệch `p < 0,05` thô (`day >= 29` vs `day <= 28`) | `20/249` *(kỳ vọng ngẫu nhiên: `12,45`)* |
| **Luật đạt `hiệu chỉnh đa giả thuyết` (`α = 0,000201`)** | **`0/249`** *(nhỏ nhất: `p = 0,000924`)* |

*(Tức là: bỏ sót ngày `29–31` là lỗi lấy mẫu thật cần vá khi sinh lại bảng tỷ lệ nền, nhưng **chưa làm sai lệch hệ thống** bất kỳ luật đơn lẻ nào sau `hiệu chỉnh đa giả thuyết`.)*

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Bộ sinh tỷ lệ *Sổ Đời Sống* cũ **bỏ sót `8,01%` số ngày sinh (`29–31`)**; trên `10.000` ngày toàn lịch có **`13`** luật lệch `>= 1,5` điểm `%`, **`2`** luật vượt `∣z∣ >= 3,0` (cực đại `−2,47` điểm `%`, `∣z∣ = 3,694`) | Nâng cấp bộ sinh tỷ lệ lên mẫu toàn lịch **`N >= 20.000` lá/giới** (gồm đủ ngày `29–31`) ở bản cập nhật kỹ thuật riêng | Xem con số `0,1%` sinh từ `3.000` lá là tỷ lệ chính xác (thực chất biên `95%` rộng **`8,63×`–`9,67×`**, ví dụ *Viêm Thượng* nhảy từ `0,10% → 0,31%`) |
| Có **`29` nhóm điều kiện trùng khớp `100%`** (`36` lượt lặp trong `244` luật đơn, lớn nhất **`6` câu** cùng `1` điều kiện *Tài nhiều thân nhược*) và **`19` luật đơn** xuất hiện trên **`>= 30%`** lá số | Cân nhắc hiển thị nhãn gom nhóm *"cùng gốc cấu trúc"* trên giao diện *Sổ Đời Sống* để chống hiệu ứng khuếch đại *Barnum* | Đếm `6` dòng bình luận lặp lại của cùng `1` điều kiện như `6` bằng chứng độc lập trên một lá số |
| Chênh lệch giữa ngày `29–31` và ngày `1–28` cho **`0/249`** luật đạt `hiệu chỉnh đa giả thuyết` (`α = 0,000201`); **`0`** luật dùng chung bị lệch nam / nữ | — | Cho rằng bộ đo cũ bỏ ngày `29–31` đã làm hỏng hoàn toàn thứ hạng hiếm / đại trà của `249` câu |


# Chương 30 — Khép Kín 36/36 Sao Thần Sát & Kiểm Định Nạp Âm

> **Chặng 137 (`TN67–TN68`)** · Hoàn tất **mốc `30` chuyên khảo thực chứng** (`TN1–TN68`) · `Monte Carlo = 20.000` hoán vị (`hạt giống ngẫu nhiên 20261231`, **`hiệu chỉnh đa giả thuyết m = 36`**, `α = 0,001389` cho trọn bảng *Thần Sát* phi giới tính) trên `219` lá / `386` lời bình *Trích Thiên Tủy Xiển Vi* (`269` dòng đủ trụ Can–Chi, `199` dòng đơn chi đủ trụ) · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN67` — Trọn bộ `36/36` sao *Thần Sát* phi giới tính (`0/36` vượt `hiệu chỉnh đa giả thuyết`)

Trong `39` sao của hệ thống *Thần Sát*, có `3` sao phụ thuộc giới tính (*Cấu, Giảo, Nguyên Thần*) không áp dụng được cho bộ sách cổ thiếu nhãn giới. Kiểm định đồng loạt **toàn bộ `36` sao còn lại** cho kết quả dứt khoát:

- **`1` sao (`Tam Kỳ Quý Nhân`)** không xuất hiện ở lá nào (`0/219`).
- Trong `35` sao có mặt: chỉ **`2/35`** sao có `p < 0,05` thô (gần sát kỳ vọng nhiễu ngẫu nhiên **`1,75` sao** ở mức `5%`!).
- **`0/36` sao đạt ý nghĩa sau `hiệu chỉnh đa giả thuyết` (`α = 0,001389`).** Tín hiệu sát biên ngược dấu của *Kiếp Sát* ở Chuyên khảo 28 (`m = 8`: `p hiệu chỉnh = 0,0488`) **biến mất hoàn toàn** khi kiểm đủ bảng (`m = 36`: **`p hiệu chỉnh = 0,2016`**).

| Hạng | Sao *Thần Sát* (nhãn cổ thư) | Lá có sao / `219` | Chênh lệch vận tốt | `MC p` | `p hiệu chỉnh (m = 36)` |
|---:|---|---:|---:|---:|---:|
| `1` | *Kiếp Sát* (dữ) | `59` | `+14,53` điểm `%` | `0,005600` | **`0,2016`** |
| `2` | *Kim Thần* (trung tính) | `16` | `+21,15` điểm `%` | `0,021199` | `0,7632` |
| `3` | *Học Đường* (lành) | `100` | `−8,53` điểm `%` | `0,070396` | `1,0000` |
| `4` | *Đức Quý Nhân* (lành) | `142` | `−7,94` điểm `%` | `0,106445` | `1,0000` |
| `5` | *Quốc Ấn* (lành) | `98` | `−7,47` điểm `%` | `0,115794` | `1,0000` |
| `6` | *Địa Võng* (dữ) | `16` | `+12,54` điểm `%` | `0,168842` | `1,0000` |
| `7` | *Dịch Mã* (trung tính) | `71` | `−6,26` điểm `%` | `0,206690` | `1,0000` |
| `8` | *Lộc Thần* (lành) | `86` | `−5,70` điểm `%` | `0,233838` | `1,0000` |
| `9` | *Thiên Đức Quý Nhân* (lành) | `42` | `−6,62` điểm `%` | `0,268437` | `1,0000` |
| `10` | *Củng Lộc* (lành) | `1` | `−51,95` điểm `%` | `0,312984` | `1,0000` |

**Kết luận `TN67`:** **Bác bỏ dứt điểm** khả năng phân biệt vận tốt / xấu của cả bảng `36/36` sao *Thần Sát* phi giới tính trong *Trích Thiên Tủy Xiển Vi* (`0/36` đạt `hiệu chỉnh đa giả thuyết`, `2` vượt `0,05` thô vs `1,75` kỳ vọng ngẫu nhiên).

---

## 2. Kết quả `TN68` — *Nạp Âm* trên `518.400` bộ & `386` lời bình

### 2.1. Tỷ lệ nền chính xác trên `518.400` bộ (và tính trực giao `100%` với *Lục Xung*)

- Trong `60` Hoa Giáp, cả `5` hành *Nạp Âm* (*Kim, Mộc, Thủy, Hỏa, Thổ*) đều có đúng **`12` trụ (`20,00%`)**.
- Quan hệ *Nạp Âm* giữa trụ *Năm* và trụ *Ngày* trên `518.400` bộ: ***tỷ hòa* `103.680` (`20,00%`)**, ***tương sinh* `207.360` (`40,00%`)**, ***tương khắc* `207.360` (`40,00%`)**.
- **Trực giao hoàn hảo với *Lục Xung*:** trên toàn bộ `60 × 60 = 3.600` cặp Hoa Giáp, xác suất *Nạp Âm tương khắc* bằng đúng **`120/300 = 40,00%`** khi có *Lục Xung* và **`1.320/3.300 = 40,00%`** khi không xung!

### 2.2. Kiểm định *Nạp Âm tương khắc* trên `386` lời bình (`MC = 20.000`)

| Cặp so sánh *Nạp Âm tương khắc* | Có khắc → vận tốt | Không khắc → vận tốt | Chênh lệch | `MC p` | `p hiệu chỉnh` |
|---|---:|---:|---:|---:|---:|
| Bản mệnh *Năm – Ngày* (`386` dòng, `m = 3`) | `70/136` (`51,47%`) | `130/250` (`52,00%`) | `−0,53` điểm `%` | `0,9180` | `1,0000` |
| Đủ trụ *Năm – Đại Vận* (`269` dòng, `m = 3`) | `48/103` (`46,60%`) | `101/166` (`60,84%`) | `−14,24` điểm `%` | `0,0228` | `0,0685` |
| Đủ trụ *Ngày – Đại Vận* (`269` dòng, `m = 3`) | `51/98` (`52,04%`) | `98/171` (`57,31%`) | `−5,27` điểm `%` | `0,4443` | `1,0000` |
| **Đơn chi *Năm – Đại Vận* (`199` dòng, `m = 2`)** | **`27/72` (`37,50%`)** | **`70/127` (`55,12%`)** | **`−17,62` điểm `%`** | **`0,0177`** | **`0,0354`** |
| Đơn chi *Ngày – Đại Vận* (`199` dòng, `m = 2`) | `34/74` (`45,95%`) | `63/125` (`50,40%`) | `−4,45` điểm `%` | `0,5585` | `1,0000` |

### 2.3. Kiểm tra độ nhạy hậu nghiệm: có phải bóng của *Lục Xung* hay *Thiên can* Năm?

- **Trên `144` dòng đơn chi *KHÔNG* có bất kỳ *Lục Xung* nào:** *Nạp Âm Năm – Đại Vận tương khắc* vẫn đạt **`21/55` (`38,18%`)** vs không khắc **`56/89` (`62,92%`)** — chênh **`−24,74` điểm `%`**, **`Fisher p = 0,005735`**! *(Khi đã có Lục Xung, `55` dòng: `6/17 = 35,29%` vs `14/38 = 36,84%`, `p = 1,0000`.)*
- **Đối chứng các trụ và *Thiên can*:**
  - *Nạp Âm Tháng – Đại Vận* (`199` dòng): `38/98` (`38,78%`) vs `59/101` (`58,42%`), `−19,64` điểm `%`, `p = 0,007013` *(khi không xung: `−12,00` điểm `%`, `p = 0,180700`)*.
  - *Nạp Âm Giờ – Đại Vận* (`199` dòng): `38/81` (`46,91%`) vs `59/118` (`50,00%`), `p = 0,772934`.
  - *Thiên can Năm – Đại Vận tương khắc* (`144` dòng không xung): `31/68` (`45,59%`) vs `46/76` (`60,53%`), `−14,94` điểm `%`, `p = 0,094281`.

*(Cảnh báo khoa học: tín hiệu `Nạp Âm Năm – Đại Vận` trên `199` dòng đơn chi là phát hiện bất ngờ và **độc lập toán học** với `Lục Xung`; tuy vậy, `m = 2` chỉ là hiệu chỉnh cục bộ — nếu gộp cả `5` phép thử `Nạp Âm` thì **`p hiệu chỉnh (m = 5) = 0,0885`**, đồng thời hoán vị đang thực hiện ở **cấp dòng** thay vì cấp lá nên chưa triệt tiêu hết tương quan nội lá; kết hợp việc văn bản cổ điển «Trích Thiên Tủy» không phải dữ liệu đời sống hiện đại, kết luận trung thực là **xếp vào giả thuyết mở** chờ kiểm chứng mù trên mẫu lớn hơn.)*

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| **Trọn bảng `36/36` sao *Thần Sát* phi giới tính** cho **`0/36`** đạt `hiệu chỉnh đa giả thuyết` (`2/35` vượt `0,05` thô vs `1,75` kỳ vọng ngẫu nhiên); *Kiếp Sát* từ Chuyên khảo 28 về **`p hiệu chỉnh = 0,2016`** | Khi xuất bản tổng tập `v11.0`, chốt rõ bảng `36/36` *Thần Sát* là **đặc trưng văn hóa – từ điển**, không phải công cụ chấm vận | Dựa vào một vài sao lẻ (kể cả *Kiếp Sát*, *Kim Thần*, *Thiên Ất*) để phán tốt / xấu trên lá số |
| *Nạp Âm* trên `518.400` bộ chia đều `20%` tỷ hòa / `40%` sinh / `40%` khắc và **trực giao tuyệt đối `100%` với *Lục Xung*** (`40,00%` vs `40,00%`); bản mệnh *Năm – Ngày* tương khắc cho hiệu ứng **`−0,53` điểm `%` (`p hiệu chỉnh = 1,00`)** | **Giả thuyết mở mới:** *Nạp Âm Năm – Đại Vận tương khắc* trên `199` dòng đơn chi (`37,50% vs 55,12%`, `m = 2: p hiệu chỉnh = 0,0354`, `m = 5: p hiệu chỉnh = 0,0885`; không xung `38,18% vs 62,92%, p = 0,005735`, hoán vị cấp dòng) cần kiểm chéo cấp lá trên cổ thư độc lập khác và dữ liệu lịch sử ngoài sách | Dọa *"hai mệnh Nạp Âm Năm – Ngày khắc nhau là xấu"* (`51,47% vs 52,00%, p = 0,9180`), dù tới **`40%`** cặp tự nhiên đều tương khắc |
| *Nạp Âm Ngày – Đại Vận* (`p hiệu chỉnh = 1,00`) và *Giờ – Đại Vận* (`p = 0,7729`) đều vô hiệu | — | Nhầm lẫn *Nạp Âm tương khắc* với *Lục Xung địa chi* (hai biến này độc lập tuyệt đối trên `3.600` cặp Hoa Giáp) |


# Chương 31 — Kiểm Định Cụm Lá Nạp Âm Năm–Đại Vận vs Lục Xung

> **Chặng 142 (`TN69–TN70`)** · Kiểm tra lại **giả thuyết mở duy nhất** từ Chuyên khảo 30 (*Nạp Âm Năm – Đại Vận tương khắc*, trước đó chỉ hoán vị cấp dòng `m = 2: p hiệu chỉnh = 0,0354`, `m = 5: p hiệu chỉnh = 0,0885`) bằng trọn bộ phép thử **bền vững theo cụm lá**: hoán vị **cấp lá** (`MC = 20.000`, `hiệu chỉnh đa giả thuyết m = 3`), `bootstrap` cụm lá (`B = 10.000`), kiểm định phân tầng `CMH`, kiểm định dấu **nội lá**, phân tách `5` hướng sinh–khắc, loại từ mất mát, và `5-fold GroupKFold` (nhóm theo lá) trên *Trích Thiên Tủy Xiển Vi* · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN69` — Tín hiệu *Nạp Âm Năm – Đại Vận* qua góc nhìn cụm lá (thấy rõ hai nửa mâu thuẫn!)

### 1.1. Hoán vị cấp lá (`MC = 20.000`, `hiệu chỉnh đa giả thuyết m = 3`) & `bootstrap` cụm lá (`B = 10.000`)

| Tập dữ liệu (đủ trụ Can–Chi) | Số lá / dòng | Có khắc → vận tốt | Không khắc → vận tốt | Chênh lệch | `MC` cấp lá `p` (`p hiệu chỉnh`) | `Bootstrap 95% CI` (`p`) |
|---|---:|---:|---:|---:|---:|---:|
| Tất cả đủ trụ (`269`) | `173 / 269` | `48/103` (`46,60%`) | `101/166` (`60,84%`) | `−14,24` điểm `%` | `0,030298` (`0,090895`) | `[−27,00; −1,10]` (`0,0326`) |
| Đơn chi đủ trụ (`199`) | `145 / 199` | `27/72` (`37,50%`) | `70/127` (`55,12%`) | `−17,62` điểm `%` | `0,028049` (`0,084146`) | `[−32,46; −2,31]` (`0,0248`) |
| Không xung hậu nghiệm (`144`) | `118 / 144` | `21/55` (`38,18%`) | `56/89` (`62,92%`) | `−24,74` điểm `%` | `0,006400` (`0,019199`) | `[−41,10; −7,65]` (`0,0044`) |
| *Đối chứng: Lục Xung (`199`)* | `145 / 199` | — | — | `−17,11` điểm `%` | — | `[−31,62; −1,66]` (`0,0272`) |

- **Trên cả hai tập tiền định (`269` và `199`):** hoán vị cấp lá (`p hiệu chỉnh = 0,090895` và `0,084146`) **chưa vượt ngưỡng `hiệu chỉnh đa giả thuyết 0,05`**, dù `bootstrap` cụm lá có khoảng tin cậy `95%` đều nằm dưới `0` (`p = 0,0326` và `0,0248`). Riêng tập `144` dòng không có *Lục Xung* đạt `p hiệu chỉnh = 0,019199`, nhưng cần nhấn mạnh đây là **tập con hậu nghiệm** phát hiện ở Chuyên khảo 30 nên không dùng một mình để kết luận dứt điểm.
- **Kiểm định phân tầng `CMH` theo *Lục Xung* (`199` dòng):** **`χ² = 6,5411`**, **`OR = 0,4638`**, **`p = 0,010541`**.

### 1.2. Đối xứng `5` hướng sinh–khắc & kiểm tra loại từ mất mát (`199` dòng đơn chi)

- **Phân tách `5` hướng *Nạp Âm Năm – Đại Vận*:**
  - *Năm sinh Vận:* `27/43` (`62,79%`)
  - *Vận sinh Năm:* `21/40` (`52,50%`)
  - *Tỷ hòa:* `22/44` (`50,00%`)
  - *Vận khắc Năm:* `14/36` (`38,89%`)
  - *Năm khắc Vận:* `13/36` (`36,11%`)
  - Hai chiều tương khắc đối xứng gần sát nhau (`36,11%` và `38,89%`), đều thấp hơn cả ba nhóm không khắc (`50,00%–62,79%`).
- **Loại các dòng chứa từ mất mát (`亡/死/卒/不禄`):**
  - Toàn bộ `199` dòng còn `145`: `27/50` (`54,00%`) vs `69/95` (`72,63%`), chênh **`−18,63` điểm `%`**, `Fisher p thô = 0,027907` *(chưa hiệu chỉnh đa kiểm định)*.
  - Riêng nhánh không *Lục Xung* (`110` dòng): `21/39` (`53,85%`) vs `55/71` (`77,46%`), chênh **`−23,62` điểm `%`**, `Fisher p thô = 0,016925` *(chưa hiệu chỉnh đa kiểm định)*.

### 1.3. Điểm gãy quan trọng: kiểm định dấu **NỘI LÁ** sụp về `50/50`!

| Phép thử dấu nội lá (cùng một lá có cả dòng có dấu hiệu và không có) | Số lá hỗn hợp | Thắng khi không có | Thắng khi có | Hòa | Chênh trung bình nội lá | `Sign p` |
|---|---:|---:|---:|---:|---:|---:|
| *Nạp Âm Năm – Đại Vận* (`269` dòng) | **`42`** | **`17`** | **`17`** | `8` | **`0,00` điểm `%`** | **`1,0000`** |
| *Nạp Âm Năm – Đại Vận* (`199` dòng) | `18` | `5` | `6` | `7` | `−0,93` điểm `%` | `1,0000` |
| *Nạp Âm Năm – Đại Vận* (`144` không xung) | `8` | `2` | `3` | `3` | `−2,08` điểm `%` | `1,0000` |
| *Đối chứng: Lục Xung* (`199` dòng) | `25` | `8` | `3` | `14` | **`−20,00` điểm `%`** | `0,226562` |

**Đối chiếu trung thực:** khác hẳn *Lục Xung* (từ Chuyên khảo 25: trên `61` lá hỗn hợp thắng **`31` vs `9`, `p = 0,000680`**; ngay trong `199` dòng này cũng giữ hướng **`−20,00` điểm `%`**), *Nạp Âm Năm – Đại Vận* **sụp hoàn toàn về `17` vs `17` (`0,00` điểm `%`, `p = 1,0000`)** khi so sánh **trong cùng một lá**. Điều này cảnh báo khả năng chênh lệch giữa hai nhóm chủ yếu đến từ **khác biệt giữa các lá** (nhiễu chọn mẫu trong cổ thư) hoặc tín hiệu quá yếu trên các lá hỗn hợp.

---

## 2. Kết quả `TN70` — Ma trận `2×2` và `5-fold GroupKFold` (nhóm theo lá, chống rò dữ liệu)

### 2.1. Bảng tương tác `2×2` (`199` dòng đơn chi) — không cộng dồn tuyến tính!

| Tổ hợp *Lục Xung* × *Nạp Âm Năm – Đại Vận* | Vận tốt / Tổng | Tỷ lệ vận tốt |
|---|---:|---:|
| Không xung, không khắc (`0, 0`) | **`56/89`** | **`62,92%`** |
| Không xung, có *Nạp Âm* khắc (`0, 1`) | `21/55` | `38,18%` |
| Có *Lục Xung*, không khắc (`1, 0`) | `14/38` | `36,84%` |
| Có cả hai (`1, 1`) | `6/17` | `35,29%` |

Thay vì trừ điểm gấp đôi, hai cờ hoạt động giống **cổng HOẶC**: hễ không dính cờ nào tỷ lệ thuận là `62,92%`, còn dính một hoặc cả hai đều rơi xuống mặt bằng **`35,29%–38,18%`**.

### 2.2. Đối sánh ngoài mẫu `5-fold GroupKFold` (tách cụm theo lá)

| Tập / Mô hình hồi quy logistic `L2` | `độ phân biệt ROC` | `Log-Loss` | Độ chính xác |
|---|---:|---:|---:|
| `199` dòng · Chỉ *Lục Xung* | `0,5102` | `0,6897` | `51,26%` |
| `199` dòng · Chỉ *Nạp Âm Năm – Đại Vận* | `0,5172` | `0,6912` | `51,26%` |
| `199` dòng · **Kết hợp cả hai** | **`0,5722`** | **`0,6816`** | **`62,81%`** |
| `269` dòng · Chỉ *Lục Xung* | `0,4775` | `0,6936` | `53,90%` |
| `269` dòng · Chỉ *Nạp Âm Năm – Đại Vận* | `0,5265` | `0,6869` | `55,02%` |
| `269` dòng · Kết hợp cả hai | `0,5548` | `0,6892` | `54,65%` |

*(Ghi chú: ở mô hình `2` biến trên `199` dòng, hồi quy logistic `L2` vẫn có dạng cộng tính — dự báo ở ô `(1,1)` thấp hơn thực tế `35,29%`; mức tăng độ chính xác từ `51,26%` lên `62,81%` xảy ra vì ngưỡng cắt `0,5` rơi giữa ô sạch `(0,0)` (`62,92%`) và ba ô có cờ (`35,29%–38,18%`), nhưng biên độ `độ phân biệt ROC = 0,5722` vẫn khiêm tốn và chưa tái lập được ở phép thử nội lá.)*

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Kiểm định **dấu nội lá** của *Nạp Âm Năm – Đại Vận* cho kết quả **cân bằng tuyệt đối `17` vs `17` (`0,00` điểm `%`, `p = 1,0000`)** trên `42` lá hỗn hợp (`269` dòng), và `5` vs `6` trên `18` lá (`199` dòng); khác hẳn *Lục Xung* giữ hướng âm rõ trên lá hỗn hợp | **Vẫn giữ ở trạng thái giả thuyết mở (chưa đủ nâng lên quy luật thật):** tín hiệu **giữa các lá** của *Nạp Âm Năm – Đại Vận* (`CMH p = 0,010541`, `bootstrap` cụm lá loại trừ `0`, hai chiều khắc đối xứng `36,11%–38,89%`, kết hợp *Lục Xung* nâng `5-fold GroupKFold` lên `độ phân biệt ROC = 0,5722 / 62,81%`) cần kiểm trên **cổ thư độc lập thứ hai** ngoài *Trích Thiên Tủy* | Nâng *Nạp Âm Năm – Đại Vận tương khắc* thành luật phán vận chắc chắn trên sản phẩm chỉ từ `p` cấp dòng của Chuyên khảo 30 (khi hoán vị cấp lá toàn tập `269`/`199` vẫn `p hiệu chỉnh = 0,091 / 0,084` và phép thử nội lá bằng `0,00` điểm `%`) |
| Trên `199` dòng đơn chi, *Lục Xung* và *Nạp Âm* **không cộng dồn tuyến tính**: nhóm `(1,1)` đạt `35,29%`, gần sát `(1,0) 36,84%` và `(0,1) 38,18%` | Bổ sung kết quả *Chuyên khảo 31* vào ấn bản tổng tập `v12.0` cùng đợt nghiên cứu kế tiếp | Coi *"vừa xung chi vừa khắc Nạp Âm"* luôn nặng gấp đôi so với dính đơn lẻ từng yếu tố trong mẫu sách cổ này |


# Chương 32 — Thiên Lệch Độ Dài Ghi Chép & Thứ Tự Lời Bình

> **Chặng 143 (`TN71–TN72`)** · Kiểm toán cấu trúc viết sách trong bộ `386` lời bình *Trích Thiên Tủy Xiển Vi* (`219` lá): số trụ Đại Vận ghi đầy đủ (`cỡ mẫu đầy đủ = 0, 1, 2, 3`), số mốc (`số mốc`), tỷ lệ từ mất mát (`亡/死/卒/不禄`), phân tầng `CMH`, tính đồng nhất `5` hành *Nạp Âm*, kiểm tra bỏ-từng-hành và thiên lệch thứ tự câu đầu tiên trong mỗi lá (`MC = 20.000` hoán vị, `hạt giống ngẫu nhiên 20261231`) · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN71` — Thiên lệch độ dài chuỗi Đại Vận (hiệu ứng *cắt cụt khi kể chuyện*)

### 1.1. Càng ghi nhiều trụ đầy đủ trong một câu, càng ít từ mất mát và càng nhiều vận tốt!

| Số trụ Đại Vận đủ Can–Chi trong câu (`cỡ mẫu đầy đủ`) | Số dòng | Vận tốt | Tỷ lệ vận tốt | Có từ mất mát | Tỷ lệ mất mát |
|---|---:|---:|---:|---:|---:|
| `0` trụ (chỉ ghi `chi` hoặc `can` lẻ) | `117` | `51` | **`43,59%`** | `39` | **`33,33%`** |
| `1` trụ đầy đủ | `199` | `97` | `48,74%` | `54` | `27,14%` |
| **`2` trụ đầy đủ** | **`67`** | **`49`** | **`73,13%`** | **`2`** | **`2,99%`** |
| **`3` trụ đầy đủ** | **`3`** | **`3`** | **`100,00%`** | **`0`** | **`0,00%`** |

- **Xu hướng `Spearman` (`MC = 20.000`):**
  - `cỡ mẫu đầy đủ` vs vận tốt: **`r = +0,1871`**, `MC p = 0,000400` *(mốc `số mốc`: `r = +0,2140`, `MC p = 0,000050`)*.
  - `cỡ mẫu đầy đủ` vs từ mất mát: **`r = −0,2171`**, `MC p = 0,000050`.
  - So sánh gộp **`cỡ mẫu đầy đủ >= 2`** (`52/70 = 74,29%`) vs **`cỡ mẫu đầy đủ <= 1`** (`148/316 = 46,84%`): chênh **`+27,45` điểm `%`**, **`Fisher p = 0,000034`**.
- **Theo loại mốc ghi chép:** chỉ *Thiên can* lẻ (`14/33 = 42,42%`, mất mát `30,30%`); chỉ *Địa chi* lẻ (`37/84 = 44,05%`, mất mát `34,52%`); có ít nhất `1` trụ đầy đủ (`149/269 = 55,39%`, mất mát `20,82%`).
- **Cơ chế ngôn ngữ học:** khi tác giả kể một giai đoạn hưng thịnh kéo dài (*"vận X rồi vận Y liên tiếp phát đạt"*), câu văn thường liệt kê `2–3` trụ liên tiếp; ngược lại, khi đương số gặp nạn hoặc qua đời, chuỗi lời bình bị **cắt cụt** ở `0` hoặc `1` trụ.

### 1.2. *Lục Xung* và *Nạp Âm* sống sót thế nào sau khi phân tầng theo `cỡ mẫu đầy đủ` & `số mốc`?

| Tầng dữ liệu (`cỡ mẫu đầy đủ`) | *Lục Xung*: Có vs Không (`Fisher p` thô) | *Nạp Âm Năm – Đại Vận*: Có vs Không (`Fisher p` thô) |
|---|---|---|
| `cỡ mẫu đầy đủ = 0` (`84` dòng chỉ có *Địa chi*) | **`4/33` (`12,12%`) vs `33/51` (`64,71%`)**, **`−52,58` điểm `%`**, `p = 0,000002` | — |
| `cỡ mẫu đầy đủ = 1` (`199` dòng đơn trụ) | `20/55` (`36,36%`) vs `77/144` (`53,47%`), `−17,11` điểm `%`, `p = 0,039090` | `27/72` (`37,50%`) vs `70/127` (`55,12%`), `−17,62` điểm `%`, `p = 0,018743` |
| **`cỡ mẫu đầy đủ >= 2` (`70` dòng đa trụ)** | **`26/35` (`74,29%`) vs `26/35` (`74,29%`)**, **`0,00` điểm `%`**, **`p = 1,000000`** | `21/31` (`67,74%`) vs `31/39` (`79,49%`), `−11,75` điểm `%`, `p = 0,285476` |

- **Kiểm định phân tầng `CMH` toàn cục vẫn giữ ý nghĩa:**
  - *Lục Xung* (`353` dòng): phân tầng `cỡ mẫu đầy đủ` cho **`χ² = 16,3657`, `OR = 0,3866`, `p = 0,000052`**; phân tầng `số mốc` cho `χ² = 17,9496`, `OR = 0,3592`, `p = 0,000023`.
  - *Nạp Âm Năm – Đại Vận* (`269` dòng): phân tầng `cỡ mẫu đầy đủ` cho **`χ² = 6,8858`, `OR = 0,5002`, `p = 0,008688`**; phân tầng `số mốc` cho `χ² = 7,0051`, `OR = 0,4963`, `p = 0,008128`.
- **Phát hiện phụ sắc nét:** hiệu ứng cực mạnh của *Lục Xung* tập trung **mạnh nhất ở nhóm câu chỉ ghi `Địa chi` lẻ (`−52,58` điểm `%`)** và **biến mất hoàn toàn (`0,00` điểm `%`) ở nhóm `cỡ mẫu đầy đủ >= 2`** (nơi cả hai nhánh đều đạt trần `74,29%` do thiên lệch kể chuyện nhiều vận hưng thịnh!). Tương tự, trên `70` dòng đa trụ, nếu chỉ xét **trụ đầy đủ đầu tiên** thì cả *Nạp Âm* (`18/25 = 72,00%` vs `34/45 = 75,56%`, `p = 0,780420`) lẫn *Lục Xung* (`13/18 = 72,22%` vs `39/52 = 75,00%`, `p = 1,000000`) đều phẳng lặng.

---

## 2. Kết quả `TN72` — Thiên lệch thứ tự lời bình trong lá & độ bền bỏ-từng-hành *Nạp Âm*

### 2.1. Câu đầu tiên của mỗi lá luôn *"tốt"* hơn câu sau tới **`+18,50` điểm `%`**!

- **Câu đầu tiên mỗi lá (`219` dòng):** **`131/219` (`59,82%`)** vận tốt.
- **Các câu tiếp theo trong cùng lá (`167` dòng):** **`69/167` (`41,32%`)** vận tốt (**`−18,50` điểm `%`**, **`Fisher p = 0,000330`**).
- **Nếu chỉ giữ ĐÚNG `1` câu đầu tiên mỗi lá (`0` tương quan cụm lá!):**
  - *Lục Xung* (`202` dòng có *Địa chi*): `28/58` (**`48,28%`**) vs `96/144` (**`66,67%`**), chênh **`−18,39` điểm `%`**, **`Fisher p = 0,017202`** *(thô chưa hiệu chỉnh, giữ nguyên dấu âm rõ)*.
  - *Nạp Âm Năm – Đại Vận* (`109` dòng đơn trụ đầu tiên): `18/36` (**`50,00%`**) vs `45/73` (**`61,64%`**), chênh `−11,64` điểm `%`, **`Fisher p = 0,303825`** *(không đạt ý nghĩa thống kê)*.

### 2.2. Tính đồng nhất `5` hành *Nạp Âm* & kiểm tra bỏ-từng-hành (`199` dòng đơn trụ)

- **Kiểm định đồng nhất `χ²` trên `386` dòng:**
  - *Nạp Âm trụ Năm:* *Mộc* `46,36%`, *Hỏa* `46,94%`, *Thổ* `52,38%`, *Kim* `53,85%`, *Thủy* `60,27%` (`χ² = 4,0265`, `p = 0,402428` — không lệch hệ thống).
  - *Nạp Âm trụ Ngày:* *Thổ* `39,22%`, *Hỏa* `51,85%`, *Thủy* `52,78%`, *Mộc* `55,17%`, *Kim* `55,93%` (`χ² = 4,0761`, `p = 0,395801` — không lệch hệ thống).
- **Bỏ lần lượt từng hành *Nạp Âm* trụ Năm (`199` dòng):**

| Hành bị loại | Có khắc → vận tốt | Không khắc → vận tốt | Chênh lệch | `Fisher p` thô |
|---|---:|---:|---:|---:|
| Bỏ *Mộc* | `19/49` (`38,78%`) | `49/89` (`55,06%`) | `−16,28` điểm `%` | `0,077053` |
| Bỏ *Hỏa* | `23/61` (`37,70%`) | `64/114` (`56,14%`) | `−18,44` điểm `%` | `0,026189` |
| Bỏ *Thổ* | `25/58` (`43,10%`) | `62/109` (`56,88%`) | `−13,78` điểm `%` | `0,104877` |
| Bỏ *Kim* | `23/59` (`38,98%`) | `47/89` (`52,81%`) | `−13,83` điểm `%` | `0,130117` |
| Bỏ *Thủy* | `18/61` (`29,51%`) | `58/107` (`54,21%`) | **`−24,70` điểm `%`** | `0,002234` |

Cả `5/5` lần bỏ đều giữ hướng âm (`−13,78` đến `−24,70` điểm `%`), tức chênh lệch giữa các lá **không** do một hành cá biệt nào tạo ra; đáng chú ý khi bỏ *Thủy* thì chênh lệch còn mạnh hơn (`−24,70` điểm `%`).

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Bộ `386` lời bình *Trích Thiên Tủy* có **hai thiên lệch cấu trúc rất lớn**: **(1)** *cắt cụt độ dài* (`cỡ mẫu đầy đủ >= 2`: `74,29%` tốt, `2/70 = 2,86%` mất mát vs `cỡ mẫu đầy đủ <= 1`: `46,84%` tốt, `p = 0,000034`; `Spearman` mất mát **`r = −0,2171, MC p = 0,000050`** ở cấp dòng); **(2)** *thứ tự kể chuyện* (câu đầu `59,82%` vs câu sau `41,32%`, `p = 0,000330`) | Mọi phân tích thống kê tiếp theo trên bộ cổ thư này **bắt buộc phân tầng theo `cỡ mẫu đầy đủ` và kiểm chứng riêng trên `219` câu đầu tiên mỗi lá** để loại bỏ tương quan cụm và cắt cụt (lưu ý `MC Spearman`, `CMH`, `χ²` ở mục này tính ở cấp dòng nên luôn đối chiếu kèm phép kiểm `219` câu đầu) | Gộp chung `cỡ mẫu đầy đủ = 0, 1, 2, 3` rồi kết luận nguyên nhân thuần mệnh lý (thực tế chỉ riêng việc câu ghi `2` trụ đã đẩy xác suất *"vận tốt"* lên `73,13%`–`74,29%` và xóa sạch hiệu ứng *Lục Xung* về `0,00` điểm `%`!) |
| Sau khi phân tầng `CMH` theo `cỡ mẫu đầy đủ`, *Lục Xung* vẫn giữ hiệu ứng mạnh (**`p = 0,000052`**, và vẫn âm `−18,39` điểm `%` trên `202` câu đầu tiên mỗi lá, `p thô = 0,017202`) | Tiếp tục giữ *Nạp Âm Năm – Đại Vận* ở trạng thái **giả thuyết mở**: dù `CMH cỡ mẫu đầy đủ p = 0,008688` và cả `5/5` phép bỏ hành đều âm, nó đã trượt trên **câu đầu tiên mỗi lá** (`109` dòng, `p = 0,303825`), trượt trên **dấu nội lá** (`17 vs 17`, Chuyên khảo 31), và phẳng trên `70` dòng đa trụ (`p = 0,780420`) | Dùng riêng các dòng *đa trụ* hoặc *câu không ghi đủ Can* để khái quát hóa ra ngoài *Trích Thiên Tủy* (đặc biệt `cỡ mẫu đầy đủ = 0` chiếm tới `33,33%` từ mất mát và đẩy *Lục Xung* xuống `12,12%`!) |
| Phân bố vận tốt theo `5` hành *Nạp Âm* trụ Năm (`p = 0,4024`) và trụ Ngày (`p = 0,3958`) **không** lệch hệ thống | Cập nhật ấn bản `v12.0` cùng Chuyên khảo 31 (đồng thời áp dụng luôn các ghi chú nhỏ P3 của Chuyên khảo 31) | Đổ lỗi cho một hành *Nạp Âm* cá biệt (như *Thủy* hay *Mộc*) gây ra khác biệt giữa các lá trong bộ sách cổ |


# Chương 33 — Đấu Trường 4 Quy Tắc Sạch Cụm & Thứ Tự Tiểu Sử

> **Chặng 144 (`TN73–TN74`)** · Đưa trọn **`4` quy tắc cổ điển** (*Phù ức* tuyến tính · *Cực vượng / Tòng `>= 80%`* · *Điều hầu* bảng đối chiếu hiện đại · *Lục Xung* thuần túy) lên đấu trường sạch cụm lá (`219 / 202` câu đầu tiên mỗi lá, **0 tương quan nội lá**) và từng tầng độ dài ghi chép (`cỡ mẫu đầy đủ = 0, 1, 2+`), đồng thời xác thực thứ tự thời gian tiểu sử của *Trích Thiên Tủy Xiển Vi* · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN73` — Đấu trường `4` quy tắc trên `7` lát cắt sạch cụm & phân tầng `cỡ mẫu đầy đủ`

### 1.1. Tỷ lệ dự đoán đúng trên từng lát cắt

| Lát cắt dữ liệu | Số dòng | *Phù ức* tuyến tính | *Tòng `>= 80%`* | *Điều hầu* (can đầu) | *Điều hầu* (mọi can) | *Không Lục Xung* |
|---|---:|---:|---:|---:|---:|---:|
| Toàn bộ (`386`) | `386` | `52,07%` | `56,22%` | `44,56%` | `42,49%` | — |
| Có *Địa chi* (`353`) | `353` | `52,69%` | `54,96%` | `44,19%` | `43,91%` | **`59,21%`** |
| **Câu đầu mỗi lá (`219`, sạch cụm)** | `219` | `55,25%` | `57,08%` | `41,55%` | `41,10%` | — |
| **Câu đầu có *Địa chi* (`202`, sạch cụm)** | `202` | `54,95%` | `55,94%` | `40,59%` | `41,09%` | **`62,38%`** |
| Chỉ *Địa chi* lẻ (`cỡ mẫu đầy đủ = 0`) | `84` | `53,57%` | `58,33%` | `44,05%` | `44,05%` | **`73,81%`** |
| Đơn trụ đủ (`cỡ mẫu đầy đủ = 1`) | `199` | `48,24%` | `51,76%` | `46,23%` | `45,23%` | **`56,28%`** |
| Đa trụ (`cỡ mẫu đầy đủ >= 2`) | `70` | **`64,29%`** | `60,00%` | `38,57%` | `40,00%` | `50,00%` |

### 1.2. Đối đầu trực diện `McNemar` & kiểm chứng riêng ngưỡng *Tòng `>= 80%`*

- ***Không Lục Xung* vs *Phù ức*:**
  - `353 dòng theo chi`: `102` vs `79` (`p = 0,101733`).
  - `202 dòng đầu` (sạch cụm): `61` vs `46` (`p = 0,175640`; *riêng phép thử thuận–nghịch nội tại của Lục Xung trên `202 dòng đầu` đạt `66,67%` vs `48,28%`, `−18,39` điểm `%`, `Fisher p = 0,017202`*).
  - **`cỡ mẫu đầy đủ = 0` (`84` dòng chỉ có *Địa chi*):** **`30` vs `13` (`p thô = 0,013718`, chưa hiệu chỉnh đa kiểm định qua `7` lát cắt; lưu ý tầng này chứa `34,52%` từ mất mát từ Chuyên khảo 32)** — *Lục Xung* thắng vượt trội!
  - `cỡ mẫu đầy đủ = 1` (`199` dòng): `55` vs `39` (`p = 0,121371`).
  - `cỡ mẫu đầy đủ >= 2` (`70` dòng đa trụ): `17` vs `27` (`p = 0,174171`, *Phù ức* nhỉnh hơn nhưng không đạt ý nghĩa thống kê).
- ***Tòng `>= 80%`* vs *Phù ức*:**
  - `đủ 386 dòng`: `46` vs `30` (`p = 0,084646`); `219 dòng đầu`: `20` vs `16` (`p = 0,617719`); `202 dòng đầu`: `18` vs `16` (`p = 0,864166`).
  - Riêng tập con **`>= 80%`** (`76` dòng / `36` câu đầu mỗi lá): đổi chiều từ `39,47%` lên `60,53%` (`+19,00` điểm `%`, `Fisher p = 0,152714`), câu đầu mỗi lá `55,56%` (`+16,67` điểm `%`, `p = 0,481498`) — **cùng chiều nhưng chưa đủ lực thống kê để khẳng định mốc `80%` là quy luật chắc chắn**.
- ***Điều hầu* (`bảng Điều hầu` — tra thô theo hành trội của vận):**
  - Đứng **cuối bảng ở cả `7/7` lát cắt** (`38,57%–46,23%`)!
  - `đủ 386 dòng` (mọi can): **`42,49%`** (`44,15%` vs `59,09%`, **`−14,94` điểm `%`**, `Fisher p thô = 0,004275`).
  - `219 dòng đầu` (sạch cụm, mọi can): **`41,10%`** (`50,94%` vs `68,14%`, **`−17,20` điểm `%`**, `Fisher p thô = 0,012881`).
  - `202 dòng đầu` (sạch cụm, can đầu): **`40,59%`** (`52,63%` vs `66,67%`, `−14,04` điểm `%`, `p thô = 0,053408`).
  - *Giải thích thận trọng:* phép tra thô chỉ kiểm hành trội của vận (phá hòa cố định theo thứ tự *Mộc, Hỏa, Thổ, Kim, Thủy*) có trùng can điều hầu trong bảng đối chiếu hiện đại hay không (`1–5` can tùy ô); kết quả ngược dấu **chỉ chứng minh cách tra đơn giản này không khớp lối bình của Nhậm Thiết Tiều** (chính học giả hiện đại cũng ghi rõ bảng này do bạn đọc tặng, chưa rõ xuất xứ), **tuyệt đối không** hiểu là *"cứ đi ngược Điều hầu là tốt"*.

---

## 2. Kết quả `TN74` — Xác thực thứ tự thời gian tiểu sử trong bộ `386` lời bình

| Thứ tự câu trong mỗi lá (`chỉ số mục`) | Số dòng | Vận tốt (`%`) | Có từ mất mát (`亡/死/卒/不禄`) | Tỷ lệ `cỡ mẫu đầy đủ >= 2` |
|---|---:|---:|---:|---:|
| Câu thứ nhất (`0`) | `219` | **`59,82%`** | `35/219` (**`15,98%`**) | `42/219` (`19,18%`) |
| Câu thứ hai (`1`) | `113` | `46,90%` | `37/113` (**`32,74%`**) | `23/113` (`20,35%`) |
| Câu thứ ba trở đi (`2+`) | `54` | **`29,63%`** | `23/54` (**`42,59%`**) | `5/54` (`9,26%`) |

- **Từ mất mát tăng vọt theo thứ tự câu:** từ **`15,98%`** ở câu đầu lên **`32,74%`** (`2,05×`) ở câu thứ hai và **`42,59%`** (`2,67×`) từ câu thứ ba trở đi.
- **Gộp `chỉ số mục >= 1` vs `0`:** chênh lệch từ mất mát **`+19,95` điểm `%`**, **`Fisher p = 0,000009`**.
- Ngược lại, tỷ lệ câu đa trụ (`cỡ mẫu đầy đủ >= 2`) giữa câu đầu và câu sau không lệch hệ thống (`p = 0,594905`).
- **Ý nghĩa:** thứ tự dòng trong bộ dữ liệu *Trích Thiên Tủy* **bảo toàn thật sự trật tự tiểu sử theo thời gian** (thường kể giai đoạn phát đạt trước, giai đoạn suy và mất sau). Đây là lý do trực tiếp giải thích vì sao phải tách riêng `219` câu đầu mỗi lá khi kiểm định bác bỏ.

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Thứ tự câu trong bộ `386` lời bình *Trích Thiên Tủy* phản ánh **thứ tự tiểu sử thật**: tỷ lệ từ mất mát tăng từ **`15,98%` → `32,74%` → `42,59%`** (`>= 1` vs `0`: **`+19,95` điểm `%`, `p = 0,000009`**) | Kiểm thử *Điều hầu* bằng đúng câu gốc *Cùng Thông Bảo Giám* kèm điều kiện có/không trong lá (thay vì tra thô theo hành trội của vận) trên nguồn cổ thư khác | Gộp chung câu đầu đời và câu cuối đời thành các mẫu độc lập ngang nhau |
| Quy tắc *Điều hầu* tra thô theo hành trội **đứng cuối ở cả `7/7` lát cắt** (`38,57%–46,23%`; `đủ 386 dòng`: `42,49%`, `p thô = 0,004275`; `219 dòng đầu`: `41,10%`, `p thô = 0,012881`) | — | Dùng bảng *Điều hầu* tra thô làm bộ chấm vận tự động hoặc suy diễn ngược *"cứ trái Điều hầu là gặp vận tốt"* |
| *Không Lục Xung* dẫn đầu ở `353 dòng theo chi` (`59,21%`), `202 dòng đầu` (`62,38%`), `cỡ mẫu đầy đủ = 0` (`73,81%`, `McNemar` thắng *Phù ức* `p = 0,013718`), và `cỡ mẫu đầy đủ = 1` (`56,28%`) | Ngưỡng *Tòng `>= 80%`* vẫn là **giả thuyết mở**: trên `76` dòng (`36` câu đầu) đều giữ hướng dương (`+19,00 / +16,67` điểm `%`) nhưng trượt `Fisher` (`p = 0,152714 / 0,481498`) và `McNemar` (`p = 0,617719` trên `219 dòng đầu`) | Coi mốc `80%` hay *Phù ức* tuyến tính là quy luật dự đoán đã thắng tuyệt đối trong sách cổ |


# Chương 34 — Giải Mã Nghịch Lý Điều Hầu & Va Chạm Nguyệt Lệnh

> **Chặng 146 (`TN75–TN76`)** · Giải thích tận gốc vì sao phép tra *Điều hầu* (`bảng Điều hầu`) chỉ đạt `40,59%–44,56%` ở Chuyên khảo 33 (`−14,94` điểm `%`!). Phân rã `386` / `353` dòng *Trích Thiên Tủy Xiển Vi* theo `4` mùa, `5` hành trội, `3` dải độ vượng (`<40%`, `40–80%`, `>=80%`), va chạm *Lục Xung*, kiểm định phân tầng kép `CMH` (`MC = 20.000` hoán vị, `hạt giống ngẫu nhiên 20261231`), và chứng minh **định lý va chạm *Nguyệt lệnh*** trên toàn bộ `120` ô `bảng Điều hầu` + `40` lá mẫu học giả hiện đại · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN75` — Hai nguyên nhân tạo nên cú sụt **`−14,94` điểm `%`** của *Điều hầu*

### 1.1. Phân rã theo `4` mùa và `5` hành trội (loại trừ nghịch lý *Simpson* đơn giản)

| Nhóm cắt lớp (`386` dòng) | Khớp *Điều hầu* → tốt | Không khớp → tốt | Chênh lệch | `Fisher p` thô |
|---|---:|---:|---:|---:|
| Mùa Xuân | `30/64` (`46,88%`) | `32/57` (`56,14%`) | `−9,27` điểm `%` | `0,363790` |
| **Mùa Hạ** | **`17/48` (`35,42%`)** | **`31/52` (`59,62%`)** | **`−24,20` điểm `%`** | **`0,017622`** |
| Mùa Thu | `16/27` (`59,26%`) | `22/37` (`59,46%`) | `−0,20` điểm `%` | `1,000000` |
| **Mùa Đông** | **`20/49` (`40,82%`)** | **`32/52` (`61,54%`)** | **`−20,72` điểm `%`** | **`0,047154`** |

Cả **`4/4` mùa** và **`5/5` hành trội** (*Mộc* `−1,40`, *Thổ* `−5,71`, *Hỏa* `−15,44`, *Thủy* `−18,10`, *Kim* `−19,23` điểm `%`) đều mang dấu âm hoặc gần `0`; đặc biệt **cú sụt tập trung toàn bộ ở hai mùa khí hậu cực đoan là *Hạ* (`−24,20` điểm `%`) và *Đông* (`−20,72` điểm `%`)**, trong khi *Thu* phẳng tuyệt đối (`−0,20` điểm `%`).

### 1.2. Nguyên nhân 1 — Va chạm trực diện với vùng *Cực vượng / Tòng* (`phe >= 80%`)!

| Dải độ vượng `phe` (`386` dòng) | Khớp *Điều hầu* → tốt | Không khớp → tốt | Chênh lệch | `Fisher p` thô |
|---|---:|---:|---:|---:|
| Yếu (`< 40%`) | `22/53` (`41,51%`) | `36/67` (`53,73%`) | `−12,22` điểm `%` | `0,202188` |
| **Cân bằng (`40%–80%`)** | **`57/100` (`57,00%`)** | **`52/90` (`57,78%`)** | **`−0,78` điểm `%`** | **`1,000000`** |
| **Cực vượng (`>= 80%`)** | **`4/35` (`11,43%`)** | **`29/41` (`70,73%`)** | **`−59,30` điểm `%`** | **`< 0,000001`** |

- Trên **`353` dòng có *Địa chi***: dải `40%–80%` gần bằng nhau tuyệt đối (`57,78%` vs `58,33%`, `−0,56` điểm `%`, `p = 1,000000`); dải **`>= 80%`** lao dốc **`4/28` (`14,29%`) vs `26/38` (`68,42%`)** (`−54,14` điểm `%`, `p = 0,000014`).
- **Kiểm tra độ bền riêng nhóm `>= 80%`:**
  - `MC` hoán vị `20.000` lần: **`p = 0,000050`**.
  - Khi **loại sạch *Lục Xung*** (`46` dòng): vẫn sụt **`2/15` (`13,33%`) vs `22/31` (`70,97%`)**, chênh **`−57,63` điểm `%`**, `Fisher p = 0,000370`.
  - Khi chỉ giữ **câu đầu tiên mỗi lá** (`36` dòng, `0` tương quan cụm): **`3/11` (`27,27%`) vs `17/25` (`68,00%`)**, chênh `−40,73` điểm `%`, `Fisher p = 0,033512`.
  - **Đối chiếu sạch cụm `202` câu đầu theo `3` dải độ vượng** *(trước khi kiểm soát Lục Xung)*: dưới `40%` là `17/34` (`50,00%`) vs `23/34` (`67,65%`, `−17,65` điểm `%`, `p = 0,217680`); `40%–80%` là `29/50` (`58,00%`) vs `35/50` (`70,00%`, `−12,00` điểm `%`, `p = 0,297560`); `>= 80%` là `3/9` (`33,33%`) vs `17/25` (`68,00%`, `−34,67` điểm `%`, `p = 0,115709`).
  - *(Cần lưu ý: dải `>= 80%` là `76` dòng / `36` lá trong sách cổ Nhậm Thiết Tiều — phản ánh triết lý «thuận thế không nghịch thế» của riêng tác giả, không phải bằng chứng nhân quả đời thực.)*

### 1.3. Nguyên nhân 2 — Khớp *Điều hầu* tự kéo tỷ lệ *Lục Xung* tăng vọt **`+14,96` điểm `%`**!

- Trên **`353` dòng có *Địa chi***:
  - Khi **khớp *Điều hầu***: **`71/166` (`42,77%`)** gặp *Lục Xung* bản mệnh!
  - Khi **không khớp *Điều hầu***: chỉ **`52/187` (`27,81%`)** gặp *Lục Xung* (**`+14,96` điểm `%`**, **`Fisher p = 0,003644`**).
  - Xung trực tiếp chi **Tháng** (*Nguyệt lệnh*): `28/166` (`16,87%`) vs `20/187` (`10,70%`, `p = 0,119208`).
- **Phép kiểm quyết định (`CMH` loại nhóm `>= 80%`, phân tầng theo *Lục Xung*):**
  - Khi **bỏ `phe >= 80%` và kiểm soát *Lục Xung***: **`χ² = 0,0131`**, **`OR = 0,9726`**, **`p = 0,909033`**!
  - Tức là toàn bộ hiệu ứng *"ngược dấu"* của *Điều hầu* trên lá thường **tan biến sạch về đúng `OR = 0,9726` (trung tính tuyệt đối)**.
  - *(Đối chiếu thêm: `CMH` toàn bộ `353` dòng phân tầng theo «Lục Xung» còn `OR = 0,6793, p = 0,078331`; phân tầng kép `phe × xung` còn `OR = 0,6590, p = 0,054049`; riêng `CMH` phân tầng theo `phe 386` dòng đạt `p = 0,001857` vì chưa tách «Lục Xung».)*

---

## 2. Kết quả `TN76` — Định lý va chạm *Nguyệt lệnh* trên `120` ô `bảng Điều hầu` & `40` lá học giả hiện đại

| Phép đo cấu trúc (thuần toán học, không phụ thuộc sách *TTT*) | Giá trị đo được | Kỳ vọng ngẫu nhiên | Ghi chú |
|---|---:|---:|---|
| Xác suất chọn đều `1` chi thuộc hành *Điều hầu* chính xung **chi Tháng** (`120` ô) | **`14,17%`** | `8,33%` | Gấp **`1,70×`** mức ngẫu nhiên |
| Riêng **Mùa Hạ** (`30` ô) | **`26,67%`** | `8,33%` | Gấp **`3,20×`**! (*Thủy* xung *Ngọ / Tỵ*) |
| Riêng **Mùa Đông** (`30` ô) | **`16,67%`** | `8,33%` | Gấp **`2,00×`**! (*Hỏa* xung *Tý / Hợi*) |
| Riêng **Mùa Xuân** (`30` ô) | `8,33%` | `8,33%` | Đúng bằng mức ngẫu nhiên |
| Riêng **Mùa Thu** (`30` ô) | `5,00%` | `8,33%` | Thấp hơn mức ngẫu nhiên |
| Lá *Trích Thiên Tủy* cực vượng (`>= 80%`): *Điều hầu* đánh ngược phe mình | **`30/36` (`83,33%`)** | — | Va chạm trực diện *Tòng cách* |
| Mẫu *học giả hiện đại* (`40` lá): *Điều hầu* chính ngược phe *Phù ức* | **`15/40` (`37,50%`)** | — | Hơn `1/3` lá mẫu xung đột nội bộ |

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Nghịch lý *Điều hầu* (`40,59%–44,56%` ở Chuyên khảo 33) được **giải mã trọn vẹn bởi `2` cơ chế**: **(1)** va chạm *Cực vượng / Tòng* (`>= 80%`: **`11,43%` vs `70,73%`**, **`−59,30` điểm `%`**, `MC p = 0,000050`; `83,33%` lá `>= 80%` bị đánh ngược phe mình); **(2)** định lý toán học trên `120` ô `bảng Điều hầu` đẩy xác suất xung *Nguyệt lệnh* lên **`14,17%`** (mùa Hạ **`26,67%` = `3,20×`**, mùa Đông **`16,67%` = `2,00×`**) và kéo *Lục Xung* thực tế từ `27,81%` lên **`42,77%`** (`p = 0,003644`) | Kiểm tra lại nếu có cổ thư chuyên theo phái *Cùng Thông Bảo Giám* độc lập (ngoài Nhậm Thiết Tiều) xem quy tắc *Điều hầu* có vượt trung tính trên dải `40%–80%` hay không | Nói *"cứ đi ngược Điều hầu là tốt"* — thực tế **khi bỏ nhóm `>= 80%` và kiểm soát *Lục Xung*, `CMH` của *Điều hầu* bằng `OR = 0,9726` (`p = 0,909033`, hoàn toàn trung tính)**! |
| Trên dải cân bằng **`40%–80%`**, *Điều hầu* hoàn toàn phẳng (**`57,00%` vs `57,78%`, `p = 1,000000`**; có *Địa chi*: `57,78%` vs `58,33%`, `p = 1,000000`) | — | Áp cứng bảng *Điều hầu* lên lá cực vượng mà không kiểm tra xung đột với thế của lá (ngay trên `40` lá mẫu học giả hiện đại đã có **`37,50%`** xung đột trực diện với *Phù ức*) |


# Chương 35 — Đối Sánh Cùng Thông Bảo Giám & Định Lý 518.400 Bộ

> **Chặng 147 (`TN77–TN78`)** · Đối chiếu trực tiếp bản gốc *Cùng Thông Bảo Giám* (`101` ô) với bảng đối chiếu hiện đại (`bảng Điều hầu`, `120` ô), chứng minh **định lý va chạm *Lục Xung* trên cả `4` trụ** bằng quét chính xác toàn bộ **`518.400` bộ Bát Tự hợp lệ**, và chạy đấu trường ngoài mẫu `5-fold GroupKFold` (nhóm theo lá) trên `353` dòng và `202` câu đầu sạch cụm · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN77` — Tái lập nghịch lý ngay trên bản gốc *Cùng Thông Bảo Giám* & định lý `518.400` bộ

### 1.1. *Cùng Thông Bảo Giám* (`101` ô) vs `bảng Điều hầu` (`120` ô)

- **Độ phủ & trùng khớp:** *Cùng Thông Bảo Giám* thiếu **`19` ô** so với `bảng Điều hầu`: *Kỷ* thiếu `9` tháng (`4–12`), *Đinh* thiếu `5` tháng (`6, 8, 9, 10, 12`), *Mậu* thiếu `4` tháng (`1, 2, 11, 12`), và *Ất* thiếu `1` tháng (`12`). Trong `101` ô chung:
  - Trùng ít nhất `1` can: **`99/101` (`98,02%`)**.
  - Trùng đúng **can đầu tiên**: chỉ **`56/101` (`55,45%`)**; trùng **hành đầu tiên**: **`57/101` (`56,44%`)**.
- **Nghịch lý lặp lại y hệt trên bản gốc *Cùng Thông Bảo Giám* (`353/386` dòng thuộc `101` ô phủ — khác tập `353` dòng có *Địa chi*):**
  - Toàn tập phủ: `91/205` (`44,39%`) vs `90/148` (`60,81%`), **`−16,42` điểm `%`**, `Fisher p thô = 0,002550`.
  - **Dải cân bằng `40%–80%`:** `58/103` (`56,31%`) vs `44/76` (`57,89%`), **`−1,58` điểm `%`**, `Fisher p = 0,879253` (hoàn toàn phẳng!).
  - **Dải cực vượng `>= 80%`:** `10/42` (`23,81%`) vs `21/32` (`65,62%`), **`−41,82` điểm `%`**, `Fisher p thô = 0,000390`.
  - *Kết luận:* nghịch lý phát hiện ở Chuyên khảo 34 **không** phải do lỗi chép bảng đối chiếu hiện đại, mà bắt nguồn từ xung đột nguyên lý giữa phép *Điều hầu* (*Cùng Thông Bảo Giám*) và triết lý *thuận thế* (*Trích Thiên Tủy*).

### 1.2. Định lý va chạm *Lục Xung* trên cả `4` trụ trên toàn bộ **`518.400` bộ Bát Tự**

| Mùa sinh | Xác suất chi hành *Điều hầu* chính xung `>= 1` trụ | Xác suất chọn ngẫu nhiên `1` chi | Chênh lệch (điểm `%`) |
|---|---:|---:|---:|
| **Toàn bộ `518.400` bộ** | **`33,89%`** | **`29,39%`** | **`+4,49`** *(tính trên số chưa làm tròn)* |
| **Mùa Hạ** | **`43,51%`** | `29,39%` | **`+14,12`** |
| **Mùa Đông** | **`35,81%`** | `29,39%` | **`+6,42`** |
| Mùa Xuân | `29,28%` | `29,39%` | `−0,12` *(tính trên số chưa làm tròn)* |
| Mùa Thu | `26,94%` | `29,39%` | `−2,45` |

Chỉ từ toán tổ hợp thuần túy (chưa đụng tới bất kỳ lời bình nào!), chọn một *Địa chi* thuộc hành *Điều hầu* chính vào mùa Hạ làm **tăng xác suất xung ít nhất `1` trong `4` trụ bản mệnh thêm `+14,12` điểm `%` (`43,51%` vs `29,39%`)**, mùa Đông tăng **`+6,42` điểm `%` (`35,81%` vs `29,39%`)**.

---

## 2. Kết quả `TN78` — Đấu trường ngoài mẫu `5-fold GroupKFold` (giới hạn khiêm tốn của mọi mô hình cổ điển)

| Tập / Mô hình hồi quy logistic `L2` (tách cụm theo lá) | `độ phân biệt ROC` | `Log-Loss` | Độ chính xác |
|---|---:|---:|---:|
| `353` dòng (`209` lá) · *Phù ức* | `0,4836` | `0,6964` | `50,99%` |
| `353` dòng · *Tòng `>= 80%`* | `0,5166` | `0,6919` | `54,96%` |
| `353` dòng · *Không Lục Xung* | `0,5494` | `0,6798` | `59,21%` |
| `353` dòng · *Không Xung + Phù ức* | `0,5652` | `0,6834` | `59,21%` |
| `353` dòng · *Không Xung + Tòng `>= 80%`* *(thăm dò)* | `0,5776` | `0,6785` | `59,21%` |
| `353` dòng · *Không Xung + Điều hầu* *(âm)* | **`0,5847`** | **`0,6762`** | `59,21%` |
| `202` câu đầu sạch cụm · *Phù ức* | `0,4870` | `0,6714` | `61,39%` |
| `202` câu đầu · *Tòng `>= 80%`* | `0,5080` | `0,6713` | `61,39%` |
| `202` câu đầu · *Không Lục Xung* | `0,5247` | `0,6622` | `58,42%` |
| `202` câu đầu · *Không Xung + Phù ức* | `0,5618` | `0,6592` | `61,88%` |
| `202` câu đầu · *Không Xung + Tòng `>= 80%`* *(thăm dò)* | `0,5506` | `0,6621` | **`65,84%`** |
| `202` câu đầu · *Không Xung + Điều hầu* *(âm)* | **`0,5767`** | **`0,6577`** | `65,35%` |

*(Cần lưu ý: ngưỡng nền lớp đa số trên `202` câu đầu là `61,39%`; cả «Phù ức» và «Tòng >= 80%» đơn lẻ đều đạt `61,39%` chủ yếu do dự báo nhãn đa số. Riêng mô hình «Không Xung + Điều hầu (âm)» học được trọng số âm cho Điều hầu ngay trong các phần huấn luyện trên Trích Thiên Tủy — phần lớn do nhóm cực vượng `>= 80%` kéo xuống — nên chỉ có giá trị mô tả trần trong bộ sách cổ này. Ngay cả tổ hợp `2` biến tốt nhất ngoài mẫu cũng chỉ đạt `độ phân biệt ROC = 0,55–0,58` — mức cải thiện rất khiêm tốn và hoàn toàn chưa chứng minh khả năng dự đoán đời sống thật.)*

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Trên **`518.400` bộ Bát Tự hợp lệ**, chọn chi thuộc hành *Điều hầu* chính tự đẩy xác suất xung `>= 1` trụ bản mệnh lên **`33,89%`** vs `29,39%` ngẫu nhiên (**Mùa Hạ `43,51%`**, **`+14,12` điểm `%`**; **Mùa Đông `35,81%`**, **`+6,42` điểm `%`**) | Tổng hợp thêm dữ liệu kiểm chứng **ngoài** *Trích Thiên Tủy* (ví dụ cổ thư phái *Cùng Thông Bảo Giám* hoặc *Tử Bình Chân Thuyên*) trước khi cân nhắc thay đổi thứ tự ưu tiên giữa các trường phái | Đổ lỗi nghịch lý *Điều hầu* cho lỗi in bảng đối chiếu hiện đại — bản gốc *Cùng Thông Bảo Giám* (`101` ô, trùng `98,02%` ít nhất `1` can, `55,45%` can đầu) cũng cho **`44,39%` vs `60,81%`**, phẳng ở `40%–80%` (`56,31%` vs `57,89%`) và sụt **`−41,82` điểm `%`** ở `>= 80%` |
| Trên `202` câu đầu sạch cụm (`5-fold GroupKFold`), ngay cả tổ hợp `2` biến tốt nhất cũng chỉ đạt **`độ phân biệt ROC = 0,5506–0,5767`** (so với `0,50` tung đồng xu) | Tiếp tục ghi rõ giới hạn `độ phân biệt ROC ~0,55–0,58` khi biên tập ấn bản tổng tập `v13.0` | Kỳ vọng các quy tắc cổ điển đơn giản dự báo chính xác cao từng chặng vận (`> 70%–80%`) ngoài mẫu trên lá số mới |


# Chương 36 — Kiểm Toán 3 Mô-đun Sống & 61 Lá Mẫu Đối Chiếu

> **Chặng 150 (`TN79–TN80`)** · Kiểm toán định lượng **`3` mô-đun đang chạy sống** trên sản phẩm (`nhóm quy tắc Tòng Cách`, `đảo nghịch vượng–suy`, `nữ mệnh`) qua quét chính xác toàn bộ **`518.400` bộ Bát Tự hợp lệ** (kèm mẫu `2.000` lá dùng phép tính độ vượng thật), đối chiếu trọn **`61` lá *học giả hiện đại*** (`40 + 15 + 6`) giữa *Phù ức*, *Cách đọc thứ 2*, `bảng Điều hầu` (`120` ô) và *Cùng Thông Bảo Giám* (`101` ô), và kiểm định *Tòng cách* / *Vượng–Suy Điên Đảo* trên `386` / `219` dòng *Trích Thiên Tủy* · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · **Không sửa mã sản phẩm trong đợt nghiên cứu này**.

---

## 1. Kết quả `TN79` — Kiểm toán `3` mô-đun sống trên toàn bộ **`518.400` bộ hợp lệ**

### 1.1. Phát hiện lỗi thật đang chạy sống ở `nữ mệnh` (`"Tỉ Kiên"` vs `"Tỷ Kiên"`)

- `Hàm xác định thập thần` phát ra đúng `4` nhãn: **`"Tỷ Kiên"`** (chữ `y`), `"Kiếp Tài"`, `"Thiên Ấn"`, `"Chính Ấn"`.
- Thế nhưng bộ đếm của `nữ mệnh` lại tra **`"Tỉ Kiên"`** (chữ `i`), `"Tỉ Kiếp"` và `"Kiêu Thần"` — cả **`3` khóa này luôn bằng `0`** trên mọi lá số!
- Hệ quả trực tiếp trên toàn bộ **`518.400` bộ hợp lệ**:

| Quy tắc `nữ mệnh` (`518.400` bộ chính xác) | Số bộ khớp | Tỷ lệ | Ghi chú kiểm toán |
|---|---:|---:|---|
| *Quan sát vô căn* (`< 0,5`) | `23.942` | `4,62%` | Mức báo hiếm thật |
| *Thương quan khắc Quan* | `12.817` | `2,47%` | Hiếm thật |
| ***Quan–Ấn cân bằng*** | **`178.018`** | **`34,34%`** | Rất đại trà (~`1/3` bộ — cần ghim nền chống `Barnum`) |
| *Thực thương + Tỉ kiếp + Tài* (**mã cũ bị lỗi `"Tỉ Kiên"`**) | **`13.898`** | **`2,68%`** | Đang chạy sống trên sản phẩm |
| *Thực thương + Tỷ kiếp + Tài* (**sau khi sửa sang `"Tỷ Kiên"`**) | **`50.009`** | **`9,65%`** | **Bỏ sót `36.111` bộ (`72,21%` số ca đúng!)** |

- Trên mẫu **`2.000` bộ ngẫu nhiên** có tính `hàm tính độ vượng` thật: *tài giải Ấn khắc* (`nhiều con`) chiếm **`22,50%`** (`450/2.000`), *Ấn trọng Thực Thương khinh* (`ít con`) **`8,80%`**, *Quan quá vượng thân nhược* **`5,20%`**, *nhược có Ấn không Thực* **`4,50%`**, *nhược Thực Thương vượng không Ấn* **`2,15%`**. *(Đã cập nhật sau Chặng 151 sửa `"Tỉ Kiên"` → `"Tỷ Kiên"`: `Thực–Thương và Tỷ–Kiếp tài` tăng từ `48/2.000 = 2,40%` lên **`201/2.000 = 10,05%`**, sát mức lý thuyết `9,65%` trên `518.400` bộ; ngoài `phong lưu`, lỗi cũ cũng ảnh hưởng trường tóm tắt `số đếm Tỷ–Kiếp`.)*

### 1.2. Tuyến *Tòng cách* (`nhóm quy tắc Tòng Cách`, `518.400` bộ)

| Nhánh *Tòng* (`518.400` bộ) | Số bộ | Tỷ lệ |
|---|---:|---:|
| *Tòng cường* | `4.130` | `0,80%` |
| *Tòng vượng* | `2.524` | `0,49%` |
| *Tòng tài* | `1.199` | `0,23%` |
| *Tòng sát* | `1.112` | `0,21%` |
| **Tổng cộng (`thuộc cách Tòng`)** | **`8.965`** | **`1,73%`** |

- Do trong bảng điểm gốc của `thông căn`, mức điểm nhỏ nhất khác `0` là **`1,5`** (*Kho Mộ* / chi cùng hành), điều kiện `nhật chủ quá nhược` (`score < 1,5`) thực chất **trùng khít `score == 0,0` (vô căn hoàn toàn)**.

### 1.3. Mô-đun *Vượng–Suy Điên Đảo* (`đảo nghịch vượng–suy`, `518.400` bộ)

| Trạng thái cực đoan (`visible 1,0 + hidden 0,3`) | Số bộ | Tỷ lệ |
|---|---:|---:|
| *Thái vượng* (`support >= 65% & dm >= 35%`) | `29.716` | `5,73%` |
| *Thái suy* (`support <= 18%`) | `11.763` | `2,27%` |
| *Cực vượng* (`support >= 80% & dm >= 35%`) | `4.401` | `0,85%` |
| *Cực suy* (`support <= 10%`) | `776` | `0,15%` |
| **Tổng cộng kích hoạt** | **`46.656`** | **`9,00%`** |

- **Mâu thuẫn `3` bộ ngưỡng trong cùng một tệp:** chú thích đầu tệp ghi `>=40% / >=50% / <=10% / <=5%`, mã thực thi lại kiểm `support>=65% & dm>=35% / support>=80% / <=18% / <=10%`, còn nhãn hiển thị cho khách lại in **`">=50%"` và `">=75%"`**! Cần đồng bộ về đúng một chuẩn duy nhất trong một bản vá kỹ thuật riêng.

---

## 2. Kết quả `TN80` — Đối chiếu `61` lá *học giả hiện đại* & `386` / `219` dòng *Trích Thiên Tủy*

### 2.1. Trọn **`61` lá *học giả hiện đại*** (`40` mục Dụng thần + `15` Ch. 13 + `6` Ch. 23)

| Nhóm lá | `N` | Khớp *vượng/nhược* | *Phù ức* C1 trúng (dính kỵ) | `C1` hoặc `C2` | *Điều hầu* `120` ô trúng (dính kỵ) | Ngược *Phù ức* (`DH`) | *CTBG* `101` ô trúng (dính kỵ) | Ngược *Phù ức* (`CTBG`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Ch. 5 (`tr. 397–431`) | `40` | `21/29` (`72,41%`) | `17/40` (`42,50%`) · kỵ `7` (`17,50%`) | `31/40` (`77,50%`) | `22/40` (`55,00%`) · kỵ `3` (`7,50%`) | `15/40` (`37,50%`) | `15/37` (`40,54%`) · kỵ `9` (`24,32%`) | `19/37` (`51,35%`) |
| Ch. 13 (`tr. 181–198`) | `15` | `11/15` (`73,33%`) | `6/15` (`40,00%`) · kỵ `1` (`6,67%`) | `9/15` (`60,00%`) | `5/15` (`33,33%`) · kỵ `0` (`0,00%`) | `8/15` (`53,33%`) | `3/12` (`25,00%`) · kỵ `2` (`16,67%`) | `8/12` (`66,67%`) |
| Ch. 23 (`tr. 583–629`) | `6` | `6/6` (`100,00%`) | `2/6` (`33,33%`) · kỵ `0` (`0,00%`) | `2/6` (`33,33%`) | `4/6` (`66,67%`) · kỵ `0` (`0,00%`) | `3/6` (`50,00%`) | `0/5` (`0,00%`) · kỵ `0` (`0,00%`) | `3/5` (`60,00%`) |
| **Gộp cả `61` lá** | **`61`** | **`38/50` (`76,00%`)** | **`25/61` (`40,98%`) · kỵ `8` (`13,11%`)** | **`42/61` (`68,85%`)** | **`31/61` (`50,82%`) · kỵ `3` (`4,92%`)** | **`26/61` (`42,62%`)** | **`18/54` (`33,33%`) · kỵ `11` (`20,37%`)** | **`30/54` (`55,56%`)** |

*(Ghi chú kỹ thuật minh bạch: ở bảng này, `hàm đánh giá nhật chủ` chạy thuần từ `4` trụ không kèm số ngày chính xác tới tiết khí nên `số ca khớp vượng–nhược` ở Ch. 5 ghi `21/29` thay vì `20/30` khi lập đủ ngày giờ sinh; hợp của `C1 + C2 + DH1` phủ tới `52/61 = 85,25%` một phần vì thử tới `3` hành ứng viên trên `5` hành = mức bao phủ ngẫu nhiên rất cao! Trên `61` lá, `nhóm quy tắc Tòng Cách` kích hoạt `3` lá, `đảo nghịch vượng–suy` kích hoạt `8` lá.)*

Đáng chú ý: bảng gốc **`CTBG` (`101` ô)** khi lấy cứng can đầu chỉ trùng **`18/54` (`33,33%`)**, đụng kỵ thần tới **`11/54` (`20,37%`)** — cao gấp **`4,14×`** so với `bảng Điều hầu` (`3/61 = 4,92%`) — và ngược phe *Phù ức* tới **`30/54` (`55,56%`)**!

### 2.2. Kiểm định *Tòng cách* & *Vượng–Suy Điên Đảo* trên *Trích Thiên Tủy* (`386` / `219` dòng)

- **Thiên lệch chọn mẫu cực đoan trong sách cổ:** trên `219` lá *Trích Thiên Tủy*, tuyến *Tòng cách* kích hoạt **`17/219` (`7,76%`)** — gấp **`4,49×`** tỷ lệ nền `1,73%`; *Vượng–Suy Điên Đảo* kích hoạt **`32/219` (`14,61%`)** — gấp **`1,62×`** tỷ lệ nền `9,00%`.
- **Cảnh báo bắt buộc về rò rỉ trong mẫu (*in-sample*):** cả hai mô-đun này vốn được **thiết kế và hiệu chỉnh trực tiếp từ chính các ví dụ Chương 17 của *Trích Thiên Tủy***, nên mọi kết quả dưới đây **chỉ phản ánh độ khớp trong mẫu trên sách cổ**, tuyệt đối **không** phải bằng chứng dự đoán ngoài mẫu!

| Mô-đun / Tập *TTT* | Số dòng (số lá) | Khớp hành đề xuất → tốt | Không khớp → tốt | Chênh lệch | `Fisher p` thô |
|---|---:|---:|---:|---:|---:|
| *Tòng cách* · `386` dòng | `38` (`17` lá) | `15/18` (`83,33%`) | `4/20` (`20,00%`) | `+63,33` điểm `%` | `0,000234` |
| *Tòng cách* · `219` câu đầu | `17` (`17` lá) | `11/14` (`78,57%`) | `0/3` (`0,00%`) | `+78,57` điểm `%` | `0,029412` |
| *Vượng–Suy Điên Đảo* · `386` dòng | `70` (`32` lá) | `17/20` (`85,00%`) | `19/50` (`38,00%`) | `+47,00` điểm `%` | `0,000463` |
| ***Vượng–Suy Điên Đảo* · `219` câu đầu** | `32` (`32` lá) | `9/11` (`81,82%`) | `11/21` (`52,38%`) | `+29,44` điểm `%` | **`0,138850`** |

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Lỗi sai dấu **`"Tỉ Kiên"` thay vì `"Tỷ Kiên"`** ở mô-đun `nữ mệnh` bỏ rơi **`36.111/50.009` (`72,21%`)** ca khớp `phong lưu` trên `518.400` bộ; **`3` khóa chết (`"Tỉ Kiên"`, `"Tỉ Kiếp"`, `"Kiêu Thần"`)** luôn bằng `0` | Mở PR sửa lỗi kỹ thuật riêng: **(1)** sửa `"Tỷ Kiên"` (và bỏ khóa chết `"Tỉ Kiếp"`, `"Kiêu Thần"`) ở `nữ mệnh`; **(2)** đồng bộ `3` bộ ngưỡng mâu thuẫn ở `đảo nghịch vượng–suy` về đúng `1` nguồn duy nhất | Nghĩ nhãn *«Quan–Ấn cân bằng»* (`34,34%`) hay *«tài giải Ấn khắc»* (`22,50%`) là tín hiệu hiếm — thực chất xuất hiện ở **`1/3` đến `1/4`** tổng số lá số |
| Trên `518.400` bộ, `nhóm quy tắc Tòng Cách` kích hoạt **`1,73%`** (`8.965` bộ) và `đảo nghịch vượng–suy` kích hoạt **`9,00%`** (`46.656` bộ); *TTT* tập trung mẫu cực đoan gấp **`4,49×`** và **`1,62×`** tỷ lệ nền | Kiểm định *Tòng cách* & *Vượng–Suy Điên Đảo* trên tập dữ liệu hoàn toàn **ngoài** Chương 17 *Trích Thiên Tủy* trước khi coi là quy luật phổ quát | Lấy độ khớp `75%–85%` của *Tòng cách* / *Vượng–Suy Điên Đảo* trên chính *Trích Thiên Tủy* làm bằng chứng dự đoán ngoài mẫu (`219` câu đầu *Vượng–Suy Điên Đảo* còn `p = 0,138850`) |
| Trên trọn **`61` lá *học giả hiện đại***, bảng gốc **`CTBG` (`101` ô)** lấy cứng can đầu chỉ trúng **`18/54` (`33,33%`)**, đụng kỵ thần **`20,37%`** (gấp `4,14× bảng Điều hầu 4,92%`) và ngược *Phù ức* **`55,56%`** | Đưa các phát hiện Chuyên khảo 36 vào bản tổng tập `v14.0` sau khi khép các bản vá kỹ thuật riêng | Xem con số gộp `C1 + C2 + DH1 = 52/61 (85,25%)` là "máy chính xác `85%`" khi thực chất đang chọn `3` hành trong `5` hành (độ bao phủ ngẫu nhiên vốn rất cao) |


# Chương 37 — Kiểm Toán Lộ Trình Phù Ức & Nguyên Lưu

> **Chặng 152 (`TN81–TN82`) — đã đồng bộ sau hiệu đính** · Khép kín vòng kiểm toán toàn bộ các bộ máy con chưa soát sách trong *Viện Bát Tự Thực Chứng*: quét chính xác toàn bộ **`518.400` bộ Bát Tự hợp lệ** (kèm kiểm đồng nhất `200/200` lá với hàm sản phẩm thật về cả `nhãn độ vượng`, `mã nhánh`, `ngũ hành Dụng thần`, `ngũ hành Kỵ thần`, `hành nguyên đầu`, `chuỗi sinh xuất`, `điểm đích`, `điểm cát–hung`) cho `nhóm quy tắc Phù Ức` (`9` lộ trình định tuyến, `8` trong `mọi nhánh` + nhánh dự phòng trung tính `nhánh nhược thiếu trợ`) và `dấu vết Nguyên Lưu` (chuỗi sinh xuất & điểm `điểm cát–hung`), rồi đối chiếu ngoại bộ trên **`386` / `219` lời bình *Trích Thiên Tủy*** và trọn **`61` lá *học giả hiện đại*** · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí** · **Dùng chung `hàm tra ngũ hành thập thần`**.

---

## 1. Kết quả `TN81` — Tỷ lệ nền chính xác trên toàn bộ **`518.400` bộ hợp lệ**

### 1.1. Phân bố `nhóm quy tắc Phù Ức` (`9` lộ trình) — đã khử `2` lỗi cấu trúc sau hiệu đính

- Phân loại độ mạnh: *trung hòa* **`239.574` (`46,21%`)**, *nhược* **`171.697` (`33,12%`)**, *vượng* **`107.129` (`20,67%`)**.

| Lộ trình `nhóm quy tắc Phù Ức` (`518.400` bộ) | Số bộ | Tỷ lệ |
|---|---:|---:|
| *Trung hòa lưu thông* | `239.574` | `46,21%` |
| *Vượng gặp Tài Quan lộ* | `69.184` | `13,35%` |
| *Nhược — Thực Thương tiết nhiều* | `56.839` | `10,96%` |
| *Nhược — Quan Sát vượng* | `39.216` | `7,56%` |
| *Nhược — Thiếu trợ chung (dự phòng trung tính)* | `34.662` | `6,69%` |
| *Nhược — Tài trùng điệp, Ấn bị khắc* | `26.987` | `5,21%` |
| *Vượng — Ấn quá nhiều* | `20.480` | `3,95%` |
| *Vượng — Tỷ Kiếp trùng điệp* | `17.465` | `3,37%` |
| *Nhược — Tài nhiều nhưng Ấn còn gốc* | `13.993` | `2,70%` |

- **Đã khử lỗi 1 — Trùng lặp hành trong `ngũ hành Dụng thần`:** giảm từ `114.858 / 518.400` (`22,16%`) xuống **`0 / 518.400` (`0,0%`)** ở cả `ngũ hành Dụng thần` và `ngũ hành Kỵ thần` sau khi khử trùng và dùng chung hàm tra thập thần.
- **Đã khử lỗi 2 — Nhánh mặc định gán nhãn sai:** **`34.662 / 518.400` (`6,69%`)** bộ *nhược* có `tài <= 2,0` (trong đó **`3.211` bộ `0,62%` có `tài = 0,0`**) đã được tách sang `nhánh nhược thiếu trợ chung` (`nhánh nhược thiếu trợ`), thay vì gán nhầm vào `nhánh nhược, tài trùng điệp, ấn bị khắc` (giảm từ `61.649` xuống `26.987` bộ). *(Lưu ý: hằng `mọi nhánh` trong bộ định tuyến Phù ức hiện vẫn liệt kê `8` lộ trình chính, chưa kèm `nhánh nhược thiếu trợ`.)*

### 1.2. Phân bố `dấu vết Nguyên Lưu` & định lý hợp nhất với Chuyên khảo 22 (`69,43%`)

| Chỉ số `dấu vết Nguyên Lưu` (`518.400` bộ) | Số bộ | Tỷ lệ | Ghi chú toán học |
|---|---:|---:|---|
| Điểm `4,0` (tắc mạch, không đích *DM/Hỉ*) | `229.735` | `44,32%` | Mức điểm phổ biến nhất |
| Điểm `5,0` (thông đủ `5` hành, không đích *DM/Hỉ*) | `127.980` | `24,69%` | — |
| Điểm `7,0` (đích là *Nhật chủ*, không phải *Hỉ*) | `111.636` | `21,53%` | — |
| Điểm `8,5` (đích trùng *Hỉ thần*) | `49.049` | `9,46%` | Dưới `1/10` số bộ (giảm `215` bộ sau hiệu đính) |
| **Có tắc mạch (`hành bị tắc mạch`)** | **`359.932`** | **`69,43%`** | **Trùng khít `100%` tỷ lệ thiếu `>= 1` hành trên `8` chữ bề mặt ở Chuyên khảo 22!** |
| **Độ dài chuỗi = `5` (lưu thông kín)** | **`158.468`** | **`30,57%`** | **Trùng khít `100%` tỷ lệ đủ cả `5` hành ở Chuyên khảo 22!** |
| Độ dài chuỗi `1 / 2 / 3 / 4` | `106.900 / 92.068 / 88.578 / 72.386` | `20,62% / 17,76% / 17,09% / 13,96%` | — |
| Đích là *Nhật chủ* (cả trùng/không trùng *Hỉ*) | `129.541` | `24,99%` | Gần đúng `1/4` không gian |

- **Vệ sinh mã nguồn (đã hiệu đính):** chú thích đầu tệp bộ dò Nguyên lưu đã thay ví dụ cá nhân bằng ví dụ giả lập tổng quát.

---

## 2. Kết quả `TN82` — Đối chiếu ngoại bộ trên *Trích Thiên Tủy* (`386` / `219`) & `61` lá *học giả hiện đại*

### 2.1. Kiểm định trên *Trích Thiên Tủy* (`386` dòng & `219` câu đầu sạch cụm)

| Phép thử / Tập dữ liệu | Khớp nhóm `1` → tốt | Nhóm `0` → tốt | Chênh lệch / Hệ số | `p` thô |
|---|---:|---:|---:|---:|
| `nhóm quy tắc Phù Ức` · `Dụng thần` (`386` dòng) | `48/81` (`59,26%`) | `152/305` (`49,84%`) | `+9,42` điểm `%` | `0,135757` |
| `nhóm quy tắc Phù Ức` · `Kỵ thần` (`386` dòng) | `26/63` (`41,27%`) | `174/323` (`53,87%`) | `−12,60` điểm `%` | `0,074004` |
| `nhóm quy tắc Phù Ức` · `Dụng thần` (`219` câu đầu) | `33/48` (`68,75%`) | `98/171` (`57,31%`) | `+11,44` điểm `%` | `0,183547` |
| `nhóm quy tắc Phù Ức` · `Kỵ thần` (`219` câu đầu) | `16/30` (`53,33%`) | `115/189` (`60,85%`) | `−7,51` điểm `%` | `0,432072` |
| `dấu vết Nguyên Lưu` · điểm `8,5` vs phần còn lại (`386`) | `41/79` (`51,90%`) | `159/307` (`51,79%`) | `+0,11` điểm `%` | `1,000000` |
| `dấu vết Nguyên Lưu` · tắc mạch (`386`) | `161/313` (`51,44%`) | `39/73` (`53,42%`) | `−1,99` điểm `%` | `0,795671` |
| `dấu vết Nguyên Lưu` · `Spearman` theo `4` mức điểm (`386`) | `4,0`: `52,91%` · `5,0`: `50,94%` · `7,0`: `49,23%` · `8,5`: `51,90%` | — | **`r = −0,0170`** | **`0,738539`** |
| `dấu vết Nguyên Lưu` · `Spearman` theo `4` mức điểm (`219`) | `4,0`: `60,19%` · `5,0`: `61,29%` · `7,0`: `54,05%` · `8,5`: `62,79%` | — | **`r = −0,0009`** | **`0,989771`** |

Sau khi sửa lỗi đảo ngũ hành do khớp chuỗi con, tín hiệu của `nhóm quy tắc Phù Ức` quay về **đúng chiều lý thuyết** (`Dụng thần +9,42` điểm `%`, `p = 0,135757`; `Kỵ thần` đổi từ `+0,04` sang **`−12,60` điểm `%`, `p = 0,074004`** trên `386` dòng — tuy nhiên vẫn chưa đạt ý nghĩa thống kê `p < 0,05`). Riêng `dấu vết Nguyên Lưu` vẫn **phẳng tuyệt đối**: nhóm điểm **`4,0` (tắc mạch)** nhỉnh hơn nhóm điểm **`8,5` (đại cát)** (`52,91%` vs `51,90%`, **`r = −0,0170`**; trên `219` câu đầu **`r = −0,0009, p = 0,989771`**)!

### 2.2. Đối chiếu trọn **`61` lá *học giả hiện đại***

- Độ mạnh `nhóm quy tắc Phù Ức`: xếp **`23/50`** lá vào nhãn *trung hòa*, nên chỉ khớp chính xác *vượng/nhược* **`26/50` (`52,00%`)**.
- Hành *dụng thần* của `nhóm quy tắc Phù Ức` trùng ít nhất `1` hành sách chọn ở **`23/61` (`37,70%`)** *(trước hiệu đính: `24/61`)*; dính *kỵ thần* của sách chỉ **`1/61` (`1,64%`)**; *kỵ thần* của máy đụng *dụng thần* của sách **`3/61` (`4,92%`)**.
- `dấu vết Nguyên Lưu`: chỉ **`6/61` (`9,84%`)** đạt điểm `8,5` và **`43/61` (`70,49%`)** bị báo «tắc mạch» (bám sát đúng tỷ lệ nền `9,46%` và `69,43%`).

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Định lý hợp nhất: **«tắc mạch Nguyên Lưu»** trên `518.400` bộ xảy ra đúng **`359.932` lần (`69,43%`)**, trùng khít `100%` tập bộ thiếu `>= 1` hành trên `8` chữ bề mặt ở Chuyên khảo 22; lưu thông kín `5` hành đúng **`158.468` (`30,57%`)** | Theo dõi kiểm định thêm nếu gộp `nhánh nhược thiếu trợ` vào `mọi nhánh` và khi xuất bản tổng tập `v14.0` sau khi vá các lỗi P1 còn lại | Tin vào con số điểm **`8,5 / 4,0`** của `dấu vết Nguyên Lưu` để phán cát hung — thực chứng trên *Trích Thiên Tủy* cho **`Spearman r = −0,0170` (`386` dòng) và `r = −0,0009` (`219` câu đầu, `p = 0,989771`)** |
| Bản hiệu đính đã khử trọn **`114.858`** bộ trùng hành (`→ 0`), tách **`34.662`** bộ `tài <= 2,0` sang `nhánh nhược thiếu trợ chung`, dọn ví dụ chú thích bộ dò Nguyên lưu, và đưa `Kỵ thần` *TTT* đổi chiều từ `+0,04` sang **`−12,60` điểm `%`** (`p = 0,074004`) | Thử kiểm chứng ngoài mẫu lớn hơn cho `nhóm quy tắc Phù Ức` để xem mức `−12,60` điểm `%` có vượt ngưỡng `p < 0,05` | Coi nhãn *«tắc mạch Nguyên Lưu»* (`69,43%`) là bất lợi hiếm, hoặc coi *dụng/kỵ* của `nhóm quy tắc Phù Ức` đã đạt chuẩn thống kê `p < 0,05` (`p = 0,135757 / 0,074004` trên `386` dòng *TTT*) |


# Chương 38 — Kiểm Định Cái Đầu/Tiết Cước, TQGQ/QSHT & Độ Có Lực Dụng Thần

> **Chặng 156 (`TN83–TN84`)** · Kiểm định định lượng các mệnh đề cổ điển còn lại trong `bảng dị biệt sách cổ` và `sức Dụng thần`: **(1)** *Cái đầu* (can khắc chi), *Tiết cước* (chi khắc can) và `5` kiểu quan hệ *Can–Chi Đại vận* (*Trích Thiên Tủy*, tr. 197–198) trên `269` dòng đủ *Can–Chi* (`MC = 20.000` hoán vị cấp lá, `CMH` phân tầng *Lục Xung* / `cỡ mẫu đầy đủ`); **(2)** tỷ lệ nền chính xác trên toàn bộ **`518.400` bộ hợp lệ** cho *Thương quan kiến Quan* (`tqgq`), *Quan sát hỗn tạp* (`qsht`) — đối chiếu `3` can lộ vs tính cả *Tàng Can* — cùng kiểm định `3` cờ độ có lực của *Dụng thần* (`thau`, `có gốc`, `bị dùng`) trên `386` / `219` dòng *Trích Thiên Tủy* · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN83` — Kiểm định *Cái đầu*, *Tiết cước* & `5` kiểu *Can–Chi Đại vận* (`60` Hoa Giáp & `269` dòng)

Trên `60` Hoa Giáp, cả `5` kiểu quan hệ *Can–Chi* chia đều tuyệt đối: mỗi loại đúng **`12/60` (`20,00%`)**.

| Kiểu quan hệ *Can–Chi Đại vận* (`269` dòng, `173` lá) | Tốt / Tổng | Tỷ lệ tốt | So với phần còn lại (`Fisher p` thô) | `CMH` *Lục Xung* (`p`) | `MC` cấp lá (`p hiệu chỉnh m = 2`) |
|---|---:|---:|---:|---:|---:|
| ***Tỷ hòa*** (can, chi cùng hành) | **`50/73`** | **`68,49%`** | **`+17,98` điểm `%`** (`0,008936`) | — | *(hậu kiểm thăm dò)* |
| *Chi sinh Can* | `37/62` | `59,68%` | — | — | — |
| *Cái đầu* (can khắc chi) | `17/34` | `50,00%` | `−6,17` điểm `%` (`0,580734`) | `0,463375` | `0,909754` |
| *Tiết cước* (chi khắc can) | `26/57` | `45,61%` | `−12,40` điểm `%` (`0,100963`) | `0,106365` | `0,097696` |
| ***Can sinh Chi*** | **`19/43`** | **`44,19%`** | — | — | — |

- Trên **`179` dòng không dính *Lục Xung***: *Cái đầu* phẳng gần như tuyệt đối (`14/25 = 56,00%` vs `89/154 = 57,79%`, `−1,79` điểm `%`, `p = 1,000000`); *Tiết cước* đạt `16/35 = 45,71%` vs `87/144 = 60,42%` (`−14,70` điểm `%`, `p = 0,129776`).
- Trên **`173` câu đầu sạch cụm** (*Can–Chi* đầy đủ): gộp *Cái đầu* hoặc *Tiết cước* (`có Cái đầu hoặc Tiết cước`) đạt **`31/59` (`52,54%`) vs `78/114` (`68,42%`)** (`−15,88` điểm `%`, `Fisher p thô = 0,047077`), nhưng từng loại riêng lẻ đều trượt (`Cái đầu p = 0,111792`, `Tiết cước p = 0,334595`). Phân tầng `CMH` theo `cỡ mẫu đầy đủ` cho kết quả tương tự (`Cái đầu p = 0,485322`, `Tiết cước p = 0,110115`).
- **Điểm đáng suy ngẫm:** trong `269` dòng, kiểu ***Can sinh Chi*** (`44,19%`) còn thấp hơn cả *Tiết cước* (`45,61%`) và *Cái đầu* (`50,00%`), nên chưa thể khẳng định riêng *Cái đầu / Tiết cước* là nguyên nhân duy nhất — chênh lệch chủ yếu đến từ nhóm ***Tỷ hòa* (`68,49%`)** cao hơn mặt bằng chung. *(Với các dòng có từ `2` trụ đầy đủ trở lên, phép đo lấy quan hệ Can–Chi của trụ đầy đủ đầu tiên.)*

---

## 2. Kết quả `TN84` — Tỷ lệ nền `518.400` bộ cho `tqgq`, `qsht` & kiểm định `sức Dụng thần`

### 2.1. Tỷ lệ nền chính xác trên toàn bộ **`518.400` bộ hợp lệ** (`3` can lộ vs tính cả *Tàng Can*)

| Cấu trúc (bỏ *Nhật can*) | Chỉ `3` can lộ | Tính cả `4` chi tàng | Tỷ lệ phình |
|---|---:|---:|---:|
| *Thương quan kiến Quan* (`tqgq`) | `28.008` (`5,40%`) | **`274.035` (`52,86%`)** | **`9,78×`** |
| — trong đó *có Tài* | `6.192` (`1,19%`) | **`260.636` (`50,28%`)** | — |
| — trong đó *không Tài* | `21.816` (`4,21%`) | `13.399` (`2,58%`) | — |
| *Quan sát hỗn tạp* (`qsht`) | `28.080` (`5,42%`) | **`269.544` (`52,00%`)** | **`9,60×`** |

**Cảnh báo tỷ lệ nền (`Barnum`):** nếu đếm cả *Tàng Can*, hơn **một nửa tổng số lá số** (`52,86%` và `52,00%`) đều dính nhãn *«Thương quan kiến Quan»* hoặc *«Quan sát hỗn tạp»* — gấp gần `10` lần so với khi chỉ xét `3` can lộ (`5,40%` / `5,42%`)!

### 2.2. Kiểm định trên `386` dòng & `219` câu đầu *Trích Thiên Tủy* (`0/16` phép đạt `p < 0,05`)

| Biến kiểm định | `386` dòng (tốt nhóm `1` vs `0`) | `Fisher p` | `219` câu đầu (tốt nhóm `1` vs `0`) | `Fisher p` |
|---|---:|---:|---:|---:|
| `tqgq` (`3` can lộ) | `10/20` (`50,00%`) vs `190/366` (`51,91%`) | `1,000000` | `7/10` (`70,00%`) vs `124/209` (`59,33%`) | `0,743289` |
| `qsht` (`3` can lộ) | `17/27` (`62,96%`) vs `183/359` (`50,97%`) | `0,239564` | `11/14` (`78,57%`) vs `120/205` (`58,54%`) | `0,167596` |
| `tqgq` (cả *Tàng Can*) | `96/183` (`52,46%`) vs `104/203` (`51,23%`) | `0,838723` | `64/103` (`62,14%`) vs `67/116` (`57,76%`) | `0,581066` |
| `tqgq` không *Tài* (cả *Tàng Can*) | `5/14` (`35,71%`) vs `195/372` (`52,42%`) | `0,279495` | `3/8` (`37,50%`) vs `128/211` (`60,66%`) | `0,272358` |
| `qsht` (cả *Tàng Can*) | `80/145` (`55,17%`) vs `120/241` (`49,79%`) | `0,344088` | `52/79` (`65,82%`) vs `79/140` (`56,43%`) | `0,197651` |
| `sức Dụng thần` · thấu can (`thau`) | `109/215` (`50,70%`) vs `91/171` (`53,22%`) | `0,681836` | `68/117` (`58,12%`) vs `63/102` (`61,76%`) | `0,678656` |
| `sức Dụng thần` · có gốc (`có gốc`) | `185/354` (`52,26%`) vs `15/32` (`46,88%`) | `0,584274` | `120/200` (`60,00%`) vs `11/19` (`57,89%`) | `1,000000` |
| `sức Dụng thần` · bị đụng (`bị dùng`) | `74/139` (`53,24%`) vs `126/247` (`51,01%`) | `0,750321` | `43/79` (`54,43%`) vs `88/140` (`62,86%`) | `0,251868` |

Cả **`0/16` phép thử** đạt `p < 0,05`: không tìm thấy bằng chứng nào trong bộ lời bình *Trích Thiên Tủy* cho thấy *Thương quan kiến Quan*, *Quan sát hỗn tạp* hay `3` cờ độ có lực của *Dụng thần* phép tính điểm (`thau`, `có gốc`, `bị dùng`) làm lệch đáng kể tỷ lệ vận tốt.

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Trên **`518.400` bộ hợp lệ**, tính cả *Tàng Can* làm tỷ lệ *Thương quan kiến Quan* phình **`9,78×`** (`5,40% → 52,86%`) và *Quan sát hỗn tạp* phình **`9,60×`** (`5,42% → 52,00%`) | Giữ ***Tỷ hòa* (`50/73 = 68,49%`, `p thô = 0,008936`)** và ***khắc nội bộ đại vận* (`173` câu đầu: `52,54% vs 68,42%`, `p thô = 0,047077`)** ở nhóm giả thuyết mở chờ kiểm chéo ngoài *TTT* | Dọa người xem trước nhãn *«Thương quan kiến Quan»* hay *«Quan sát hỗn tạp»* khi đếm cả *Tàng Can* — thực tế **`> 52%`** toàn bộ lá số mang nhãn đó, và trên *TTT* cả hai đều vô hiệu (`p = 0,167–1,000`) |
| Trên `60` Hoa Giáp, cả `5` kiểu *Can–Chi Đại vận* chia đều **`12/60 = 20,00%`**; riêng *Cái đầu* (`p hiệu chỉnh = 0,909754`) và *Tiết cước* (`p hiệu chỉnh = 0,097696`) đều **không vượt `hiệu chỉnh đa giả thuyết`**; **`0/16`** phép thử `TN84` đạt `p < 0,05` | Chờ kiểm định bổ sung trên cổ thư ngoài Nhậm Thiết Tiều (đặc biệt nhánh `tqgq` không *Tài* hiện mới có `14` dòng / `8` lá đầu) | Phán *«vận Cái đầu chắc giảm nửa cát lợi»* hay *«Dụng thần thấu can luôn tốt hơn»* (`50,70% vs 53,22%`, `p = 0,681836`) |


# Chương 39 — Kiểm Toán Cách Cục, Thai Nguyên · Cung Mệnh & Đối Chiếu Tòng Cách

> **Chặng 157 (`TN85–TN86`)** · Kiểm toán toàn bộ **`518.400` bộ Bát Tự hợp lệ** (chuẩn *Ngũ Hổ Độn* và *Ngũ Thử Độn*) trên hai đường ống cốt lõi đang chạy sống cho mọi lá số: **(1)** phân loại *Thập Cách* phổ thông và cách đặc biệt (*Hoá khí*, *Chuyên vượng*, *Tòng*), đối chiếu chéo với bộ định tuyến *Tòng Cách*; **(2)** nạp âm, *Thai nguyên* và *Cung mệnh* so với ước lượng `3.000` lá trong bảng tham chiếu hiện hành. Kèm kiểm định trên trọn **`386` dòng (`219` câu đầu)** *Trích Thiên Tủy* và **`61` lá** *học giả hiện đại* · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN85` — Kiểm toán *Cách cục* và độ lệch giữa hai bộ nhận diện cách đặc biệt

### 1.1. Phân bố chính xác `10` cách phổ thông trên **`518.400` bộ hợp lệ**

| Cách cục phổ thông | Số lá số | Tỷ lệ |
|---|---:|---:|
| *Chính Quan cách* | `58.032` | `11,19%` |
| *Thất Sát cách* | `57.852` | `11,16%` |
| *Chính Tài cách* | `54.324` | `10,48%` |
| *Thiên Tài cách* | `54.324` | `10,48%` |
| *Thực Thần cách* | `53.424` | `10,31%` |
| *Thương Quan cách* | `52.884` | `10,20%` |
| *Chính Ấn cách* | `50.760` | `9,79%` |
| *Thiên Ấn cách* | `50.400` | `9,72%` |
| *Kiến Lộc cách* | `43.200` | `8,33%` |
| *Kình Dương cách* | `43.200` | `8,33%` |

- Hai cách đặc thù *Kiến Lộc* và *Kình Dương* đúng tuyệt đối **`1/12` (`43.200` bộ = `8,33%`)** mỗi loại; `8` cách còn lại **không chia đều** (*Chính Quan* cao hơn *Thiên Ấn* **`1,47` điểm `%`**, tương đương `7.632` bộ, trong khi *Chính Tài* và *Thiên Tài* cân nhau tuyệt đối `54.324` bộ).
- **Gần một nửa toàn bộ lá số chạm quy ước do máy tự chọn (`243.468 / 518.400 = 46,97%`):**
  - Không có nhân nguyên nào thấu can (*«nếu không thấu thì tùy đó mà chọn»*): **`211.644` bộ (`40,83%`)**.
  - Có từ `2` nhân nguyên cùng lộ lên can (sách không nói chọn cái nào trước): **`31.824` bộ (`6,14%`)**, gồm `30.960` bộ lộ thêm `1` can (`5,97%`) và `864` bộ lộ thêm `2` can (`0,17%`).

### 1.2. Phát hiện lớn: hai bộ nhận diện cách đặc biệt gần như **không trùng nhau (`Jaccard = 0,0483`)**

| Phép đo | Số lá số (`518.400` bộ) | Tỷ lệ | Chi tiết theo nhóm |
|---|---:|---:|---|
| Bộ *Cách cục* theo *học giả hiện đại* | **`40.821`** | **`7,87%`** | *Tòng*: `16.728` (`3,23%`) · *Hoá khí*: `16.359` (`3,16%`) · *Chuyên vượng*: `7.734` (`1,49%`) |
| Bộ định tuyến *Tòng Cách* theo *Trích Thiên Tủy* | **`8.965`** | **`1,73%`** | *Tòng Cường*: `4.130` (`0,80%`) · *Tòng Vượng*: `2.524` (`0,49%`) · *Tòng Tài*: `1.199` (`0,23%`) · *Tòng Sát*: `1.112` (`0,21%`) |
| Trùng cả hai bộ | **`2.296`** | **`0,44%`** | Hợp hai bộ: **`47.490` bộ (`9,16%`)** → **`Jaccard = 0,0483` (`4,83%`)** |
| Chỉ bộ đối chiếu hiện đại nhận | `38.525` | `7,43%` | Tổng `40.821` ca gấp **`4,55×`** bộ *Trích Thiên Tủy* |
| Chỉ bộ *Trích Thiên Tủy* nhận | `6.669` | `1,29%` | Trong đó `3.315` *Tòng Cường* và `2.017` *Tòng Vượng* bị bộ kia xếp là *cách thường* |

- **Đối chiếu khớp tuyệt đối với Chuyên khảo 36:** bộ định tuyến *Tòng Cách* cho đúng **`8.965` bộ** (`4.130 + 2.524 + 1.199 + 1.112`), khớp `100%` tới từng lá đơn lẻ; khẳng định tương đương `586/586` trên `200` bộ phân tầng và trọn `386` dòng *Trích Thiên Tủy*.
- **Điểm đứt gãy rõ nhất giữa hai trường phái:** nhóm *Tòng* của *học giả hiện đại* (`16.728` bộ) **giao đúng `0` bộ** với cả *Tòng Vượng* (`2.524`) lẫn *Tòng Cường* (`4.130`), vì hai nhánh sau gọi lá cực vượng là *Tòng* trong khi *học giả hiện đại* tách riêng sang *Chuyên vượng* (`7.734`) hoặc để ở *cách thường*.
- Trong `13` tên cách đặc biệt của *học giả hiện đại*, phổ biến nhất là *Cách tòng tài* (`8.538 = 1,65%`) và *Cách hoá thổ* (`4.980 = 0,96%`); hiếm nhất là *Cách gia tường* (`1.174 = 0,23%`) và *Cách viêm thượng* (`1.460 = 0,28%`).
- **Trên `61` lá *học giả hiện đại*:** bộ đối chiếu hiện đại gắn `5` lá (`2` *Hoá*, `2` *Tòng*, `1` *Chuyên vượng*), bộ *Tòng Cách* gắn `3` lá (`2` *Tòng Cường*, `1` *Tòng Vượng*), **độ trùng đúng `0/8` (`0,00%`)**!
- **Trên `219` câu đầu *Trích Thiên Tủy*:** `25` lá chỉ bộ đối chiếu hiện đại nhận, `10` lá chỉ bộ *Tòng Cách* nhận, `7` lá cả hai cùng nhận (`Jaccard = 7/42 = 0,1667`).

### 1.3. Kiểm định trên `386` dòng & `219` câu đầu *Trích Thiên Tủy* (`0/20` cờ đạt `p < 0,05`)

| Biến kiểm định | `386` dòng (tốt nhóm `1` vs `0`) | `Fisher p` | `219` câu đầu (tốt nhóm `1` vs `0`) | `Fisher p` |
|---|---:|---:|---:|---:|
| Có nhân nguyên thấu can (`thau`) | `135/267` (`50,56%`) vs `65/119` (`54,62%`) | `0,508491` | `88/151` (`58,28%`) vs `43/68` (`63,24%`) | `0,552270` |
| Nhiều nhân nguyên cùng lộ (`cùng lộ`) | `10/23` (`43,48%`) vs `190/363` (`52,34%`) | `0,519663` | `7/15` (`46,67%`) vs `124/204` (`60,78%`) | `0,290251` |
| Cách đặc biệt (*học giả hiện đại*) | `30/64` (`46,88%`) vs `170/322` (`52,80%`) | `0,413297` | `19/32` (`59,38%`) vs `112/187` (`59,89%`) | `1,000000` |
| Bộ định tuyến *Tòng Cách* | `19/38` (`50,00%`) vs `181/348` (`52,01%`) | `0,865174` | `11/17` (`64,71%`) vs `120/202` (`59,41%`) | `0,799119` |
| Cả hai bộ cùng nhận cách đặc biệt | `10/20` (`50,00%`) vs `190/366` (`51,91%`) | `1,000000` | `4/7` (`57,14%`) vs `127/212` (`59,91%`) | `1,000000` |
| *Thai nguyên* sinh *Mệnh* năm | `41/79` (`51,90%`) vs `159/307` (`51,79%`) | `1,000000` | `28/48` (`58,33%`) vs `103/171` (`60,23%`) | `0,868222` |
| *Thai nguyên* khắc *Mệnh* năm | `44/83` (`53,01%`) vs `156/303` (`51,49%`) | `0,901402` | `30/49` (`61,22%`) vs `101/170` (`59,41%`) | `0,869725` |
| *Thai nguyên* gặp quý nhân (gộp) | `69/140` (`49,29%`) vs `131/246` (`53,25%`) | `0,460515` | `43/78` (`55,13%`) vs `88/141` (`62,41%`) | `0,315831` |
| *Thai nguyên* quý nhân (tứ trụ thiếu) | `34/66` (`51,52%`) vs `166/320` (`51,88%`) | `1,000000` | `21/32` (`65,62%`) vs `110/187` (`58,82%`) | `0,560028` |
| *Cung mệnh* xung một chi tứ trụ | `48/95` (`50,53%`) vs `152/291` (`52,23%`) | `0,813516` | `33/52` (`63,46%`) vs `98/167` (`58,68%`) | `0,627730` |

Kiểm định `χ²` theo `8` nhóm cách cục phổ thông (*Ấn*, *Lộc*, *Nhận*, *Quan*, *Sát*, *Tài*, *Thực*, *Thương*) cũng hoàn toàn phẳng: **`p = 0,244232`** trên `386` dòng (`37,50%–60,61%`) và **`p = 0,933787`** trên `219` câu đầu (`51,72%–66,67%`).

---

## 2. Kết quả `TN86` — Tỷ lệ nền chính xác `518.400` bộ cho *Thai nguyên* & *Cung mệnh*

| Câu sách điều kiện | Đếm chính xác (`518.400` bộ) | Tỷ lệ chính xác | Ước lượng `3.000` lá trong mã | Sai lệch |
|---|---:|---:|---:|---:|
| *Thai nguyên* sinh *Mệnh* năm | `110.880` | **`21,39%`** | `21,8%` | `−0,41` điểm `%` |
| *Thai nguyên* khắc *Mệnh* năm | `103.680` | **`20,00%`** | `19,3%` | `+0,70` điểm `%` |
| *Thai nguyên* gặp quý nhân (tất cả) | `155.520` | **`30,00%`** | `29,8%` | `+0,20` điểm `%` |
| — trong đó *tứ trụ thực sự không có* | `50.672` | **`9,77%`** | *(chưa tách riêng)* | `20,23%` đã có sẵn |
| *Cung mệnh* xung một chi tứ trụ | `155.400` | **`29,98%`** | `31,3%` | `−1,32` điểm `%` |

- **Định lý phân rã `720` cặp `(năm × tháng)` nạp âm:** ba nhánh *Thai nguyên khắc Mệnh*, *Mệnh khắc Thai nguyên* và *tỷ hòa* đều bằng đúng **`144/720` (`20,00%`)**. Riêng cặp sinh lệch đúng `±10` ô: *Thai nguyên* sinh *Mệnh* chiếm **`154/720` (`21,39%`)**, còn *Mệnh* sinh *Thai nguyên* chiếm **`134/720` (`18,61%`)** do bước nhảy của phép lấy *Thai nguyên* trên vòng `60` Hoa Giáp (`30` cặp nạp âm).
- **Đối xứng tuyệt đối của `12` *Cung mệnh*:** cả `12` chi (*Tý* đến *Hợi*) đều nhận đúng **`43.200 / 518.400` bộ (`8,33% = 1/12`)**.
- **Lưu ý hiển thị quan trọng:** câu *«trong Tứ trụ không có quý nhân nhưng địa chi thai nguyên gặp quý nhân»* thực chất chỉ đúng cho **`9,77%`** lá số (`50.672` bộ); `20,23%` lá còn lại đã có sẵn *Thiên Ất Quý Nhân* trong bốn trụ nên nếu gộp chung hiện `30,00%` (mã đang ghi `29,8%`) sẽ phóng đại gấp **`3,07×`** tỷ lệ ca đúng nghĩa câu sách.

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| Trên **`518.400` bộ**, hai bộ nhận diện cách đặc biệt đang chạy sống chỉ đạt **`Jaccard = 0,0483`** (`2.296 / 47.490`); trên `61` lá *học giả hiện đại* độ trùng là **`0/8`**. | Nên ghi rõ nguồn trường phái bên cạnh nhãn cách đặc biệt trên giao diện để người xem không ngạc nhiên khi hai mục cùng trang gọi khác nhau. | Coi *«cách đặc biệt»* là một khái niệm duy nhất thống nhất giữa các sách — thực tế *học giả hiện đại* nhận `7,87%` còn định tuyến *Trích Thiên Tủy* nhận `1,73%`. |
| **`46,97%`** lá số (`243.468/518.400`) rơi vào chỗ sách để ngỏ (*không thấu* `40,83%` + *cùng lộ* `6,14%`); **`0/20`** phép cờ và **`0/2`** phép `χ²` nhóm cách đạt `p < 0,05` trên *Trích Thiên Tủy*. | Cập nhật `4` hằng tỷ lệ ước lượng `3.000` lá trong mô-đun nạp âm · cung mệnh sang số chính xác `518.400` bộ và tách rõ `9,77%` vs `30,00%`. | Đọc con số `29,8%` của quý nhân *Thai nguyên* như thể `29,8%` lá số đều thiếu quý nhân trong bốn trụ — thực tế chỉ **`9,77%`** thỏa cả hai vế. |


# Chương 40 — Kiểm Toán Bệnh–Thuốc (518.400 Bộ) & Giải Tích Điểm Nền Hợp Hôn

> **Chặng 160 (`TN87–TN88`)** · Hoàn tất cột mốc **40 chuyên khảo** nghiên cứu thực chứng Bát Tự: **(1)** kiểm toán toàn bộ **`518.400` bộ Bát Tự hợp lệ** (chuẩn *Ngũ Hổ Độn* và *Ngũ Thử Độn*) cho bộ dò *Bệnh–Thuốc* (*Trích Thiên Tủy* chương 18: *«Hữu bệnh phương vi quý»*), đối chiếu trên **`386` dòng (`219` câu đầu)** *Trích Thiên Tủy*; **(2)** giải tích chính xác `3` tầng tĩnh của bộ chấm *Hợp Hôn* (`3.600` cặp *Nạp Âm* năm, `100` cặp *Can ngày*, `144` cặp *Chi ngày*) để giải thích bằng đại số độ lệch dương của thang điểm · **0 dữ liệu cá nhân** · **0 mô hình ngôn ngữ trả phí**.

---

## 1. Kết quả `TN87` — Kiểm toán *Bệnh–Thuốc* trên **`518.400` bộ** & **`386` / `219` dòng**

### 1.1. Tỷ lệ nền chính xác `4` mức đánh giá & `5` loại bệnh

| Mức đánh giá *Bệnh–Thuốc* | Số lá số (`518.400` bộ) | Tỷ lệ |
|---|---:|---:|
| *Khó đoán* (không bệnh, không thuốc) | **`357.902`** | **`69,04%`** |
| *Quý* (có bệnh và đủ thuốc) | `117.477` | `22,66%` |
| *Rất hung* (chưa đủ thuốc) | `42.082` | `8,12%` |
| *Trung bình* (có bệnh đủ thuốc nhiều hơn thiếu) | `939` | `0,18%` |

Phân bố số bệnh trên mỗi lá: `0` bệnh **`357.902` (`69,04%`)** · `1` bệnh `135.980` (`26,23%`) · `2` bệnh `20.718` (`4,00%`) · `3` bệnh `3.800` (`0,73%`).

| Loại bệnh cấu trúc | Số lá số (`518.400` bộ) | Tỷ lệ | Đã có thuốc (trên số ca mắc) |
|---|---:|---:|---:|
| *Nguyên lưu tắc mạch* | **`119.575`** | **`23,07%`** | `99.523` (`83,23%`) |
| *Hư phù* (nhật chủ không gốc) | `45.915` | `8,86%` | `32.241` (`70,22%`) |
| *Tài nhiều khắc Ấn* | `9.693` | `1,87%` | `3.500` (`36,11%`) |
| *Quan Sát vượng + Ấn vô lực* | `8.255` | `1,59%` | `5.132` (`62,17%`) |
| *Tỷ Kiếp đoạt Tài* | `5.378` | `1,04%` | `1.126` (`20,94%`) |

### 1.2. Kiểm định trên `386` dòng & `219` câu đầu *Trích Thiên Tủy* (`0/10` bệnh đạt `p < 0,05`)

| Mức đánh giá | `386` dòng (tốt / tổng) | Tỷ lệ tốt | `219` câu đầu (tốt / tổng) | Tỷ lệ tốt |
|---|---:|---:|---:|---:|
| *Quý* (đủ thuốc) | `45/88` | `51,14%` | **`26/51`** | **`50,98%`** |
| *Trung bình* | `2/3` | `66,67%` | `1/1` | `100,00%` |
| *Khó đoán* (không bệnh) | `137/262` | `52,29%` | `91/149` | `61,07%` |
| *Rất hung* (chưa thuốc) | `16/33` | `48,48%` | **`13/18`** | **`72,22%`** |
| Kiểm định `χ² 4` mức | — | `p = 0,929403` | — | `p = 0,310667` |
| *Quý* so với phần còn lại (`Fisher`) | `−0,88` điểm `%` | `p = 0,903865` | `−11,52` điểm `%` | `p = 0,146578` |

- Không có bất kỳ loại bệnh đơn lẻ nào đạt `p < 0,05` trên cả `386` dòng lẫn `219` câu đầu: *Hư phù* (`58,82%`, `p = 0,473192` / `70,59%`, `p = 0,443771`), *Nguyên lưu tắc mạch* (`47,25%`, `p = 0,338751` / `54,72%`, `p = 0,422808`), *Quan Sát vượng + Ấn vô lực* (`72,73%`, `p = 0,223263` / `83,33%`, `p = 0,405377`), *Tài nhiều khắc Ấn* (`1/1 = 100,00%`, `p = 1,000000`), *Tỷ Kiếp đoạt Tài* (`55,56%`, `p = 1,000000` / `60,00%`, `p = 1,000000`).
- **Đáng chú ý:** ở `219` câu đầu, nhóm mang nhãn *«quý»* (`50,98%`) thậm chí còn thấp hơn cả *«khó đoán»* (`61,07%`) lẫn *«rất hung»* (`72,22%`) — chưa có bằng chứng cho thấy quy tắc chấm `quý / rất hung` hiện tại phân biệt được vận tốt theo Nhậm Thiết Tiều.

---

## 2. Kết quả `TN88` — Giải tích chính xác `3` tầng tĩnh của bộ chấm *Hợp Hôn*

| Tầng chấm điểm | Không gian đầy đủ | Phân bố chính xác | Trọng số điểm | Kỳ vọng đóng góp |
|---|---:|---|---:|---:|
| *Nạp Âm* trụ năm | `3.600` (`60 × 60`) | *Lành* `1.440` (`40,00%`) · *Trung* `720` (`20,00%`) · *Căng* `1.440` (`40,00%`) | `+2 / 0 / −1` | **`+0,40`** |
| *Can ngày* (*Nhật chủ*) | `100` (`10 × 10`) | *Hợp can* `10` (`10,00%`) · *Lành* `40` (`40,00%`) · *Trung* `20` (`20,00%`) · *Căng* `30` (`30,00%`) | `+3 / +1 / 0 / −1` | **`+0,40`** |
| *Cung phối* (chi ngày) | `144` (`12 × 12`) | `+2`: `34` (`23,61%`) · `0`: `82` (`56,94%`) · `−2`: `22` (`15,28%`) · `−4`: `6` (`4,17%`) | `±2` mỗi quan hệ | **`0,00`** |
| **Tổng `3` tầng tĩnh** | — | Chưa tính `3` tầng động cộng **không âm `[0, +4]`** *(nam–nữ; cùng giới `[0, +2]`)* | — | **`+0,80`** |

- **Hệ quả đại số đẹp mắt:** riêng tầng *Cung phối* cân bằng tuyệt đối (`(34 × 2 − 22 × 2 − 6 × 4) / 144 = 0/144 = 0,00`). Độ lệch dương bắt nguồn từ việc *Nạp Âm* thưởng `+2` nhưng chỉ phạt `−1` (`+0,40`), *Ngũ hợp can* kéo `10` cặp từ *Căng* sang `+3` (`+0,40`), cộng thêm `3` tầng động (*bổ khuyết ngũ hành*, *chung dụng thần*, *khớp sao vợ/chồng*) chỉ nhận giá trị từ `0` đến `+4` với cặp nam–nữ (và `0` đến `+2` với cặp cùng giới do không chấm *khớp sao vợ/chồng*) — lý giải trọn vẹn vì sao hơn một nửa cặp ngẫu nhiên đạt *«thuận»* hoặc *«rất thuận»*.

---

## 3. Bảng phân loại 3 cột

| Đã chứng minh chắc chắn | Giả thuyết mở / việc tiếp theo | Mê lầm / điểm cần tránh |
|---|---|---|
| **`69,04%`** toàn bộ lá số (`357.902/518.400`) rơi vào mức *khó đoán*; **`0/10`** phép từng bệnh và **`0/2`** phép `χ²` mức đánh giá đạt `p < 0,05` trên *Trích Thiên Tủy*. | Ghi chú ngắn tỷ lệ nền `69,04%` / `22,66%` / `8,12%` cạnh nhãn *Bệnh–Thuốc* nếu mục này hiển thị trực tiếp cho người đọc. | Hiểu nhãn *«quý»* (`22,66%`) như bảo chứng vận tốt hay nhãn *«rất hung»* (`8,12%`) như điềm xấu — trên `219` câu đầu *TTT*, `rất hung` thậm chí đạt `72,22%` còn `quý` chỉ `50,98%`. |
| Ba tầng tĩnh của bộ chấm *Hợp Hôn* có kỳ vọng đúng **`+0,80`** (`+0,40` + `+0,40` + `0,00`), chưa tính dải cộng **`[0, +4]`** *(nam–nữ)* hay **`[0, +2]`** *(cùng giới)* từ `3` tầng động. | Nên giữ nguyên chú thích tỷ lệ nền ngay trong kết quả *Hợp Hôn* để chống ảo giác *«hợp hiếm»*. | Coi điểm *«thuận / rất thuận»* ở phép so `2` lá số là dấu hiệu hiếm gặp — cấu trúc thang điểm tự động đẩy kỳ vọng lên trên mốc `0`. |



*Hoàn tất biên mục thực chứng — Viện Bát Tự Thực Chứng · YI-Chronos (12/2026).*

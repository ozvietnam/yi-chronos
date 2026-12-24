# Rà soát trang Tứ Trụ theo sách — 24/12/2026

CEO giao: *"rà soát sách vở, thư viện, làm thật kỹ kết quả trang tứ trụ giúp anh nhé."*

Nhánh `fix/tu-tru-ra-soat-theo-sach`, PR #121. Quyết định: [ADR-0037](../decisions/0037-tu-tru-chi-con-loi-sach-co-so-trang.md).

## 1. Kết luận ngắn

Trước đợt này, trang Tứ Trụ tính sai một phần lá số và luận gần như hoàn toàn bằng lời máy tự đặt. Sau đợt này:

- **Lá số tính theo đúng giờ giao tiết** (giờ mặt trời bước sang tiết mới), không theo ngày.
- **Mọi lời luận trên trang là câu chép nguyên từ sách**, có số trang, chỉ hiện khi lá có đúng điều kiện câu ấy nêu.
- **Mỗi câu kèm tỉ lệ**: bao nhiêu phần trăm lá số cũng có dấu hiệu đó. Câu khớp với hơn một phần ba số lá xếp riêng.
- **Không còn điểm số, nhãn "thuận / thử thách"**, không còn chữ tiếng Anh, không còn lời xưng hô "anh".
- **Khối Hà Lạc trên cùng trang lập quẻ đúng phép của sách** (đợt hai, mục 2b): trước đó hơn một phần ba số lá ra sai quẻ
  Tiên thiên, gần hết số lá ra sai tuổi các đại vận.
- **Có mục Lục thân** với câu sách của bốn chương cha mẹ, tổ nghiệp, anh chị em, con cái (mục 2c, 2d).
- **Lá số có thêm nạp âm, thai nguyên, cung mệnh**; khối Hà Lạc có quẻ năm, quẻ tháng; chỗ sách khác nói khác được bày
  cạnh kết quả của sách làm chuẩn (đợt ba, mục 2d).
- **Mục chọn ngày ở cuối trang nay là lịch ngày chép theo sách**: ngày và giờ hoàng đạo, hắc đạo, ngày sách dặn tuổi ấy tránh,
  kèm số trang; bỏ điểm số, cờ «xuất sắc», «cấm tuyệt đối» và bảng hoàng đạo sai của máy cũ (đợt bốn, mục 2e).
- **Kết luận vượng nhược và dụng thần nay được so với 40 lá sách tự luận** (tr. 397–431). Máy không trùng hết với sách, và trang
  nói rõ điều đó: chừng một phần ba số lá được báo «nên đọc hai cách», kèm dụng thần của cách đọc thứ hai (đợt năm, mục 2f).
- **Sửa một câu dẫn sai ý sách** về đại vận: trang từng dẫn «thiên can quản năm năm đầu, địa chi quản năm năm sau» như lời dạy của
  sách, trong khi ngay đoạn sau tác giả bác thuyết ấy (đợt tám, mục 2i).
- **Dụng thần không còn là hành vắng mặt khi sách có bậc thay thế** (sửa ở chừng 6% số lá); máy được đo thêm trên 120 lượt lá của một
  nhà khác, và có thêm mục «Mười thần ở từng trụ» (đợt chín, mục 2j).
- **Có khối «Các sách gặp nhau và nói khác nhau ở đâu»**, xét trên chính lá đang xem (đợt mười, mục 2k).
- **Có thêm bước «dụng thần có lực không»**, xét vận và năm có bị một chữ trong lá chặn lại không, và can với chi trong một vận; lá nữ đã được
  đọc trọn trên trang thật (đợt mười một, mục 2l).
- **Bài luận có thêm mục Tính cách** với 38 câu của chương 22 (đợt năm, mục 2f).

Sách làm chuẩn cho Tứ Trụ: Thiệu Vĩ Hoa, Trần Viên, «Dự đoán theo Tứ trụ» (Nguyễn Văn Mậu dịch, NXB Văn hoá Thông tin, tái bản lần 4),
681 trang. Sách làm chuẩn cho Hà Lạc: Xuân Cang, «Tám chữ Hà Lạc và quỹ đạo đời người», 608 trang. Cả hai đã có bản chữ theo
trang trong thư viện; chỗ bản chữ lộn cột (bảng 13 của Hà Lạc) em mở ảnh trang mà chép.

## 2. Đã sửa gì

| Phần | Trước | Sau | Trang sách |
|---|---|---|---|
| Trụ tháng, trụ năm | đổi theo cả **ngày** giao tiết: sai 1,64% trụ tháng, 0,14% trụ năm (đo 20.000 ngày sinh) | đổi đúng **giờ** giao tiết | 268–269 |
| Tuổi khởi vận | công thức coi mặt trời chạy đều: 63% lá lệch, hơn 7% lệch 8–9 tuổi | đếm ngày tới tiết thật, ba ngày một tuổi | 274–279 |
| Tiểu vận | "nam khởi Tỵ, nữ khởi Thân", không khớp phép nào của sách | khởi từ trụ giờ | 279 |
| Thần sát | bảng không ghi nguồn; một số sao tra thiếu chỗ, vài bảng sai | 39 sao, mỗi sao một dòng trong sổ có trang và lời sách; gỡ 9 sao sách không dạy, thêm 20 sao sách có dạy | 294–326 |
| Vượng suy | đếm số chữ, tự đặt trọng số | phép chấm 360 độ của sách, mốc 40% | 331–355 |
| Cách cục | luật tự đặt | bảng 119 ô "ngày … sinh tháng …"; cách đặc biệt theo điều kiện sách, 39 lá ví dụ của sách đều nhận đúng | 356–376 |
| Dụng thần | suy từ hành thiếu | sổ cách × vượng nhược × nhóm nhiều, có bậc "không có thì lấy" | 376–398 |
| Bài luận chính | lời máy đặt, chữ Anh (Support, Drain, Confidence), món ăn theo hành | 74 câu sách về ngũ hành, mười thần, tổ hợp mười thần | 24–27, 52, 83–95, 284 |
| Hôn nhân | "điểm cấu hình", nhãn THUẬN / THỬ THÁCH, "Main star" | cung phối hôn, sao vợ, sao chồng; 45 câu của chương 15 | 462–479 |
| Sự nghiệp | bảng "cách cục → nghề" tự đặt | nghề và phương theo hành của dụng thần, đúng cách sách làm ở các ví dụ chương 23; 12 câu chương 19 | 26, 83–88, 531–545 |
| Tài vận | "6 pattern kinh điển", chiến lược, điểm từng đại vận | tài đứng ở đâu, nhật chủ vượng nhược so với tài; 25 câu chương 18 | 519–531 |
| Sức khỏe | thực đơn, nếp sinh hoạt theo hành, dẫn «Hoàng Đế Nội Kinh» không trang | số độ năm hành và tạng phủ sách xếp; 13 câu chương 21 | 27, 557–561 |
| Lưu niên | nhãn THUẬN / THỬ THÁCH, "năm có biến động (di chuyển, chia tay, khởi nghiệp)" | hành của năm so với dụng thần; 9 dấu hiệu «năm hạn» sách kê | 382, 652–653, 657 |
| Lục thân (không nằm trên trang, cùng bộ máy) | "cha có thể mất sớm", "scandal", "kẻ khác cướp" | chỉ kê sao, cung theo câu sách và vị trí trong lá; không luận | 433, 454, 463–464, 501–502 |
| Vòng trường sinh | điểm −4..+4 và "tổng điểm sức sống" | tên giai đoạn, thứ tự mười hai giai đoạn | 34 |
| Ô ghi chú cuối trang | một câu trong ngoặc kép gán cho Thiệu Vĩ Hoa mà sách không có | câu thật của sách | 24 |

## 2b. Đợt hai: khối Hà Lạc trên trang Tứ Trụ

Em chép mười một cấu trúc Hà Lạc mà sách làm sẵn (Hoàng Hoa Cúc tr. 40; Tản Đà, Tô Hoài, Nguyên Ngọc, Trần Đăng Khoa, Trần Nhuận
Minh, Nguyễn Thị Thu Huệ, Nguyễn Hiến Lê, Đoàn Thị Lam Luyến, Văn Tâm, Xuân Cang, tr. 451–583) rồi cho máy lập lại. Máy cũ
không ra đủ mười một cấu trúc ấy. Dò từng bước thì thấy sáu chỗ làm khác sách:

| Bước | Máy cũ | Sách | Trang |
|---|---|---|---|
| Rút trị số thành mã số | trừ nhiều lần rồi lấy số hàng đơn vị, nên 10, 20 thành số 0; khác sách ở 26,8% số lá, và 36,3% số lá rơi vào quẻ "dự phòng" (đo 2.000 lá) | trừ 25 (trị số Dương) hoặc 30 (trị số Âm) **một lần**; bội số của mười lấy số chục; còn lại lấy số lẻ | 31–32 |
| Mã số 5 | lấy tạm một quẻ, ghi "đánh giá thấp tin cậy" | Luật Tam nguyên: tuỳ sinh vào nguyên nào, nam hay nữ, tuổi âm hay dương | 29, 32 |
| Hào nguyên đường | đếm lệch khi quẻ có bốn, năm hào cùng tính; quẻ Thuần Càn, Thuần Khôn không theo bảng | đếm như tr. 33–34; hai quẻ thuần tra bảng 13 | 33–36 |
| Nguyên đường Hậu thiên | đếm lại từ đầu trên quẻ mới | chính hào ấy đổi âm dương rồi đi theo quẻ đơn của nó sang quẻ mới | 36 |
| Hóa công | xét theo tháng dương lịch | xét theo tiết khí (Đông chí, Xuân phân, Hạ chí, Thu phân) | 37 |
| Địa nguyên khí | chi Thân ứng quẻ Đoài | chi Thân ứng quẻ Khôn | 38 |

Thêm một chỗ về tuổi: sách đếm **năm sinh là tuổi 1** (đại vận đầu của người sinh 1955 ghi "01–06 tuổi", ứng 1955–1960; tr. 40, 43).
Năm nơi trong hệ thống (cổng luận Hà Lạc, trang Chân dung, báo cáo miễn phí, bản in, bảng cho hội đồng) mỗi nơi tính tuổi một
kiểu; nay gọi chung một hàm `tuoi_ha_lac`.

**Đo trên 1.500 lá, bản cũ so với bản mới:** quẻ Tiên thiên đổi ở 35,0% số lá; hào nguyên đường Tiên thiên 46,8%; quẻ Hậu thiên
53,7%; hào nguyên đường Hậu thiên 91,5%; có hay không có Hóa công 31,0%; tuổi của mười hai đại vận 98,7%. Sau khi sửa, cả mười
một cấu trúc của sách ra đúng bốn quẻ (Tiên thiên, hỗ, Hậu thiên, hỗ); hai lá lập trọn từ ngày giờ sinh (Hoàng Hoa Cúc, Tô Hoài)
ra đúng cả tuổi từng đại vận sách in.

**Lời trên khối Hà Lạc:**

- Giữ, có câu sách kèm trang: Hóa công, Thiên nguyên khí, Địa nguyên khí (tr. 37–38), quẻ hỗ (tr. 36), đại vận (tr. 39). Câu về
  Hóa công, Nguyên khí chỉ hiện khi lá có tín hiệu ấy, kèm tỉ lệ: 63% số lá có Hóa công, 59% có Thiên nguyên khí, 63% có Địa
  nguyên khí, 40% có cả hai, chỉ 8% không có gì. Câu «chủ về sang trọng», «chủ về giàu có» là lời sách, em giữ theo lời CEO dặn
  "sách ghi thì giữ", và để tỉ lệ đứng ngay bên cạnh.
- Gỡ khỏi trang (mã còn giữ):
  - **Chấm điểm "mệnh hợp cách"**: sách có mười tiêu chuẩn (tr. 48–59), máy mới dựng bảy; ba tiêu chuẩn còn ghi "TODO", "chưa có
    lời hào", "thiếu nạp âm" mà trang vẫn hiện "đạt 2/10, mệnh không hợp cách".
  - **"Thời quẻ"**: lời máy tóm sách cho 42 trên 64 quẻ; trong 508 mệnh đề chỉ 80 nằm nguyên trong sách.
  - **"Luận giải sâu"**: lẫn ghi chú nội bộ và lời xưng hô "Anh", cùng một đoạn viết tay cho riêng lá của CEO, hiện cho mọi
    lá có cùng cặp quẻ.
  - Khối so ngũ hành hai quẻ, nhãn chặng đời ("tuổi lập thân", "đỉnh cao sự nghiệp") giống nhau cho mọi lá, câu "moat, Kabala.vn".
- Tệp danh sĩ (`data/seeds/danh_si_ha_lac.json`) có năm chỗ ghi khác sách, đã sửa theo cấu trúc sách in.

**Mục "Soi 4 Sách"** (bộ máy theo Trích Thiên Tủy) gỡ khỏi trang. Đo trên 400 lá: 48% bị xếp "rất hung", 52% "khó đoán", không
có bậc nào khác; vượng nhược của nó khác máy theo sách ở 171 lá; có câu trích ghi "Thiệu Vĩ Hoa, tr. 730" (sách chỉ có 681
trang); có đoạn viết tay cho riêng một lá. Mã còn giữ vì ba máy sức khỏe
đang dùng các phần con của nó; em đã bỏ điểm tự đặt và câu trích giả.

## 2c. Đợt hai: mục Lục thân

Sổ thêm 36 câu: cha mẹ 8 (chương 12, tr. 435–440), anh chị em 6 (chương 14, tr. 459–460), con cái 22 (chương 16, tr. 502–511).
Máy đã dò cả 36 câu nằm nguyên văn trên trang ghi. Trang có mục mới "Lục thân" (cổng có sẵn từ trước nhưng không nơi nào gọi).
Ba ví dụ có lá của chính sách đã chép thành test: "chính ấn lâm trạch mã" (tr. 436), "ngày tháng tương xung" (tr. 460–461),
"tỉ kiếp, kình dương đều có" (tr. 461). Ba câu tr. 507 nói thương quan, thực thần làm khó đường con chỉ hiện cho nam, vì với nữ
thì thực thương chính là sao con (tr. 502). Chương 13 (sản nghiệp ông cha, tr. 447–453) chưa chép.

## 2d. Đợt ba: phần sách dạy mà máy chưa có

| Phần | Làm gì | Kiểm bằng gì | Trang sách |
|---|---|---|---|
| Nạp âm | bảng sáu mươi hoa giáp chép từ **ảnh** trang (bản chữ máy đọc lộn cột), tên gọi giữ theo bản in | cả 60 ô cùng hành với bảng thứ hai trong mã; bốn ví dụ của sách | 260, 264 |
| Thai nguyên | can tháng tiến một, chi tháng tiến ba | hai ví dụ của sách (tháng Canh Tý ra Tân Mão; tháng Canh Dần ra Tân Tỵ) | 290–291 |
| Cung mệnh | Tý là tháng giêng đếm ngược; đặt giờ sinh, đếm thuận tới giờ Mão; can theo phép lấy tháng | ví dụ của sách (giờ Mùi, tháng 11 năm Tân Mùi ra Mậu Tuất) và phép đếm tay cả 144 cặp tháng, giờ | 291 |
| Lời về hai cung | mười hai dòng «xu hướng» của cung mệnh và ba câu có điều kiện (kèm tỉ lệ 19–31%); bốn câu để lại có lý do | dò từng câu trên trang; bản in tr. 290 in lỗi «tưogn xung», sổ ghi «tương xung» | 290–292 |
| Tổ nghiệp của ông cha (chương 13) | 16 câu vào sổ, hiện trong mục Lục thân, kèm câu mở chương của tác giả | bốn lá ví dụ của chương | 448–453 |
| Cổng luận | bảy cổng lập lá bằng một hàm chung, nhận cả nơi sinh; bỏ phép «năm nay trừ năm sinh» ở cổng | lá sinh 12:55 ở Hà Nội ra cùng trụ giờ ở cả tám cổng; quy tắc «6, 54, 66 tuổi» trên mười năm sinh | 652 |
| Vận năm Hà Lạc | mỗi đại vận có đủ quẻ năm (hào âm 6 năm, hào dương 9 năm, tuổi âm và tuổi dương khác nhau ở năm đầu) | ba hình làm sẵn của sách; quy tắc trên 64 quẻ × 6 hào × hai loại tuổi | Xuân Cang 41–44 |
| Vận tháng Hà Lạc | sáu quẻ tháng của năm đang đi, theo quy tắc tác giả ghi là «dự thảo» | ví dụ của sách | Xuân Cang 45–46 |

Một câu của chương 13 em để lại dù tính được: «Can năm đóng ở tử tuyệt, mộ … là tổ tiên suy bại» (tr. 451). Ví dụ 2 tr. 452
xét can năm tại lệnh tháng; xét như thế thì lá ví dụ 4 tr. 449 cũng khớp, mà sách luận lá ấy «ông cha rất giàu».

**Đối chiếu với sách Tứ Trụ khác trong thư viện.** Em so bảng tra của «Dự báo theo Tử Bình» (tr. 65, 95–106) và «Tự xem
vận mệnh theo Tứ trụ» (tr. 65–69, 91–103 của bản in) với bảng máy đang dùng:

- **Giống:** lộc, kình dương, văn xương, dịch mã, đào hoa, phép lấy thai nguyên, cung mệnh (mỗi bảng em so được ở ít nhất
  một trong hai cuốn; chưa so đủ từng bảng ở cả hai). Hai cuốn này chép lại nhiều đoạn
  của Thiệu Vĩ Hoa (cùng ví dụ tháng Canh Tý năm Tân Mùi, cùng câu chữ), nên chỗ giống **không tính là nguồn độc lập**.
  Có một cái lợi: chỗ bản in Thiệu Vĩ Hoa in «Thai nguyên thấy quý (nhâm)», cả hai cuốn kia ghi «quý nhân».
- **Khác:** thiên ất quý nhân của can Canh. Thiệu Vĩ Hoa (tr. 294, theo «Uyên hải tử bình») xếp Canh cùng Tân ở Dần, Ngọ và
  tự ghi «các sách nói khác nhau»; «Dự báo theo Tử Bình» (tr. 95, bảng tr. 106) xếp Canh cùng Giáp, Mậu ở Sửu, Mùi và chỉ
  tra theo can ngày. Lá nào có can Canh ở năm hay ngày (chừng một phần năm số lá) thì trang bày cả hai bên, kèm kết quả
  trên chính lá ấy. Trang vẫn tính theo sách làm chuẩn; máy không phân xử.
- Hai bản «Trích Thiên Tủy» là dòng khác (không dùng thần sát), em chưa đối chiếu phần vượng suy, dụng thần của hai bản ấy.

## 2e. Đợt bốn: mở trang thật bằng một tài khoản thử

Em dựng trang trên máy dev với một kho người dùng tạm, đăng ký một tài khoản thử (nữ, sinh 15/3/1990, 8 giờ 20), mở hết tám
mục gập của trang Tứ Trụ và đọc trọn trang, chừng 42 nghìn chữ. Các khối của ba đợt trước hiện đúng; em dò tay chín quẻ năm,
sáu quẻ tháng Hà Lạc và phép tính tuổi khởi vận trên chính lá ấy, đều khớp phép của sách. Đọc cả trang thì thấy thêm:

| Thấy trên trang | Sửa |
|---|---|
| Dòng đại vận in mã máy `(tiet_khi_3day_rule)` | Bỏ mã; ghi «lúc sinh cách tiết … mấy ngày», «tính kỹ: mấy tuổi mấy tháng mấy ngày, vào vận từ ngày …» |
| Dưới bốn trụ ghi «0–15 tuổi», «16–30 tuổi», «31–45 tuổi», «46+ tuổi», không có nguồn | Thay bằng lời sách tr. 149 (trụ năm: tổ tiên, cha mẹ, thời niên thiếu; trụ tháng: anh chị em, trung niên; trụ ngày: mình, chi ngày là vợ chồng; trụ giờ: con cái, tuổi già), kèm phép cổ tr. 454; dòng nguồn hiện ngay dưới bảng |
| Tóm tắt tháng trong mục lưu niên gọi tháng bằng một chữ chi và cắt còn bốn tháng | Ghi «tháng 3 (Canh Thìn)», đủ các tháng |
| Câu sách thuộc loại «xếp mọi lá vào từng nhóm» không ghi tỉ lệ | Ghi «khoảng X% lá số ở cùng nhóm với lá này» |
| Câu «đại biểu» của mười thần thiếu số trang | Thêm số trang |
| Hà Lạc ghi «Tuổi 37» không nói tuổi ta hay tuổi tây | Ghi rõ tuổi ta |
| Một câu luận ẩn dùng tên trụ bằng mã | Dùng tên tiếng Việt |

Có test giao diện mới: chữ hiện trên trang không được chứa mã máy dạng `chu_thuong_co_gach_duoi`.

**Mục «Chọn ngày cho việc lớn» ở cuối trang.** Mục này chưa đợt nào soát. Nó chấm điểm từng ngày rồi gắn cờ «xuất sắc»,
«cấm tuyệt đối»; điểm, trọng số theo loại việc, «tam sát theo mùa», điểm cộng cho hướng cửa, khu vực sống, ngày cuối tuần, giờ
gợi ý đều do máy đặt. Bảng hoàng đạo của nó sai hai chi mỗi tháng: tháng Giêng ghi Hợi là hoàng đạo, Thìn là hắc đạo, trong
khi sách ghi Thìn là Kim quỹ (hoàng đạo), Hợi là Câu trần (hắc đạo). Em dựng lại theo sách có trong thư viện, «Chọn việc
theo lịch âm» (bộ «Văn hoá thời gian phương Đông», Nguyễn Văn Chính hiệu đính, 198 trang):

- **Thần của ngày** tra theo tháng âm lịch (tr. 39–40: «Tháng Giêng và tháng Bảy: khởi ngày Tý là ngày Thanh long.»), đi thuận
  mười hai thần theo thứ tự sách kê (tr. 38). **Giờ hoàng đạo** tra theo chi ngày (tr. 38).
- **Lời sách về từng thần** (tr. 36–38) hiện khi bấm vào ngày, chữ đã soát trên ảnh trang.
- **Ngày sách dặn tuổi ấy tránh**: bảng «những ngày kỵ cho các tuổi» (tr. 22–23), mỗi tuổi bốn ngày. Em chép đủ 60 dòng vào
  test. Đọc cả bảng thì ra quy luật (can của tuổi và can khắc nó, ghép với chi của tuổi và chi xung); 59 dòng khớp, dòng tuổi
  Ất Tỵ sách in «Ất Mão, Tân Mão» thay vì Hợi, trang ghi rõ chỗ in sai.
- **Lời dặn đứng ngay dưới bảng**: sách tự viết «ngày hay giờ Hắc đạo không phải lúc nào cũng xấu, có khi lại có lợi nhưng
  phải tuỳ theo việc gì.» (tr. 37); Hoàng Tuấn, «Nguyên lý chọn ngày theo lịch can chi», kê cùng mười hai thần (tr. 148) và
  nhận xét «Dù sao thì vấn đề này cũng mang nhiều yếu tố chủ quan, gán ghép, không đáng để chúng ta bận tâm quá nhiều.»
  (tr. 149, chữ soát trên ảnh trang).
- **Không chấm điểm, không xếp hạng.** Khách tự lọc «ngày hoàng đạo không kỵ tuổi» nếu muốn. Ngày sinh lấy từ hồ sơ đang xem;
  ba ô «việc định làm», «hướng cửa», «khu vực sống» bỏ hẳn vì không còn phép nào dùng tới.

Test chép ví dụ sách làm sẵn: năm ngày Tết Đinh Hợi 2007 (tr. 8: Bạch hổ, Ngọc đường, Thiên lao, Huyền vũ, Tư mệnh), sáu giờ
hoàng đạo của ngày Nhâm Ngọ (tr. 8), bốn ngày tháng Chạp in trong phần lịch của sách. Em mở lại trang thật để nhìn mục mới.

**Máy chọn ngày thứ hai** (`engine/bat_tu/auspicious_event.py`, cổng `/api/bat-tu/auspicious-event`) cũng chấm điểm, xếp hạng
ngày theo dụng thần, không có nguồn, và không nơi nào gọi. Em gỡ cả máy lẫn cổng; bản cũ còn trong lịch sử git.

**Nơi sinh.** Hồ sơ có lưu nơi sinh, nhưng không trang nào (Tử Vi lẫn Tứ Trụ) gửi nơi sinh khi lập lá, nên hai trang đang
nhất quán với nhau: cùng tính theo giờ đồng hồ. Nếu chỉ sửa trang Tứ Trụ thì hai lá của một người lệch nhau. Em để nguyên;
việc này đi cùng câu CEO còn để ngỏ ở ADR-0033.

## 2f. Đợt năm: chương Tính cách, và 40 lá sách tự luận

### Chương 22 «Tính cách» (tr. 573–582)

38 dòng sổ mới, hiện trong bài luận kèm lời tác giả mở chương (tr. 573) và lời tác giả dặn ở cuối chương («khi vận dụng phải
linh hoạt không câu nệ», tr. 582). Một câu có hai vế trái nghĩa («tài thấu ra… khảng khái, tài tàng ẩn… nhỏ nhen») được chép thành
hai dòng, mỗi vế một tỉ lệ (47,9% và 47,1% số lá); nếu để chung thì trang sẽ ghi «95% lá số» cho một câu mà nửa số lá nhận vế khen,
nửa kia nhận vế chê. Chỗ này em chỉ thấy khi đọc mục ấy trên trang thật.

Để ngoài sổ, có ghi lý do trong mã:

- bảng cá tính theo mức vượng nhược của hành nhật chủ (tr. 578–581): sách không cho mốc của «vượng quá, vượng vừa, vừa phải, nhược quá»;
- mười câu «Dụng thần là chính quan…», «Dụng thần là thất sát…» (tr. 581): điều kiện của câu là tên dụng thần, mà dụng thần máy chọn
  mới trùng sách ở 16 trên 40 lá (xem dưới). Loại này thêm vào danh sách chờ CEO quyết ở mục 6;
- bốn câu «có khắc chế, có sinh phù…» (tr. 582) và dòng «tòng vượng, tòng cường»: máy không có phép xét tương ứng;
- các câu chê nặng lời về hạnh kiểm (cùng loại đã để lại ở các chương trước).

### Bốn mươi lá sách tự luận (tr. 397–431)

Sách có mục «Các ví dụ về chọn dụng thần»: 40 lá, mỗi lá sách tự nói nhật chủ vượng hay nhược và lấy hành nào làm dụng thần. Bốn
đợt trước em mới dùng các ví dụ của phép tính điểm (tr. 331–355) và bảng chọn dụng thần (tr. 377–386) để kiểm máy; 40 lá này chưa
ai đem ra so. Em chép cả 40 lá thành dữ liệu (`engine/bat_tu/vi_du_dung_than.py`) rồi cho máy của trang chạy.

| Phép so | Kết quả |
|---|---|
| Vượng hay nhược, trong 30 lá sách nói rõ | trùng 20, lệch 10 |
| Riêng các lá phe mình được từ 55% số độ trở lên | trùng 9 trên 9 |
| Riêng các lá phe mình được 40–55% | 10 lá: sách gọi vượng 4, gọi nhược 6 (máy gọi vượng cả 10) |
| Riêng các lá phe mình dưới 40% | trùng 6 trên 7 |
| Hành dụng thần máy chọn trùng hành sách chọn | 16 trên 40 |
| Máy gọi là «kỵ» đúng hành sách lấy làm dụng thần | 13 trên 40 |

Sách ở đây có hai lối: lối tính điểm theo bảng và lối luận bằng lời. Hai lối của cùng một cuốn sách không gặp nhau ở mọi lá. Hai
cặp lá gần như giống hệt nhau cho thấy rõ: chương cách cục gọi lá «ngày Đinh Mão, giờ Nhâm Dần, tháng Dần» là cách hoá mộc (tr. 375),
còn ở ví dụ 27 (tr. 419) một lá cùng ngày giờ tháng ấy sách lại luận theo lối thường và lấy kim làm dụng thần. Vì vậy em không ép máy
trùng hết 40 lá; em làm ba việc.

1. **Sửa chỗ máy làm trái chữ của sách.** Cách nhuận hạ: sách viết «địa chi có tam hội cục, tam hợp cục hoá thuỷ, hoặc thuỷ rất nhiều»
   (tr. 373), tức chữ «nhiều» nói về địa chi; máy cũ đếm cả thiên can. Nay máy đòi có cục, hoặc từ ba chi cùng hành. Ví dụ 22
   (tr. 415) hết bị gọi là nhuận hạ; 266 bài kiểm cũ của phần cách cục, trong đó có mọi lá mẫu của chương cách cục, vẫn đạt.
2. **Bày cả hai cách đọc ở loại lá mà sách tự đọc hai cách.** Lá phe mình được 40–55%: trang ghi «Vượng (khoảng giữa)», báo «lá này
   nên đọc hai cách» kèm số đo ở trên, và bày thêm dụng thần, hỉ thần, kỵ thần khi coi nhật chủ là nhược. Lá kém mốc 40% chưa tới
   hai điểm: bày thêm cách đọc như lá vượng (ví dụ tr. 427, lá 39,7% sách gọi là «tương đối cân bằng»). Lá máy xét là cách đặc biệt:
   bày thêm cách đọc theo lối thường (ở 40 ví dụ, sách gặp bốn lá đủ điều kiện mà chỉ gọi một lá là cách đặc biệt). Lá mà can ngày
   hợp hoá đổi hành: trang ghi lời dè dặt, dẫn ví dụ tr. 415. Bài luận và dữ liệu đưa cho hội đồng cũng nêu cả hai cách đọc.
3. **In số đo lên trang.** Dưới phần vượng nhược có mục gập «Máy của trang so với 40 lá sách tự luận», ghi đúng các con số trên.

Sau ba việc ấy: tính cả hỉ thần và cách đọc thứ hai, hành sách chọn làm dụng thần có mặt trong lời trang ở **35 trên 40 lá**
(trước là 21); số lá mà mọi cách đọc trang bày ra đều gọi «kỵ» đúng hành sách lấy làm dụng thần giảm **từ 13 xuống 3**
(ví dụ 3, 9, 22; tr. 399, 404, 415). Ví dụ 9 là lá phe mình chỉ 28,9% mà sách gọi là «cường vượng»; em không tìm được phép nào
của sách giải thích, nên ghi đích danh trong bài kiểm.

Hai lần em định siết thêm điều kiện của cách hoá khí (đòi hoá ra hành khác nhật chủ; đòi hoá thần là hành nhiều độ nhất) thì chính
lá mẫu của sách ở tr. 375 bác lại, nên em trả về như cũ. Bài kiểm chép từ ví dụ của sách đã chặn được hai chỗ sửa sai của em.

Đo trên 2.000 lá ngẫu nhiên: 25,8% rơi vào khoảng giữa, 2,9% kém mốc chưa tới hai điểm, 7,1% là cách đặc biệt, 2,1% có nhật chủ
đổi hành. Cộng lại 35,3% số lá có cách đọc thứ hai, và gần như ở tất cả các lá ấy hai cách đọc ra hai hành dụng thần khác nhau.
Con số này lớn, nhưng nó là sự thật của sách: ở khoảng giữa, chính sách cũng gọi sáu lá là nhược và bốn lá là vượng.

Chỗ hở của đợt năm (các mục đời sống chưa tính lại theo cách đọc thứ hai) đã làm ở đợt sáu, mục 2g.

## 2g. Đợt sáu: các mục đời sống đọc theo cách thứ hai, chương 23, chương «Công danh»

### Các mục đời sống xét lại theo cách đọc thứ hai

Đợt năm để hở một chỗ: lá «nên đọc hai cách» thì chỉ phần vượng nhược và dụng thần bày hai cách, còn các mục bên dưới vẫn chạy theo
cách thứ nhất. Đợt này máy dựng lại trọn lá theo cách đọc thứ hai (`engine/bat_tu/doc_hai.py`, không có phép mới, chỉ gọi lại đúng
các hàm cũ với kết luận vượng nhược kia) rồi xét lại từng mục:

- **Sổ câu sách** (hôn nhân, cha mẹ, tổ nghiệp, anh em, con cái, tài vận, quan vận, công danh, bệnh tật, tính cách, năm hạn): câu nào
  chỉ khớp theo cách thứ nhất thì có dòng ghi rõ; câu khớp thêm theo cách thứ hai hiện ở cuối mục, viền đứt, lời «vì sao khớp» mở
  đầu bằng «Theo cách đọc thứ hai».
- **Sự nghiệp**: thêm nghề và phương của hành dụng thần theo cách thứ hai (tra cùng bảng tr. 26).
- **Lưu niên**: thêm lời xét năm theo dụng thần, kỵ thần của cách thứ hai, và các dấu hiệu «năm hạn» đổi theo.

Đo trên 2.000 lá ngẫu nhiên (hạt 20261224): 745 lá (37,2%) có cách đọc thứ hai. Trong 745 lá ấy, 99,6% có ít nhất một câu sổ đổi
(97,6% có câu chỉ khớp theo cách thứ nhất, 86,2% có câu khớp thêm); trung bình mỗi lá 3,4 câu rơi và 2,1 câu thêm; lời xét năm
2027 khác nhau ở 99,2% số lá. Tức là ở loại lá này, đọc theo cách nào là chuyện có hệ quả thật, không phải một dòng chú thích.

Mở trang thật bằng tài khoản thử thì thấy một chỗ sai lời: câu khớp thêm vẫn ghi «nhược theo phép chấm điểm» trong khi phép chấm
điểm của chính lá ấy ra vượng. Đã sửa thành «nhật chủ coi là nhược» và có bài kiểm cấm lối nói kia.

### Chương 23 «Ví dụ có giải» (tr. 583–629)

Chương luận trọn mười lá. Bốn lá trùng với bảng 40 lá đã so ở đợt năm (ví dụ 6, 7, 8, 9 của chương là ví dụ 31, 32, 37, 22 của
tr. 397–431). Sáu lá mới em chép thành dữ liệu (`VI_DU_CHUONG_23`) và cho máy chạy:

| | Số lá | Máy trùng sách |
|---|---|---|
| Vượng hay nhược | 6 | 6 |
| Hành dụng thần | 6 | 3 (kể cả hỉ thần: 4; kể cả cách đọc thứ hai: 5) |
| Máy gọi «kỵ» đúng hành sách lấy làm dụng thần | 6 | 0 |

Ba lá lệch về dụng thần đều là lá sách không theo bảng mà chọn theo điều hầu hoặc theo thế riêng của lá: tr. 583 sách bỏ kiếp tài
để lấy thực thương chế sát vì «ngũ hành thiếu thuỷ»; tr. 595 sách lấy thực thần Nhâm thuỷ để tiết khí và điều hầu; tr. 623 sách lấy
mộc để tiết kim. Con số này vào lời đối chiếu in trên trang, và có bài kiểm giữ.

Một chỗ sách tự lệch đáng ghi: cùng lá Ất Mùi, Giáp Thân, Canh Tuất, Quý Mùi, ở tr. 428 sách viết «Lấy hỏa làm dụng thần… lấy
mộc làm hỉ thần», ở tr. 614 sách viết «chọn mộc làm dụng thần… Hỏa là hỉ thần»; bảng đại vận hai nơi cũng khởi ở hai tuổi khác
nhau (3 tuổi và 9 tuổi).

### Chương 20 «Công danh» (tr. 545–556) vào sổ: 28 câu

Hai mục của chương (học tập thi cử, danh tiếng) có chừng 250 câu; sổ chép 28 câu xét được bằng phép tính. Điều kiện đọc theo chính
tám lá ví dụ sách tự dẫn câu (tr. 549–556), và cả tám lá đều ra đúng câu sách dẫn (bài kiểm `test_la_vi_du_cua_sach`):

| Lá sách dẫn | Câu | Điều kiện đọc ra |
|---|---|---|
| tr. 549, ví dụ 3 | «Tài quan ấn đều có…» | ba can năm, tháng, giờ là tài, ấn, chính quan |
| tr. 550, ví dụ 5 | «Ấn gặp hoa cái…» | trụ có hoa cái mà can của trụ là ấn |
| tr. 551, ví dụ 8 | «nhật nguyên yếu, thương thực nhiều là người sợ đi học» | nhật chủ nhược, thực thương nhiều độ nhất |
| tr. 554, ví dụ 1 | «Đinh nhâm hóa mộc ở giờ dần…» | ngày Đinh, giờ Nhâm Dần |
| tr. 555, ví dụ 2 | «Kình dương nhiều lại gặp sát…» | hai chi là kình dương, thất sát lộ hoặc đóng ở ngày |
| tr. 555, ví dụ 3 | «Thương quan hợp sát…» | can thương quan và can thất sát kề nhau, là cặp ngũ hợp |
| tr. 555, ví dụ 4 | «Sát ấn tương sinh…» | thất sát và ấn cùng lộ |
| tr. 556, ví dụ 5 | «…thương quan cùng với ấn…» | thương quan và ấn cùng lộ |

Tỉ lệ đo trên 3.000 lá mỗi giới: từ 0,1% («Có thương quan mà không có tài quan…») tới 43,4% («Tỉ kiếp nhiều…»); ba câu trên một
phần ba số lá (tỉ kiếp nhiều, có hoa cái, có dịch mã) trang xếp vào nhóm «ít nói riêng về lá này». Mục hiện trong phần Sự nghiệp.

### Chương 17 «Tu hành» (tr. 515–518): để ngoài sổ, có số đo

Chương gắn việc xuất gia vào những dấu hiệu rất nhiều lá cùng có: «Trụ giờ là tuất hợi, không phải là người tu hành thì cũng là tín
đồ» (tr. 516) đúng với 16,6% số lá; «Trong Tứ trụ không có tài là mệnh đi tu» đúng với 5,0%; «Thân vượng không có tài…» 4,2%. Số
người xuất gia ít hơn thế nhiều lần. CEO dặn chỉ bỏ khi nêu được căn cứ sách sai; em coi số đo này là căn cứ, nên để cả chương ngoài
sổ và ghi thành loại thứ mười ở mục 6.

### Chương 24 «Cách hoá giải» (tr. 630–663): đã đọc, chưa chép thêm

Mục VI của chương (mười lăm dấu hiệu «năm hạn», tr. 652–657) đã ở trong sổ từ đợt đầu. Các mục còn lại là phương nên tránh theo từng
năm (tam sát, thái tuế, cửu tinh), dưỡng sinh và phóng sinh, thang thuốc phối theo mệnh, chọn ngày dâng hương. Em không chép: thuốc
là việc của thầy thuốc; phương theo năm và nghi lễ không phải lời luận về lá số. Việc này ghi ở mục 6 để CEO biết.

## 2h. Đợt bảy: bảng điều hầu, nửa sau chương 21, phần «Nhập môn»

### Bảng dụng thần điều hầu so với 46 lá sách tự luận

Ba lá chương 23 máy chọn dụng thần khác sách đều là lá sách chọn theo điều hầu (chỉnh nóng lạnh, khô ướt của lá theo tháng sinh).
Sách có sẵn bảng điều hầu 120 ô (tr. 388–397), máy đã chép từ đợt đầu nhưng trang xếp nó vào mục gập, ghi «tham khảo». Đem 46 lá sách
tự luận ra đo (`doi_chieu_dieu_hau`, số giữ trong `KET_QUA_DIEU_HAU`):

| Cách chọn | Trùng hành dụng thần sách chọn (46 lá) |
|---|---|
| Hành của can bảng điều hầu ghi trước nhất | 26 |
| Phép tính điểm của trang (cách đọc thứ nhất) | 19 |
| Phép tính điểm, tính cả cách đọc thứ hai | 34 |
| Hai cách đọc, hoặc hành đầu của bảng điều hầu | 41 |

(Nếu tính «dụng thần sách chọn nằm trong các hành bảng ghi» thì là 36 lá, nhưng bảng ghi hai tới năm can một ô nên con số này dễ
trùng; em không dùng nó để kết luận.) Năm lá không cách nào trùng: ví dụ 4, 6, 9, 10, 39.

**Đợt tám đo lại trên mười lăm lá mới thì khoảng cách này không giữ được** (mục 2i): bảng điều hầu trùng 5 lá, phép tính điểm 6 lá.
Câu đợt bảy in trên trang («các ví dụ của tác giả đi cùng bảng này nhiều hơn») đã bỏ.

Việc đã làm: bảng điều hầu nay đứng ngay dưới dụng thần, không còn chữ «tham khảo», kèm một câu nói rõ hành bảng ghi trước nhất
trùng hay khác từng cách đọc; số đo ở bảng trên in trong mục gập bên dưới và trong bài luận. Khi hành ấy khác cả hai cách đọc, mục
Sự nghiệp tra thêm nghề và phương của nó (tr. 26). Đo 2.000 lá: hành đầu của bảng trùng cách đọc thứ nhất ở 26,4% số lá, chỉ trùng
cách đọc thứ hai ở 7,5%, khác cả hai ở 66,2%.

Em **không** đổi dụng thần chính của trang sang bảng điều hầu: tác giả tự nói không rõ bảng lấy từ sách nào (tr. 388), và 46 lá là
mẫu nhỏ. Đây là việc CEO quyết (mục 6).

### Nửa sau chương 21 (tr. 561–572): ba mươi lá ví dụ về bệnh, thương tật, sống chết, tù tội

Phần này không có bảng câu mới; toàn là lá ví dụ đoán một việc nặng cho một năm cụ thể. Em không chép thành lời luận (loại thứ
mười một ở mục 6). Ba lá của mục «tuế vận cùng gặp» (tr. 567–568) có ghi rõ đại vận và năm, nên dùng được làm mốc ngoài mã cho đại
vận và sổ «năm hạn»:

- Sinh 26/12/1893, «hành đại vận bính thìn. Năm 1976 là năm Bính thìn»: máy ra đúng đại vận ấy và báo dấu hiệu «tuế vận cùng gặp».
- Ví dụ 3, «từ 53 đến 62 tuổi hành đại vận đinh tị, gặp năm 1977 là đinh tị»: máy ra đúng 53–62 tuổi và báo đúng dấu hiệu.
- Ví dụ 2 thì sách tự lệch: với bốn trụ sách in (Kỷ Mão, Kỷ Tỵ, Kỷ Dậu, Giáp Tý; sinh 12/5/1939) phép khởi vận của chính sách cho
  đại vận Ất Sửu ở 32–41 tuổi, tới 42 tuổi là Giáp Tý; sách lại viết «năm 42 tuổi hành đại vận ất sửu». Câu ấy chỉ đúng nếu trụ
  tháng là Canh Ngọ, mà mười thần in cạnh bảng lại khớp với Kỷ Tỵ. Máy theo bốn trụ in; có bài kiểm giữ kết quả và ghi lý do.

### Phần «Nhập môn» (tr. 7–216), ba chương luận

Tệp PDF đóng chung hai cuốn: «Nhập môn dự đoán theo Tứ trụ» (Thiệu Vĩ Hoa, Trần Viên) và «Dự đoán theo Tứ trụ». Ba chương luận của
phần nhập môn viết theo lối giảng giải, ít câu đoán rời:

- **Chương 10 «Lục thân» (tr. 148–159)**: xếp bốn cung khác phần chính ở một chỗ. Phần chính (tr. 454): «trụ tháng là cha mẹ»;
  phần nhập môn (tr. 149): «trụ năm là cung tổ tiên, cha mẹ; trụ tháng là cung anh chị em». Mục Lục thân nay bày cả hai, kèm câu
  của tr. 152 về can tháng, chi tháng khi xem anh chị em.
- **Chương 11 «Giàu sang, nghèo hèn» (tr. 160–173)**: xếp lá vào mệnh giàu, nghèo, sang, hèn. Để ngoài sổ (loại thứ mười hai).
- **Chương 12 «Kết hôn» (tr. 174–177)**: nói chuyện hợp tuổi của hai người (năm sinh thiên hợp địa hợp), thuộc tính năng hợp hôn,
  không thuộc trang một lá số. Chưa đối chiếu với máy hợp hôn.

## 2i. Đợt tám: đọc phần «Nhập môn», mười lăm lá mới, sửa câu về đại vận

### Câu «can quản năm năm đầu»: trang dẫn nhầm vế bị tác giả bác

Tr. 284 mở đầu mục «Can chi đại vận và thái tuế» bằng thuyết chung: «thiên can quản năm năm đầu, địa chi quản năm năm sau». Rồi tác
giả viết «Tôi căn cứ thực tiễn của bản thân có kinh nghiệm như sau», kể các trường hợp ngược lại, và kết: «Thiên can, địa chi của đại
vận tác dụng trong mười năm». Phần nhập môn (tr. 124) gọi cách chia ấy là «quan niệm không hợp lý». Em đã mở ảnh cả hai trang.

Trang dẫn vế thuyết chung ở mục Đại vận đang đi và mục Tài vận từ đợt đầu. Câu ấy có thật trong sách, đúng số trang, nên kịch bản so
chữ không bắt được: chép đúng chữ mà sai ý. Nay trang dẫn câu kết, và nói rõ thuyết kia sách có nhắc nhưng không theo.

Để tìm lỗi cùng loại, em lọc 735 câu trong mã tìm thấy nguyên văn trong sách, xem đoạn văn ngay trước và sau từng câu có chữ mang ý bác
(«không hợp lý», «theo thuyết», «có sách», «tôi cho rằng»…). Có 16 câu, đọc cả 16: không câu nào bị tác giả bác. Phép lọc theo chữ
này không thay được việc đọc trọn đoạn, nên chỉ nói được là chưa thấy thêm.

**Sửa ở đợt mười một:** kết luận «sách có nhắc nhưng không theo» cũng chưa đủ. Tr. 382 của chính cuốn ấy viết thẳng «Một vận 10 năm, thiên can quản
5 năm đầu, địa chi quản 5 năm sau», và tr. 281 cho mỗi chữ nặng 70% ở nửa của nó. Sách không nhất quán. Trang nay nêu cả ba chỗ (mục 2l).

### Mười lăm lá sách luận trọn ở chương 13 phần nhập môn (tr. 181–198)

Chưa lá nào từng dùng để chỉnh máy, nên đây là phép thử công bằng (`VI_DU_CHUONG_13`, `KET_QUA_CHUONG_13`):

| | 46 lá đợt trước | 15 lá mới | Cả 61 lá |
|---|---|---|---|
| Phép tính điểm trùng hành dụng thần sách chọn | 19 | 6 | 25 |
| Tính cả cách đọc thứ hai | 34 | 10 | 44 |
| Hành đầu của bảng điều hầu | 26 | 5 | 31 |
| Hai cách đọc hoặc hành đầu bảng điều hầu | 41 | 11 | 52 |

Về vượng nhược, máy trùng 10 trên 15 lá; năm lá lệch đều được trang báo cách đọc thứ hai hoặc cách đặc biệt. Tính cả hỉ thần và cách
đọc thứ hai thì hành sách chọn có mặt ở 12 trên 15 lá. Số đo in trên trang đã đổi theo.

Sách còn một phép xét vượng nhược khác ở chương 5 («được lệnh, đắc địa, được sinh, được trợ giúp», tr. 70–71). Em dựng thử và đo: trên
35 lá có gọi rõ vượng nhược ở phần chính nó trùng 26, phép tính điểm 27; trên 14 lá mới nó trùng 9, phép tính điểm 11. Không hơn, nên
không đưa vào máy.

### Tuổi khởi đại vận: bộ sách có hai lối đếm

Phần chính (tr. 277): «tính số ngày trọn đủ giờ». Phần nhập môn (tr. 120) đếm cả ngày sinh lẫn ngày giao tiết («từ ngày 8 đến ngày 25…
có 18 ngày»). Đem 55 lá sách có in tuổi vào vận ra so (`engine/bat_tu/vi_du_khoi_van.py`): đếm trọn giờ trùng 37 lá, đếm cả hai đầu
trùng 48 lá; ở 19 lá hai lối ra khác nhau, sách theo lối trọn giờ 4 lá, lối hai đầu 15 lá. Trang giữ lối trọn giờ vì phần chính ghi rõ
thành phép, và khi lối kia ra số khác (185 trên 600 lá thử, 31%) thì nói thêm một dòng kèm số đo. Hai lối chênh nhau nhiều nhất một tuổi.

### Các bảng tra của phần nhập môn so với máy

- Trùng hết: mười hai cung trường sinh (tr. 34, 120 ô), tàng can, lục xung, lục hại, tam hợp, tam hội, ngũ hợp, trụ tháng, trụ giờ, mười
  thần, mười lăm thần sát chương 9 (tr. 137–146), quy tắc chọn dụng thần chương 7.
- **Lệch một ô, đã sửa**: Ngọ hợp Mùi hoá **thổ** (tr. 55, 253); bảng của lưu niên ghi hỏa. Lưu niên, hợp hôn và gieo duyên dùng chung
  bảng này nên đều đúng theo.
- Chương 12 «Kết hôn» (tr. 174–177) nói chuyện chọn tuổi hai người theo can chi năm và nạp âm, không có câu nào cho một lá số. Máy hợp
  hôn ở trang Gieo Duyên chưa có dòng nguồn nào; đó là việc của trang ấy (mục 7).

## 2j. Đợt chín: mười thần ở từng trụ, bậc dụng thần thay thế, đo bằng sách của nhà khác

**Đọc nốt phần «Nhập môn»** (chương 1, chương 6, chương 7, đoạn còn lại của chương 8). Từ đó ra ba việc:

1. **Mục mới «Mười thần ở từng trụ»** (tr. 89–96, 36 câu): thần nào đứng ở trụ năm, tháng, ngày, giờ thì sách nói gì. Cả 36 câu đã so
   chữ với trang sách; câu gặp ở nhiều lá nhất cũng chừng 20% số lá. Câu để lại ghi rõ ngay dưới mục.
2. **Sửa một lỗi thật ở dụng thần.** Ở chừng 6% số lá, nhóm mà bảng của cách nêu không có độ nào trong lá, và máy vẫn gọi nhóm ấy là
   dụng thần. Sách có phép cho trường hợp này: tr. 99 (kẻ thành bảng ở tr. 108, giảng kỹ ở tr. 102–106): «Nếu không có ấn tinh thì
   lấy tỉ kiếp làm dụng thần»… Máy nay theo phép ấy và nói rõ trên trang. Lấy bậc thay thế thì dòng vận tốt, vận xấu của câu gốc bỏ
   đi, vì dòng ấy viết cho dụng thần gốc. Ấn nhiều mà lấy quan sát thì kèm lời dặn tr. 106.
3. **Lời rào đón của tác giả về dụng thần điều hầu** (tr. 113, «có tính bổ trợ») nay đi kèm bảng điều hầu.

**Đo máy bằng sách của nhà khác.** «Trích Thiên Tủy», bản Nhậm Thiết Tiều bình chú, là lời của một nhà khác, nên là mốc nằm ngoài sách
em chép. Em chọn các lá mà lời bình nói thẳng kết luận, bỏ lá in sai can tháng hay can giờ:

| Điều đem so | Số lá | Máy trùng |
|---|---|---|
| Nhật chủ vượng hay nhược | 34 | 32 |
| Hành dụng thần, cách đọc thứ nhất | 86 | 33 (trước khi sửa: 25; xếp ngẫu nhiên: chừng 17) |
| Dụng thần, tính cả cách đọc thứ hai | 86 | 44 |
| Thêm hành đầu của bảng điều hầu | 86 | 60 |
| Máy gọi là kỵ đúng hành sách lấy làm dụng | 86 | 17 (trước khi sửa: 20) |

Vậy phần vượng nhược chắc hơn phần dụng thần nhiều, và trang nói đúng như thế. Trên 61 lá của Thiệu Vĩ Hoa, số trùng sau khi sửa vẫn là 25
(bảng 40 lá từ 16 lên 17, chương 23 từ 3 xuống 2; các con số cũ ở mục 2f, 2g là số đo của đợt ấy).
Em thử chừng mười ba quy tắc chọn đơn giản khác: quy tắc hợp với Nhậm Thiết Tiều (34 trên 86) thì chỉ trùng 11 trên 61 lá của Thiệu Vĩ Hoa.
Hai nhà chọn dụng thần khác lối, nên không đổi phép thêm.

**Hai cuốn Tứ Trụ còn lại không phải mốc độc lập.** «Dự báo theo Tử Bình» và «Tự xem vận mệnh theo Tứ trụ» có cùng bảng chọn dụng thần
với Thiệu Vĩ Hoa. Phần ví dụ của «Dự báo» lấy lại nhiều lá của «Trích Thiên Tủy» (ít nhất 26 trên 128 lá máy nhận ra).

**Bỏ mười tám khối ẩn của bài luận.** Tứ trụ khô, nữ mệnh, chấn đoài, khảm ly, nhị khí, cha mẹ, thông căn, «suy luận nhân quả»… vẫn được tính
ở mỗi lượt xem và nằm trong dữ liệu trả về, nhưng trang, bản PDF, phần hỏi đáp đều không đọc. Lời của chúng do máy đặt, có chỗ gán sai cho
sách: «Tứ trụ khô» dẫn tr. 108 cho một điều kiện khác hẳn; «Nữ mệnh» đếm thần bằng tên không có trong máy nên luôn thiếu. Năm tệp mã không
còn nơi gọi đã xoá. Bài kiểm nay buộc: khối nào không hiện ra cho khách thì không được nằm trong bài luận. Bản PDF thêm hai mục Mười thần ở
từng trụ và Tính cách, bỏ dòng ghi mã quy tắc nội bộ ở bìa.

## 2k. Đợt mười: đối chiếu lời luận với ba sách khác, đọc lại trang sau khi gộp

**Chương 1 của sách làm chuẩn (tr. 7–19) đã đọc trọn.** Chương này bàn về mệnh vận và khoa học, không có phép tính. Lấy một câu đưa lên lời
mở đầu bài luận: «Biết mệnh là để hiểu rõ và cải thiện hoàn cảnh của mình trong sự biến đổi của vũ trụ, để tìm được sự yên ổn trong thế giới
biến đổi này.» (tr. 17). Câu này nói đúng tinh thần mệnh là việc đang làm.

**Ba sách kia có phải nguồn riêng không.** Em so từng câu của các chương luận người thân, tính cách, tài, quan, bệnh với cả cuốn của Thiệu Vĩ Hoa,
đếm câu trùng từ 60% số cặp chữ trở lên:

| Sách, phần đã so | Số câu | Trùng chữ với Thiệu Vĩ Hoa |
|---|---|---|
| «Dự báo theo Tử Bình», tr. 152–162 (lục thân) | 139 | 54% |
| «Tự xem vận mệnh theo Tứ trụ», trang tệp 154–184 | 806 | 20% |
| «Dự báo theo Tử Bình», tr. 206–253 (nghề, tính cách, lục thân, vận) | 428 | 0% |
| «Trích Thiên Tủy», tr. 112–200 | 2.089 | 0,3% |

Vậy nguồn độc lập thật là «Trích Thiên Tủy»; phần 4 của «Dự báo» viết riêng nhưng kể lại Nhậm Thiết Tiều và các tác giả Đài Loan.

**Chỗ cùng nói** (hai sách độc lập): đại vận xem trọn mười năm (tr. 284 và tr. 197), tài là vợ, tỉ kiếp là anh em, ấn là mẹ.
Câu về đại vận quan trọng: nó xác nhận chỗ sửa ở đợt tám. «Dự báo» (tr. 236) thì vẫn chia mỗi chữ năm năm; trang ghi cả ý ấy.

**Chỗ nói khác**, trang nay bày theo từng lá, kèm kết quả nếu theo sách kia:

| Chỗ khác | Thiệu Vĩ Hoa | «Trích Thiên Tủy» | Hiện cho lá nào |
|---|---|---|---|
| Vòng trường sinh của can âm | đi ngược (tr. 73) | cùng vòng với can dương (tr. 32) | can ngày âm, chừng một nửa |
| Hình, hại giữa các chi | có xét (tr. 257–259) | bỏ (tr. 26) | lá có cặp ấy |
| Sao của con, lá nam | quan sát (tr. 501) | thực thương (tr. 114) | nam |
| Sao của chồng, lá nữ | quan sát (tr. 464) | xem dụng thần (tr. 132) | nữ |
| Sao của cha | thiên tài (tr. 433) | ấn, và trụ năm, trụ tháng (tr. 112, 117) | mọi lá |
| Quý nhân của can Canh (có từ đợt ba) | Dần, Ngọ (tr. 294) | «Dự báo»: Sửu, Mùi (tr. 95) | can Canh ở năm, ngày |

Ở ba mục người thân, chính trong «Trích Thiên Tủy» phần nguyên chú và phần lời bình của Nhậm Thiết Tiều cũng khác nhau; trang ghi rõ.
Lời dặn của sách khác cũng đặt đúng chỗ: thần sát và nạp âm bị Nhậm Thiết Tiều bác (tr. 9, 55); bảng tính tình theo ngũ hành «thường không
ăn khớp» với người thật («Dự báo», tr. 214). Trang vẫn tính theo sách làm chuẩn, máy không phân xử. Ba mươi hai câu trích đã so lại với chữ của
trang sách bằng `scripts/doi_chieu_cau_di_biet.py`.

**Đọc lại trọn trang thật sau khi gộp** (tài khoản thử trên máy dev, mở hết các mục gập) lộ ba lỗi mà bài kiểm không thấy:

1. Câu «Chi ngày là tí ngọ mão dậu thì vợ đẹp, là dần thân tị hợi…» ghi «khoảng **100%** lá số ở cùng nhóm với lá này». Máy đo gộp cả câu thay vì
   đo riêng vế của lá. Đúng là 33%. Năm câu nhiều vế nay ghi tỉ lệ của vế lá ấy thuộc.
2. Mục Đại vận ghi «không hợp, xung, hình, hại với chi nào», trong khi mục Lưu niên của chính lá ấy, cùng chi Ngọ, ghi «tự hình». Hai mục dùng hai phép xét;
   phép ở mục Đại vận thiếu tự hình và cặp Tý–Mão. Nay dùng chung một hàm.
3. Câu «tạo BÁN HỢP cục Hỏa, khí Hỏa tăng, chi Tuất sẽ kích hoạt» là lời máy đặt, và máy còn tính cả Hợi–Mùi là bán hợp, trái với tr. 67. Nay theo
   tr. 67, 255 và dẫn câu của tr. 135.

## 2l. Đợt mười một: đọc nốt hai cuốn, lá nữ trên trang thật, dụng thần có lực hay không

**Dụng thần: xem lại rồi giữ nguyên phép chọn.** Em chia 86 lá của «Trích Thiên Tủy» theo phần trăm phe mình để tìm chỗ lệch. Lệch dồn về hai khoảng:
40–55% (trùng 8 trên 23; trang vốn đã báo «nên đọc hai cách») và 55–70% (trùng 11 trên 28; ở đây Nhậm Thiết Tiều hay lấy thực thương, còn bảng của
Thiệu Vĩ Hoa cho quan sát). Khoảng thứ hai là hai nhà chọn khác nhau. Đổi máy theo Nhậm Thiết Tiều thì trái bảng của sách làm chuẩn.
Việc còn thiếu là bước kế mà sách làm chuẩn dạy: chọn xong phải xem dụng thần **có lực hay không** (tr. 97, 382). Trang nay kê: được bao nhiêu độ, có thấu
ra can không, có gốc trong chi nào, hành sinh và hành khắc nó bao nhiêu độ, có dính hợp, xung không. Sách không cho mốc nên trang không chấm điểm.
Trên 400 lá thử: 44% có thấu ra, gần 9% không có gốc ở chi nào.

**Phép mới cho vận và năm:**

| Phép | Trang sách | Trang web hiện gì |
|---|---|---|
| Vận, năm tốt mà bị một chữ trong lá xung, khắc, hợp thì «tốt nhưng không thực»; vận, năm xấu bị chặn thì «xấu vừa» | tr. 282 | kể đúng cặp chữ nào chặn; chữ chặn mà đã hết độ theo phép chấm điểm thì nói luôn |
| Can với chi bên trong một vận: khắc, sinh, bị khắc, được sinh | tr. 123 | câu của trường hợp ấy |
| Vận «cái đầu» (chi tốt bị can khắc), «tiệt cước» (can tốt bị chi khắc) | «Trích Thiên Tủy» tr. 197–198 | chỉ hiện khi vận rơi vào; bài kiểm buộc đúng mười hai vận «cái đầu» sách kê |

**Đọc nốt hai cuốn.** «Trích Thiên Tủy»: phần lý của mọi chương. «Dự báo theo Tử Bình»: tr. 241–256 và 308–338 đọc trọn, tr. 257–307 và 338–419 mới xem
từng trang nói về gì (ví dụ cách cục; chuyện các nhà mệnh học; đạo đức nghề; triết lý). Lấy được thêm:

- **Thương quan gặp quan**: sách làm chuẩn «sợ nhất» (tr. 89); nguyên chú «Trích Thiên Tủy» nói có tài thì gặp được (tr. 85). Hiện cho chừng 1% số lá.
- **Quan sát lẫn lộn**: sách làm chuẩn «không nên» (tr. 90); Nhậm Thiết Tiều nói nhật chủ vượng thì không ngại (tr. 78). Hiện cho chừng 1% số lá.
- **Con trong lá nữ là thực thương**: hai sách cùng nói; riêng chương Nữ mệnh của «Trích Thiên Tủy» (tr. 132) lại lấy hỉ thần.
- **Trụ năm ứng với lúc trẻ, trụ giờ ứng với lúc già**: tr. 149 và «Trích Thiên Tủy» tr. 201.
- **Để ngoài:** chương Hà Tri (ai giàu, ai nghèo, ai yểu) và «bát pháp, bát cách» của nữ mệnh. Phần sau chê nặng lời về hạnh kiểm phụ nữ; chính tác giả
  «Dự báo» ghi là «ý thức phong kiến nặng nề» (tr. 322).

**Hai lá nữ đọc trên trang thật** (1978 và 1948, tài khoản thử trên máy dev), rồi xem lại lá nam ở cỡ điện thoại. Lộ sáu chỗ, đã sửa cả:

1. Mục «Các sách cùng nói» đưa câu «Tài là vợ, trong lá của nam» cho người nữ. Nay câu theo giới.
2. Câu can chi trong vận đọc không thành câu («Mậu (thổ) được chi sinh, Ngọ (hỏa)»).
3. Năm Bính được ghi là bị Nhâm trong lá khắc, trong khi phép chấm điểm trên cùng trang cho Nhâm 0 độ. Nay nói rõ chữ ấy đã hết độ.
4. «Chi năm Ngọ bị xung bởi chi năm Tý» lẫn năm đang xét với trụ năm.
5. Bảng lưu niên ghi Bính khắc Tân, mục ngay trên ghi Bính hợp Tân. Nay bảng gọi tên cả năm cặp ngũ hợp (tr. 54).
6. Danh sách mới to hơn chữ xung quanh trên điện thoại.

## 3. Cách làm một câu sách thành một dòng trên trang

1. Chép nguyên câu, ghi trang. Một kịch bản so từng câu với chữ của trang sách: 110 câu của năm mục đời sống và 11 câu
   «năm hạn» đều tìm thấy đúng trang.
2. Viết điều kiện của câu thành phép tính, và một câu "vì sao khớp" nói rõ can chi nào của lá làm câu ấy đúng.
3. Đo câu ấy trên 3.000 lá mỗi giới. Câu không khớp lá nào, hoặc khớp quá nửa số lá, là dấu hiệu chép sai điều kiện.
4. Trên trang: câu sách trong ngoặc «», số trang, vì sao khớp, "khoảng N% lá số cũng có dấu hiệu này".

Vài quy ước phải chọn khi đọc sách, đều ghi trong mã (`so_doi_song.QUY_UOC`) kèm ví dụ sách dùng để chọn:
"đóng ở ngày" là thần của bản khí chi ngày, hoặc của can tàng khác trong chi ngày mà cũng lộ trên can (ví dụ tr. 468, 473, 523);
"gặp", "có" là lộ trên can năm, tháng, giờ (tr. 85).

## 4. Kiểm bằng gì

- **Chín lá ví dụ sách tự luận** (tr. 467–468, 472–473, 523–524): máy khớp đúng câu sách đã dẫn cho từng lá.
- **Quy tắc "6 tuổi, 54 tuổi, 66 tuổi"** của năm thiên khắc địa xung (tr. 652): phép tính của máy ra đúng ba mốc ấy
  với mười năm sinh thử.
- **Tỉ lệ đo lại trên mẫu khác** phải gần số đã ghi.
- **Mọi câu trong ngoặc «» trên 250 lá** phải có trong sổ; không chữ tiếng Anh, không xưng hô.
- **Dựng trang bằng dữ liệu thật của máy** trong bộ test giao diện: không cảnh báo, không chữ "undefined", đủ câu và số trang.
  Em cũng mở trang trong trình duyệt, cỡ máy tính và cỡ điện thoại, để nhìn bố cục.
- **Hà Lạc:** mười một cấu trúc làm sẵn của sách, phép đếm nguyên đường viết lại độc lập rồi so trên cả 62 quẻ × 12 giờ, bảng 13,
  Luật Tam nguyên, hai lá lập trọn từ ngày giờ sinh; tỉ lệ ghi cạnh câu sách phải khớp số đo lại.
- **Mở trang thật bằng một tài khoản thử** trên máy dev (đợt bốn): đọc trọn trang, bấm hết các mục gập, xem cả mục lịch ngày.
- **Lịch ngày:** bảng 60 tuổi của sách chép nguyên vào test; các ví dụ sách làm sẵn (Tết Đinh Hợi 2007, giờ hoàng đạo ngày
  Nhâm Ngọ, bốn ngày tháng Chạp trong phần lịch) ra đúng.
- **Bốn mươi lá sách tự luận** (tr. 397–431, đợt năm): bài kiểm chạy lại cả 40 lá và buộc mọi con số trang in ra đúng bằng số đo;
  lá nào máy lệch với sách thì trang phải có cách đọc thứ hai hoặc lời dè dặt. Sửa máy mà làm số trùng đổi, dù tốt lên hay xấu đi,
  thì bài kiểm đỏ để người sửa phải nhìn lại bảng.
- Cổng kiểm tra (bộ test bắt buộc xanh trước khi đưa lên máy chủ): 219 tệp, 3.886 test đạt, 6 bỏ qua vì máy dev
  thiếu hai thư viện (đợt mười một, sau khi gộp PR #123, #124, #125). Test giao diện: 291 đạt.
  Trong các lần chạy đợt hai có một lần bộ test sập giữa chừng ở một thư viện ngoài (lỗi bộ nhớ); chạy lại hai lần đều đạt,
  em không tái hiện được.

## 5. Chỗ bản in của sách tự lệch (đã ghi sổ, không sửa lặng lẽ)

- Thần sát: 9 chỗ. Cách cục: 9 ô. Dụng thần: 5 chỗ. Phép chấm điểm: 2 lá ví dụ cộng lệch.
- Hà Lạc, vận tháng: ví dụ tr. 45 lấy quẻ năm 1969 của chủ thể Hoàng Hoa Cúc là Đại Súc, hào chủ 2; hình tr. 43 của chính chủ
  thể ấy (tuổi âm) ghi 1968 là Đại Súc, 1969 là Bí. Đại Súc ở năm 1969 là hình của người tuổi dương (tr. 44). Máy theo hình tr. 43.
- «Chọn việc theo lịch âm»: bảng ngày kỵ, dòng tuổi Ất Tỵ (tr. 22) in «Ất Tỵ, Ất Mão, Tân Tỵ, Tân Mão», bốn dòng tuổi Tỵ
  khác đều lấy Hợi. Ví dụ tr. 8 (sách dẫn «Hoàng Lịch») ghi ngày Nhâm Ngọ kỵ tuổi Mậu Ngọ, Mậu Tý, ngược chiều với bảng
  tr. 22–23 (tuổi Mậu tránh ngày Giáp). Trang tra theo bảng và ghi cả hai chỗ này ra.
- Hôn nhân tr. 463: bản in ghi "**Kiếp tài** của nam là vợ". Các câu kế tiếp cùng trang và tr. 83 đều lấy **tài** làm vợ,
  nên nhiều khả năng là "Thê tài". Hai câu mở đầu bằng "Kiếp tài" vì vậy chưa đưa vào sổ. Trang có mục gập nói rõ chỗ này.
- Ví dụ chọn dụng thần số 10 (tr. 404): bảng in ghi trụ năm «Mậu thìn», trong khi đầu bảng ghi năm 1968 (Mậu Thân) và lời luận
  gọi chi năm là «kiêu ấn sinh thân» (kim, tức Thân). Em chép Mậu Thân và ghi chỗ lệch trong tệp dữ liệu.
- Chương «Công danh»: bảng liệt kê tr. 548 in «Trụ ngày yếu, thực thương nhiều là học tốt», nằm giữa một dãy câu chê; ở tr. 551
  tác giả dẫn chính câu ấy cho một lá có thật là «người sợ đi học». Sổ chép câu tr. 551 và ghi chỗ tr. 548 in khác ngay trong lời
  «vì sao khớp». Lá ví dụ 4 tr. 555 in giờ «Giáp tuất»; ngày Mậu không có giờ Giáp Tuất, giờ mang can Giáp là Giáp Dần.
- Chương 21, ví dụ 2 tr. 568: câu «năm 42 tuổi hành đại vận ất sửu» không khớp với bốn trụ sách in (mục 2h).
- Chương 23: bản in đánh số «Ví dụ 3» hai lần (tr. 591 và tr. 595). Cùng một lá, tr. 428 lấy hỏa làm dụng thần, mộc làm hỉ thần;
  tr. 614 lấy mộc làm dụng thần, hỏa làm hỉ thần.
- Ví dụ số 24 (tr. 416): lời luận mở đầu «nhật nguyên bính hoả», trong khi bảng in và mười thần của bảng đều là ngày Kỷ, và chính
  lời luận ấy gọi Mùi thổ là «ngang vai». Em chép ngày Kỷ.

## 6. Việc chờ CEO quyết

**Tám loại câu sách có mà em chưa chép vào sổ** (năm loại của đợt đầu, ba loại của chương lục thân). CEO đã dặn "sách ghi thì giữ, trừ khi phản biện được là sách sai", nên em
không tự bỏ hẳn; em để ngoài và xin ý kiến từng loại:

| Loại | Ví dụ (đã soát với sách) | Vì sao em để lại |
|---|---|---|
| Sống chết | «Tỉ kiếp, nguyệt kiến vượng là tuổi trẻ đã chết vợ» (tr. 470) | Iron Rule #9: không đoán sống chết |
| Chê hạnh kiểm | «Nữ tài phải ít, nếu tài nhiều thì dâm loạn» (tr. 476) | chê người trong cuộc hoặc vợ, chồng họ |
| Nhiều vợ | «Trong Tứ trụ có thiên tài là yêu vợ lẽ hơn vợ cả» (tr. 464) | nếp xưa, không còn ứng với nay |
| Bệnh nặng | «Tứ trụ kiêu thần nhiều, thân lại nhược thì bị bệnh lao» (tr. 558) | gọi tên bệnh nặng; lá số không thay thầy thuốc |
| Chức quan xưa | «Củng lộc, củng quý thuần tuý là bậc vương hầu» (tr. 533) | phẩm hàm triều đình; phần lớn cũng không tính được |
| Người thân sống chết | «Trụ năm gặp thất sát, kình dương thì mồ côi cha mẹ từ bé» (tr. 439) | Iron Rule #9 |
| Sinh trai hay gái | «Can giờ vượng là sinh con trai, suy là sinh con gái» (tr. 503) | đoán trai gái |
| Cha mẹ tái hôn | «Trong Tứ trụ đều có chính ấn và thiên ấn thì nhất định là có mẹ kế» (tr. 440) | chuyện riêng của cha mẹ, từ dấu hiệu rất nhiều lá cùng có |

Em chưa đếm chắc được mỗi loại bao nhiêu câu. Con số chắc: các trang đọc ở đợt đầu có chừng 930 câu, sổ chép 95; bốn chương
lục thân sổ chép thêm 52. Phần lớn số câu
không vào sổ là vì điều kiện không xét được bằng phép tính (ví dụ "vợ hiền", "tài gặp đất vượng" không rõ mốc).

**Loại thứ chín (đợt năm):** mười câu tính cách lấy tên dụng thần làm điều kiện («Dụng thần là chính quan. Tính tình quang minh
chính trực.», tr. 581). Em để ngoài vì dụng thần máy chọn mới trùng sách ở 17 trên 40 lá sách tự luận. Nếu CEO muốn cho hiện, em
đề nghị chỉ hiện ở các lá phe mình từ 55% trở lên hoặc dưới 38%, và ghi kèm con số 17 trên 40.

**Loại thứ mười (đợt sáu):** cả chương 17 «Tu hành» (tr. 515–518). Ví dụ: «Trụ giờ là tuất hợi, không phải là người tu hành thì
cũng là tín đồ» (tr. 516), đúng với 16,6% số lá. Em để ngoài vì số đo cho thấy sách nói quá (mục 2g). Cũng chưa chép các mục
thang thuốc, phóng sinh, dâng hương của chương 24.

**Loại thứ mười một và mười hai (đợt bảy):** các lá ví dụ đoán bệnh nặng, thương tật, tù tội, sống chết cho một năm cụ thể
(nửa sau chương 21; ví dụ «Kiêu gặp kiêu vượng, không bệnh thì tai họa», tr. 561); và chương «Giàu sang, nghèo hèn» của phần
nhập môn (ví dụ «Mệnh không có tài là mệnh nghèo, mệnh thầy tu», tr. 165).

**Bảng điều hầu có nên thành căn cứ chọn dụng thần chính không (hỏi từ đợt bảy):** em đề nghị **không**. Đợt bảy đo trên 46 lá thấy
bảng trùng sách 26 lá, phép tính điểm 19 lá; đợt tám thử trên 15 lá mới thì ngược lại, 5 và 6 (mục 2i). Trang giữ như hiện nay: bày cả
ba cách nhìn, kèm số đo. Nếu CEO không có ý khác thì việc này coi như xong.

**Một việc mới của đợt năm cần CEO biết:** chừng một phần ba số lá nay được báo «nên đọc hai cách» ở phần vượng nhược và dụng thần
(mục 2f). Đây là thay đổi khách sẽ thấy rõ. Em cho rằng nên giữ, vì ở loại lá ấy chính sách cũng đọc hai cách; nếu CEO muốn trang
chỉ nói một cách thì phải chọn theo lối tính điểm hay lối luận bằng lời, và ghi rõ đã chọn.

**Ba việc của khối Hà Lạc và "Soi 4 Sách" cần CEO quyết:**

1. **"Soi 4 Sách"**: dựng lại từ Trích Thiên Tủy thành sổ câu có trang như Tứ Trụ, hay bỏ hẳn cả mã. Em nghiêng về dựng lại
   sau, vì thư viện có hai bản chữ của sách này.
2. **"Mệnh hợp cách"**: dựng đủ mười tiêu chuẩn theo tr. 48–59 rồi mới cho hiện lại. Tiêu chuẩn thứ ba cần bảng lời 384 hào.
3. **Lời quẻ, lời hào cho từng đại vận**: sách Xuân Cang có đủ lời 384 hào (tr. 76 trở đi), bản chữ máy đọc còn lỗi chính tả;
   kho cũng có lời Kinh Dịch bản Ngô Tất Tố (365 trên 384 hào rút được, cũng còn lỗi, và tệp không nằm trong kho mã nên máy chủ
   có thể không có). Muốn đưa lời hào lên trang thì phải đọc lại bằng hai máy và soát tay trước. Hiện khối Hà Lạc chỉ bày cấu trúc.

## 7. Chưa làm, nói rõ để khỏi tưởng đã xong

- **Vượng nhược và dụng thần**: ba lá ví dụ (tr. 399, 404, 415) máy vẫn nói ngược sách ở cả hai cách đọc. Chín trên 61 lá sách
  tự luận không cách nào của trang trùng (hai cách đọc, bảng điều hầu); cách nhìn theo bảng điều hầu mới có ở phần dụng thần và
  nghề theo hành, chưa chạy qua sổ câu sách và lưu niên.
  Các mục Hôn nhân, Tài vận, Sức khỏe, Lục thân có phần bảng, bản đồ ngoài sổ câu (bản đồ tài, bảng năm hành…) không đổi theo
  cách đọc, nên không tính lại. Bài hội đồng và báo cáo mười mục mới được nhắc «lá có hai cách đọc», chưa viết riêng từng mục.
- **Chương 23** mới so phần vượng nhược và dụng thần của mười lá. Phần luận từng mục đời sống của mười lá ấy (tính cách, hôn nhân,
  con cái, tài vận, bệnh tật, vận trình) dựa nhiều vào đại vận, lưu niên, chưa chép thành bài kiểm.

- **Lục thân**: bốn chương đã chép mới lấy những câu xét được bằng các phép sẵn có; câu cần phép mới (ví dụ "trụ năm gặp
  đất trường sinh, đế vượng, được lệnh tháng sinh") còn để lại.
- **Hà Lạc**: quẻ năm, quẻ tháng đã có nhưng trang mới bày cấu trúc, chưa có lời quẻ, lời hào (mục 6). Phép tính vận ngày
  (tr. 46) chưa dựng. Máy "tật ách Hà Lạc" (`engine/ha_lac/tat_ach.py`, dùng ở mục sức khỏe khác trang này) chưa soát. Các phần con của "Soi 4 Sách" còn chạy trong ba máy sức khỏe, cũng chưa soát.
- **Thiết Bản** có dùng quẻ Tiên thiên, Hậu thiên của Hà Lạc cho hai phép lấy số; quẻ đổi thì số theo đó đổi. Phép Hà Lạc sách
  Xuân Cang dạy cũng là phép «Hà Lạc lý số» mà Thiết Bản dựa vào, nên em coi đây là sửa cho đúng; 15 test Thiết Bản chạy với kho
  dữ liệu thật vẫn đạt. Thiết Bản chưa đưa số ra cho khách.
- **Ba cổng không còn nơi gọi** sau khi gỡ mục: `/api/bat-tu/luan-giai-soi-nhieu-sach`, `/api/ha-lac/luan-giai-sau`, hai cổng
  tra từ của "Soi 4 Sách". Em để nguyên, chờ quyết ở mục 6.
- **Máy "nữ mệnh", "hoá giải", "vượng suy điên đảo"** không còn trong bài luận Tứ Trụ nhưng trang Gieo Duyên vẫn gọi; chưa có nguồn từng dòng.
- **Trang Tứ Trụ chưa dùng nơi sinh**: hồ sơ có lưu nơi sinh, các cổng đã nhận, nhưng cả trang Tử Vi lẫn Tứ Trụ đều chưa gửi,
  nên hai trang cùng tính theo giờ đồng hồ (mục 2e). Việc này đi cùng câu CEO còn để ngỏ ở ADR-0033 (có lùi giờ cho mọi lá
  1943–1975 không); sửa thì sửa cả hai trang một lượt.
- **Lịch ngày** mới có hoàng đạo, hắc đạo và ngày kỵ tuổi. Sách còn mười hai trực, hai mươi tám sao, ngày tam nương, nguyệt
  kỵ, sát chủ…; chưa chép. Sách Hoàng Tuấn (dựa vào sinh khắc can chi và cửu tinh) chưa chép thành phép; bản chữ máy đọc của
  cuốn này hỏng nhiều trang, phải đọc ảnh.
- **Các chương của sách** (tệp PDF gồm hai phần: phần nhập môn 14 chương, tr. 7–216, và phần chính 24 chương, tr. 217–663):
  phần chính đã vào sổ các chương 12–16, 18–22; chương 17 để ngoài có lý do; chương 23 dùng làm lá mẫu; chương 24 mới có mục năm
  hạn. Nửa sau chương 21 và ba chương luận của phần nhập môn đã đọc (mục 2h); phần nhập môn đã đọc (mục 2i, 2j);
  chương 1 (tr. 7–19) đã đọc trọn ở đợt mười (mục 2k).
- **Máy hợp hôn** (`engine/bat_tu/compatibility.py`, trang Gieo Duyên) chưa có nguồn từng dòng; ngoài phạm vi trang Tứ Trụ.
- **Các sách Tứ Trụ khác trong thư viện**: đã so bảng tra, bảng chọn dụng thần của hai cuốn Việt và các lá có kết luận của «Trích Thiên Tủy»
  (mục 2d, 2j), và lời luận về người thân, tính cách, thần sát, hình hại, đại vận (mục 2k). Sổ câu chỉ theo một sách làm chuẩn; sách khác
  được bày ở chỗ nói khác, không trộn vào sổ. Trong «Trích Thiên Tủy» em đã đọc phần lý của các chương; lời luận riêng của 488 lá ví dụ
  chỉ dùng để đo (mục 2j), chưa đọc từng lá. «Dự báo»: tr. 257–307 và 338–419 mới xem từng trang nói về gì. Bản «Trích Thiên Tủy» 119 trang là một
  bản dịch khác của cùng cuốn ấy, mới đọc lướt.
- **Chưa đưa lên máy chủ.** Mọi thay đổi còn ở nhánh, chờ CEO duyệt gộp.

## 8. Tệp chính

- Sổ lời sách: `engine/bat_tu/so_luan.py`, `so_doi_song.py`, `than_sat.py`, `cach_cuc.py`, `dung_than.py`, `do_vuong.py`
- Hà Lạc: `engine/ha_lac/` (`number_pools.py`, `quai_assembly.py`, `nguyen_duong.py`, `hau_thien.py`, `hoa_cong.py`, `cast.py`); test `tests/test_ha_lac_theo_sach.py`
- Đo tỉ lệ: `scripts/do_ty_le_so_doi_song.py` → `engine/bat_tu/so_doi_song_ty_le.py` (chạy lại mỗi khi sửa điều kiện một câu)
- Lịch ngày: `engine/yi_wiki/auspicious_day.py`, `client/webapp/src/components/wiki/AuspiciousDayPanel.vue`; test `tests/test_lich_ngay_theo_sach.py`
- Dữ liệu mẫu cho test giao diện: `scripts/xuat_mau_giao_dien_bat_tu.py`
- Test chép phép của sách: `tests/test_bat_tu_*_theo_sach.py`, `tests/test_bat_tu_so_doi_song.py`
- Giao diện: `client/webapp/src/components/BatTuPanel.vue`, `LoiSachList.vue`

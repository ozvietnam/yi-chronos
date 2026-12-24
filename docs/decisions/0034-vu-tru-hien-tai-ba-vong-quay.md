# ADR-0034: Trang "Vũ trụ hiện tại" kể một mạch từ ba vòng quay thật tới lá số

- Ngày: 2026-12-23
- Trạng thái: mã xong, chờ CEO xem và duyệt gộp (PR #117). Số 0033 thuộc PR #116 của phiên khác, mở trước
- CEO giao: "học tập nghiên cứu, nâng cấp tối đa trang " vũ trụ hiện tại" làm sao để người mới vào thấy được mối liên hệ, hữu ích,
  trình bày thật đẹp nhé."

## Bối cảnh
Đóng vai người mới mở trang cũ (chụp hình ở 1024 × 768) thì thấy bốn tấm đặt cạnh nhau: hình hệ Mặt trời, bảng "thời tiết năng lượng",
bản đồ sao phương Tây, vòng sao Tử Vi. Không tấm nào nói nó liên quan gì tới tấm kia, hay tới người đang xem. Chữ thì nhiều tiếng Anh và
chữ nghề ("CHART WHEEL", "16 ASPECT", "LIVE NASA/JPL", dãy `011101`). Nút "Lá số trên nền vũ trụ" nằm đè lên hai ô đồng hồ.

Đọc mã và dữ liệu trang ấy trả về thì gặp chuyện nặng hơn chuyện trình bày:

| Thứ trang cũ hiện | Thật ra là gì |
|---|---|
| Tiết khí và "Mặt trời ở X°" | phép ước chia đều 360° cho 365 ngày. Thử 2.000 thời điểm ngẫu nhiên 1950–2050: sai tiết ở 233 thời điểm (11,7%), lệch trung bình 1,85°, có lúc 4,44° |
| Độ sáng của trăng | đường gấp khúc theo ngày âm. Đêm rằm 23/12 báo 96%, đo thật là 99,7% |
| "Vận hạn vạn niên" Cát / Bình / Hung của năm, tháng, ngày, giờ | `FORTUNE_LABELS[số thứ tự % 3]`, không dựa sách nào. Nhãn này còn đi vào một dòng của `/api/compare-basic` |
| Trực của ngày | lấy chi ngày, bỏ qua chi tháng. Chỉ đúng trong tháng Tý |
| Vòng sao Tử Vi | tự ghi là "MVP mô phỏng": sao Tử Vi đứng yên ở Tý, Lộc Tồn "lưu" đặt ở chỗ phép an không bao giờ cho |
| Câu gợi ý chiêm nghiệm | một câu viết sẵn, ai xem lúc nào cũng thế |
| Kp khi NOAA lỗi | con số 2.0 điền chỗ |

Thứ thật trên trang cũ: vị trí hành tinh (JPL), bản đồ sao phương Tây (JPL), quẻ theo phép năm-tháng-ngày-giờ của Mai Hoa.

## Quyết định
1. **Trang kể một mạch, sáu phần theo thứ tự:** ba vòng quay có thật → bốn trụ của phút này → mười hai quẻ đi theo Mặt trời → mỗi môn
   đọc phút này theo cách riêng → lúc bạn sinh và lúc này → hệ Mặt trời nhìn tận mắt. Ý xuyên suốt: lịch âm và can chi là cuốn sổ ghi
   ba vòng quay; lá số là bức ảnh của ba vòng ấy chụp lúc sinh.
2. **Mỗi con số là số đo.** Vị trí Mặt trời, Mặt trăng, trăng non, trăng tròn, giờ mọc lặn: bảng JPL DE440s qua skyfield. Thời khắc
   chuyển tiết, ngày âm, can chi: lịch thiên văn sxtwl. Hai nguồn độc lập được test so với nhau.
3. **Mỗi câu nói về nghĩa phải có sách và số trang**, đã mở trang đối chiếu. Chỗ nào không có câu sách thì để trống nguồn (trụ ngày,
   nghĩa của Trực). Phần chúng ta vẽ thêm (đường cong độ dài ngày) ghi rõ là vẽ thêm.
4. **Bỏ hẳn** nhãn Cát / Bình / Hung, vòng sao Tử Vi mô phỏng, câu gợi ý viết sẵn, bảng điểm Thiên / Địa / Độ nhiễu trên màn hình, các
   vạch quẻ trôi trong hình hệ Mặt trời, đồng hồ trùng với đầu trang. Kp điền chỗ không còn hiện.
5. **Phần "với bạn" chỉ nêu điều đo được:** Mặt trời còn bao nhiêu ngày thì về chỗ cũ, Sao Mộc và Sao Thổ đã đi mấy vòng, tuổi mụ, năm
   tuổi. Không luận. Muốn đọc lời sách thì có nút sang Tử Vi và Bát Tự.
6. **Phần Mai Hoa viết phép tính ra từng dòng** để người xem tự cộng lại được, kèm lời dặn của sách: không có việc thì không xem.
7. **Sau 23 giờ nói rõ hai cách tính ngày.** Lối can chi coi giờ Tý mở đầu ngày mới, tờ lịch treo tường đổi ngày lúc nửa đêm. Trang
   hiện ngày theo lối can chi (khớp với Tử Vi và Mai Hoa trong hệ) và ghi một dòng cho biết tờ lịch còn ghi ngày nào.

## Các cách đã xem (Iron Rule #1)
| Cách | Kết luận |
|---|---|
| Thư viện thiên văn mới (astronomy-engine, ephem, swisseph) | không cần. skyfield 1.54 và sxtwl 2.0.7 đã có sẵn trong dự án, `skyfield.almanac` có đủ pha trăng và mọc lặn |
| Thư viện vẽ biểu đồ (D3, ECharts) | không cần. Ba vòng là hình tròn chia ô, vẽ SVG bằng tay trong Vue, chừng 150 dòng mỗi vòng, không thêm gì vào gói tải |
| Giữ vòng sao Tử Vi, sửa cho đúng | bỏ. Lá số Tử Vi cần ngày giờ sinh của một người; "vòng sao của phút này" không phải thứ sách dạy. Trang Tử Vi đã có lá số thật |
| **Dùng lại skyfield + sxtwl, vẽ SVG tay** (chọn) | không thêm thư viện, hai nguồn kiểm nhau được |

Quy tắc lịch đã đối chiếu: Đài thiên văn Hồng Kông (hai mươi bốn tiết khí là hai mươi bốn chặng 15° của Mặt trời), trang quy tắc lịch
của ytliu0 (tháng âm bắt đầu ngày trăng non, tháng Mười một chứa Đông chí).

## Nguồn của từng câu trên trang
Số trang là số trang trong tệp đọc sẵn `data/yi_publishing/doc_gg/<sách>/trang.jsonl`.

| Câu | Sách | Trang |
|---|---|---|
| Mười hai quẻ ứng mười hai tháng (Phục tháng Mười một … Khôn tháng Mười) | «Kinh Dịch trọn bộ», Ngô Tất Tố dịch và chú giải | 260, 274, 360, 371, 408, 419, 420, 535, 546, 669, 685 |
| Năm đổi ở Lập xuân | «Dự đoán theo Tứ trụ», Thiệu Vĩ Hoa | 37 |
| Tháng đổi theo tiết | như trên | 41 |
| Giờ chia mười hai, mỗi giờ hai tiếng | như trên | 46 |
| Phép lập quẻ theo năm, tháng, ngày, giờ | «Mai Hoa Dịch Số», Thiệu Khang Tiết | 641 |
| "Bất động bất chiêm, bất nhân sự bất chiêm." | như trên | 64 |

Trang 45 của bản Mai Hoa này in "trừ đi 8" cho hào động; phép đúng là chia 6 (trang 641 và các ví dụ trong sách). Trang không dẫn trang 45.

## Đã kiểm thế nào
- Thời khắc chuyển tiết của sxtwl rơi đúng lúc Mặt trời (JPL) tới bội số 15°, lệch dưới 0,01°.
- 300 thời điểm ngẫu nhiên: tiết khí trang báo trùng với vị trí Mặt trời thật ở cả 300.
- Trăng non và trăng tròn của JPL khớp với mồng Một và giữa tháng của sxtwl.
- Hà Nội: ngày ngắn nhất quanh Đông chí, dài nhất quanh Hạ chí; sau Đông chí ngày dài ra và quẻ tháng là Phục.
- Trực Kiến rơi vào ngày cùng chi với tháng; mười hai ngày chuyển tiết của năm 2026 Trực lặp lại đúng luật.
- Phép Mai Hoa cộng tay ra đúng quẻ máy tính.
- 50 thời điểm khác nhau cho 50 bức ảnh khác nhau (bài học ADR-0015).
- Tệp mẫu của test giao diện (`components/vutru/mau_luc.json`) được một test máy chủ giữ cho khớp với thứ máy chủ trả thật.
- Phá thử ba chỗ trong trang (hai tên trường gõ sai, bỏ chỗ chống trả lời trễ): test giao diện đỏ đúng ở các chỗ ấy.
- Mở trang thật ở 1280 × 900 và 375 × 812, đọc từng phần, có và không có ngày sinh.

## Việc lộ ra, chưa làm trong đợt này

> 24/12: việc 1 và việc 7 đã làm trong PR #121 (ADR-0037): trụ năm, trụ tháng và tuổi khởi vận theo đúng giờ giao tiết (`core/tiet_khi.py`).

1. `engine/bat_tu/starting_age.py` còn dùng phép ước chia đều để tính tuổi khởi đại vận. Phép ấy có lúc lệch hơn 4°, tức hơn bốn ngày
   đường đi của Mặt trời. Chưa đo ảnh hưởng lên tuổi khởi vận; cần đổi sang thời khắc chuyển tiết thật rồi đo trên nhiều lá.
2. Phép năm-tháng-ngày-giờ của Mai Hoa lấy chi năm từ trụ năm (đổi ở Lập xuân). Quãng giữa Tết và Lập xuân nó có thể lệch một chi so
   với năm âm lịch. Cần mở sách xem Thiệu Khang Tiết dùng năm nào.
3. sxtwl là lịch Trung Quốc (múi giờ +8). Lịch Việt Nam (+7) đôi khi lệch một ngày ở mồng Một, hiếm khi lệch một tháng (Tết 1985).
4. `Asia/Ho_Chi_Minh` có giai đoạn 1960–1975 ghi +8. Ai sinh quãng ấy ở nơi dùng giờ +7 sẽ bị tính lệch một tiếng.
5. Bảng điểm Thiên / Địa / Độ nhiễu vẫn nằm trong dữ liệu `/api/universe-now` (hai mô-đun khác đang đọc); chỉ gỡ khỏi màn hình.
6. Luật Trực (kiến trừ thập nhị thần) chưa có sách trong thư viện để dẫn. Máy tính theo luật phổ thông, trang chỉ ghi tên Trực ở
   dòng nguồn, không nói nghĩa.
7. Trụ tháng (và trụ năm ở Lập xuân) của `core/chronos.py` đổi từ đầu ngày giao tiết, không theo phút giao tiết. Đo 3.000 thời điểm
   ngẫu nhiên: 40 lệch (1,3%). «Dự đoán theo Tứ trụ» tr.41 dặn sinh đúng ngày giao tiết thì phải tra giao tiết lúc mấy giờ. Sửa thì
   đổi lá Bát Tự của người sinh vào những ngày ấy, nên tách thành việc riêng. **Đã sửa ở [ADR-0039](0039-tru-thang-tru-nam-theo-phut-giao-tiet.md).**

## Hệ quả
- Cổng mới `POST /api/vu-tru/luc` (ngày giờ, múi giờ, có thể kèm vĩ độ kinh độ). Không lưu gì, không cần tài khoản.
- `GET /api/universe-now` thêm khối `luc`; bỏ `reflection_prompt` và bốn trường `*_fortune` trong `almanac`.
- Gỡ `EnergyWeatherPanel.vue`, `ZiweiOrbitPanel.vue`, `utils/spaceWeather.js`. Việc "số điền chỗ không phải số đo" chuyển về máy chủ.
- Thêm câu sách vào trang này: thêm vào `engine/vu_tru_can_cu.py` kèm sách và trang; test đòi câu nào cũng có trang.

## Bổ sung 23/12 (khuya): vẽ lại cảnh 3D
CEO: "ve lai cho dep hon di em che do 3D ma nhin xau the". Cảnh cũ là mấy quả cầu trơn một màu trên các vòng tròn đều, chữ dán trong
ô đen, và còn một lỗi không ai thấy: phép đổi trục là phép soi gương, nên bầu trời bị lật, hành tinh chạy ngược chiều thật.

**Không thêm thư viện, không tải ảnh.** Vẫn là three.js đang dùng; nhãn dùng `CSS2DRenderer` có sẵn trong three (chữ HTML, nét ở mọi
cỡ). Vân bề mặt hành tinh do mã vẽ ra (`vutru/canh3d.js`), khỏi phải tải ảnh và khỏi lo bản quyền ảnh.

| Trên hình | Thật hay minh hoạ |
|---|---|
| Hướng của từng hành tinh quanh Mặt trời, mặt phẳng quỹ đạo, chiều chạy | Thật, từ vị trí và vận tốc của NASA/JPL |
| Vệt sáng trên quỹ đạo | Thật về hướng: phần sáng là đoạn hành tinh vừa đi qua |
| Trái đất: trục nghiêng 23,44°, nửa sáng nửa tối, chỗ Việt Nam | Thật theo giờ đang xem (góc sao Greenwich) |
| Mặt trăng quanh Trái đất | Hướng thật (kinh độ từ `luc.mat_trang`); khoảng cách thu lại |
| Vành Sao Thổ | Hướng cực và tỉ lệ các vành là thật |
| Vành mười hai cung, tia ngắm khi lấy Trái đất làm tâm | Thật: tia chỉ đúng cung ghi ở bảng bên dưới |
| Khoảng cách, kích cỡ | Thu lại (thang logarit) cho vừa khung; trang ghi rõ ngay trên hình |
| Vân bề mặt, mây, vành đai đá, nền sao | Minh hoạ; dải Ngân hà đặt đúng mặt phẳng thật |
| Chế độ lá số | Hành tinh lúc sinh là thật; mười hai cung Tử Vi là ký hiệu, trang nói rõ |

Phần toán nằm riêng ở `canh3d.js` để test được mà không cần màn hình: 16 test, trong đó có "giữa trưa thật ở Hà Nội thì Hà Nội
quay về phía Mặt trời", "phép đổi trục là phép quay chứ không phải soi gương", "độ nghiêng quỹ đạo Sao Mộc tính từ số NASA ra 1,3°".

Chưa làm: hình trên máy yếu chưa đo tốc độ; phần nhìn mới xem trên Chrome, khung máy tính và khung điện thoại.

## Bổ sung 24/12: bật tắt vành của từng phái
CEO: "Trong mô hình vũ trụ, thêm nút tắt bật theo nhiều phái."

Mặt trời nhìn từ Trái đất đi hết 360° trong một năm, và môn nào cũng chia vòng ấy, mỗi môn một cách. Mỗi môn thành một vành quanh
hệ Mặt trời, có nút riêng, chồng lên nhau được; ô sáng là ô đang tới lượt, vạch vàng nối Trái đất qua Mặt trời cắt mọi vành.

| Vành | Chia thế nào | Căn cứ |
|---|---|---|
| Chiêm tinh Tây | 12 cung đều, từ Xuân phân | quy ước, không dẫn sách |
| Bát Tự | 12 tháng tiết, từ Lập xuân | Dự đoán theo Tứ trụ, tr.41 |
| Tử Vi | 12 cung của lá số sinh đúng lúc này | Tân Biên, tr.7 |
| Kinh Dịch | 12 quẻ của 12 tháng âm lịch | Kinh Dịch trọn bộ, tr.419 |
| Mai Hoa | tám quẻ mạnh theo mùa | Mai Hoa Dịch Số, tr.24 |
| Hà Lạc | bốn quẻ Hoá Công | Tám chữ Hà Lạc, tr.37 |
| Kỳ Môn | Dương độn, Âm độn | Kỳ Môn Độn Giáp (Đàm Liên), tr.54 |
| Hoàng Cực | 64 quẻ Tiên Thiên | Hoàng Cực Kinh Thế, tr.390 và 394 |

- Máy chủ tính ô và chọn ô (`engine/vu_tru_phai.py`), câu sách ở `PHAI_TREN_TROI`; giao diện chỉ vẽ (`vutru/phai3d.js`).
- Không gộp các môn thành một lời. Mỗi vành nói rõ là "chia theo Mặt trời thật" hay "ký hiệu của môn".
- Ở chế độ lá số, mọi vành chuyển sang lúc sinh; nút Tử Vi bật tắt chính lá số ở giữa hình.
- **Không vẽ sáu khí của Đông y:** dò cả thư viện chưa thấy trang nào chia sáu khí theo tiết trong năm. Có sách thì thêm một dòng.
- Khẩu quyết số cục Kỳ Môn ở tr.54 in lẫn lỗi (Tiểu hàn "258", Mang chủng hai lần), nên chưa vẽ số cục.
- Sửa kèm: việc dọn chữ đè nhau chạy theo thời gian, không theo số khung hình, để máy chậm không bị chữ chồng.

## Bổ sung 2026-12-24: mục 7 "Cùng chiêm nghiệm"
CEO hỏi đặt các phái lên cùng một mặt phẳng thì chiêm nghiệm được gì, rồi giao đưa các điều nhận ra lên trang cho mọi người cùng xem.
- Đặt ngay dưới cảnh 3D, vì cả bốn điều đều nhìn thấy trên các vành ấy; mỗi điều có nút bật đúng các vành liên quan.
- Mỗi điều gồm: hình, "Đo được" (tính từ `luc.phai`, có test giữ từng câu), "Cách hiểu" (ghi rõ là suy nghĩ của người làm trang, không phải lời sách), và một câu hỏi để người xem tự soi. Không luận, không đoán.
- Nói thẳng hai giới hạn: các môn gặp nhau vì cùng nhìn một Mặt trời, chưa chứng tỏ lời luận đúng; vành Tử Vi và Kinh Dịch do mình đặt lên vòng tiết khí.
- Bản nháp đầu nói vành mười hai tháng xếp theo số vạch, còn vành Thiệu Tử xếp theo gốc. Đo lại thì cả hai đều theo gốc. Chỗ khác thật: trên vành Hoàng Cực, sáu quẻ từ Phục tới Càn có bước sau bằng nửa bước trước. Câu hay phải đo lại trước khi đăng.

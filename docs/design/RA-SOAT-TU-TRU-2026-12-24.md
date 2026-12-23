# Rà soát trang Tứ Trụ theo sách — 24/12/2026

CEO giao: *"rà soát sách vở, thư viện, làm thật kỹ kết quả trang tứ trụ giúp anh nhé."*

Nhánh `fix/tu-tru-ra-soat-theo-sach`, sáu lần lưu (commit). Quyết định: [ADR-0037](../decisions/0037-tu-tru-chi-con-loi-sach-co-so-trang.md).

## 1. Kết luận ngắn

Trước đợt này, trang Tứ Trụ tính sai một phần lá số và luận gần như hoàn toàn bằng lời máy tự đặt. Sau đợt này:

- **Lá số tính theo đúng giờ giao tiết** (giờ mặt trời bước sang tiết mới), không theo ngày.
- **Mọi lời luận trên trang là câu chép nguyên từ sách**, có số trang, chỉ hiện khi lá có đúng điều kiện câu ấy nêu.
- **Mỗi câu kèm tỉ lệ**: bao nhiêu phần trăm lá số cũng có dấu hiệu đó. Câu khớp với hơn một phần ba số lá xếp riêng.
- **Không còn điểm số, nhãn "thuận / thử thách"**, không còn chữ tiếng Anh, không còn lời xưng hô "anh".

Sách làm chuẩn: Thiệu Vĩ Hoa, Trần Viên, «Dự đoán theo Tứ trụ» (Nguyễn Văn Mậu dịch, NXB Văn hoá Thông tin, tái bản lần 4),
681 trang, đã có bản chữ theo trang trong thư viện.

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
- Cổng kiểm tra (bộ test bắt buộc xanh trước khi đưa lên máy chủ): 212 tệp, 3.658 test đạt. Test giao diện: 220 đạt.

## 5. Chỗ bản in của sách tự lệch (đã ghi sổ, không sửa lặng lẽ)

- Thần sát: 9 chỗ. Cách cục: 9 ô. Dụng thần: 5 chỗ. Phép chấm điểm: 2 lá ví dụ cộng lệch.
- Hôn nhân tr. 463: bản in ghi "**Kiếp tài** của nam là vợ". Các câu kế tiếp cùng trang và tr. 83 đều lấy **tài** làm vợ,
  nên nhiều khả năng là "Thê tài". Hai câu mở đầu bằng "Kiếp tài" vì vậy chưa đưa vào sổ. Trang có mục gập nói rõ chỗ này.

## 6. Việc chờ CEO quyết

**Năm loại câu sách có mà em chưa chép vào sổ.** CEO đã dặn "sách ghi thì giữ, trừ khi phản biện được là sách sai", nên em
không tự bỏ hẳn; em để ngoài và xin ý kiến từng loại:

| Loại | Ví dụ (đã soát với sách) | Vì sao em để lại |
|---|---|---|
| Sống chết | «Tỉ kiếp, nguyệt kiến vượng là tuổi trẻ đã chết vợ» (tr. 470) | Iron Rule #9: không đoán sống chết |
| Chê hạnh kiểm | «Nữ tài phải ít, nếu tài nhiều thì dâm loạn» (tr. 476) | chê người trong cuộc hoặc vợ, chồng họ |
| Nhiều vợ | «Trong Tứ trụ có thiên tài là yêu vợ lẽ hơn vợ cả» (tr. 464) | nếp xưa, không còn ứng với nay |
| Bệnh nặng | «Tứ trụ kiêu thần nhiều, thân lại nhược thì bị bệnh lao» (tr. 558) | gọi tên bệnh nặng; lá số không thay thầy thuốc |
| Chức quan xưa | «Củng lộc, củng quý thuần tuý là bậc vương hầu» (tr. 533) | phẩm hàm triều đình; phần lớn cũng không tính được |

Em chưa đếm chắc được mỗi loại bao nhiêu câu. Con số chắc: các trang đã đọc có chừng 930 câu, sổ chép 95. Phần lớn số câu
không vào sổ là vì điều kiện không xét được bằng phép tính (ví dụ "vợ hiền", "tài gặp đất vượng" không rõ mốc).

## 7. Chưa làm, nói rõ để khỏi tưởng đã xong

- **Lục thân**: các chương 12–14 và 16 (cha mẹ, tổ nghiệp, anh chị em, con cái; tr. 432–461, 500–515) chưa chép thành sổ câu.
  Mục này giờ chỉ kê vị trí, không luận.
- **"Soi 4 Sách Cốt"** và **Hà Lạc** trên cùng trang: là bộ máy khác (Trích Thiên Tủy, Xuân Cang), chưa soát với sách.
  Em mới Việt hoá ba nhãn.
- **Mục ẩn của bài luận** (cha mẹ, hoá giải, thông căn…): mã vẫn trả về nhưng trang không hiện, chưa có nguồn.
- **Lá số chính chưa có** nạp âm, cung mệnh, thai nguyên (sách dạy ở tr. 290–292).
- **Cổng `/api/bat-tu/luan-giai`** chưa nhận kinh độ nơi sinh và tính tuổi bằng "năm nay trừ năm sinh".
- **Mười chương còn lại của sách** (tính cách, công danh, tai hoạ, các ví dụ luận trọn lá) chưa chép thành sổ.
- **Các sách Tứ Trụ khác trong thư viện** mới dùng một cuốn làm chuẩn. Có bản chữ nhưng chưa đối chiếu:
  «Dự báo theo Tử Bình» (424 trang), «Tự xem vận mệnh theo Tứ trụ» (188 trang), hai bản «Trích Thiên Tủy» (119 và 202 trang).
  Theo nếp "đồng dạng trước, dị biệt bổ sung" thì đây là bước kế: chỗ nào các sách cùng nói, chỗ nào nói khác.
- **Chưa đưa lên máy chủ.** Mọi thay đổi còn ở nhánh, chờ CEO duyệt gộp.

## 8. Tệp chính

- Sổ lời sách: `engine/bat_tu/so_luan.py`, `so_doi_song.py`, `than_sat.py`, `cach_cuc.py`, `dung_than.py`, `do_vuong.py`
- Đo tỉ lệ: `scripts/do_ty_le_so_doi_song.py` → `engine/bat_tu/so_doi_song_ty_le.py` (chạy lại mỗi khi sửa điều kiện một câu)
- Dữ liệu mẫu cho test giao diện: `scripts/xuat_mau_giao_dien_bat_tu.py`
- Test chép phép của sách: `tests/test_bat_tu_*_theo_sach.py`, `tests/test_bat_tu_so_doi_song.py`
- Giao diện: `client/webapp/src/components/BatTuPanel.vue`, `LoiSachList.vue`

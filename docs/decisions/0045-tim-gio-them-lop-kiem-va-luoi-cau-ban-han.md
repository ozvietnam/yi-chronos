# ADR-0045: Máy tìm giờ sinh thêm lớp kiểm thứ hai; câu bản dịch chữ Hán qua lưới rồi mới tới hội đồng

- **Ngày:** 2026-12-26
- **Trạng thái:** CEO lệnh đưa vào trang ngày 26/12; PR #142, đã gộp và lên máy chủ 26/12 (`f4a6a11a`); kết quả thử trên máy chủ ở cuối trang.
  Bổ sung thứ hai (dòng đầu bảng mười hai cung của hội đồng): PR #143, CEO lệnh sửa và gộp ngày 26/12
- **Người quyết:** CEO Thắng ("Đưa dấu hiệu mới vào trang, sửa lỗi luôn"); Claude (cách làm)
- **Nối tiếp:** [ADR-0033](0033-tim-gio-sinh-theo-sach-va-gio-dong-ho-1943-1975.md) (tìm giờ sinh theo sách),
  [ADR-0028](0028-bai-tra-xu-chi-noi-lai-cau-hop-la.md) (hội đồng chỉ nhận câu hợp lá)

## Bối cảnh
Hai việc lộ ra khi đọc một lá số thật từ đầu tới cuối.

1. **Máy tìm giờ không tách được hai giờ cách nhau một giờ.** Dấu hiệu nặng nhất của sách là cung Mệnh nằm ở cung dương hay cung âm. Ba giờ liền
   nhau thì hai giờ ngoài cùng giống nhau ở điểm ấy, nên khi còn ba giờ để xét, máy thường dừng ở "chưa tách được". Sách có sẵn điều để xét thêm:
   «Tử Vi Giảng Minh» tr. 64 nói năm bước kiểm là đủ, khi cần thì xét tới vòng Thái Tuế và các đại vận.
2. **Hội đồng nhận câu sách không hợp lá.** Hỏi "Bao giờ thì tôi giàu":
   - câu hỏi không trúng chữ nào trong bảng nhận chữ, nên sage đọc cung Mệnh thay vì cung Tài Bạch, và không được đưa vận đang đi;
   - câu trong bản dịch chữ Hán của «Tử Vi Đẩu Số Toàn Thư» tới tay sage dù lá không có điều kiện của câu. Lưới `bien_tap.cau_hop` viết cho câu tiếng
     Việt đã biên tập: tên sao viết đủ, kể nhiều sao thì có một là nhận. Bản dịch chữ Hán gọi tắt tên sao ("Nhật, Nguyệt", "Phù, Bật"), có dòng chú
     giải kết bằng "là thế" (是也), có câu cụt đầu, có câu kể một dãy sao phải đủ cả dãy.

## Quyết định

### A. Máy tìm giờ sinh: hai lớp dấu hiệu
1. **Lớp chính vẫn là sáu câu của ADR-0033** (tính nết, ngôi thứ, sức vóc, cung nhị hợp, nể vợ, xoáy tóc). Riêng câu cung nhị hợp nay chấm năm
   trong sáu thế sách kể ở «Tử Vi Giảng Minh» tr. 41–42 (trước chỉ chấm hai thế của ví dụ tr. 63); thế với cung Tật Ách không hỏi ra được nên để trống.
2. **Lớp thêm** (`nhom: "them"`), hỏi sau, mỗi câu nhẹ hơn câu chính:

   | Dấu hiệu | Sách | Trọng số | Hỏi từ tuổi (âm) |
   |---|---|---|---|
   | Vòng Thái Tuế của cung Mệnh | «Tử Vi Giảng Minh» tr. 44–45, 47, 64 | 0,6 | 16 |
   | Vòng Thái Tuế của cung Thân | «Tử Vi Giảng Minh» tr. 44–45, 47 | 0,6 | 31 |
   | Cung Thân đóng ở đâu | «Tử Vi Giảng Minh» tr. 149; «Tử Vi Hàm Số» tr. 41 | 0,5 | 31 |
   | Mỗi quãng đại vận đã qua: thuận hay khó | «Tử Vi Giảng Minh» tr. 60, 61, 64 | nhiều nhất 0,5; cả nhóm không quá 1,2 | 16 |

   Câu về cung Thân sách không xếp vào các bước kiểm giờ; trang hỏi thêm vì nó đổi theo từng giờ, và nói rõ điều ấy ở mục «Vì sao hỏi câu này».
3. **Câu nhiều đáp án chỉ đưa đáp án mà sách gán cho ít nhất một giờ còn ngờ.** Còn một đáp án thì thành câu "đúng hay không đúng".
   Đáp án chưa tới tuổi hỏi (con cái chăm sóc mình: từ 40 tuổi) thì bỏ; giờ nào được sách gán đúng đáp án ấy thì coi như sách chưa nói gì, không bị trừ.
4. **Quãng đại vận:** chỉ hỏi quãng dài ít nhất 5 năm, nhiều nhất 5 quãng gần đây, và chỉ khi có câu trả lời mà giờ này hợp, giờ kia trái.
5. **Trần 92% thành hằng số** (`_TRAN`): thêm dấu hiệu thì tổng điểm lớn lên, lời "không bao giờ nói chắc chắn" không được tự trôi.
6. **Các mốc 16, 31, 40 tuổi, 5 năm, 5 quãng và mọi trọng số là do trang đặt**, sách không nêu con số (riêng 31 tuổi theo chữ "ngoài 30 tuổi" của sách).
   Ghi rõ trong mã; lời trên trang lấy thẳng từ hằng số.
7. **Nguồn của dấu hiệu mới ghi dạng thuật ý kèm số trang** (`thuat`), giao diện in "Ý sách: …", không đặt trong ngoặc kép: sách còn bản quyền, kho mã để công khai.

### B. Hội đồng
8. **Bảng nhận chữ của câu hỏi** thêm chữ người ta dùng thật: giàu, nghèo, làm ăn, đầu tư, nợ, duyên, cưới, bao giờ, chừng nào, mấy tuổi, sau này…
   Sửa ở cả hai nơi (`la_cho_sage._HOI_CUNG`, `_HOI_THOI` và `retriever.CHU_DE`); có bài kiểm buộc hai bảng chỉ cùng một cung.
   Không thêm chữ "lương" đứng riêng: trùng tên sao Thiên Lương.
   Thêm chữ vào `CHU_DE` cũng mở rộng tập câu bản dịch chữ Hán được lấy cho cung Tài Bạch (câu có chữ giàu, nghèo): số câu tới được lưới ở mục 9
   tăng từ 122 lên 167. Lưới đặt theo cả 167 câu.
9. **Lưới thứ hai cho câu bản dịch chữ Hán** (`la_cho_sage._han_vuong`), đặt sau lưới `bien_tap.cau_hop`. Luật chung: còn MỘT điều kiện chưa kiểm
   được trên lá thì không đưa câu ấy; chỗ câu chữ có hai cách hiểu thì đọc theo cách chặt hơn. Bảy luật, đặt ra sau khi đọc tay cả 167 câu tới được đây:
   1. Câu dựa vào câu khác thì bỏ: kết bằng "là thế", có "sao này", "như trên"; mở đầu bằng chữ nối (Hoặc, Lại, Nếu, Gặp, Hội, Ở…) hay chữ thường;
      "‹sao› nếu…" là nửa sau một bài thơ.
   2. Điều kiện lưới chưa đo thì bỏ: thế giáp cung, độ sáng (miếu, vượng, hãm…), hạn, Tuần, Triệt, Không Vong, sao ở cung đối chiếu về, sinh ban ngày
      hay ban đêm, "ám tinh", và chữ "cung Thân" (bản dịch dùng cho cả 身宮 lẫn cung ở chi Thân).
   3. Câu phủ định một sao ("không gặp Thất Sát thì…", "Cự Môn chẳng xâm phạm") thì bỏ.
   4. Tên gọi tắt đổi về tên đủ (Nhật, Nguyệt, Xương, Khúc, Phù, Bật, Khôi, Việt, Kình, Đà, Hỏa, Linh, Không, Kiếp, Lộc, Mã…). Chữ còn hai nghĩa
      (Lộc, Sát, Hao, Hình…) và tên cung gọi tắt (cung Phu, "Tài, Quan") thì bỏ cả câu. Sao trùng tên ở hai vòng (Quan Phù) cũng vậy.
   5. Sao câu nêu phải có đủ cả dãy. Có chữ "cùng", hoặc không có chữ nối nào: phải chung một cung. Có "hội, gặp, chiếu, củng, thêm, tam phương":
      trong tam phương tứ chính. Hóa nào câu nêu thì phải do sao câu nêu mang. Sao khác phải đứng ở một chi riêng ("Thất Sát ở Ngọ") thì bỏ.
   6. Câu nêu "Mệnh" chỉ đưa khi đang đọc cung Mệnh; nêu "Thân, Mệnh" thì cung Mệnh và cung an Thân; phú không nêu cung nào mà kể sao khác hay kể chi
      cũng chỉ hai cung ấy.
   7. Điều kiện chung: "có cát tinh", "thêm sát tinh", "được hóa cát" phải có; "không thấy hung sát", "cát diệu chẳng đến" phải vắng. Đo bằng sáu cát
      tinh cùng Lộc Tồn và sao mang Hóa Lộc, Quyền, Khoa; sáu sát tinh. Sao câu đã gọi tên thì không tính lại.
10. **Mỗi cung vẫn tối đa hai câu.** Bản dài chứa một câu đã lấy thì không lấy nữa.

## Số đo
- **Tìm giờ, người trả lời đúng như sách** (100 ngày sinh giả 1976–2005, lần lượt coi từng giờ còn ngờ là giờ thật; câu nào sách có nói về lá của giờ thật thì
  trả lời đúng như sách, còn lại chọn "khó nói"; bỏ câu xoáy tóc):

  | | Bản đang chạy | Bản mới |
  |---|---|---|
  | Hai giờ còn ngờ, 200 ca | nghiêng rõ 173, nghiêng 27 | nghiêng rõ 200 |
  | Ba giờ còn ngờ, 300 ca | nghiêng 94, chưa tách 206 | nghiêng rõ 148, nghiêng 143, chưa tách 9 |
  | Số câu hỏi | chừng 5 | chừng 9 đến 10 |

  **Giới hạn của con số này:** nó đo công cụ theo chính luật của sách, nên giờ đứng đầu luôn là giờ thật (500 trên 500 ở cả hai bản). Nó không nói phép
  của sách đúng với người thật tới đâu. Người thật trả lời lệch sách thì kết quả mờ hơn.
- **Hội đồng, 300 lá giả, 12 cung, qua đường thật:** trước có 880 lượt câu bản dịch chữ Hán tới tay sage (261 lá có ít nhất một câu). Trong đó 477 lượt
  là câu lưới mới chặn: dựa vào câu khác 279, thiếu sao câu nêu 98, điều kiện chưa đo 57, tên gọi tắt chưa rõ 24, câu nói về Mệnh, Thân 15, thiếu điều
  kiện chung 4. Sau còn 425 lượt (165 lá). Tính trước khi cắt còn hai câu mỗi cung: 1.312 lượt câu qua lưới thứ nhất, 533 lượt qua tiếp lưới mới;
  393 trong 533 lượt là câu nói về bản chất của sao (hành, ngôi, hóa khí, làm chủ cung nào), 140 lượt là câu có điều kiện đã kiểm trên lá.
  Mọi câu có lúc được giữ đều đã đọc tay kèm một lá ví dụ.
- **Phần tìm câu sách theo câu hỏi** (`expert_context`, tìm theo chữ như trên máy chủ; hội đồng chỉ dùng đường này khi sage không có bảng lá của
  khách, xem `agents.run_agent`): "Bao giờ thì tôi giàu" trước ra lời video và câu lạc đề, sau ra câu
  sách về cung Tài Bạch. "Chừng nào tôi hết nghèo" trước ra câu phú của một thế sao riêng ("Trai làm tôi tớ… nghèo đến già"), sau ra câu chung về
  cung Tài Bạch. "Khi nào tôi cưới" trước ra câu về hạn và về sao khác, sau ra câu về cung Phu Thê.

## Giới hạn của lưới
- **Nghiêng về bỏ.** Câu kể sao theo lối "một trong các sao này" bị đọc thành "đủ cả dãy", nên có câu không bao giờ được đưa. Câu nói về bản chất của sao
  mà nhắc sao khác ("chế được Thất Sát") cũng bị bỏ. Thiếu câu thì sage im; đưa nhầm thì sage nói sai về lá của khách.
- "Cát tinh", "sát tinh" đo bằng hai nhóm sáu sao; sách có chỗ kể rộng hơn.
- Năm sinh, giới tính, tên cung, chi của cung vẫn do lưới thứ nhất xét.
- Lưới chỉ đứng ở khối «lá của khách». Khi một sage không có bảng lá (không lập được lá), hội đồng lùi về khối «tri thức từ sách» tìm theo chuyện
  đang hỏi, không theo lá: hỏi về tiền thì khối ấy có câu về nhiều sao ở cung Tài Bạch. Sage có bảng lá thì không nhận khối này.
- Trước khi gộp chưa chạy được bài thật: máy thử không có khoá máy viết. Sau khi lên máy chủ đã chạy một lượt sage Tử Vi (xem cuối trang);
  chưa chạy đủ một hội đồng nhiều sage.
- **Cách sửa tận gốc** là bảng điều kiện đọc tay cho từng câu (như ADR-0029, 0030), việc của phiên giữ kho câu. Đã chuyển kèm danh sách câu.

## Lỗi có sẵn tìm ra trên đường
- Lời giải thích câu hỏi về đại vận ghi "dài ít nhất ba năm" trong khi mã dùng năm năm. Nay lời lấy từ hằng số, có bài kiểm.
- Trong kho bản dịch chữ Hán, một câu của sách có khi được dịch hai tới bốn lần (bốn bản "Thái Dương hội Văn Xương ở Quan Lộc"); hai câu đưa cho sage
  có thể là hai bản của một câu. Có câu cụt đầu, có câu là nửa sau một bài thơ. Đã chuyển cho phiên giữ kho.
- Khối vận hạn trả cho giao diện còn mang luật "cung vận" chưa lọc theo lá: câu sách viết về một lá ví dụ ("Cung Tài Bạch đại vận là Thiên Cơ,
  Thiên Lương…") nằm trong khối của một lá có Cự Môn ở cung ấy. Bản đưa cho máy viết thì đã lọc (`van_han._luat_hop`). Đã chuyển cho phiên Tử Vi.

## Kiểm
- `tests/test_gio_sinh_tim_gio.py` (63 bài): ba lá sách tự luận về vòng Thái Tuế và đại vận; phép so hành của tam hợp tuổi với tam hợp đại vận
  (tr. 60) chép thành bảng rồi so với máy ở cả 144 cặp tuổi và cung; lọc đáp án, câu "đúng hay không đúng", mốc tuổi, khuôn dữ liệu giao diện đọc.
- `tests/test_la_cho_sage.py` (24 bài, 13 bài mới): câu thử là câu thật của kho; mỗi luật có ca giữ và ca bỏ; hai bảng nhận chữ chỉ cùng một cung.
- Phá thử 43 chỗ của lưới trong bộ nhớ: bài kiểm bắt 41. Hai chỗ sót là hai chữ trùng nghĩa trong cùng một câu ("viên lệch" với "ám tinh", "đối cung"
  với "chiếu về").
- Cổng kiểm tra: 4.135 bài đạt (6 bài bỏ qua vì máy dev thiếu `fpdf2`, `redis`); 324 bài giao diện; dựng trang được.
- Đọc trang thật trên bản sao sạch, khách chưa đăng nhập, máy tính và điện thoại: nữ với hai giờ còn ngờ, nam với bốn giờ; mở «Vì sao hỏi câu này»,
  trả lời, xem kết quả, sửa câu trả lời.
- Đọc trọn khối dữ liệu sage nhận cho câu "Bao giờ thì tôi giàu" trên hai lá giả: đọc cung Tài Bạch, có vận mười năm và năm đang đi.

## Hệ quả
- Cổng `POST /api/gio-sinh/tim` thêm khoá `cau_hoi[].nhom` và `nguon[].thuat`; bản giao diện cũ đọc vẫn được.
- Thêm dấu hiệu thì khách phải trả lời chừng gấp đôi số câu. Trang nói rõ phần sau là phần kiểm thêm, câu nào không rõ thì chọn "Khó nói".
- Chưa làm: đo trên người thật (cần người biết chắc giờ sinh trả lời phiếu); nối dữ liệu cho Chiêm tinh, Thần số ở hội đồng.

## Bổ sung sau khi lên máy chủ (26/12, tối)
Gộp PR #142 rồi đưa lên bằng tay như mọi lần (GitHub chỉ dựng ảnh). Thử trên máy chủ, toàn bằng ngày sinh giả:

- **Cổng tìm giờ**, ba giờ còn ngờ: năm câu chính và sáu câu thêm; lời giải thích câu đại vận ghi "từ 16 tuổi âm (chừng 15 tuổi tròn), dài ít nhất 5 năm".
- **Trang thật, khách chưa đăng nhập:** bấm «Không nhớ giờ sinh?», khai một giờ còn ngờ, thấy mục «Phần kiểm thêm» và mười một câu.
- **Hội đồng, gọi thẳng trong máy chủ:** "Bao giờ thì tôi giàu" được nhận là hỏi cung Tài Bạch và hỏi thời điểm; khối dữ liệu có mục đọc kỹ cung
  Tài Bạch, vận mười năm và năm đang đi. 40 lá giả hỏi về cung Mệnh: 8 lá có câu bản dịch chữ Hán qua lưới, cả thảy 9 câu.
- **Một bài sage Tử Vi thật** (máy viết của trang): bài đọc cung Tài Bạch và vận 44–53 tuổi của lá giả. So từng sao, từng cung, bốn sao đổi tính và
  mốc tuổi trong bài với khối dữ liệu: khớp cả.

Hai chỗ lộ ra khi đọc khối dữ liệu của bài ấy:

1. Bảng mười hai cung (`la_cho_sage._bang_tu_vi`) chỉ kể chính tinh, sáu cát tinh, sáu sát tinh, Lộc Tồn, Tuần, Triệt, nhưng dòng đầu bảng nói
   "sao ngoài bảng này là KHÔNG có ở cung ấy". Mục đọc kỹ bên dưới lại có câu về Thiên Mã ở chính cung ấy. Đã sửa, xem mục bổ sung thứ hai.
2. Câu về Thiên Mã mang ghi chú của máy ("ban tu-vi-ham-so ghi muc nay…") và là câu về hạn. Đã chuyển cho phiên Tử Vi. Tra kho thì chỉ có một
   dòng như vậy (bảng `sao_noi_dung`, dòng 16081, và ý tách ra từ nó): nguyên văn sách ghi "c) ở Hạn", nên đây là việc sửa một dòng dữ liệu.

## Bổ sung thứ hai (26/12, đêm): dòng đầu bảng mười hai cung — PR #143
CEO: "Sửa luôn rồi gộp chung đi em."

**Lỗi rộng hơn một câu về Thiên Mã.** Bảng kể 27 sao cùng Tuần, Triệt; mỗi lá còn hơn 80 sao nhỏ. Đo trên 120 lá giả, mỗi lá ba câu hỏi (tính
cách, tiền, cưới): 230 trên 360 khối dữ liệu có ít nhất một câu sách về một sao nhỏ đứng ở chính cung đang đọc (Hồng Loan, Thiên Khốc, Thiên Diêu,
Quan Phù, Cô Thần, Thiên Mã…). Dòng đầu cũ bảo sage rằng sao ấy không có ở cung, câu sách ngay bên dưới nói có. Ở bài thử trên máy chủ, sage đã bỏ
qua câu về Thiên Mã.

**Chọn nói hẹp lại, không kể thêm sao nhỏ vào bảng.** Đưa thêm hơn 80 tên sao không kèm nghĩa là mời máy viết tự đặt nghĩa (ADR-0021, 0028). Phần
đầu bảng nay là:

```
12 cung. Bảng ghi đủ vị trí của các sao sau đây, nên sao nào trong số này không ghi ở một cung thì KHÔNG có ở cung ấy:
  · Tử Vi, Thiên Cơ, … (mười bốn chính tinh)
  · Tả Phù, Hữu Bật, Văn Xương, Văn Khúc, Thiên Khôi, Thiên Việt
  · Kình Dương, Đà La, Hỏa Tinh, Linh Tinh, Địa Không, Địa Kiếp, Lộc Tồn
  · Tuần, Triệt
Các sao nhỏ khác không ghi trong bảng: chỉ nhắc tới một sao nhỏ khi các phần bên dưới ghi rõ nó ở cung nào.
```

- Tên sao ở phần đầu lấy từ chính ba bảng dựng nên mười hai hàng (`chinh_tinh`, `phu_tinh`, `sat_tinh`), không gõ tay. Lá thiếu nhóm nào thì phần
  đầu không hứa nhóm ấy.
- Mỗi nhóm một dòng, và phải giữ như vậy. Bộ lọc sau khi viết (`bien_tap.bo_hoa_la`) giữ câu "X hóa Lộc" khi có một dòng dữ liệu chứa cả tên X lẫn
  chữ "lộc". Dồn mọi sao vào một dòng thì chữ "Lộc" của "Lộc Tồn" đứng chung dòng với mười tám sao mang được Hóa, và câu gán Hóa sai lọt lưới.

**Đo sau khi sửa** (cùng 120 lá giả): phần đầu và mười hai hàng khớp lá ở cả 120 lá. 388 câu về sao nhỏ ở các phần dưới bảng, câu nào cũng nói về
sao thật sự đứng ở cung đang đọc. Phần đầu bảng dài thêm 479 ký tự; cả khối dữ liệu dài trung bình 6.021 ký tự.

**Kiểm.** `tests/test_la_cho_sage.py` thêm ba bài (27 bài): phần đầu kể đúng các sao của ba bảng và mười hai hàng khớp lá theo cả hai chiều; không
dòng nào của phần đầu làm câu gán Hóa sai lọt bộ lọc; lá thiếu nhóm sao thì phần đầu không hứa nhóm ấy. Bài kiểm cũ "sage thấy đủ mười hai cung" nay
tìm mười bốn chính tinh trong mười hai hàng, vì phần đầu cũng có tên sao. Phá thử bảy cách sửa sai (trả dòng đầu cũ; dồn các nhóm vào một dòng; hứa
Tuần, Triệt khi lá không có; bảng bỏ nhóm sát tinh; bỏ dòng nói về sao nhỏ; bảng thêm sao lẻ; phần đầu kể thiếu một sao): bài kiểm bắt cả bảy.

**Tìm ra trên đường, không nằm trong tệp này, đã chuyển cho phiên Tử Vi:**

- `bien_tap.bo_hoa_la` xét theo từng dòng nên thưa hơn lời mô tả của chính nó ("chỉ giữ khi dữ liệu có một dòng ghi đúng sao ấy với đúng Hóa ấy").
  Trên 360 khối ấy, khối nào cũng còn ít nhất một cặp (sao, Hóa) sai mà bộ lọc giữ: 3.012 trên 22.355 cặp sai có thể viết (13,5%), trung bình 8,4
  cặp mỗi khối. Nguyên do, tính theo dòng đầu tiên làm cặp ấy lọt: sao đứng cùng cung với một sao mang Hóa nên nằm chung một hàng của bảng (1.323);
  tên cung "Quan Lộc" và sao "Lộc Tồn" có chữ "Lộc" (908); câu sách dùng "lộc", "quyền", "khoa", "kỵ" theo nghĩa thường hoặc nêu "Hóa Kỵ" như một
  điều kiện (781). Hàm này cũng đứng sau các bài viết qua `bien_tap.viet`; ở đó chưa đo.
- "Quan Phù" là tên của hai sao ở hai vòng (vòng Thái Tuế và vòng Bác Sĩ). Câu "Quan Phù ở cung Tài Bạch" hiện khi một trong hai sao đứng ở cung ấy
  (23 trên 120 lá). Phải mở sách xem câu ấy nói về sao nào.

**Bài học.** Lời phủ định trong lời dặn máy viết ("sao ngoài bảng này là không có") chỉ được rộng đúng bằng thứ bảng thật sự kể, và tên phải lấy từ
dữ liệu dựng bảng. Lỗi này lộ ra từ một câu về Thiên Mã, đo nhiều lá mới thấy gần hai phần ba số khối tự trái nhau. Sửa một dòng của lời dặn thì
phá thử cả bộ lọc đứng sau nó: gom tên sao về một dòng là mở lại lỗ cho câu gán Hóa sai. Con số ước lượng cũng phải đếm lại: phần đầu bảng dài
thêm 479 ký tự, bản nháp của mục này ghi "chừng 330".

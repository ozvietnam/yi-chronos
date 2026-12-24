# Kế hoạch dọn sạch mảng Tử Vi

CEO giao 23/12/2026: *"Soi việc, thư viện, kho tri thức, kho luật gốc xem. Còn việc gì, lập kết hoạch dọn sạch mảng tử vi giúp anh."*

Nối tiếp [báo cáo rà soát 22/12](RA-SOAT-TU-VI-2026-12-22.md); thay cho phần "thứ tự đọc đề xuất" ở mục 11 của báo cáo ấy.

Trạng thái: **CEO chốt 23/12** ("Chốt kết hoạch 5 đợt. Triển khai luôn."). Kết quả đợt 1: [ADR-0022](../decisions/0022-tu-vi-cua-vao-bai-luan.md); đợt 2: [ADR-0025](../decisions/0025-so-luat-goc-tu-vi-va-phai-tu-hoa-toi-moi-man-hinh.md). Số đo lấy ngày 23/12, chỉ đọc, chưa sửa gì; kho máy phát triển, đã đếm lại cửa vào
bài luận trên kho máy chủ và thấy cùng tình trạng. "180 lá" là 180 ngày sinh mẫu đã
dùng để thử phần Mười hai cung ở đợt 8.

## 1. Bốn chỗ đã soi

### Việc còn dở

Phần lớn mục Tử Vi còn mở trong `docs/roadmap.md` gom được vào năm đợt ở mục 2; ba việc chỉ CEO làm được (mục 3).
Hai việc trong sổ thật ra đã xong trưa 23/12 ở một phiên khác, CEO đã duyệt: áp gói «Toàn Thư» quyển 2 lên kho máy chủ, và hạ dấu 6.998 ý từ bản phiên âm
(lô `phien_am-20261223`).

### Thư viện sách

| Số đo | Giá trị |
|---|---|
| Thư mục sách Tử Vi đã đọc thành chữ theo trang | 71 |
| Trong đó là bản chép của cuốn khác (trùng từ 89% số chữ) | 10 |
| Bộ sách và kênh video đã tách thành ý | 13, trong đó 8 bộ nối vào bài luận |
| Mục Tử Vi trong danh mục (`books.json`) | 60, gần như đều còn ghi "bước 1" |

- «Tam Hợp Phái» quyển 1 và 2 thật ra là **«Trung Châu Tử Vi Đẩu Số, Tam Hợp Phái»** của Nguyễn Anh Vũ: phần chữ của bộ Trung Châu trong kho
  nằm 84% trong quyển 2. Quyển 2 đang là nguồn lớn nhất của bài luận. **Quyển 1 (860 trang) đã đọc thành chữ mà chưa tách ý nào**; bản quét
  xấu, máy ước đúng chừng 90,8% số từ, 108 trang hỏng.
- «Luận giải các chính tinh» có 67% chữ trùng «Hàm Số».

### Kho tri thức

| Số đo | Giá trị |
|---|---|
| Ý Tử Vi trong kho | 42.459 |
| Đã duyệt / chưa duyệt / đã loại | 26.180 / 13.364 / 2.915 |
| Ý chép lại câu trích đã có trong cùng cuốn | 14.958 (35%) |
| Ý thật sự tới khách ở 180 lá | 2.172 |

Ba lỗi, xếp theo độ nặng:

1. **Cửa vào bài luận không xét dấu duyệt, và một bộ bị loại oan.** `engine/tu_vi/cung_sao_mapping.py` không đọc dấu duyệt, nên 980 ý của bộ
   `tu-vi-dau-so-toan-thu-zh` mang dấu loại vẫn tới khách (101 ý ở 180 lá, chừng 5 lượt mỗi lá). Lý do loại ngày 02/07 ghi là "đoạn rỗng, bịa
   100%", vì đoạn chứa chúng trong kho trống. So lại với chữ sách: **913 trên 980 câu khớp từ 60% trở lên**, chỉ 9 câu dưới 30% và phần lớn là mẩu
   vụn. Vậy là lời sách thật, mất chỗ dẫn. Nhưng chúng là phiên âm Hán Việt, loại chữ hay làm hiểu ngược nghĩa.
2. **Phần lớn ý đã duyệt bị chặn ngoài cửa.** Cửa chỉ nhận ý do hai loại máy cũ tách ra (`sub-agent…`, `legacy-q1q3-ingest`): 4.495 ý đã
   duyệt vào được, **21.685 ý đã duyệt của chính 8 bộ ấy đứng ngoài**. Bỏ trùng còn 13.790 câu chưa có trong cửa. Đây là lý do chính khiến kho
   lớn mà bài mỏng. Không mở toang được: thẻ của nhóm này lẫn lộn (tên chi ghi vào ô cung, "không rõ" ghi như tên sao).
3. **Nhãn "Diễn giải" chưa đủ rõ.** Ở phần chính, 43% lượt câu không khớp nguyên văn sách (36,6% máy viết lại hoặc đúc kết từ video, 2,8%
   không tìm thấy nguyên câu, 3,9% mất chỗ dẫn). Nhãn có, nhưng nhỏ, nằm ở dòng nguồn; nhóm "câu khác, để nguyên văn" thì không có nhãn. Các câu
   "không thấy" xem thử phần lớn là câu ghép nhiều đoạn sách bằng dấu ba chấm.

### Kho luật gốc

Kho luật là 25 bảng ở `data/tu_vi/` cùng các phép an sao trong `engine/tu_vi/an_sao.py`.

| Phần | Đã chắc | Chưa chắc |
|---|---|---|
| Phép an sao | 23 phép có test chép quyết quyển 2 «Toàn Thư», thêm Triệt, cung Mệnh, năm hình Cục, 114 lá mẫu | 29 trên 46 hàm không ghi tên sách trong mã. Lộc Tồn, Kình Đà, Khôi Việt, Hỏa Linh, Cô Thần, Quả Tú, Tam Thai, Bát Tọa, Mệnh chủ, Thân chủ chưa nằm trong bảng test theo sách |
| Độ sáng | hai bảng chép nguyên từ sách, có trang | chưa chọn được theo phái trong bài luận |
| Tứ Hóa | năm bảng theo phái | bài luận, chân dung, đọc sâu vẫn dùng bảng mặc định; chưa có lời về gốc |
| Cách cục | `cach_cuc_toan_thu.json` có trang sách từng cách | 40 cách ở `cach_cuc_named.json` không ghi nguồn; bốn máy tìm cách cục song song |
| Nguyên lý | 141 lối dẫn, 93 lối sách nói thẳng | 56 trên 114 ý nhiều sách cùng nói chưa có lời vì sao |
| Bảng thừa | | ba bảng không mã nào đọc: `alias_mining_report`, `ngu_uan_founder_focus_reading`, `sao_dinh_nghia_co_nguon` |

Sổ quyết định cũng cũ: các quyết định 0014 tới 0018 còn ghi "chờ gộp" (hoặc tương tự) dù đã chạy trên máy chủ.

## 2. Năm đợt dọn

Mỗi đợt một yêu cầu gộp riêng, đợt trước xong mới sang đợt sau. Không đợt nào xóa lời sách: ý trùng thì gom, ý kém thì hạ dấu, có sổ để quay lại.

### Đợt 1. Sửa cửa vào bài luận (làm ngay được)

- 980 ý bị loại oan: phần thuộc quyển 1 thay bằng câu dịch từ chữ Hán đã có; phần quyển 3 gỡ dấu loại, ghi lại chỗ dẫn, hiện kèm "bản phiên âm, chưa
  soát" tới khi có quyển 3 chữ Hán (đợt 4). Mẩu vụn thì loại thật.
- Mọi đường đọc kho cùng xét dấu duyệt; test cấm trả ý mang dấu loại.
- Nhãn "Diễn giải" hiện ngay cạnh câu, có ở cả nhóm "câu khác".
- Soát thẻ của 21.685 ý ngoài cửa bằng luật cố định, sửa thẻ sai, rồi mở cửa từng bộ, Trung Châu trước.

*Xong khi:* 0 ý mang dấu loại ở 180 lá; mỗi bộ mở thêm được đọc tay 100 câu mới, không quá 2 câu lạc lá; phần mở sẵn của bài không dài thêm.

### Đợt 2. Một sổ luật gốc

- Một sổ duy nhất cho mọi phép an sao và mọi bảng: luật gì, sách nào, trang nào, phái nào nói khác, test nào giữ. Luật thiếu dòng thì cổng kiểm tra báo đỏ.
- Đối chiếu nốt các phép chưa có test theo sách. Lệch thì sửa máy hoặc ghi rõ hai phái.
- Bốn máy cách cục về một; 40 cách chưa nguồn thì tìm nguồn, không ra thì ghi "chưa có nguồn" và không trình bày như lời sách.
- Bài luận, chân dung, đọc sâu theo đúng phái Tứ Hóa và bảng độ sáng khách chọn; lời dẫn Hóa Kỵ xét độ sáng (quyển 2, tr. 124).

*Xong khi:* mọi luật đang chạy có nguồn hoặc ghi rõ là chưa có; đổi phái ở lá số thì mọi màn hình đổi theo.

### Đợt 3. Dọn kho và thư viện

- Gom 14.958 ý trùng câu trích: giữ một ý đại diện, các ý kia trỏ về.
- Nối bộ «Toàn Thư» dịch từ chữ Hán (quyển 1 và 2, 3.316 ý, đã có trên cả hai kho mà chưa ý nào tới khách) vào bài luận, thay cho bản phiên âm.
  Phải soát trước: cả bộ còn ở mức chưa duyệt.
- Danh mục thư viện: gom 10 bản chép, đặt lại tên bộ Trung Châu, mỗi cuốn hiện đúng đã đọc / đã tách ý / đã tới bài luận, máy tự đếm.

*Xong khi:* hỏi "cuốn này dùng tới đâu" thì có một chỗ trả lời, khớp với kho.

**Kết quả 23/12 (ADR-0029):** danh mục 59 bộ ở tab Thư viện, máy tự đếm; quyển 2 phần cung Mệnh và vận 10 năm đã vào bài (464 mục đọc tay). Ý trùng: đo
ra không câu nào lặp tới khách, nên để nguyên, không ghi gì vào kho. Nợ quyển 1 đã trả 24/12 (289 dòng);
"các cung khác của quyển 2" là ghi nhầm, phần ấy nằm ở quyển 3 và đã vào bài ở đợt 4 (ADR-0038).

### Đợt 4. Sách đáng đọc tiếp

Thứ tự em nhận định, cổ văn trước, rồi tới chỗ bài đang mỏng:

1. «Toàn Thư» chữ Hán quyển 3 và 4 (từ trang tệp 143): đang dở, đọc nốt là trọn bộ gốc.
2. «Trung Châu» quyển 1: đôi với cuốn đang nuôi bài luận nhiều nhất. Bản quét xấu nên tách từ các trang sạch trước.
3. «Cách xem vận hạn hàng năm» (352 trang) và hai cuốn Tứ Hóa của Chiến Nguyễn: phần vận hạn.
4. «Tân Biên» phần 2 (284 trang): cùng bộ với bảng độ sáng mặc định.

Các cuốn còn lại để tra, chưa tách. «Tường Tế» bản hiện có dịch máy hỏng, không dùng.

*Xong khi:* mỗi cuốn đi trọn đường: tách ý, ghim nguồn, soát, vào bảng "các sách gặp nhau", tới được bài luận.

**Kết quả 23/12 (ADR-0030):** sáu bảng mới, 2.165 dòng chép tay có số trang: Toàn Thư quyển 3 trọn, Tân Biên phần 2, Hàm Số phần hạn (là gốc của cuốn "Cách xem
vận hạn"), bốn mươi Hóa diệu của Trung Châu quyển 1. Quyển 4 Toàn Thư là mẫu thơ điền chỗ trống nên không đưa; hai cuốn Chiến Nguyễn để tra vì máy chưa có phép phi
hóa. Nợ phần thân Trung Châu quyển 1 đã trả 24/12: 1.115 dòng rút gọn (ADR-0038).

### Đợt 5. Nguyên lý gốc và dọn mã

- Đọc 56 ý chưa có lời vì sao, từ cung Phu Thê; gốc của Tứ Hóa; "người năm X ở cung Y" nói theo Lộc Tồn, Kình Dương của can năm.
- 19 cổng không màn hình nào của trang gọi: hai cổng dành cho app chat thì giữ, 17 cổng kia xét từng cái rồi mới bỏ.
- Các đời máy luận Phu Thê gộp về một; tách màn hình lá số (3.719 dòng) thành phần nhỏ. Làm sau khi phiên đang viết lại bài đọc
  sâu (nhánh `feat/doc-sau-cau-sach-that`) gộp xong, vì hai việc đụng cùng tệp.
- 409 MB ảnh lá bài nằm trong kho mã: chuyển ra ngoài, chỉ giữ bản nhẹ trang đang dùng. Hỏi CEO trước khi bỏ tệp nào.
- Cập nhật trạng thái các quyết định 0014 tới 0018.

*Xong khi:* mỗi ý trong 56 ý có lời dẫn, hoặc ghi rõ đã đọc mà không dẫn được; không còn mã Tử Vi nào không ai gọi mà thiếu lý do giữ.

**Kết quả 23/12 ([ADR-0032](../decisions/0032-goc-tu-hoa-va-don-ma-tu-vi.md), [vòng 6](NGUYEN-LY-GOC-vong-6-tu-hoa-va-sao-phu.md)):** lối dẫn từ 141 lên 397, thêm mười tám sao phụ;
71% ý nhiều sách cùng nói có lời vì sao (trước 29%); 147 cặp chưa dẫn được đều ghi lý do. Bỏ 26 cổng; máy Phu Thê còn một gói; trang lá số tách thành tám khối. Bài 99 xu và
mục tình duyên theo bảng Tứ Hóa khách chọn. Ảnh lá bài: mới có [đề xuất](DE-XUAT-ANH-LA-BAI-2026-12-23.md), CEO chốt cất ở máy chủ công ty, xong ngày 24/12 ([ADR-0035](../decisions/0035-anh-goc-la-bai-ve-may-chu-cong-ty.md)).

## 3. Hai việc chỉ CEO làm được

| Việc | Vì sao cần |
|---|---|
| Nhập khóa Gemini hoặc DeepSeek ở ⚙️ Cài đặt | Đợt 4 tách ý nhanh hơn, không giành hạn mức với trang thật (nay chỉ còn MiniMax chạy) |
| Duyệt thứ tự sách ở đợt 4 | Tách ý là phần tốn máy nhất |

## 4. Chưa soi được

- Phái Thiên Kỷ (Nghê Hải Hạ): 169 đoạn nguyên văn, mới có 6 ý; kết quả tách trên máy GPU chờ duyệt.
- Phần luận Phu Thê, Tử Tức, hợp hôn đi đường riêng, chưa kiểm có đọc ý mang dấu loại hay không. Đợt 1 quét hết các đường đọc kho.

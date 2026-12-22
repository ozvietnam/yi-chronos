# ADR-0011: Đọc cả thư viện: lớp chữ trước, hai máy Google sau, có thang đo độ đúng; bản đọc lại dùng để soát dữ liệu cũ và thử máy an sao

- **Ngày:** 2026-12-23
- **Người/AI quyết:** CEO giao (22/12, trước khi nghỉ): *"Bật chế độ tự hành dùng google đọc sách cho hiệu quả nhé… Một dev khác đang nâng cấp mảng tử vi, em có thể làm cùng phần đọc sách và xây từ điển cùng với bạn ấy."* · Claude làm trong đêm, không hỏi lại
- **Trạng thái:** đã chạy trên cả thư viện sách; là cách làm mặc định khi cần chữ theo trang của một cuốn
- **Liên quan:** [ADR-0008](0008-chu-han-sach-quet-hai-may-doc-bo-phieu.md) (hai máy đọc, bỏ phiếu: quyết định này mở rộng từ một cuốn ra cả thư viện) · [ADR-0007](0007-sach-co-hinh-ve-lai-hinh-truoc.md) (hình trước, chữ sau) · [ADR-0010](0010-tu-vi-cau-sach-phai-hop-la-va-bang-do-sang-co-nguon.md) (bảng độ sáng có nguồn, do phiên Tử Vi lập) · `CLAUDE.md` Iron Rule #1 (tìm cái có sẵn trước) và #5 (bookflow, bước 4)

## Bối cảnh

ADR-0008 làm cho một cuốn chữ Hán. Thư viện có hơn một trăm tệp sách, phần lớn tiếng Việt, và mới 7 cuốn Tử Vi đã tách ý.
Ba điều chưa biết khi bắt đầu: cuốn nào đã có chữ sẵn trong tệp, máy đọc đúng được bao nhiêu trên sách tiếng Việt in xấu,
và bản đọc lại có dùng được vào việc gì ngoài "có thêm chữ".

## Quyết định

1. **Lớp chữ trước, máy đọc sau** (Iron Rule #1). `scripts/trich_lop_chu.py kiem-ke` xếp từng tệp vào một trong ba loại:
   có lớp chữ, lớp chữ hỏng, không có lớp chữ. Chỉ loại sau mới gửi máy đọc. Sách Việt cũ gõ bằng bộ mã VNI / TCVN3 được
   giải mã về Unicode, kể cả khi một trang trộn hai bộ mã (giải theo từng dòng). Tệp nửa có chữ nửa quét thì ghép hai nguồn
   theo trang (`ghep`).
2. **Một khuôn chung cho mọi cuốn:** `data/yi_publishing/doc_gg/<tên-sách>/trang.jsonl`, mỗi dòng một trang
   (`trang_pdf`, `chu`, `nguon` = `lop_chu` | `gg2may` | `gg1may`), kèm `sach.json`. Người và máy sau này chỉ cần biết một khuôn.
3. **Sách quét: hai máy, Document AI làm nền.** Tiếng Việt thì so theo từ, chỗ lệch hỏi kho chữ của chính thư viện
   (từ nào có trong kho thì thắng). Hai máy chỉ khác **thứ tự đọc** (cùng cụm chữ, khác chỗ đứng) thì không tính là lệch.
4. **Độ đúng phải đo, không ước.** Bộ thử 330 trang có đáp án: lấy trang có lớp chữ sạch, in ra ảnh, làm mờ theo bảy mức,
   cho máy đọc rồi so với đáp án. Từ đó có **thang quy đổi** mức khớp giữa hai máy → độ đúng của bản hợp
   (`THANG_DUNG`, `uoc_dung`, `hang_trang` trong `scripts/doc_sach_gg.py`). Mỗi cuốn có báo cáo: bao nhiêu trang sạch,
   dùng được, kém, hỏng.
5. **Bản đọc lại là công cụ soát dữ liệu cũ.** Hai máy cùng đọc ra một dòng khác với dòng đang nằm trong kho thì dòng trong
   kho đáng ngờ (`scripts/doi_chieu_dieu_van.py`, chạy trên bảng điều văn Thiết Bản). Chỉ báo cáo, **không ghi vào kho**.
6. **Từ điển phải có trang nguồn** (`scripts/tu_dien_tu_vi.py`, kết quả ở `data/tu_dien_co_nguon/`): bảng độ sáng chép từng ô
   kèm trang; cặp chữ Hán – Hán Việt rút từ sách song ngữ và được neo vào bản chữ Hán của «Toàn Thư» (`neo-han`);
   chỉ mục thuật ngữ kèm chỗ có câu định nghĩa. Không gặp thì ghi 0, không đoán.
7. **Sách cổ tự mang bộ thử cho máy an sao.** «紫微斗数全书» có 114 lá số mẫu và năm hình an sao Tử Vi theo Cục. Chép ô
   giữa của từng lá (năm, tháng, ngày, giờ, Cục) và 150 ô của năm hình, rồi cho `engine/tu_vi/an_sao.py` tính lại. Chỗ
   máy và sách khác nhau thì **mở ảnh từng lá để phân xử**, ghi căn cứ; không sửa máy theo sách, không sửa sách theo máy.
8. **Hai phiên cùng làm một mảng thì chia theo tệp.** Phiên đọc sách không đụng `engine/`, `api/`, `client/`, `data/tu_vi/`,
   kho ý; chỉ thêm mã đọc sách, test, `docs/` và `data/tu_dien_co_nguon/`. Kết quả gặp nhau qua kho mã và có test so chéo.

## Phương án đã cân nhắc

| Phương án | Vì sao không chọn |
|---|---|
| Gửi mọi tệp cho máy đọc | 72 cuốn đã có chữ sẵn trong tệp; đọc lại vừa tốn vừa kém bản gốc |
| Chỉ dùng một máy | Trang sạch thì hai máy ngang nhau, nhưng một máy thì không có mức khớp, tức không biết trang nào hỏng |
| Phóng to ảnh gấp ba và làm nét trước khi đọc | Đã thử trên trang mờ: không khá hơn |
| Bỏ phiếu chữ Hán bằng kho cặp chữ | Đã thử: chỉ đúng 30–61% số lần, tệ hơn giữ bản nền |
| Nhờ LLM dọn chữ sau khi đọc | LLM bịa và kéo chữ hiếm về chữ thường gặp (bài học 22/12); việc cơ bắp không dùng Claude |
| Máy đọc chạy tại chỗ (qwen-vl) | Chậm hơn nhiều lần; đêm nay cần đọc hơn 15.000 trang |
| Sửa bảng điều văn theo bản đọc lại | Bản đọc lại cũng có lỗi; ghi vào kho là quyết định của CEO |

## Kết quả đo

| Việc | Số đo |
|---|---|
| Sách đã có chữ sẵn | 72 cuốn, 18.173 trang lấy thẳng từ lớp chữ; 20 cuốn trong đó gõ bằng VNI / TCVN3 |
| Sách quét đã đọc bằng hai máy | 41 cuốn, 15.677 trang trong một đêm, không lô nào hỏng (xem mục "Con số chốt") |
| Trang sạch (bộ thử) | Document AI đúng 97,5% số từ, Vision 97,6%, bản hợp 97,7%; mức khớp 0,99 |
| Trang mờ nặng | Document AI 93–94%, Vision 82%: Document AI bền hơn hẳn, nên làm nền |
| Trang rất xấu (mức 4, 5) | Document AI 35% và 16%; phải tìm bản quét khác, máy không cứu được |
| Thang quy đổi | mức khớp 0,97–1,00 → đúng 98,2%; 0,90–0,97 → 97,3%; 0,80–0,90 → 94,0%; 0,70–0,80 → 90,8%; 0,60–0,70 → 87,1%; dưới 0,40 → dưới 60% |
| Bảng điều văn Thiết Bản (12.009 điều) | 65,7% hai máy đọc ra đúng như kho; 1.440 điều (12,1%) hai máy cùng đọc ra một dòng khác. **Đính chính 23/12:** ước "một phần mười sai" ghi ở đây là sai, lỗi thật lớn hơn và ở số điều (3.259 số mang câu của số khác), xem [ADR-0013](0013-thiet-ban-so-dieu-theo-vi-tri-in.md). Bản đồ giải (6.758 điều): 88,6% đúng, 250 điều (3,7%) đáng ngờ. Chi tiết: [`DOI-CHIEU-DIEU-VAN-THIET-BAN.md`](../design/DOI-CHIEU-DIEU-VAN-THIET-BAN.md) |
| Bảng độ sáng | «Tân Biên» 168/168 ô; danh sách quyển 3 «Toàn Thư» 130 ô (phủ cả 7 ô hình quyển 2 in hỏng; 105/123 ô trùng hình). Bản «Tân Biên» chép ở đây và bản của phiên Tử Vi trùng nhau 168/168 ô |
| Từ điển | 386 cặp chữ Hán – Hán Việt (228 cặp gặp trong «Toàn Thư» chữ Hán; 98 trên 128 từ chắc); 670 thuật ngữ gặp trong 106 cuốn, 400 thuật ngữ có câu định nghĩa kèm trang |
| Năm hình an Tử Vi theo Cục | 150/150 ô trùng phép chia và trùng máy; Thiên Phủ đối Tử Vi 12/12 |
| 114 lá số mẫu | Cục máy tính = Cục sách in ở 100/113 lá (1 lá khuyết chữ). 13 lá lệch đã mở ảnh: 4 lá nhãn in lầm nửa chữ, 2 lá nhãn sai (vị trí Tử Vi vẽ trong lá khớp máy), 4 lá dòng ngày sinh in sai một chữ, 3 lá chưa phân xử được. Soát tiếp lá vẽ (cắt ô máy chỉ, xem bằng mắt): nhãn cung Mệnh đúng ô ở 107 lá (110 sau khi sửa dòng sinh theo đề xuất); hai chữ 紫微 đúng ô ở 97 lá (100 sau khi sửa), 4 lá bản khắc sót hai chữ, **6 lá ngày in không khớp lá vẽ** (Cục không phụ thuộc ngày nên phép thử Cục không thấy). **Không lá nào cho thấy máy sai.** Chi tiết: [`TOAN-THU-HAN-HINH-VA-LA-SO-MAU.md`](../design/TOAN-THU-HAN-HINH-VA-LA-SO-MAU.md) |
| Hình «Toàn Thư» chữ Hán | 66 trang có hình (xem bằng mắt cả 347 trang); vẽ lại hai hình: Tử Vi theo Cục và ngày sinh, Tử Vi – Thiên Phủ đối nhau (`docs/hinh/tu-vi-toan-thu/`) |

## Hệ quả

- **Được:** chữ theo trang của gần cả thư viện trong một khuôn; biết cuốn nào, trang nào tin được bao nhiêu; một bộ thử
  114 lá số và 150 ô lấy từ chính sách gốc, chạy trong cổng kiểm tra, ai sửa máy an sao làm lệch là biết ngay; bảng độ sáng
  và từ điển có trang nguồn; phát hiện bảng điều văn Thiết Bản có lỗi (mức độ thật: ADR-0013).
- **Mất:** `data/yi_publishing/doc_gg/` nặng thêm và không vào git (chữ của sách còn bản quyền), máy khác muốn dùng phải
  chép; thang quy đổi đo trên trang làm mờ nhân tạo, trang hỏng kiểu khác (ố, nghiêng, chữ viết tay) có thể lệch thang.
- **Còn nợ:**
  1. **Chưa có cuốn nào được "đọc sâu".** Đêm nay là máy đọc chữ, chép bảng và dựng từ điển; chưa tách ý, chưa nạp kho,
     chưa thêm cuốn nào vào danh mục sách. Ba việc ấy chờ CEO quyết.
  2. Hai cuốn Tử Vi tiếng Việt bản quét xấu («Tử vi nghiệm lí», «Tam Hợp Phái» quyển 1) cần bản quét khác.
  3. ~~Bảng điều văn Thiết Bản: mới báo cáo, chưa sửa.~~ Đã sửa bảng «铁板神数» theo ADR-0013; bảng «图解» còn nợ.
  4. 114 lá số mới chép ô giữa và soát hai điều trong lá vẽ (nhãn Mệnh, chữ 紫微); các sao khác trong 12 ô chưa chép (đây mới là
     bộ thử cho toàn bộ phép an sao; máy đọc gộp chữ dọc qua ô nên phải chép bằng mắt). 3 lá chưa phân xử; 6 lá lệch ngày cần bản in khác để đối chiếu.
  5. Tên người trong lá số đọc ở 150 dpi, chữ hiếm có thể lầm; trang in 85–86 của «Toàn Thư» chưa vẽ lại.
  6. Danh mục hình mới làm kỹ cho «Toàn Thư» chữ Hán; các cuốn Tử Vi tiếng Việt mới có bước sàng bằng máy, chưa xem bằng mắt.
     Bộ sàng theo nét kẻ viết cho sách chữ Hán, sang sách Việt in xấu thì nghi quá rộng: cần chỉnh ngưỡng theo từng cuốn.
  7. 30 trên 128 "từ chắc" của từ điển không gặp trong «Toàn Thư» (phần lớn là cách nói của sách đời sau: 四化, 同宫…);
     muốn neo tiếp phải có bản chữ Hán của các sách ấy.
  8. Kho chữ dùng để bỏ phiếu chưa dựng lại sau khi giải mã lại bộ mã cũ; dựng từ mọi tệp thì lẫn chữ Hán (đã thử, đã trả về bản cũ):
     phải lọc theo bảng chữ cái tiếng Việt rồi hợp nhất lại 35 cuốn.

## Thêm sau khi chốt: bảng Tứ Hóa theo sách

Rút từ kho chữ: 22 tệp sách chép cả bảng Tứ Hóa. Sáu can mọi sách chép như nhau và trùng máy; Canh, Nhâm, Mậu, Tân có hơn một cách chép.
Ở can Nhâm máy ghi Tả Phù còn cả ba tệp «Toàn Thư» ghi Thiên Phủ. Chỉ ghi lại, không sửa máy: [báo cáo](../design/TU-HOA-THEO-SACH.md).

## Con số chốt (23/12, 18:00 UTC)

| | |
|---|---|
| Kho chữ theo trang | 114 cuốn, 34.142 trang, 58,1 triệu ký tự (`data/yi_publishing/doc_gg/MUC-LUC.md`, ngoài git) |
| Từ lớp chữ | 72 cuốn, 18.173 trang |
| Từ hai máy Google | 42 cuốn, 15.968 trang (41 cuốn đêm nay + Hoàng Cực quyển thượng của ADR-0008); cuốn Âm Dương Ngũ Hành (Lê Văn Sửu) ghép 193 trang lớp chữ với 58 trang máy đọc |
| Sổ dùng của công cụ | đêm nay Document AI 15.960 trang, Vision 15.961 trang (15.677 trang sách + bộ thử); cả ngày 22/12: 16.463 và 16.458 trang. Theo giá niêm yết chừng 1,5 USD một nghìn trang mỗi máy: ước 47–48 USD tín dụng (số ước, hoá đơn thật xem ở bảng điều khiển của Google) |
| 35 cuốn tiếng Việt bản quét (13.429 trang) | sạch 10.607 trang · dùng được 1.637 · kém 710 · hỏng 475; ước chung 95,4% số từ đọc đúng |
| Cuốn yếu, cần bản quét khác hoặc xem ảnh trước khi trích | «Nguyên lý chọn ngày theo Bát tự Hà Lạc» (88/177 trang hỏng), «Tứ hóa thực chiến sơ cấp» (26/55), «Nguyên lý chọn ngày theo lịch Can Chi» (74/287), «Tam Hợp Phái» quyển 1 (108 hỏng và 118 kém trên 860), «Tử vi nghiệm lí» (không trang nào sạch), «Số tiền định lập thành» (bảng số, hai máy khác thứ tự đọc) |
| 7 cuốn chữ Hán bản quét | Hoàng Cực thượng và hạ, Thiết Bản (hai bản), «紫微斗数全书», «图解梅花易数», một bộ trang chiếu; cờ còn lại nhiều nhất ở Thiết Bản (12.976 chỗ, sách toàn bảng) |
| Hình sách tiếng Việt | mới sàng bằng máy. Hai tập «Tử Vi hoàn toàn khoa học» có đánh số hình: máy rút được 113 dòng tên hình và bảng (90 dòng trên 87 trang ở tập 1, sót 14 số; 23 dòng ở tập 2, không sót). Các cuốn khác không đánh số hình, bộ sàng theo nét kẻ nghi quá rộng (40–90% số trang), chưa dùng được nếu không xem bằng mắt |

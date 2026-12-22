# ADR-0008: Chữ Hán của sách quét lấy từ hai máy đọc của Google, có bỏ phiếu; hình thì sàng trên ảnh rồi xem bằng mắt

- **Ngày:** 2026-12-22
- **Người/AI quyết:** CEO giao (22/12): *"Quay lại việc dùng công cụ google, kết hợp tài vẽ lại tranh của em. Đi tạo tài sản cho repo đi."* · Claude làm
- **Trạng thái:** đã chạy trọn «Hoàng Cực Kinh Thế Thư Kim Thuyết» quyển thượng (487 trang); là cách làm mặc định cho sách quét từ nay
- **Liên quan:** [ADR-0006](0006-dich-lai-tu-chu-han-chuong-nguyen-ly.md) (dịch lại từ chữ Hán) · [ADR-0007](0007-sach-co-hinh-ve-lai-hinh-truoc.md) (hình trước, chữ sau) · `CLAUDE.md` Iron Rule #5 (bookflow, bước 4)

## Bối cảnh

Chữ Hán đang dùng để dịch lại (ADR-0006) là bản của máy tách trang MinerU. Bản ấy có ba chỗ yếu đã đo được: đọc sai chữ
hiếm của nghề, không biết mình sai ở đâu, và chỉ gắn nhãn hình cho 7 trong 14 trang có hình. CEO đã có lệnh `oz-gg` (đọc
sách quét bằng Vision và Document AI, tiền trừ vào tín dụng dùng thử của công ty) và muốn dùng nó cùng việc vẽ lại hình
để tạo tài sản bền cho kho.

## Quyết định

1. **Mỗi trang đọc bằng hai máy** (Document AI làm bản nền, Vision làm bản đối chiếu), chạy trên máy chủ, không gọi Claude.
   Kết quả thô giữ nguyên theo trang (`tho/tNNNN.<máy>.json`, có toạ độ từng khối chữ).
2. **Hợp nhất bằng bỏ phiếu, không tin riêng máy nào** (`scripts/doc_sach_gg.py hop`). Hai máy lệch nhau thì hỏi bản thứ
   ba (chữ MinerU đã có): hai trên ba thắng. Không ai thắng thì giữ bản nền và **gắn cờ** cho người xem ảnh.
3. **Chữ nghề có luật riêng, mỗi lần sửa đều ghi sổ.** Máy đọc hay kéo chữ hiếm về chữ thường gặp có nét gần giống:
   - lệch đúng một chữ mà một bên là chữ hiếm của nghề (蓍, 姤, 夬, 扐) thì tin bên chữ hiếm;
   - cặp lệch (始 | 后) là dấu hiệu cả hai máy cùng trượt quẻ Cấu 姤;
   - chỗ cả hai máy cùng sai theo một kiểu thì sửa theo bảng, **chỉ sau khi đã soát hết ngữ cảnh trong sách**
     (46 chữ 垢 đều là quẻ Cấu; 9 chữ 扔 đều là 挂扐; 着 / 著 / 蓄 / 菁 chỉ sửa khi đứng trong cụm của phép bói cỏ thi).
4. **Hình không giao cho máy đọc chữ.** Trang có hình được sàng trên chính ảnh quét (`scripts/tim_trang_hinh.py`: vệt
   mực liền dài, tên hình trong chữ, cụm dòng ngắn), ra tờ tổng 40 trang một tờ; **người xem tờ tổng mới là người chốt**.
   Hình thật thì vẽ lại theo ADR-0007.
5. **Dịch máy (`oz-gg dich --llm`) không chạy cho cả cuốn.** Cả cuốn đã có bản dịch cũ; bản dịch máy chỉ là nháp (bịa
   lời chú, sai tên người, đã đo ở lần thử 7 trang). Tiền và công dồn vào chữ Hán sạch và hình.
6. **Chỗ để:** kết quả thô nằm trên máy chủ và trong `data/` (không vào git, vì là chữ của sách còn bản quyền). Vào git:
   mã, test, danh mục hình và **bản SVG của các hình vẽ lại** (`docs/hinh/hoang-cuc/`, không kèm cột của người soạn sách
   ngày nay).

## Phương án đã cân nhắc

| Phương án | Vì sao không chọn |
|---|---|
| Dùng tiếp chữ MinerU | Sai chữ nghề mà không có cờ; đã lộ ở 71 trang dịch lại |
| Chỉ dùng một máy của Google | Mỗi máy sai một kiểu (Document AI: 蓍 thành 着; Vision: rơi chữ, 姤 thành 后); một máy thì không biết mình sai ở đâu |
| Nhờ LLM soát cả cuốn | Tốn Claude cho việc cơ bắp; LLM cũng kéo chữ hiếm về chữ thường gặp |
| Để máy tách trang tìm hình | Chỉ bắt được 7/14 trang đã biết có hình |

## Kết quả đo trên quyển thượng (487 trang)

| Việc | Số đo |
|---|---|
| Đọc hai máy | 974 tệp, 0 lô hỏng, dưới 5 phút; tốn chừng 0,8 USD tín dụng (Document AI 503 trang; Vision 497 trang nằm trong 1.000 trang miễn phí mỗi tháng) |
| Chữ Hán sau hợp nhất | 275.114 chữ; hai máy lệch nhau 2.971 chỗ (1,1%) |
| Tự phân xử được | 414 chỗ bằng bỏ phiếu và luật chữ hiếm; 148 chỗ sửa theo bảng chữ nghề |
| Còn gắn cờ | 955 chỗ trên 222 trang; 510 chỗ nằm ngay ở trang có hình hoặc bảng, nặng nhất là mục lục và bảng số (tr.20, 22, 63, 230, 273, 355, 461) |
| Sàng hình | máy nghi 83 trang; bắt 29/29 trang có hình vẽ; bảng 27/34 (sót bảng xếp bằng chữ: tr.91, 129, 231, 232, 330–332) |
| Danh mục hình cả cuốn | 36 hình có đánh số, 34 trang bảng: [`docs/design/HOANG-CUC-DANH-MUC-HINH.md`](../design/HOANG-CUC-DANH-MUC-HINH.md) |
| Hình vẽ lại | tám hình (thêm hình 8: Hà Đồ, Lạc Thư, số cỏ thi và số quẻ, tr.306–308) |

## Hệ quả

- **Được:** chữ Hán sạch hơn và biết chỗ nào còn ngờ; danh mục hình cả cuốn; hình vẽ lại nằm trong kho, mở trên GitHub
  là xem được.
- **Mất:** thêm một bước chạy trên máy chủ; bảng chữ nghề phải soát lại khi sang sách khác (luật viết cho sách Dịch).
- **Còn nợ:**
  1. 955 chỗ gắn cờ chưa ai xem ảnh. Hơn nửa nằm ở trang có bảng và hình; vẽ lại trang nào thì xử lý luôn trang ấy.
  2. Ký hiệu quẻ in lẫn trong dòng chữ bị đọc thành 三, 兰, 鑫: chưa lọc.
  3. `han/pNNNN.json` mới chưa thay chữ MinerU trong bước dịch lại (ADR-0006); 71 trang đã dịch chưa đối chiếu lại với
     chữ mới.
  4. Lúc lập quyết định này còn 23 trang có hình vẽ và 24 trang bảng chưa vẽ lại; con số hiện hành xem ở danh mục. Thứ tự vẽ:
     Ngoại Thiên chương 2 (17 hình Tiên Thiên) trước.
  5. Bộ sàng hình sót bảng xếp bằng chữ; hiện phải nhờ mắt.

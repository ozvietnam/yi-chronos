# ADR-0044: Mai Hoa đọc bằng bảng câu sách theo điều kiện, theo thứ tự sách dặn

- **Ngày:** 2026-12-24
- **Trạng thái:** CEO duyệt, đã gộp và lên máy chủ 24/12, PR #134 (`a41c0bb1`); phần bổ sung ở cuối trang: PR #140, đã gộp và lên máy chủ 25/12 (`29bee08e`); sáu câu hiện thẳng: CEO chốt 25/12, PR #141, đã gộp và lên máy chủ 25/12 (`65374e02`)
- **Người quyết:** CEO Thắng ("Lập kế hoạch cẩn thận đi rồi làm"); Claude (cách làm)
- **Kế hoạch:** [KE-HOACH-NOI-TRI-THUC-2026-12-24.md](../design/KE-HOACH-NOI-TRI-THUC-2026-12-24.md), bước 2 đến 6

## Bối cảnh
Sách dặn đọc quẻ theo thứ tự: lời Kinh Dịch là chính, rồi Thể và Dụng, rồi điều nghe thấy, sau cùng là dáng người lúc hỏi (tr. 285). Máy cũ:

1. Chỉ có lời của 9 trên 384 hào, nên phần chính gần như luôn vắng.
2. Cộng trừ ba điểm rồi in "ĐẠI CÁT / ĐẠI HUNG". Sách không có phép ấy; "tam yếu" trong sách là tai, mắt và tâm (tr. 290–291).
3. "11 chiêm chuyên đề" phần lớn là luật máy đặt ("Khảm ở Dụng là bệnh thận").
4. Khung «So các quẻ» gõ cứng năm Ngọ, cộng nhiều quẻ thành "trường năng lượng", và nút chạy thử in hai nhãn riêng của chủ trang.
5. Hội đồng không gieo quẻ nào cho Mai Hoa, mà phần tra sách lại đưa cho nó câu về sao Tử Vi, Phá Quân.

## Quyết định
1. **Lời Kinh đủ 64 quẻ, 384 hào** (`data/kinh_dich/`): chữ Hán, lời Ngô Tất Tố kèm trang, và bản dịch lời nay của kho. Một nơi đọc: `core/loi_kinh.py`.
2. **Bảng 231 câu của «Mai Hoa Dịch Số» quyển 2 và 3** (`data/mai_hoa/cau_sach.json`), dịch thẳng từ chữ Hán. Mỗi câu có điều kiện máy kiểm được, chữ Hán và
   số trang. Thêm 40 điều nghe thấy và 19 loại việc do sách kê. Gặp điều kiện lạ thì báo lỗi, không im lặng.
3. **Màn hình đi đúng bốn bước của sách**, không điểm số, không xếp cát hung. Mỗi câu ghi trang; chạm vào thì thấy chữ Hán và gặp ở bao nhiêu phần trăm số quẻ.
4. **Câu nói nặng** giữ đủ. Câu về bệnh, sinh nở, sống chết hiện thẳng (CEO chốt 25/12, xem phần bổ sung); câu chê người bên kia khi hỏi cưới hỏi nằm trong mục gập.
   Câu sống chết và câu chê người không đưa cho máy viết.
5. **Máy viết chỉ nối câu có sẵn.** Nghĩa của Thể, Dụng, Hỗ, Biến và của năm thế sinh khắc do mã đưa. Câu trong ngoặc « » mà lời nhắc không có thì mã gỡ ngoặc.
   Không đưa chữ Hán: có chữ Hán thì máy tự dịch lại lời Kinh ("giữ điều ngay" thành "giữ điều nguyên").
6. **Hội đồng gieo quẻ theo lúc khách bấm hỏi, chỉ khi khách chọn Mai Hoa.** Một việc chỉ hỏi một lần, nên máy không tự gieo thêm.
7. **Môn không có kệ sách riêng trong kho thì không tra kho.**
8. **Bỏ** `interpret.py`, `chiem_topics.py`, cổng `/api/yi-wiki/chiem-topics`, luật điểm và khung cộng quẻ.

## Chỗ sách tự lệch
- Ví dụ quẻ Bĩ hỏi bệnh (tr. 290) cho kết quả sáu hào. So Biến với Thể thì trùng 6 trên 6, so Dụng với Thể chỉ 4 trên 6. Trang bày cả Dụng, hai Hỗ và Biến, theo lời
  tr. 296: Dụng ứng ngay, Hỗ ứng ở giữa, Biến ứng về cuối.
- Cũng ví dụ ấy lấy hỗ của quẻ biến, trong khi phép chung (tr. 283) chỉ cho Càn và Khôn mượn. Máy theo phép chung.

## Lỗi có sẵn tìm ra trên đường
Bài hội đồng và bài hỏi nhanh lưu lại chỉ theo câu hỏi. Hỏi cùng một câu cho người thứ hai trong ngày thì nhận bài của người thứ nhất. Khoá lưu nay gồm cả người
được xem và các môn đã chọn.

## Kiểm
- `scripts/soat_cau_mai_hoa.py`: 271 dòng, dòng nào cũng dò được chữ Hán ở đúng trang (chạy tay, vì bản chữ của sách không nằm trong kho mã).
- `tests/test_mai_hoa_theo_sach.py`: tên hào khớp vạch âm dương ở cả 384 hào; câu nào cũng có quẻ khớp; quẻ khác nhau ra câu khác nhau; ví dụ của sách ra đúng.
- Tệp mẫu của test giao diện do máy chủ sinh, test máy chủ giữ cho khớp.
- Đọc trọn trang ở nhiều quẻ, máy tính và điện thoại, khách lạ và người đã đăng nhập; đọc sáu bài máy viết thật và một lượt hội đồng thật.

## Hệ quả
- Lưu vận và Hà Lạc cũng dùng bảng lời Kinh mới.
- Tệp bảng tĩnh phải đi vào `embedded_data/` của gói Docker: thư mục `data/` trên máy chủ là ổ riêng, che mất bản trong gói.
- Chưa làm: quyển 1 và phần luận chữ, luận hình của quyển 4, 5. Chờ xem khách có dùng Mai Hoa không.

## Bổ sung sau khi đọc trên trang thật (24/12, tối)
Lên máy chủ rồi gieo thử như khách lạ thì lộ hai chỗ bài kiểm không thấy:

1. **Câu về bệnh và sinh nở đăng như mọi câu sách.** Em định đưa bốn câu («bệnh khó khỏi»…) vào mục gập và kèm lời nhắc hỏi thầy thuốc.
   **CEO bác ngày 25/12/2026:** trang chỉ đưa thông tin trong sách, coi như tín hiệu để người xem để ý sức khỏe, không kèm lời nhắc thầy thuốc hay luật y tế.
   Bốn câu ấy vẫn hiện thẳng, và câu nhắc thầy thuốc cũ trong mục gập đã bỏ. Sáu câu nặng nhất («không qua khỏi», «khó giữ mẹ»…) lúc ấy còn ở mục gập;
   hỏi lại thì **CEO chốt cùng ngày: "hiển thẳng".** Nay cả sáu hiện như mọi câu sách (cờ `chi_in` trong bảng), nhưng không đưa cho máy viết, vì máy dễ thêu thành lời phán.
2. **Máy viết nói ngược thế đã tính:** Khảm bị Thể khắc mà viết là khắc Thể. `bo_cau_sai_the` bỏ câu ấy. Thử đủ 384 quẻ hào: 1.536 câu đúng không bỏ oan câu nào,
   câu lật thế không lọt câu nào. Câu giả định, phủ định và lời trích thì để yên.

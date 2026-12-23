# ADR-0015: Cách cục phải đủ điều kiện sách mới được gọi tên; bài đã lưu không dùng chung giữa các tài khoản

- **Ngày:** 2026-12-23
- **Người/AI quyết:** CEO: "Tiếp tục làm theo hướng em gợi ý. Và không cần dừng lại hỏi nhiều lần nhé" · Claude làm
- **Trạng thái:** đã làm trên nhánh `feat/toan-thu-han-quyen-1`, chờ CEO cho gộp. Máy chủ thật vẫn chạy bản cũ.
- **Liên quan:** [ADR-0010](0010-tu-vi-cau-sach-phai-hop-la-va-bang-do-sang-co-nguon.md) (câu sách phải hợp lá) ·
  [ADR-0006](0006-dich-lai-tu-chu-han-chuong-nguyen-ly.md) (dịch lại từ chữ Hán) ·
  [ADR-0011](0011-doc-ca-thu-vien-lop-chu-truoc-hai-may-sau-co-thang-do.md) (nguồn chữ Hán) ·
  [nhật ký đọc quyển 1](../design/tu-vi-toan-thu-quyen-1-tu-chu-han.md)

*Cách cục* là một thế sao mà sách đặt tên, ví dụ «Tử Phủ triều viên». ADR số 0012, 0013, 0014 nằm ở các PR #94, #95, #96.

## Bối cảnh

Đọc quyển 1 «Tử Vi Đẩu Số Toàn Thư» từ chữ Hán thì lộ ra hai lỗi đang chạy trên máy chủ thật:

1. **Ai cũng nhận cùng một danh sách cách cục.** `match_cach_in_chart` so tên sao có mặt trong lá với tên sao trong từ
   điển. Lá nào cũng có đủ các sao, nên 200 ngày sinh ngẫu nhiên ra cùng 30 mục. Danh sách ấy hiện ở màn Cách cục, trang
   Chân Dung, và được đưa vào lời nhắc cho AI viết phê mệnh, kể cả bài trả xu. Từ điển đó lại lập từ bản phiên âm.
2. **Bài của người này hiện cho người khác.** Bài lưu trước khi có tài khoản nằm ở thư mục chung `self/`. Tài khoản chưa
   có bài của mình, và cả khách chưa đăng nhập, đều được trả bài ở đó. Khách vãng lai dùng chung một chỗ lưu. Sửa ngày
   sinh xong vẫn nhận bài viết cho ngày sinh cũ.

## Quyết định

1. **Cách cục lấy từ điều kiện của sách, đối chiếu bằng phép tính.** `data/tu_vi/cach_cuc_toan_thu.json` có 134 cách
   của quyển 1. Mỗi cách có câu chữ Hán, trang, bản dịch, điều kiện bằng lời và điều kiện cho máy. `engine/tu_vi/cach_cuc_sach.py` xét
   từng điều kiện trên lá. Không gọi AI, không đoán.
   - Sách ghi 身命 thì xét cung Mệnh trước rồi cung Thân, và nói rõ thấy ở cung nào. Sách chỉ ghi 命 thì chỉ xét Mệnh.
   - Sách ghi điều phá cách thì vẫn nêu cách, kèm chữ "phá cách" và lý do.
   - Lá không đủ cách nào thì nói thẳng là không có.
2. **Ghi độ hiếm thật.** `scripts/do_hiem_cach_cuc.py` đếm hết 518.400 lá (12 tháng × 30 ngày × 12 giờ × 60 năm × nam nữ).
   Trung bình mỗi lá 3,0 cách; 6,5% lá không có cách nào; nhiều nhất 15. Cách thường gặp nhất có ở 1 trên 6 lá, hiếm nhất ở
   khoảng 1 trên 4.100 lá.
3. **Câu nặng vẫn in, có lời dẫn.** Tám cách mà sách nói chết yểu, tù tội thì in nguyên câu, kèm dòng "nói theo thời của
   nó, đọc như một chỗ cần giữ gìn". Không đưa các câu này vào lời nhắc cho AI, vì AI dễ viết thành lời đoán (Iron #9).
4. **Bài lưu gắn với đúng người và đúng ngày sinh.** Bỏ đường đọc thư mục chung (chỉ còn cho hai hồ sơ cũ của chủ trang).
   Mỗi bài mang dấu tính từ ngày sinh và giới tính; dấu khác thì coi như chưa có bài. Khách vãng lai có chỗ riêng theo dấu.
   Bài dựng trên danh sách cũ mang số phiên bản thấp hơn, cũng coi như chưa có.
5. **Chữ Hán của Toàn Thư vào kho thành một cuốn riêng**, mã `tu-vi-toan-thu-han`, không ghi đè cuốn phiên âm.
   `scripts/nap_ban_dich_lai.py` có thêm `--sach-moi` cho sách chưa có trang nào trong kho.

## Sáu cách sách có tên mà không lá nào có

Tính theo phép an sao của chính cuốn sách thì sáu cách này không thể xảy ra. Chúng nằm riêng ở mục `khong_the_co`, không
đem so với lá:

| Cách | Vì sao không thể có |
|---|---|
| Hình tù giáp ấn | Liêm Trinh và Thiên Tướng luôn cách nhau số cung chẵn, không bao giờ kề |
| Tài Ấm giáp ấn | Thiên Lương luôn liền sau Thiên Tướng; Vũ Khúc cách Thiên Tướng số chẵn, không sang được phía kia |
| Tài Ấn giáp Lộc | Thiên Lương liền sau Thiên Tướng nên không kẹp được một cung ở giữa |
| Kim dư phù giá | Thái Dương luôn cách Tử Vi ba cung |
| Thiên Mã gặp Kình Dương | Thiên Mã chỉ ở Dần, Thân, Tỵ, Hợi; Kình Dương không vào bốn cung ấy |
| Ấm Ấn củng Thân | Cung Thân không bao giờ rơi vào Điền Trạch |

Mười cách khác (mục `chua_dung`) có điều kiện nói chưa đủ rõ cho máy, cũng chưa đem so.

## Phương án đã cân nhắc

- **Giữ từ điển cũ, siết lại cách so tên sao:** từ điển lập từ bản phiên âm, có câu bị hiểu ngược. Siết trên nền sai thì vẫn sai.
- **Cho AI tìm cách cục từ lá số:** tốn tiền, mỗi lần một khác, và không chỉ ra được câu nào trong sách.
- **Bỏ hẳn các cách nặng:** trái ý CEO ngày 23/12 (sách ghi thì giữ, chỉ bỏ khi chỉ ra được sách sai).
- **Nạp chữ Hán đè lên cuốn phiên âm:** 7.056 ý cũ đang trỏ vào các trang ấy; đè lên thì mất chỗ đối chiếu.

## Hệ quả

- Danh sách cách cục của mọi khách sẽ đổi. Bài phê mệnh cũ không tự hiện lại; người dùng phải chạy bài mới. Bài đọc sâu đã
  trả xu trên máy chủ chỉ có ở tài khoản chủ trang, nên viết lại.
- Tệp cũ trong thư mục chung `self/` trên máy chủ vẫn còn đó nhưng không ai đọc tới. Xoá hay không để CEO quyết.
- `cach_cuc_dict.py` chỉ còn dùng để tra tên. `/api/tu-vi/cach-cuc-pho-bien` vẫn liệt kê từ điển phiên âm; giao diện không gọi.
- Bài luận ba tầng vẫn dùng máy riêng `cach_cuc_named.py` (18 cách có điều kiện, gom từ nhiều sách; PR #94 đang sửa thêm).
  Hai máy cùng tồn tại; nên gộp về một nguồn sau khi các PR đang mở đã vào nhánh chính.
- Quyển 2, 3, 4 còn nhiều cách nữa; thêm vào cùng tệp dữ liệu, cùng khuôn.

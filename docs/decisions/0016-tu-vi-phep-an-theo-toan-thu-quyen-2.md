# ADR-0016: Phép an sao soát lại theo «Toàn Thư» quyển 2: Đẩu Quân, vận tháng, tháng nhuận, Giải Thần

- **Ngày:** 2026-12-23
- **Người/AI quyết:** CEO: "Đọc sâu lại theo gợi ý của em" (gợi ý: đọc tiếp quyển 2 từ chữ Hán) · Claude làm
- **Trạng thái:** đã làm trên nhánh `fix/tu-vi-phep-an-theo-quyen-2`, chờ CEO cho gộp. Máy chủ thật còn chạy phép cũ.
- **Liên quan:** [ADR-0009](0009-tu-vi-nam-am-lich-moi-cong-va-luat-trinh-bay.md) (năm âm lịch) ·
  [ADR-0015](0015-tu-vi-cach-cuc-theo-dieu-kien-sach-va-bai-luu-khong-dung-chung.md) (cách cục theo điều kiện sách) ·
  [nhật ký đọc quyển 2](../design/tu-vi-toan-thu-quyen-2-tu-chu-han.md)

## Bối cảnh

Quyển 2 dạy cách đặt từng sao. Đem 30 phép của sách so với máy thì 27 phép khớp. Ba phép lệch, và hai chỗ quy ước tháng cũng lệch:

1. **Đẩu Quân trùng cung Mệnh ở mọi lá.** Hàm `dau_quan` đếm từ Dần thuận tới tháng rồi nghịch tới giờ, đúng là phép an Mệnh. 144 trên
   144 cặp tháng, giờ đều trùng. Một phép đúng thì có sẵn ở sao phụ, nhưng mang tên gõ sai là «Đầu Quân», nên 18 câu có nguồn trong
   kho nói về sao này không bao giờ hiện.
2. **Hai màn hình chỉ hai cung cho cùng một tháng.** Huy hiệu tháng trên lá số tính theo Đẩu Quân. Bài vận tháng (`van_han.py`) đặt
   thẳng tháng Giêng ở cung chi năm, dù dẫn đúng trang sách dạy Đẩu Quân.
3. **Sinh tháng nhuận.** Máy bỏ qua cờ nhuận, luôn lấy tháng chính. Từ ngày 16 trở đi thì sai theo mọi cuốn sách trong kho: 396 trên
   28.124 ngày sinh trong khoảng 1950–2026 (1,41%), lệch một cung Mệnh nên trôi cả lá.
4. **Giải Thần** đếm theo tháng, dò ra từ hai lá số trên mạng. Sách dạy đếm theo chi năm; ở hai lá ấy hai phép tình cờ trùng.
5. **Một cổng còn dùng năm theo Lập Xuân** (bộ hỏi tìm giờ sinh, phần Tật Ách), sót từ ADR-0009.

## Quyết định

1. **Đẩu Quân chỉ còn một phép**, theo sách (tr. in 72): từ cung Thái Tuế khởi tháng Giêng, nghịch tới tháng sinh, rồi thuận tới giờ
   sinh. Lá số gốc dùng chi năm sinh, vận tháng dùng chi năm đang xem. Tên sao sửa thành «Đẩu Quân».
2. **Vận tháng dùng Đẩu Quân ở mọi màn hình.** «Tử Vi Áo Bí» tr. 154 có chép lối đặt thẳng tháng Giêng ở cung chi năm. Đó là cách thứ hai
   có nguồn, ghi lại ở đây, nhưng ứng dụng chỉ dùng một cách.
3. **Tháng nhuận:** mồng 1 đến 15 tính tháng chính, từ 16 tính tháng sau. Lá số mang thêm khoá `thang_nhuan` để màn hình vẫn ghi đúng ngày
   sinh thật.
4. **Giải Thần theo chi năm**: từ Tuất khởi Tý, nghịch tới chi năm sinh.
5. **Mọi cổng lập lá phải lấy tháng qua `thang_an_sao`.** Có test quét mã cấm lấy thẳng tháng âm.

## Chỗ các sách nói khác nhau

| Việc | «Toàn Thư» | Sách khác trong kho | Máy dùng |
|---|---|---|---|
| Sinh tháng nhuận | Cả tháng tính sang tháng sau (tr. in 65); «Tinh Hoa Tập Thành» cũng vậy | Ít nhất tám cuốn Việt và Đài Loan chia ở ngày 15/16 | Chia ở ngày 15/16 |
| Khởi đại hạn | Từ cung cạnh Mệnh (tr. in 74), trước đó là đồng hạn từng năm | Đa số khởi ngay tại Mệnh | Khởi tại Mệnh, chưa đổi |
| Nguyệt Đức | Từ Tý (tr. in 73), hai bản in giống nhau | «Tân Biên» và hai cuốn khác: từ Tỵ | Từ Tỵ, chưa đổi |
| Thân chủ tuổi Tý, Ngọ | «Hỏa, Linh» viết liền (tr. in 75), không nói tuổi nào sao nào | Tý: Linh, Ngọ: Hỏa | Như sách khác |

Bảng này để tra. Không chỗ nào được coi là một phái đúng, phái kia sai (Iron Rule #3).

## Phương án đã cân nhắc

- *Tháng nhuận theo đúng «Toàn Thư»* (cả tháng sang tháng sau): đổi 2,90% ngày sinh thay vì 1,41%, và trái với phần lớn sách mà người dùng
  Việt đang cầm. Loại, nhưng ghi rõ để CEO chọn lại được: chỉ sửa một dòng trong `thang_an_sao`.
- *Để nguyên vận tháng cũ, chỉ sửa chú thích nguồn:* hai màn hình vẫn cãi nhau. Loại.
- *Cho chọn phái như bảng Tứ Hóa (ADR-0014):* chưa ai cần; thêm một công tắc là thêm một chỗ hai màn hình lệch nhau. Để sau.

## Hệ quả

- **Bài vận tháng đã đọc trước đây đổi cung.** Ví dụ trong [bản thiết kế thăng trầm](../design/tu-vi-buc-tranh-cuoc-doi-thang-tram.md): cặp
  Thiên Di rồi Tật Ách ghi ở tháng 7 và 8/2026 nay rơi vào tháng 10 và 11/2026.
- Người sinh nửa sau tháng nhuận sẽ thấy lá số khác hẳn; bài đã lưu của họ không khớp nữa.
- Sao Giải Thần đổi chỗ ở phần lớn lá số.
- Bài học: hàm dẫn đúng trang sách chưa chắc làm đúng điều trang ấy dạy. Test mới chép 23 phép của sách thành phép tính rồi so với máy,
  không so máy với chính nó.

## Kiểm chứng

- `tests/test_tu_vi_phep_an_quyen_2.py` (53 ca). Trong đó có ca mẫu của sách Việt: 10/10/1976 = 17 tháng 8 nhuận, an theo tháng 9.
- Toàn cổng trên máy dev: 197 tệp, 2.966 ca đạt, 6 ca bỏ qua như cũ; giao diện 156 ca đạt.

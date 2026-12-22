# ADR-0013: Số điều của Thiết Bản lấy theo vị trí in, không đếm dòng

- **Ngày:** 2026-12-23
- **Trạng thái:** Chấp nhận
- **Người quyết:** CEO ("Gộp đi em. Tiếp tục làm theo hướng em gợi ý"), Claude làm
- **Thay thế:** phần "chỉ báo cáo, không ghi vào kho" về bảng điều văn trong ADR-0011
- **Liên quan:** ADR-0008 (hai máy đọc, bỏ phiếu), Iron Rule #3, #5

## Bối cảnh

Phép Thiết Bản tính ra một **con số**, rồi mở sách lấy câu mang số đó. Vậy số sai thì câu hay mấy cũng là câu của người khác.
Bảng tra (`tabular_verses`, bộ `thiet-ban-than-so`) dựng hồi tháng 6 có hai lỗi:

1. **Trôi số.** Sách «铁板神数» đánh số 1001 tới 12990 nhưng để trống 1.035 số: có in số hàng, không in câu. Bước nạp cũ **đếm dòng** để suy số,
   gặp số trống thì đếm lệch. Kết quả: 3.259 số mang câu của số khác.
2. **Chép đè.** Ngày 20/06 một trình "dọn lỗi đọc máy" thay chữ của 1.649 điều bằng chữ một bản số hoá trên mạng, vì tưởng khác nhau là do máy đọc sai.

Đêm 22/12 báo cáo đầu tiên của chính phiên này nói bảng "sai chừng một phần mười". Kết luận ấy sai: phép so chỉ hỏi câu có nằm gần đó không,
không hỏi câu có đúng số không.

## Quyết định

1. **Số điều lấy từ chỗ in trên trang.** Mỗi khối mười hàng, hàng thứ mười in trọn số (五一九〇十 = 5190), khối nào cũng cao 0,3125 trang và cách
   nhau một hàng trống. Biết một hàng mười là biết số của mọi hàng trên trang.
2. **Chữ lấy theo ảnh sách**, ba lần đọc bỏ phiếu (Document AI, Vision, lần đọc tháng 6), có số ô chữ đo trên ảnh làm trọng tài. Bản số hoá và
   «图解» là dị bản, chỉ dùng gỡ hoà. Chỗ máy không thống nhất thì mở ảnh đọc bằng mắt, ghi ở `data/thiet_ban/phan_quyet_anh.json` (gần 300 điều).
3. **Số sách để trống thì nói là để trống.** Máy tra sang bản khác thì phải ghi tên bản ấy; không bản nào có thì trả về rỗng.
4. **Lời dịch đi theo câu, không theo số.** Bỏ lời dịch làm từ chữ đọc sai, lời dịch khớp với câu khác hơn, lời dịch còn lẫn chữ Hán. Bộ nhớ lời dịch
   của trợ lý AI cũng tra theo câu (bảng `thiet_ban_luan_cau`), vì hai bản sách có thể có hai câu ở cùng một số.
5. **Tuổi in cạnh câu** chỉ ghi khi tự kiểm được (hai tầng thì phải là hai tuổi liền nhau); các lần đọc cãi nhau thì để trống.
6. Hai trình tháng 6 (`clean_ocr_noise.py`, `fill_common_gaps.py`) bị khoá, không chạy lại được.

Công cụ: `scripts/sua_dieu_van.py` (đo, lập gói chỉ đọc, áp trong một giao dịch, trả lại). Câu cũ nằm ở bảng `tabular_verses_truoc_sua`.

## Các phương án đã cân nhắc

| Phương án | Vì sao không chọn |
|---|---|
| Sửa riêng 1.440 điều hai máy cùng đọc khác | Không chạm tới lỗi số, là lỗi lớn hơn |
| Ghép câu với số theo độ giống của chữ | Đã thử: sách có hàng trăm câu cùng khuôn (妻命…生, 数有…子), ghép nhầm sang câu bên cạnh |
| Lấy nguyên bản số hoá trên mạng | Dị bản, không phải sách này (Iron Rule #3) |

## Con số

| Việc | Số điều |
|---|---:|
| Đúng cả số lẫn chữ, giữ nguyên | 5.776 |
| Sai số, thay cả câu | 3.259 |
| Đúng số, sửa chữ | 1.930 |
| Sách để trống, nay ghi rõ | 1.035 (264 số giữ chữ của bản số hoá, có ghi nguồn) |

Bằng chứng, từ yếu tới mạnh:

- **Soi mắt:** ba mẫu ngẫu nhiên, mỗi mẫu 76 hàng cắt đúng chỗ in; hai mẫu xem một nửa, mẫu cuối xem hết. Câu nào cũng đúng hàng; sai một chữ
  (虽日 / 虽曰, đã sửa).
- **Đối với «图解»**, bản in khác, đánh số độc lập: trên 6.419 số cả hai cùng có câu, số chỗ cùng một câu tăng từ 4.363 lên 5.752. Vì vậy ghi chú cũ
  "hai bản khác nhau 38%" cũng sai: khác thật chừng 10%, phần còn lại là do bảng trôi số.
- **Đối với chính phép tính:** phép lưu niên cho ra cặp (tuổi, số điều), sách lại in sẵn tuổi cạnh câu. Trên 400 ngày sinh lấy bừa, số điều có tuổi
  in khớp tuổi tính tăng từ 145 lên 446; tỷ lệ khớp từ 46% lên 65%. Lúc đánh số không dùng tới phép thử này.

## Hệ quả

- **Được:** câu tra ra là câu của sách ở đúng số đó, chỗ nào không chắc thì màn hình nói rõ.
- **Mất:** số câu có lời dịch giảm từ 8.217 còn 6.868. Những lời dịch mất đi vốn không phải lời dịch của câu nằm trên nó.
- **Sửa kèm:** phép đếm 先天命数 chỉ gói một đầu của vòng 12, nên người sinh tháng 11 âm giờ Tý, tháng Chạp giờ Tý hoặc giờ Sửu (61 trên 3.000
  ngày sinh thử) mở Thiết Bản là hỏng. Nay 0 trên 3.000.
- **Còn nợ:**
  1. Dịch lại: 4.361 câu chưa có lời dịch, và lời dịch còn giữ phần lớn là dịch máy kém.
  2. Bảng tra tuổi của máy (`luu_nien_by_letter_age`) lệch tuổi in trong sách ở chừng một phần ba số điều, nhiều chỗ lệch đúng một tuổi. Đã soi 18
     chỗ trên ảnh: gần như chỗ nào sách cũng in đúng như bảng điều văn ghi, nên lỗi nằm ở bảng tra tuổi hoặc ở phép tính.
  3. Bảng «图解» còn chừng 120 câu dính chữ của ô bên cạnh.

## Bài học

Đo "câu có trong sách không" khác với đo "câu có đúng chỗ không". Với bảng tra, **khoá tra** phải được kiểm trước nội dung.

# ADR-0038: Lời từng sao của Toàn Thư quyển 1 và Trung Châu quyển 1 vào bài; lời "vì sao" theo cặp sao

- **Ngày:** 2026-12-24
- **Trạng thái:** có hiệu lực (PR #124, đã gộp và lên máy chủ 24/12 (`8687bc79`)). (Số 0037 ở PR #121.)
- **Người quyết:** cách làm do Claude chọn, trong kế hoạch dọn sạch Tử Vi CEO chốt 23/12

## Bối cảnh

Kế hoạch năm đợt đã xong nhưng còn ghi nợ năm chỗ: Toàn Thư quyển 1; "các cung khác" của quyển 2; phần thân Trung Châu quyển 1; 61 ý chưa dẫn được vì phải có
sao đi cùng; gốc của Hóa Khoa.

## Quyết định

1. **Đọc tay, chép thành bảng điều kiện** như ADR-0030: mỗi dòng ghi cung, sao, thế đứng, lời thường, trang. Lá đúng thế thì dòng mới hiện.
   - Toàn Thư quyển 1: 289 dòng (`data/tu_vi/toan_thu_q1.json`), có đoạn trích đúng chữ.
   - Trung Châu quyển 1, mục "Tính chất các sao ở 12 cung": 1.115 dòng (`data/tu_vi/trung_chau_q1.json`).
2. **Trung Châu chỉ rút gọn ý, không chép nguyên văn.** Sách còn bản quyền mà kho mã để công khai. Màn hình ghi "Rút gọn từ sách" kèm quyển và trang; có test
   cấm trường nguyên văn.
3. **Dòng đòi một thế không lá nào có thì tách riêng, ghi lý do** (`khong_the_co`): bốn dòng ở Toàn Thư, mười dòng ở Trung Châu. Để lẫn trong bảng thì nó nằm chết mà
   không ai biết.
4. **Thêm điều kiện "chính sao ấy đổi tính"** (`hoa:cu_mon@ky`): Cự Môn mang Hóa Kỵ khác Cự Môn đứng cạnh một sao mang Hóa Kỵ.
5. **Lời "vì sao" được nêu hai sao** (trường `cap` trong `goc_khi.json`), và một ý được có nhiều lối dẫn, mỗi lối một thế. 50 trên 61 ý dẫn được; 11 ý ghép gượng
   thì để trống.
6. **Hóa Khoa: ghi đúng phần tìm được.** Khoa chỉ vào sao mang chữ lành; vì sao can ấy lấy sao ấy thì chưa thấy
   ([vòng 7](../design/NGUYEN-LY-GOC-vong-7-cap-sao-va-hoa-khoa.md)).

## Để ngoài bảng

- Câu nói về đại hạn và lưu niên trong mục 3.3 của Trung Châu: phần vận dùng bảng khác.
- Câu nói về cái chết, tự hại và chuyện giường chiếu trong Trung Châu quyển 1. **Đây là em chọn, sách có ghi.** CEO từng dặn "sách ghi thì giữ" (chuyện số con), nên việc
  này báo CEO để quyết lại.
- Phần lớn năm trang 167, 168, 227, 239, 240 của Trung Châu: bản quét không đọc được.
- Ngoài mục 3.3, các phần khác của Trung Châu quyển 1 (cách an sao, lý thuyết chung) không phải lời theo cung nên không chép.

## Đính chính sổ cũ

Khoản nợ "các cung khác của quyển 2" ghi sai. Mười một cung ấy nằm ở quyển 3, đã vào bài từ ADR-0030; quyển 2 chỉ còn bốn câu lẻ, nay đã chép.

## Đã đo

| | |
|---|---|
| Trung Châu quyển 1, 12.000 lá | trung bình 31,6 dòng mỗi lá, ít nhất 17, nhiều nhất 48; dòng hay gặp nhất ở 9% số lá |
| Ý nhiều sách cùng nói, 60 lá | 16,4 lên 21,9 mỗi lá |
| Chữ mở sẵn trên màn hình, 60 lá | 11.022 còn 10.990 ký tự: sách thêm mà màn hình không dài ra |
| Ý có lời "vì sao", 200 lá | 46% lên 48% trên mọi ý hiện ra |

Tỉ lệ 48% thấp hơn con số 71% của ADR-0032 vì đo khác: lần ấy chỉ tính ý từ hai phái trở lên, lần này tính mọi ý, và hai bảng mới đem thêm nhiều ý của sao phụ.

## Hệ quả

- Thêm sách mới: chép theo khuôn này, chạy vài nghìn lá, dòng nào không hiện thì hoặc sửa điều kiện hoặc đưa vào `khong_the_co` kèm lý do.
- Lên máy chủ phải chép thư mục `data/tu_vi/` như các lần trước. Kho wiki không đổi.
- Bài 99 xu đã lưu không tự viết lại.

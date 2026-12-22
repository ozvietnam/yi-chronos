# ADR-0009: Tử Vi lấy năm âm lịch ở MỌI cổng (có test quét mã), và ba luật trình bày câu sách

- **Ngày:** 2026-12-22
- **Người/AI quyết:** CEO giao rà soát và nâng cấp trường phái Tử Vi (22/12) · Claude làm
- **Trạng thái:** đã gộp (PR #87, `main` = `858a6651`) và đã lên máy chủ 22/12. Việc "chưa giải quyết" ở cuối: xem [ADR-0010](0010-tu-vi-cau-sach-phai-hop-la-va-bang-do-sang-co-nguon.md)
- **Liên quan:** [báo cáo rà soát](../design/RA-SOAT-TU-VI-2026-12-22.md) · [ADR-0004](0004-nang-cap-tri-thuc-ghim-nguon.md) (ghim nguồn) · [ADR-0005](0005-lop-tinh-hoa-trang-sao-cung.md) (trang tinh hoa) · `CLAUDE.md` Iron #6, #8, #9

## Bối cảnh

Rà soát 22/12 tìm ra ba loại vấn đề trên đường khách đi (`/api/tu-vi/cast`, `/api/tu-vi/3-layer/*`):

1. Bản vá "năm âm lịch" ngày 06/11 chỉ sửa một hàm. Cổng lập lá số chính và chín chỗ khác vẫn lấy năm theo Lập Xuân:
   2,05% ngày sinh ra sai Cục và Tứ Hóa. Test hồi đó chỉ gọi đúng hàm đã vá nên không thấy.
2. Một câu sách hiện 6–10 lần trong cùng một lá.
3. Một cảnh báo hiện cho gần như mọi lá mang tên sai ("Nhân Cung"), ghi sai người nói ("Trần Đoàn dạy") và có chữ máy
   tự thêm ("nghịch lý").

## Quyết định

1. **Năm sinh của Tử Vi chỉ có một nguồn:** `engine/tu_vi/from_birth.nam_can_chi_am_lich` (năm âm lịch, đổi năm vào
   mùng 1 Tết). Tuổi mụ chỉ có một nguồn: `from_birth.tuoi_mu` (năm âm lúc xem trừ năm âm lúc sinh, cộng một, theo giờ
   Việt Nam).
2. **Test quét mã, không chỉ test hàm.** `tests/test_tu_vi_lunar_year_boundary.py` quét `engine/tu_vi/`, `api/tu_vi*.py`,
   `engine/ai/precast.py`: còn chỗ nào dùng `<x>.ganzhi.year` để lập lá số là cổng kiểm tra đỏ. Ngoại lệ duy nhất là
   biến `year_chronos` (can chi của năm xem, lấy giữa tháng 6). Lá số vàng 320/320 nay áp cho cả cổng `/cast`.
3. **Mỗi câu sách chỉ nêu một lần trên một lá.** Câu tổ hợp: cung Mệnh chọn trước, cung sau lấy câu kế tiếp trong hàng
   (`luan_to_hop_cung(bo_qua=…)`). Trong một cung: câu nhắc hai sao chỉ hiện dưới sao đầu.
4. **Câu hiện cho khách phải ghi đúng ai nói, và không mang chữ máy tự thêm.** Lời bình của soạn giả hay dịch giả không
   được ghi thành lời tổ sư. Con số phán đoán của một bản sách (kiểu "giảm 80%") không đưa vào câu hiện cho khách hay câu
   mớm cho AI viết; nó ở lại thư viện cùng nguồn.
5. **Tên thuật ngữ lấy từ ảnh trang sách khi bản chữ tự mâu thuẫn.** Trường hợp này: tiêu đề in NHÀN CUNG, thân gõ
   "nhân cung", bước dọn chữ bằng máy đổi cả tiêu đề. Khoá trong mã giữ `nhan_cung` (không dấu).
   *(23/12: tìm được gốc chữ Hán 闲宫 trong Toàn Thư quyển 2, trang in 76; xem bổ sung đợt 5 của ADR-0010.)*

## Lý do

- Một phép tính có hai bản thì sớm muộn hai bản lệch nhau; test quét mã là cách rẻ nhất để giữ một bản.
- Lặp là thứ khách thấy đầu tiên. Bỏ lặp bằng cách lấy câu kế tiếp còn làm kho được dùng rộng hơn một chút, không làm
  cung sau bị trống.
- Quote-or-silence (CEO chốt 27/6): nghĩa phải có nguồn. Ghi sai người nói cũng là sai nguồn.

## Phương án đã cân nhắc

- **Cho cổng `/cast` gọi thẳng `cast_la_so_from_birth`:** gọn hơn, nhưng cổng còn nhận kiểu nhập trực tiếp ngày âm và
  trả thêm nhiều lớp phụ; đổi lớn hơn mức cần cho một bản vá. Để lại cho lần dọn sau.
- **Xoá hẳn ghi nhận nhàn cung:** bỏ mất một ý có thật trong sách của thư viện (trái Iron #3, mỗi phái được nói). Giữ,
  nhưng ghi đúng tên, đúng nguồn, hạ mức.
- **Lọc câu có điều kiện ngay trong đợt này:** đúng hướng nhưng là việc của trang tinh hoa (ADR-0005) đang chờ CEO
  quyết; làm vội ở đây sẽ thành bộ lọc thứ hai đoán từ chữ.

## Hệ quả

- Người sinh giữa Lập Xuân và Tết sẽ thấy lá số ở màn hình chính đổi (về đúng). Bài luận AI đã lưu đệm cho các lá đó
  được viết lại ở lần mở sau, vì khoá đệm đi theo can chi năm và vị trí sao.
- Đại vận hiện tại có thể đổi với người sinh tháng 1–2 dương trước Tết, và với mọi người trong khoảng 1/1 dương tới Tết.
- Chưa giải quyết: câu có điều kiện chưa được kiểm với lá; phần sách cổ còn dài; lời mở đầu còn thuật ngữ; bảng độ
  sáng chưa có nguồn từng ô; các ý trong kho còn mang chữ "nhân cung".

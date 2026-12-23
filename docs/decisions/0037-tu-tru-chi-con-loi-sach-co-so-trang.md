# ADR-0037: Trang Tứ Trụ chỉ còn lời sách có số trang, khớp lá mới hiện, kèm tỉ lệ

- Ngày: 2026-12-24
- Trạng thái: đề xuất, chờ CEO duyệt gộp
  (CEO giao: "rà soát sách vở, thư viện, làm thật kỹ kết quả trang tứ trụ giúp anh nhé.")

## Bối cảnh
Soát trang Tứ Trụ với «Dự đoán theo Tứ trụ» (Thiệu Vĩ Hoa, Trần Viên) thì thấy hai tầng lỗi:

- **Phép tính**: trụ tháng, trụ năm đổi theo ngày giao tiết thay vì giờ (sai 1,64% trụ tháng); tuổi khởi vận lệch ở 63% lá;
  thần sát, vượng suy, cách cục, dụng thần tính bằng luật không trang sách nào ghi.
- **Lời luận**: gần như toàn bộ do máy tự đặt. Có điểm số ("điểm cấu hình", "tổng điểm sức sống"), nhãn phán
  (THUẬN, THỬ THÁCH), thực đơn theo hành, lời đoán về người thân ("cha có thể mất sớm"), và một câu trong ngoặc kép gán cho
  tác giả mà sách không có. Mọi tệp đều ghi nguồn "Thiệu Vĩ Hoa" ở đầu.

Test cũ vẫn xanh vì chúng so máy với chính máy.

## Quyết định
1. **Một cuốn làm chuẩn.** Mọi phép tính và lời luận của trang Tứ Trụ lấy từ «Dự đoán theo Tứ trụ». Sách khác đưa vào sau,
   theo nếp đồng dạng trước, dị biệt bổ sung (ADR-0019).
2. **Sổ câu sách.** Mỗi lời luận là một dòng trong sổ: câu chép nguyên, số trang, điều kiện tính được, và câu "vì sao khớp".
   Không có dòng trong sổ thì trang không nói.
3. **Khớp lá mới hiện.** Câu chỉ hiện khi lá có đúng điều kiện câu ấy nêu.
4. **Kèm tỉ lệ.** Mỗi câu đo trên 3.000 lá mỗi giới; trang ghi "khoảng N% lá số cũng có dấu hiệu này". Câu khớp hơn 35% số
   lá xếp vào mục gập riêng. Câu dùng để chia nhóm (ví dụ chi ngày thuộc nhóm nào) thì không ghi tỉ lệ.
5. **Không điểm, không nhãn phán.** Chỗ cần tóm thì đếm: "khớp 2 câu sách khen, 1 câu sách dặn", và nói rõ đó là phép đếm.
6. **Chỗ sách tự lệch thì ghi sổ** (`CHO_SACH_LECH`), nêu bản in ghi gì, nên đọc là gì, vì sao. Không sửa lặng lẽ.
7. **Năm loại câu để ngoài sổ, chờ CEO quyết**: sống chết, chê hạnh kiểm, nhiều vợ, bệnh nặng, chức quan xưa
   (`so_doi_song.CAU_DE_LAI`). Lý do và ví dụ ở báo cáo, mục 6.
8. **Phần chưa có sổ thì chỉ kê, không luận.** Lục thân giờ chỉ kê sao, cung và vị trí trong lá.

## Test giữ quyết định này
- Chép phép của SÁCH thành phép tính rồi so với máy; chép các lá ví dụ sách tự luận (chín lá ở năm mục đời sống, 39 lá ở
  cách đặc biệt, bảy lá ở phép chấm điểm).
- Mọi câu trong ngoặc «» trên trang phải có trong sổ; đo trên 250–600 lá ngẫu nhiên.
- Mỗi câu phải có tỉ lệ đã đo; không câu nào 0%; đo lại trên mẫu khác phải gần số đã ghi.
- Trang dựng bằng dữ liệu thật của máy (`batTuMau.json`); test Python đòi tệp ấy khớp với máy.

## Hệ quả
- Trang nói ít hơn trước. Lá nào không khớp câu nào của một mục thì mục ấy nói rõ "không có câu nào trong sổ khớp", không lấp chỗ.
- Thêm một câu sách = thêm một dòng sổ + chạy lại `scripts/do_ty_le_so_doi_song.py` + chạy lại `scripts/xuat_mau_giao_dien_bat_tu.py`.
- Các máy khác đọc kết quả hôn nhân (hợp hôn, tình duyên) vẫn chạy: khoá cũ giữ nguyên, chỉ đổi nội dung.
- Khoá `method_id` của năm mục và lục thân lên `_v2`.

## Việc để lại
Xem báo cáo [RA-SOAT-TU-TRU-2026-12-24](../design/RA-SOAT-TU-TRU-2026-12-24.md), mục 6 và 7.

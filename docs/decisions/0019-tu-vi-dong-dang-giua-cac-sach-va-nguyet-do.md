# 0019. Chỗ các sách gặp nhau đứng đầu mỗi cung, chỗ nói khác đứng kèm; nối bộ Nguyệt Đồ; câu bệnh nặng lên phần chính

- **Trạng thái:** đã gộp (PR #101) và lên máy chủ 23/12
- **Ngày:** 2026-12-23
- **Người quyết:** CEO: *"Đưa cả vào. Tinh thần của anh là học đồng dạng. Ý kiến di biệt thì bổ sung. Sau tìm nguyên lý gốc."*

## Vấn đề

Mỗi cung có chừng mười câu của năm, sáu phái xếp nối nhau. Người đọc không thấy sách nào gặp sách nào, chỗ nào hai phái nói
trái nhau. Bộ Nguyệt Đồ Số Mệnh (180 ý) nằm trong kho mà chưa tới khách. Câu sách về bệnh nặng ở cung Tật Ách bị để riêng.

## Quyết định

1. **Mỗi cung mở đầu bằng "Các sách gặp nhau, và chỗ nói khác"** (`engine/tinh_hoa/dong_dang.py`, `MuoiHaiCung.vue`). Một ý chỉ
   hiện khi từ hai phái trở lên cùng nói, hoặc khi hai phái nói trái nhau. Bấm vào là ra đúng câu của từng phái và số trang.
   Không bỏ ý nào: mọi câu vẫn đủ ở danh sách bên dưới.
2. **Xếp ý bằng tay, không bằng máy.** Dò theo chữ thì sai chừng một phần tư ("bốn con giáp" thành "đông con"). Bảng
   `data/tu_vi/dong_dang.json` là 1.008 mệnh đề đã đọc và duyệt; mệnh đề ngoài bảng không tính. Máy chỉ gom ứng viên
   (`scripts/gom_ung_vien_dong_dang.py`) và lúc đọc lá thì kiểm từng mệnh đề có hợp lá không.
3. **Hai bản của Toàn Thư tính là một phái.** Nhiều sách cùng nói không có nghĩa là đúng, vì sách sau hay chép sách trước; màn
   hình nói rõ điều này.
4. **Nối Nguyệt Đồ** (`engine/tu_vi/nguyet_do.py`): mỗi ý được viết lại thành điều kiện máy đọc được
   (`scripts/bang_nguyet_do.txt` → `data/tu_vi/nguyet_do_dieu_kien.json`, 371 nhánh). Chỉ nhánh đúng lá mới hiện, nguồn ghi số
   video, xếp loại "diễn giải". 41 ý không nối: ví dụ minh hoạ, cách xem, bảng nạp âm, việc theo năm.
5. **Câu bệnh nặng ở Tật Ách lên phần chính**, kèm lời nhắc "không phải chẩn đoán, có dấu hiệu thì đi khám". Các cung khác giữ
   như cũ (để nguyên văn trong "câu khác").
6. **Bộ lọc câu chặt thêm hai luật** (`engine/tu_vi/khop_la.py`): sách đòi hai sao "ở cùng cung" thì sao chỉ chiếu tới không đủ;
   câu mở đầu "Mệnh vô chính diệu" không gắn cho Mệnh có sao chính. Bớt chừng 2% câu, đọc tay mẫu bị bớt thì đúng.
7. **Lời riêng cho nam, cho nữ** không gắn sang người kia; ở cung Phu Thê, lời tả "vợ" không gắn cho khách nữ.

## Bài học

- Duyệt bằng tay cũng sai: vòng hai em xếp nhầm chừng 18 trên 233 câu (có câu "kho thủng" vào ý "giữ được tiền"). Mở đúng một lá thật ra
  đọc thì thấy ngay. Duyệt xong phải đọc lại theo từng ý, đừng chỉ đọc theo thứ tự gom.
- Mệnh đề tách khỏi điều kiện đứng trước nó ("Thì…", "nhưng…") thành câu sai. Mệnh đề nối tiếp phải mang theo phần trước.

## Hệ quả

- Nạp sách mới thì chạy lại máy gom ứng viên rồi đọc tay; không đọc thì câu vẫn hiện ở danh sách, chỉ không được tính là gặp nhau.
- **Việc kế (CEO đã nêu): tìm nguyên lý gốc.** Các ý gặp nhau là nguyên liệu: vì sao hai phái cùng nói Vũ Khúc ở Phu Thê thì cưới
  muộn. Đi từ cơ chế (sao an thế nào, thuộc hành gì, đối cung là gì), không đếm chữ.
- Một câu sách tự mâu thuẫn với phép an sao: "Cự Môn, Thiên Cơ cùng cung ở Tý / Ngọ". Hai sao này chỉ gặp nhau ở Mão, Dậu; ở Tý, Ngọ
  thì đối nhau. Giữ câu trong kho, không gắn cho lá nào.

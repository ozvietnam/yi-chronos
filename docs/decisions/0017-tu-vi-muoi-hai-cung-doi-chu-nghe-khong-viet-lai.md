# 0017. Phần "Mười hai cung": đổi chữ nghề theo bảng, không cho máy viết lại câu sách

- **Trạng thái:** có hiệu lực (đã gộp và lên máy chủ 23/12), PR #99
- **Ngày:** 2026-12-23
- **Người quyết:** Claude, theo việc CEO giao "tiếp cho tới khi xong phần Tử Vi"

## Vấn đề

Khách chê bài luận khó hiểu. Đo trên 421 lá: 2.422 câu sách tới được khách, gần hết đã có lời diễn, nhưng lời diễn viết tắt
kiểu trong nghề ("Tướng bị Vũ Phá chiếu"), và cả khối nằm sau nút "xem dẫn chứng" nên ít ai mở.

## Đã thử và bỏ

Cho máy rẻ viết lại từng câu thành lời thường, có máy kiểm (thêm sao, mất số, chữ nghề, tên sai) và hai lượt chấm độc lập.
Đọc tay các câu ĐÃ ĐẠT cả ba lớp: chừng 8 trên 26 câu vẫn sai. Ví dụ "dùng tài ăn nói để kiếm tiền" thành "dùng tài lẻu
lỏn", "lấy chồng sang" thành "lấy chồng đẹp". Lớp chấm cùng một loại máy thì mù ở đúng chỗ người viết sai. Máy tốt hơn thì
đụng luật không dùng Claude cho việc chạy hàng loạt.

## Quyết định

1. **Giữ nguyên câu sách, chỉ thay chữ nghề theo bảng cố định** (`engine/tinh_hoa/loi_de.py`): "đồng độ" thành "cùng cung",
   "chủ về" thành "là dấu hiệu", tên sao viết tắt được viết đủ. Không thêm được ý, kiểm được bằng test, câu mới tự hưởng.
2. **Màn hình có phần "Mười hai cung" mở sẵn** (`engine/tinh_hoa/doc_cung.py`, `MuoiHaiCung.vue`): câu tả chung trước, câu
   đúng thế sao của lá kế tiếp, câu máy chưa chắc xếp cuối. Mỗi câu có nguồn, bấm là ra nguyên văn. Không gọi AI.
3. **Máy rẻ chỉ dán nhãn** nói về người / chỉ nói cách xem / phú cổ (`data/tu_vi/nhan_cau_sach.json`). Nhãn sai thì câu đổi
   chỗ, không mất: câu để riêng nằm trong "câu khác, để nguyên văn" của chính cung đó, có nói lý do.
4. **Sách ghi thì giữ** (CEO 23/12): cung Tử Tức giữ đủ. Câu về bệnh nặng, sống chết ở các cung khác để trong "câu khác",
   nguyên văn, có lời nhắc (giữ đúng mức hiển thị đang có, không đổi chính sách).
5. **Hai thế của Thiên Tướng đối chiếu theo định nghĩa của sách** (Trung Châu quyển 2, trang 537): trước đây mọi lá có Thiên
   Tướng đều được gắn "đúng lá này" cho cả "Tài Ấm giáp Ấn" lẫn "Hình Kỵ giáp Ấn", là hai thế trái ngược nhau.
6. **Sao nhỏ cũng phải có thật trên lá** (32 sao: Thiên Hình, Thiên Mã, Thiên Riêu, Cô Thần…): câu lấy một sao nhỏ làm chủ thể
   thì sao ấy phải ở đúng cung đang đọc. Trên 72 lá: bớt 299 lượt câu lạc, không cung nào thành trống. Đào Hoa, Thiên Nguyệt, Âm
   Sát lá chưa ghi vị trí nên máy không kết luận.
7. **Cách cục ở trang luận lấy theo điều kiện của sách** (nối tiếp ADR-0015): 17 cách máy cũ tự đặt luật nay lấy từ
   `cach_cuc_sach`; hai thế "giáp Ấn" lấy từ `khop_la`. Đo 1.200 lá: "Đào hoa phạm chủ" luật cũ báo 210 lá, theo sách 33 lá;
   "Quân thần khánh hội" luật cũ báo 207 lá, theo sách 4 lá. Nhãn CÁT / HUNG đổi thành "thuận", "cần giữ", "hai mặt". Các cách
   khác (các loại Mã, Kho lộ, Tứ Linh…) sách này không nêu nên giữ luật cũ.
8. **Mở trang thật mới thấy lỗi trình bày:** khách nữ thấy "Chuyện về anh" ngay trên "Chuyện về chị"; tên cung hiện mã máy
   (`dien_trach`); nền tối mà khung dẫn chứng nền trắng chữ kem; góc nhìn Thiên Lương trả lời lỗi là cả trang ngừng vẽ. Đã sửa, có
   `TuVi3LayerPanel.test.js` giữ lại.

## Ba bộ sách chưa nối: kết luận sau khi soát

- **Toàn Thư chữ Hán** (`tuvidauso-zh-q1q3q4`): 1.532 câu, 370 câu đã có trong kho; phần còn lại chỉ 111 câu gắn được sao
  với cung và chưa có nghĩa Việt. Chờ bản dịch thẳng từ chữ Hán (phiên đọc sách đang làm).
- **Tường Tế:** bản dịch máy hỏng nặng, không nối.
- **Nguyệt Đồ:** 180 ý đúc kết từ kênh video, chưa hiện cho khách; nối hay không chờ CEO.

## Hệ quả

- Lớp trang tinh hoa của ADR-0005 (máy soạn 168 trang) không đưa ra màn hình: cùng một loại máy, cùng loại lỗi. Khung kiểm
  và 14 trang thử giữ lại để dùng khi có máy viết đủ sức.
- Câu nào đọc vẫn vướng thì thêm một dòng vào bảng, kèm test; không sửa tay từng câu.

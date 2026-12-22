# ADR-0007: Sách có hình thì vẽ lại hình trước, dịch chữ sau

- **Ngày:** 2026-12-22
- **Người/AI quyết:** CEO chỉnh (22/12): *"Tài liệu nào có hình thì phải đặc biệt quan tâm tới hình, vẽ lại cẩn thận. Chưa kể phải hiểu nội dung vẽ đẹp hơn, dễ hiểu hơn. Mỗi việc dịch chữ Trung Quốc thì phí công."* Claude làm
- **Trạng thái:** đã làm cho 71 trang đã dịch lại của «Hoàng Cực Kinh Thế Thư Kim Thuyết» (bảy hình); là cách làm mặc định cho mọi sách từ nay
- **Liên quan:** [ADR-0006](0006-dich-lai-tu-chu-han-chuong-nguyen-ly.md) (dịch lại từ chữ Hán) · `CLAUDE.md` Iron Rule #5 (bookflow, bước 4.4 "ảnh vẽ lại")

## Bối cảnh

ADR-0006 dịch lại 71 trang theo đoạn nhưng coi trang có hình là bài toán đọc chữ: hình chỉ còn một dòng tên, bảng thành
khối chữ ngăn bằng dấu gạch, và mục "còn nợ" ghi "bảng số bản quét hỏng". CEO học bằng hình, và chỉ ra rằng làm vậy là
bỏ mất phần đáng giá nhất của trang.

Đo lại trên 71 trang: nhãn hình / bảng của máy tách trang chỉ có ở 7 trang; xem ảnh quét thì 14 trang có hình hoặc bảng
(tr.77, 80, 81, 89, 91, 92, 93, 96, 104, 105, 273, 281, 282, 283). Nhãn máy không đủ để biết trang nào có hình.

## Quyết định

1. **Hình trước, chữ sau.** Trang có hình hoặc bảng: xem ảnh quét ở 300–400 dpi, đọc lời sách quanh hình, hiểu hình nói
   gì, rồi mới vẽ. Tìm trang có hình bằng mắt, không dựa nhãn của máy tách trang.
2. **Vẽ bằng mã, có tự kiểm.** Hình là SVG do `scripts/ve_hinh_hoang_cuc.py` sinh ra; dữ liệu trong hình nằm một chỗ và
   máy tự đối chiếu: 64 ô phương đồ với bảng quẻ của engine, mười sáu ngôi số với phép nhân. Sai thì không vẽ.
3. **Được vẽ khác bản in nếu dễ hiểu hơn** (gộp nhiều bảng vào một hình, đổi bảng dọc thành ô vuông, thêm màu và ví dụ),
   với điều kiện chân hình ghi rõ: vẽ theo trang nào, chỗ bản in sai đã sửa, phần vẽ thêm so với bản in, trang sách của
   từng ý. Ý không có trong sách thì không đưa vào hình.
4. **Hình đứng trước chữ ở tệp đọc.** `dich_lai_tu_chu_han.py --xuat-doc` gắn hình ngay dưới số trang (đọc
   `hinh/muc_luc.json`); trang có bảng đã gộp vào hình khác thì có dòng dẫn tới hình ấy.
5. **Lời của người soạn sách ngày nay để ngoài kho mã.** Sách còn bản quyền: cột "ý giải của người soạn" ở bảng tr.273
   nằm trong dữ liệu không vào git, bộ vẽ có thì vẽ thêm. Mã công khai chỉ chứa lời cổ và cấu trúc.
6. **Kết xuất bằng Chrome không cửa sổ.** `cairosvg` bỏ mất chữ Hán khi đứng chung dòng với chữ Việt và bỏ mũi tên.

## Phương án đã cân nhắc

| Phương án | Vì sao không chọn |
|---|---|
| Cắt ảnh quét chèn vào bản dịch | Giữ nguyên lỗi in; chữ Hán khắc gỗ CEO không đọc được; không sửa được số |
| Cho máy sinh ảnh vẽ lại | Không kiểm được từng ô, dễ bịa; không dùng cho hình mang dữ liệu |
| Vẽ tay trong công cụ đồ hoạ | Không tự kiểm, không sinh lại được khi sửa một chữ |

## Kết quả (22/12)

Bảy hình, xếp theo trang sách. Ảnh, trang xem chung `index.html` và tệp PDF mỗi hình một trang nằm ở
`data/yi_publishing/dich_lai/hoang-cuc-kinh-the-kim-thuyet-thuong/hinh/` (không vào git; sinh lại bằng
`.venv/bin/python3 scripts/ve_hinh_hoang_cuc.py --tap`).

| # | Hình | Trang | Đọc hình để thấy gì |
|---|---|---|---|
| 1 | Mười hai thần: hai dây, bốn duy, chuôi Đẩu chỉ tháng | 77 | Vì sao Dần hợp Hợi: sáu cặp hợp là sáu đường song song |
| 2 | Trời đất, mỗi bên bốn tượng | 80 | Tám quẻ chia hai nửa: nhật nguyệt tinh thần, thủy hỏa thổ thạch |
| 3 | Bảng tứ tượng của trời đất | 81 | Quẻ nối với thể, biến hóa, cảm ứng, giác quan, thời gian, việc người |
| 4 | Thái Cực đồ của Chu Đôn Di | 89 | Năm tầng từ Vô Cực đến muôn vật hóa sinh |
| 5 | Phương đồ 64 quẻ Tiên Thiên | 92 (gộp bảng nhỏ tr.91, 93, 96) | Bốn góc mười sáu quẻ là bốn tiết 7, 8, 9, 10 |
| 6 | Mười sáu ngôi lớn, bảy bậc của người và vật | 104, 105, 281, 282, 283 | 1, 12, 360, 4.320 nhân chéo; số càng nhỏ càng đáng nhiều |
| 7 | Mười sáu loại vật: bay, chạy, cây, cỏ nhân chéo | 273 | Đường chéo là loại thuần, mười hai ô còn lại là loại lai |

**Chỗ bản in sai tìm ra khi vẽ** (đã xem ảnh quét từng trang; hình vẽ theo chữ đúng và ghi ở chân hình):

- tr.89: hình 1-3 in 坤道成男 ở chỗ 乾道成男.
- tr.92: ô Tụy in 革, ô Cổ in 虫, ô Chấn thiếu số 四.
- tr.104: Cách và Đại Tráng in 4.360 (đúng 4.320); Phệ Hạp, Ly, Phong, Quy Muội in thiếu chữ số.
- tr.105: Tùy, Phệ Hạp, Chấn in thiếu chữ số. tr.281: Càn in 11, Chấn in 18.665.400 (đúng 18.662.400).
- tr.282: Ly, Phệ Hạp, Phong in sai số; tên ngôi 元之会 gán cho quẻ Lý ở ô bảng nhưng gán cho quẻ Quải ở hai lời chú.
- tr.283: ô Quải in "đáng triệu" (đúng là ức); dòng "vật đáng triệu vật" ghi 元之会 (đúng 元之元).
- tr.273: 鹏鹗, 华蓬, 根簧 lệch với lời văn tr.272 (雕鹗, 萍蓬, 根荄).

Vậy mục 6 phần "còn nợ" của ADR-0006 ("bảng số bản quét hỏng") đóng lại: chỗ sai nằm ở bản in, đã xem đủ các trang và đã
có hình đúng thay cho bảng.

Kiểm: `tests/test_ve_hinh_hoang_cuc.py` (vào cổng, 183 tệp) và một test gắn hình trong `tests/test_dich_lai_tu_chu_han.py`.
Sinh lại ba tệp đọc khi chưa gắn hình cho ra đúng từng byte tệp cũ, nên việc gắn hình không đổi chữ nào của bản dịch.

## Còn nợ

1. Hình mới nằm ở tệp đọc và tệp PDF trên máy dev. Chưa lên màn "Dịch sách" / thư viện trên web, chưa vào sách xuất bản.
2. Các sách đã dịch trước đây có hình (Mai Hoa quyển 3, Tử Vi quyển 1, Thiết Bản, phần còn lại của Hoàng Cực) chưa vẽ
   lại theo cách này. Thứ tự do CEO quyết.
3. Ghi chú "ngờ bản quét" của tr.92 và tr.104 trong tệp trang vẫn gọi lỗi in là lỗi quét.
4. Bộ vẽ hiện viết riêng cho Hoàng Cực. Khi vẽ cuốn thứ hai thì tách phần dùng chung (chữ, hộp, vạch quẻ, kết xuất).

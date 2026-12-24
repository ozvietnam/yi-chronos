# ADR-0039: Trụ tháng, trụ năm đổi đúng phút giao tiết

- **Ngày:** 2026-12-24
- **Trạng thái:** CEO giao sửa ("Sửa luôn"), nhánh `fix/tru-thang-theo-phut-giao-tiet`, PR #125 đã gộp + lên máy chủ 24/12. (Số 0037 ở PR #121, số 0038 ở PR #124.)
- **Người quyết:** CEO Thắng (sửa); Claude (cách sửa)

## Bối cảnh
Việc số 7 ở mục "Việc lộ ra" của ADR-0034. `core/chronos.py` đổi trụ tháng, trụ năm từ đầu ngày giao tiết. «Dự đoán theo Tứ trụ»
tr. 41: "Nếu sinh vào đúng ngày giao tiết thì phải tra xem giao tiết lúc mấy giờ để lấy trụ tháng cho chính xác." Ví dụ ở tr. 268–269.

PR #121 (rà soát trang Tứ Trụ, 109 tệp) đã có bản sửa đúng nhưng còn chờ nhiều câu CEO quyết. Tách riêng phần này để khách được sửa sớm.

## Quyết định
1. Lấy **nguyên văn** phần tính của PR #121 (bản `52be07d2`): `core/tiet_khi.py`, hai hàm trong `core/chronos.py`, tham số `thoi_diem_giao_tiet`. Không viết
   bản thứ hai.
2. Giờ mặt trời thật (dời theo kinh độ nơi sinh) chỉ dùng cho trụ ngày, trụ giờ. Giao tiết là một lúc chung cho cả Trái đất.
3. **Trực vẫn theo cả ngày** (`_chi_thang_cua_ngay_lich`): một ngày chỉ có một Trực. Không tách ra thì Trực đổi giữa ngày giao tiết.
4. Lá Tử Vi trên cảnh 3D (`engine/natal_universe.py`) lấy năm âm lịch như trang Tử Vi (ADR-0009). Trước đó lấy năm theo Lập xuân nên người
   sinh giữa Lập xuân và Tết (61 trên 3.000 lá thử) thấy sai Cục và sai chỗ các sao chính.

## Đo
So với kinh độ Mặt trời của bảng JPL, không qua thư viện lịch:

| | Cũ lệch | Mới lệch |
|---|---|---|
| Trụ tháng, 20.000 thời điểm ngẫu nhiên 1940–2040 | 355 (1,8%) | 0 |
| Trụ năm, cùng 20.000 thời điểm | 28 (0,14%) | 0 |
| 7.272 thời điểm cách mốc giao tiết 3 phút, 1 giờ, 10 giờ | 3.098 tháng, 257 năm | 0 |

## Hệ quả
- Đổi theo: Bát Tự, Hà Lạc, Thiết Bản, Đông y, Lục Hào, hợp hôn, vì đều gọi chung một hàm. Chỉ người sinh trong ngày giao tiết (hoặc sau 23 giờ
  hôm trước) mới thấy khác.
- Bài đã viết và lưu trước đó không tự đổi.
- Trong sách, giờ giao tiết là giả thiết ("giả thiết 3 giờ 30 ngày đó là lập xuân"), nên test lấy giờ ở hai bên mốc thật. Ví dụ 2 tr. 268 in
  tháng "tân hợi" là in sai: tháng chạp năm Bính là Tân Sửu.

## Chưa làm
- Tuổi khởi đại vận còn dùng phép ước tiết khí cũ. PR #121 đã sửa, không tách ra đây vì gắn với nhiều phần khác của PR ấy.
- ~~Kỳ Môn còn tính trụ tháng theo cả ngày.~~ Đã sửa, xem phần bổ sung.
- Mai Hoa lấy chi năm theo Lập xuân: câu còn ngỏ số 2 của ADR-0034.

## Bổ sung 2026-12-24 (chiều): Kỳ Môn
CEO: "sửa luôn trụ tháng bên Kỳ Môn". PR #137, CEO duyệt, đã gộp và lên máy chủ 24/12 (`8440ca0f`).

- **Trụ tháng, trụ năm:** lấy cùng `core/tiet_khi.py` với Bát Tự. Bản gốc đổi từ đầu ngày; trước năm 1900 lại lấy theo tháng âm lịch.
- **Tiết khí, kéo theo cục và cả bàn:** đo mới lộ. Bản gốc đem giờ nhập (giờ Việt Nam) so với giờ Bắc Kinh, nên tiết khí đổi trễ đúng
  một giờ. Sửa cùng lúc, vì nếu không thì trong giờ ấy bàn ghi tháng Dần mà tiết vẫn là Đại hàn.
- **Sách:** «Kỳ Môn Độn Giáp», Đàm Liên, tr. 64: muốn tính tỉ mỉ phải biết giờ giao tiết; ngày đã tới tiết khí mà chưa tới giờ giao thì
  "vẫn được tính là của tiết khí trước".
- **Giờ nhập hiểu là giờ thứ 7.** Lùi giờ cho người sinh 1943–1975: xem bổ sung 2.

So với kinh độ Mặt trời của bảng JPL:

| | Cũ lệch | Mới lệch |
|---|---|---|
| 4.000 thời điểm ngẫu nhiên 1940–2040 | 77 tháng, 3 năm, 15 tiết khí | 0 |
| 4.104 thời điểm sát mốc (3 phút tới 10 giờ) | 801 tháng, 66 năm, 1.366 tiết khí | 0 |

Để lại, chưa có sách phân xử: `moonhorse` (天馬) của mã ngoài tra theo chi NGÀY, tên gọi thì là ngựa của THÁNG. Màn hình không hiện sao này.

## Bổ sung 2, 2026-12-24 (tối): bàn theo khắc, can thiên bàn, lùi giờ
CEO: "Đưa lên luôn. Và hoàn thành goal". Nhánh `fix/ky-mon-phut-va-lui-gio`.

- **Bàn theo khắc (cách "phút") báo lỗi ở 106 trên 600 thời điểm.** Mã ngoài trộn hai cục trong một bàn: địa bàn theo khắc, Trực Phù và Trực Sử
  theo giờ. Tác giả đã sửa thành một cục trong bản 2026; ta làm theo. 1.500 thời điểm, đủ 36 trường hợp cục và tuần: khớp hết bảng của tác giả.
- **Chưa có sách.** Cả thư viện không cuốn nào dạy lập bàn theo khắc; căn cứ duy nhất là mã của tác giả. Màn hình nói thẳng điều đó, tên đổi từ
  "Phân gia (phút, chính xác)" thành "Khắc gia (mười phút một bàn)".
- **Can thiên bàn đi theo sao.** «Kỳ Môn Độn Giáp», Đàm Liên, tr. 80: "Trực Phù tuỳ thời theo thiên Can". Với bàn theo giờ, 1.500 thời điểm mỗi cách
  thì chỉ 17 và 18 thời điểm đổi can, đều là lúc Trực Phù rơi vào trung cung; thêm chừng 17% số bàn trước đây thiếu ô trung cung nay đủ chín ô.
- **Lùi giờ 1943–1975 (ADR-0040):** hai cổng Kỳ Môn nhận `timezone`, màn hình dùng ô hỏi nơi sinh chung. Áp cho cả bàn hỏi việc: giờ nhập là giờ đồng hồ,
  của năm nào thì theo đồng hồ năm ấy. Test quét cổng nay thấy cả cổng nhận ngày giờ rời từng ô.
- **Trên điện thoại** trang Kỳ Môn tràn khỏi màn hình, chữ bị cắt bên phải: đã sửa.

Chưa soát: cách Trí nhuận chưa so với phép của sách.

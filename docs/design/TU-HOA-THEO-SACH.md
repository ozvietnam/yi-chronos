# Bảng Tứ Hóa theo can năm: mỗi sách chép thế nào

**Ngày:** 2026-12-23 · thuộc việc đọc cả thư viện ([ADR-0011](../decisions/0011-doc-ca-thu-vien-lop-chu-truoc-hai-may-sau-co-thang-do.md))
**Dữ liệu:** `data/tu_dien_co_nguon/tu_hoa_theo_sach.json` (máy rút, có trang) · `data/tu_dien_co_nguon/tu_hoa_chep_tay.json` (phần chép bằng mắt)
**Lệnh:** `scripts/tu_dien_tu_vi.py tu-hoa` · **Test:** `tests/test_tu_dien_tu_vi.py` (năm bài về Tứ Hóa, nằm trong cổng kiểm tra)

## Vì sao làm

Tứ Hóa là bốn sao hoá Lộc, Quyền, Khoa, Kỵ, an theo can của năm sinh bằng một bài quyết mười câu. Máy dùng một bảng duy nhất
(`TU_HOA_TABLE` trong `engine/tu_vi/an_sao.py`); phần vận hạn và lưu nguyệt cũng đọc từ bảng ấy. Sách thì không chép giống nhau ở vài can.
Kho chữ theo trang đã có 114 cuốn nên rút được ngay: cuốn nào chép cách nào, ở trang nào.

Tệp này **chỉ ghi sách chép gì**. Chỗ khác nhau có khi là hai phái nói khác nhau thật, có khi là sách in sai. Máy dùng các bảng này thế nào:
[ADR-0014](../decisions/0014-tu-hoa-chon-bang-theo-phai.md).

## Kết quả

Máy bắt được **22 tệp sách chép cả bảng** (vài cặp là hai tệp của cùng một sách, xem mục Giới hạn) và 4 cuốn chỉ nhắc lẻ.

**Sáu can mọi sách chép như nhau, và đều trùng bảng máy** (thứ tự Lộc · Quyền · Khoa · Kỵ):

| Can | Lộc · Quyền · Khoa · Kỵ | Số tệp sách chép |
|---|---|---:|
| Giáp | Liêm Trinh · Phá Quân · Vũ Khúc · Thái Dương | 21 |
| Ất | Thiên Cơ · Thiên Lương · Tử Vi · Thái Âm | 19 |
| Bính | Thiên Đồng · Thiên Cơ · Văn Xương · Liêm Trinh | 20 |
| Đinh | Thái Âm · Thiên Đồng · Thiên Cơ · Cự Môn | 21 |
| Kỷ | Vũ Khúc · Tham Lang · Thiên Lương · Văn Khúc | 22 |
| Quý | Phá Quân · Cự Môn · Thái Âm · Tham Lang | 18 |

**Bốn can có hơn một cách chép:**

| Can | Lộc · Quyền · Khoa · Kỵ | Số tệp sách | Máy đang dùng |
|---|---|---:|:---:|
| **Canh** | Thái Dương · Vũ Khúc · **Thái Âm · Thiên Đồng** | 13 | có |
| | Thái Dương · Vũ Khúc · **Thiên Đồng · Thái Âm** | 7 | |
| | Thái Dương · Vũ Khúc · **Thiên Phủ · Thiên Đồng** | 1 | |
| **Nhâm** | Thiên Lương · Tử Vi · **Tả Phù** · Vũ Khúc | 11 | có |
| | Thiên Lương · Tử Vi · **Thiên Phủ** · Vũ Khúc | 10 | |
| **Mậu** | Tham Lang · Thái Âm · **Hữu Bật** · Thiên Cơ | 19 | có |
| | Tham Lang · Thái Âm · **Thái Dương** · Thiên Cơ | 1 | |
| **Tân** | Cự Môn · Thái Dương · Văn Khúc · Văn Xương | 16 | có |
| | ba cách chép khác, mỗi cách chỉ ở một sách | 2 + 1 + 1 | |

Ở can nào máy cũng dùng một cách chép có trong sách (có test canh điều này).

### Can Canh: sao nào hoá Khoa, sao nào hoá Kỵ

- **Thái Âm hoá Khoa, Thiên Đồng hoá Kỵ** (máy đang dùng; 13 tệp): «Tử Vi Đẩu Số Tân Biên» phần 1 (tr. 16–17); «Tử Vi hoàn toàn khoa học» tập 1
  của Đằng Sơn (tr. 190, 214); «Khâm Thiên Tứ Hóa sơ cấp» (tr. 8) và «Tứ hóa thực chiến sơ cấp» (tr. 4) của Chiến Nguyễn; «Tử Vi Đẩu Số quyển
  thượng: mệnh lý» (tr. 185); «Sổ tử vi nghiệm» quyển thượng (tr. 15, hai tệp); tuyển tập tạp chí KHHB trước 1975 (tr. 359); «紫微斗数精成» và bản
  dịch «Đẩu số tinh thành» (tr. 37); «Tử vi trừ mê tín» (tr. 28); hai tệp «Tử Vi Đẩu Số Toàn Thư» có lời dịch (bản đầy đủ: tr. 143 và tr. 356).
- **Thiên Đồng hoá Khoa, Thái Âm hoá Kỵ** (7 tệp): «紫微斗数全书» bản chữ Hán giản thể (trang tệp 85, trang in 69); «Tử vi ảo bí» (tr. 86);
  «Tử vi thức hành» (tr. 20); hai sách của Thiên Lương («Tử vi nghiệm lý» và «Tử vi nghiệm lý tinh điển», tệp không đánh trang);
  «Tử vi trừ mê tín» (tr. 28, sách này chép cả hai cách);
  «Thiết Bản Thần Số» (tr. 12, sách môn khác chép lại bài quyết).
- **Thiên Phủ hoá Khoa, Thiên Đồng hoá Kỵ** (1 tệp): «Trung Châu Tử Vi Đẩu Số: Tam Hợp Phái» quyển 1 (tr. 66).

Vì sao máy theo cách thứ nhất đã có ghi từ trước ở nhật ký đọc Đằng Sơn (`tu-vi-dang-son-FULL-vong-10-p174-192.md`,
`tu-vi-dang-son-T2-vong-23-p36-53.md`). Điều mới ở đây là danh sách sách kèm trang.

### Can Nhâm: Tả Phù hay Thiên Phủ hoá Khoa

- **Tả Phù** (máy đang dùng; 11 tệp): «Tân Biên» phần 1 (tr. 17, sách viết "Phụ"); Đằng Sơn tập 1 (tr. 190, 214) và tập 2 (tr. 31);
  «Tứ hóa thực chiến sơ cấp» (tr. 4); «quyển thượng: mệnh lý» (tr. 185); «Tử vi đẩu số tinh hoa tập thành» (tr. 38); «紫微斗数精成» và bản dịch
  (tr. 37); hai sách của Thiên Lương nói trên; «Tử vi trừ mê tín» (tr. 28).
- **Thiên Phủ** (10 tệp): cả ba tệp «Toàn Thư» (bản chữ Hán giản thể trang tệp 85; bản dịch đầy đủ tr. 143 và 356; tệp quyển 2 phần 1 không
  đánh trang); «Tam Hợp Phái» quyển 1 (tr. 66); «Tử vi ảo bí» (tr. 86); «Tử vi thức hành» (tr. 20); «Sổ tử vi nghiệm» quyển thượng (tr. 15, hai tệp);
  tuyển tập KHHB (tr. 359); «Thiết Bản Thần Số» (tr. 12).

Tức là ở can Nhâm, **máy khác với «Toàn Thư»**: sách gốc mà hệ lấy làm nền (Iron Rule #6) ghi Thiên Phủ, máy ghi Tả Phù
(giống «Tân Biên» và Đằng Sơn). Sách Thiên Lương thì trong bảng ghi Tả Phụ, nhưng một câu văn ở tr. 173 bản «nghiệm lý toàn thư» lại ghi Phủ.

### «Toàn Thư» tự nó cũng không thống nhất ở can Canh

| Bản | Can Canh | Can Nhâm |
|---|---|---|
| Bản chữ Hán giản thể, bản quét (trang tệp 85) | 庚日武**同阴** (Đồng Khoa, Âm Kỵ) | 壬梁紫**府**武 |
| Bản dịch đầy đủ kèm chữ Hán phồn thể (tr. 356; lời dịch ở tr. 143) | 庚日武**陰同** (Âm Khoa, Đồng Kỵ) | 壬梁紫**府**武 |
| Tệp quyển 2 phần 1, chữ Hán giản thể kèm phiên âm và lời dịch (không đánh trang) | 庚日武**阴同** (Âm Khoa, Đồng Kỵ) | 壬梁紫**府**武 |

Các bản của cùng một bộ sách chép ngược nhau ở Khoa và Kỵ của can Canh. Giống chuyện bảng độ sáng: hình quyển 2 và danh sách quyển 3 của
chính «Toàn Thư» khác nhau ở 18 ô ([báo cáo](TOAN-THU-HAN-HINH-VA-LA-SO-MAU.md)).

### Can Mậu và can Tân

- **Mậu:** chỉ «Tam Hợp Phái» quyển 1 (phái Trung Châu, tr. 66) ghi Thái Dương hoá Khoa; 19 tệp còn lại ghi Hữu Bật.
- **Tân:** ba cách chép lẻ đều chỉ khác số đông đúng một chữ và mỗi cách chỉ ở một sách, nhiều phần là in sai: «Sổ tử vi nghiệm» (hai tệp của
  cùng một sách) ghi "Cơ" ở cột Lộc (số đông: Cự); «quyển thượng: mệnh lý» ghi "Vũ" ở cột Khoa (số đông: Khúc; đã xem ảnh, sách in vậy);
  «Tân Biên» phần 1 ghi "Lương" ở cột Quyền (số đông: Dương; đã xem ảnh bản điện tử, chưa có bản in giấy để so).

## Đã soát bằng mắt

| Sách | Trang | Kết quả |
|---|---|---|
| «紫微斗数全书» bản chữ Hán giản thể | trang tệp 85, ảnh 300 dpi | máy đọc đúng cả mười câu |
| «Tử Vi Đẩu Số Tân Biên» phần 1 | tr. 16–17 | sách kẻ bảng bốn cột, lớp chữ xếp lại theo cột nên máy đọc lẫn hàng → chép cả bảng bằng mắt |
| «Trung Châu Tử Vi Đẩu Số: Tam Hợp Phái» quyển 1 | trang tệp 66 (trang in 70) | máy đọc đúng: Mậu Tham Âm Dương Cơ, Canh Dương Vũ Phủ Đồng, Nhâm Lương Tử Phủ Vũ |
| «Tử Vi Đẩu Số quyển thượng: mệnh lý» | tr. 185 | máy đọc đúng chữ sách in; sách in "Giáng" ở can Giáp, "Hựu" ở can Mậu, "Vũ" ở cột Khoa can Tân |

## Giới hạn

1. Máy rút theo khuôn "can + bốn tên sao viết tắt". Sách viết thành câu văn đầy đủ thì không bắt được, nên vắng tên ở đây chưa chắc là sách
   không chép bảng.
2. Sách bản quét ngoài các chỗ ở bảng trên chưa mở ảnh.
3. 22 tệp không phải 22 đầu sách (đã so cụm tám chữ liền nhau): hai tệp «Sổ tử vi nghiệm» quyển thượng trùng nhau 100%; «紫微斗数精成» chứa 98,8%
   phần chữ Hán của bản dịch «Đẩu số tinh thành»; «Toàn Thư» có ba tệp. Hai tệp của Thiên Lương thì là hai văn bản khác nhau (trùng 0,1%). Con số là để biết cách chép nào phổ biến trong thư viện này, không phải để bỏ phiếu đúng sai.
4. Chín chỗ máy bắt lẻ nhưng không trùng cách chép nào đã gặp thì bỏ; các chỗ đã xem đều là máy bắt nhầm, chưa xem hết.

## Sách nói gì về chính chỗ khác nhau này

«Trung Châu Tử Vi Đẩu Số» quyển 1 (trang in 69–71) chép hai bài an Tứ Hóa cạnh nhau rồi nêu chỗ khác:

- **Lục Bân Triệu:** đủ mười can, trùng trọn bảng máy đang dùng (Mậu Hữu Bật, Canh Thái Âm hóa Khoa và Thiên Đồng hóa Kỵ, Nhâm Tả Phụ).
- **Vương Đình Chi:** ba can Mậu, Canh, Nhâm khác. Sách nêu điều cốt yếu là Tả Phụ, Hữu Bật không hóa Khoa.
- Sách còn nhắc hai thuyết khác ở can Canh, không chép trọn bảng: Mân phái (phái Thấu Thiên) "Canh Dương Vũ Đồng Âm", tức Thiên Đồng
  không hóa Kỵ; và một thuyết trong Bắc phái "Canh Dương Vũ Đồng Tướng", lấy Thiên Tướng hóa Kỵ.

## Đã làm: chọn bảng theo phái ([ADR-0014](../decisions/0014-tu-hoa-chon-bang-theo-phai.md))

Từ 2026-12-23 người xem chọn được bảng ngay dưới lá số; không chọn thì máy chạy như cũ. Năm bảng: số đông sách (mặc định), «Toàn Thư» bản chữ
Hán giản thể, «Toàn Thư» bản dịch đầy đủ, Trung Châu (Vương Đình Chi), Thiên Lương. Mỗi ô có test đối chiếu với tệp dữ liệu ở đây.

## Việc để ngỏ

- Tìm bản in giấy «Tân Biên» để biết chữ "Lương" ở can Tân là của sách hay của bản điện tử.

# Bảng độ sáng của 14 chính tinh: sách nói gì, máy đang dùng gì

Máy sinh từ `scripts/tu_dien_tu_vi.py do-sang`. Chữ sách lấy từ lớp chữ của PDF (đã giải mã bộ mã cũ), mỗi ô trong `data/tu_dien_co_nguon/do_sang.json` kèm câu sách và số trang PDF. Chưa người duyệt. Tệp này không sửa bảng máy đang dùng (`data/tu_vi/mieu_vuong_ham.json`).

Ký hiệu: M miếu · V vượng · Đ đắc · Lợi lợi ích · B bình hoà · Bđ bất đắc · L lạc · H hãm · «·» sách không nêu. Ô in đậm là ô sách khác máy; thêm dấu ‼ là trái phía (bên sáng, bên tối). Chữ nghiêng là ô suy ra bằng loại trừ.

## Con số

| Nguồn | Sao có danh sách | Ô chính tinh đọc được (trên 168) | Trong đó suy ra bằng loại trừ | Khớp máy | Khác mức | Trái phía | Sách không nêu | Dòng cần người xem |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Tử Vi Đẩu Số Tân Biên (Vân Đằng Thái Thứ Lang), phần 2 | 25 | 168 | 1 | 67 | 78 | 23 | 0 | 1 |
| Luận giải các chính tinh | 13 | 147 | 0 | 56 | 71 | 20 | 21 | 4 |

Ô suy ra bằng loại trừ: Thái Âm ở Mão = hãm. Sách in «mẫu» trong danh sách hãm (trang tệp 6); Mão là cung duy nhất sao này chưa có.

## So ba bảng: máy đang dùng, sách, và Tử Vi Đẩu Số Toàn Thư — hình «Thập nhị cung miếu vượng lạc hãm» (十二宫庙旺落陷图)

Bảng hình là bản chép từ ảnh quét của sách (ADR-0010, khuôn `tu_vi_do_sang_v2`). Tệp dùng ở đây: `data/tu_vi/do_sang_toan_thu_zh.json` của nhánh `feat/tu-vi-cau-sach-hop-la` (lần lưu c5c257cc), lúc viết chưa gộp vào nhánh chính. «Cùng phía»: khác tên mức nhưng cùng bên sáng, bên giữa hoặc bên tối.

| Sách | Ô cả sách và hình cùng nêu | Sách và hình cùng mức | Cùng phía | Lệch một bậc qua mức giữa | Trái phía | Máy giống sách | Máy giống hình | Máy không giống bên nào | … trong khi sách và hình cùng mức |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tử Vi Đẩu Số Tân Biên (Vân Đằng Thái Thứ Lang), phần 2 | 161 | 54 | 51 | 42 | 14 | 64 | 66 | 69 | 16 |
| Luận giải các chính tinh | 140 | 43 | 45 | 37 | 15 | 53 | 53 | 62 | 15 |

Ô máy đang dùng trái phía với cả «Tử Vi Đẩu Số Tân Biên (Vân Đằng Thái Thứ Lang), phần 2» lẫn hình (5 ô): Tử Vi ở Tỵ (máy lạc, sách miếu, hình vượng); Tử Vi ở Thân (máy lạc, sách miếu, hình vượng); Thiên Cơ ở Thân (máy lạc, sách vượng, hình đắc); Thiên Đồng ở Sửu (máy đắc, sách hãm, hình bất đắc); Thái Âm ở Mùi (máy lạc, sách đắc, hình đắc).

Ô máy đang dùng trái phía với cả «Luận giải các chính tinh» lẫn hình (4 ô): Tử Vi ở Tỵ (máy lạc, sách miếu, hình vượng); Tử Vi ở Thân (máy lạc, sách miếu, hình vượng); Thiên Cơ ở Thân (máy lạc, sách vượng, hình đắc); Thiên Đồng ở Sửu (máy đắc, sách hãm, hình bất đắc).

Hai cuốn «Tử Vi Đẩu Số Tân Biên (Vân Đằng Thái Thứ Lang), phần 2» và «Luận giải các chính tinh» cùng nói về 147 ô: 146 ô cùng mức, 1 ô khác mức.

## Từng sao

### Tử Vi

| | Tý | Sửu | Dần | Mão | Thìn | Tỵ | Ngọ | Mùi | Thân | Dậu | Tuất | Hợi | Trang PDF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Máy đang dùng | V | Đ | V | L | Đ | L | M | Đ | L | L | V | H | |
| Tử Vi Đẩu Số Toàn Thư — hình «Thập nhị cung miếu vượng lạc hãm» | B | M | M | V | Đ | V | M | M | V | V | Đ | V | |
| Tử Vi Đẩu Số Tân Biên | **B** | Đ | **M** | **B** | **V** | **M‼** | M | Đ | **M‼** | **B** | V | **B** | 3 |
| Luận giải các chính tinh | **B** | Đ | **M** | **B** | **V** | **M‼** | M | Đ | **M‼** | **B** | V | **B** | 53 |

### Thiên Cơ

| | Tý | Sửu | Dần | Mão | Thìn | Tỵ | Ngọ | Mùi | Thân | Dậu | Tuất | Hợi | Trang PDF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Máy đang dùng | V | L | L | M | V | Đ | V | H | L | M | V | Đ | |
| Tử Vi Đẩu Số Toàn Thư — hình «Thập nhị cung miếu vượng lạc hãm» | M | H | Đ | V | Lợi | B | M | · | Đ | M | Lợi | B | |
| Tử Vi Đẩu Số Tân Biên | **Đ** | **Đ‼** | **H** | M | **M** | **V** | **Đ** | **Đ‼** | **V‼** | M | **M** | **H‼** | 5 |
| Luận giải các chính tinh | **Đ** | **Đ‼** | **H** | M | **M** | **V** | **Đ** | **Đ‼** | **V‼** | M | **M** | **H‼** | 35 |

### Thái Dương

| | Tý | Sửu | Dần | Mão | Thìn | Tỵ | Ngọ | Mùi | Thân | Dậu | Tuất | Hợi | Trang PDF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Máy đang dùng | H | H | V | V | V | M | M | Đ | L | L | H | H | |
| Tử Vi Đẩu Số Toàn Thư — hình «Thập nhị cung miếu vượng lạc hãm» | H | Bđ | V | M | V | · | V | Đ | Đ | B | Bđ | H | |
| Tử Vi Đẩu Số Tân Biên | H | **Đ‼** | V | V | V | M | M | Đ | **H** | **H** | H | H | 5 |
| Luận giải các chính tinh | H | **Đ‼** | V | V | V | M | M | Đ | **H** | **H** | H | H | 25 |

### Vũ Khúc

| | Tý | Sửu | Dần | Mão | Thìn | Tỵ | Ngọ | Mùi | Thân | Dậu | Tuất | Hợi | Trang PDF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Máy đang dùng | V | M | Đ | H | M | L | V | M | Đ | H | M | L | |
| Tử Vi Đẩu Số Toàn Thư — hình «Thập nhị cung miếu vượng lạc hãm» | V | M | Đ | Lợi | M | B | V | M | Đ | Lợi | M | B | |
| Tử Vi Đẩu Số Tân Biên | V | M | **V** | **Đ‼** | M | **H** | V | M | **V** | **Đ‼** | M | **H** | 4, 5 |
| Luận giải các chính tinh | · | · | · | · | · | · | · | · | · | · | · | · |  |

### Thiên Đồng

| | Tý | Sửu | Dần | Mão | Thìn | Tỵ | Ngọ | Mùi | Thân | Dậu | Tuất | Hợi | Trang PDF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Máy đang dùng | Đ | Đ | M | V | H | M | L | L | M | Đ | L | M | |
| Tử Vi Đẩu Số Toàn Thư — hình «Thập nhị cung miếu vượng lạc hãm» | V | Bđ | Lợi | M | B | M | H | Bđ | V | B | B | M | |
| Tử Vi Đẩu Số Tân Biên | **V** | **H‼** | M | **Đ** | H | **Đ** | **H** | **H** | M | **H‼** | **H** | **Đ** | 4 |
| Luận giải các chính tinh | **V** | **H‼** | M | **Đ** | H | **Đ** | **H** | **H** | M | **H‼** | **H** | **Đ** | 39 |

### Liêm Trinh

| | Tý | Sửu | Dần | Mão | Thìn | Tỵ | Ngọ | Mùi | Thân | Dậu | Tuất | Hợi | Trang PDF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Máy đang dùng | V | Đ | M | H | L | H | V | Đ | M | H | L | H | |
| Tử Vi Đẩu Số Toàn Thư — hình «Thập nhị cung miếu vượng lạc hãm» | B | Lợi | B | B | Lợi | H | B | Lợi | M | B | Lợi | H | |
| Tử Vi Đẩu Số Tân Biên | V | Đ | **V** | H | **M‼** | H | V | Đ | **V** | H | **M‼** | H | 4 |
| Luận giải các chính tinh | V | Đ | **V** | H | **M‼** | H | V | Đ | **V** | H | **M‼** | H | 6 |

### Thiên Phủ

| | Tý | Sửu | Dần | Mão | Thìn | Tỵ | Ngọ | Mùi | Thân | Dậu | Tuất | Hợi | Trang PDF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Máy đang dùng | Đ | M | Đ | M | V | V | Đ | M | Đ | M | V | V | |
| Tử Vi Đẩu Số Toàn Thư — hình «Thập nhị cung miếu vượng lạc hãm» | M | M | M | Đ | M | Đ | V | M | Đ | V | M | Đ | |
| Tử Vi Đẩu Số Tân Biên | **M** | **B** | **M** | **B** | V | **Đ** | **M** | **Đ** | **M** | **B** | V | **Đ** | 5, 6 |
| Luận giải các chính tinh | **M** | **B** | **M** | **B** | V | **Đ** | **M** | **Đ** | **M** | **B** | V | **Đ** | 47, 48 |

### Thái Âm

| | Tý | Sửu | Dần | Mão | Thìn | Tỵ | Ngọ | Mùi | Thân | Dậu | Tuất | Hợi | Trang PDF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Máy đang dùng | M | M | H | H | H | H | H | L | L | Đ | V | M | |
| Tử Vi Đẩu Số Toàn Thư — hình «Thập nhị cung miếu vượng lạc hãm» | M | M | H | H | H | H | Bđ | Đ | Lợi | V | V | M | |
| Tử Vi Đẩu Số Tân Biên | **V** | **Đ** | H | *H* | H | H | H | **Đ‼** | **V‼** | **M** | **M** | M | 6 |
| Luận giải các chính tinh | · | · | **M‼** | · | · | · | · | · | · | · | **M** | M | 20 |

### Tham Lang

| | Tý | Sửu | Dần | Mão | Thìn | Tỵ | Ngọ | Mùi | Thân | Dậu | Tuất | Hợi | Trang PDF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Máy đang dùng | V | M | Đ | L | M | H | V | M | Đ | L | M | H | |
| Tử Vi Đẩu Số Toàn Thư — hình «Thập nhị cung miếu vượng lạc hãm» | V | Lợi | B | Đ | M | H | V | M | B | Lợi | M | H | |
| Tử Vi Đẩu Số Tân Biên | **H‼** | M | Đ | **H** | **V** | H | **H‼** | M | Đ | **H** | **V** | H | 6, 7 |
| Luận giải các chính tinh | **H‼** | M | Đ | **H** | **V** | H | **H‼** | M | Đ | **H** | **V** | H | 15 |

### Cự Môn

| | Tý | Sửu | Dần | Mão | Thìn | Tỵ | Ngọ | Mùi | Thân | Dậu | Tuất | Hợi | Trang PDF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Máy đang dùng | V | H | M | M | L | Đ | V | H | M | M | L | Đ | |
| Tử Vi Đẩu Số Toàn Thư — hình «Thập nhị cung miếu vượng lạc hãm» | V | Bđ | M | M | B | · | V | B | M | M | B | V | |
| Tử Vi Đẩu Số Tân Biên | V | H | **V** | M | **H** | **H‼** | V | H | **Đ** | M | **H** | Đ | 7 |
| Luận giải các chính tinh | V | H | **V** | M | **H** | **H‼** | V | H | **Đ** | M | **H** | Đ | 2 |

### Thiên Tướng

| | Tý | Sửu | Dần | Mão | Thìn | Tỵ | Ngọ | Mùi | Thân | Dậu | Tuất | Hợi | Trang PDF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Máy đang dùng | M | M | V | L | M | Đ | M | M | V | L | M | Đ | |
| Tử Vi Đẩu Số Toàn Thư — hình «Thập nhị cung miếu vượng lạc hãm» | M | M | M | H | B | Đ | Đ | Đ | M | H | Đ | Đ | |
| Tử Vi Đẩu Số Tân Biên | **V** | **Đ** | **M** | **H** | **V** | Đ | **V** | **Đ** | **M** | **H** | **V** | Đ | 7 |
| Luận giải các chính tinh | **V** | **Đ** | **M** | **H** | **V** | Đ | **V** | **Đ** | **M** | **H** | **V** | Đ | 50 |

### Thiên Lương

| | Tý | Sửu | Dần | Mão | Thìn | Tỵ | Ngọ | Mùi | Thân | Dậu | Tuất | Hợi | Trang PDF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Máy đang dùng | M | V | M | M | Đ | L | M | V | L | L | V | H | |
| Tử Vi Đẩu Số Toàn Thư — hình «Thập nhị cung miếu vượng lạc hãm» | M | V | M | M | M | B | M | V | H | Đ | M | H | |
| Tử Vi Đẩu Số Tân Biên | **V** | **Đ** | **V** | **V** | **M** | **H** | M | **Đ** | **V‼** | **H** | **M** | H | 7, 8 |
| Luận giải các chính tinh | **V** | **Đ** | **V** | **V** | **M** | **H** | M | **Đ** | **V‼** | **H** | **M** | H | 43 |

### Thất Sát

| | Tý | Sửu | Dần | Mão | Thìn | Tỵ | Ngọ | Mùi | Thân | Dậu | Tuất | Hợi | Trang PDF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Máy đang dùng | M | V | M | L | V | Đ | M | V | M | L | V | Đ | |
| Tử Vi Đẩu Số Toàn Thư — hình «Thập nhị cung miếu vượng lạc hãm» | · | M | M | V | Đ | B | V | · | M | V | M | B | |
| Tử Vi Đẩu Số Tân Biên | M | **Đ** | M | **H** | **H‼** | **V** | M | **Đ** | M | **H** | **H‼** | **V** | 8 |
| Luận giải các chính tinh | M | **Đ** | M | **H** | **H‼** | **V** | M | **Đ** | M | **H** | **H‼** | **V** | 30 |

### Phá Quân

| | Tý | Sửu | Dần | Mão | Thìn | Tỵ | Ngọ | Mùi | Thân | Dậu | Tuất | Hợi | Trang PDF |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Máy đang dùng | M | V | Đ | H | V | L | M | V | Đ | H | V | L | |
| Tử Vi Đẩu Số Toàn Thư — hình «Thập nhị cung miếu vượng lạc hãm» | M | V | Đ | H | V | B | M | · | · | H | V | B | |
| Tử Vi Đẩu Số Tân Biên | M | V | **H‼** | H | **Đ** | **H** | M | V | **H‼** | H | **Đ** | **H** | 8 |
| Luận giải các chính tinh | M | V | **H‼** | H | **Đ** | **H** | M | V | **H‼** | H | **Đ** | **H** | 10 |

## Dòng máy không dám gán, cần người xem ảnh trang

- Tử Vi Đẩu Số Tân Biên (Vân Đằng Thái Thứ Lang), phần 2, trang PDF 12, sao Thiên Riêu: «− Đắc địa: Dần, Mão, Mậu, Tuất» (chữ lạ trong danh sách cung: ['Mậu'])
- Luận giải các chính tinh, trang PDF 20: «Vượng địa: Thân, Tý» (không thấy đề mục sao ở gần)
- Luận giải các chính tinh, trang PDF 59, sao Vũ Khúc: «- Miếu địa: / - Vượng địa: / - Đắc địa: / - Hãm địa:» (4 nhãn độ sáng nhưng 1 danh sách cung)
- Luận giải các chính tinh, trang PDF 113: «- Vượng địa: Thìn, Tuất, Sửu, Mùi, Dần, Mão» (không thấy đề mục sao ở gần)
- Luận giải các chính tinh, trang PDF 113: «- Hãm địa: Tý, Ngọ, Thân, Dậu» (không thấy đề mục sao ở gần)

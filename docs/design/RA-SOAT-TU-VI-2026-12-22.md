# Rà soát trường phái Tử Vi — 2026-12-22

> CEO giao: *"nghiên cứu thật sâu trường phái tử vi trong repo… xem hệ thống chạy có sai sót gì không? kết quả đưa cho
> người dùng đã tốt chưa? sao nhiều phần luận giải khách chê khó hiểu, lặp lại. các sách trong thư viện đã thực sự
> biến thành tri thức… chưa? cách repo tổ chức data đã thật sự hiệu quả… chưa? giúp anh nâng cấp nhé."*
>
> Cách làm: chạy thật đường mà khách đi (`POST /api/tu-vi/3-layer/from-birth`) trên bản sao chỉ-đọc của
> `wiki.sqlite3`, đếm bằng máy, rồi mở sách kiểm từng chỗ nghi. Mọi con số dưới đây đều chạy lại được.
> Quyết định đi kèm: [ADR-0009](../decisions/0009-tu-vi-nam-am-lich-moi-cong-va-luat-trinh-bay.md).

## 1. Trả lời năm câu hỏi

| Câu hỏi | Trả lời ngắn |
|---|---|
| Hệ thống chạy có sai sót không? | Có. Nặng nhất là lỗi năm sinh quanh Tết ở cổng lập lá số chính (mục 2.1). Đã sửa cùng bốn lỗi nhỏ hơn. Còn một chỗ chưa sửa được vì thiếu nguồn: bảng độ sáng của sao (mục 4.1). |
| Kết quả đưa cho khách đã tốt chưa? | Chưa. Lá số tính đúng (trừ lỗi 2.1), nhưng phần chữ khách đọc còn dài, lẫn câu không áp dụng cho lá đó, và lời mở đầu dùng thuật ngữ. |
| Vì sao khách chê khó hiểu, lặp lại? | Ba nguyên nhân đo được (mục 3). Một đã sửa (lặp). Hai còn lại cần CEO quyết hướng (trang tinh hoa, ADR-0005). |
| Sách đã thành tri thức áp dụng được chưa? | Mới một phần nhỏ: 7 trên 59 cuốn Tử Vi đã tách thành ý; mỗi lần luận chỉ dùng tới chưa đầy 5% số ý đã tách (mục 5). |
| Cách tổ chức dữ liệu đã hiệu quả chưa? | Phần lưu câu trích và ghim nguồn tốt. Thiếu ba thứ: điều kiện áp dụng ở dạng máy kiểm được, một sổ nối sách với ý, bảng tra có nguồn từng ô (mục 6). |

## 2. Sai sót đã sửa trong đợt này

### 2.1 Người sinh giữa Lập Xuân và Tết bị lập sai lá ở màn hình chính (nặng)

Tử Vi đổi năm vào mùng 1 Tết. Bát Tự đổi năm vào Lập Xuân (khoảng 4/2 dương). Ngày 06/11 đã vá
`engine/tu_vi/from_birth.py`, nhưng cổng `/api/tu-vi/cast` (màn hình lá số chính và luận ba lớp) cùng chín chỗ khác
vẫn lấy năm theo Lập Xuân.

- Quét mọi ngày 1950–2012: **471 trên 23.011 ngày sinh (2,05%)** ra năm khác nhau giữa hai đường.
  Cả 471 lá sai Cục và Tứ Hóa, 444 lá sai vị trí 14 chính tinh.
- Ví dụ sinh 10/2/1950: cổng chính ra Canh Dần, Thủy Nhị Cục; đúng là Kỷ Sửu, Kim Tứ Cục.
- Cùng một người, màn hình lá số và màn hình vận hạn cho hai lá khác nhau (vận hạn dùng hàm đã vá).

Sửa: mọi chỗ lấy năm qua `from_birth.nam_can_chi_am_lich`. Thêm test quét mã
(`test_khong_con_cho_nao_lay_nam_sinh_theo_lap_xuan`): còn chỗ nào trong phần Tử Vi dùng `ganzhi.year` là cổng kiểm tra đỏ.
Bài học: lần trước vá một hàm và test một hàm, nên lỗi sống thêm sáu tuần ở cổng mà khách dùng nhiều nhất.

### 2.2 Bốn sửa nhỏ hơn

| Lỗi | Trước | Sau |
|---|---|---|
| Tuổi mụ tính theo năm dương | Lệch một tuổi cho người sinh tháng 1–2 dương trước Tết, và cho mọi người từ 1/1 dương tới Tết → có năm rơi sang đại vận khác | `from_birth.tuoi_mu` tính theo năm âm lịch, giờ Việt Nam |
| Nhãn 10 năm lưu niên (Chiếu Đởm Kinh) | Lấy can chi tại 1/1 dương nên cả 10 năm lệch một năm (2026 ghi Ất Tỵ) | Đúng can chi của năm (2026 = Bính Ngọ) |
| Ô giới tính của cổng ba lớp | Mô tả ghi "nam \| nu" nhưng gửi "nu" là lỗi 500 | Nhận "nu", "nữ", "M", "F"; giá trị lạ bị từ chối ngay ở đầu vào |
| Lời mở đầu gọi khách nữ là "Anh" | "Anh sinh năm Nhâm Thân…" | Xưng theo giới |

### 2.3 Cảnh báo "Nhân Cung" dựng trên một chữ sai

Xem tận mắt tệp PDF gốc (trang 63–64): tiêu đề mục in **NHÀN CUNG**, câu mở là "những danh từ Nhàn Cung hoặc Lạc
Nhàn", phần thân lại gõ "nhân cung". Trang 66 cùng sách viết "Thiên Cơ … ở nhàn cung (tức cung Tị)", đúng trường hợp có
trong bảng. Bước dọn chữ bằng máy còn đổi luôn tiêu đề thành "Nhân Cung", nên kho ý ghi sai theo.

Máy luận cũ ghi: *"⚠ Cảnh báo Nhân Cung — Trần Đoàn dạy… khả năng tốt giảm 80%"*, gọi đó là "đất đắc địa nghịch lý".
Ba chỗ sai: tên gọi; chữ "nghịch lý" là máy thêm; câu "giảm đến 80%" nằm trong đoạn bình của soạn giả Vũ Tài Lục,
không phải lời Toàn Thư. Cảnh báo này lại hiện ở gần như mọi lá và trái với bảng độ sáng ngay bên cạnh.

*(23/12: gốc chữ Hán là 闲宫, Toàn Thư quyển 2, trang in 76; bản Vũ Tài Lục sót Dậu của Thiên Lương.)*

Sửa: gọi đúng là nhàn cung, ghi đúng nguồn (bản Vũ Tài Lục), bỏ con số 80% khỏi câu hiện cho khách và câu mớm cho AI
viết, hạ từ "cảnh báo" xuống "ghi nhận", in kèm độ sáng mà bảng đang dùng để người đọc thấy hai nguồn chưa khớp.
**Chưa sửa:** các ý trong kho còn mang chữ "nhân cung" (nhóm `tdts.S4`), cần một lô sửa có ghi sổ theo ADR-0004.

## 3. Vì sao khách thấy khó hiểu và lặp

Đo trên lá mẫu (nữ, 15/3/1992 9:20) và 60 lá ngẫu nhiên:

| Số đo | Trước | Sau đợt sửa |
|---|---|---|
| Lượt câu sách trong một lá (lá mẫu) | 270 lượt, 183 câu khác nhau | 213 lượt, 205 câu khác nhau |
| Câu lặp nhiều nhất trong một lá (lá mẫu) | 10 lần | 3 lần |
| Câu lặp nhiều nhất, trung vị 60 lá | 6 lần | 2 lần |
| Độ dài phần "sách cổ nói", trung vị 60 lá | khoảng 300 nghìn ký tự | khoảng 254 nghìn ký tự |

1. **Một câu hiện ở nhiều cung (đã sửa).** Câu nói về tổ hợp sao hội chiếu khớp với 6–8 cung cùng lúc và hiện ở cả
   6–8 cung. Nay mỗi câu chỉ nêu một lần (cung Mệnh chọn trước), cung sau lấy câu kế tiếp trong hàng.
2. **Câu có điều kiện không được kiểm với lá (chưa sửa).** Máy lấy câu theo "sao nào ở cung nào". Ví dụ ở lá mẫu, cung
   Mệnh có Phá Quân một mình tại Tuất nhưng vẫn hiện câu "Tử Phá mệnh lâm ư Thìn Tuất Sửu Mùi" (cần Tử Vi đồng cung),
   lá số ví dụ của một cụ tuổi Giáp Dần, và câu "Số đàn bà Mệnh không nên có Phá Quân… tính tàn nhẫn". Bộ kiểm điều
   kiện đã viết sẵn ở `engine/tinh_hoa/dieu_kien.py` nhưng chưa nối vào đường khách đi.
3. **Trình bày theo "phái × mảnh trích", không theo ý (chưa sửa).** Phần sách cổ vẫn dài chừng 250 nghìn ký tự mỗi lá.
   Trong 183 câu của lá mẫu chỉ 20 câu có phần "vì sao". Bài AI viết được dặn "tận dụng MỌI trích sách" nên xếp chồng
   "Sách X trang Y viết…" và có chỗ biến câu điều kiện thành lời phán.
4. **Lời mở đầu còn thuật ngữ và giọng phán (chưa sửa).** Ví dụ "Bậc tuổi 3: Chi sinh Can — đời gặp may nhiều hơn thực
   lực". Chỗ này trái Iron #8 (mệnh là động từ) và cần viết lại nội dung, không chỉ sửa mã.

Hướng xử lý 2, 3, 4 đã có: trang tinh hoa ([ADR-0005](../decisions/0005-lop-tinh-hoa-trang-sao-cung.md)) gom nguyên liệu của
một cặp sao và cung thành một trang, kiểm điều kiện trên lá, mỗi ô trỏ về ý sách. Bản thử 14 trang đang chờ CEO đọc.

## 4. Chưa sửa được vì thiếu nguồn

### 4.1 Bảng độ sáng của sao (`data/tu_vi/mieu_vuong_ham.json`)

Bảng 14 sao × 12 cung quyết định câu nào được coi là hợp với lá. Chỉ 21 trên 168 ô ghi trang sách, và 4 trong 21 ô
đó lại khác với chính bảng đang chạy (Cự Môn ở Dần, Mão, Thìn; Liêm Trinh ở Sửu). Các phái xếp khác nhau mà máy dùng
một bảng chung. Bảng gốc là một hình trong quyển 2 của Toàn Thư, và bản chữ Hán trong kho chỉ có quyển 1, 3, 4.
Việc cần làm (theo ADR-0007, hình trước chữ sau): xem ảnh quét, nhập lại từng ô có kiểm, ghi nguồn từng ô, và cho
phép mỗi phái một bảng.

## 5. Sách đã thành tri thức chưa

| Số đo | Giá trị |
|---|---|
| Sách Tử Vi trong danh mục thư viện (`books.json`) | 59 cuốn, 15.235 trang, cả 59 ghi "bước 1" |
| Sách Tử Vi đã tách thành ý trong kho | 7 cuốn và 3 kênh video, 39.143 ý |
| Ý Tử Vi mà 60 lá ngẫu nhiên chạm tới qua luận ba lớp | 1.730 ý (4,4%) |
| Ý có lời giải nghĩa đi kèm (cả kho) | 7.712 trên 69.048 (khoảng 11%) |
| Phái Thiên Kỷ: đoạn đã nạp / ý đã tách | 1.848 đoạn / 6 ý (chờ kết quả GPU #133, #134) |

Kho ý theo từng cuốn (đoạn / ý / ý có giải nghĩa): Trung Châu quyển 2: 894 / 13.961 / 2.370 · Toàn Thư chữ Hán q1, q3,
q4: 1.196 / 7.056 / 0 · Hàm Số: 209 / 4.398 / 1.184 · Toàn Thư bản Vũ Tài Lục: 143 / 3.096 / 1.153 · Nghiệm Lý (Thiên
Lương): 171 / 2.793 / 769 · Toàn Thư bản Việt dịch từ Trung: 58 / 1.999 / 980 · Tường Tế: 101 / 1.259 / 1.255 · ba
kênh video: 276 / 4.560 / 0.

Vì sao chỉ 4,4% tới người đọc: mỗi sao ở mỗi cung, máy lấy tối đa 3 câu của mỗi phái theo thứ tự có sẵn. Ai có cùng sao
cùng cung cũng nhận đúng mấy câu đó. Bản Toàn Thư chữ Hán (7.056 ý) và bản Tường Tế không nằm trong danh sách phái của
đường luận ba lớp (`SCHOOL_MAP` trong `engine/tu_vi/cross_school.py`) nên đường này không trích tới.

Kênh Nguyệt Đồ (1.535 ý) có trong danh sách phái nhưng 76 ý đã gắn sao và cung của kênh này mang khoá có dấu
("thiên_cơ", "mệnh") trong khi máy tra bằng khoá không dấu, nên chưa ý nào tới được bài luận. Gọi thẳng bằng khoá có dấu
thì hàm lấy câu văng lỗi (thiếu tên phái); đã vá cho hàm bỏ qua êm. Nối kênh này vào bài luận vẫn chờ CEO duyệt.

## 6. Cách tổ chức dữ liệu

Tốt: mỗi ý giữ câu trích, trang, sách; bảng `atom_ghim` cho biết câu trích có đúng nguyên văn không (ADR-0004); có
đối chiếu theo phái.

Thiếu:

1. **Điều kiện áp dụng không ở dạng máy đọc được.** "Sao nào, đồng cung với ai, ở chi nào, tuổi gì, nam hay nữ" nằm
   trong lời văn. Bộ lọc hiện có đoán từ chữ nên sót (mục 3.2). Đây là gốc của chuyện khó hiểu.
2. **Thư viện và kho ý là hai sổ rời.** Danh mục ghi 59 cuốn đều ở bước 1 trong khi 7 cuốn đã vào kho. Không có nơi
   nào trả lời "cuốn này đọc tới đâu, tách bao nhiêu ý, bao nhiêu ý đã tới bài luận".
3. **Bảng tra không có nguồn từng ô** (mục 4.1), và bước dọn chữ bằng máy có thể sửa cả tiêu đề (mục 2.3) mà không
   để lại dấu.
4. **Liên kết chéo có dữ liệu nhưng đường luận chưa dùng.** `atom_relations` có 107.030 dòng; luận ba lớp không đọc
   bảng này. Tìm bằng chữ Hán trong kho còn yếu (GĐ 2 của ADR-0004).
5. **Một phép tính có nhiều bản.** Lỗi 2.1 sinh ra vì có hai đường lập lá số. Nay có test quét mã giữ một đường.

## 7. Việc chờ CEO quyết

1. Gộp nhánh sửa lỗi này (gộp là lên máy chủ thật).
2. Có làm rộng trang tinh hoa (ADR-0005) để xử lý mục 3.2 đến 3.4 không.
3. Nhập lại bảng độ sáng từ ảnh quét, mỗi phái một bảng (mục 4.1).
4. Sổ chung nối thư viện với kho ý (mục 6.2), và thứ tự đọc 52 cuốn còn lại.

## 8. Chạy lại các phép đo

```bash
# Test khoá các lỗi đã sửa (nằm trong cổng kiểm tra)
.venv/bin/python3 -m pytest tests/test_tu_vi_lunar_year_boundary.py tests/test_tu_vi_paradigm_engine.py -q
```

Các phép đo trên kho (số câu lặp, độ phủ) cần `data/yi_wiki/wiki.sqlite3`; chạy `render_from_birth` trên một loạt ngày
sinh rồi đếm `atom_id` trong `lop_3_sach_co`.

---

# Phần bổ sung — đợt 2 (đêm 22/12, [ADR-0010](../decisions/0010-tu-vi-cau-sach-phai-hop-la-va-bang-do-sang-co-nguon.md))

CEO: "Gộp và làm tiếp theo kế hoạch em đưa ra. Dùng lá số của anh test." Đợt 1 (PR #87) đã gộp và đã lên máy chủ; kiểm
ngay trong container máy chủ: sinh 10/02/1950 ra Kỷ Sửu, Kim Tứ Cục.

## 9. Câu sách phải hợp lá; lời mở đầu bằng lời thường

Đo trên lá của CEO (sinh 05/06/1988 23:30, nam), qua `render_from_birth`:

| Số đo | Trước | Sau |
|---|---|---|
| Câu sách hiện dưới các chính tinh | 99 | 84 |
| Trong đó câu nói về cấu hình sao lá không có | 23 | 0 |
| Câu nói theo năm, theo vận lẫn vào lá gốc | 2 | 0 |
| Câu máy chưa rõ (giữ lại) | 3 | 4 |
| Câu bị gạt khỏi nguồn (không trùng) | — | 40 không hợp lá + 11 tùy vận + 91 câu tổ hợp |

40 lá ngẫu nhiên: trung vị 79,5 câu hiện (49 câu nói đúng cấu hình của lá), gạt 41,5 + 13 câu; số chính tinh bị trống
câu: trung vị 0, nhiều nhất 2; thời gian một lá trung vị 0,61 giây. Lý do gạt nhiều nhất: câu theo năm/vận, câu nói vị
trí khác, câu "sao X Hóa Kỵ/Lộc" trong khi Hóa đó đi với sao khác, câu cho tuổi khác.

Lớp 1 cũ là ba dòng thuật ngữ của cụ Thiên Lương. Lớp 1 mới là bản đồ lá số: năm sinh, cung Mệnh, cung Thân, ba cung
nhìn về Mệnh, Tứ Hóa, đại vận hiện tại, mỗi tên cung có chú nghĩa.

## 10. Bảng độ sáng: bảng đang dùng không trùng hình trong sách

Nguồn: hình 十二宫庙旺落陷图, 紫微斗数全书 quyển 2, trang in 87 (trang 103 của `tuvidauso-zh.pdf`). Xem ảnh 400 dpi,
chép đủ 84 ô (7 mức × 12 cung) vào `data/tu_vi/do_sang_toan_thu_zh.json`.

| So 14 chính tinh × 12 cung | Số ô |
|---|---|
| Bảng đang dùng giống hình | 66 |
| Khác mức | 95 |
| — trong đó đảo hẳn sáng ↔ tối | 14 |
| Hình không ghi, hoặc ghi hai lần | 7 |

- Hình có bảy mức; bảng đang dùng có sáu và dùng chữ "lạc" cho nhiều ô hình ghi "bình hòa" hay "đắc địa".
- Bảy chỗ bản in có vấn đề (đã ghi trong tệp): cột Mùi chữ 破 ở cả hàng miếu và hàng vượng, không có chữ 杀; cột Tý
  không có 杀; cột Mùi không có 机; cột Tỵ không có 日 và 巨; cột Thân không có 破. Máy để trống, không đoán.
- Có ô bảng đang dùng không phái nào đỡ (Tử Vi "hãm" ở Hợi). Có ô khác vì phái khác nhau thật (Tham Lang ở Mão: hình ghi
  đắc địa; sách Việt quen gọi hãm). Vì vậy **chưa đổi bảng**; chờ CEO chọn bảng theo phái.
- Trên lá của CEO: 8 trong 14 sao lệch, 3 sao đảo hẳn (Tử Vi và Tham Lang ở Mão, Thiên Cơ ở Dần: đang hiện "lạc", hình
  ghi vượng / đắc / đắc).

## 11. Sổ nối thư viện với kho ý (Tử Vi)

Kho có 39.143 ý Tử Vi trong 12 bộ. Cột cuối cho biết bộ đó có tới được bài luận của khách không (`SCHOOL_MAP` trong
`engine/tu_vi/cross_school.py`).

| Bộ trong kho | Sách trong thư viện | Số ý | Phần sách đã tách | Tới bài luận |
|---|---|---|---|---|
| `trung-chau-tu-vi-dau-so-2` | Trung Châu Tử Vi Đẩu Số, quyển 2 (Vương Đình Chi) | 13.961 | tr. 5–900 | có |
| `tuvidauso-zh-q1q3q4` | 紫微斗数全书 bản chữ Hán, quyển 1, 3, 4 | 7.056 | tr. 16–299 | **chưa** |
| `tu-vi-ham-so` | Tử Vi Hàm Số (Nguyễn Phát Lộc) | 4.398 | tr. 2–238 | có |
| `tu-vi-dau-so-toan-thu-vu-tai-luc` | Tử Vi Đẩu Số Toàn Thư (Vũ Tài Lục dịch) | 3.096 | tr. 3–170 | có |
| `tu-vi-nghiem-ly-toan-thu-thien-luong` | Tử Vi Nghiệm Lý Toàn Thư (Thiên Lương) | 2.793 | tr. 2–185 | có |
| `tu-vi-dau-so-toan-thu-zh` | 紫微斗数全书 bản chữ Hán, phú quyển 1 và sao × cung quyển 3 | 1.999 | tr. 16–198 | có |
| `tuvi-bon-ba-tiktok` | kênh Tử Vi Bôn Ba (98 bài nói) | 1.962 | đủ | có |
| `nguyet-do-so-menh-tiktok` | kênh Nguyệt Đồ Số Mệnh | 1.535 | đủ | **chưa** (thiếu tên hiển thị) |
| `tuvifull-tu-vi-dau-so-tuong-te` | Tử Vi Đẩu Số Tường Tế | 1.259 | tr. 1–103 trên 1.378 | **chưa** |
| `tu-vi-huy-tuan-tiktok` | kênh Huy Tuấn Tử Vi | 1.063 | đủ | có |
| `tuvi-toan-thu-lht-zh` | 紫微斗数全书 (bản khác) | 15 | 1 trang | chưa |
| `tu_vi_tianji` | Thiên Kỷ (Nghê Hải Hạ), 169 đoạn nguyên văn | 6 | chờ tách ý | chưa |

Cộng lại: 29.272 ý (75%) nằm trong bộ tới được bài luận; 9.871 ý (25%) đã tách mà chưa tới.

**Danh mục thư viện (`books.json`) lệch với kho:**

- 60 mục Tử Vi, 15.581 trang; 59 mục ghi "bước 1" dù 5 cuốn trong số đó đã vào kho.
- Khoảng 12 mục trùng nhau: sáu mục "Tử Vi Đẩu Số Toàn Thư 1-1 … 3" và ba mục "Đạo Tạng" ghi 0 trang; Nghiệm Lý có bốn
  mục; Toàn Thư bản Việt có hai mục. Số đầu sách thật vào khoảng 48.
- Trung Châu quyển 2 và Hàm Số có trong kho nhưng không có mục trong danh mục. Mục "Tam Hợp Phái quyển 2" cũng 900
  trang như Trung Châu quyển 2: cần mở tệp xem có phải cùng một cuốn đặt nhầm tên.

**Thứ tự đọc đề xuất** (cổ văn trước, lấp chỗ bài luận đang mỏng; chờ CEO duyệt):

1. Nối `tuvidauso-zh-q1q3q4` vào bài luận sau khi soát trùng với `tu-vi-dau-so-toan-thu-zh`: đây là nguyên văn chữ Hán
   của sách gốc, đã tách sẵn 7.056 ý.
2. Tách nốt Tường Tế (mới 103 trên 1.378 trang).
3. «Cách xem vận hạn hàng năm» (352 trang) và hai cuốn Tứ Hóa của Chiến Nguyễn (134 + 55 trang): phần vận hạn và Tứ Hóa
   của bài luận đang mỏng nhất.
4. «Trung Châu Phái Thâm Tạo Giảng Nghĩa» bản chữ Hán (595 trang): đã có kế hoạch dùng cho phần hôn nhân nữ mệnh.
5. «Tử Vi Đẩu Số Tân Biên» (hai phần): cần cho bảng độ sáng theo cách gọi của sách Việt (mục 10).
6. «Tử Vi Đẩu Số Phú Giải» (114 trang) và «Tử Vi Hoàn Toàn Khoa Học» tập 1 (380 trang; đã đọc sâu, chưa tách ý).

## 12. Bài luận do máy viết (23/12, đợt 6)

Phần khách chê "dài, khó hiểu, lặp" chủ yếu nằm ở đây. Khi đo thì bài đã không viết được từ khoảng tháng 7 (khóa của các
nhà cung cấp hết hiệu lực, màn hình không báo). Đã sửa cho viết được, rút còn khoảng một nửa, bỏ chữ nghề, chỉ đưa cho máy
câu sách tả đúng lá. Chi tiết và số đo: ADR-0012.

## 13. Phần "Mười hai cung" (23/12, đợt 7)

Đo trên 72 lá bất kỳ: 854 trên 864 cung có câu để đọc (10 cung trống ở Huynh Đệ, Nô Bộc, Phụ Mẫu, nơi sách nói ít); 66 trên 72
lá ra năm câu đầu của cung Mệnh khác nhau, các lá trùng là cùng thế sao; 2,4% câu còn chữ nghề nặng, xếp cuối. Mỗi lần mở
trang không gọi AI. Lỗi tìm được khi đọc trên lá thật: mọi lá có Thiên Tướng đều bị gắn "đúng lá này" cho hai thế trái
ngược nhau; đã đối chiếu theo định nghĩa của Trung Châu quyển 2, trang 537. Câu về sao nhỏ (Thiên Riêu, Cô Thần…) hiện cả
khi lá không có sao ấy ở cung đang đọc; nay máy đối chiếu thêm 32 sao nhỏ. Chi tiết: ADR-0016.

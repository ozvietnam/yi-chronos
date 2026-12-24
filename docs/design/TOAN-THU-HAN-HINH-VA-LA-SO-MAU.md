# «紫微斗数全书» bản chữ Hán: danh mục hình, danh sách độ sáng quyển 3, và 114 lá số mẫu

Lập ngày 2026-12-23, sau khi hai máy Google đọc cả cuốn (347 trang tệp, đêm 22/12) và theo [ADR-0007](../decisions/0007-sach-co-hinh-ve-lai-hinh-truoc.md):
sách có hình thì xem hình trước. Máy sàng hình (`scripts/tim_trang_hinh.py`) nghi tới 237 trên 347 trang vì sách nhiều thơ phú dòng ngắn,
nên danh mục dưới đây chốt bằng **mắt, xem cả 347 trang trên 9 tờ tổng**. Số trang ghi cả hai: trang tệp PDF và trang in (trang in = trang tệp − 16).

Đây là việc **máy đọc và người chép số liệu**, chưa phải đọc sâu cuốn sách. Lời bình ở đây chỉ dừng ở chỗ phép tính phân xử được.

## 1. Danh mục hình

Cả cuốn có **66 trang hình**: 9 trang hình an sao ở quyển 2 và 57 trang lá số mẫu ở quyển 4. Các trang còn lại là chữ.

| Trang tệp | Trang in | Tên trong sách | Là gì | Đã làm |
|---|---|---|---|---|
| 95–99 | 79–83 | 定金木水火土局 (năm hình: 金四局, 木三局, 水二局, 火六局, 土五局) | ngày sinh nào thì Tử Vi đóng cung nào | chép 150 ô, **vẽ lại** ([hình 1](../hinh/tu-vi-toan-thu/h01-tr079-083-tu-vi-theo-cuc-va-ngay-sinh.svg)) |
| 100 | 84 | 安紫微天府图 | Tử Vi ở đâu thì Thiên Phủ ở đâu | chép, **vẽ lại** ([hình 2](../hinh/tu-vi-toan-thu/h02-tr084-tu-vi-thien-phu-doi-nhau.svg)) |
| 101 | 85 | 伤使祸福紧慢图 | Thiên Thương, Thiên Sứ gặp hạn: nhanh, chậm | chưa |
| 102 | 86 | 禄权科忌图 | Lộc, Quyền, Khoa, Kỵ đắc địa hay không | chưa |
| 103 | 87 | 十二宫庙旺落陷图 | độ sáng của sao theo 12 cung | đã chép từ PR #88 (`data/tu_vi/do_sang_toan_thu_zh.json`) |
| 200 | 184 | 古今富贵贫贱夭寿命图 (trang tên quyển 4) | mở đầu phần lá số mẫu | — |
| 201–257 | 185–241 | 114 lá số, mỗi trang hai lá | lá số của người xưa kèm lời bình | chép ô giữa của cả 114 lá (mục 3); 12 ô sao: máy đọc 2.609 chỗ (mục 3b) |

Không phải hình nhưng in theo kiểu bảng: trang tệp 179–194 (quyển 3) có danh sách độ sáng từng sao với chữ khoanh tròn 庙 旺 地 平 利 陷 (mục 2).
Phần còn lại: bìa (1–3), quyển 1 đến quyển 3 là chữ (4–94, 104–199), lời phê mẫu 批命 (258–265), phụ lục một «续道藏» 三卷本《紫微斗数》(266–345),
phụ lục hai «宋史·陈抟传» (346–347).

Hai hình vẽ lại nằm ở [`docs/hinh/tu-vi-toan-thu/`](../hinh/tu-vi-toan-thu/); mã vẽ `scripts/ve_hinh_tu_vi_toan_thu.py` đọc số liệu từ
`data/tu_dien_co_nguon/tu_vi_theo_cuc_va_ngay_toan_thu.json` (bản chép từng ô) và tự kiểm trước khi vẽ. **Cả 150 ô của năm hình định Cục khớp phép an Tử Vi của máy**
(`engine/tu_vi/an_sao.py: tu_vi_position`), **12 cặp Tử Vi – Thiên Phủ cũng khớp** (`thien_phu_position`). Không thấy ô nào của năm hình in sai; câu vè của Thổ ngũ cục
khuyết một chữ («戊□五岁居其中»).

## 2. Danh sách độ sáng ở quyển 3 — nguồn thứ hai trong cùng bộ sách

Quyển 3, tiết «论诸星同位垣各司所宜分别富贵贫贱夭寿» (trang tệp 179–194), mở đầu mỗi sao bằng một dòng kiểu «庙 寅、午、丑、未 · 旺 申、亥、卯、巳 · 平 子 [无陷]».
Document AI đọc được các chữ khoanh tròn; em cắt 19 dòng từ ảnh, đọc bằng mắt rồi chép vào
`data/tu_dien_co_nguon/do_sang_toan_thu_zh_quyen3.json` (cùng khuôn `tu_vi_do_sang_v2` với tệp hình quyển 2 của mảng Tử Vi).

- Danh sách nêu **130 trên 168 ô** của 14 chính tinh (sách không nêu đủ 12 cung cho mọi sao; chỉ Thiên Phủ và Cự Môn đủ 12), thêm Văn Xương, Văn Khúc, Đà La, Hỏa Tinh, Linh Tinh.
- **Phủ hết 7 ô mà hình quyển 2 in hỏng** (ghi hai lần hoặc không ghi):

| Sao | Cung | Hình quyển 2 | Danh sách quyển 3 | «Tân Biên» |
|---|---|---|---|---|
| Phá Quân | Mùi | ghi hai lần | vượng | vượng |
| Thất Sát | Tý | không ghi | vượng | miếu |
| Thất Sát | Mùi | không ghi | miếu | đắc |
| Thiên Cơ | Mùi | không ghi | hãm | đắc |
| Thái Dương | Tỵ | không ghi | vượng | miếu |
| Cự Môn | Tỵ | không ghi | bình | hãm |
| Phá Quân | Thân | không ghi | hãm | hãm |

- Ở **123 ô cả hình lẫn danh sách cùng nêu: 105 ô cùng mức, 18 ô khác mức** (9 ô lệch một bậc, 9 ô lệch từ hai bậc). Hai chỗ trong cùng một bộ sách mà không nói giống nhau hoàn toàn.
- So với «Tử Vi Đẩu Số Tân Biên»: 61 trên 130 ô cùng mức.
- Bản in có hai chữ lầm can với chi trong danh sách: Thiên Tướng «地 己、未、亥» (己 phải là 巳), Liêm Trinh «庙 寅、甲» (甲 phải là 申); dòng Hỏa Tinh để trống sau chữ 陷.

18 ô hình và danh sách nói khác nhau (xếp theo độ lệch):

| Sao | Cung | Danh sách quyển 3 | Hình quyển 2 | Lệch |
|---|---|---|---|---:|
| Cự Môn | Sửu | vượng | bất đắc | 4 bậc |
| Liêm Trinh | Dần | miếu | bình | 4 bậc |
| Phá Quân | Dần | hãm | đắc | 4 bậc |
| Thiên Cơ | Thìn | miếu | lợi | 3 bậc |
| Thiên Cơ | Tuất | miếu | lợi | 3 bậc |
| Thiên Lương | Mão | đắc | miếu | 2 bậc |
| Thiên Lương | Tuất | đắc | miếu | 2 bậc |
| Thiên Lương | Tỵ | hãm | bình | 2 bậc |
| Thiên Đồng | Dậu | hãm | bình | 2 bậc |
| Thiên Cơ | Dậu | vượng | miếu | 1 bậc |
| Thiên Phủ | Thìn | vượng | miếu | 1 bậc |
| Thiên Phủ | Tuất | vượng | miếu | 1 bậc |
| Thiên Đồng | Sửu | hãm | bất đắc | 1 bậc |
| Thiên Đồng | Mùi | hãm | bất đắc | 1 bậc |
| Thái Dương | Ngọ | miếu | vượng | 1 bậc |
| Thái Dương | Sửu | hãm | bất đắc | 1 bậc |
| Thái Dương | Tuất | hãm | bất đắc | 1 bậc |
| Thái Âm | Ngọ | hãm | bất đắc | 1 bậc |

Em **không** sửa bảng nào và không chọn bên nào đúng: đây là dữ liệu để anh và bạn làm mảng Tử Vi cân nhắc khi chọn bảng độ sáng theo phái (ADR-0010).
Test `tests/test_tu_dien_tu_vi.py` ghim ba con số 130, 7, 105/123.

## 3. 114 lá số mẫu ở quyển 4 — bộ thử lấy từ chính sách gốc

Quyển 4 in 114 lá số của người xưa (Khổng Tử, Hạng Vũ, Hàn Tín, Dương Quý Phi, Lý Bạch…), mỗi lá có ô giữa ghi âm dương – giới, năm tháng ngày giờ sinh và Cục.
Em chép ô giữa của cả 114 lá vào `data/tu_dien_co_nguon/la_so_mau_toan_thu_quyen4.json`: Document AI đọc trước (ra 103 trên 114 dòng sinh; ở các dòng máy đọc được,
không dòng nào khác bản mắt ngoài chuyện lẫn 己 / 巳 / 已), rồi **đọc bằng mắt từng lá** trên ảnh 150 dpi, bù 10 dòng máy bỏ sót cùng các chỗ máy thiếu Cục, thiếu giới.

- **113 lá đủ dữ kiện**, 1 lá bản in khuyết (trang tệp 230, lá bên phải: mất chữ ở dòng sinh, ô tên để trống).
- Hai phép kiểm chéo cho bản chép: chữ 陽 / 陰 ở ô giữa khớp can năm ở **113/113** lá; can và chi năm cùng tính âm dương ở 113/113 lá.
- Cho máy tính cung Mệnh rồi định Cục từ dòng sinh (`cung_menh_index`, `cuc_so`): **Cục máy tính trùng Cục sách in ở 100 trên 113 lá.**

13 lá còn lại, em mở từng lá ở 260 dpi, xem nhãn 命垣 nằm cung nào, 紫微 vẽ ở cung nào và các sao an theo tháng, theo giờ chỉ gì:

| Loại | Số lá | Nghĩa là |
|---|---:|---|
| Nhãn Cục in lầm chữ | 4 | sách in «木二局», «水三局» (không có Cục nào tên thế); một nửa nhãn trùng với Cục máy tính |
| Nhãn Cục in sai | 2 | lá vẽ trong sách đặt Mệnh và Tử Vi đúng như máy tính; chỉ nhãn ở ô giữa sai (lá Khổng Tử, lá Trần Bình) |
| Dòng sinh in sai | 4 | lá vẽ theo đúng Cục in; các sao an theo tháng, giờ hoặc can năm chỉ ra chữ in sai trong dòng sinh. Sửa một chữ theo sao trong lá thì máy ra đúng Cục in |
| Chưa phân xử | 3 | lá và dòng sinh không khớp nhau mà ảnh chưa đủ rõ để chỉ ra chữ sai, hoặc lá tự mâu thuẫn |

| Trang tệp | Lá | Dòng sinh in | Cục in | Máy tính | Phân xử | Căn cứ nhìn trên lá |
|---|---|---|---|---|---|---|
| 201 phải | 孔仲尼命 | 庚戌年十一月初一子時生 | 土五局 | 火六局 | nhãn Cục in sai, lá vẽ đúng như máy | Lá vẽ: ô 命宫 ở 子, 紫微 (cùng 貪狼) ở 酉, 天府 ở 未 — đúng như 火六局 ngày mồng một. Nhãn «土五局» ở ô giữa in sai. |
| 201 trái | 子路之命 | 癸丑年九月初九日寅時生 | 木二局 | 木三局 | nhãn Cục in lầm chữ | Sách in «木二局», không có Cục nào tên thế. Tính từ dòng sinh ra 木三局: chữ 木 đúng, chữ số in nhầm. |
| 208 phải | 陳平之命 | 庚戌年三月十八日辰時生 | 木三局 | 火六局 | nhãn Cục in sai, lá vẽ đúng như máy | Lá vẽ: 命垣 ở 子, 紫微 (cùng 天相) ở 辰 — đúng như 火六局 ngày 18. Nhãn «木三局» in sai. |
| 219 trái | 周勃之命 | 丁巳年正月十二日寅時生 | 水三局 | 木三局 | nhãn Cục in lầm chữ | Sách in «水三局», không có Cục nào tên thế. Tính ra 木三局: chữ 三 đúng, chữ hành in nhầm. |
| 223 phải | 王欽若命 | 辛酉年七月初五日寅時生 | 水二局 | 金四局 | dòng sinh in sai, lá vẽ theo Cục in | Lá vẽ: 命垣 ở 辰, 紫微 ở 卯, 文昌 ở 午 và 文曲 ở 申 (hai sao an theo giờ) đều chỉ giờ 辰. Dòng sinh in «寅時». |
| 229 trái | 李太白命 | 丙辰年十一月初十日午時生 | 水二局 | 金四局 | dòng sinh in sai, lá vẽ theo Cục in | Lá vẽ: 命垣 ở 巳, 左輔 và 右弼 cùng ở 丑 (hai sao an theo tháng) chỉ tháng mười; 文昌 ở 辰 đúng giờ 午. Dòng sinh in «十一月». |
| 238 phải | 呂蒙正命 | 壬申年五月二十四日寅時生 | 水二局 | 火六局 | chưa phân xử | Lá vẽ: 命垣 ở 酉, 紫微 ở 丑 theo 水二局 ngày 24; dòng sinh (tháng năm, giờ 寅) cho Mệnh ở 辰. Ảnh 260 dpi chưa đủ để đọc chắc các sao nhỏ nên chưa chỉ ra được chữ nào in sai. |
| 240 phải | 范丹貧命 | 甲午年二月初十日卯時生 | 土五局 | 水二局 | dòng sinh in sai, lá vẽ theo Cục in | Lá vẽ: 命垣 ở 子 (đúng như tính), 紫微 ở 卯 theo 土五局; 祿存 ở 巳 và 擎羊 ở 午 chỉ can năm 丙 (hoặc 戊), mà Mệnh ở 子 chỉ năm 丙 mới ra 土五局. Dòng sinh in «甲午年». |
| 240 trái | 車明貧命 | 戊午年二月二十四日酉時生 | 金四局 | 火六局 | chưa phân xử | Lá vẽ: 命垣 ở 子, 紫微 ở 未 theo 金四局. Các sao an theo tháng và giờ (左輔 ở 巳, 右弼 ở 酉, 文昌 文曲 ở 丑) lại đúng tháng hai giờ 酉 như dòng sinh, mà tháng hai giờ 酉 thì Mệnh ở 午, Thân ở 子: lá đặt 命垣 vào đúng cung Thân. Lá và phép an Mệnh không khớp nhau ngay trong sách. |
| 248 phải | 常國公命 | 辛卯年正月初六日亥時生 | 火六局 | 木三局 | chưa phân xử | Lá vẽ: 命垣 ở 申 (ra 火六局 như nhãn), 左輔 右弼 文昌 文曲 chỉ tháng hai giờ 未, nhưng 天府 ở 丑 và 廉貞 ở 未 lại ứng với 紫微 ở 卯, tức 木三局 ngày mồng sáu như máy tính từ dòng sinh. Lá tự mâu thuẫn. |
| 248 trái | 暨太監命 | 丙子年正月初六日亥時生 | 水三局 | 木三局 | nhãn Cục in lầm chữ | Sách in «水三局». Tính ra 木三局: chữ 三 đúng, chữ hành in nhầm. |
| 251 trái | 納粟之命 | 甲申年八月十八日巳時生 | 水三局 | 木三局 | nhãn Cục in lầm chữ | Sách in «水三局». Tính ra 木三局: chữ 三 đúng, chữ hành in nhầm. |
| 257 phải | 齊味道命 | 丁未年二月二十四日寅時生 | 金四局 | 木三局 | dòng sinh in sai, lá vẽ theo Cục in | Lá vẽ: 命垣 ở 寅, 紫微 ở 未 theo 金四局; 文曲 ở 午 và 文昌 ở 申 đúng giờ 寅, 左輔 ở 午 chỉ tháng ba. Dòng sinh in «二月». |

### Soát lá vẽ: nhãn cung Mệnh và hai chữ 紫微 nằm ở ô nào

Cục không phụ thuộc ngày sinh, nên phép thử Cục ở trên không nói gì về ngày. Phép thử thứ hai dùng chính lá vẽ: từ dòng sinh, máy chỉ ra ô cung Mệnh và ô sao
Tử Vi; cắt đúng hai ô ấy của từng lá (226 ô) rồi xem bằng mắt ô có nhãn 命垣 / 命宫 và có hai chữ 紫微 hay không. Ô nào không thấy thì mở cả trang; 17 ô ngờ phóng 300 dpi.
Kết quả ghi ở khoá `la_ve` của từng lá.

| | Số lá | Ghi chú |
|---|---|---|
| Nhãn cung Mệnh nằm đúng ô máy chỉ, theo dòng in | **107 / 113** | |
| … thêm sau khi đọc dòng sinh theo «sua_de_xuat» | 3 | trang tệp 223 phải, 229 trái, 257 phải: sửa giờ hoặc tháng thì nhãn về đúng ô |
| Chưa phân xử | 3 | 238 phải, 240 trái, 248 phải (ba lá còn treo ở bảng trên) |
| Hai chữ 紫微 nằm đúng ô máy chỉ, theo dòng in | **97 / 113** | |
| … thêm sau khi đọc theo «sua_de_xuat» | 3 | 223 phải, 240 phải, 257 phải |
| Ô ấy **không in** hai chữ 紫微 | 4 | 209 trái, 227 trái, 247 phải, 249 phải: 天府 và các chính tinh khác vẫn nằm đúng chỗ khi Tử Vi ở ô máy chỉ; bản khắc bỏ sót hai chữ |
| **Lá vẽ 紫微 ở ô khác: ngày in không khớp lá** | **6** | bảng dưới |
| Chưa phân xử | 3 | như trên |

Sáu lá mà ngày in và lá vẽ không khớp nhau (đã phóng 300 dpi cả dòng sinh lẫn ô có 紫微; Cục in trùng Cục máy ở cả sáu lá):

| Trang tệp | Lá | Dòng sinh in | Cục | Ngày in đặt 紫微 ở | Lá vẽ 紫微 ở | Ngày hợp với lá vẽ |
|---|---|---|---|---|---|---|
| 202 phải | 顏亞聖命 | 辛酉年四月二十卯時生 | 木三局 | 未 | 亥 (cùng 七殺; 天府 ở 巳) | 22, 30 |
| 203 phải | 端木賜命 | 乙卯年三月十二日丑時 | 土五局 | 丑 | 申 (cùng 天府) | 11, 23 |
| 210 phải | 張子房命 | 甲午年五月初五日辰時生 | 火六局 | 丑 | 寅 (cùng 天府, ngay ô Mệnh) | 6, 11, 21 |
| 237 phải | 殷倫之命 | 丙申年九月十三日丑時生 | 火六局 | 亥 | 卯 (cùng 貪狼; 武曲 ở 亥) | 12, 17, 27 |
| 239 phải | 杭寬之命 | 乙酉年六月初六日戌時生 | 水二局 | 辰 | 寅 (cùng 天府; 貪狼 ở 辰) | 2, 3, 26, 27 |
| 249 trái | 胡總制命 | 壬申年九月二十六日寅時生 | 土五局 | 亥 | 辰 (cùng 天相; 廉貞 ở 申) | 3, 15, 19, 27 |

Ở cả sáu lá, các chính tinh khác đọc được trong lá đều đi theo vị trí 紫微 **vẽ trong lá**, tức lá vẽ nhất quán với chính nó; chỗ không khớp là con số ngày ở dòng sinh
(ví dụ 十二 với 十一, 二十六 với 二十七, 二十 với 二十二 chỉ khác một nét hoặc rơi một chữ). Sách không cho biết bên nào đúng; ở đây **không sửa**, chỉ ghi ngày nào hợp với lá vẽ.

**Đọc kết quả thế nào.** Trong 113 lá, không có lá nào cho thấy máy an Mệnh, định Cục hay an Tử Vi sai so với phép của sách (phép ấy đã kiểm 150/150 ô ở năm hình Cục).
Về Cục: 100 lá khớp thẳng, 10 lá lệch do bản in (6 nhãn, 4 dòng sinh), 3 lá chưa phân xử. Về vị trí Tử Vi: 97 lá khớp thẳng, 3 lá khớp sau khi sửa dòng sinh, 4 lá bản khắc
sót hai chữ, 6 lá ngày in không khớp lá vẽ, 3 lá chưa phân xử. Gộp lại, **bản in của sách có chỗ lỗi ở 23 trên 113 lá** (13 lá về Cục hoặc dòng sinh, 6 lá về ngày, 4 lá sót chữ;
tính cả 3 lá chưa phân xử) — ai dùng các lá mẫu này làm ví dụ thì phải đối chiếu lá vẽ với dòng sinh trước.

Giới hạn, nói thẳng:

- Ô giữa chép trọn bằng mắt; trong 12 ô chung quanh, mắt mới soát **nhãn cung Mệnh và hai chữ 紫微**, các sao khác do máy đọc (mục 3b); phần «căn cứ» chỉ dựa vào nhãn Mệnh, sao Tử Vi và vài sao lớn dễ đọc.
- Phần soát lá vẽ là **soát xác nhận** (xem ô máy chỉ có chữ hay không), không phải chép mù cả lá: lá nào in 紫微 ở hai ô thì cách này không bắt được.
- Tên người đọc ở 150 dpi, chữ hiếm có thể còn sai. Lá tháng nhuận (trang tệp 251, «閏十二月») tính như tháng mười hai.
- Dòng «…歲…故» (năm mất) ở ô giữa chưa chép.
- Các lá này là lá của người xưa do sách đời sau dựng lại; dùng để **thử phép an sao**, không dùng làm bằng chứng về đời người thật.

Test: `tests/test_la_so_mau_toan_thu.py` (đủ 114 lá; 100/113; bốn nhãn lầm trùng một nửa; hai lá nhãn sai thì Tử Vi vẽ đúng chỗ máy an; bốn dòng sinh sửa theo sao thì ra Cục in;
nhãn Mệnh 107 + 3; hai chữ 紫微 97 + 3, bốn lá sót chữ thì 天府 đúng chỗ, sáu lá lệch ngày thì «ngày hợp» đúng là những ngày đặt 紫微 vào ô lá vẽ)
và `tests/test_ve_hinh_tu_vi_toan_thu.py` (150 ô, 12 cặp, hình trong kho trùng bản mã vẽ ra). Cả hai đã vào cổng kiểm tra.

## 3b. Sao trong 12 ô: máy đọc, rồi so với phép an của máy (23/12/2026)

Chữ trong ô nhỏ và xếp dọc: cho Google đọc thẳng trang thì chỉ ra 45% tên sao. `scripts/doc_o_la_so.py` tách từng cột chữ, xếp thành hàng ngang phóng to
(mỗi ô một hàng, mỗi lá một tờ) rồi mới cho đọc: được **2.609 chỗ sao**, tốn 0,2 USD. Dữ liệu: `data/tu_dien_co_nguon/la_so_mau_12_o_toan_thu_quyen4.json`.
Sao vắng mặt trong dữ liệu là máy **chưa đọc ra**, không phải sách không in.

**14 chính tinh và 9 phụ tinh** (Tả Hữu, Xương Khúc, Khôi Việt, Lộc Tồn, Kình Đà), trên 110 lá có dòng sinh dùng được: máy an trùng sách ở **1.773 trên 1.790 chỗ (99%)**.
17 chỗ lệch nằm rải ở 13 lá, mười lăm ô đã mở ảnh xem: sách in thật như thế (ví dụ lá 林御史 đặt 祿存 天鉞 天機 chung một ô), không sao nào lệch theo một luật.
Đây là phép thử độc lập đầu tiên cho chín phụ tinh.

### Hỏa Tinh, Linh Tinh: sách này không đếm giờ sinh

Đọc được 147 chỗ Hỏa, Linh. **Cả 147 chỗ đều đặt ngay ở cung mà bài quyết nêu theo chi năm**; máy của ta đếm thêm từ cung ấy tới giờ sinh nên chỉ trùng 15 chỗ.
Bài quyết ở trang in 69 cũng chỉ có bốn câu theo chi năm (寅午戌人丑卯方，申子辰人寅戌揚，巳酉丑人卯戌位，亥卯未人酉戌房), không một chữ nào nói tới giờ;
người dịch bản Việt của «Toàn Thư» đã ghi chú đúng điều này (`tuvidausotoanthu-ban-full-dich`, trang tệp 143).

| Lối an | Sách |
|---|---|
| Theo chi năm, dừng ở đó | «Toàn Thư»: bài quyết và 114 lá mẫu; Nguyễn Mạnh Long (dẫn trong «Tử Vi, Trừ Mê Tín», trang tệp 43) |
| Từ cung ấy đếm **thuận** tới giờ sinh, cả hai sao (**máy đang dùng**) | «Tam Hợp Phái» quyển 1 (trang tệp 69–70); «Đẩu Số Tinh Thành» tập 1 (30) cho Hỏa Tinh |
| Dương nam âm nữ: Hỏa thuận, Linh nghịch; âm nam dương nữ thì đảo lại | «Tân Biên» (12–13), «Tử Vi Chân Thuyên» (180), «Giảng Minh» (24), «Kim Chỉ Nam» (19), «Thực Hành» (25) và phần lớn sách Việt |

Cả ba lối dùng chung bốn câu quyết, khác nhau ở phần thêm vào sau. Ở đây **không đổi máy**: đây là chuyện chọn lối theo phái, như đã làm với Tứ Hóa.
CEO chốt 23/12/2026: giữ Trung Châu. Lời dẫn trong `data/tu_vi/so_luat_goc.json` đã sửa, và dưới lá số có dòng ghi chú chỗ đặt của sách khác (ADR-0025, bổ sung).

### Đẩu Quân: lá mẫu tính theo năm đang xem

Lá mẫu vẽ cho năm mất của chủ lá (có ghi 太歲, 大限, 小限). Tám lá đọc được cả 斗君 lẫn 太歲: cả tám đếm từ ô 太歲 của năm ấy, đúng câu «於流年太歲宮起正月»
và đúng công thức máy đang dùng cho vận tháng (ADR-0016). Sách không dùng Đẩu Quân của năm sinh.

### Ba lá còn treo

- **238 phải, 呂蒙正**: lá vẽ là của người sinh **庚申年十月二十四日寅時**, không phải 壬申年五月. Căn cứ: 博士 ở 申 (đi theo 祿存, chỉ can 庚), 陀羅 天鉞 ở 未, 天魁 ở 丑,
  左輔 右弼 cùng ở 丑 và 天刑 ở 午 (tháng mười), 文曲 ở 午 và 地劫 ở 丑 (giờ 寅), Mệnh ở 酉 ra 水二局, 紫微 ở 丑 là ngày 24. Sao ở ba ô 申 酉 戌 bị khắc lệch một ô.
  Nhưng dòng mất «甲寅年四十三歲» lại đúng với 壬申: dòng sinh và lá vẽ là của hai năm khác nhau, sách không cho biết bên nào đúng.
- **248 phải, 常國公**: lá vẽ tự nhất quán (17 trên 17 sao) nếu sinh **tháng hai, giờ 未, ngày 12, 17 hoặc 27**, 火六局 như nhãn. Trước đây ghi «lá tự mâu thuẫn» là vì giữ ngày mồng sáu.
- **240 trái, 車明**: giữ kết luận cũ (sách đặt 命垣 vào cung Thân). Máy dò từng báo «đổi can 戊 thành 丙 thì khớp 20 trên 20», nhưng 貪狼 hóa Lộc, 天機 hóa Kỵ in trong lá
  và dòng «庚申年六十三歲» đều chỉ can 戊: **khớp nhiều sao chưa đủ, phải xem cả chỗ máy không so**.

## 4. Việc còn lại

- Vẽ lại hai hình trang in 85–86 (Thương Sứ; Lộc Quyền Khoa Kỵ): cần đọc kỹ lời trong từng ô trước khi vẽ.
- 12 ô sao: còn chừng ba phần mười tên sao máy chưa đọc ra, chủ yếu ở các lá in nhòe; muốn đủ thì đọc bằng mắt trên tờ đã xếp ngang.
- Hỏa, Linh theo phái: chờ quyết ở mảng Tử Vi.
- Sáu lá lệch ngày: tìm bản in khác của «Toàn Thư» để xem dòng sinh có khác không.

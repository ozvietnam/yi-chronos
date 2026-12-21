# Nguyên lý gốc — vòng 3: luật gốc trong Kinh Dịch

> **Việc:** CEO giao 21/12/2026 — *"Tìm luật gốc trong kinh dịch xem."* Nối tiếp
> [vòng 1](NGUYEN-LY-GOC-vong-1.md) (sáu gốc + một tiên đề) và [vòng 2](NGUYEN-LY-GOC-vong-2.md) (quy tắc sinh ra
> từng bảng can chi).
>
> **Cách làm (giống vòng 2):** với mỗi thứ sách bắt người học phải thuộc, thử nêu một quy tắc ngắn, cho máy tự dựng
> lại, rồi so với bảng và lời kinh mà hệ thống đang giữ. Ba mức bằng chứng: **(A)** chứng minh được — máy dựng lại
> đúng 100%; **(B)** đo được — có số liệu khớp; **(C)** chưa khớp hoặc chưa rút được.
>
> **CEO chỉnh hướng ngay sau vòng này (21/12):** nguyên lý gốc phải đi từ cách gieo quẻ, cấu trúc quẻ, tới vì sao
> người xưa đoán biết — không phải soi từng chữ đo đúng sai. Câu trả lời theo hướng ấy ở
> [vòng 4](NGUYEN-LY-GOC-vong-4-vi-sao-doan-biet.md). Bản này giữ lại làm phụ lục: luật 1–5 là cấu trúc quẻ; luật 6
> (đếm chữ) chỉ là số đo bên lề.
>
> **Đây không phải đọc thâm nhuần.** Vòng này chỉ soi *cấu trúc* 64 quẻ và *đếm* 384 lời hào. Việc đọc sâu từng quẻ
> vẫn ở nhật ký [Kinh Dịch Ngô Tất Tố tr.51–200](kinh-dich-ngo-tat-to-tham-nhuan-p51-200.md).

## Kết luận ngắn

Kinh Dịch có hai lớp, và hai lớp ấy có luật khác hẳn nhau.

1. **Lớp hình** (64 quẻ, thứ tự các quẻ, quẻ hỗ, tám cung, hai vòng bát quái, bảng số): gần như dựng lại được hết
   từ **một ý** — *sáu vạch, mỗi vạch có hai trạng thái* — cộng **ba phép**: lật ngược, đổi hết âm dương, lấy phần
   giữa. Mức A.
2. **Lớp lời** (384 lời hào): không quy tắc nào sinh ra được từng câu. Nhưng khi đếm thì lộ ra một luật rất rõ:
   **lành dữ đi theo chỗ đứng của hào trong quẻ đơn** — hào đáy thì "không lỗi", hào giữa thì "cát", hào đỉnh thì
   "hung". Mức B.
3. Trong ba điều sách hay dùng để giải thích vì sao một hào tốt — *ở giữa*, *đúng ngôi*, *có ứng* — phép đếm chỉ
   thấy **"ở giữa"** có tác dụng. Đúng như Trình Di viết trong chính bản Ngô Tất Tố: *"giữa trọng hơn chính"*.
4. **Chưa rút được:** thứ tự của 32 đôi quẻ; vì sao vòng Hậu thiên đặt Cấn ở Đông Bắc; lời của từng hào.

![Lời hào theo ba nấc](nguyen-ly-goc-vong-3-ba-nac-loi-hao.svg)

## Luật 1 — 64 quẻ là phép đếm sáu vạch, mỗi vạch hai trạng thái (A)

Ghi vạch dương là 1, vạch âm là 0. Sáu vạch cho đúng 2 × 2 × 2 × 2 × 2 × 2 = 64 hình. Máy kiểm trên bảng 64 quẻ
đang dùng:

- Đủ 64 hình, không hình nào trùng, không thiếu hình nào.
- Số quẻ có 0, 1, 2, 3, 4, 5, 6 hào dương lần lượt là **1, 6, 15, 20, 15, 6, 1** — đúng hàng thứ sáu của tam giác
  Pascal (bảng số đếm "chọn mấy trong sáu"). Tức là quẻ "cân bằng" ba dương ba âm đông nhất (20 quẻ), quẻ thuần
  một màu hiếm nhất (Càn và Khôn).
- Số thứ tự Tiên thiên của tám quẻ đơn (Càn 1, Đoài 2, Ly 3, Chấn 4, Tốn 5, Khảm 6, Cấn 7, Khôn 8) chính là **đếm
  lùi nhị phân từ 7 về 0**, lấy vạch dưới làm hàng lớn nhất: 8/8 khớp.
- Tổng số hào: 192 dương, 192 âm.

Bảng số thẻ cũng ra từ đây bằng phép nhân: hào dương tính 36 thẻ, hào âm 24 thẻ → Càn 6 × 36 = **216**, Khôn
6 × 24 = **144**, cộng lại **360**; cả 384 hào: 192 × 36 + 192 × 24 = **11.520**. Kho có ghi hai con số đầu:
*"Thế lực của Càn là hai trăm mười sáu; thế lực của Khôn là một trăm bốn mươi tư"* (Hoàng Cực Kinh Thế, tr.329, ý
#13899 — có lẽ bản dịch máy đã dịch chữ "sách", tức thẻ, thành "thế lực").

## Luật 2 — Thứ tự Văn Vương: "không lật thì đổi" (A cho phép ghép đôi, C cho thứ tự các đôi)

64 quẻ trong sách đi thành 32 đôi liền nhau (1–2, 3–4, … 63–64). Máy kiểm cả 32 đôi:

- **28 đôi:** quẻ sau là quẻ trước **lật ngược** lại (ví dụ Truân lật thành Mông).
- **4 đôi:** lật lên vẫn là chính nó, nên phải **đổi hết âm dương**: Càn – Khôn, Di – Đại Quá, Khảm – Ly, Trung
  Phu – Tiểu Quá.
- Không đôi nào nằm ngoài hai phép ấy: 32/32.
- Có 4 đôi mà lật cũng chính là đổi: **Thái – Bĩ, Tùy – Cổ, Tiệm – Quy Muội, Ký Tế – Vị Tế**.

Kho có lời sách nói đúng con số này: 56 quẻ "phản đối" được, trừ tám quẻ Càn, Khôn, Khảm, Ly, Di, Trung Phu, Đại
Quá, Tiểu Quá (Hoàng Cực Kinh Thế, tr.436, ý #14732, dẫn sách *Diễn Nghĩa* của họ Trương).

Hệ quả: 64 quẻ thật ra chỉ là **36 hình** (28 hình lật được + 8 hình không lật được). Máy đếm thêm: **Thượng kinh
30 quẻ = 18 hình, Hạ kinh 34 quẻ = 18 hình.** Sách chia 30/34 trông lệch, nhưng tính theo hình thì hai nửa nặng
bằng nhau. Kho có câu thơ của Thiệu Ung nhắc "ba mươi sáu cung" (Hoàng Cực Kinh Thế, tr.10, ý #6838) nhưng **chưa
có lời sách nào giải thích** rằng 36 cung là 36 hình này hay việc chia 30/34 là vì thế — phần ấy là máy đếm ra.

![Lật, đổi và lấy hỗ](nguyen-ly-goc-vong-3-lat-doi-ho.svg)

**Chưa rút được (C):** vì sao 32 đôi ấy xếp theo thứ tự như trong sách (Càn – Khôn trước, rồi Truân – Mông…). Em
chưa tìm ra quy tắc nào sinh được thứ tự này; kho cũng chưa có thiên Tự Quái để đối chiếu.

## Luật 3 — Lấy hỗ nhiều lần thì 64 quẻ dồn về 4 quẻ (A)

Quẻ hỗ là quẻ nằm "trong ruột": lấy hào 2-3-4 làm quẻ dưới, hào 3-4-5 làm quẻ trên. Cho máy lấy hỗ lặp lại:

- 64 quẻ → còn **16** quẻ → còn **4** quẻ → dừng ở 4.
- Bốn quẻ ấy là **Càn, Khôn, Ký Tế, Vị Tế**. Càn và Khôn đứng yên (hỗ của nó là chính nó); Ký Tế và Vị Tế xoay
  vòng cho nhau.

Bốn quẻ này chính là **hai quẻ mở đầu và hai quẻ kết thúc** của sách (số 1, 2, 63, 64). Tức là "ruột của ruột" mọi
quẻ đều là: thuần dương, thuần âm, hoặc âm dương xen kẽ từng vạch.

Điều này giải thích một lệ riêng mà máy Mai Hoa đang theo: Càn và Khôn không có quẻ hỗ khác mình, nên phải mượn
quẻ biến để lấy hỗ (máy ghi chú dẫn Quyển 3 tr.82, `engine/yi_wiki/cast.py`). Đó không phải lệ đặt tùy ý — hai quẻ
ấy là hai điểm duy nhất đứng yên của phép hỗ.

**Tám cung của Kinh Phòng** cũng là một phép sinh: từ mỗi quẻ thuần, đổi lần lượt hào 1 → 5, rồi trả lại hào 4
(du hồn), rồi trả lại cả quẻ dưới (quy hồn). Máy kiểm: 8 cung × 8 quẻ, **phủ kín đúng 64 quẻ, không trùng**.

## Luật 4 — Hai vòng bát quái: Tiên thiên xếp theo đối xứng, Hậu thiên xếp theo mùa (A và B)

- **Tiên thiên (A):** hai quẻ đứng đối nhau luôn là âm dương đổi hết của nhau — 4/4 trục; số của chúng cộng lại
  luôn bằng 9. Vòng này là hình học thuần túy.
- **Hậu thiên (B):** chỉ 1/4 trục còn đối xứng âm dương (Khảm – Ly). Đổi lại, đi một vòng từ phương Đông thì hành
  của tám quẻ là: mộc → mộc → hỏa → thổ → kim → kim → thủy → thổ. **6/8 bước** là "cùng hành hoặc hành trước sinh
  hành sau" — tức đúng vòng bốn mùa xuân → hạ → thu → đông. Hai bước lệch đều dính tới **Cấn** (thổ, Đông Bắc).
- **Lạc Thư (A):** xếp các số 1 đến 9 vào ô 3 × 3 sao cho mọi hàng, cột, đường chéo đều bằng 15 thì chỉ có **một
  hình duy nhất** (8 cách xếp đều là hình ấy xoay hoặc lật), ô giữa luôn là 5. Số Hậu thiên trong máy khớp: hai quẻ
  đối nhau cộng lại bằng 10, cả 4 trục.

Kho ghi hai vòng này là hai cách xếp khác nhau: Tiên thiên là bát quái của Phục Hy, còn *"Đế xuất hồ Chấn, chí
thành ngôn hồ Cấn"* là bát quái của Văn Vương (Hoàng Cực Kinh Thế, tr.83, ý #7584; tr.297, ý #11740).

**Chưa rút được (C):** vì sao Cấn nằm ở Đông Bắc, phá vòng tương sinh. Vòng 2 có một gợi ý (Thổ đứng ở chỗ giao
mùa) nhưng chưa đủ để gọi là quy tắc.

## Luật 5 — Bốc cỏ thi: dương dễ động hơn âm gấp ba (A)

Phép bốc cỏ thi dùng 49 thẻ, ba lần "chia đôi – gác một – đếm bốn" cho một hào. Máy tính hết mọi cách chia:

| Kết quả | Cỏ thi | Ba đồng tiền |
|---|---|---|
| Số 6 — âm động | 1/16 | 2/16 |
| Số 7 — dương tĩnh | 5/16 | 6/16 |
| Số 8 — âm tĩnh | 7/16 | 6/16 |
| Số 9 — dương động | 3/16 | 2/16 |

Hai cách đều cho một nửa là hào dương và một phần tư là hào động. Khác nhau ở chỗ: với cỏ thi, **hào dương động
nhiều gấp 3 lần hào âm động**; gieo tiền thì hai bên bằng nhau. Phép cổ đã cài sẵn ý "dương thì động, âm thì tĩnh"
vào ngay cách bốc; phép gieo tiền làm mất ý ấy. (Số cỏ thi là gần đúng, lệch dưới một phần triệu tùy cách giả
định tay người chia.)

Kho có mô tả phép này: *"Số của đại diễn là năm mươi, loại trừ đi cái nhất không dùng… chỉ dùng bốn mươi và chín
sách"* (Hoàng Cực Kinh Thế, tr.353, ý #12575; cũng xem tr.305, ý #11859).

## Luật 6 — Lời hào đi theo ba nấc: đáy "không lỗi", giữa "cát", đỉnh "hung" (B)

Máy trích đủ **384/384** lời hào từ bản Ngô Tất Tố đang có trong máy, rồi đếm số hào có chữ *cát*, *hung*, *vô
cữu* (không lỗi). Mỗi hào được đọc bằng ba cách độc lập — dòng chữ Hán, dòng âm Hán-Việt, dòng dịch nghĩa — và lấy
theo đa số.

| Vị trí hào | 1 | 2 | 3 | 4 | 5 | 6 | Cộng |
|---|---|---|---|---|---|---|---|
| Cát | 20 | 26 | 6 | 20 | 29 | 16 | 117 |
| Hung | 9 | 6 | 13 | 4 | 3 | 17 | 52 |
| Vô cữu | 21 | 9 | 11 | 19 | 8 | 12 | 80 |

Mỗi quẻ kép gồm hai quẻ đơn chồng lên nhau, nên sáu vị trí thật ra là **ba nấc lặp hai lần**: đáy (hào 1 và 4),
giữa (hào 2 và 5), đỉnh (hào 3 và 6). Gộp lại:

| | Đáy (1, 4) | Giữa (2, 5) | Đỉnh (3, 6) | Dồn về | Ngẫu nhiên ra được thế |
|---|---|---|---|---|---|
| Cát | 40 | **55** | 22 | giữa: 47% | khoảng 2 phần vạn |
| Hung | 13 | 9 | **30** | đỉnh: 58% | khoảng 1 phần vạn |
| Vô cữu | **40** | 17 | 23 | đáy: 50% | khoảng 4 phần vạn |

Nếu lời hào không liên quan gì tới vị trí thì mỗi nấc phải được chừng 33%. Cột cuối là xác suất để xếp bừa mà ra
được độ dồn như vậy.

**Ba điều sách hay viện ra, đo riêng từng điều:**

| Điều kiện | Số hào | Có "cát" | Các hào còn lại | Nhận xét |
|---|---|---|---|---|
| Ở giữa (hào 2, 5) | 128 | **43%** | 24% | Rõ. "Hung" cũng giảm: 7% so với 17% |
| Đúng ngôi (dương ở hào lẻ, âm ở hào chẵn) | 192 | 29% | 32% | Không thấy tác dụng |
| Có ứng (cặp 1–4, 2–5, 3–6 trái dấu) | 192 | 34% | 27% | Chênh nhẹ, chưa đủ chắc |
| Là hào dương | 192 | 32% | 29% | Không thấy tác dụng |

Riêng nhóm "ở giữa": hào vừa giữa vừa đúng ngôi có 41% cát, hào giữa mà **không** đúng ngôi có 45% — tức là đã ở
giữa rồi thì đúng ngôi hay không cũng chẳng thêm gì.

**Lời sách khớp với phép đếm:**

- Trình Di, chú lời Tượng hào Chín Hai quẻ Tổn: *"Đại để giữa trọng hơn chính, giữa thì chính rồi, chính thì chưa
  ắt đã giữa."* (Ngô Tất Tố, *Kinh Dịch trọn bộ*, quẻ Tổn, phần Truyện của Trình Di.)
- *"hào 3 lại bất đắc Trung, nếu là hào âm thêm bất Chính nên chứa đựng nhiều cái xấu, đa hung là thế"* (Bát Tự Hà
  Lạc và quỹ đạo đời người, tr.27, ý #1020407).
- Thiên Hệ Từ hạ có câu tổng kết: hào hai nhiều khen, hào bốn nhiều sợ, hào ba nhiều hung, hào năm nhiều công.
  **Câu này chưa có trong kho**; em dẫn theo bài nghiên cứu của Đại học Bắc Kinh (xem cuối bài). Số đếm khớp cả bốn
  vế: hào 2 có 26 cát; hào 4 ít hung (4) nhưng nhiều "không lỗi" (19) — sợ nên không lỗi; hào 3 ít cát
  nhất (6); hào 5 nhiều cát nhất (29) và ít hung nhất (3).

**Độ tin của phép đếm:**

- Chữ *hung*: em so từng vị trí với nguyên văn chữ Hán em nhớ — khớp cả sáu vị trí (9, 6, 13, 4, 3, 17). Đây là so
  bằng trí nhớ, chưa phải máy so, vì kho chưa có bản chữ Hán chuẩn.
- Chữ *cát*: lệch 3 hào so với bản thông hành em nhớ — bản trong máy **rơi chữ "cát"** ở Tiệm hào 2 và Cách hào
  6, và **thừa "nguyên cát"** ở Tổn hào 4. Ba chỗ này không làm đổi hình dạng chung.
- Ba cách đọc không nhất trí ở 10 hào (cát), 3 hào (hung), 26 hào (vô cữu) — phần lớn do dòng dịch nghĩa dùng chữ
  "tốt", "xấu" cho ý khác.
- Việc "vô cữu dồn về đáy" là điều em thấy **sau khi** nhìn số liệu, không có lời sách nói trước → nên coi là gợi
  ý, yếu hơn hai dòng trên.
- Phép thử coi 384 hào như độc lập với nhau; thật ra sáu hào trong một quẻ có dính nhau, nên các xác suất ở trên
  là ước lượng lạc quan.
- Đây là đếm **chữ**, không phải đếm nghĩa: một hào có chữ "cát" vẫn có thể kèm lời răn.

## Điều rút ra

1. **Lớp hình không cần thuộc.** Bảng 64 quẻ, 32 đôi, quẻ hỗ, tám cung, Lạc Thư đều dựng lại được từ "sáu vạch
   hai trạng thái" và ba phép lật – đổi – lấy giữa. Người học chỉ cần hiểu ba phép ấy.
2. **Điều Kinh Dịch quý không phải là "dương" hay "đúng chỗ", mà là "ở giữa".** Hào dương không lành hơn hào âm;
   hào đúng ngôi không lành hơn hào trái ngôi. Chỉ có chỗ giữa là khác hẳn. Còn chỗ dữ thì dồn về **cuối mỗi
   chặng** (hào 3 và hào 6) — đi tới tận cùng thì gặp dữ.
3. **Lời hào nói về chỗ đứng và cách xử, không nói về số phận.** Cùng một hào dương, đứng ở giữa thì "cát", đứng ở
   đỉnh thì "hung". Điều này khớp với cách hệ thống đang đọc quẻ: hỏi *"tâm đang ở vị trí nào trong tổng thể"*
   chứ không đoán tốt xấu.
4. **Bốn quẻ gốc của phép hỗ trùng với bốn quẻ đứng đầu và cuối sách**, và bốn đôi "lật cũng là đổi" có cả Thái –
   Bĩ lẫn Ký Tế – Vị Tế. Nhật ký đọc tháng 5 đã thấy Thái – Bĩ là trục "giao thì thông"; phép đếm cho thấy về hình
   học chúng cũng là những quẻ đặc biệt.

## Chưa rút được — nói thẳng

- Thứ tự của 32 đôi quẻ trong sách (mức C).
- Vì sao Hậu thiên đặt Cấn ở Đông Bắc (mức C).
- Lời của từng hào: luật ba nấc chỉ nói được *xu hướng*, không sinh ra được câu chữ.
- Vì sao hào dương tính 36 thẻ, hào âm 24 thẻ: kho có con số, chưa có lời giải thích.

## Dùng được gì ngay (chờ CEO duyệt)

1. **Lấp chỗ trống lời hào của máy Mai Hoa.** Máy đang lấy lời hào động từ một bảng tra nhanh chỉ có **9/384 hào**
   (và 13/64 lời quẻ) trong `engine/yi_wiki/hexagrams_64.py`. Tệp lời 64 quẻ mà API dùng
   (`data/seeds/hexagram_texts_ngotatto.json`) thì không nằm trong kho git và còn lẫn lời Văn Ngôn vào lời hào (em
   chưa kiểm trên máy chủ). Vòng này đã trích được đủ 384 lời hào khớp với hình quẻ — có thể dùng làm bảng mới,
   sau một lượt soát vì bản điện tử có lỗi chữ.
2. **Thêm một dòng "chỗ đứng của hào" vào phần đọc hào động:** đáy / giữa / đỉnh, kèm câu của Trình Di. Đây là
   thông tin có số đo, không phải lời đoán.
3. **Ghi bảng đính chính cho bản Ngô Tất Tố trong máy:** 2 chỗ ghi nhầm âm dương (Tụy hào 1 ghi "Sơ Cửu", Chấn
   hào 4 ghi "Lục Tứ"), 7 nhãn hào bị gõ hỏng hoặc rơi mất, 2 chỗ rơi chữ "cát". Theo lệ giữ nguyên văn, không sửa đè lên bản
   gốc — chỉ ghi kèm.

## Vòng 4 — đề xuất

- **Hai lớp có ăn khớp nhau không?** Lấy phép Thể – Dụng của Mai Hoa (ngũ hành sinh khắc) chấm cho cả 384 hào,
  rồi so với chữ cát / hung trong lời kinh. Nếu khớp, đó là bằng chứng lớp số và lớp lời cùng một gốc; nếu không,
  cần biết để nói đúng mức.
- **Đếm 64 lời quẻ** (lời Thoán) theo hình quẻ, giống cách đã làm với lời hào.
- **Tìm quy tắc cho thứ tự 32 đôi** — cần nạp thiên Tự Quái vào kho trước.

## Chạy lại

```bash
.venv/bin/python3 scripts/do_goc_kinh_dich.py
```

Phần A–C chỉ cần bảng trong kho. Phần D (lời hào) cần bản phục dựng Ngô Tất Tố
(`data/restored_books/kinh-dich-tron-bo-ngo-tat-to/content.md`, không nằm trong git); thiếu tệp thì script tự bỏ
qua phần D. Script chỉ đọc, không ghi gì.

## Nguồn đối chiếu trên mạng (chưa có trong kho)

- Câu Hệ Từ hạ về hào hai, ba, bốn, năm: bài của Đại học Bắc Kinh,
  <https://fh.pku.edu.cn/docs/2018-11/20181108112408049732.pdf>.
- Lệ "hào hai, hào năm phần nhiều tốt; hào ba phần nhiều hung; hào bốn phần nhiều sợ":
  <https://blog.udn.com/ger0830/182703202>.
- Em **không tìm thấy** bảng đếm cát – hung theo vị trí hào nào đã công bố để so; số liệu ở Luật 6 là máy tự đếm.

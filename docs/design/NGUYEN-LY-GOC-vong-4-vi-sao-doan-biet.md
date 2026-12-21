# Nguyên lý gốc — vòng 4: từ cách gieo quẻ tới vì sao người xưa đoán biết

> **CEO chỉnh hướng 21/12/2026:** *"Anh bảo đi tìm nguyên lý gốc. Em phải xem từ cách gieo quẻ, cấu trúc quẻ, rồi vì
> sao người xưa lại đoán biết được sự vật hiện tượng, chứ đi soi từng chữ đo đúng sai làm gì ?"*
>
> **Vòng 3 lệch ở đâu:** em đem 384 lời hào ra đếm chữ. Lời là lớp đến sau cùng. Chính bản Ngô Tất Tố, phần đầu
> sách, đã viết: *"Lúc đầu chỉ có 'Chiêm' mà không có chữ… chỉ dùng hào mà không dùng lời — đủ biết cổ nhân xem bói,
> không phải đợi lời mà sau mới biết lành dữ."* Phần cấu trúc của [vòng 3](NGUYEN-LY-GOC-vong-3-kinh-dich.md) (luật
> 1–5) vẫn dùng được làm phụ lục; phần đếm chữ (luật 6) chỉ là số đo bên lề, không phải nguyên lý gốc.
>
> **Cách ghi:** câu nào trích sách đều kèm số ý trong kho. Chỗ nào là nhận định của em thì ghi rõ "em nhận định".
> Đây là tổng hợp từ kho, **chưa phải đọc thâm nhuần**.

## Trả lời ngắn

Quẻ không chứa tin tức về tương lai. **Gieo quẻ là ghim một khoảnh khắc lên bản đồ của sự biến đổi.** Người xưa biết
được việc là nhờ bốn thứ đi cùng nhau:

1. **Sự biến đổi có luật** — đi theo nhịp, tới cùng thì quay lại.
2. **Việc lớn nào cũng có mầm nhỏ**, và mầm ấy lộ ra đúng lúc việc bắt đầu động.
3. **Quẻ là một bản đồ buộc người xem nhìn đủ mọi mặt** của một việc: mình với việc, lực giữa hai bên, đầu – giữa –
   cuối.
4. **Người xem gạt được cái "ta" ra** khi nhìn.

Đằng sau bốn thứ ấy có **một tiên đề** không đo được: cái nhỏ mang hình của cái lớn, nên một con số lấy đúng lúc có
thể đứng thay cho cả sự việc.

![Từ lúc có động tới lúc biết hướng đi](nguyen-ly-goc-vong-4-tu-gieo-toi-biet.svg)

## 1. Cách gieo quẻ — gieo là ghim khoảnh khắc, không phải xin câu trả lời

**Chỉ gieo khi có "động".** *"Bất động bất chiêm, bất nhân sự bất chiêm."* (Mai Hoa, tr.64, ý #1076812). *"Không
nghi ngờ thì không bói, gặp việc mới bói."* — *"Một việc chỉ bói một lần."* (Mai Hoa Quyển 3, tr.106, ý #1079752,
#1079753). Chuyện xem hoa mai nói rõ "động" là gì: *"không động thì không chiêm, không có việc thì không chiêm, nay
hai chim sẻ tranh cành rơi xuống đất, là việc đáng chú ý."* (Quyển 3, tr.193, ý #1080231). Tức là mọi quẻ bắt đầu
từ **một điều bất thường được nhìn thấy**, hoặc một mối ngờ có thật trong lòng.

**Cái quyết định quẻ luôn nằm ngoài ý người hỏi.** Ba họ cách gieo trông khác nhau nhưng chung điểm này:

| Cách gieo | Lấy gì làm đầu vào | Ai "chọn" |
|---|---|---|
| Cỏ thi, đồng tiền | Tay chia bó cỏ, đồng tiền rơi | Một việc nhỏ xảy ra ngay lúc ấy |
| Mai Hoa "số trước" (Tiên thiên) | Năm, tháng, ngày, giờ lúc việc xảy ra; hoặc số vật, số tiếng động | Đồng hồ của trời đất |
| Mai Hoa "tượng trước" (Hậu thiên) | Người hay vật hiện ra, và hướng nó tới | Cảnh trước mắt |

Người hỏi không được chọn quẻ theo ý mình. Gieo là cách **rút cái muốn của mình ra khỏi điểm xuất phát**.

**Rồi quy về một tấm lưới nhỏ.** Máy đang tính đúng theo sách (`engine/yi_wiki/cast.py`): quẻ trên = (năm + tháng +
ngày) chia 8 lấy dư; quẻ dưới = (năm + tháng + ngày + giờ) chia 8 lấy dư; hào động = cũng tổng ấy chia 6 lấy dư. Từ
công thức thấy ngay ba điều:

- Gieo theo giờ **không có chút may rủi nào** — đó là đọc đồng hồ. Hai người hỏi cùng một giờ sẽ ra cùng một quẻ.
- Trong một ngày quẻ trên đứng yên; **giờ** mới làm đổi quẻ dưới và hào động. Kim chạy nhanh nhất là kim phân biệt
  việc này với việc khác — giống hệt vai của giờ sinh trong lá số.
- Quẻ dưới và hào động lấy từ cùng một tổng nên khóa nhau theo chẵn lẻ: chỉ 24 trong 48 cặp có thể xảy ra. Tấm lưới
  là bánh răng ăn khớp, không phải xổ số.

**Em nhận định:** gieo quẻ theo giờ chính là **lập lá số cho một sự việc**, cùng một phép với lập lá số Tử Vi cho
một con người — đều lấy lúc "sinh ra" (của một người, hay của một câu hỏi) rồi đọc vị trí các vòng quay. Vì quẻ chỉ
là đồng hồ, sách mới bắt phải xem thêm cảnh quanh mình: *"Quẻ đã thành rồi, tất phải xem khắc ứng mà suy."* (Mai
Hoa, tr.243, ý #1077874).

## 2. Cấu trúc quẻ — bản đồ nhỏ nhất của một việc đang diễn ra

Tấm lưới dựng từ một phép chia đôi lặp lại: *"Dịch có Thái Cực, bèn phân Lưỡng Nghi, Lưỡng Nghi sinh Tứ Tượng, Tứ
Tượng sinh Bát Quái, Bát Quái sinh vạn vật."* (Quyển 3, tr.295, ý #1080850). Chia đôi ba lần thì được tám quẻ đơn;
ba vạch *"mang ý tượng trưng của Tam Tài Trời – Đất – Người"* (Hoàng Cực Kinh Thế, tr.302, ý #11818).

Mỗi phần của quẻ trả lời một câu hỏi về sự việc:

| Phần của quẻ | Trả lời câu hỏi | Lời sách |
|---|---|---|
| Hai quẻ đơn: Thể và Dụng | Ai với ai? | *"Lấy quẻ thể là mình, quẻ dụng là người/việc; xét ngũ hành sinh khắc."* (Mai Hoa, tr.118, ý #1077026) |
| Ngũ hành sinh – khắc giữa hai quẻ | Việc nâng mình hay ép mình? | *"Kỳ ngũ hành kim mộc thủy hỏa thổ, sinh khắc tiên vi chủ."* (Mai Hoa, tr.204, ý #1077686) |
| Hào động | Chỗ nào đang đổi? | Quẻ đơn có hào động là Dụng — phần đang đổi chính là "việc" (máy đang tính theo lệ này) |
| Quẻ chính → quẻ hỗ → quẻ biến | Đầu, giữa, cuối ra sao? | *"Quẻ Chính → đầu sự việc; Quẻ Hỗ → giữa sự việc; Quẻ Biến → kết cục"* (Mai Hoa, tr.131, ý #1075740) |
| Tám quẻ đơn là tám loại vật | Hình ấy ứng vào người nào, vật gì? | Bảng "vạn vật loại tượng" (kho chưa có câu ghim gọn để trích) |

Vòng 3 đã cho thấy tấm lưới này **thuần là phép đếm** (sáu vạch, hai trạng thái). Tức quẻ là **hệ tọa độ**, tự nó
chưa có nội dung. Nội dung đến từ sự việc được ghim lên đó.

**Em nhận định:** quẻ là bộ câu hỏi ngắn nhất mà vẫn đủ để hiểu một việc bất kỳ: hai bên là ai, lực giữa họ thế
nào, đang đổi ở đâu, sẽ đi qua gì và thành gì. Người ngồi nghĩ suông thường chỉ nhìn một mặt; quẻ buộc phải đi hết
các mặt.

## 3. Vì sao đoán biết — bốn trụ và một tiên đề

Xếp theo độ chắc, từ chắc nhất:

**Trụ 1 — Biến đổi có luật: tới cùng thì quay.** *"Cực thì phản, nên gọi là biến."* (Hoàng Cực Kinh Thế, tr.320, ý
#12091). *"Âm cực sinh Dương, Dương cực sinh Âm, thể hiện quy luật vật cực tất phản."* (Quyển 3, tr.32, ý #1079282).
Đã có nhịp thì biết mình đang ở đâu trong nhịp là biết bước kế. Đây là trụ đo được: [vòng 2](NGUYEN-LY-GOC-vong-2.md)
đã đo 12 quẻ tiêu tức đi trước ánh sáng đúng một tháng, ngũ khí khớp khí hậu thật.

**Trụ 2 — Việc lớn có mầm nhỏ; người xem trước hết là người quan sát.** *"…cát hung hối lận hữu kỳ cơ, họa khả tiên
tri"* — lành dữ đều có cái mầm của nó, nên họa biết trước được (Mai Hoa, tr.204, ý #1077686). *"Chiêm là xem xét
điềm báo để biết cát hung."* (Quyển 3, tr.45, ý #1079372). *"Cái gọi là 'Tam Yếu' chỉ ba cơ quan: tai, mắt và
tâm."* (Quyển 3, tr.166, ý #1080078). *"…trước hết phải cách vật để trí tri."* (Quyển 3, tr.319, ý #1081082). Phần
lớn cái "biết" là **nhìn và nghe thật kỹ đúng lúc việc bắt đầu động**. Quẻ là cái khung để xếp những điều thấy được
vào đúng chỗ.

**Trụ 3 — Bản đồ buộc nhìn đủ mặt.** Xem mục 2. Phần này là nhận định của em, sách không nói thành câu.

**Trụ 4 — Gạt cái "ta" ra.** *"Bên ngoài không vật chướng, bên trong không ta chướng, lấy vật xem vật — đây chính
là cái lý của việc quan vật."* (Hoàng Cực Kinh Thế, tr.293, ý #13794). *"Tĩnh lặng bất động, cảm ứng mà thông
suốt."* (Hoàng Cực Kinh Thế, tr.203, ý #9413). *"Người đạt được đạo lý biến thông, nằm ở sự huyền diệu của tâm dịch
vậy!"* (Quyển 3, tr.110, ý #1079767). Các lệ "không nghi không bói", "một việc bói một lần" không phải kiêng kỵ cho
có: gieo lại là để cái muốn của mình chen vào chọn quẻ, đúng điều mà phép gieo sinh ra để chặn.

**Tiên đề — cái nhỏ mang hình cái lớn.** *"Một vật vốn có một thân, một thân lại có một trời đất."* (Vận Pháp Thi,
Quyển 3, tr.78, ý #1079593). *"…lấy một tâm quan sát vạn tâm, một thân quan sát vạn thân, một vật quan sát vạn
vật."* (Hoàng Cực Kinh Thế, tr.105, ý #7931). *"Thế gian vạn vật vô phi số."* — muôn vật không gì ngoài số (Mai Hoa,
tr.204, ý #1077686). Đây là cây cầu cho phép một con số lấy đúng lúc đứng thay cho sự việc. Nó trùng với tiên đề
"trời – người cùng khuôn" của [vòng 1](NGUYEN-LY-GOC-vong-1.md), và **chưa kiểm được bằng phép đo nào**.

## Ranh giới — nói thẳng

- **Phần là kỹ năng thật:** hiểu nhịp biến đổi (trụ 1), quan sát mầm việc (trụ 2), nhìn đủ mặt (trụ 3), giữ tâm
  không thiên lệch (trụ 4). Bốn thứ này không cần tin điều gì huyền bí.
- **Phần là tiên đề:** con số lúc gieo thật sự "soi" đúng sự việc. Sách không chứng minh, chỉ giữ gìn nó bằng kỷ
  luật của tâm.
- **Hệ quả cho cách hệ thống đọc quẻ:** hỏi ngoại ứng ("lúc ấy có gì lạ?") và tư thế không phải phần phụ cho đủ
  thủ tục. Theo mạch trên, đó là **nửa cốt lõi** — quẻ theo giờ chỉ là đồng hồ, cái phân biệt việc của người này với
  người khác là điều họ thấy quanh mình.
- **Chỗ em chưa làm:** chưa đọc sâu thiên Tam Yếu – Thập Ứng và các thiên Quan Vật; bảng tám loại tượng chưa có câu
  ghim gọn trong kho.

## Vòng sau — đề xuất (chờ CEO chọn)

1. Đọc sâu theo lệ 20 trang một lượt: thiên Tam Yếu – Thập Ứng (Mai Hoa) và Quan Vật Nội Thiên (Hoàng Cực) — hai
   chỗ nói thẳng nhất về "vì sao biết".
2. Đi cùng mạch này cho Tử Vi: lá số được lập thế nào, cấu trúc 12 cung, vì sao đọc được người.
3. Vẽ một bộ đồ hình cho cả mạch "gieo → cấu trúc → đọc" để đưa vào sách.

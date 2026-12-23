# Nguyên lý gốc, vòng 6: gốc của Tứ Hóa, chữ của sao phụ, và vì sao sách nhắc năm sinh

> Nối tiếp [vòng 5](NGUYEN-LY-GOC-vong-5-tu-vi.md). Vòng ấy để lại ba câu hỏi: các ý chưa dẫn được thì vướng ở đâu, vì sao can năm sinh lại
> đổi tính đúng bốn sao ấy, và vì sao sách cứ nói "người sinh năm X ở cung Y thì tốt".
>
> **Cách ghi:** câu trích từ «Tử Vi Đẩu Số Toàn Thư» bản dịch chữ Hán quyển 1, kèm trang tệp. Lời của em thì ghi "em nhận định". Phép suy của
> người đời sau thì ghi tên người ấy, không gán cho sách gốc.

## Trả lời ngắn

1. **"Người sinh năm X" phần lớn là nói về Lộc Tồn, Kình Dương và Tứ Hóa.** Can của năm sinh đặt các sao này vào chỗ cố định. Sách nói gọn bằng
   tên năm; máy nay nói lại lý do cho khách. Giải được 81% câu khen và 62% câu chê.
2. **Tứ Hóa có trật tự thật, nhưng chưa ai chứng minh được vì sao.** Nối sao hóa Lộc với sao hóa Quyền của cùng một can thì ra **một chuỗi duy nhất**
   đi qua mười một sao, gần như không nhảy xa. Bảng tráo ngẫu nhiên hiếm khi được vậy (2 phần nghìn). Hóa Khoa thì không có trật tự rõ.
3. **Sao phụ cũng mỗi sao một chữ.** Mười tám sao phụ có chữ riêng trong sách gốc, và chữ ấy dẫn được ý ở các cung.
4. **Ý không dẫn được phần lớn không phải do sao ấy.** 61 trên 147 cặp là sách chỉ nói vậy khi có sao khác đi cùng, hoặc theo sáng tối.

![Chuỗi Lộc – Quyền đi qua mười một sao](nguyen-ly-goc-vong-6-tu-hoa.svg)

## 1. "Người năm X ở cung Y": sách nói gọn, lý do nằm ở phép an sao

Can năm sinh định chỗ của Lộc Tồn (đứng chỗ nào thì chỗ ấy có lộc), Kình Dương (ngay sau Lộc Tồn), Đà La (ngay trước), và bốn sao đổi tính.
Vậy "người năm Giáp ở cung Dần thì tốt" không phải chuyện năm Giáp hên: năm Giáp thì Lộc Tồn đứng ở Dần.

Máy dò lại 695 cặp (năm, sao, cung) mà sách khen hay chê trong hai chương lời đoán:

| | Số cặp | Giải được bằng phép an sao |
|---|---|---|
| Sách khen | 580 | 472 (81%): Lộc Tồn ở đó hay chiếu tới, hoặc sao ấy hóa Lộc, Quyền, Khoa |
| Sách chê | 115 | 71 (62%): Kình Dương, Đà La ở đó hay chiếu tới, hoặc sao ấy hóa Kỵ |

**Em nhận định:** đây là chỗ gốc rõ nhất của vòng này. Danh sách trông như phải học thuộc thật ra được **tính ra**. Phần còn lại chưa giải được, màn
hình không nói gì ở đó.

## 2. Tứ Hóa: vì sao đúng những sao ấy

Sách gốc cho bảng mà không cho lý do. Bốn chữ thì có lời (trang 40):

| Hóa | Lời sách | Đọc theo mùa (Đằng Sơn) |
|---|---|---|
| Lộc | "là thần phúc đức" | xuân, tiến |
| Quyền | "là thần nắm quyền phán định sinh sát" | hạ, tiến |
| Khoa | "là sao ứng với thi cử ở thượng giới, chủ cai quản văn mặc" | thu, điều chỉnh |
| Kỵ | "là thần hay xen vào nhiều chuyện" | đông, lùi |

Tạ Phồn Trị, rồi Đằng Sơn trong «Tử Vi Hoàn Toàn Khoa Học» tập 1 (trang tệp 188–229), dựng lại phép suy ra bảng. Đó là **lời giải của người thời nay**.
Em tính lại từng bước bằng máy (`scripts/ve_hinh_goc_tu_hoa.py`):

**Lộc và Quyền: có trật tự, đo được.** Mỗi can nối một sao hóa Lộc với một sao hóa Quyền. Mười can thành đúng một chuỗi:

> Liêm Trinh → Phá Quân → Cự Môn → Thái Dương → Vũ Khúc → Tham Lang → Thái Âm → Thiên Đồng → Thiên Cơ → Thiên Lương → Tử Vi

Đặt mười bốn sao vào thế Tử Vi ở Hợi thì chín trên mười cặp nằm cùng cung hoặc cung kề; chỉ can Bính nhảy xa. Tráo ngẫu nhiên một trăm nghìn bảng:
24,6% cho một chuỗi liền, nhưng chỉ **0,23%** vừa liền vừa gần như thế. Vậy bảng không phải chép bừa.

**Nhưng chưa phải chứng minh.** Sách nói chỉ có một cách xếp. Em cho máy xếp hết 1.920 chuỗi giữ các cặp cùng cung: bốn chuỗi khác còn giữ luật của
chính sách ấy **tốt hơn** bảng thật (phạm 2–3 lần, bảng thật phạm 4 lần).

**Kỵ: nửa có, nửa chọn.** Can dương (Giáp, Bính, Mậu, Canh, Nhâm) hóa Kỵ đúng năm sao của vòng Tử Vi, theo thứ tự đi thuận từ Thái Dương. Can âm
thì không sao nào thuộc vòng ấy, đi ngược từ Thái Âm, nhưng phải chọn tay ba chỗ mới khớp: bỏ Thiên Lương và Phá Quân, đặt Văn Xương, Văn Khúc vào
cung Mùi, và tự xếp thứ tự ba sao trong cung ấy.

**Khoa: chưa thấy gốc.** Phép suy phải vá nhiều chỗ, và bản đầu của Tạ Phồn Trị còn ra Thiên Đồng ở can Quý. Đây cũng đúng là chỗ các phái cãi nhau: can
Mậu, Canh, Nhâm khác nhau chủ yếu ở Khoa. **Em nhận định:** chỗ không có gốc thì truyền miệng dễ lệch, nên các phái mới chép khác nhau. Vì vậy
trang cho khách tự chọn bảng theo phái, không nói phái nào đúng hơn.

## 3. Sao phụ: mười tám chữ nữa

| Nhóm | Chữ | Lời sách | Trang |
|---|---|---|---|
| Văn Xương · Văn Khúc | khoa giáp · văn chương | "chủ về khoa giáp" · "là tú của văn chương" | 36 |
| Tả Phụ · Hữu Bật | phò tá | "giúp rập sao Tử Vi" | 38 |
| Thiên Khôi · Thiên Việt | quý nhân | "là sao coi khoa giáp trong chòm Đẩu" | 38 |
| Lộc Tồn | lộc | "nắm gốc thọ của người" | 39 |
| Thiên Mã | ngựa trạm | "thì gọi là dịch mã" | 40 |
| Kình Dương · Đà La | hình · kỵ | "Kình khí hóa gọi là «hình»" · "Đà khí hóa gọi là «kỵ»" | 41 |
| Hỏa Tinh · Linh Tinh | sát | "là đại sát tướng" · "là tướng đại sát" | 42, 43 |
| Địa Không · Địa Kiếp | không · kiếp | "nhất định chủ phá tài" | 44 |

Cùng với bốn chữ Hóa ở mục 2 là đủ mười tám.

Thêm hai lối không đi qua chữ của sao:

- **Ngũ hành ở cung Tật Ách.** Vũ Khúc hành Kim, y học cổ truyền xếp phổi vào Kim, nên sách nói đường thở.
- **Nam Đẩu, Bắc Đẩu ở cung Tử Tức.** Sách viết "Bắc Đẩu gia lâm thì được con gái trước" (trang 21); vì thế Phá Quân, Liêm Trinh ở đó thì nghiêng về con gái.

## 4. Những ý chưa dẫn được: nay có tên lý do

| Lý do | Số cặp | Nghĩa |
|---|---|---|
| Sao khác đi cùng | 61 | sách chỉ nói vậy khi có sao khác, hoặc theo sáng tối; gốc không nằm ở riêng sao này |
| Chưa thấy lối | 35 | đã đọc mà chưa dẫn được |
| Đi ngược | 32 | chữ của sao dẫn ra điều ngược lại |
| Sách ghi con số | 19 | nói số anh em, số con mà không nói phép đếm |

Màn hình im ở cả 147 cặp này. Có 25 lối dẫn chỉ đúng khi lá có thế ấy (ví dụ "khi Thái Dương sáng"), nên máy xét lá rồi mới hiện.

**Đo trên 400 lá:** trong các ý nhiều sách cùng nói hiện ra cho khách, 71% nay có lời vì sao, trước là 29%.

## 5. Kiểm lại như vòng 5

| Bậc | Đúng sao | Tráo chữ giữa các sao | Số lần tráo bằng hoặc hơn |
|---|---|---|---|
| Sách nói thẳng | 129 trên 210 (61%) | 39% | 0 trên 5.000 |
| Suy ra | 109 trên 131 (83%) | 40% | 0 trên 5.000 |

Bậc "suy ra" trùng nhiều hơn vì em viết nó **sau khi** đã đọc các ý, nên con số ấy dễ dãi. Hàng trên đáng tin hơn. Cả hai chỉ cho thấy các phái nói
theo cùng một chữ, không cho thấy lá số đúng với đời người.

## Ranh giới, nói thẳng

- **Chắc:** can năm đặt Lộc Tồn, Kình Dương ở đâu; chuỗi Lộc – Quyền; các phép đếm.
- **Có nguồn:** chữ của mười tám sao phụ và bốn Hóa.
- **Dựng lại sau:** mọi lý do của bảng Tứ Hóa. Không dùng để an sao, không đổi bảng nào.
- **Chưa biết:** gốc của Hóa Khoa; lý do của 35 cặp "chưa thấy lối".

## Vòng sau, đề xuất

1. Dẫn theo **cặp sao** thay vì từng sao: 61 cặp "sao khác đi cùng" đang chờ đúng chỗ này.
2. Đọc phần phú và vấn đáp của quyển 1 để tìm thêm lời thẳng cho 35 cặp còn lại.

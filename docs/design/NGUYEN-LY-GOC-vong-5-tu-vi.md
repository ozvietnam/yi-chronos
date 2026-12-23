# Nguyên lý gốc, vòng 5: từ cách lập lá số tới vì sao đọc được người

> **CEO giao 23/12/2026:** *"Tinh thần của anh là học đồng dạng. Ý kiến di biệt thì bổ sung. Sau tìm nguyên lý gốc."*
> Đi đúng mạch CEO đã chỉnh ở [vòng 4](NGUYEN-LY-GOC-vong-4-vi-sao-doan-biet.md): cách lập → cấu trúc → vì sao biết. Số đo chỉ
> dùng để kiểm một mắt xích, không phải nguyên lý.
>
> **Cách ghi:** câu trích lấy từ bản dịch chữ Hán «Tử Vi Đẩu Số Toàn Thư» quyển 1, kèm trang tệp. Nhận định của em thì ghi "em nhận định".

## Trả lời ngắn

Lá số đọc được là nhờ ba lớp chồng lên nhau, và một tiền đề:

1. **Mỗi sao là một chữ.** Phá Quân là "hao", Cự Môn là "ám", Thiên Lương là "ấm". Sách gọi chữ ấy là *khí hóa* của sao.
2. **Mỗi cung là một câu hỏi.** Mình là ai, vợ chồng ra sao, tiền bạc thế nào. Lời đoán là đem chữ đặt vào câu hỏi.
3. **Các sao không rời nhau.** Mười bốn sao chính nằm trên hai vòng cứng, nên biết một chỗ là biết nhiều chỗ.

**Tiền đề:** lúc sinh ứng với đúng khuôn sao ấy. Sách đặt ra chứ không chứng minh, và em chưa có phép đo nào xác nhận.

![Hai vòng sao đặt lên mười hai câu hỏi](nguyen-ly-goc-vong-5-hai-vong-sao.svg)

## 1. Cách lập: ghim lúc sinh lên hai mặt đồng hồ

| Lấy gì | Để định gì |
|---|---|
| Tháng và giờ sinh | Cung Mệnh đứng ở đâu, từ đó ra đủ mười hai cung |
| Ngày sinh và Cục | Tử Vi đứng ở đâu, từ đó ra đủ mười bốn sao chính |
| Can của năm sinh | Tứ Hóa: bốn sao được đổi tính trong năm ấy |

Tháng – giờ xoay **mặt câu hỏi**. Ngày – Cục xoay **mặt trả lời**. Lá số là hai mặt ấy chồng lên nhau. Giống vòng 4: lập lá số là ghim
một khoảnh khắc lên lưới, không có chút may rủi nào.

## 2. Cấu trúc: hai vòng cứng, 144 khuôn

Máy dò trên cả mười hai chỗ đứng của Tử Vi (`engine/tinh_hoa/goc_khi.py`, có test):

- **Vòng Tử Vi** sáu sao, **vòng Thiên Phủ** tám sao. Trong mỗi vòng khoảng cách không bao giờ đổi.
- **Hai vòng soi gương nhau** qua trục Dần – Thân. Biết chỗ Tử Vi là biết chỗ Thiên Phủ.
- Vậy 14 sao chính chỉ có **12 thế**. Nhân 12 chỗ của cung Mệnh là **144 khuôn**.

Hệ quả thấy ngay trên lá: ai có Thiên Tướng ở Mệnh thì luôn có Phá Quân ở Thiên Di, Tham Lang ở Phu Thê, Thiên Phủ ở Tài Bạch. Đọc riêng
từng cung như mười hai chuyện rời là bỏ mất nửa ý.

**Bộ giữ luôn đối mặt bộ phá.** Thiên Phủ (kho) và Thiên Tướng (ấn) đứng trên một tam hợp. Thất Sát (tướng), Phá Quân (hao), Tham Lang (đào
hoa) nằm trọn trên tam hợp đối diện, ở mọi lá số. **Em nhận định:** đây là âm dương của mười bốn sao. Người có cái giữ ở mình thì gặp cái
phá ở bên ngoài, và ngược lại. Không lá nào chỉ toàn giữ hay toàn phá.

## 3. Mỗi sao một chữ

| Sao | Chữ | Lời sách | Trang |
|---|---|---|---|
| Tử Vi | đế tòa | "là sao tôn quý giữa trời, là tòa đế" | 23 |
| Thiên Cơ | thiện | "Sau hóa khí gọi là «thiện»" | 25 |
| Thái Dương | quý | "Sau hóa «quý», làm «lộc»" | 26 |
| Vũ Khúc | tài | "là chủ tinh cung Tài Bạch, coi về tiền của" | 28 |
| Thiên Đồng | phúc | "sau gọi là hóa phúc" | 28 |
| Liêm Trinh | tù | "cho nên nói hóa «tù» làm sát" | 29 |
| Thiên Phủ | kho | "Thiên Phủ là kho lộc" | 29 |
| Thái Âm | phú | "làm chủ Điền Trạch, hóa «phú»" | 30 |
| Tham Lang | đào hoa | "Hóa khí là đào hoa" | 31 |
| Cự Môn | ám | "Hóa khí là «ám»" | 32 |
| Thiên Tướng | ấn | "Hóa khí gọi là «ấn»" | 32 |
| Thiên Lương | ấm | "Hóa khí là «ấm», là phúc thọ" | 33 |
| Thất Sát | tướng | "là thượng tướng trong chòm Đẩu" | 34 |
| Phá Quân | hao | "ở số là hao tinh, cho nên khí hóa gọi là «hao»" | 35 |

- Sách không dùng chữ "hóa khí" cho Tử Vi, Vũ Khúc, Thiên Phủ, Thất Sát. Bốn chữ ấy em lấy từ chức của sao trong cùng đoạn.
- Bản in ghi khí của Thiên Lương là 陰 (âm). Nghĩa cả đoạn là che chở, nên phải là 蔭 (ấm). Bản dịch trang 33 và 34 còn vài chỗ để "âm".

**Sách tự dạy cách đọc này.** Ở Cự Môn và Phá Quân, sách đem một chữ đi hết mười hai cung (trang 32, 35):

| Cung | Cự Môn, "ám" | Phá Quân, "hao" |
|---|---|---|
| Phu Thê | "chủ cách trở, sinh ly tử biệt" | "hôn nhân tiến lui trắc trở" |
| Tài Bạch | "có sự tranh giành quấy rối" | "như nước sôi dội tuyết" |
| Nô Bộc | "nhiều oán nghịch" | "bị phỉ báng oán hờn, bỏ trốn" |
| Điền Trạch | "phá tan tổ nghiệp" | "độ hãm thì cơ nghiệp tổ tiên tan nát" |
| Phụ Mẫu | "bị bỏ rơi" | "phá tướng, hình khắc" |

Và Thái Vi phú chốt nguyên tắc: *"mỗi sao giữ chức của mình, không được so le lẫn lộn. Nếu không xét cái cơ ấy, lại quên sự biến hóa của nó,
thì tạo hóa của số còn xa vời lắm."* (trang 17). "Cơ" là chữ của sao; "biến" là cung, sao gặp, và vận.

**Chữ không phải điểm tốt xấu.** Tử Vi là sao quý nhất, vậy mà nhiều sách cùng nói ở cung Huynh Đệ, Phụ Mẫu thì khó gần. Chữ "đế" giải được: vua
không đứng ngang hàng, cũng không đứng dưới ai. Sách xếp đúng các cung ấy vào "bốn cung hãm" của Tử Vi (trang 24).

## 4. Dẫn lại các ý nhiều sách cùng nói

Lấy các ý về sao chính mà từ hai phái trở lên cùng nói ([ADR-0019](../decisions/0019-tu-vi-dong-dang-giua-cac-sach-va-nguyet-do.md)), rồi tìm lối từ chữ của sao tới ý ấy:

| | Số ý | Ví dụ |
|---|---|---|
| Sách gốc nói thẳng | 37 | Thất Sát ở Tử Tức: ít con ("con cái đơn chiếc", trang 34) |
| Suy ra từ chữ của sao | 21 | Thái Âm ở Phu Thê: người bạn đời mềm mỏng |
| **Chưa dẫn được** | **56** | Thái Dương ở Phu Thê: cưới muộn. Vũ Khúc ở Tử Tức: nghiêng về con gái |
| Cộng | 114 | |

Một nửa chưa dẫn được. Em để nguyên là "sách truyền lại", không bịa lý do. Có chỗ chữ của sao còn đi **ngược** lời sách: Thiên Phủ là kho mà
hai phái nói tiền vào rồi ra. Đó là chỗ nên đọc kỹ nhất ở vòng sau.

**Kiểm một mắt xích.** Nếu chữ của sao là gốc thật của truyền thống thì các phái khác phải nói theo nó. Bỏ lời của chính Toàn Thư rồi đối
chiếu với các phái còn lại: đúng sao thì trùng 60 trên 92 lối dẫn (65%); tráo chữ giữa các sao thì trung bình 47%, và 5.000 lần tráo không
lần nào bằng (`scripts/kiem_goc_khi.py --do`). Vậy chữ của sao **đi xuyên các phái**. Nhưng các phái vốn học nhau, nên số này không nói gì về
chuyện lá số có đúng với đời người hay không.

## 5. Vì sao người xưa đọc được

- **Mười bốn chữ gần như phủ hết các kiểu người.** Đứng đầu, khéo léo, soi sáng, cứng cỏi, êm, bị nén, giữ, gom, ham muốn, nghi ngờ, đúng phép,
  che chở, xông pha, phá để đổi. **Em nhận định:** đây là một bảng loại người quan sát lâu đời, viết dưới hình ngôi sao.
- **Mười hai câu hỏi buộc nhìn đủ mặt.** Giống quẻ ở vòng 4: ngồi nghĩ suông thì chỉ thấy mặt mình đang lo.
- **Khuôn cứng buộc nhìn các mặt trong quan hệ.** Mình giữ thì ai phá? Câu hỏi ấy có ích dù lá số đúng hay sai.

## Ranh giới, nói thẳng

- **Chắc:** khung hai vòng, 144 khuôn, bộ giữ đối bộ phá. Đó là phép đếm, máy kiểm được.
- **Có nguồn:** chữ của mỗi sao và 93 lối dẫn có câu sách.
- **Suy ra:** 48 lối dẫn còn lại. Em viết sau khi đã đọc các ý, nên dễ nghe xuôi tai. Màn hình ghi rõ "suy ra".
- **Tiền đề:** lúc sinh ứng với khuôn sao. Chưa kiểm được. Vì thế lá số dùng để tự soi, không dùng để đoán chắc.

## Vòng sau, đề xuất

1. Đọc kỹ 56 ý chưa dẫn được, bắt đầu từ Phu Thê (nhiều nhất), xem sao đi kèm và đối cung có giải được không.
2. Bốn chữ Hóa (Lộc, Quyền, Khoa, Kỵ): vì sao can năm sinh lại đổi tính đúng những sao ấy.

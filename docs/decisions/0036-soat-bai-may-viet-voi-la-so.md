# ADR-0036: Bài máy viết phải qua mã so từng câu với lá số

- **Ngày:** 2026-12-24
- **Trạng thái:** có hiệu lực (PR #120, đã gộp và lên máy chủ 24/12). Bổ sung sau khi đọc bài trên trang thật: PR #123, đã gộp và lên máy chủ 24/12 (`8687bc79`). (Số 0034 ở PR #117.)
- **Người quyết:** cách làm do Claude chọn, trong kế hoạch dọn sạch Tử Vi CEO chốt 23/12

## Bối cảnh

Việc nợ cuối của đợt 5 là đọc trọn một bài 99 xu do máy viết thật trên trang thật (người giả sinh 17/08/1990, 09:10, nữ, bảng Tứ Hóa khác mặc định).
Bài đọc xuôi tai mà sai:

- Hỏa Tinh ở Quan Lộc bị đặt sang Thiên Di, rồi cả một cách cục dựng trên chỗ sai ấy.
- "Dần và Tỵ hợp thành hỏa" (thật ra hại nhau), "Ngọ mang tính kim".
- Lộ chữ của bảng làm việc: "Trạng thái Q2", "Lộc Tồn sát", "thứ cường", "sức mạnh 39,2".
- Câu sách in kèm không đúng với lá: câu nói về Tứ Mộ in cho người Mệnh ở Dần.
- Ba phần cuối là một khối chữ liền.

Lời nhắc đã dặn "chép đúng bảng". Dặn không đủ.

## Quyết định

1. **Mã so từng câu với lá** (`engine/tu_vi/soat_bai.py`): sao ở cung nào, cung ở chi nào, sao sáng hay tối, sao nào đổi tính năm nào, can chi thuộc hành gì
   và hợp hay xung với nhau, chữ của bảng làm việc, tiếng không có trong tiếng Việt. Còn câu sai thì máy viết lại một lần kèm danh sách lỗi; vẫn sai thì bỏ
   đúng câu ấy; một phần mất quá nửa thì báo lỗi, không trừ xu.
2. **Phần bốn trụ do mã viết trọn.** Mọi điều ở đó đều tính được, mà cả ba bài thử máy đều viết lẫn ("năm và tháng đều có chữ Thân" khi năm là Ngọ).
3. **Bảng đưa cho máy viết chỉ có chữ khách đọc được.** Bỏ điểm mạnh yếu của lá và "cao cường, thứ cường" (không có nguồn sách), bỏ khối
   `trung_chau_paradigm`, bỏ các luật Hóa không dính tới lá.
4. **Câu sách in kèm phải hợp thế của lá**: câu chia theo cung (Tứ Mộ, "ở cung Sửu… ở cung Mùi…") chỉ in khi đúng nhánh.

## Đã đo

| | Bài cũ trên trang thật | Năm bài viết lại (hai người giả) |
|---|---|---|
| Câu trái với lá, theo bộ soát cuối cùng | 15 trên 348, gồm cả câu lộ chữ nội bộ | lượt một 2 trên 243; lượt hai 4 trên 417; lượt cuối 0 trên 458 |
| Câu sách in kèm mỗi bài (120 lá) | 9,0 | 8,56 |

Luật "tiếng không có trong tiếng Việt" chạy trên 90.229 tiếng câu sách đã duyệt: báo nhầm một tiếng, và đó là chữ Pháp.

**Lần đo thứ hai (03:05 ngày 24/12).** Phiên "tối ưu / khách mới" đem bộ soát chạy trên một bài khác viết thật trên trang (nam, 14/03/1990 08:30, 406 câu):
bắt 4 câu thì nhầm 3, và để lọt bốn lỗi. Đã sửa:

- "Đại vận 35–44 an Mệnh tại Dần" là Mệnh của vận, không phải cung Mệnh gốc: nay so với cung của vận hay của năm ấy.
- Kê từ ba sao đổi tính khác loại trở lên thì phải lấy trọn từ một dòng của bảng; câu chỉ nêu một năm thì sao đổi tính phải là của năm đó (máy từng ghi
  Tham Lang hóa Lộc cho năm 2026, thật ra là của đại vận).
- "Địa La" không phải tên sao: đổi thành Đà La trước khi so chỗ đứng.
- Chữ hỏng mà vẫn đúng luật ghép vần ("nhừng", "cặng"): so với `engine/tu_vi/tieng_viet.txt`, các tiếng gặp ở ít nhất năm cuốn trong 34.142 trang thư viện,
  thêm chừng hai trăm tiếng đời thường đọc tay.

Chạy lại: 4 câu bị bắt đều sai thật, không câu đúng nào bị bắt. Trên các bài cũ, luật mới còn thấy thêm hai câu trước đây lọt (sao đổi tính năm 2028 lấy
của năm 2027; "phần lớt chính").

## Đã cân nhắc và bỏ

- **Nhờ máy viết tự soát chính tả:** thử một bài, nó chỉ thấy một chỗ và sửa chỗ ấy thành sai. Thay bằng bảng chữ hỏng cố định.
- **Chỉ dặn thêm trong lời nhắc:** bài cũ đã có lời dặn ấy.

## Điều chưa làm được

- Bộ soát chỉ bắt điều mã biết chắc. Lời suy diễn, câu lủng củng, gán nhầm tên sách vẫn lọt (ví dụ "mười năm 2026–2030"),
  cũng như chữ hỏng thành một tiếng có thật ("dòng tiều đền"). Máy viết mạnh hơn sẽ đỡ, cần khoá mới.
- Bài đã lưu trước bản này không tự viết lại.

## Bổ sung 24/12: đọc trọn hai bài viết trên máy chủ thật

Hai ngày sinh giả, 433 câu. Sao, cung, vận, năm đều đúng ở bài thứ nhất. Bài thứ hai lọt ba lỗi:

| Lỗi | Vá |
|---|---|
| "Vì năm sinh làm Văn Xương hóa Kỵ" (hai chỗ), trong khi đó là của vận; năm sinh thì Vũ Khúc hóa Kỵ | câu chỉ nói năm sinh thì chỉ so với bốn sao của năm sinh |
| Phần Tứ Hóa chỉ nói bốn sao của vận, không nhắc bốn sao của năm sinh | mã in hai dòng "Năm sinh", "Đại vận" ở đầu phần; thiếu sao nào thì nhờ viết lại, vẫn thiếu thì mã nói thay |
| Tên sao gõ sai dấu: "Thiên Mạ", "Cô Thêm" | bỏ dấu đi mà trùng đúng một tên sao thì sửa |

Thêm: bỏ một câu sai thì bỏ luôn câu "Điều này…", "Vì vậy…" đứng ngay sau, vì nó dựa vào câu đã bỏ. Chạy luật mới trên năm bài cũ: bắt thêm
bốn câu, cả bốn sai thật, không bắt nhầm câu nào. Hai bài viết lại bằng mã mới (434 câu): không còn câu trái với lá, đủ bốn sao năm sinh.

Vẫn lọt: câu lủng củng, chữ hỏng thành tiếng có thật ("phải nhọn nhiều"). Muốn hết thì cần máy viết mạnh hơn.

## Bổ sung chiều 24/12: "năm nay" cũng là một năm

Đọc hai bài thật sau khi PR #123 và #124 lên máy chủ (383 câu): bộ soát báo sạch, nhưng một câu viết "Năm nay Thái Dương hóa Quyền ở đây",
trong khi đó là sao của vận mười năm. Bộ soát chỉ nhận năm viết bằng số; câu không có số thì sao của vận hay của năm nào cũng được cho qua.
Nay "năm nay" được đổi thành năm đầu của bảng năm năm tới rồi soát như mọi câu nêu năm. Câu có nhắc cả vận thì vẫn để nguyên như trước.
Chạy lại trên hai bài: chỉ đúng câu ấy bị bắt. Thêm bảy cụm gõ hỏng gặp ở hai bài ("đi xá", "thiết thập"…).

# ADR-0036: Bài máy viết phải qua mã so từng câu với lá số

- **Ngày:** 2026-12-24
- **Trạng thái:** đề xuất, nhánh `fix/bai-doc-sau-soat-sao`, chờ CEO gộp. (Số 0034 ở PR #117, số 0035 ở PR #119.)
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
- Mới đọc trên máy dev; sau khi lên máy chủ phải đọc lại một bài trên trang thật.

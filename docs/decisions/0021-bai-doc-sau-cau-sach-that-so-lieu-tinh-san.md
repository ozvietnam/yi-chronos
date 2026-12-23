# ADR-0021: Bài đọc sâu dẫn câu sách thật, số liệu do mã tính; máy viết chỉ giải nghĩa

**Ngày:** 2026-12-23 · **Trạng thái:** CEO duyệt gộp 23/12 (PR #103), đã lên máy chủ · **Liên quan:** ADR-0005, ADR-0017, ADR-0018, ADR-0019

## Bối cảnh

CEO duyệt 23/12: thay câu phú máy chế trong bài đọc sâu bằng câu sách thật, có tên sách và số trang. Lần theo thì gốc lỗi là một:
**lời nhắc đòi thứ mà không đưa dữ liệu, nên máy viết phải bịa.**

| Lời nhắc đòi | Máy viết ra |
|---|---|
| "phú thi 4-7 chữ", "PHẢI trích 2-3 câu" | "Ngũ mươi tám đại vận / Tứ mươi bốn khép mở", trông như lời cổ nhân |
| phần "Khởi Bát Tự", không kèm bốn trụ | ba trên bốn trụ sai, rồi luận cả phần dựa trên đó |
| "lưu niên 5 năm gần", chỉ có số liệu một năm | xếp sai thứ tự các năm; gán bốn hóa của đại vận cho năm 2026 |
| tám đại vận, bảng đọc sai tên trường | bảng đưa cho máy ghi "?-? tuổi, cung ?" ở mọi vận |

Hai điều nữa lộ ra trong lúc thử trên máy chủ thật:

- **Lời nhắc "giữ mắt, giữ tinh thần" bật cho 100% lá số.** Mẫu "Phá Quân + Nhật Nguyệt" chỉ hỏi ba sao có mặt trên lá, mà lá nào cũng
  có. Thử đủ 12 vị trí của sao Tử Vi: Phá Quân không bao giờ cùng cung, tam hợp hay đối cung với Thái Dương, Thái Âm. Mẫu "Cự Môn ở Tý"
  thì dẫn một câu không có trong cả bốn quyển bản khắc.
- **Bài máy viết được nạp ngược vào kho khái niệm.** Câu "phú" máy chế từng tự ghi vào `concept_index` (nguồn
  `luan-giai-deepseek-v4-pro`), ghi chú kèm tên người xem: 127 dòng ở máy phát triển, 177 dòng ở máy chủ, hiện ra ở bảng thuật ngữ công khai.

## Quyết định

1. **Mã chọn và in câu sách; máy viết chỉ giải nghĩa.** `engine/tu_vi/cau_sach.py` lấy câu nguyên văn có số trang, hợp đúng lá, từ các cung,
   cách cục và vận đang đi. Phần nào không có câu hợp lá thì để trống. Ba câu dùng chung cho mọi lá chỉ dạy cách đọc, không nói về người xem.
2. **Câu không chọn không phải câu bị bỏ.** Câu quá nặng, cụt đầu, còn phiên âm, nói về sao khác hay lỗi chữ thì không in đứng một mình;
   chúng vẫn nằm đủ ở mục "Mười hai cung" (ADR-0005). Câu in riêng thì phải nêu tên sao chính có thật ở cung ấy, và phụ tinh mà câu đòi
   "đồng cung" cũng phải có thật: đọc bài thử thấy hai câu nói về Tử Vi được in cho cung không có Tử Vi. Đo 45 lá: phần không có câu tăng từ
   56 lên 62 trên 360.
3. **Số liệu do mã tính:** bốn trụ, bảng đại vận, năm năm tới, nghĩa của cung và sao. Máy không được tự tính. Bảng bốn trụ và bảng năm năm
   tới do **mã in thẳng** ở đầu phần: có bảng rồi máy vẫn chép sai một sao (2026 Bính Ngọ: viết Thái Dương hóa Lộc, đúng là Thiên Đồng).
   Khối nào chỉ có tên sao mà không có nghĩa thì không đưa vào lời nhắc (khối Chiếu Đởm Kinh trong bài dài đã bỏ vì máy ghép bừa).
4. **Lưới chặn sau khi viết:** bỏ khối dòng vần, bỏ câu gán lời cho cổ nhân mà không có trong dữ liệu, bỏ câu dẫn sai số trang (bài thử có
   18 chỗ dẫn trang, một chỗ gán câu của Toàn Thư cho Trung Châu), thay nghĩa tên cung theo bảng cố định. Lọc xong không còn gì, hay thiếu phần, thì báo lỗi để hoàn xu.
5. **Bài máy viết không phải nguồn.** Gỡ mọi đường nạp ngược; bảng thuật ngữ không còn đưa 177 dòng kia ra. CEO duyệt xoá 23/12: đã xoá ở cả hai kho, có sao lưu.
6. **Lời nhắc giữ mình phải do chính lá ấy bật.** Bỏ mẫu Phá Quân; mẫu Xương Khúc đòi Xương hoặc Khúc ở Mệnh; mẫu Cự Môn theo câu có thật
   (quyển 3, trang tệp 191). Còn khoảng 1 trên 10 lá có lời nhắc.
7. **Bài dài chia ba mẻ viết cùng lúc**, mẻ hỏng được viết lại một lần. Độ dài mỗi phần ghi bằng ký tự (2.000–3.500): bản cũ ghi lẫn "chữ"
   với "ký tự" nên máy viết gấp đôi và quá giờ. Đo trên máy chủ thật: 158 giây, bản cũ 233 giây.

## Hệ quả

- Bài đọc sâu bản ngắn đã lưu thì viết lại khi mở (đổi số bản lưu). Bài 99 xu đã trả tiền giữ nguyên; muốn bài mới thì "Luận lại".
- Bài cũ mở ra không còn đóng khung dòng thơ máy chế như lời sách.
- Văn của MiniMax vẫn kém DeepSeek và Gemini. Khóa mới dán ở ⚙️ thì chuỗi gọi tự ưu tiên hai nhà đó.

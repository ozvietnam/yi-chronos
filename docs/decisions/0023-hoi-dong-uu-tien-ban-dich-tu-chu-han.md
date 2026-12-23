# ADR-0023: Hội đồng ưu tiên bản dịch từ chữ Hán, tìm đúng chuyện đang hỏi

**Ngày:** 2026-12-23 · **Trạng thái:** có hiệu lực (đã gộp và lên máy chủ 23/12) · **Liên quan:** ADR-0004, ADR-0016

## Bối cảnh

CEO duyệt 23/12: khi hội đồng tra sách thì ưu tiên bản dịch từ chữ Hán của Toàn Thư (`tu-vi-toan-thu-han`) hơn các ý tách từ bản phiên âm
(`tuvidauso-zh-q1q3q4`, 6.998 ý đã hạ về "cần soát lại"). Việc hạ dấu chỉ đổi nhãn, ý vẫn được trả ra. Đo bằng 42 câu hỏi (14 chính tinh,
hỏi về Mệnh, Tài Bạch, Phu Thê): 12 câu có ý phiên âm trong bốn ý đầu, không câu nào có bản chữ Hán.

Lần theo thì thấy hai lỗi cũ lớn hơn việc xếp hạng:

- **Phần tìm chỉ nhìn tên sao.** Hễ câu hỏi có tên sao là các chữ còn lại bị bỏ: hỏi tính cách của Tử Vi hay hỏi tiền bạc của Tử Vi đều ra
  đúng một bộ câu.
- **Lan cạnh đọc nhầm số.** Trong `atom_relations`, cột `to_atom_id` ghi số của *khái niệm*. Mã cũ coi là số của *ý*, nên khái niệm số 4944
  kéo về ý số 4944, thường thuộc một cuốn sách chẳng liên quan (1.400 số trùng rơi vào sách Hoàng Cực).

## Quyết định

1. **Bản phiên âm xếp sau mọi sách khác** ở cả ba đường tìm (chữ, nghĩa, lan cạnh). Không xoá, không giấu: còn thiếu câu thì vẫn dùng.
2. **Bản dịch từ chữ Hán được dành chỗ đầu tiên**, chỉ khi có đoạn thật sự đúng: là lời sách đã ghim, có chữ của chuyện đang hỏi, nói về đúng
   sao ấy (hoặc câu hỏi đi kèm gọi tên đúng một mình sao ấy), không phải câu bệnh nặng, không phải câu liệt kê tên cung. Không có thì để
   các sách khác, không lấy đoạn gần đúng thế vào.
3. **Tìm theo cả sao lẫn chuyện:** mười hai nhóm chữ, mỗi nhóm một cung. Thiếu câu đúng chuyện mới lấy thêm câu chỉ đúng sao.
4. **Lan cạnh đi qua khái niệm:** hai ý cùng gắn một khái niệm bằng cạnh mạnh thì là hàng xóm.

## Kết quả đo (cùng 42 câu)

| | Trước | Sau |
|---|---|---|
| Có ý phiên âm trong bốn ý đầu | 12 | 0 |
| Có bản dịch từ chữ Hán | 0 | 32 |
| Hỏi hai chuyện khác nhau ra cùng một bộ câu | có | không |

Mười câu còn lại, bản chữ Hán không có đoạn nào nói đúng sao ở đúng cung ấy (Thiên Đồng ở Phu Thê, Tham Lang ở Tài Bạch…); quyển 3 và 4 chưa dịch.

## Hệ quả

- Đây là phép đo phần *tìm*, chưa đo câu trả lời của hội đồng.
- Bản chữ Hán vẫn mang nhãn "chưa duyệt" như mọi ý khác; lời đưa cho máy là chữ cắt từ bản dịch.
- Lời hiện đại trong sách đôi khi mang định kiến cũ (nữ mệnh…); phần giữ lời của hội đồng không đổi.

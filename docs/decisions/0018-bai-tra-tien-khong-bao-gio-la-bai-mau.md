# ADR-0018: Bài khách trả tiền không bao giờ là bài mẫu; mọi lượt gọi máy viết đi chung một chuỗi

**Ngày:** 2026-12-23 · **Trạng thái:** có hiệu lực (đã gộp và lên máy chủ 23/12) · **Liên quan:** ADR-0009, ADR-0012

## Bối cảnh

CEO bảo đọc sâu lại lá số của mình trên máy chủ thật. Lần chạy đầu hỏng, và lần theo lỗi đó thì lộ ra ba tầng:

1. **Bài mẫu thế vào chỗ bài thật.** `run_agent` gặp khóa hỏng là lấy bài của `MockProvider` ("[MOCK • Agent Tử Vi • …] Đây là mock
   response…") rồi trả về như bài thường. Nơi thu xu chỉ kiểm "bài có rỗng không", nên luận cung sẽ trừ xu và lưu vĩnh viễn bài mẫu.
   Gọi thử trên máy chủ thật 23/12: luận cung và vận năm đều ra bài mẫu 388 chữ.
2. **MiniMax không có trong chuỗi của sage**, dù là khóa duy nhất còn sống; năm mục (đại vận, năm, tháng, hợp hôn, câu phú) gọi
   thẳng riêng DeepSeek nên hỏng hẳn; sáu lượt gọi của các bài dài (Chiếu Đởm, phê mệnh sâu) nhận cả bài RỖNG là "xong".
3. **Trần 4.000 đơn vị chữ cho MiniMax quá thấp.** Bài đọc sâu cần 9.023, nên phần nghĩ ẩn ăn hết và bài rỗng với mọi khách.

Dò kho người dùng (91 cột chữ): **chưa khách nào nhận bài mẫu**. Kho bài đọc sâu trước hôm nay chỉ có đúng một bài, của CEO.

## Quyết định

1. **Một chuỗi gọi chung:** `engine/ai/goi_chuoi.py`. Nhà nào lỗi hoặc trả rỗng thì sang nhà kế, hết chuỗi thì ném lỗi. Không bao giờ
   trả bài mẫu. Có test quét mã: tệp nào trên đường của khách lấy `mock` hay gọi riêng DeepSeek thì đỏ.
2. **Hỏng thì bài RỖNG kèm lỗi**, để nơi thu xu báo lỗi và hoàn xu. Câu lỗi cho khách không nêu tên nhà cung cấp; chi tiết nằm ở
   nhật ký máy chủ.
3. **Chỉ gạt một nhà khi khóa hỏng** (HTTP 401–404, hết tiền). Quá giờ và 429 là nhất thời: gạt luôn thì lúc chỉ còn một nhà sống, một
   lần nghẽn làm chết mọi mục tới lần khởi động sau.
4. **MiniMax:** trần 16.000 đơn vị, chờ tối đa 200 giây.
5. **Khóa mới tới mọi tiến trình.** Trước đây dán khóa ở ⚙️ chỉ tiến trình web nhận lệnh có khóa mới; máy chạy nền viết bài sâu vẫn giữ
   khóa cũ. Nay tệp khóa đổi là các tiến trình tự nạp lại.
6. **Bài đọc sâu nhận bảng Đại Vận thật** (tuổi mụ, cung, sao, vận đang đi) và lời sách của năm. Trước đây lời nhắc đòi viết phần này mà
   không đưa dữ liệu, nên bài ghi "dữ liệu chưa nêu các khoảng Đại Vận".
7. **"Luận lại" là viết bài mới.** Trước đây trừ 99 xu rồi trả nguyên bài đã lưu.
8. Ba chỗ còn tính tuổi bằng năm dương trong `analyzer.py` nay theo năm âm lịch (ADR-0009).

## Hệ quả

- Thiếu mọi khóa thì các mục này báo lỗi, kể cả trên máy phát triển. Trước đây hiện bài mẫu.
- Chữ của MiniMax kém hơn DeepSeek và Gemini. Muốn bài hay hơn thì CEO dán khóa mới ở ⚙️; chuỗi tự ưu tiên hai nhà đó.

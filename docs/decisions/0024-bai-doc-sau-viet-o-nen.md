# ADR-0024: Bài đọc sâu 99 xu viết ở nền

**Ngày:** 2026-12-23 · **Trạng thái:** có hiệu lực (đã gộp và lên máy chủ 23/12) · **Liên quan:** ADR-0018, ADR-0021

## Bối cảnh

Bài 10 phần mất 158–177 giây trên máy chủ thật, trong khi một yêu cầu web chỉ được giữ tối đa 180 giây. Khách phải giữ trang mở; khoá màn hình
hay rớt mạng là không biết bài ra sao. CEO duyệt 23/12: chuyển sang chạy nền.

## Đã cân nhắc

- **Dùng chung đường `/api/hermes/deep-reading`:** có sẵn hàng đợi, nhưng đó là bài khác, trừ xu trước rồi hoàn; máy bị ngắt giữa chừng thì
  không ai hoàn.
- **Theo dõi bằng số việc của Celery:** kết quả hết hạn sau 24 giờ và chỉ trình duyệt đã bấm mới biết số ấy.
- **Chọn:** một *tờ phiếu* cho mỗi tài khoản, nằm cạnh chỗ lưu bài; Celery chỉ mang số phiếu, không mang ngày sinh.

## Quyết định

1. `POST /api/tu-vi/phe-menh-sau` trả lời ngay "đang viết". `GET …/tinh-trang?person_key=` cho biết bài ở đâu. Mở ở máy nào cũng thấy.
2. **Viết xong đủ mười phần mới trừ xu.** Bài hỏng, bài thiếu, máy ngắt: không trừ. Mỗi phiếu trừ nhiều nhất một lần. Trừ tiền sau cùng nên nếu ví
   hỏng đúng lúc ấy thì khách được bài, mình mất 99 xu; chọn nghiêng về khách.
3. **Mỗi tài khoản viết một bài một lúc**, nên không xếp được nhiều bài bằng cùng một số xu.
4. **Máy viết báo nhịp mỗi 20 giây.** Mất nhịp 150 giây thì báo khách là máy bị ngắt, mời bấm lại. Máy cũ có sống lại cũng không còn quyền trừ xu.
5. **Đưa bản mới lên thì chờ bài đang viết** (`stop_grace_period: 5m` cho máy viết); đang rảnh thì tắt ngay.
6. **Viết lại không thành thì bài đã mua vẫn ở trên màn hình.** Trước đây thiếu xu lúc bấm "Viết lại" là bài cũ biến mất tới khi tải lại trang.

## Hệ quả

- Máy viết chạy hai việc một lúc, chung với hội đồng Hermes. Ba khách bấm cùng lúc thì người thứ ba phải chờ; đông hơn thì tăng `--concurrency`.
- Bài này nay chỉ viết cho hồ sơ đã lưu, vì phải có chỗ để quay lại tìm.
- Chưa có tin nhắn hay thư báo "bài đã xong".

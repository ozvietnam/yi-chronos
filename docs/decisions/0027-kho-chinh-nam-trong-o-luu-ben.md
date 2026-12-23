# ADR-0027: Kho dữ liệu chính trên máy chủ nằm trong ổ lưu bền

- Ngày: 2026-12-23
- Trạng thái: CEO đồng ý ("đồng ý nhé"), việc 1 trong `docs/design/TOI-UU-2026-12-04.md` mục 5

## Bối cảnh
`docker-compose.prod.yml` ghi `sqlite:///Users/…`. Ba gạch là đường dẫn tương đối, nên trang web tạo một kho trống ngay trong container
và mất nó sau mỗi lần đưa bản mới lên. Đo ngày 23/12: kho đang dùng 0,1 MB, mọi bảng trống; kho thật 283 MB ở `/opt/yi-chronos/data`
không ai đọc, dữ liệu dừng ở tháng 5/2026.

## Quyết định
1. Ghi bốn gạch (`sqlite:////Users/…`) cho cả ba dịch vụ. Có test buộc kho nằm dưới ổ `data`.
2. Dùng lại đúng kho cũ, không gộp gì: kho trong container trống.
3. Sao lưu kho cũ trước khi đổi.

## Đã soát trước khi nối
- Cấu trúc bảng hai kho trùng nhau; kho cũ chỉ có thêm `nhat_ky_van`.
- Mã chỉ GHI vào các bảng hồ sơ, phản hồi, quẻ. Bảng duy nhất được đọc ra là dự đoán của mục GPS.
- Cổng `/api/gps-predictions` không đòi đăng nhập: ai biết ngày giờ sinh thì xem được dự đoán đã khoá của ngày sinh ấy. Nội dung là lời máy
  tính ra, `/api/gps-day` vẫn trả cho mọi người; lời khách tự ghi không bị trả ra. 52 dự đoán cũ chưa có phản hồi nào.

## Hệ quả
- Phản hồi, quẻ Lục Hào và dự đoán GPS của khách từ nay được giữ. Dữ liệu ghi từ tháng 5 tới nay đã mất, không lấy lại được.
- Ngày sinh khách gõ ở mục hồ sơ cá nhân nay được lưu lâu dài trên máy chủ, thay vì mất theo container.

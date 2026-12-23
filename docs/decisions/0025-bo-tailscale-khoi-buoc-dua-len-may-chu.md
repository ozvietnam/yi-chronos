# ADR-0025: Bỏ Tailscale khỏi bước đưa bản mới lên máy chủ

- Ngày: 2026-12-23
- Trạng thái: CEO yêu cầu bỏ ("xóa thông tin của cái tailscales này đi, lần nào cũng hỏi")

## Bối cảnh
GitHub từng vào máy chủ qua Tailscale vì nhà cung cấp máy chủ chặn IP của GitHub. Từ 18/12 mạng ấy đứt, muốn dùng tiếp phải mua gói.
Mọi lượt trên `main` đều báo đỏ ở bước cuối, và sổ dự án cứ nhắc CEO đăng nhập lại, trong khi bản mới vẫn được đẩy tay.

## Quyết định
1. Gỡ job `deploy` khỏi `.github/workflows/deploy.yml`. GitHub chỉ còn kiểm tra và dựng image. `main` xanh KHÔNG còn nghĩa là đã lên máy chủ.
2. Máy chủ: tắt dịch vụ `tailscaled`. Máy Mac của CEO: đăng xuất. Hai khoá `TS_OAUTH_*` trên GitHub bỏ khi thay đổi này đã vào `main`.
3. **Không nhờ CEO đăng nhập hay mua Tailscale cho dự án này nữa.**

## Cách đưa bản mới lên (đợi job "Build + push image" xong)
Từ một máy có khoá vào máy chủ, `$H` là địa chỉ máy chủ:

```
scp docker-compose.prod.yml $H:/opt/yi-chronos/docker-compose.yml
ssh $H 'bash -s' < deploy/remote_deploy.sh
ssh $H 'bash -s' < deploy/verify_health.sh
```

Lấy ba tệp ở đúng bản `main` đang đưa lên. Trước khi chạy, xem có ai đang đưa lên không: hai lượt chồng nhau sẽ hỏng.

## Để ngỏ
Giao máy chủ .131 tự làm ba lệnh trên sau mỗi lượt gộp: đã thử, .131 vào thẳng được máy chủ. Cần một khoá mới, chờ CEO đồng ý.

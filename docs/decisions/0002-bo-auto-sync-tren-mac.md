# ADR-0002: Bỏ hẳn auto-sync trên Mac

- **Ngày:** 2026-12-05
- **Người/AI quyết:** CEO
- **Trạng thái:** **đã chốt**

## Bối cảnh
`scripts/deploy/auto-sync.sh` (khởi động từ `~/.zshrc`) tự `git add -A`, commit và đẩy nhánh đang mở trên Mac.
Từ PR #79, mọi lượt đẩy lên `main` (kể cả chỉ sửa test/script) đều deploy thật. Auto-sync từng commit 5.221 tệp
kèm khoá API lên kho công khai (2026-05-27, Iron Rule #7) và làm `main` trên Mac lệch khỏi GitHub.

## Các phương án đã cân nhắc
- **A.** Bật lại auto-sync sau khi Mac về `main` sạch.
- **B.** Bỏ hẳn; mọi thay đổi đi qua nhánh + Pull Request.

## Quyết định
B. Khối khởi động trong `~/.zshrc` đã gỡ (2026-12-05), không còn tiến trình nào chạy.

## Vì sao ⭐
Một lần lưu tệp trên Mac không được phép tự thành một lần deploy thật; và luật "việc code nằm trên server" của CEO.

## Hệ quả
- **Được:** không còn đẩy ngoài ý muốn, không còn lệch nhánh.
- **Mất / đánh đổi:** thay đổi trên Mac phải commit + PR bằng tay (hoặc qua phòng code trên server).
- **Ảnh hưởng tới:** `scripts/deploy/auto-sync*.sh` còn trong kho nhưng không ai chạy — có thể gỡ ở PR sau.

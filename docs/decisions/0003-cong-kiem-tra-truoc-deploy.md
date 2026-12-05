# ADR-0003: Cổng kiểm tra là điều kiện deploy; mọi đẩy `main` đều deploy

- **Ngày:** 2026-12-04 (lên máy chủ 2026-12-05, PR #79)
- **Người/AI quyết:** Claude đề xuất trong PR #79, CEO duyệt gộp
- **Trạng thái:** **đã chốt**

## Bối cảnh
Trước PR #79, cổng kiểm tra chỉ chạy 5 tệp test, cài thư viện không ghim phiên bản, và có nhiều chỗ "xanh giả"
(đếm theo sàn, test bị bỏ qua, chỉ "import được" thay vì "khởi động được"). Lượt đẩy chỉ sửa test/script không deploy,
nên test mới không bao giờ chặn được gì trên đường lên máy chủ.

## Các phương án đã cân nhắc
- **A.** Giữ cổng nhỏ, chạy cả bộ test chỉ để tham khảo.
- **B.** Một định nghĩa cổng dùng chung (`scripts/ci/gate.sh` + `tests/gate_files.txt`), đúng `requirements.lock`,
  cấm skip, chạy khởi động thật, tự kiểm chính nó; mọi đẩy `main` (trừ tài liệu) đều đi qua cổng rồi deploy.

## Quyết định
B. 179 tệp / 2.544 test + 149 test webapp (2026-12-05).

## Vì sao ⭐
Cổng nào không đỏ được khi mã hỏng thì không bảo vệ gì. Phá thử chính cái cổng đã lộ nhiều lỗ "xanh giả" (sau khi vá: 19/19
phép phá `gate.sh` bị bắt), và cổng mới bắt được các lỗi im lặng trên máy chủ thật (thư đặt lại mật khẩu, Kp luôn 2.0).

## Hệ quả
- **Được:** mã hỏng bị chặn trước khi lên máy chủ; có `sha-<7>` để lùi phiên bản.
- **Mất / đánh đổi:** mỗi lượt đẩy `main` mất ~11–13 phút và trang chập chờn ~25 giây.
- **Ảnh hưởng tới:** test bắt buộc xanh phải vào `tests/gate_files.txt` + tăng `EXPECTED_FILES` cùng commit
  (xem mục Test discipline trong `CLAUDE.md`).

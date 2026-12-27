# ADR-0042: Trang Tứ Trụ nói rõ vì sao đọc như vậy, ghi bậc của từng bước

- Ngày: 2026-12-24
- Trạng thái: CEO duyệt 24/12/2026; PR #132 đã gộp và lên máy chủ cùng ngày (`main` = `e01d9018`)

## Bối cảnh
Sau ADR-0037, trang Tứ Trụ chỉ còn lời sách có số trang. CEO chỉ ra phần còn thiếu: không có nguyên lý gốc thì chỉ là dịch sách.

## Quyết định
1. Mỗi lá có mục **«Vì sao lá này đọc như vậy»** ngay sau bốn trụ, tính riêng cho lá: thế của lá, khí mùa, vì sao ngày là «ta», năm quan hệ, gốc của can ẩn, và điều chưa ai chứng minh.
2. Mỗi bước mang một **bậc**: sách nói thẳng, máy đo trên lời sách, ghép từ lời sách, tiền đề chưa chứng minh.
3. Con số in cho khách phải **chạy lại được** và có bài kiểm buộc khớp.
4. Lá mà phe mình từ 80%: trang nói lẽ thuận theo của Nhậm Thiết Tiều, và nếu dụng thần đang chọn là hành để ghìm thì nói rõ hai nhà ngược nhau.
   **Không đổi dụng thần**, vì các lẽ này chưa giúp chọn dụng thần hay hơn khi thử trên lá mới.
5. Chỗ số đo không ra lẽ (phe mình dưới 40%) thì trang nói là chưa nắm được.

## Hệ quả
- Đổi `do_vuong.py` thì số đo đổi: chạy `scripts/do_nguyen_ly_tu_tru.py`, chép lại `KET_QUA`, rồi đọc lại lời.
- Chi tiết và giới hạn: `docs/design/NGUYEN-LY-GOC-vong-8-tu-tru.md`.

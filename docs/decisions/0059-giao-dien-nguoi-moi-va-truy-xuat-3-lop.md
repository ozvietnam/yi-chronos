# ADR-0059: Giao diện người mới & Hộp đọc sách gốc truy xuất 3 lớp

- **Ngày:** 2027-01-02
- **Người/AI quyết:** Điều phối `yi-chronos` (triển khai lệnh CEO `0059`, tách vùng tệp rời nhau)
- **Trạng thái:** **đã chốt**
- **Nền tảng kế thừa:** `ADR-0031` (trang đầu cho người mới), `ADR-0052` (mặt tiền đời thường Tầng 1), `ADR-0058` (bộ đệm danh mục sách & quy chuẩn bầy ong)
- **Phạm vi PR này:** `client/webapp/src/composables/useBookSourceModal.js`, `client/webapp/src/components/BookSourceModal.vue`, `client/webapp/src/components/BookSourceModal.test.js`, `docs/decisions/0059-giao-dien-nguoi-moi-va-truy-xuat-3-lop.md`

## Bối cảnh
Người mới vào nền tảng cần đi một mạch mượt mà từ nhận định đời thường đến bằng chứng cổ thư mà không phải nhảy rời sang tab thư viện lớn hay đối mặt màn hình trống. Đồng thời, kiểm tra trực tiếp trên nhánh gốc `3cc8b290d` xác nhận:
1. Kho `data/restored_books` đang có `737` thư mục chứa `content.md`, trong đó `695` ấn phẩm khai báo rõ `public_domain: true` và `source_license_spdx: "PUBLIC-DOMAIN"`.
2. Tuyến `GET /api/library/restored-books/list` đã lọc `public_only=not _is_owner_safe(request)` ở máy chủ và trả về `{ status, total_books, total_chars, total_pages, categories, books }`.
3. Tuyến `GET /api/library/restored-books/{book_id}/content` trả HTTP `403` (`PermissionError`) cho ấn phẩm chưa mở phạm vi công cộng (ví dụ `thiet-ban-than-so` khi thiếu `public_domain`/`source_license_spdx`), và trả `{ status: "not_found", reason }` (HTTP `200`, hoặc HTTP `404` qua cổng khác) khi không tồn tại.
4. Cần tách rạch ròi mô-đun hộp đọc sách gốc khỏi các màn hình trang chủ / la bàn người mới đang chỉnh song song ở những PR khác để tránh xung đột mã.

## Các phương án đã cân nhắc
- **A. Chuyển thẳng người dùng sang tab Thư viện phục chế mỗi khi bấm trích dẫn.**
  Loại vì làm đứt mạch đọc, mất vị trí câu trích vừa xem và buộc người mới tự tìm lại chương mục.
- **B. Import trực tiếp `BookSourceModal.vue` và truyền props/emit qua từng tầng component.**
  Loại vì tạo phụ thuộc vòng giữa các component giao diện mới và khó mở nhanh từ mọi màn hình (La bàn, Trang chủ, Tử Vi, Bát Tự, Nhân Tướng).
- **C. Hộp thoại đọc sách gốc tại chỗ (`BookSourceModal.vue`) điều khiển qua singleton `useBookSourceModal.js` và sự kiện `window` `yi:open-book-source`, tách biệt chuỗi truy xuất 3 lớp.**
  Chọn phương án này.

## Quyết định
1. **Chuỗi truy xuất 3 lớp nhất quán:** Mọi lần mở hộp đọc đều hiển thị thanh điều hướng `1. Hiểu ngay` → `2. Nguyên lý` → **`3. Trang sách gốc`**, giúp người mới hiểu rõ mỗi nhận định đều truy ngược được về bản văn lưu trữ.
2. **Giao tiếp tách rời không phụ thuộc vòng (`yi:open-book-source`):**
   - `client/webapp/src/composables/useBookSourceModal.js` giữ trạng thái reactive dùng chung (`isOpen`, `activeSlug`, `activeQuote`, `activeTitle`, `activePageHint`), cung cấp `openBookSource()`, `closeBookSource()` (có lưu/trả focus) và lắng nghe sự kiện `yi:open-book-source` theo cơ chế đếm tham chiếu.
   - Hàm `matchQuoteIndex(text, quote)` / `findQuoteRange(text, quote)` quét tuyến tính `O(n)` và chuẩn hóa khoảng trắng/hoa-thường, tuyệt đối không dùng regex động từ dữ liệu đầu vào (`0%` ReDoS).
3. **Đọc sách gốc an toàn tuyệt đối tại chỗ (`BookSourceModal.vue`):**
   - Khi có `slug`: gọi `GET /api/library/restored-books/{slug}/content`, chia chương bằng `chiaChuongSach`, tự nhảy tới chương chứa câu trích (hoặc gần gợi ý trang `<!-- page N -->`), tô sáng `<mark>` và cuộn tới giữa màn hình.
   - Khi không có `slug`: gọi `GET /api/library/restored-books/list`, lọc chỉ hiển thị ấn phẩm không bị đánh dấu khóa bản quyền (`public_domain !== false`), hỗ trợ tìm tại chỗ không dấu theo tên sách/tác giả/môn, bấm là đọc ngay trong cùng hộp.
   - Không dùng `v-html`: toàn bộ nội dung và đoạn tô sáng render bằng Vue template thuần (`0%` XSS).
   - Mọi lỗi `403`, `404`, `status: "not_found"` hoặc lỗi mạng đều chuyển sang thông báo tiếng Việt thân thiện, không rò JSON/thông điệp lỗi thô hay đường dẫn nội bộ.
   - Khả năng tiếp cận và thẩm mỹ: `role="dialog"`, `aria-modal="true"`, `ESC` / bấm nền ngoài để đóng, giữ vòng focus bằng `Tab`, trả focus về nút mở, dùng trọn hệ màu `--read-*` (3 cảnh `paper` / `sepia` / `dark`), `0` màu tím AI, tối ưu `360px` không tràn ngang, nút thao tác tối thiểu `44px`.
4. **Phân vùng tệp rời nhau:** PR này chỉ thêm composable, modal, bài kiểm thử và bản ADR; việc gắn nút kích hoạt vào trang chủ / la bàn người mới và ẩn phễu nằm ở các PR song song độc lập.

## Vì sao ⭐
- **Giữ mạch đọc liền lạc cho người mới:** bấm một câu trích là thấy ngay trang sách gốc đã tô sáng, đóng bằng `ESC` là quay lại đúng nút ban đầu.
- **Mở rộng sạch toàn hệ thống:** bất kỳ màn hình nào (La bàn, Trang chủ, Tử Vi, Bát Tự, Nhân Tướng) chỉ cần phát sự kiện `yi:open-book-source` mà không cần sửa dây chuyền hay tạo import vòng.
- **An toàn cả về bảo mật lẫn bản quyền:** không dùng `v-html` chặn đứng XSS từ nội dung sách/trích dẫn, không dùng regex động tránh treo trình duyệt, và khóa êm HTTP `403` cho ấn phẩm chưa thuộc phạm vi công cộng.

## Hệ quả
- **Được:** có sẵn hộp đọc sách gốc 3 lớp độc lập, an toàn, đã khóa kiểm thử đơn vị và tương thích trọn 3 cảnh đọc hiện hành.
- **Mất / đánh đổi:** cần một bước gắn `<BookSourceModal />` ở khung gốc ứng dụng (thuộc PR tích hợp riêng để không chồng tệp), và chế độ không `v-html` giữ văn bản gọn sạch thay vì dựng bảng markdown phức tạp.
- **Ảnh hưởng tới:** lớp giao diện trích dẫn nguồn phía trình duyệt; không thay đổi tuyến API máy chủ, không sửa tệp dữ liệu sách hay cơ sở dữ liệu.

# ADR-0059: Truy xuất 3 lớp tại chỗ & Hộp đọc sách gốc cho người mới

- **Ngày:** 2027-01-02
- **Người/AI quyết:** CEO (Anh Thắng) — triển khai nền tảng qua Bee 18
- **Trạng thái:** đã chốt

## Bối cảnh
Phản ánh thực tế của người mới khi đọc lá số và quẻ trên web:
1. Thông tin chuyên sâu, thuật ngữ học thuật và nguồn trích dẫn đôi khi bày dàn trải ngay mặt tiền gây quá tải nhận thức.
2. Khi muốn kiểm chứng một nhận định bắt nguồn từ sách nào, người đọc phải rời trang hiện tại để tự đi tìm trong Thư viện hoặc Wiki.
3. Một số nhãn kỹ thuật nội bộ kiểu giấy phép tiếng Anh dễ lọt ra giao diện, làm giảm sự gần gũi với độc giả tiếng Việt.

## Các phương án đã cân nhắc
- **A.** Mở trang mới hoặc chuyển tab sang Thư viện mỗi khi bấm xem nguồn — làm đứt mạch đọc lá số.
- **B.** Đổ toàn bộ nguyên lý và trích dẫn dài trực tiếp trên thẻ kết quả — gây rối và trùng lặp ý giữa các thẻ.
- **C.** Khung truy xuất 3 lớp tại chỗ kết hợp hộp đọc sách gốc ngay trên màn hình đang xem.

## Quyết định
Chọn **phương án C** với cặp linh kiện chuẩn tái sử dụng:
1. **`TruyXuat3LopDrawer.vue`** (khung đọc 3 tầng tăng dần):
   - **Tầng 1 (mở sẵn, đọc hiểu trong 10 giây):** tiêu đề, tóm tắt cốt lõi và gợi ý hành động ngắn (nếu có).
   - **Tầng 2 (mặc định đóng gọn `<details>`):** nguyên lý vận hành và các ý giải thích mạch lạc; tự ẩn nếu không có nội dung.
   - **Tầng 3 (mặc định đóng gọn `<details>`):** danh sách nguồn sách và trích dẫn gốc; mỗi nguồn có mã hợp lệ hiện nút **"Mở trang sách gốc →"** mở hộp đọc tại chỗ; tự ẩn nếu danh sách rỗng.
2. **`BookSourceModal.vue`** (hộp đọc nguồn gốc tại chỗ):
   - Tái dùng đúng 2 đường dẫn đọc công khai hiện có: `GET /api/wiki-12-tang/monographs/{slug}` (kèm nút tải PDF) và `GET /api/library/restored-books/{book_id}/content` (kèm nút tải PDF khi thuộc phạm vi công cộng).
   - Hỗ trợ trợ năng đầy đủ (`role="dialog"`, `aria-modal="true"`, `aria-labelledby`, đóng bằng `Escape` / nền ngoài / nút `Đóng`, trả focus về nút mở, vùng chạm tối thiểu `44px`).
   - Không dùng `v-html`, không dùng mã màu thô (chỉ biến `--read-*`), lọc nhãn giấy phép tiếng Anh sang **"cổ thư phạm vi công cộng"**, chặn mã đường dẫn bất thường, giữ vòng focus `Tab`/`Shift+Tab` trong hộp (`z-index: 2400`) và hủy yêu cầu cũ khi đổi nguồn.
   - Khi mất mạng, `404` hoặc dữ liệu hỏng: giữ nguyên tiêu đề và câu trích dẫn có sẵn, hiện lời nhắn tiếng Việt dịu nhẹ kèm liên kết `/thu-vien`.
3. **`GlobalBookSourceModal.vue` & `useBookSourceModal.js`** (cầu nối sự kiện toàn cục tái dùng `BookSourceModal.vue`):
   - Lắng nghe `yi:open-book-source` và chỉ chặn (`preventDefault()` + `detail.handledByModal = true`) khi payload có `slug` / `bookId` / `monographSlug` hợp lệ thuộc phạm vi công cộng; yêu cầu `{ libSubTab: "sach" }` không có mã cụ thể vẫn để `App.vue` chuyển tab Thư viện như cũ.

## Phạm vi áp dụng & Chỉ tiêu chất lượng
- Sau khi PR nền tảng này gộp, các đợt nối tiếp gắn cặp linh kiện vào **7 màn hình trọng điểm**: `BatTuPanel`, `TongVan2027Card`, `MaiHoa`, `HaLac`, `LienHoa`, `KyMon`, `ThaiAt`.
- Mục tiêu chống lặp nội dung giữa các thẻ và tầng đọc: độ tương đồng từ khóa **`Jaccard < 0.35`**.

## Hệ quả
- **Được:** Người mới hiểu ngay trong 10 giây đầu; người cần đào sâu kiểm chứng sách gốc tại chỗ không mất mạch đọc; giảm lặp mã giao diện giữa 7 phân hệ.
- **Đánh đổi:** Cần một lượt tích hợp riêng cho từng panel ở các PR kế tiếp để giữ thay đổi gọn và dễ kiểm toán.
- **Ảnh hưởng tới:** `client/webapp/src/components/BookSourceModal.vue`, `client/webapp/src/components/TruyXuat3LopDrawer.vue` và 7 panel kể trên.

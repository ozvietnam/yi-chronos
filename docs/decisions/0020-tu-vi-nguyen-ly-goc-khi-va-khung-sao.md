# ADR-0020: Nguyên lý gốc của Tử Vi: chữ của sao và khung cứng, dẫn được tới đâu nói tới đó

- **Ngày:** 2026-12-23
- **Trạng thái:** đã gộp (PR #102) và lên máy chủ 23/12; nối tiếp ở [ADR-0032](0032-goc-tu-hoa-va-don-ma-tu-vi.md)
- **Người quyết:** CEO nêu hướng ("Sau tìm nguyên lý gốc", 23/12); chi tiết do Claude chọn

## Bối cảnh

ADR-0019 đã gom chỗ các sách cùng nói. Câu hỏi kế: vì sao cùng nói vậy. CEO đã chỉnh cách làm từ 21/12: đi từ cách lập → cấu trúc → vì sao
biết, không đếm chữ. Tài liệu đầy đủ: [vòng 5](../design/NGUYEN-LY-GOC-vong-5-tu-vi.md).

## Quyết định

1. **Gốc gồm hai lớp:** chữ của sao («Toàn Thư» quyển 1 gọi là hóa khí) và khung cứng của 14 sao (hai vòng, 144 khuôn).
2. **Bảng `data/tu_vi/goc_khi.json`** ghi từng lối dẫn (sao, cung, ý), có bậc:
   - `sach`: sách nói thẳng, có câu nguyên văn và trang;
   - `suy`: suy ra từ chữ của sao, màn hình ghi rõ "suy ra, sách không nói thẳng".
3. **Không dẫn được thì im.** 56 trên 114 ý chưa có lối dẫn; màn hình không hiện "Vì sao" ở đó.
4. **Khung tính từ phép an sao**, không chép tay. Mục "Vì sao từ các sao lại đọc ra những điều này?" đứng đầu phần Mười hai cung, đóng sẵn.
5. **Nói rõ tiền đề chưa chứng minh** ngay trong mục ấy: lúc sinh ứng với khuôn sao là điều sách đặt ra.

## Đã cân nhắc và bỏ

- **Để máy AI viết lý do cho từng ý:** cái gì nó cũng giải thích được, nên không phân biệt được dẫn thật với nói xuôi tai.
- **Dẫn cả bằng ngũ hành của sao và cung:** đo từ trước cho thấy hành chỉ giải được phần nhỏ độ sáng tối của sao. Chưa đủ chắc để đưa cho khách.

## Hệ quả

- Sửa hay thêm lối dẫn: sửa JSON rồi chạy `scripts/kiem_goc_khi.py` (đối chiếu từng câu trích với kho, cần `wiki.sqlite3`).
- Đổi tên một ý trong `dong_dang.Y` thì phải đổi ở `goc_khi.json`; test bắt được.
- Bậc `suy` viết sau khi đã đọc các ý nên dễ nghe xuôi tai. Đừng lấy nó làm bằng chứng.

# ADR-0032: Lời "vì sao" tới 71% ý, mỗi bảng Tứ Hóa một bài, và bỏ mã Tử Vi không ai gọi

- **Ngày:** 2026-12-23
- **Trạng thái:** có hiệu lực (PR #113, đã gộp và lên máy chủ 23/12). Bài 99 xu theo bảng Tứ Hóa khác mặc định đã đọc bằng máy viết thật ngày 24/12, ra lỗi và vá ở ADR-0036
- **Người quyết:** CEO chốt kế hoạch năm đợt; cách làm đợt 5 do Claude chọn

## Bối cảnh

Đợt 5 của [kế hoạch dọn sạch Tử Vi](../design/KE-HOACH-DON-SACH-TU-VI-2026-12-23.md): đọc nốt các ý chưa có lời vì sao, tìm gốc của Tứ Hóa, nối bảng Tứ Hóa
khách chọn vào bài trả xu, và dọn mã. Nguyên lý gốc viết riêng ở [vòng 6](../design/NGUYEN-LY-GOC-vong-6-tu-hoa-va-sao-phu.md).

## Quyết định

1. **Ý nào cũng có lời dẫn hoặc có tên trong sổ.** `data/tu_vi/goc_khi.json`: 397 lối dẫn cho 32 sao (trước 141 lối, 14 sao). 147 cặp chưa dẫn được ghi rõ
   lý do; cổng đỏ nếu có ý rơi ngoài cả hai. Lối dẫn chỉ đúng trong một thế thì máy xét lá rồi mới hiện.
2. **"Người sinh năm X" được nói lý do** bằng Lộc Tồn, Kình Dương và sao đổi tính của can năm; màn hình ghi rõ là suy ra từ cách an sao.
3. **Phép suy ra bảng Tứ Hóa của người đời sau không vào máy.** Có trật tự thật ở Lộc và Quyền, nhưng chưa ai chứng minh. Chỉ để trong tài liệu.
4. **Mỗi bảng Tứ Hóa một bài 99 xu, lưu riêng.** Viết theo bảng thứ hai không đè bài đã mua. Trang không nhớ bảng đã chọn qua lần mở sau, nên máy chủ báo
   "lá này đã có bài theo bảng kia" kèm nút mở lại miễn phí. Mục tình duyên, hợp tuổi, so nhiều người cũng theo bảng đang chọn.
5. **Cổng nào cũng phải có người gọi.** Bỏ 26 cổng không màn hình nào của trang gọi. Đã xem nhật ký máy chủ 30 ngày và mã app chat: app chat chỉ dùng `/api/tu-vi/cast`
   và `/api/sync/*`. Từ nay thêm cổng Tử Vi mà không ai gọi thì cổng kiểm đỏ (`tests/test_cong_tu_vi_co_nguoi_goi.py`), trừ khi ghi lý do. Tệp dữ liệu giữ đủ.
6. **Máy luận Phu Thê còn một gói** `engine/tu_vi/phu_the/`. Trước khi bỏ bản cũ đã so 400 lá, lời ra giống hệt. Gói cũ in tên sao theo thứ tự đổi mỗi lần
   khởi động máy chủ; nay thứ tự cố định.
7. **Trang lá số tách thành tám khối** (`client/webapp/src/components/laso/`), tệp mẹ từ 3.600 dòng còn chừng 500. Đã so từng phần tử và từng thuộc tính hiển thị của bản cũ với bản mới,
   ba lá, hai cỡ màn hình: giống hệt, trừ một lỗi cũ đã sửa (mục dưới).

## Lỗi tìm thấy khi dọn

- **Bài của người trước nằm dưới lá người sau.** Tạo bài năm phần cho A rồi đổi sang B, màn hình vẫn giữ bài của A. Nay đổi người là bỏ ngay, lời đáp về trễ cũng bỏ.
- **Cổng "lá mẫu của chủ trang" trả một lá gõ tay sai** (Thiên Đồng ở Tý). Trang luận 3 tầng lấy nó làm đường lùi khi thiếu ngày sinh. Đã bỏ cả hai.

## Mã không ai gọi mà giữ, và lý do

| Mã | Vì sao giữ |
|---|---|
| `engine/tu_vi/dang_son_verify.py`, `thai_do_so_phan.py` | phép tính đi kèm sách «Tử Vi Tính Được», có bộ kiểm |
| `engine/tu_vi/doc_tien_trinh.doc_la_so_tien_trinh` | trình tự đọc CEO chốt 28/06/2026 |
| `engine/tinh_hoa/soan.py` | công cụ soạn, chạy tay qua `scripts/tinh_hoa_thu.py` |
| `engine/atomization/*` (phần tách ý) | công cụ chạy tay khi thêm sách |

## Hệ quả

- **Được:** 71% ý nhiều sách cùng nói có lời vì sao (đo 400 lá), trước 29%. Bớt 26 cổng, chừng 900 dòng mã.
- **Phải nhớ:** thêm sao hay ý mới thì ghi lời dẫn hoặc ghi vào sổ. Thêm loại bài lưu phụ thuộc Tứ Hóa thì lưu qua `_loai_theo_phai`.
- **Còn nợ:** 61 cặp cần dẫn theo cặp sao; gốc của Hóa Khoa.
- **Chờ CEO:** 752 MB ảnh lá bài trong kho mã (đề xuất ở [bản riêng](../design/DE-XUAT-ANH-LA-BAI-2026-12-23.md)).

## Lên máy chủ

Chép tay `data/tu_vi/goc_khi.json` cùng các tệp của đợt 3 và 4. Kho không đổi. Bài đã mua không đổi chỗ lưu.

# ADR-0014: Người xem chọn bảng Tứ Hóa theo phái; không chọn thì máy chạy như cũ

- **Ngày:** 2026-12-23
- **Người/AI quyết:** CEO: "Tiếp tục làm theo hướng em gợi ý" (gợi ý trong báo cáo sáng 23/12: cho máy chọn bảng theo phái, mặc định giữ nguyên) · Claude làm
- **Trạng thái:** có hiệu lực (đã gộp và lên máy chủ 23/12). Bài 99 xu và mục hợp tuổi nối ở [ADR-0032](0032-goc-tu-hoa-va-don-ma-tu-vi.md)
- **Liên quan:** [bảng Tứ Hóa theo sách](../design/TU-HOA-THEO-SACH.md) · [ADR-0010](0010-tu-vi-cau-sach-phai-hop-la-va-bang-do-sang-co-nguon.md)
  (bảng độ sáng chọn theo phái) · [ADR-0011](0011-doc-ca-thu-vien-lop-chu-truoc-hai-may-sau-co-thang-do.md) (đọc cả thư viện)

## Bối cảnh

Tứ Hóa là bốn sao hóa Lộc, Quyền, Khoa, Kỵ, an theo can của năm sinh; vận hạn cũng dùng bảng này theo can của năm, tháng, ngày. Máy chỉ có một
bảng. Đối chiếu 22 tệp sách: sáu can mọi sách chép như nhau, can Tân chỉ lệch lẻ ở vài sách (nhiều phần là in sai), còn ba can Mậu, Canh, Nhâm
thì các phái chép khác nhau thật. Ở can Nhâm máy khác cả ba bản «Toàn Thư»; ở can Canh các bản «Toàn Thư» lại khác nhau.

## Quyết định

1. **Năm bảng, mỗi bảng có nguồn từng ô** (`engine/tu_vi/tu_hoa_phai.py`): số đông sách (mặc định), «Toàn Thư» bản chữ Hán giản thể, «Toàn Thư»
   bản dịch đầy đủ, Trung Châu (Vương Đình Chi), Thiên Lương. Tệp chỉ ghi chỗ khác bảng mặc định. Test buộc cả mười can của từng bảng khớp với
   `data/tu_dien_co_nguon/tu_hoa_theo_sach.json`.
2. **Không chọn thì không đổi gì.** Đầu ra của `cast_la_so` giữ nguyên từng khóa (có test). Có chọn thì lá số mang thêm khóa `tu_hoa_phai`; vận hạn
   và lưu trú đọc khóa ấy để cả lá dùng chung một bảng.
3. **Mã phái lạ thì báo lỗi**, không lặng lẽ dùng bảng mặc định.
4. **Màn hình:** ô chọn nằm ngay dưới địa bàn, ghi sao hóa Khoa, hóa Kỵ của từng phái và nguồn. Không phái nào được gọi là đúng hơn (Iron Rule #3).
   Lựa chọn chỉ giữ trong lần mở trang, để hai máy mở cùng một người luôn thấy cùng một lá.
5. **Chỉ lá số và vận hạn đổi theo.** Bài luận ba tầng, chân dung, đọc sâu, hỏi đáp vẫn theo bảng mặc định; màn hình nói rõ điều này.

## Vì sao không chọn cách khác

- **Đổi mặc định theo «Toàn Thư»:** các bản «Toàn Thư» tự khác nhau ở can Canh, và mọi bài luận, bộ nhớ đệm đã dựng trên bảng cũ. Đó là quyết định
  lớn hơn, chưa có căn cứ để chọn.
- **Để bảng trong `data/`:** ở máy chủ thư mục này bị ổ đĩa ngoài che mất, bảng mới sẽ không tới được.
- **Bảng riêng cho Mân phái và thuyết "Đồng Tướng" ở can Canh:** sách chỉ nhắc một can, không chép trọn bảng, nên không dựng.

## Hệ quả

- Người sinh năm Mậu, Canh, Nhâm thấy được lá của mình theo từng phái. Người sinh năm khác thì lá không đổi, chỉ vận hạn ở tầng có ba can ấy đổi.
- Muốn các bài luận cũng theo phái thì phải truyền `tu_hoa_phai` qua `/3-layer/from-birth` và các bài có bộ nhớ đệm; để ngỏ, làm khi có người cần.
- Dấu hóa trên địa bàn trước đây ghi Khoa và Kỵ đều là "K", chỉ khác màu; nay ghi "Kh" và "Kỵ".

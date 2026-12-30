# ADR-0022: Cửa vào bài luận Tử Vi: bỏ ý đã loại, mở cho ý đã duyệt theo mục sách, nhãn đứng cạnh câu

- **Ngày:** 2026-12-23
- **Trạng thái:** đã gộp (PR #104) và lên máy chủ 2026-12-23
- **Người quyết:** CEO chốt kế hoạch năm đợt ("Chốt kết hoạch 5 đợt. Triển khai luôn."); chi tiết đợt 1 do Claude chọn

## Bối cảnh

`engine/tu_vi/cung_sao_mapping.py` là cửa để một ý trong kho sách vào được bài luận. Soi ngày 23/12 thấy ba chỗ sai:

1. Cửa không xét dấu duyệt. 48 ý mang dấu "đã loại" tới tay khách trên 180 lá mẫu.
2. Phần lớn dấu loại ấy lại là loại oan: 980 ý «Toàn Thư» bị loại ngày 02/07 chỉ vì trang gốc trong kho để trống.
3. 21.685 ý đã duyệt đứng ngoài, vì cửa chỉ nhận ý do hai loại máy cũ tách.

## Quyết định

1. **Ý đã loại không vào bài**, ở mọi đường đọc kho. Có bài kiểm quét mã; chỗ được miễn phải ghi lý do.
2. **Trả lại 555 câu trọn** của «Toàn Thư» về "cần soát" (`data/tu_vi/y_tra_lai_toan_thu.json`, có sổ để khôi phục). 425 ý còn lại là mẩu câu cắt
   ngang dòng hoặc không khớp sách, vẫn ở diện loại. Câu phiên âm nằm ở nhóm "phú cổ", nguồn ghi rõ "bản phiên âm, chưa soát chữ Hán"; vẫn dùng
   làm chứng cho ý nhiều sách cùng nói.
3. **Mở cửa theo mục sách, không theo thẻ máy.** «Trung Châu» quyển 2 chia sẵn 60 thế sao (chương 4) và 163 mục sao ở từng cung (chương 5). Câu
   đứng trong mục nào thì mang thẻ của mục ấy (`muc_trung_chau_q2.json`). Câu nói về cặp sao thì lá phải có đủ cặp trong cùng cung.
4. **Danh sách mở cửa là tệp dữ liệu** (`y_mo_cua.json`, 411 ý), không sửa thẻ trong kho: hai kho (máy phát triển, máy chủ) tự khớp nhau, và bỏ được
   bằng một lần sửa tệp. Câu gốc đổi thì dấu vân lệch và ý ấy tự đứng ra ngoài.
5. **Nhãn đứng ngay cạnh câu:** "Diễn giải" cho lời tóm lại, "Chưa đối chiếu được với trang sách" cho câu chưa tìm thấy trong sách.

## Vì sao 21.685 ý chỉ mở được 411

| Lý do đứng ngoài (18.134 ý của bốn cuốn chính) | Số ý |
|---|---|
| Mẩu câu, ví dụ một lá, bảng liệt kê, câu dựa vào câu trước, câu nói về vận | chừng 12.000 |
| Không rõ sao nào ở cung nào | chừng 3.900 |
| Đã có trong ý khác | chừng 1.700 |
| Đọc tay thấy không dùng được | chừng 170 |

"Đã duyệt" trong kho chỉ có nghĩa là câu ấy có trong sách, không có nghĩa là đọc riêng vẫn hiểu. Câu về vận (đại vận, lưu niên) là phần còn giá
trị nhất trong số đứng ngoài; để dành cho lúc làm sách vận hạn ở đợt 4. 3.551 ý còn lại thuộc bốn bộ khác (ba kênh video và bản phiên âm), chưa xét.

## Kiểm

- Đọc tay: 100 câu lấy ngẫu nhiên, siết luật, đọc lại 100 câu khác; cả các câu chương 4 qua được luật và cả 33 câu của ba cuốn kia; rồi 45 và 55 câu
  ngay trên lá thật. Lượt cuối sai 1 trên 55 (đã bỏ).
- 180 lá, trước và sau: ý bị loại tới khách 48 → 0; số ý khác nhau tới khách 2.188 → 2.495; mỗi lá thêm chừng 12 câu mới, 5,6 câu trong số đó đứng ở
  phần mở sẵn; phần mở sẵn của cung Mệnh dài thêm 2%.

## Đã cân nhắc và bỏ

- **Cho máy AI gắn lại thẻ 21.685 ý:** thẻ hiện có cũng do máy gắn và sai nhiều (tên chi ghi vào ô cung). Mục lục sách do tác giả đặt, chắc hơn.
- **Nhận cả câu không nhắc tên sao của mục** (chừng 750 câu chương 5): không biết câu nói về sao nào khi mục có nhiều tổ hợp.
- **Chặn hẳn 980 ý:** sách có ghi thì giữ (ADR-0005).

## Hệ quả

- Thêm sách vào cửa: làm bảng mục như `muc_trung_chau_q2.json`, chạy `scripts/mo_cua_y_da_duyet.py`, đọc tay 100 câu, rồi mới ghi.
- Trên máy chủ phải chạy `scripts/ghim_nguon.py --tra-lai` một lần, TRƯỚC khi mã mới lên, kẻo 555 câu biến khỏi bài.

## Phụ lục cập nhật (Đợt 57, PR `#408`)

- Bảng `data/tu_vi/muc_trung_chau_q2.json` đã bổ sung đủ `5` tiểu mục chương 5 còn thiếu (`5.2.8`, `5.4.9`, `5.6.11`, `5.11.12`, `5.11.13`), nâng tổng từ `223 → 228` mục (chương 5 đạt `168/168`).
- `scripts/mo_cua_y_da_duyet.py` đã áp dụng `_SUA_THEO_MA_Y` trước `sach()` (vẫn băm `source_quote` gốc cho `van_tay`, giữ nguyên `1045654` `cap = [["thai_am", "thien_dong"]]`) và mở khóa thêm `3` ý đã duyệt (`data/tu_vi/y_mo_cua.json`: `411 → 414`).


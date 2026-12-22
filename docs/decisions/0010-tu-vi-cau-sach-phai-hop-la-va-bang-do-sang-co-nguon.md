# ADR-0010: Câu sách hiện cho khách phải hợp với lá đang đọc; lời mở đầu là bản đồ lá số; bảng độ sáng phải có nguồn từng ô

- **Ngày:** 2026-12-22 (đêm)
- **Người/AI quyết:** CEO: "Gộp và làm tiếp theo kế hoạch em đưa ra. Dùng lá số của anh test…" · Claude làm
- **Trạng thái:** mục 1–2 đã gộp và đã lên máy chủ thật 22/12 (PR #88, `main` = `313702ed`). Mục 3: đã chép hai bảng có nguồn (hình Toàn Thư và
  «Tử Vi Đẩu Số Tân Biên»); CEO chọn «Tân Biên» làm bảng mặc định ngày 23/12 (xem phần bổ sung cuối).
- **Liên quan:** [ADR-0009](0009-tu-vi-nam-am-lich-moi-cong-va-luat-trinh-bay.md) (đợt 1, đã gộp và đã lên máy chủ) ·
  [ADR-0005](0005-lop-tinh-hoa-trang-sao-cung.md) (trang tinh hoa) · [ADR-0007](0007-sach-co-hinh-ve-lai-hinh-truoc.md)
  (hình trước, chữ sau) · [báo cáo rà soát](../design/RA-SOAT-TU-VI-2026-12-22.md) mục 9–11

## Bối cảnh

Sau đợt 1 còn ba việc khách vẫn gặp:

1. Máy đưa cả những câu sách **không áp dụng cho lá của khách**. Trên lá của CEO: 23 trên 99 câu dưới các chính tinh nói
   về cấu hình sao mà lá không có (sao ở cung khác, đi với sao không có mặt, "Liêm Trinh Hóa Kỵ" trong khi Hóa Kỵ đi với
   sao khác, câu dành cho nữ, câu nói theo năm hay theo vận).
2. Lời mở đầu (lớp 1) là ba dòng thuật ngữ: "Bậc tuổi 2: Can = Chi", "KHÔNG thuộc tam hợp Tỵ-Dậu-Sửu → không hưởng Lộc
   Tồn". Khách chưa biết lá số của mình có gì thì đã gặp nhận định.
3. Bảng độ sáng `data/tu_vi/mieu_vuong_ham.json` ghi nguồn là hình ở quyển 2 Toàn Thư, nhưng chưa ai so với hình.

## Quyết định

1. **Câu sách phải hợp lá mới được hiện.** `engine/tu_vi/khop_la.py` đọc điều kiện ngay trong chữ của câu (sao, cung,
   Tứ Hóa, tuổi, nam nữ, chữ chỉ thời gian) rồi so với lá, không dùng AI. Bốn kết quả: khớp, không khớp, tùy năm hay
   vận, chưa rõ. `luan_sao_cung` và `luan_to_hop_cung` bỏ câu không khớp và câu tùy vận, xếp câu nói đúng cấu hình của
   lá lên trước, và trả về số câu đã bỏ kèm lý do bằng lời thường.
   - **Nghiêng về giữ:** máy không chắc thì giữ câu. Độ sáng không dùng để loại câu. Sao máy không biết tên không dùng
     để loại câu.
   - Màn hình ghi rõ "Đã bỏ N câu không hợp lá này"; không giấu việc lọc.
2. **Lớp 1 là bản đồ lá số bằng lời thường** (`output_filler_v2._loi_mo_dau`): năm sinh, cung Mệnh và sao, cung Thân,
   ba cung cùng nhìn về Mệnh, Tứ Hóa, đại vận hiện tại, mỗi tên cung kèm một chú nghĩa ngắn. Kết bằng câu "phần trời
   cho; dùng thế nào là việc của anh" (Iron #8, #9). Ba ghi chú theo cụ Thiên Lương vẫn còn ở mục ghi chú của máy, viết
   lại không dùng mũi tên và chữ in hoa.
3. **Bảng độ sáng phải có nguồn từng ô, mỗi phái một bảng.** Bản chép hình 十二宫庙旺落陷图 (Toàn Thư quyển 2, trang in
   87, ảnh 400 dpi) nằm ở `data/tu_vi/do_sang_toan_thu_zh.json`: đủ 84 ô, bảy mức (miếu, vượng, đắc địa, lợi ích, bình
   hòa, bất đắc địa, lạc hãm), kèm sổ bảy chỗ bản in ghi hai lần hoặc không ghi. `mieu_vuong_ham.muc_theo_hinh` đọc bản
   chép; `so_voi_bang_dang_dung` đếm chênh. Dòng `source` của bảng đang dùng được sửa cho đúng sự thật.
   **Chưa đổi bảng mặc định.**

## Lý do

- Câu không hợp lá là nguồn chính của cảm giác "khó hiểu": khách đọc một câu về sao mình không có rồi không biết tin
  phần nào. Bỏ đi còn làm phần sách cổ ngắn lại mà không mất câu nào dùng được.
- ADR-0009 đã ghi lo ngại "bộ lọc thứ hai đoán từ chữ". Vẫn làm, vì: trang tinh hoa (nơi điều kiện được tách có cấu
  trúc) chưa lên màn hình, còn khách thì đang đọc đường cũ mỗi ngày. Để hai cách không lệch nhau: `khop_la` chỉ loại
  khi chữ nói rõ, và mọi ca đều có test bằng câu thật lấy từ kho.
- Bảng độ sáng: 66 ô giống hình, 95 ô khác, 14 ô đảo hẳn sáng thành tối hoặc ngược lại. Bảng đang dùng có ô không phái
  nào đỡ (Tử Vi "hãm" ở Hợi; hình không ghi Tử Vi hãm ở cung nào). Nhưng có ô khác là do phái khác nhau thật (Tham Lang
  ở Mão: hình ghi đắc địa, sách Việt quen gọi hãm). Vì vậy không thể sửa lẻ từng ô; phải chọn bảng theo phái.

## Phương án đã cân nhắc

- **Dùng AI gắn nhãn điều kiện cho từng câu rồi lọc theo nhãn:** chính xác hơn trên câu dài, nhưng 39.000 ý phải chạy
  lại và nhãn máy gắn cũng cần soát. Để cho trang tinh hoa, nơi việc này đã có khuôn.
- **Thay ngay bảng độ sáng bằng hình Toàn Thư:** có nguồn, nhưng đổi lời luận của mọi khách trong một đêm, thêm hai
  mức mà nhiều chỗ trong mã chưa biết ("lợi", "bất đắc"), và bỏ cách gọi quen của sách Việt mà chưa hỏi CEO. Không làm.
- **Sửa riêng 14 ô đảo sáng ↔ tối:** ra một bảng lai, vẫn không có nguồn. Không làm.

## Hệ quả

- Lá của CEO: 99 → 84 câu dưới các chính tinh, hết câu lạc (trước 23); 40 câu không hợp lá và 11 câu tùy vận bị gạt
  khỏi nguồn; 91 câu tổ hợp bị gạt. 40 lá ngẫu nhiên: trung vị gạt 41,5 + 13 câu; chính tinh bị trống câu: trung vị 0,
  nhiều nhất 2. Thời gian một lá không đổi đáng kể (trung vị 0,61 giây).
- Câu dài kiểu liệt kê nhiều vị trí có thể bị gạt nhầm vì một tên cung nằm sâu trong câu (đã thấy một ca, ý #6582).
- Khi trang tinh hoa lên màn hình, phần sao × cung của `khop_la` hết việc; phần tổ hợp sao còn dùng.
- Việc chờ CEO quyết: bảng độ sáng theo sách nào (đề xuất: phái Trần Đoàn dùng hình Toàn Thư; chép tiếp bảng của «Tử Vi
  Đẩu Số Tân Biên» cho cách gọi quen của sách Việt); nối ba bộ đã tách ý mà chưa tới bài luận; luật riêng cho cung Tật
  Ách và Tử Tức trước khi trang tinh hoa lên màn hình.
- Chưa giải quyết: nhãn phán "(hung)", "điểm cần lưu tâm" ở mục điểm nhấn; lời nhắc cho AI viết bài còn câu "tận dụng
  MỌI trích sách"; các ý kho ghi sao = Thiên Lương chỉ vì tên tác giả.

## Bổ sung 2026-12-22 (đêm, sau khi CEO cho gộp): bảng của sách Việt và ba bộ sách chưa nối

- **Bảng thứ hai có nguồn:** `data/tu_vi/do_sang_tan_bien.json`, chép từ «Tử Vi Đẩu Số Tân Biên» (Vân Đằng Thái Thứ Lang)
  trang 3–8: đủ 168 ô, năm mức (miếu, vượng, đắc, bình, hãm). Tệp sách có lớp chữ; các dòng xuống hàng đã kiểm trên ảnh
  trang 6–8. `mieu_vuong_ham.muc_theo_sach(sao, chi, sach)` đọc theo từng sách.
- **Ba phép so:** bảng đang dùng giống Tân Biên 67 trên 168 ô, giống hình Toàn Thư 66 ô; hai sách giống nhau 54 trên 161
  ô cùng ghi. Tức là bảng đang dùng không phải bản chép của sách nào, và hai sách khác nhau thật.
- **Vì sao chưa tự đổi bảng:** luật của CEO là cổ văn trước (→ hình Toàn Thư), nhưng hình này có 7 ô bản in hỏng và bảy
  mức mà mã chưa biết; khách Việt và phần lớn câu sách tiếng Việt trong kho lại nói theo cách gọi của Tân Biên. Chọn sách
  nào cũng đổi nhãn độ sáng của khoảng 100 ô cho mọi khách. Đổi bảng sẽ là một PR riêng sau khi CEO chọn.
- **Ba bộ "đã tách ý mà chưa tới bài luận" không phải do quên nối.** `cung_sao_mapping.build_mapping` chỉ nhận ý tách
  theo khuôn chặt (có thẻ sao chủ ngữ, phạm vi tổ hợp, vị trí chi). Bộ Toàn Thư chữ Hán Q1-3-4 do máy tại chỗ tách
  (7.056 ý nhưng chỉ 1.541 câu trích khác nhau, 1.214 câu có đủ thẻ sao và cung), Nguyệt Đồ có 546 câu như vậy, Tường Tế
  không có thẻ nào. Đưa thẳng vào sẽ mang câu lặp và câu thiếu điều kiện trở lại. Việc cần làm là gắn lại thẻ theo khuôn
  chặt rồi khử trùng, không phải thêm một dòng vào `SCHOOL_MAP`.

## Bổ sung 2026-12-23: CEO chọn bảng «Tân Biên» làm mặc định

CEO: "Duyệt đề xuất và làm tiếp." Đề xuất là: bảng mặc định theo «Tử Vi Đẩu Số Tân Biên»; hình Toàn Thư giữ để đối chiếu.

- `data/tu_vi/mieu_vuong_ham.json` → `table` nay là bản chép nguyên của Tân Biên (đổi 101 trên 168 ô). Test buộc bảng mặc
  định khớp `do_sang_tan_bien.json` từng ô, nên ai sửa một ô mà không có trang sách thì test đỏ.
- Mức "lạc" không còn trong bảng (sách này chỉ dùng miếu, vượng, đắc, bình, hãm); thang điểm vẫn giữ "lạc" để đọc dữ
  liệu cũ. Mọi chỗ đọc bảng đã hiểu đủ năm mức, không phải sửa.
- So với hình Toàn Thư: 54 ô giống, 107 ô khác, 14 ô hai sách nói ngược hẳn nhau (ví dụ Tham Lang ở Mão: Tân Biên hãm,
  Toàn Thư đắc). Vì vậy độ sáng vẫn KHÔNG dùng để gạt câu sách (`khop_la`).
- **Kết luận cũ dựa trên bảng cũ phải chạy lại.** Phần kiểm chứng phái Đằng Sơn từng ghi "mô hình quan hệ ngũ hành
  (r≈0,20) khá hơn Trường Sinh (r≈0,18)". Trên bảng Tân Biên thì ngược lại (0,13 và 0,21). Điều còn đứng vững với cả hai
  bảng: tín hiệu thuận mà yếu, nhóm "cung sinh sao" sáng hơn "sao sinh cung". Test và ghi chú đã sửa theo đó.
- Chưa làm: chọn bảng theo phái ngay trong lời luận (đọc theo Trần Đoàn thì dùng hình Toàn Thư); cần thêm mức "lợi" và
  "bất đắc" vào thang điểm trước.

## Bổ sung 2026-12-23 (đợt 5): bộ lọc gạt oan, và nhàn cung có gốc trong Toàn Thư chữ Hán

So câu khách thấy trước và sau trên 61 lá thì lộ ra bộ lọc (`khop_la.py`) còn gạt oan hoặc giữ nhầm. Luật thêm:

1. **Lối viết khác của can chi:** Tí = Tý, Quí = Quý. "Mẹo" chỉ là chi Mão khi đứng cạnh chi khác hoặc sau chữ chỉ vị trí;
   còn lại là "mẹo" (cách làm).
2. **Tuổi nêu thêm không phải điều kiện:** "hợp với người tuổi…", "nhất là đối với tuổi…", "trừ… tuổi…",
   "Hóa Lộc (tuổi Quý)" → giữ câu cho mọi lá. "Người tuổi…", "sinh năm…" vẫn là điều kiện.
3. **Nhãn ca ví dụ** "a) Giáp Dần: Là tuổi…" chỉ đúng khi cả can lẫn chi năm sinh đều khớp.
4. **Hai sao viết tắt ở một chi** ("Đồng Kỵ ở Tuất") là đồng cung; sao kia chỉ chiếu tới thì không khớp.
5. **Trùng tên:** năm ý chỉ nhắc cụ Thiên Lương (soạn giả) bị gắn thẻ sao Thiên Lương → `cung_sao_mapping` bỏ thẻ đó.

**Nhàn cung.** ADR-0009 ghi bảng này là "ghi nhận của một bản sách" (Vũ Tài Lục). Ghi vậy là hẹp quá: bảng nằm trong
«Tử Vi Đẩu Số Toàn Thư» quyển 2, mục 定十二宫星辰落闲 (bản chữ Hán, trang in 76, đã xem ảnh). Bản Vũ Tài Lục chép sót Dậu
của Thiên Lương (天梁在巳酉); bảng trong mã đã thêm. Lời giải "thất vị" vẫn ghi là của bản Vũ Tài Lục.
Phần thân bản Vũ Tài Lục gõ "nhân cung": kho giữ nguyên chữ in, câu đưa ra cho khách sửa thành "nhàn cung" kèm
"[bản in gõ “nhân cung”]" (`cross_school.sua_chu_in_sai`).

Đo trên 61 lá: trả lại 15 lượt câu bị gạt oan; bớt 18 lượt, trong đó 15 là câu gắn nhầm tên cụ Thiên Lương.

# ADR-0033: Tìm lại giờ sinh theo phép phối kiểm của sách, và giờ đồng hồ 1943–1975

- Ngày: 2026-12-23
- Trạng thái: CEO duyệt gộp 23/12 (PR #116; CEO xác nhận ứng dụng chat chưa gọi cổng cũ); lên máy chủ 23/12 (`0b58e9fa`)
  (CEO giao: "nghiên cứu làm kỹ cho anh tính năng tìm lại giờ sinh trong hệ thống em nhé.")

## Bối cảnh
Bản cũ (dựng 19/05/2026) so "22 nét" của từng giờ theo trụ Bát Tự. Soát lại thì thấy:

- **Ba câu luôn được hỏi trước** (giờ tự thức dậy, lúc sung sức nhất, giờ ngủ) lấy từ một bảng không ghi nguồn. Bảng xoáy đầu không
  khớp bản sách nào. Câu "con thứ mấy" tính theo năm sinh nên không đổi theo giờ.
- **Bảy nét do máy viết tự đặt.** Chuỗi gọi chỉ có DeepSeek, LM Studio, Anthropic; cả ba cùng hỏng thì cổng trả lỗi ngay bước đầu.
  Máy chủ hiện chỉ còn MiniMax, nên theo mã thì tính năng không chạy. Em chưa đo được trên máy chủ thật vì SSH bị từ chối.
- **Khách chưa đăng nhập** bấm "Không nhớ giờ sinh?" ở trang đầu thì gặp lỗi 401.
- **Cổng lưu kết quả** ghi vào hồ sơ theo mã người do bên gọi tự gửi, không kiểm chủ.
- 74 test vẫn xanh. Giả lập 120 ngày sinh với người trả lời "đúng như bảng" thì 87% ra đúng giờ, nhưng "đúng" ở đây là so với
  chính bảng tự đặt. Năm nét (chiều cao, vóc người, nước da, tóc, con thứ mấy) không đổi theo giờ ở cả 120 ngày.
- **Giờ đồng hồ 1943–1975** không được trừ ở đâu cả. Phép chỉnh giờ mặt trời thật coi đồng hồ luôn ở múi giờ thứ 7, nên người sinh
  ở Sài Gòn năm 1970 bị lệch đúng một tiếng.

## Sách dạy gì
| Sách | Chỗ | Điều dùng được |
|---|---|---|
| «Tử Vi Nghiệm Lý», Thiên Lương | mục "Căn cứ vài yếu điểm nào để quyết định giờ sinh" | giờ sinh chỉ lầm giữa hai giờ liền nhau; Mệnh ở cung dương thì cẩn thận, cung âm thì phóng khoáng; giờ dương là trưởng, giờ âm là thứ, kèm các trường hợp riêng |
| «Tử Vi Giảng Minh», Thiên Phúc Vũ Tiến Phúc | tr. 42, 62–64 | năm bước "kiểm điểm giờ sinh", có ví dụ làm trọn: tuổi Kỷ Mùi, mồng 8 tháng 4 (3/5/1979), so giờ Thìn, giờ Tỵ, giờ Mão |
| «Tử Vi Đẩu Số Toàn Thư» | tr. 395, bài 定小兒生時訣 | xoáy đầu và tư thế lúc lọt lòng theo ba nhóm giờ |
| «Tử Vi Đẩu Số» bản Đạo Tạng | bài 定時刻例, 論小兒時刻應例, 命星時刻度數總論 | tên giờ theo việc trong ngày (gà gáy, mặt trời mọc…); xoáy đầu, chép KHÁC Toàn Thư; mỗi giờ chia ba phần |
| Sách Tử Vi của Vô Long | trang tệp 16–21 | chép lại ba cách trên, ghi rõ phép của Thiên Lương "nhiều trường hợp không đúng" và hai bài xoáy đầu "trái nghịch nhau" |
| «Tử Vi Hàm Số», Nguyễn Phát Lộc | tr. 8–9 | bảng đổi giờ pháp định 1943–1975 và "Bảng đổi giờ sang ra giờ Tử Vi" |
| «Dự đoán theo Tứ Trụ», Thiệu Vĩ Hoa | tr. 252 | gặp giờ mùa hè thì phải đổi về giờ thường rồi mới tính |

Sổ múi giờ quốc tế (tz database) ghi các mốc đổi giờ của Việt Nam, dẫn «Lịch Việt Nam thế kỷ XX–XXI» của Trần Tiến Bình (tr. 49–50)
và Công báo. Cuốn của Trần Tiến Bình chưa có trong thư viện; em chỉ biết qua lời dẫn ấy.

Giải pháp có sẵn đã xem: `ruijayfeng/ziwei`, `ziweiknows/ziwei-chart`, `iztro`. Cả ba chỉ chỉnh giờ mặt trời thật, không có phép tìm giờ.

## Quyết định
1. **Thay hẳn hai bản cũ** bằng `engine/gio_sinh/tim_gio.py`: lập lá số Tử Vi cho từng giờ còn ngờ, chỉ hỏi câu mà các lá ấy trả lời
   KHÁC nhau theo sách. Không gọi máy viết, không giữ trạng thái, không lưu gì.
2. **Một cổng, mở cho khách:** `POST /api/gio-sinh/tim` (120 lượt mỗi giờ). Gỡ sáu cổng cũ, kể cả cổng lưu kết quả.
3. **Dấu hiệu nào cũng ghi sách, trang, câu trích.** Sách không nói gì về một lá thì câu ấy không được hỏi. Sáu dấu hiệu:

   | Dấu hiệu | Sức nặng | Ghi chú |
   |---|---|---|
   | Tính nết: cẩn thận hay phóng khoáng (Mệnh cung dương hay âm) | 2,0 | sách gọi là điều kiện chính |
   | Ngôi thứ trong anh chị em | 1,0 | chép từng dòng a–i của Thiên Lương thành test; nữ tuổi âm: hai bản sách nói ngược nhau nên không hỏi; nam tuổi âm sinh giờ dương ở cung âm: Thiên Lương gọi "thứ thay trưởng", Giảng Minh gọi "con cả", nhận cả hai |
   | Ba nhóm cung của Mệnh (Tứ Sinh, Tứ Chính, Tứ Mộ) | 1,0 | |
   | Được cha mẹ lo hay lo cho anh em (cung nhị hợp) | 0,7 | chỉ khi cung nhị hợp là Phụ Mẫu hay Huynh Đệ, như ví dụ của sách |
   | Nể vợ | 0,7 | chỉ hỏi nam, sách chỉ nói về người chồng |
   | Xoáy đầu | 0,4 | chỉ tính khi có hai xoáy: các bản chép trái nhau về một xoáy, mà hầu hết mọi người có một xoáy |

4. **Không nói "chắc chắn".** Kết quả là: một giờ, nghiêng rõ, hơi nghiêng (đưa hai giờ), chưa tách (đưa các giờ ngang nhau), chưa trả lời.
   Màn hình hiện "hợp mấy trên mấy câu", không hiện phần trăm.
5. **Điều sách ghi mà máy chưa chấm thì vẫn hiện**, kèm lý do: tư thế lúc lọt lòng; bảng mỗi giờ chia ba phần của bản Đạo Tạng (bản chữ
   máy đọc được 21 trên 36 mục, chưa soát đủ); xét hình dáng theo sao ở Mệnh (cần đọc trọn lá).
6. **Bảng đổi giờ 1943–1975** ở `core/doi_gio.py`, mốc chính theo sổ múi giờ. Ba quãng sách nói khác (nửa cuối tháng 3/1945; 9/1945 đến
   3/1947; 5–6/1975) và các quãng tuỳ miền thì giữ cả hai khả năng: máy tìm giờ xét thêm giờ ứng viên chứ không tự chọn một bên.
7. **Chưa tự lùi giờ cho mọi lá số** (điều này đã thay bằng ADR-0040, 24/12/2026)**.** Giờ nhập ở trang đầu vẫn được hiểu là giờ để lập lá như trước. Chỉ lùi ở hai nơi: trong máy tìm
   giờ, và ở đường chỉnh giờ mặt trời thật khi bên gọi gửi tỉnh sinh (lỗi lệch một tiếng nói ở trên). Tử Vi và Bát Tự lùi như nhau.
8. **Chọn giờ xong thì điền vào ô ngày sinh ở trang đầu**, người dùng tự bấm "Xem lá số". Máy không tự ghi vào hồ sơ.

## Đo
Người trả lời "đúng như sách tả" (trần trên của phép này, không phải độ đúng ngoài đời), 300 ngày sinh mỗi tình huống:

| Còn ngờ | Giờ thật đứng đầu | Máy nói |
|---|---|---|
| Nhớ một giờ nhưng còn ngờ (xét hai, có khi ba giờ) | 100% | nghiêng rõ 66%, hơi nghiêng 19%, chưa tách 14% |
| Ba giờ (nghe kể "lúc gà gáy") | 100% | chưa tách 68%, hơi nghiêng 31%; đưa ra hai giờ |
| Không biết gì (mười ba lá) | 66% | luôn "chưa tách"; đưa ra hai, có khi ba giờ |

Lý do của dòng cuối: trong một ngày, giờ dương luôn đi với Mệnh cung dương, nên hai câu nặng nhất chia mười hai giờ theo cùng một lằn.
Màn hình nói trước điều này khi người dùng chọn "Không biết gì".

Ngoài đời người ta không trả lời đúng như sách tả, và chính sách cũng ghi phép này chỉ tương đối. Chưa có số đo trên người thật.

## Việc để lại, chờ CEO quyết
- **ĐÃ QUYẾT 24/12/2026: làm, xem ADR-0040.** Câu hỏi cũ: có tự lùi giờ đồng hồ cho mọi lá số của người sinh 1943–1975 không? Nếu có thì ô ngày sinh phải hỏi thêm miền, và hồ sơ cũ của
  những người ấy sẽ đổi giờ. Em đề xuất làm, nhưng báo trước cho người dùng có hồ sơ.
- Đọc tay bảng 36 mục của bản Đạo Tạng trên ảnh trang sách rồi mới dùng.
- Mở hai lá số cạnh nhau để so, thay vì chọn từng giờ rồi xem.

## Cách thêm một dấu hiệu
Thêm một mục vào `DAU_HIEU` với hàm chấm trả số trong [-1, 1] hoặc `None`, và ít nhất một nguồn đủ sách, trang, câu. Test
`test_moi_dau_hieu_deu_ghi_sach_va_trang` sẽ chặn mục thiếu nguồn. Sách có ví dụ làm trọn thì chép ví dụ ấy thành test.

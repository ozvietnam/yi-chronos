# ADR-0040: Lùi giờ đồng hồ 1943–1975 cho mọi lá số

- **Ngày:** 2026-12-24
- **Trạng thái:** CEO giao làm ("Làm luôn việc lùi giờ cho lá số 1943–1975 đi em"); CEO duyệt gộp và đưa lên máy chủ 24/12 ("Gộp và đưa lên"), PR #128
- **Người quyết:** CEO Thắng (làm); Claude (cách làm)

## Bối cảnh
Trong quãng 1943–1975 đồng hồ Việt Nam có lúc chạy sớm một, hai giờ, và có quãng hai nơi trong nước để đồng hồ khác nhau. Giấy khai sinh ghi
giờ đồng hồ, còn lá số lập theo giờ thứ 7. ADR-0033 đã có bảng mốc (`core/doi_gio.py`, nguồn: «Tử Vi Hàm Số» tr. 8–9 và sổ múi giờ quốc tế)
nhưng mới lùi trong máy tìm giờ và khi bên gọi gửi tỉnh sinh. Người sinh ở miền Nam năm 1970, giấy ghi 7:30, vẫn bị lập lá giờ Thìn thay vì
giờ Mão.

## Quyết định
1. **Lưu và hiện giờ trên giấy; chỉ lùi lúc tính.** Một cửa duy nhất: `core.doi_gio.gio_chuan`. Kết quả mang "+07:00", nghĩa là đã lùi rồi, nên
   gọi nhiều lần cũng không lùi hai lần.
2. **Nơi sinh ghi vào ô `timezone` có sẵn**, không đổi kho: `Etc/GMT-7` là đồng hồ theo múi giờ thứ 7, `Etc/GMT-8` là đồng hồ sớm một giờ,
   `Asia/Ho_Chi_Minh` là chưa hỏi.
3. **Cả nước cùng một giờ thì tự lùi. Hai nơi khác nhau mà chưa biết nơi sinh thì KHÔNG lùi, và hỏi.** Các quãng phải hỏi: 1/4/1947 đến
   30/6/1955 (vùng Pháp kiểm soát và vùng kháng chiến, sau 10/1954 là Nam và Bắc), 1960 đến 13/6/1975 (Nam và Bắc, ranh là vĩ tuyến 17).
4. **Màn hình nói rõ đã làm gì:** "Giấy ghi 7 giờ 30 thì lá số lập theo 6 giờ 30", kèm lý do, nguồn sách và nút đổi nơi sinh. Người sinh ngoài
   quãng này không thấy gì thêm.
5. **Câu trả lời cũ không khớp ngày sinh thì bỏ** (`mui_dung`): sửa ngày sinh từ 1970 sang 1990 không để sót múi giờ của 1970.
6. **Giữ theo giấy:** tuổi tính theo năm trên giấy, Thần Số lấy ngày trên giấy.
7. **Tìm lại giờ sinh** điền vào ô giờ đồng hồ của năm ấy (`giay` + `timezone`), để lá số lùi đúng một lần.
8. **Ứng dụng chat đồng bộ lại hồ sơ** với múi giờ mặc định thì không xoá câu khách đã trả lời trên trang.

## Vì sao không chọn cách khác
- *Đổi thẳng giờ trong hồ sơ:* khách mở ra thấy giờ khác giấy khai sinh, và không biết giờ nào đã lùi.
- *Thêm một cột "miền":* mọi cổng phải nhận thêm một ô. Ô `timezone` đã đi qua gần hết các cổng.
- *Để sổ múi giờ có sẵn của máy tính lo:* sổ ấy chỉ ghi Sài Gòn cho cả nước. Người sinh ở Hà Nội năm 1970 sẽ bị lùi oan.

## Kiểm
- `tests/test_lui_gio_moi_cong.py` đi hết các cổng nhận ngày sinh: cùng một người, gửi giờ giấy kèm nơi sinh phải ra đúng lá của giờ đã lùi.
  Cổng mới nhận ngày sinh mà quên lùi thì test đỏ. FastAPI 0.137 (bản của máy chủ) gom mỗi nhóm cổng thành một nút trong `app.routes`; test phải
  kê thêm từng nhóm, không thì sót 26 cổng. Có test cấm mã tự gắn múi giờ cho ngày sinh ngoài cửa chung.
- So bản này với bản đang chạy cho người sinh ngoài quãng 1943–1975: 1.656 lượt gọi (69 cổng, 12 ngày sinh, hai múi giờ). Lá số không đổi, trừ hai
  lượt của người sinh ở New York đúng ngày lập xuân: hai cổng cũ bỏ qua múi giờ, bản mới đúng.
- Đếm trên kho máy chủ (chỉ đọc) 24/12: không hồ sơ nào sinh trong quãng này. Không khách cũ nào bị đổi lá.

## Hệ quả
- Cổng mới nhận ngày sinh: đi qua `calculate_chronos_state`, `gio_lap_la` hoặc `gio_chuan`; đừng tự đọc giờ từ chuỗi ngày sinh.
- Màn hình mới có ngày sinh: lấy múi giờ bằng `lib/dongHo.js` (`muiCua`, `kemMui`), đặt `GioDongHo.vue` cạnh ô ngày sinh.
- Ghép với ADR-0039: so giờ giao tiết bằng giờ đã lùi, chưa dời theo kinh độ.
- Bên gọi chỉ gửi `Asia/Ho_Chi_Minh` cho người sinh trong quãng phải hỏi thì lá số theo đúng giờ giấy, như trước nay.

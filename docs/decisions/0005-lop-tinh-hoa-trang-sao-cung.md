# ADR-0005: Lớp tinh hoa — mỗi cặp sao × cung có một trang soạn sẵn, máy kiểm, người duyệt

- **Ngày:** 2026-12-20
- **Người/AI quyết:** CEO chọn "Thử trang tinh hoa (Khuyên)" ngày 19/12; Claude soạn
- **Trạng thái:** **đang thử** — chờ CEO đọc bản so trước/sau của lá số mẫu rồi mới quyết làm rộng.
  23/12: tạm dừng việc soạn rộng, vì máy rẻ viết lại câu sách sai chừng ba câu một phần mười, lọt cả lớp chấm
  ([ADR-0017](0017-tu-vi-muoi-hai-cung-doi-chu-nghe-khong-viet-lai.md))
- **Liên quan:** [ADR-0004](0004-nang-cap-tri-thuc-ghim-nguon.md) (ghim nguồn — trang tinh hoa đứng trên lớp ghim)

## Bối cảnh

CEO đọc phần luận giải các phái và thấy "rất khó hiểu", hỏi có phải kho chưa chiết ra được tinh hoa không.
Đo ngày 19/12 trả lời: **cả hai** — cách trình bày khó đọc VÀ kho chưa chiết tinh hoa, gốc ở dữ liệu:

- Kho giữ **mảnh trích rời**, không có trang chắt lọc. Trong 67.503 ý: chỉ ~9% có giải nghĩa dùng được,
  1,3% có "vì sao" (nguyên lý), 0,5% có ví dụ đời sống. Nhiều sách lớn chưa có giải nghĩa nào.
- Lúc đọc lá số, máy bê nguyên các mảnh theo thứ tự cung → sao → phái → câu trích; câu chỉ đúng khi
  có điều kiện (đồng cung, giáp, hội chiếu, miếu hãm) bị trình bày như câu đúng cho mọi người.
- Lời kể do AI viết thì chồng "Sách X trang Y viết…" nên vẫn khó theo.

Học từ hs-code-api (đọc một lần mỗi chương rồi lưu lại, 97/97 chương), mẫu "LLM Wiki" (biên dịch nguồn thành
trang theo chủ đề), RAPTOR/GraphRAG (tầng tóm tắt nhưng giữ lá gốc), và cảnh báo FaReBio (càng tóm càng dễ
sai → trang phải trỏ về câu đã ghim).

## Quyết định (đang thử)

1. **Đơn vị = trang chung theo sao × cung** (14 chính tinh × 12 cung = 168 trang), không theo từng lá số.
   Điều kiện riêng của mỗi lá do MÁY kiểm lúc đọc. Code: `engine/tinh_hoa/`.
2. **Năm phần mỗi trang:** một câu (bản chất + vì sao) · các phái nói gì (gặp nhau / khác nhau) · tùy điều kiện ·
   vận hành (mệnh là động từ) · câu tự soi.
3. **Mọi ô trỏ về mã ý** có trong nguyên liệu; máy CHẶN trang khi: ô không trỏ về ý nào, trỏ mã lạ, đặt chữ trong
   ngoặc trích mà không khớp chữ sách đã ghim, "một câu"/"vận hành" dựa vào ý chỉ đúng khi có điều kiện,
   gán lời cho nhầm phái, câu cốt lõi quá ngắn. Cụm mang giọng đoán số / đoán họa → cờ cho người duyệt.
4. **Nhãn do máy gắn, không lấy chữ AI viết:** tên phái lấy từ các ý được dẫn; "lời sách" chỉ khi ý ghim được
   (ADR-0004), còn lại ghi "đúc kết / diễn giải".
5. **Điều kiện kiểm bằng hai cách độc lập** — mô tả của người soạn và thẻ điều kiện đã gắn trên ý sách. Khớp thì
   lấy; vênh thì "máy chưa kiểm được", không đoán thay người đọc.
6. **Soạn bằng mô hình miễn phí / rẻ** (luật khẩu vị token): chuỗi Gemini Flash → DeepSeek → MiniMax; không gọi
   Claude ở khâu sản xuất. Claude duyệt; CEO phán độ dễ đọc.
7. **Người duyệt trước khi lên giao diện** (giống bàn Duyệt Atoms): trang máy soạn chưa phải lời của hệ.

## Phương án đã cân nhắc

- **A. Giữ mảnh, chỉ sửa giao diện** (gom theo chủ đề, ẩn trích dẫn): nhanh nhưng không chữa gốc — vẫn không
  có câu "vì sao", vẫn lẫn câu có điều kiện.
- **B. Viết giải nghĩa cho từng ý** (67.503 ý): tốn gấp hàng chục lần, người đọc vẫn phải ghép mảnh.
- **C. Trang tinh hoa theo sao × cung, kiểm bằng máy** (chọn): 168 trang phủ phần lớn nhu cầu đọc lá số chính
  tinh; giữ lá gốc để đối chiếu.

## Hệ quả

- Thêm `engine/tinh_hoa/` + `scripts/tinh_hoa_thu.py` + `tests/test_tinh_hoa.py` (vào cổng kiểm tra).
- Nháp và báo cáo nằm ở `data/tinh_hoa/` (gitignore — có lá số người thật).
- Chưa đụng giao diện và API. Nếu CEO duyệt làm rộng: soạn đủ 168 trang, bàn duyệt trang, nối vào Lớp 1 thay
  cho lời kể chồng trích dẫn, rồi mở sang phụ tinh / Tứ Hóa.

## Kết quả thử

Bản thử 20/12/2026, lá founder, 14 cặp sao–cung, soạn bằng `minimax:MiniMax-M2.7-highspeed` (khoá Gemini /
DeepSeek đang hỏng nên chuỗi chỉ còn MiniMax; mỗi trang 30 giây – 6 phút):

- **14/14 trang qua máy kiểm**, dùng 172/333 ý nguyên liệu; mỗi ô đều dẫn về ý sách đã ghim.
- **83 điều kiện**: lá này có 6 · không có 63 · tùy năm/vận 6 · máy chưa kiểm được 8.
- **Phát hiện về dữ liệu:** sách nói gần như toàn bộ theo tổ hợp sao ("khi Tử Vi gặp X thì…"), rất ít câu đúng
  cho mọi lá. Vì vậy "Một câu" rút từ sách thường mỏng, và có trang (Thiên Cơ ở Tử Tức, 23/23 ý đều có điều kiện)
  phải để trống ô này. Đây là lý do nên có thêm phần **"Gốc"** do máy suy (hành, âm dương, sinh khắc sao–cung)
  — chờ CEO duyệt.
- **Lỗi thật tìm ra nhờ đối chiếu lá thật** (đã sửa, có test): độ sáng có dấu ("miếu") so với không dấu ("mieu")
  → mọi điều kiện miếu hãm bị chấm "không có"; cặp sao (Hỏa Linh, Không Kiếp…) bị đòi đủ cả hai; cụm "nhóm sao
  sát" bị hiểu thành Thất Sát; câu nhắc năm/vận bị chấm trên lá gốc.
- **Mục "Riêng lá này"** (máy nhặt câu sách có thẻ điều kiện khớp đúng lá, thẻ phủ trọn lời câu): thêm sau vòng
  duyệt đầu vì trang chung bỏ sót câu nói đúng cấu hình của lá (Tử Tham đồng cung). Bộ lọc chặt → chỉ còn 4 câu
  trên 14 trang; câu đoán họa / bệnh / giàu sang bị giữ lại cho người duyệt.
- **Còn phải sửa trước khi nhân rộng:** trang Tật Ách / Tử Tức có "Một câu" nêu lời sách về thân thể / con cái
  như sự thật (không gọi tên phái) → cần luật riêng cho các cung nhạy cảm (Iron Rule #9).

## Bổ sung 2026-12-22 (đêm): luật cho cung nhạy cảm

CEO: "Gộp. Và tiếp tục." Việc "còn phải sửa" ở trên đã làm:

- `engine/tinh_hoa/kiem.py` có `CUNG_NHAY_CAM` = Tật Ách, Tử Tức. Ở hai cung này, mọi ô do người soạn viết ("Một câu",
  "Vận hành", "Đồng thuận", "Khác biệt", phần "thì" của từng điều kiện) phải có chữ ghi rõ là lời sách ("Sách ghi…",
  "Phái … cho rằng…"); thiếu thì máy **chặn** trang.
- Đầu trang có một lời nhắc cố định do mã viết, không để máy soạn tự viết: lời sách về một cấu hình sao, không phải chẩn
  đoán; chuyện sức khoẻ hỏi thầy thuốc.
- Lời dặn máy soạn có thêm đoạn riêng cho hai cung này (nói phần cơ thể như chỗ nên chăm sóc; ưu tiên cách ở bên con).
- Ba trang của lá mẫu đã soạn lại bằng MiniMax-M2.7 (không dùng Claude): 0 trang bị chặn.
- **CEO quyết 2026-12-23: GIỮ lời sách về số con, con trai con gái.** Nguyên văn CEO: "Chuyện số con cái, sách ghi sao em
  lại bỏ? Anh nghĩ là nên giữ lại, trừ khi sao này em phản biện được là sách sai." Em từng đề xuất bỏ các ý đó khỏi trang
  cho khách vì ngại người đọc coi là lời đoán; đề xuất ấy bị bác. Luật: **sách ghi thì trang giữ**, trình bày là lời sách
  (có tên phái, có lời nhắc đầu trang). Chỉ được bỏ hay sửa một ý khi nêu được căn cứ là sách sai (bản in hỏng, bản dịch
  lệch, hai phái trái nhau thì ghi cả hai), và phải ghi căn cứ đó ra. "Nhạy cảm" không phải lý do để bỏ.

### Làm cho quyết định trên có hiệu lực trong mã (2026-12-23, nhánh `feat/tu-vi-dot-4`)

Soát lại thì thấy máy vẫn lặng lẽ bỏ lời sách về con cái dù không ai chủ ý: trang Thái Âm × Tử Tức chỉ dùng 8 trên 26 ý,
gạt cả câu hợp đúng lá mẫu; `rieng.py` giữ lại câu có chữ "con nuôi", "giàu". Đã sửa:

- `kiem.CUNG_GIU_DU_LOI_SACH` = Tử Tức. Ở cung này `y_rieng_la` không giữ lại câu nào; `ve_trang` in **nguyên văn mọi ý
  trang chưa dùng** ở mục "Lời sách khác về cung này". Test buộc không mã ý nào biến mất khỏi trang.
- Lời dặn máy soạn: nêu đúng số con, trai gái, sinh nở như sách ghi; ý có điều kiện thì vào "dieu_kien".
- "Riêng lá này" ở cung này in nguyên văn (bản tóm từng làm mất con số "ba con, hai trai một gái").
- Dấu "khớp lá này" chỉ gắn khi thẻ điều kiện phủ trọn câu, để không gán cho người đọc câu đòi thêm sao hoá họ không có.
- Điều kiện miếu hãm coi "lạc" và "hãm" là một mức (bảng Tân Biên chỉ dùng "hãm").
- **Chưa đổi, chờ CEO quyết:** cung Tật Ách. Ở đó máy còn bỏ hoặc giữ lại các câu nêu bệnh nặng, tai nạn (Iron Rule #9).
  Lời CEO ngày 23/12 nói về chuyện con cái, nên chưa tự suy rộng sang bệnh tật.

Quyết định nhân rộng: chờ CEO đọc bản so trước/sau.

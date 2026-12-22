# ADR-0006: Dịch lại từ nguyên văn chữ Hán các chương nêu nguyên lý, theo đoạn, và thay ý cũ bằng ý mới

- **Ngày:** 2026-12-21
- **Người/AI quyết:** CEO ra lệnh "dịch lại từ chữ Hán các chương nguyên lý đi" (21/12), sau khi đọc bốn vòng đọc sâu; Claude làm
- **Trạng thái:** **đã làm ở kho máy dev (21/12) và đã lên máy chủ (22/12)** cho «Hoàng Cực Kinh Thế Thư Kim Thuyết» (Quan Vật Nội Thiên chương 1, 2, mở đầu chương 3, chương 12; 71 trang). Mã gộp qua PR #83; gói dữ liệu áp trên máy chủ có sao lưu (xem "Đưa lên máy chủ")
- **Liên quan:** [ADR-0004](0004-nang-cap-tri-thuc-ghim-nguon.md) (ghim nguồn) · [đúc kết đọc sâu](../design/doc-sau-vi-sao-nguoi-xua-doan-biet-duc-ket.md) · [hướng dẫn dịch](../design/DICH-LAI-TU-CHU-HAN-huong-dan.md)

## Bối cảnh

Bốn vòng đọc sâu (21/12) đối chiếu bản Việt của Hoàng Cực với nguyên văn chữ Hán và thấy bản Việt sai ở chính các câu
nêu nguyên lý: lời người soạn chê "chưa trọn" bị dịch thành lời dẫn, chữ hỏi 乌 thành "con quạ", 损益 thành tên người
"Tôn Ích", 未若 thành nghĩa ngược, 灵 thành "linh thiêng"; có trang máy tự chèn lời chú của nó. Nguyên nhân:

- Bản cũ dịch **từng dòng lẻ** của bản quét (`engine/yi_publishing/translator.py`, để dàn lại trang PDF), bằng máy tại
  chỗ `gemma`. Một câu cổ văn vắt qua hai dòng bị dịch thành hai mảnh rời.
- Ý trong kho (`atomic_questions`) được tách từ bản Việt ấy. Dấu ghim "nguyên văn" của ADR-0004 chỉ kiểm câu trích có
  nằm trong **bản Việt đang lưu** hay không, nên bản Việt sai thì ý vẫn mang dấu "nguyên văn".
- Bộ tách ý thời đó còn ép khung môn khác: câu hỏi của sách Hoàng Cực mang chữ "trong Bát Tự".

Nguyên văn chữ Hán có sẵn trong kho (kết quả quét MinerU), chỉ là chưa ai dùng làm nguồn dịch.

## Quyết định

1. **Dịch theo đoạn, từ chữ Hán.** `scripts/dich_lai_tu_chu_han.py` tách `*_content_list.json` về đúng trang thật
   (MinerU quét theo mẻ 122 trang, `page_idx` quay về 0 ở mỗi mẻ), bỏ đầu trang và số trang, nối câu bị cắt ngang
   trang, rồi ghép bản dịch với nguyên văn thành tệp song ngữ `pNNNN.json` (mỗi đoạn có `zh` và `vi`).
2. **Bản dịch phải qua cổng máy** trước khi vào kho: đủ số đoạn, không sót chữ Hán ngoài ngoặc, không có lời người
   dịch, xưng hô đúng giọng, tên riêng đúng bảng, độ dài hợp lý. Luật dịch và bảng lỗi đã gặp nằm ở
   [hướng dẫn dịch](../design/DICH-LAI-TU-CHU-HAN-huong-dan.md).
3. **Giữ cả ba lớp chữ.** Bảng mới `chunk_ban` giữ, theo lô: bản Việt cũ (`ban_viet_cu`), nguyên văn chữ Hán
   (`nguyen_van_han`), phân loại cũ. `chunks_v2.text` nhận bản Việt mới. Không xoá gì; khôi phục được theo lô
   (`scripts/nap_ban_dich_lai.py --khoi-phuc`).
4. **Ý cũ nghỉ, ý mới thay.** Ý trích từ bản dịch cũ của các trang ấy chuyển `founder_verified = -1` (mọi đường truy
   xuất đã loại -1), có ghi sổ `atom_ghim_ha_dau` để trả lại. Ý mới được tách lại từ bản Việt mới bằng bộ tách ý sẵn
   có (bản v2.2, đã bỏ lỗi ép khung môn), tự ghim lúc vào kho, vào ở mức "chờ duyệt" (`founder_verified = 0`).
5. **Phạm vi hẹp.** Chỉ các chương nêu nguyên lý. Phần còn lại của sách giữ bản cũ cho tới khi có quyết định khác.
6. **Ba lượt soát trước khi vào kho.** Cổng máy (hình thức) → người dịch chính đọc đối chiếu chữ Hán (nghĩa) → một lượt
   soát độc lập chỉ ghi chỗ ngờ. Mọi chỗ sửa ghi sổ `_soat.jsonl`. Chỗ các lớp chú trong sách đọc khác nhau thì giữ cả
   hai, không san cho giống nhau.
7. **Ý mới không tự được duyệt.** Câu trích do máy chép và máy kiểm được (ghim); câu hỏi do máy viết thì chưa. Ý mới
   nằm ở "chờ duyệt" cho tới khi qua bước phản biện (GĐ 4 của ADR-0004). Ý mới không có câu trích thì cho nghỉ ngay.

## Phương án đã cân nhắc

| Phương án | Vì sao không chọn |
|---|---|
| Dùng lại bộ dịch từng dòng trong kho với máy khác | Lỗi nằm ở đơn vị dịch (dòng lẻ), đổi máy không chữa được; chuỗi máy của nó (OpenRouter miễn phí, MiniMax-M2, DeepSeek) hôm nay đều không gọi được |
| `bilingual_book_maker` (công cụ mã mở dịch sách bằng LLM) | Hợp epub / txt; không giữ số trang của kho, không có cổng kiểm theo đoạn |
| Sửa tay từng câu sai trong bản cũ | Không biết hết chỗ sai nếu không đọc lại toàn bộ; ý trong kho vẫn dính câu cũ |
| Chỉ dịch lại, không đụng ý | Ý cũ sẽ trỏ toạ độ vào chữ mới và trích câu không còn trong trang |

**Chọn máy dịch (thử thật trên tr.111, 292, 293 ngày 21/12):**

| Máy | Kết quả |
|---|---|
| MiniMax-M2.7-highspeed + một lượt tự soát | 6–10 lỗi mỗi trang: tên người (Hàn Dũ → "Hàn Dụ", Lý Cao → "Lý Ngô"), 未若 dịch ngược, chèn "quan vật" vào chỗ động từ, gọi Thiệu Tử là "hắn" |
| MiniMax-M3 | Nghĩ rất dài (2–3,5 phút mỗi trang), vẫn sai tên, và dịch «我亦人也» thành "tao cũng là người" |
| DeepSeek, Gemini, máy tại chỗ | Khoá đã hỏng hoặc máy đang tắt |
| **Claude Sonnet (ba trợ lý dịch, mỗi trợ lý một dải trang; sau đó ba trợ lý khác soát độc lập)** | **Chọn.** Nâng cấp có chủ đích cho đúng 71 trang, theo lệ "thử rẻ trước, rẻ hỏng mới nâng" |

Việc tách ý (chép câu trả lời nguyên văn từ bản Việt, máy kiểm được bằng ghim) vẫn giao máy rẻ: MiniMax-M2.7-highspeed.

## Hệ quả

- Kho có thêm bảng `chunk_ban`. Lên máy chủ phải chép: các dòng `chunks_v2` đã đổi, `chunk_ban`, ý mới + phân loại mới,
  ghim của ý cũ và mới, sổ hạ dấu của lô, rồi áp lô (`ap_dung_lo`).
- Bảng điều khiển sẽ thấy số ý "đã bác" tăng đúng bằng số ý cũ cho nghỉ; lý do nằm trong sổ theo lô.
- Ý mới chưa có véc-tơ nhúng cho tới khi chạy `scripts/backfill_atom_embeddings.py` (cần máy nhúng đang bật); trong
  lúc đó vẫn tìm được bằng chỉ mục chữ.
- Bản dịch từng dòng dùng cho màn "Dịch sách" (`data/yi_publishing/translations/…`) **chưa** đổi: hai nơi tạm lệch nhau
  ở các trang này.
- Dấu ghim vẫn chỉ kiểm với bản Việt. Giờ đã có nguyên văn chữ Hán nằm cạnh từng trang, mở đường cho bước sau: kiểm
  ý với cả chữ Hán.

## Kết quả (kho trên máy dev, 21/12)

**Bản dịch.** 71 trang, 648 đoạn. Chữ Việt của 71 trang: 259.428 → 186.261 ký tự (bản cũ phình vì lặp đầu trang, dòng
chỉ phiên âm, và lời máy tự chú như "Lưu ý: … cần loại bỏ dòng hướng dẫn này"). Nguyên văn chữ Hán giữ kèm: 56.380 ký tự.

| Lượt soát | Ai làm | Kết quả |
|---|---|---|
| Cổng máy | `dich_lai_tu_chu_han.py --ghep` | 71 trang, 0 trang còn cờ |
| Đọc đối chiếu chữ Hán | Claude (phiên chính) | Đọc trọn mọi lời Thiệu Tử trong dải (ch.1 tiết 1–11, ch.2 tiết 1–5, ch.3 tiết 1–2, ch.12 tiết 1–15), danh sách câu bản cũ dịch sai, các đoạn người dịch tự báo ngờ, và trọn tr.75, 90, 91, 114, 115, 289, 292–294, 296. **Các trang còn lại chỉ được đọc trọn bởi lượt soát độc lập và cổng máy** |
| Soát độc lập | ba trợ lý Sonnet khác, chỉ ghi chỗ ngờ | Đọc đủ 71 trang; 1 chỗ sai chắc + 5 chỗ ngờ, đã xét và sửa cả 6; các bảng quẻ tr.91–93, 96–97, 281–283, 287–288 đã đối lại |

Tổng cộng 80 chỗ sửa có ghi sổ (`_soat.jsonl`), 106 dòng "ngờ bản quét" (chữ bản quét in sai, bản dịch đọc theo chữ đúng).
Lỗi nặng nhất do đọc đối chiếu bắt được, cổng máy không thấy: ba trang (tr.90–92) gộp «性之走» (loài chạy thuộc tính)
với «走之性» (tính của loài chạy) làm một.

**Phát hiện về câu gốc của Iron #8** (tr.114): 「所以谓之命者，处理性者也」. Ba nhà chú xưa in trong sách ngắt 处 | 理性,
"mệnh là cái đặt để lý và tính" (Thiệu Bá Ôn 「即理、性之所处」; Vương Thực 「若使之然，即处字意」; Lưu Tư Tổ
「命则处乎理性之赋受偏全」). Chỉ người soạn hiện đại ngắt 处理 | 性, "xử lý tính", và từ đó nói "chữ mệnh nên hiểu như
động từ". Cả hai cách đều cho mệnh là cái đang làm, nên ý "mệnh là động từ" đứng được; mấy chữ "việc XỬ LÝ tính" trong
lời Iron #8 thì theo người soạn hiện đại. Bản dịch giữ cả hai cách đọc, mỗi cách ở đúng lời người nói. Lời Iron #8 chưa
sửa: đó là luật của CEO.

**Kho ý** (lô `dich_lai_hc-20261221`, sao lưu `data/yi_wiki/wiki.sqlite3.bak-dichlai-20261221-225205`):

| | Trước | Sau |
|---|---|---|
| Ý còn sống của 71 trang | 1.070 (1.002 đã duyệt, 68 chờ duyệt), trích từ bản dịch cũ | 1.525 ý mới, đều "chờ duyệt" |
| Câu trích có nằm trong chữ trang mới | 37 / 1.070 ý cũ (18 nguyên văn, 19 gần đúng) | 1.460 nguyên văn + 40 gần đúng / 1.525 |
| Ý cũ | | 1.070 cho nghỉ, có sổ để trả lại |
| Toàn kho theo dấu duyệt (-1 / 0 / 1) | 2.883 / 5.310 / 59.310 | 3.973 / 6.767 / 58.308 |

- Tách ý bằng MiniMax-M2.7-highspeed: 142 lượt gọi, khoảng 1,3 triệu token, 71/71 trang xong. Trước đó, ở lượt diễn tập,
  2/3 trang hỏng vì máy đổi ngoặc cong trong câu trích thành ngoặc thẳng làm vỡ JSON; đã thêm lối chữa bằng
  `json_repair` (thư viện có sẵn trong kho) vào `engine/atomization/atomizer.py::parse_json`.
- 1.545 ý máy tách ra; 20 ý không có câu trích → cho nghỉ (sổ riêng `dich_lai_hc-20261221-loc`).
- Đọc mẫu 24 ý ngẫu nhiên: câu trích đều đúng chữ trang; câu hỏi có 1 ý gán nhầm người nói, 2 ý thêm chữ lặt vặt. Đọc
  trọn 30 ý về chữ mệnh ở tr.114–115: sửa tay 6 câu hỏi (gán lời người soạn hiện đại cho Thiệu Tử, đảo chiều "mệnh
  sinh từ lý và tính"). Sửa máy móc 13 chỗ máy viết "Quán Vật", "đỡm". Tất cả ghi ở `_soat_y.jsonl`. Vì vậy **không
  duyệt lô ý mới**: câu hỏi do máy viết còn lỗi, phải qua phản biện.
- Không còn ý sống nào của 71 trang mang "con quạ", "Tôn Ích", "linh thiêng", "trong Bát Tự".
- Sửa một lỗi có từ trước: `engine/hoang_cuc/cast.py::_related_atoms` là đường tra ý duy nhất phía người dùng không
  loại ý đã bác (`founder_verified = -1`); đã thêm điều kiện, có bài kiểm.

**Đã diễn tập:** nạp → khôi phục trên bản sao kho, dấu vân tay các dòng bị đụng trở về y như trước; áp gói lên bản sao
của kho trước khi nạp cho ra đúng trạng thái kho thật (chữ trang, ba lớp chữ, ý mới, ý cũ, phân loại, ghim, sổ, chỉ mục
tìm chữ); kiểm khô trên máy chủ (chỉ đọc): gói áp được, không vướng. Cổng kiểm tra: 182 tệp, 2.591 qua, 6 bỏ qua
(máy dev thiếu `fpdf2` + `redis`, như mọi lần).

## Đưa lên máy chủ (22/12)

CEO trả lời "Gộp" cho câu "gộp PR #83 rồi đưa bản dịch lên máy chủ chứ?".

- **Mã:** `main` tiến thẳng lên `f4791c56` (PR #83). Cổng kiểm tra và build ảnh trên GitHub xanh. Bước deploy tự động
  vẫn hỏng vì Tailscale trên máy chủ đang đăng xuất, nên đẩy tay từ máy Mac như lần PR #82 (lần chạy đầu đứt kết nối
  lúc đang kéo ảnh; chạy lại `deploy/remote_deploy.sh` là xong). Bốn container healthy, `/api/health` 200,
  `engine/hoang_cuc/cast.py` trong container có bộ lọc ý đã bác.
- **Gói dữ liệu:** chép script + gói vào container `yi-chronos` rồi chạy ở đó
  `python3 nap_ban_dich_lai.py --db <thư mục làm việc>/data/yi_wiki/wiki.sqlite3 --ap-goi _goi_dich_lai_hc-20261221.json`
  (kiểm khô trước, tự sao lưu, một giao dịch). Kết quả: 71 trang, 1.070 ý cũ nghỉ, 1.525 ý mới, 2.595 dấu ghim
  (20 dấu ghim của 20 ý rỗng đã cho nghỉ ở máy dev không mang sang).
- **Sao lưu trên máy chủ:** `/opt/yi-chronos/data/yi_wiki/wiki.sqlite3.bak-dichlai-20261222-070327`, đã mở ra kiểm:
  giữ đúng trạng thái trước khi áp (dấu duyệt -1 / 0 / 1 = 2.937 / 3.866 / 59.489, chưa có bảng `chunk_ban`).
- **Sau khi áp:** dấu duyệt toàn kho máy chủ = 4.007 / 5.323 / 58.487, `quick_check` ok. Đối chiếu máy dev ↔ máy chủ
  bằng cùng một script băm, chỉ đọc: chữ 71 trang (186.261 ký tự), ba lớp chữ trong `chunk_ban`, sổ 1.070 dòng,
  1.525 ý sống, 71 phân loại, số đếm ở chỉ mục tìm chữ đều khớp; 2.595 dấu ghim chung khớp từng cột.
- **Chạy thật trong container:** tìm «lấy vật xem vật» trả 8 ý, cả 8 thuộc lô mới, chữ trang là bản dịch mới;
  `_related_atoms` của Hoàng Cực chỉ trả ý mang dấu 0 hoặc 1.
- Ảnh trên máy chủ không cài `json_repair`, nên `parse_json` ở đó chạy như trước. Không ảnh hưởng: máy chủ không tách ý.
- Đã xoá script + gói khỏi thư mục tạm của máy chủ và của container.

## Còn nợ

1. ~~Đưa lên máy chủ~~: xong 22/12 (mục trên). Còn lại của việc này: bản sao lưu trên máy chủ (598 MB) giữ tới khi
   CEO cho dọn; Tailscale trên máy chủ vẫn đăng xuất nên lượt deploy tự động còn đỏ ở bước Deploy.
   Gói vẫn nằm ở `data/yi_publishing/dich_lai/hoang-cuc-kinh-the-kim-thuyet-thuong/_goi_dich_lai_hc-20261221.json`
   trên máy dev (không vào git).
2. **Phản biện 1.525 ý mới** rồi mới duyệt (GĐ 4 của ADR-0004). Tới lúc đó chúng vẫn truy xuất được; xếp hạng tìm ý
   không phụ thuộc dấu duyệt.
3. **Véc-tơ nhúng cho ý mới** (`scripts/backfill_atom_embeddings.py`, cần máy nhúng bật). Hiện tìm được qua chỉ mục chữ.
4. **Màn "Dịch sách"** vẫn dùng bản dịch từng dòng cũ ở các trang này (`data/yi_publishing/translations/…`).
5. **Phần còn lại của sách** (414 trang trong kho, gồm Nội Thiên chương 3–11) vẫn là bản cũ: 6.057 ý còn sống, trong đó
   5.466 ý mang dấu "đã duyệt" dù trích từ bản dịch cũ.
6. **Bảng số bản quét hỏng** (tr.92, 104–105, 273, 282): dịch theo bảng dựng lại. 22/12 đã đọc lại 5 trang này bằng
   Document AI và Vision (lệnh `oz-gg`) và xem ảnh quét hai chỗ: chữ 虫 ở ô giữa Thăng và Tỉnh (tr.92) và các dãy số
   thiếu 万 (tr.104: 噬嗑 一五五五千二百, 离 一十二九千二百, 丰 一百五十五千二百) là **sách in vậy**; ba máy đọc đều ra
   như nhau. Chỗ sai nằm ở bản in, nên bảng dựng lại theo phương đồ Tiên Thiên và theo phép nhân của hệ số vẫn là
   căn cứ. Chưa xem ảnh: tr.105, 273, 282. 8 ý hỏi về bảng tr.92 không ghim được, đang để "chờ duyệt".
7. **Lời Iron #8** (xem phát hiện ở trên): CEO quyết có sửa mấy chữ "việc XỬ LÝ tính" hay không.
8. Dấu `-1` nay mang hai nghĩa ("CEO bác" và "nghỉ vì trích từ bản dịch cũ"); phân biệt bằng sổ theo lô. Bàn Duyệt
   Atoms sẽ thấy số "đã bác" tăng 1.090.
9. `Atomizer._default_model_for` và `engine/yi_publishing/translator.py` vẫn trỏ máy `MiniMax-M2` đã chết.

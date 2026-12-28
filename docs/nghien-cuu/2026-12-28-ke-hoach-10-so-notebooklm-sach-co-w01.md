# Kế Hoạch Lô 10 Sổ Sách Cổ `yi-chronos` (`ORD-2026-12-28-YI-CORPUS-W01`) Trên Xưởng `oz/oz-notebooklm`

**Ngày:** 2026-12-28 · **Kho đích:** `ozvietnam/yi-chronos` (`PUBLIC`) & `oz/oz-notebooklm` (Trạm `5060`) · **Giấy phép nguồn:** `PUBLIC-DOMAIN-ONLY`

## Thẻ quyết định
- **Câu hỏi:** Nhân rộng công thức *Trích Thiên Tủy* (Từ điển 4 cột + Thẻ 4 tầng) ra toàn bộ kho sách cổ sạch bản quyền của `yi-chronos` bằng Xưởng 10 cửa sổ `oz/oz-notebooklm` như thế nào?
- **Khuyến nghị:** Phát đơn `ORD-2026-12-28-YI-CORPUS-W01` (`9` trụ cột + `1` hội đồng đối chiếu đồng danh) chỉ nạp `25` URL Hán cổ `zh.wikisource.org` sạch bản quyền, kèm cổng `Cross-School Homonym Guard`.
- **Chi phí/tháng:** `0đ` token biên (chạy Xưởng 10 cửa sổ trên Trạm `5060`, chia `2` làn chống `429`: `T1..T5` rồi `T6..T10`).
- **Giấy phép:** `PUBLIC-DOMAIN-ONLY` (`ZONE_A`: `20/47` đầu sách; khóa cứng `27/47` đầu sách hiện đại `ZONE_B` & `CC-BY-NC` `ZONE_C`).
- **Rủi ro chính:** Trùng mặt chữ Hán khác nghĩa giữa các phái (`體用`, `旬空`, `化忌/忌神`) và link 404 Wikisource; chặn bằng lọc `schoolTag` + `validateCrossSchoolHomonymDisambiguation` + tiền kiểm URL.
- **Kit/tệp áp dụng:** `src/core/yi-classical-corpus-wave-kit.mjs`, `data/pilots/yi-corpus-w01-order-and-homonym-seeds.json`, `tests/yi-classical-corpus-wave-kit.test.mjs`.
- **Trạng thái kiểm chứng:** `FACT 25/25` URL `zh.wikisource.org` trả `HTTP 200`; `14/14` hạt giống ghim `NGUYEN_VAN`; `4/4` bài kiểm `yi-classical-corpus-wave-kit.test.mjs` đạt.

## 1. Phân Vùng Bản Quyền 3 Vành Đai (`47` Đầu Sách Thư Viện `yi-chronos`)

| Vành đai | Quy tắc pháp lý & kỹ thuật | Số lượng | Ví dụ tiêu biểu |
| :--- | :--- | :---: | :--- |
| **`ZONE_A_PUBLIC_DOMAIN`** *(Cho phép nạp URL gốc & trích dẫn thu xu)* | Cổ tịch Hán văn trước thế kỷ 20, tác giả mất `> 50` năm (Điều 27 Luật SHTT VN: Ngô Tất Tố mất `1954`), sách tiếng Anh trước `1931`. **Riêng khi nạp Google NotebookLM chỉ dùng nguyên bản Hán cổ `zh.wikisource.org`, không tải bản dịch tiếng Việt hiện đại.** | **`20`** | `tuvidauso-zh`, `trich-thien-tuy-lop-chu`, `tang-san-boc-dich`, `boc-phe-chinh-tong`, `kinh-dich-tron-bo-ngo-tat-to`, `tu-thu-binh-giai`, `tam-thien-dich-so`, `hoang-lich`, `ki-mon-don-giap` |
| **`ZONE_B_MODERN_COPYRIGHTED`** *(Khóa fail-closed: `0` tải lên Google, `0` trích nguyên văn)* | Tác giả thế kỷ 20–21 còn bảo hộ `50` năm sau khi mất hoặc bản chưa xác minh rõ tác giả/bản quyền (`tu-jie-*` đồ giải hiện đại, `dao-tang-tu-vi-dau-so`). | **`27`** | Thiệu Vĩ Hoa, Vương Đình Chi (Trung Châu phái), Nguyễn Duy Cần (`1998`), Thiên Lương, Vũ Tài Lục, Hoàng Tuấn, Lê Văn Sửu, `tu-jie-*` |
| **`ZONE_C_NC_OR_RESTRICTED`** *(Khóa fail-closed)* | Dữ liệu mang nhãn `CC-BY-NC`, `CC-BY-ND`, `AGPL`, `GPL`, `SSPL`. | *(ngoài kệ 47)* | `tu_vi_tianji` (`work_id=18`, `CC-BY-NC`) |

## 2. Thiết Kế Lô `ORD-2026-12-28-YI-CORPUS-W01` (`10` Cửa Sổ Trạm `5060`)

- **Luật chống nghẽn `Anti-429`:** Với `1` tài khoản Google, chạy tối đa `5` cửa sổ nạp nguồn cùng lúc (`Làn 1: T1..T5`, `Làn 2: T6..T10`).
- **Tất cả `searchQueries: []`:** Chỉ nạp đúng `25` URL `zh.wikisource.org` đã tiền kiểm `HTTP 200`, loại sạch bẫy `404` (`紫微斗數全書/卷四`, `梅花易數/卷四..卷五`, `子平真詮`, `增刪卜易/27..30`).

| Cụm | Sổ (`T1..T10`) | Tác phẩm gốc (`PUBLIC-DOMAIN`) | URL `HTTP 200` | Đầu ra bắt buộc |
| :--- | :--- | :--- | :---: | :--- |
| **Cụm 1 — Tử Vi** | `T1` Từ điển 4 cột · `T2` Quy luật · `T3` Chuyển hóa 4 tầng | *Tử Vi Đẩu Số Toàn Thư* (`紫微斗數全書` `/全覽`, `/卷一..卷三`) | **`4`** | `30` mục `tu-vi-*` + `15` quy luật + `12` thẻ 2026 |
| **Cụm 2 — Dịch & Mai Hoa** | `T4` Từ điển 4 cột · `T5` Thể–Dụng & biến hóa · `T6` Chuyển hóa 4 tầng | *Mai Hoa Dịch Số* (`/卷一..卷三`) & *Chu Dịch* (`/繫辭上..下`, `/說卦`, `/彖`, `/大象`, `/文言`, `/雜卦`) | **`10`** | `30` mục `chu-dich-*`/`mai-hoa-*` + quy luật + `12` thẻ 2026 |
| **Cụm 3 — Lục Hào & Bát Tự** | `T7` Từ điển 4 cột · `T8` Lục Hào & cách cục · `T9` Chuyển hóa 4 tầng | *Tăng San Bốc Dịch* (gốc + `/6..10`, `/22`, `/24..26`) & *Uyên Hải Tử Bình* (gốc) | **`11`** | `30` mục `luc-hao-*`/`bat-tu-*` + quy luật + `12` thẻ 2026 |
| **Hội đồng Tổng hợp** | **`T10`** `HoiDong DoiChieu DongDanh DaPhai` | Giao thoa `6` URL cốt lõi của `3` cụm trên | *(tái dùng)* | Bảng khóa ranh giới `5` cặp đồng danh dị nghĩa đa phái |

## 3. Cổng Chống Lẫn Nghĩa Liên Trường Phái & `14` Hạt Giống Vàng `NGUYEN_VAN`

- **Quy tắc bắt buộc:** Tiền tố `id` theo môn (`tu-vi-`, `mai-hoa-`, `chu-dich-`, `luc-hao-`, `bat-tu-`), `schoolTags` tách biệt, `vietGiaiNghia.falseFriendVi >= 25` ký tự ghi rõ phân biệt liên phái; hàm `resolveLexiconForClassicalPassageWithSchool(passage, entries, { schoolTag })` lọc chặt theo môn trước khi tiêm vào lời nhắc.
- **`14` hạt giống đã ghim tọa độ `NGUYEN_VAN`:** `5` Tử Vi (`得垣`, `制伏`, `倒限`, `化忌`, `旬空`), `2` Mai Hoa (`體用`, `體生用`), `2` Chu Dịch (`悔吝`, `无咎`), `3` Lục Hào (`忌神`, `化克`, `旬空`), `2` Bát Tự (`體用`, `四墓`) — tạo sẵn `2` cặp trùng khít mặt chữ Hán (`體用`: Mai Hoa vs Bát Tự; `旬空`: Lục Hào vs Tử Vi -> `6` nhóm khóa `trad`/`simp`/`vi`).
- **Kiểm chứng:** `SQLite FTS5 unicode61` truy đúng tách biệt từng cặp; khi lọc `schoolTag: "mai_hoa"` trên `"体用比和，旬空不空"`, hệ thống chỉ trả đúng `mai-hoa-the-dung`.

## 4. Lộ Trình Nối Tiếp Sau `W01`

- **`W02`:** *Bốc Phệ Chính Tông*, *Hoàng Cực Kinh Thế*, *Kinh Dịch* (đối chiếu 64 quẻ & hào từ bản Ngô Tất Tố mất `1954` qua nguồn Hán cổ gốc).
- **`W03`:** *Tứ Thư Bình Giải* (bản gốc *Tứ Thư*), *Thiết Bản Thần Số* (cổ bản), *Tam Thiên Dịch Số*.

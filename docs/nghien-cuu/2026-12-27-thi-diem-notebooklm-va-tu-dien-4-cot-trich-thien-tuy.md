# Thí Điểm Chuyên Sâu Gemini Notebook Trên «Trích Thiên Tủy Bình Chú» & Cuốn Từ Điển 4 Cột «Hán Cổ — Hán Thường — Việt — Việt Giải Nghĩa»

**Ngày:** 2026-12-27 · **Kho đích:** `ozvietnam/yi-chronos` (`PUBLIC`) · **Giấy phép nguồn:** `100% PUBLIC-DOMAIN`

## Thẻ quyết định
- **Câu hỏi:** Thí điểm chuyên sâu `3` sổ Gemini Notebook trên `Trích Thiên Tủy` và dựng **Từ điển 4 cột** (`Hán cổ — Hán thường — Việt — Việt giải nghĩa`) cho `ozvietnam/yi-chronos` có khả thi?
- **Khuyến nghị:** Dùng `3` sổ Gemini Notebook qua `Trang web` Wikisource + `Văn bản đã sao chép` kết hợp Từ điển 4 cột lắp Tầng 2 trước `MechanismIR` và cổng ghim nguyên văn `0-LLM`.
- **Chi phí:** `0đ` API token biên (chạy trên phiên trình duyệt đã đăng nhập; `FTS5` lai CJK+Việt `< 2 ms`, không cần C extension).
- **Giấy phép:** `PUBLIC-DOMAIN` sạch (`0` `PyMuPDF AGPL`, `0` `CC-BY-NC`, `0` PII).
- **Rủi ro chính:** Chậm nếu gõ thủ công; khắc phục bằng cổng `pinQuoteAgainstPages` phân tách `NGUYEN_VAN`/`DUC_KET`/`TU_CHOI_AO_GIAC` và tránh `setInputFiles` lên `*.google.com`.
- **Kit/tệp áp dụng:** `src/core/yi-classical-lexicon-and-pinning.mjs`, `data/pilots/yi-trich-thien-tuy-tu-dien-4-cot.json` (`32` mục), `data/pilots/yi-trich-thien-tuy-4-tang-cards.json` (`12` thẻ).
- **Trạng thái kiểm chứng:** `FACT` — `3/3` sổ Gemini Notebook host-verified + `1` `Bản đồ tư duy`; `32/32` mục từ & `12/12` thẻ ghim `NGUYEN_VAN`; `SQLite FTS5` tra trúng `4` đường.

## 1. Kết Quả Thí Điểm 3 Sổ Gemini Notebook (Host-Verified)

| Sổ | URL thật | Nguồn hoạt động (`3/3`) | Sản phẩm thu được |
|---|---|---|---|
| **T1 — Từ điển 4 cột** | [Sổ T1](https://notebook.google.com/notebook/579a890c-6f05-4fa0-8f58-ec59ba0644ed) | Wikisource *滴天髓闡微* + `ref_t1_han_va_khuon.txt` + `ref_t1_viet_khai_niem.txt` | `20` thuật ngữ gốc kèm bẫy đồng hình cổ–kim, mở rộng & ghim chuẩn thành **`32` mục từ `NGUYEN_VAN`** |
| **T2 — Nguyên lý & Lá yếu `<40%`** | [Sổ T2](https://notebook.google.com/notebook/b928e0bb-81f8-4b2a-a391-1e44fe2d867b) | Wikisource *滴天髓闡微* + `ref_t2_suy_vuong_thong_quan.txt` + `ref_t2_tong_hoa_chien_cuc.txt` | Bóc tách **`3` phân hệ `Y1/Y2/Y3`** giải thích vì sao gộp chung `<40%` thành ngang tung đồng xu |
| **T3 — Chuyển hóa 4 tầng & Phản biện** | [Sổ T3](https://notebook.google.com/notebook/2aa711e8-7f3e-46f1-a979-bed3d3b4bea0) | Wikisource *滴天髓闡微* + `ref_t3_luc_than_nu_menh_tai_duc.txt` + `ref_t3_tinh_tinh_xuat_than_tue_van.txt` | `6` mệnh đề cổ–kim + **`1` Bản đồ tư duy Studio** (`Tử Vi Sơ Đồ`), mở rộng thành **`12` thẻ kiểm toán chéo** |

## 2. Phát Hiện Thực Chứng Trên `386` Lời Bình *Trích Thiên Tủy Xiển Vi*
- **`134/386` câu (`34,7%`)** chứa từ cổ bẫy đồng hình cát–hung (`不禄`, `寿`, `亡`, `刑耗`, `破`, `败` — `125` hung / `9` cát).
- **`44`** câu *Bệnh–Dược / Chế–Tiết* (`20` cát / `24` hung), **`23`** câu *Thông quan / Lưu thông* (`12` cát / `11` hung), **`21`** câu *Thông căn / Vô căn* (`5` cát / `16` hung), **`17`** câu *Tòng nhược / Thuận thế* (`13` cát / `4` hung).
- **Lời giải cho khoảng trống `ADR-0042` (`lá yếu <40%`):**
  1. **`Y1` (Nhược nhưng hữu căn):** *Càn đa bất như căn trọng* (`干多不如根重`) — cần giữ rễ, cấm máy móc cầu hình xung khai khố làm gãy gốc.
  2. **`Y2` (Nhược cực vô căn — Chân tòng):** *Suy chi cực giả bất khả ích, ích chi phản hại* (`衰之极者不可益，益之反害`) — phải thuận dòng, bơm thêm trợ lực sẽ kích phản lực.
  3. **`Y3` (Nhược do xung chiến / kẹt khí):** *Hữu bệnh phương vi quý* (`有病方为贵`) và *Nhi năng cứu mẫu* (`兒能救母`) — mở cầu nối *Thông quan* hoặc gỡ điểm nghẽn *Bệnh dược* thay vì bồi thêm lực mù quáng.

## 3. Tài Sản Đã Đóng Gói & Kiểm Chứng
- **Động cơ `0-dep` (kho tham chiếu `oz-deep-research`):** `src/core/yi-classical-lexicon-and-pinning.mjs` (`validateFourColumnLexiconEntry`, `buildFourColumnLexiconFtsRow`, `resolveLexiconForClassicalPassage`, `pinQuoteAgainstPages`, `buildYiNotebookLmBookOrder`).
- **Dữ liệu đã ghim nguyên văn `100%` (kèm ngay trong PR này):**
  - `docs/nghien-cuu/du-lieu-thi-diem/trich-thien-tuy-tu-dien-4-cot.json`: **`32/32`** mục từ `NGUYEN_VAN` đủ 4 cột (`hanCo`, `hanThuong + modernFalseFriendZh`, `viet`, `vietGiaiNghia + falseFriendVi + modernMechanismBridgeVi`).
  - `docs/nghien-cuu/du-lieu-thi-diem/trich-thien-tuy-4-tang-cards.json`: **`12/12`** thẻ `NGUYEN_VAN` đạt `verifyIsomorphicModernization` khác họ mô hình (`google-notebooklm-gemini` vs `anthropic-claude-auditor`), phủ đủ `6` miền đời sống năm 2026 (`2` thẻ/miền) và cả `3` phân hệ `Y1/Y2/Y3`.
- **Lưu ý liên kết sổ:** 3 đường dẫn `notebook.google.com/notebook/...` là sổ phiên thí điểm nội bộ (cần tài khoản Google được cấp quyền mới xem trực tiếp); toàn bộ nội dung kiểm chứng đã được ghim nguyên văn trong 2 tệp JSON trên.

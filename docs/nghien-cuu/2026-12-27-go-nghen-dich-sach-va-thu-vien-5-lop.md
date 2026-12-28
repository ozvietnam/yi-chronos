# Gỡ Nghẽn Dịch Sách & Thư Viện Trên `kinhdich.online` — Kết Quả 1 Vòng Thử Nghiệm Thực Chiến & Công Thức 6 Bước Cho Dev Chính

**Ngày:** 2026-12-27 · **Kho đích:** `ozvietnam/yi-chronos` (`PUBLIC`) · **Dữ liệu kiểm chứng:** Trực tiếp từ `https://kinhdich.online` (`100% PUBLIC-DOMAIN`, `0` PII)

## Thẻ quyết định
- **Câu hỏi:** Vì sao phần Dịch sách & Thư viện trên `kinhdich.online` còn kém và lộn xộn, cách gỡ dứt điểm qua `1` vòng thử nghiệm thật là gì?
- **Khuyến nghị:** Chuyển từ dòng vật lý OCR + `5` kho sách rời sang **Bàn Đọc Sách 5 Lớp** (nối câu cổ văn, tách Hán-Việt/Dịch nghĩa, gắn Từ điển 4 cột) + **1 Danh mục chủ (`7` môn × `4` nấc)**.
- **Chi phí:** `0đ` thư viện ngoài (`Node 22+ 0-dep`); tận dụng `lop_chu` sạch, `_sua_han.jsonl` sẵn có và xưởng `3` sổ Gemini Notebook (`0đ` API token biên).
- **Giấy phép:** `PUBLIC-DOMAIN` sạch (`0` `PyMuPDF AGPL`, `0` `CC-BY-NC`, `0` dữ liệu riêng).
- **Rủi ro chính:** Đẩy nhầm phiên âm Hán-Việt hoặc OCR cũ đè nguồn sạch; khóa cứng bằng `TRANSLITERATION_POSING_AS_TRANSLATION` (`>= 70%`) và quy tắc ưu tiên `lop_chu > markitdown > ocr+gemma`.
- **Kit/tệp áp dụng:** `docs/nghien-cuu/du-lieu-thi-diem/vong-thu-go-nghen-dich-sach-thu-vien.json`, `docs/nghien-cuu/du-lieu-thi-diem/trich-thien-tuy-tu-dien-4-cot-full.json` (`93` mục từ; mã tham chiếu `src/core/yi-library-and-book-translation-kit.mjs`).
- **Trạng thái kiểm chứng:** `FACT` — `4/4` đoạn 5 lớp đạt, `93/93` mục từ `NGUYEN_VAN`; bắt lỗi `overlap=100%` tr.21; khâu `40` câu; tách `95` chương; dọn `50 -> 44` sách (`0` `"Khác"`).

## 1. Bảy (07) Điểm Nghẽn Bắt Sống Trên Live Site (`27/12/2026`)
1. **Cắt câu giữa từ theo dòng vật lý PDF (`MinerU block.lines`):** Trên `/api/yi-publishing/pages/tuvidauso-zh/21`, chữ `定局` bị chặt thành `"số phân định"` / `"Cục."`, `片火焚天马` thành `"Phiến"` / `"Hỏa phần thiên mã"`, `魁钺` thành `"khôi"` / `"Việt"`.
2. **Phiên âm Hán-Việt thô đội lốt bản dịch tiếng Việt & lặp lời bình:** Cổng mới đo trực tiếp trên trang 21 cho **`transliterationOverlap = 1.0` (`100%`)**; lời bình `text_vi_luangiai` dán trùng qua 2 dòng liên tiếp; cả giá bìa cũng bị dịch ngô nghê (`"Toàn bộ định giá: 188,00 nguyên"`).
3. **Lọt mảnh test & đứt mạch `dich_lai/`:** `/api/yi-publishing/books` live chỉ có `3` mục (`q3-first5`, `q3-pages6-15`, `tuvidauso-zh` báo `7.100/6.984` dòng `>100%`), trong khi `635` tệp hiệu đính chữ Hán (`_sua_han.jsonl`) chưa nối lên màn hình đọc.
4. **Chỉ có bàn sửa tọa độ OCR cho thợ (`PublishingWorkspace.vue` `2.548` dòng, nút tím AI):** Người đọc chưa có **Bàn Đọc Sách 5 Lớp**.
5. **`5` kho sách rời không chung Danh mục chủ:** Live `restored-books` có `46` cuốn, **`13` cuốn bị rơi vào `"Khác"`** tên không dấu (`12 Con Giap...`, `Kinh Dich Tron Bo...`) kèm `3` bản tóm tắt tiếng Anh `1–2` trang (`balliett`, `campbell`, `cheiro`).
6. **Bản OCR `gemma-4-e4b` hỏng đè bản `lop_chu` sạch:** `restored-books/trich-thien-tuy-binh-chu-nham-thiet-tieu` mất nửa mục lục & sai chữ (`"Can chỉ"`, `"Quan Sắt"`), dù `doc_gg` đã có `lop_chu` sạch `100%`.
7. **Cắt mù mỗi `20.000` ký tự (`CHUNK_SIZE = 20000` trong `RestoredLibrary.vue`):** Chém đứt đôi câu và bảng biểu thay vì chia theo Chương/Tiết thật.

## 2. Kết Quả Chạy Thật 1 Vòng Đầu–Cuối & Công Thức 6 Bước Cho Dev Chính (`oz/yi-chronos`)
- **Khâu câu + hiệu đính (`reflowOcrLinesToSemanticPassages`):** `4` vùng `tuvidauso-zh` tr.21 -> `40` câu hoàn chỉnh theo `。！？；`, giữ nguyên `sourceLineIds` đối chiếu bbox ảnh quét.
- **Chặn phiên âm đội lốt bản dịch (`validateFiveLayerReaderPassage`):** Bắt dính mẫu live (`TRANSLITERATION_POSING_AS_TRANSLATION`, `overlap: 1.0`); `4/4` đoạn mẫu 5 lớp (`tvtt-p21-01/02`, `ttt-p08-03`, `ttt-p11-04`) đạt chuẩn `isPaidReading: true`.
- **Dọn kệ Thư viện thống nhất (`curateUnifiedLibraryCatalog`):** `50` mục thô -> **`44` sách sạch trên kệ chính (`0` cuốn rơi vào `"Khác"`)** + **`3` tham khảo ngoài môn tiếng Anh** + **`3` bản nháp/OCR cũ đã ẩn** + **`1` tiến độ `>100%` đã kẹp `<=100%`**.
- **Tách chương thật (`splitBookIntoChapterSections`):** *Trích Thiên Tủy* (`lop_chu`) tách được **`95` mục chương/tiết** thay cho cắt mù `20.000` ký tự.
- **Quy trình 6 bước chuẩn cho `98` cuốn còn lại:** (1) Chọn nguồn sạch (`lop_chu > markitdown > ocr+gemma`) & lọc SPDX; (2) Khâu câu + lọc rác + áp `_sua_han.jsonl`; (3) Dựng **Từ điển 4 cột** qua `3` sổ Gemini Notebook + ghim `NGUYEN_VAN`; (4) Dựng **Bàn đọc 5 lớp**; (5) Cổng máy chặn phiên âm/cụt câu/đoán vận; (6) Bày kệ **`7` môn × `4` nấc trưởng thành** cắt theo Chương thật.

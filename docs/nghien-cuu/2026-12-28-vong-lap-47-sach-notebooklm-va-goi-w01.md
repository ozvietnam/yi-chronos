# Vòng Lặp 47 Sách × Google NotebookLM & Gói Dữ Liệu Sạch `W01` (`PUBLIC-DOMAIN`)

> **Ngày cập nhật:** `2026-12-28`  
> **Nguồn kiểm chứng:** `ozvietnam/oz-deep-research` `PR #133` (`3bf5ab5`) + `3` sổ Google NotebookLM sống (`16` nguồn `zh.wikisource.org`).  
> **Mục tiêu:** Theo dõi toàn bộ **`47/47`** đầu sách trong thư viện (`0` sách bỏ sót) với **3 rãnh bản quyền chặt** và đẩy cuốn chiếu **`W00 -> W01 -> W02 -> W03 -> W04`**.

## 1. Tài Sản Sạch Đã Sẵn Sàng Tích Hợp (`du-lieu-thi-diem/`)
- `yi-corpus-w01-lexicon-4-cot.json`: **`90/90`** mục Từ điển 4 cột `NGUYEN_VAN` (`30 tu_vi, 13 mai_hoa, 17 chu_dich, 18 luc_hao, 12 bat_tu`), `9` nhóm đồng danh đa phái, qua kiểm định `validateFourColumnLexiconEntry({ isPaidReading: true })`.
- `yi-corpus-w01-nguyen-ly-va-dong-danh.json`: **`45/45`** quy luật nhân quả + ngoại lệ `NGUYEN_VAN` (`15+15+15`) và **`5/5`** cặp phân giới đồng danh liên trường phái.
- `yi-corpus-w01-4-tang-cards.json`: **`36/36`** thẻ chuyển hóa đẳng cấu 4 tầng năm 2026 (đủ `6/6` miền đời sống). *Lưu ý:* ghi trung thực `crossFamilyPendingExternalJudge: true` để đội đánh giá chéo họ mô hình khác ngoài Google trước khi bật tính năng trả phí.
- `yi-corpus-w01-notebooks-manifest.json`: bảng kiểm `25/25` trang `zh.wikisource.org` (`HTTP 200`, `450.068` ký tự Hán cổ) + `3` sổ Google NotebookLM sống:
  - `W01-N1` (*Tử Vi Đẩu Số Toàn Thư*, `4` nguồn): https://notebook.google.com/notebook/10e65d8e-5c83-4a98-a709-8a1ef3611d08
  - `W01-N2` (*Chu Dịch & Mai Hoa*, `6` nguồn): https://notebook.google.com/notebook/afca7d23-a26f-4d55-a855-ccb84a123994
  - `W01-N3` (*Tăng San Bốc Dịch & Uyên Hải*, `6` nguồn): https://notebook.google.com/notebook/075a0e10-a888-475e-a8f0-d68e2d33bff3
- `yi-library-wave-queue.json`: sổ hàng đợi vòng lặp cuốn chiếu trọn **`47/47`** đầu sách (`W00` & `W01` `DONE`, `W02` `DISPATCHED`, `W03..W04` `QUEUED`).

## 2. Phân Vùng Bản Quyền 47/47 Sách
- **`TRACK_A1_DIRECT_PD` (`5` sách):** `trich-thien-tuy-lop-chu`, `tuvidauso-zh`, `kinh-dich-tron-bo-ngo-tat-to` (Ngô Tất Tố mất 1954), `balliett-philosophy-of-numbers` (1908), `cheiro-book-of-numbers` (1926).
- **`TRACK_A2_CANONICAL_CHINESE_SUBSTITUTE` (`14` sách):** Khóa tải PDF tiếng Việt hiện đại (`allowLocalBookUpload: false`), thay bằng nguyên bản Hán cổ sạch bản quyền trên `zh.wikisource.org` (`HTTP 200`).
- **`TRACK_B_LOCKED_OR_DEFERRED` (`28` sách):** `1` sách *Florence Campbell* (1931) khóa chờ **`2027-01-01`**; `27` sách hiện đại khóa bản quyền, hưởng lợi gián tiếp qua Từ điển 4 cột & `MechanismIR`.

## 3. Lũy Kế Đã Tích Sản (`W00 + W01`)
- **`183`** mục Từ điển 4 cột `NGUYEN_VAN` (`93` *Trích Thiên Tủy* + `90` `W01`).
- **`45`** quy luật nhân quả + ngoại lệ `NGUYEN_VAN`.
- **`48`** thẻ chuyển hóa 4 tầng năm 2026 (`12` + `36`).
- **`6`** sổ Google NotebookLM sống (`3` sổ `W00` + `3` sổ `W01`).

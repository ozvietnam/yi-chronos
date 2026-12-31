# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2026-12-31 trưa (`origin/main` @ `237e583b4`) · **Live `https://kinhdich.online`** đã lên **`7b3d8acd5`** (`/assets/index-COjUBhU8.js`, healthy, `oz-kiem-dinh` đã **ĐẠT & ĐÓNG `Ca 304b/c/d` & `#729`**, `24/24` Desktop + Mobile).

## Vừa hoàn tất (`#724–#766`)
- **Live `7b3d8acd5`:** `health=200`, `overview=200`, `105` sách/`62` PD, `thiet-ban/stats` sạch `mineru/qwen`, `kao-khac` sạch `ADR-0002`/`(hien)`, *Darwin* `423.898 B`, `429` thân thiện Liên Hoa & khử lặp `Cục` Trang Hội Tụ. Đã gửi `[NO-ACK]` mời tái kiểm `Ca 304b/c/d`.
- **Thư viện & Docker:** `113` thư mục sách (`114` gồm `by-school/`), `68` manifest `PUBLIC-DOMAIN`, **`42` PDF** (`26` nhúng Docker `19,76 MB`, `#756`), `EXPECTED_FILES = 317` (Wave 16–17 & 19).
- **CI & vá lỗi:** sửa `8/8` lỗi collection `scipy` (`#745`, `#752`), 3 ngưỡng A4 (`#741`), Việt hóa Bắc phái (`#753`), gợi ý La bàn 24 Sơn (`#757`), Ward 2018 SVG (`#764`), f-string `hoa_giai.py` (`#766`), Chuyên khảo Bát Tự `17–21` (`#727`, `#750`, `#751`, `#761`, `#765`), *Lục Nhâm* (`#754`), *Quan Vật* (`#755`), *Tham Đồng Khế* (`#760`), *Thái Huyền* (`#762`), vá `#748`/`#749`/`#751` (`#763`).

## Hàng đợi PR đang mở
- **Đã `ĐẠT` chờ CI xanh để gộp:** `#767` (thực chứng Galton/Ward), `#768` (`/api/yi-diep-sequence` `HTTP 422`), `#769` (Việt hóa `lien_cung`/`trong_cung`/`validate`), `#770` (regex bullet 6 script), `#772` (*Tiềm Hư* `11` tr.), `#723 V5` (Wave 18 → `EXPECTED_FILES = 318`).
- **Đang kiểm toán:** `#758 V6` (`Ca 304e`), `#773` (*Kinh Thị*), `#774` (lưu ý `BatTuPanel`), `#775` (`ThanSoPanel` `429`).
- **Đang chặn gộp (`CHƯA ĐẠT`):** `#736` (vẫn giữ `"Menlo"` ở `publish_bat_tu_thuc_chung_pdf.py:77`), `#759` (thiếu errata `#743`/`#747`).

## Nợ tồn đọng trên `main` (đã gộp sớm trước khi sửa)
- **`#715`/`#742`:** *Tử Vi Thực Chứng v2.0.pdf* còn `snake_case`/mã nội bộ & 1 ca bullet dẹt chuyên khảo `58`.
- **`#743`:** *Charles Bell 1844* sai số `Essay` `3/8` chương & Ch.4 cắt đầu câu.
- **`#747`:** *Pocket Lavater 1817* Ch.2–5 là trích đoạn `--HERDER.` trong `PREFACE.` (không phải Lavater).
- **`#754`:** *Lục Nhâm Chỉ Nam & Đại Toàn* thiếu nhãn `20/36`, sai Ngũ Hợp tr.24 & từ tiếng Anh/pinyin sót.

## Bước tiếp theo
1. Gộp `#767`, `#768`, `#769`, `#770`, `#772`, `#723 V5`, `#758 V6`, `#775` khi kiểm toán `ĐẠT` & CI xanh.
2. Vá `ThanSoPanel.vue` `429` thân thiện & nâng cấp Bàn duyệt Atoms (`api/atomization.py` + `AtomVerifyPanel.vue` bỏ tím AI).
3. Xử lý/theo dõi 3 nhánh bị chặn (`#736`, `#754`, `#759`) và mở PR trả nợ `#715`, `#743`, `#747`.

# 📍 Đang làm gì ngay bây giờ

> "Bàn giao ca" ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu nguyên văn tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2026-12-29 (sáng) · `origin/main @ 935ad658f` · `0` PR mở trước nhánh này.

## Vừa hoàn tất (đã gộp `main`)
- **Tháp Đồng Nguyên 12 Tầng × Vòng 12 Góc (`#161..#168`, `DA_DO`, [ADR-0048](decisions/0048-thap-12-tang-vong-12-goc-va-cam-viet-tay-tung-sach.md)):**
  - `5/5` gói `W-STRATA-01..05` (`#163..#167`) + Mũi Khoan Kim Cương (`#162`) + `W05` (*Nội Kinh — Tố Vấn*, *Tuân Tử*, *Băng Giám*, `28/28` từ điển kèm full `sha256`, `7` hạt giống nền, khóa `"tu_vi"`) (`#168`).
  - `strata12_ratchet --strict`: **`packs=9 | diamond=114/114 (100%) | cards=197 | schools=12/12`**.
- **Dịch sách, Thư viện & Mỹ thuật Sơn Mài (`#147..#159`):** hành trình 3 nấc (`Free → 19 xu → 99 xu + PDF`, `ADR-0047`), thuần Việt, bàn đọc 5 lớp, `corpus_waves.py` (`W01..W04`), `pdf_adapter` (`pypdfium2`+`pypdf`).

## Phiên 2026-12-29 (sáng) — nhánh `agy/fix-bo-hoa-la-va-docs`
1. **Sửa lỗi lọt cặp Tứ Hóa sai (`engine/tu_vi/bien_tap.py:bo_hoa_la`):** thay so khớp rời theo dòng bằng rút cặp tường minh `_cac_cap_hoa()` (tránh `"Quan Lộc"`, `"Lộc Tồn"`, sao khác cùng dòng & bẫy DB `wiki.sqlite3`). Đo 100 lá thật (`1975-01-01 + i×197d`): **`657/6800 (9,66%) → 0/6800 (0,00%)`** lọt sai, giữ **`400/400 (100%)`** cặp đúng.
2. **Sửa P3 `QA Ca 291` & P2 `W-STRATA-05` (`engine/yi_wiki/strata12_grounding.py`):** đổi `"độ sáng sao"` → `"độ sáng của sao"` / `"miếu địa"` / `"vượng địa"` / `"đắc địa"` / `"hãm địa"`, thêm `"minh đường"` / `"hướng cửa"` cho `phong_thuy`.
3. **Nén tài liệu vận hành:** dời lịch sử nguyên văn sang `docs/lich-su/`, đưa `activeContext.md` (`97 KB → < 6 KB`) và `roadmap.md` (`40 KB → < 8 KB`) đúng chuẩn.

## Việc chờ / kế tiếp
- **Vận hành máy chủ (`ADR-0026`):** GHCR `52349729058` (`935ad658f`) đã dựng `success`, nhưng `https://kinhdich.online/api/wiki-12-tang/overview` còn `404` → chờ kéo 3 lệnh `SSH` lên VPS.
- **Đèn Đỏ chờ CEO:** (1) Bật nạp xu thật (`payOS`/`SePay`) & thử `10.000đ`; (2) nhập khóa Gemini/DeepSeek riêng; (3) chốt 26 luật `Tân Biên` (`tuan_khong`/`triet_khong`, có câu `benh_nang`).
- **Kỹ thuật kế tiếp (Đèn Xanh/Vàng):**
  - `"Quan Phù"` hai sao (`官符`/`官府`) + hạn Quan Phù trong `ham_so_han.json`.
  - Siết lưới `bien_tap.cau_hop` cho câu «Toàn Thư» bản dịch chữ Hán + sửa ý `1045654`.
  - Nối `_extract_facts_from_chart` cho cờ đảo chiều các gói `W-STRATA-03..05` (`strata12_grounding.py`).
  - Rà `corpus_waves.py`: chú thích phân giới chéo đợt (`玄武`, `三合`, `天德`, `bat-tu-luc-hop`, `bat-tu-truong-sinh`).

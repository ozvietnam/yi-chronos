# Tử Vi Oracle Cards Workshop

Thư mục này là nơi tập trung dữ liệu, prompt, ảnh gốc và ảnh web-ready cho các bộ thẻ Tử Vi trong dự án Yi.

## Ảnh gốc nằm ở đâu (từ 23/12/2026, ADR-0035)

266 ảnh (407 MB) đã rời kho mã. Bản cất: máy chủ công ty `.131`, tài khoản `oz`, thư mục `~/luu-tru/yi-anh-la-bai-2026-12-23/`, giữ nguyên
đường dẫn như trong kho. Dấu vân từng ảnh ở [`anh_goc.sha256`](anh_goc.sha256). Bản cũ cũng còn trong lịch sử git, trước lần gộp của ADR-0035.

Lấy về để vẽ tiếp hoặc chạy `scripts/sync-cdk-phi-tinh-cards.mjs` (chạy ở gốc kho mã, chỉ thêm tệp đang thiếu):

```bash
rsync -a --ignore-existing oz@192.168.1.131:luu-tru/yi-anh-la-bai-2026-12-23/data/ data/
```

Đối chiếu sau khi chép: `shasum -a 256 -c data/tu_vi/oracle_cards/anh_goc.sha256`.

**Đừng đưa ảnh gốc trở lại git.** Có ảnh mới thì chép thẳng lên thư mục trên, thêm dòng dấu vân, và chỉ đưa bản WebP vào `client/webapp/public/oracle-cards/`.

## Cấu trúc hiện tại

- `TUVI_ORACLE_CARD_WIKI.md`: wiki chính cho bộ **Tử Vi Bắc Phái / 14 Chính Tinh / phụ tinh / tổ hợp / tọa cung**.
- `chieu_dom_kinh_18_phi_tinh/`: bộ riêng cho **Chiếu Đởm Kinh / 18 Phi Tinh**.
- `docx_rework/`: workflow render thẻ vào tài liệu/PDF.
- `make_star_guardian_cards.py`: script tạo card guardian dạng cũ.
- `add_guardian_cards_to_docx.py`: script gắn card vào tài liệu.

## Quy tắc phân luồng

1. **Tử Vi Bắc Phái** để trong `TUVI_ORACLE_CARD_WIKI.md`.
   - Gồm 14 chính tinh, phụ tinh, sát tinh, Tứ Hóa, tọa cung, đại vận, lưu niên.
   - Mỹ thuật thiên về nhân vật/archetype.

2. **Chiếu Đởm Kinh / 18 Phi Tinh** để riêng trong `chieu_dom_kinh_18_phi_tinh/`.
   - Không gộp vào wiki 14 chính tinh.
   - Mỹ thuật thiên về pháp tượng/ký hiệu sống/phi tinh.
   - Nguồn vận hành: `data/tu_vi/chieu_dom_kinh_18_phi_tinh.json` và `data/tu_vi/nhap_cot_tien_kinh_tong_doan.json`.

3. **Ảnh gốc chất lượng cao** đặt trong nhánh `generated_cards/` của đúng bộ.

4. **Ảnh tối ưu website/mobile** đặt trong `web_ready/` của đúng bộ.

5. **Prompt đặt vẽ** đặt trong `prompts/`.

6. **Không dùng tên chung chung** như `v2`, `new`, `final`.
   - Dùng ID hệ thống: `cdk_phi_14_hu`, `tuvi_thuan_thien_luong`, `tuvi_toa_cung_thien_luong_thien_di_hoi`.

## Ghi chú

Những file trong `docx_rework/rendered*` là output render tài liệu, không phải nguồn quản lý thẻ. Khi cần đưa lên website, copy/convert sang nhánh `web_ready/` tương ứng.


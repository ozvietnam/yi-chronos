# Viện Nghiên Cứu Thực Chứng — Lục Hào, Mai Hoa & Liên Hoa

Thư mục lưu báo cáo thực chứng, số liệu kiểm toán tất định và kiểm thử hồi quy cho **Lục Hào (Kinh Phòng Nạp Giáp)**, **Mai Hoa Dịch Số** và **Liên Hoa**. Toàn bộ không dùng LLM trả phí, ẩn danh và thuộc phạm vi công cộng (`PUBLIC-DOMAIN`).

## Mục Lục 4 Chuyên Khảo

| Chuyên khảo | Báo cáo | Số liệu JSON | Script tái lập / Kiểm thử |
| --- | --- | --- | --- |
| **01 — Giải phẫu Lục Hào · Mai Hoa · Liên Hoa** (`LCG % 2 → SHA-256`, `500` lượt thật, `64` quẻ Mai Hoa, `192` Liên Hoa) | [01-GIAI-PHAU-LUC-HAO-MAI-HOA-LIEN-HOA.md](01-GIAI-PHAU-LUC-HAO-MAI-HOA-LIEN-HOA.md) | [so-lieu-chang-1.json](so-lieu-chang-1.json) | `tests/test_c1_luc_hao_mai_hoa_lien_hoa.py` |
| **02 — `64` Quẻ Kinh Phòng × `60` Nhật Thần (`3.840` bàn) & `4.096` Cặp Biến** | [02-GIAI-PHAU-64-QUE-KINH-PHONG-3840-BAN-VA-TUAN-KHONG.md](02-GIAI-PHAU-64-QUE-KINH-PHONG-3840-BAN-VA-TUAN-KHONG.md) | [so-lieu-luc-hao-64x60.json](so-lieu-luc-hao-64x60.json) | `scripts/luc_hao_lab/kiem_chung_luc_hao_64x60.py` · `tests/test_dot187_luc_hao_64x60.py` |
| **03 — `384` Cấu Hình Mai Hoa, Định Lý Hút Hỗ Quái & Vá `7/16` Du/Quy Hồn** | [03-GIAI-PHAU-MAI-HOA-384-HO-QUAI-VA-DU-QUY-HON.md](03-GIAI-PHAU-MAI-HOA-384-HO-QUAI-VA-DU-QUY-HON.md) | [so-lieu-mai-hoa-384.json](so-lieu-mai-hoa-384.json) | `scripts/luc_hao_lab/kiem_chung_mai_hoa_384.py` · `tests/test_dot190_mai_hoa_384.py` |
| **04 — Liên Hoa Độn Pháp: `192/384` Chuỗi KTS & Tỷ Lệ Nền `10` Lĩnh Vực** | [04-GIAI-PHAU-LIEN-HOA-DON-PHAP-192-VA-384-CHUOI-KTS.md](04-GIAI-PHAU-LIEN-HOA-DON-PHAP-192-VA-384-CHUOI-KTS.md) | [so-lieu-lien-hoa-192.json](so-lieu-lien-hoa-192.json) | `scripts/luc_hao_lab/kiem_chung_lien_hoa_192.py` · `tests/test_dot194_lien_hoa_192.py` |

## 6 Phát Hiện Định Lượng Cốt Lõi

1. **Khôi phục `64/64` quẻ & `82,20%` quẻ động:** diệt lỗi `LCG % 2` (trước vá chỉ `2/64` quẻ, `0%` hào động); tổng xác suất giải tích trên `4.096` cặp biến đạt `1,0`, kỳ vọng `1,5` hào động/quẻ.
2. **`12` Địa Chi đều tuyệt đối (`χ² = 0,0000`), `Lục Thân` lệch `1,59×`:** mỗi chi xuất hiện đúng `32/384` lần, nhưng `Huynh Đệ = 92 (23,96%)` gấp `1,59×` `Tử Tôn = 58 (15,10%)`.
3. **Phủ kín Phục Thần `64/64` (`100%`):** `44/64 (68,75%)` quẻ khuyết ít nhất `1` Lục Thân (`32` khuyết `1`, `12` khuyết `2`; `Tử Tôn` & `Thê Tài` mỗi loại vắng `16/64 = 25,00%`, vắng đồng thời cả hai chỉ `3/64`), nhưng `8/8` quẻ thuần cung đủ `5/5` nên *Phục Thần* khôi phục trọn vẹn `64/64`.
4. **Nền Tuần Không (`3.840` bàn):** `79,69% (3.060/3.840)` quẻ có ít nhất `1` hào Không (phân phối đối xứng `780 : 2.280 : 780`, `0` bàn có `>= 3` hào Không); *Thế* hoặc *Ứng* gặp Không đúng `16,67%` (`640/3.840`), cùng gặp Không `2,08%` (`80/3.840`).
5. **Mai Hoa `384` cấu hình & Du/Quy Hồn:** vá `7/16` quẻ sai/trùng/hoán đổi về khớp `16/16` `jingfang.py`; *Hỗ Quái* hút `64 → 16 → 4` (`16/64 = 25,00%` mỗi quẻ hút: *Khôn*, *Kiền*, chu trình *Ký Tế ↔ Vị Tế*); `CÁT + TIN MỪNG = 234/384 (60,94%)` gấp `3,00×` `HUNG (78/384 = 20,31%)`.
6. **Liên Hoa `192/384` chuỗi KTS & tỷ lệ nền:** `192/384 (50,00%)` đạt bằng gieo tay (`192/192` hoàn thành `1/2/3` đợt, `1.728` KTS); nhánh *"Độc thân / tu hành"* chết `0/192 & 0/384`; *Mệnh cung* rút từ *Hổ quái* lệch `6,20×` (`T + Q = 124/192 = 64,58%` vs `P + C = 20/192 = 10,42%`), phân bố `10` lĩnh vực giống hệt `nam`/`nữ` (*Hôn nhân* *"Bất thành / bất thường"* `101/192 = 52,60%`).

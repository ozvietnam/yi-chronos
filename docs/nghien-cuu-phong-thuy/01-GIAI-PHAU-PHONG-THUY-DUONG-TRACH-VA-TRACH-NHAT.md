# Giải Phẫu Toán Học · Vật Lý Kiến Trúc · Phong Thủy Dương Trạch & Trạch Nhật

> **Nguồn số liệu:** [so-lieu-phong-thuy.json](./so-lieu-phong-thuy.json) (chạy `0,03` giây, 0-LLM, toàn bộ công thức tất định trên nền `PUBLIC-DOMAIN` và `sxtwl` / `core.tiet_khi`).

## 1. Bốn Phát Hiện Toán Học & Vật Lý Kiến Trúc (`TIER_A_DERIVABLE`)

| Hạng mục kiểm chứng | Kết quả đo thực tế | Ý nghĩa khoa học |
| --- | --- | --- |
| Ma phương Lạc Thư `3×3` (duyệt cạn `9! = 362.880` hoán vị) | Chỉ có đúng **`8`** ma phương bình thường; mọi hàng/cột/chéo = **`15`**, `det = 360` | Duy nhất sai khác nhóm quay/lật nhị diện `D_4`; không có phép "bí truyền" nào khác |
| Bát Trạch Minh Cảnh `8×8` Du Niên | **`64 / 64`** ô khớp hoàn toàn phép **XOR 3-bit (`Z_2^3`)**; **`0`** lỗi đối xứng; **tất cả `8/8` quái** có đúng `4` cát / `4` hung | Xác suất nền ngẫu nhiên trúng hướng Cát luôn đúng **`50,00%`** (`4/8`) |
| La bàn `24` sơn (`720` mẫu bước `0,5°` phủ trọn `360°`) | Chính hướng `408 (56,67%)` · Kiêm hướng `±3°`: `256 (35,56%)` · Đại Không Vong `±1,5°`: `56 (7,78%)` | Sai số la bàn từ thực địa (`2°–3°`, lệch từ VN `~0,5°–1,5°`) rất dễ nhảy sơn gần ranh |
| Quỹ đạo Mặt Trời & gió mùa Việt Nam (`21,03°N` Hà Nội vs `10,82°N` TP.HCM) | **Hà Nội:** Hạ chí `87,59°` (lệch Bắc), Đông chí `45,53°` (Nam), Xuân phân `68,16°`. **Điểm khí hậu:** Đông Nam `135° = 90,0`, Nam `180° = 69,9`, Tây `270° = 6,7` | Chứng minh định lượng vì sao *"tọa Bắc hướng Nam / Đông Nam"* ưu việt và hướng Tây chịu tải nhiệt nắng chiều cao nhất |

- **Điểm TP.HCM (`10,82°N`):** Đông Nam `135° = 90,0`, Nam `180° = 69,9`, Đông `90° = 76,9`, Bắc `0° = 52,2` (cao hơn Hà Nội `41,8` do ít chịu gió mùa Đông Bắc lạnh), Tây `270° = 6,7`.

## 2. Trạch Nhật *Hiệp Kỷ Biện Phương Thư* & Bẫy Tỷ Lệ Nền (Trọn `365` ngày năm `2026`)

- Tính thuần từ lịch thiên văn `sxtwl` (`core.tiet_khi`, `core.chronos._chi_thang_cua_ngay_lich`, `core.chronos._lunar_via_sxtwl`, `core.doi_gio` `ADR-0040`).
- **28 Nhị Thập Bát Tú:** đối chiếu chéo khớp 2 nguồn lịch độc lập (`2024-02-10` = Giáp Thìn = **Đê Thổ Lạc** `氐土貉`; `2026-01-01` = Ất Hợi = **Tỉnh Mộc Hãn**).
- **Tỷ lệ nền `365` ngày năm `2026`:**
  - **Hoàng Đạo / Hắc Đạo:** `182 / 365 = 49,86%` (cấu trúc đối xứng `50/50`).
  - **Có ít nhất 1 cờ kỵ truyền thống:** **`141 / 365 = 38,63%`** (`Tam Nương`: `75`, `Nguyệt Kỵ`: `38`, `Nguyệt Phá`: `29`, `Dương Công Kỵ Nhật`: `14`).
  - **Nhị Thập Bát Tú:** `183` cát vs `182` lưu ý (`50,1% / 49,9%`).
  - **12 Kiến Trừ (`Trực`):** phân bố đều `29–33` ngày mỗi Trực trong năm.

## 3. Nâng Cấp Phủ Đủ 12 Tầng Bát Tự & Chiêm Sự (`strata12_ratchet --strict`)

- **`engine/yi_wiki/packs/pack_bat_tu.json` (`W-STRATA-01`):** bổ sung trích dẫn gốc `source_quote_zh`, `source_rule_id`, `source_wave`, `primary_source_url` cho đủ `21` thẻ quy luật cũ + biên dịch mới trọn vẹn 12 tầng **`rule-tsuh-09`** (*Nhật Chủ – Nguyệt Lệnh Đề Cương – Trung Hòa*, `Uyên Hải Tử Bình`, `PUBLIC-DOMAIN`) → **`23` chuyên khảo / `23` thẻ** (tổng gói `W-STRATA-01`: **`24`**).
- **`engine/yi_wiki/packs/pack_chiem_su_tq.json` (`W-STRATA-03`):** bổ sung **`4` chuyên khảo sâu 12 tầng + AST + SVG `image_schema`** đào sâu 4 quy luật lõi sẵn có (`rule-lh-02`, `rule-dich-01`, `rule-km-01`, `rule-cd-01` → `89` thẻ phủ `83` `source_rule_id` duy nhất, `16` chuyên khảo; tổng gói `W-STRATA-03`: **`20` / `93` thẻ**).
- **Cổng giữ đích:** `strata12-ratchet --strict` → **`ĐẠT | packs=9 | diamond=140/140 | cards=202 | schools=12/12`**.

## 4. Bảng Phân Loại 3 Cột

| 1. Đã chứng minh chắc chắn (`TIER_A`) | 2. Quy ước truyền thống tham khảo (`TIER_C`) | 3. Mê lầm / ngộ nhận cần tránh |
| --- | --- | --- |
| - Lạc Thư duy nhất (`8` ma phương `D_4`, tổng `15`, `det=360`).<br>- Bát Trạch `8×8` là nhóm XOR `Z_2^3` (`50%` cát).<br>- Hà Nội hướng Nam/Đông Nam tối ưu bức xạ & gió mùa; hướng Tây tải nhiệt cao (`6,7/100`). | - Cửu Cung Phi Tinh theo Vận/Niên/Nguyệt.<br>- Du Niên 8 sao phối phương vị.<br>- 12 Kiến Trừ, 12 Thần Hoàng/Hắc Đạo, 28 Tú (*Hiệp Kỷ Biện Phương Thư*). | - Hoảng sợ vì *Tam Nương + Nguyệt Kỵ* dù riêng hai cờ này đã chiếm **`~30%`** mỗi tháng (`38,63%` cả năm khi cộng Nguyệt Phá & Dương Công).<br>- Đặt niềm tin tuyệt đối vào kim la bàn cầm tay sát cốt thép mà không kiểm tra độ lệch từ / ranh `Không Vong`.<br>- Bóp méo vật lý khí hậu để chạy theo nhãn hướng Cát (`TIER_C`). |

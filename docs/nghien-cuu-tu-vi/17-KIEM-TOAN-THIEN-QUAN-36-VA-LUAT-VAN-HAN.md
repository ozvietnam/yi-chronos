# Báo Cáo Đợt 21 — Kiểm Toán Thực Chứng 36 Khuôn Thời Khắc & 54 Luật Vận Hạn

## 1. Mục tiêu
Tiếp tục sứ mệnh tách bạch quy luật tính toán thật khỏi khuôn đối xứng ước lệ của cổ thư, Đợt 21 kiểm định hai bảng dữ liệu Tử Vi độc lập:
- `data/tu_vi/thien_quan_36_archetypes.json`: 36 khuôn *Mệnh tinh thời khắc độ số tổng luận* (12 canh giờ × 3 khắc: thượng, trung, hạ — *Toàn Thư* Quyển 4, tr. 268–271).
- `data/tu_vi/luat_van_han.json`: 54 luật vận hạn Trung Châu Quyển 2 (*ADR-0046*), kiểm định **đúng đường sản xuất** (`dai_van_block` / `luu_nien_block` + `engine/tu_vi/luat_van.py:cho_khoi`, đúng luật Ngũ Hổ Độn của đại vận và năm Dương lịch thật của lưu niên).

Số liệu tái lập 100% qua `scripts/tu_vi_lab/kiem_chung_dot_21_thien_quan_van_han.py` → `docs/nghien-cuu-tu-vi/so-lieu-dot-21-thien-quan-van-han.json`.

---

## 2. Phát hiện 1 — 36 khuôn thời khắc là phép chia đều 3 ô cân bằng (`1/3 – 1/3 – 1/3`)

Khi xếp 36 khuôn theo ma trận `12 canh giờ × 3 khắc (thượng / trung / hạ)` và kiểm tra độ nhạy ở cả hai cách xử lý nhãn nghi vấn `"tiên_khắc_vô (= mẹ?)"` tại `Tỵ trung`:

| Chỉ số đo đạc | Bản 34 ô (gộp nhãn `"mẹ?"`) | Bản 33 ô chặt (bỏ `"mẹ?"`) |
| --- | --- | --- |
| Tổng số khuôn / số cung chưa định danh | `36` / `24` | `36` / `24` |
| Phân bố 3 nhãn chính (`mẫu / phụ / vô khắc`) | `12 / 11 / 11` | `11 / 11 / 11` |
| Số giờ đủ cả 3 nhãn (hoán vị đầy đủ) | **`10 / 10` giờ đủ dữ liệu** | **`10 / 10` giờ đủ dữ liệu** |
| Xác suất ngẫu nhiên nếu gán độc lập đều `(6/27)^10` | **`2,937 × 10⁻⁷`** (`< 1 / 3,4 triệu`) | **`2,937 × 10⁻⁷`** (`< 1 / 3,4 triệu`) |
| Entropy so với cực đại `log₂(3) = 1,58496 bit` | **`1,58373 bit` (`99,922%`)** | **`1,58496 bit` (`100,000%`)** |
| Kiểm định `chi-square` (khắc × kết cục, `df = 4`, nếu độc lập) | `11,9031` (`p = 0,0181`) | `13,6364` (`p = 0,0086`) |

*Ghi chú thống kê:* 10/10 giờ đủ dữ liệu (`Tý, Sửu, Dần, Mão, Ngọ, Mùi, Thân, Dậu, Tuất, Hợi`) đều là hoán vị `1–1–1` (hai giờ `Thìn` và `Tỵ` có ô khuyết/mơ hồ; riêng `Thìn thượng` vẫn có tên cung `Thiên Ấn cung`). Lưu ý `chi-square` tính theo giả định ô độc lập chỉ mang tính mô tả vị trí khắc (vd. khắc hạ hay đặt `tiên_khắc_mẫu`: 8/12 giờ), vì các hàng giờ vốn bị ràng buộc hoán vị.

**Kết luận trung thực:**
Bảng *36 khuôn thời khắc* trong *Toàn Thư* Quyển 4 là **một khuôn phân hoạch cân bằng 3 nhánh của cổ nhân** (10/10 giờ đủ dữ liệu đều chia đúng 1 khắc cha, 1 khắc mẹ, 1 không khắc). Chúng ta tôn trọng đây là một thiết kế đối xứng lịch sử, **nhưng không có cơ sở thống kê để coi nhãn khắc cha/mẹ theo giờ sinh là quy luật nhân quả thực tế**.

---

## 3. Phát hiện 2 — Toàn bộ `54 / 54` luật `luat_van_han.json` (ADR-0046) đều kích hoạt thật qua `cho_khoi` (`0` luật chết)

Kiểm toán toàn bộ `54` luật bằng chính đường chạy sản xuất `dai_van_block` / `luu_nien_block` + `luat_van.cho_khoi`:

- **Vòng quét cơ sở:** đủ cả `60` Hoa Giáp (10 can + 12 chi, đủ cả Dương và Âm, luân phiên 12 tháng, 12 giờ, 2 giới) × `(12 đại vận thật + 10 năm lưu niên 1984–1993)` → **1.320 phép gọi `cho_khoi`**, kích hoạt ngay **`29 / 54`** luật (`rules_fired_stage1 = 29`).
- **Vòng kiểm chứng mẫu chứng trực tiếp (`rare_witnesses_verified`):** `27` mẫu chứng hợp lệ 100% qua `dai_van_block` / `luu_nien_block` + `cho_khoi` (tổng `1.347` phép gọi, không dùng ngẫu nhiên) xác minh **toàn bộ `54 / 54` luật (`100%`) đều sống (`rules_zero_final = []`)**.
- **Lưu ý riêng `50005` & `50006`:** Trong hệ Tứ Hóa can **Bính** (`Đồng – Cơ – Xương – Liêm`), chính can Bính sinh đồng thời `Thiên Đồng Hóa Lộc` lẫn `Thiên Cơ Hóa Quyền`. Trên lá `Bính Dần (m=1, d=1, h=Thân, nam)`, theo Ngũ Hổ Độn cung `Dần` là `Canh Dần` nên **đại vận kích hoạt cả hai luật là `DV3` tại cung `Thân` (`Bính Thân`)** — không phải cung `Dần`.
- **Lưu ý riêng `50037`:** Điều kiện `chi:ti` là cung **Tỵ** (không phải Tý), cộng `gioi:F` + `Giáp` + `Thái Dương Hóa Kỵ` → kích hoạt thật trên lá `Giáp Tý (m=3, d=11, h=Dậu, nữ)` tại **`DV9 (Ất Hợi)`**.
- **Phân loại an toàn:** `52` luật thường (`nang=""`), `2` luật tang (`nang="tang"`, đã tách riêng ở `cung_van_nang`). Có `4` luật dùng cơ chế `tru` (`50002, 50015, 50035, 50056`).

# Chuyên khảo 78 — Định lý chẵn–lẻ `tam_hop_loc_ton` (`12/60` Hoa Giáp), `cung_sau.py`, `ngu_uan.py` & trọn bộ `8` mô-đun `engine/tu_vi/paradigm/`

> Dữ liệu tái lập: [`docs/nghien-cuu-tu-vi/so-lieu-dot-182-cung-sau-ngu-uan-paradigm.json`](so-lieu-dot-182-cung-sau-ngu-uan-paradigm.json) · Kịch bản: [`scripts/tu_vi_lab/kiem_chung_dot_182.py`](../../scripts/tu_vi_lab/kiem_chung_dot_182.py) · Kiểm thử khóa hồi quy: [`tests/tu_vi_lab/test_kiem_chung_dot_182.py`](../../tests/tu_vi_lab/test_kiem_chung_dot_182.py).
> Lưu ý: kết quả thuần đại số tổ hợp hữu hạn (`60` Hoa Giáp, `120` cặp hình thức, `100` tổ hợp Tràng Sinh, `144` lá mẫu Giáp Tý) và kiểm toán chỉ-đọc mã nguồn; không dùng dữ liệu đời tư hay mô hình ngôn ngữ lớn.

## 1. Tóm tắt 4 phát hiện cốt lõi

1. **Định lý chẵn–lẻ trong `engine/tu_vi/paradigm/tam_hop_loc.py` (`12/60 = 20,00%`, không phải `25%`):**
   - Trên bảng hình thức `10 can × 12 chi = 120` cặp, `tam_hop_loc_ton()` khớp **`30/120` (`25,00%`)** (`3` chi mỗi can).
   - **Trên `60` Hoa Giáp hợp lệ** (nơi thiên can và địa chi bắt buộc **cùng tính chẵn–lẻ âm dương**), chỉ còn **`12/60` (`20,00%`)** tuổi khớp — và chỉ **`4/10` can** (`Giáp: 3, Ất: 3, Canh: 3, Tân: 3`) có khả năng trúng! **`6/10` can** (`Bính, Đinh, Mậu, Kỷ, Nhâm, Quý`) đạt **`0/6`** tuyệt đối vì vòng tam hợp chứa `Lộc Tồn` của các can này nằm toàn bộ ở các địa chi **khác tính âm–dương** với thiên can năm sinh.

2. **Trọn bộ `8/8` mô-đun trong `engine/tu_vi/paradigm/` sạch an toàn & mã nguồn:**
   - Gồm `ba_vong.py`, `bac_tuoi.py`, `bat_phap.py`, `nhan_cung.py`, `tam_hop_loc.py`, `thap_du.py`, `to_hop_cung.py`, `trang_sinh.py`: **`0`** cụm tự hại, **`0`** token nội bộ (`Iron Rule` / `ADR-` / `founder_verified` / `t_now` / `t_0`).
   - `trang_sinh.an_trang_sinh()`: toàn bộ **`100`** tổ hợp (`5` Cục × `10` can × `2` giới) đều là song ánh **`12/12`** chi.
   - `bac_tuoi()`: **`60`** Hoa Giáp chia đều tuyệt đối **`12 : 12 : 12 : 12 : 12`** vào `5` bậc tuổi.
   - `to_hop_cung()`: cả `12/12` địa chi trả đúng `4` cung *tứ chính* và `2` cung *giáp*.
   - `nhan_cung.py`: `8` sao; `bat_phap.py`: `8` cách; `thap_du.py`: `10` tên (`THAP_DU_NAMES[9]` có lỗi chính tả nhỏ **`"vàn tập"`** thay vì *"vân tập"* / 雲集; khi truyền đủ `8` cờ `True`, `thap_du_eval()` cùng trả `[9, 10]` và bật đồng thời `dac_4=True`, `hung_4=True`).

3. **`engine/tu_vi/cung_sau.py` (chuyên khảo riêng đầu tiên):**
   - `PHUC` (`14` chính tinh), `NO` (`14` chính tinh), `SAT` (`6` sát tinh), **`0`** cụm tự hại.
   - Mẫu `144` lá (`Giáp Tý`, `12` tháng × `12` giờ, `day=15`, `nam`): độ phủ `doc_phuc_duc()` **`144/144`**, `doc_no_boc()` **`144/144`**.

4. **`engine/tu_vi/ngu_uan.py` (chuyên khảo riêng đầu tiên):**
   - `5` tầng Ngũ Uẩn (`sac`, `tho`, `tuong`, `hanh`, `thuc`); `2` ứng viên đường dẫn (`embedded_data` trước `data`).
   - Docstring dòng 13 vẫn còn cụm nội bộ `"Iron Rule"`.

## 2. Phân bố `tam_hop_loc_ton` trên `60` Hoa Giáp hợp lệ

| Thiên can | `Lộc Tồn` (tam hợp) | Số tuổi Hoa Giáp trúng |
| --- | --- | ---: |
| `Giáp` | Dần–Ngọ–Tuất (dương) | **3** |
| `Ất` | Hợi–Mão–Mùi (âm) | **3** |
| `Bính` | Tỵ–Dậu–Sửu (âm) | **0** |
| `Đinh` | Dần–Ngọ–Tuất (dương) | **0** |
| `Mậu` | Tỵ–Dậu–Sửu (âm) | **0** |
| `Kỷ` | Dần–Ngọ–Tuất (dương) | **0** |
| `Canh` | Thân–Tý–Thìn (dương) | **3** |
| `Tân` | Tỵ–Dậu–Sửu (âm) | **3** |
| `Nhâm` | Hợi–Mão–Mùi (âm) | **0** |
| `Quý` | Thân–Tý–Thìn (dương) | **0** |
| **Tổng** | | **12 / 60 (20,00%)** |

> **Ghi chú khoa học:** Quy luật *hưởng Lộc Tồn* là **kinh nghiệm cổ nhân** của *Cụ Thiên Lương Nghiệm Lý*; phép kiểm tổ hợp chỉ làm sáng tỏ hệ quả chẵn–lẻ ngầm của quy tắc (6 can không bao giờ thỏa đồng thời tam hợp Lộc Tồn), không dùng để phán định giàu nghèo hay giá trị con người.

## 3. Khuyến nghị vệ sinh nhỏ (ngoài phạm vi PR tài liệu này)

- Sửa lỗi chính tả `"vàn tập" → "vân tập"` ở `engine/tu_vi/paradigm/thap_du.py` (`THAP_DU_NAMES[9]`).
- Dọn cụm `"Iron Rule"` khỏi docstring của `engine/tu_vi/ngu_uan.py:13`.

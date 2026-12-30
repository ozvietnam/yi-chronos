# 28. Đối Chiếu `85` Biệt Danh Khai Phá (`alias_mining_report.json`) ↔ `star_aliases.json`

Nghiên cứu **Đợt 50** của **Viện Tử Vi Thực Chứng & Tự Điển (`yi-tu-vi`)** kiểm toán tính sạch và độ bao phủ giữa bảng hạt giống biệt danh **`data/tu_vi/star_aliases.json`** (`66` biệt danh sao + `12` cung viết tắt) với báo cáo khai phá tự động **`data/tu_vi/alias_mining_report.json`** (`85` biệt danh có `atom_id` bằng chứng rút từ `9.671` hạt tri thức trên `5` bộ sách). Mọi số liệu gốc lưu tại `docs/nghien-cuu-tu-vi/so-lieu-dot-50-doi-chieu-alias.json`, tái lập hoàn toàn bằng `scripts/tu_vi_lab/kiem_chung_dot_50_doi_chieu_alias.py`.

---

## 1. Toàn vẹn bảng hạt giống `data/tu_vi/star_aliases.json`

| Chỉ tiêu | Số đo | Đánh giá |
| --- | ---: | --- |
| Tổng số biệt danh sao (`aliases`) | `66` | `64` khóa duy nhất sau khi hạ chữ thường |
| Cặp trùng khác chữ hoa/thường (`casefold_dups`) | **`2`** | `Khố tinh` / `khố tinh` (`thien_phu`) · `Huyết tinh` / `huyết tinh` (`that_sat`) |
| Mục đích rỗng (`empty_targets`) | **`0`** | Toàn bộ trỏ tới `40` mã sao canonical hợp lệ |
| Nhóm cung viết tắt (`palace_aliases`, loại `_meta`) | `12` | Tổng **`44`** cụm từ định vị (`ở Tài`, `cung Tài`...); **`0`** khóa cung lỗi |

---

## 2. Đối chiếu `85` mục trong `alias_mining_report.json` (`9.671` hạt tri thức, `5` sách)

- Phân loại `85` mục: `63` khái niệm (`concept`), `18` biệt danh sao (`star`), `4` cung (`palace`).
- Toàn vẹn bằng chứng: **`0`** mục đếm bằng `0`, **`0`** mục thiếu `atom_id`.
- **Độ phủ nhóm `star` (`18` mục) sau khi bóc phần chú thích trong ngoặc:**
  - **Đã có trong `star_aliases.json`:** **`15 / 18` (`83,33%`)** *(bao gồm `'Sao tiền tài (tiển tài)'` đã có cả `'sao tiền tài'` và `'sao tiển tài'`, cùng `'Ấm tinh (sao che chở)'` đã có `'ấm tinh'`)*.
  - **Chưa có trong `star_aliases.json`:** **`3 / 18`**:

| Biệt danh khai phá | Sao gốc trong báo cáo | Số lần gặp (`count`) | `atom_id` | Đề xuất xử lý |
| --- | --- | ---: | ---: | --- |
| `Không Vong` *(ghi kèm chú thích tên khác của Thiên Không)* | `Thiên Không` | **`22`** | *(lưu trong JSON)* | Đáng cân nhắc bổ sung sau khi kiểm ngữ cảnh phân biệt Tuần/Triệt Không Vong |
| `Nam Đẩu chủ tinh` | `Thiên Phủ` | `1` | *(lưu trong JSON)* | Tần suất thấp (`1`), có thể bổ sung nếu gặp thêm dẫn chứng |
| `Sao giữ mạng sống và thêm phúc` | `Thiên Đồng` | `1` | *(lưu trong JSON)* | Cụm mô tả chức năng hơn là biệt danh ngắn — giữ ở từ điển khái niệm |

---

## 3. Khuyến nghị kỹ thuật ngắn gọn

1. **Dọn trùng chữ hoa/thường:** Chuẩn hóa tra cứu không phân biệt hoa/thường để bỏ `2` mục trùng (`khố tinh`, `huyết tinh`) trong lần bảo trì `star_aliases.json` kế tiếp *(lưu ý chưa sửa trực tiếp tệp dữ liệu sản phẩm ở đợt kiểm toán này)*.
2. **Thận trọng với `Không Vong`:** Trong Tử Vi và Bát Tự, `"Không Vong"` hay trùng với *Tuần Không / Triệt Không / Tuần Trung Không Vong*, vì vậy nếu đưa vào `star_aliases.json` phải kiểm lại đoạn trích `atom_id` để tránh gộp nhầm sang `Thiên Không`.

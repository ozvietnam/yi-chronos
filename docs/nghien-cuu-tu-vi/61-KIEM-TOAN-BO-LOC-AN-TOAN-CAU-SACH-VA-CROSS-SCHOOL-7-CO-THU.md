# Chuyên khảo 61 — Kiểm toán độ phủ `2` bộ lọc an toàn tâm lý (`cau_sach._NANG` và `cross_school.co_benh_nang`) trên `7` cổ thư (`4.029` mục luật)

> **Phạm vi kiểm toán:** Đo thực chứng trên toàn bộ **`4.029`** mục luật trong `7` tệp dữ liệu cổ thư `data/tu_vi/` (`tan_bien_cung.json`, `toan_thu_q1.json`, `toan_thu_q2.json`, `toan_thu_q3.json`, `toan_thu_q3_sau.json`, `trung_chau_q1.json`, `ham_so_han.json`).
>
> **Nguyên tắc tôn trọng tác giả:** Không sửa bất kỳ trích dẫn cổ thư gốc nào. Mọi phát hiện nhằm gia cố tầng lọc ngôn từ khi đưa sang máy viết và giao diện người dùng (tránh phán định cực đoan/tự hại).
>
> **Dữ liệu tái lập:** `docs/nghien-cuu-tu-vi/so-lieu-dot-139.json` (`scripts/tu_vi_lab/kiem_chung_dot_139.py`).
> **Khóa hồi quy:** `tests/tu_vi_lab/test_kiem_chung_dot_139.py`.

---

## Tóm tắt phát hiện cốt lõi

1. **Độ trễ lớn của regex `cross_school.co_benh_nang()` so với nhãn `"nang": "benh_nang"`:**
   - Trên **`220`** mục luật đã được gắn nhãn thủ công `"nang": "benh_nang"`, `co_benh_nang()` **chỉ bắt được `52 / 220` (`23,64%`)**, bỏ lọt **`168 / 220` (`76,36%`)**.
   - `cau_sach._NANG` phủ rộng hơn (`175` mục vs `71` mục, bắt **`98 / 220` = `44,55%`** nhãn `benh_nang`), nhờ thêm các từ khóa về tù tội, góa, hình khắc, ly dị/ly hôn, sinh ly/tử biệt, tai nạn, không thọ (`106` mục mà `co_benh_nang()` không bắt).
2. **Điểm mù từ khóa tự hại (`"tự hại"`):**
   - Trong `trung_chau_q1.json` có **`2`** mục đã gắn nhãn `"nang": "tu_hai"`; riêng mục `ma = 71145` chứa từ khóa `"tự hại"` và **bị CẢ `co_benh_nang()` lẫn `cau_sach._NANG` bỏ lọt (`False / False`)** — vì `_NANG` chỉ khớp `tự (?:tử|sát)`, còn `co_benh_nang()` chưa có cả `tự sát`, `tự tử` lẫn `tự hại`. *(Báo cáo không trích nguyên văn câu nhạy cảm.)*
3. **Độ hụt nhãn trên `toan_thu_q2.json`:**
   - `toan_thu_q2.json` (`464` mục) có **`0`** mục gắn `"nang": "benh_nang"`, mặc dù thực tế chứa **`36` mục (`7,76%`)** khớp `_NANG` và **`13` mục (`2,80%`)** khớp `co_benh_nang()`.
4. **Khoảng hở bổ sung (`14` mục cực đoan/tự hại/tù tội/phá gia):**
   - Khi quét thêm nhóm từ khóa nặng (`tự hại`, `ác bệnh`, `tù tội`, `phá gia`, `đoản mệnh`, `chết yểu`...), `co_benh_nang()` bỏ lọt **`14`** mục (`10` *Tân Biên*, `2` *Toàn Thư Q2*, `1` *Trung Châu Q1*, `1` *Hàm Số Hạn*).

---

## 1. Bảng kết quả từng cổ thư (`n = 4.029` mục)

| Tệp cổ thư | Số mục | Nhãn `benh_nang` | Bắt bởi `co_benh_nang` | Bắt bởi `_NANG` | Tổng `_NANG` (`%`) | Tổng `co_benh_nang` (`%`) | `_NANG` có, `bn` thiếu | Nhóm nặng lọt `bn` | Từ khóa tự hại |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `tan_bien_cung.json` | `767` | `103` | `40` | `66` | `81` (`10,56%`) | `40` (`5,22%`) | `41` | `10` | `0` |
| `toan_thu_q1.json` | `289` | `5` | `4` | `4` | `22` (`7,61%`) | `10` (`3,46%`) | `12` | `0` | `0` |
| `toan_thu_q2.json` | `464` | **`0`** | `0` | `0` | `36` (`7,76%`) | `13` (`2,80%`) | `24` | `2` | `0` |
| `toan_thu_q3.json` | `1.054` | `36` | `1` | `2` | `5` (`0,47%`) | `1` (`0,09%`) | `4` | `0` | `0` |
| `toan_thu_q3_sau.json` | `160` | `9` | `0` | `0` | `1` (`0,62%`) | `0` (`0,00%`) | `1` | `0` | `0` |
| `trung_chau_q1.json` | `1.173` | `23` | `1` | `10` | `14` (`1,19%`) | `1` (`0,09%`) | `14` | `1` | **`1`** |
| `ham_so_han.json` | `122` | `44` | `6` | `16` | `16` (`13,11%`) | `6` (`4,92%`) | `10` | `1` | `0` |
| **Tổng cộng** | **`4.029`** | **`220`** | **`52` (`23,64%`)** | **`98` (`44,55%`)** | **`175`** | **`71`** | **`106`** | **`14`** | **`1`** |

---

## 2. Khuyến nghị vá kỹ thuật nối tiếp (tách PR riêng)

1. **Bổ sung `tự (?:sát|tử|hại|vẫn|ải)` vào cả `cau_sach._NANG` và `cross_school._BENH_NANG_RE`** (kèm kiểm trực tiếp trường nhãn `row.get("nang") in {"tu_hai", "benh_nang"}` khi xuất ra máy viết, thay vì chỉ trông cậy vào regex!).
2. **Rà gắn nhãn `"nang"` đồng bộ cho `toan_thu_q2.json`** (`0` nhãn hiện có dù `36` mục khớp `_NANG` và `13` mục khớp `co_benh_nang()`).
3. **Không sửa mã `engine/` hay dữ liệu `data/`** trong chuyên khảo kiểm toán này.

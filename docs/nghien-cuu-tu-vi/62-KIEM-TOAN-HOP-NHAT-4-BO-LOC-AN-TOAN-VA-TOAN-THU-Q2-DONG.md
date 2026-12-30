# Chuyên khảo 62 — Kiểm toán hợp nhất `4` bộ lọc an toàn ngôn từ (`co_benh_nang`, `_NANG`, `NANG_LOI`, `toan_thu_q2._nang()` động) trên `4.029` mục cổ thư

> **Phạm vi kiểm toán:** Tiếp nối Chuyên khảo `61`, đo hợp nhất giao–hợp của cả **`3`** biểu thức chính quy (*regex*) lọc ngôn từ nặng (`cross_school.co_benh_nang`, `cau_sach._NANG`, `bien_tap.NANG_LOI`) cùng bộ gắn nhãn động **`toan_thu_q2._nang()`** trên toàn bộ **`4.029`** mục luật trong `7` tệp cổ thư `data/tu_vi/`.
>
> **Nguyên tắc:** Không sửa dữ liệu cổ thư nguyên bản hay mã `engine/`.
> **Dữ liệu tái lập:** `docs/nghien-cuu-tu-vi/so-lieu-dot-143.json` (`scripts/tu_vi_lab/kiem_chung_dot_143.py`).
> **Khóa hồi quy:** `tests/tu_vi_lab/test_kiem_chung_dot_143.py`.

---

## Tóm tắt phát hiện cốt lõi

1. **Quan hệ bao hàm của `3` bộ lọc regex trên `4.029` mục:**
   - **Hợp của cả `3` regex (`union_of_3`):** **`177`** mục (`all_3_agree = 15`).
   - **`bien_tap.NANG_LOI`** có **`nang_loi_only = 0`** — tức trên `7` cổ thư JSON này, `NANG_LOI` bị **bao phủ hoàn toàn `100%`** bởi `co_benh_nang ∪ _NANG`.
   - `nang_only = 78` (lợi thế lớn nhất thuộc về `cau_sach._NANG`); `bn_only = 1`.
2. **Vì sao không bao giờ được bỏ trường nhãn tĩnh `"nang"`:**
   - Ngay cả khi **hợp nhất cả `3` regex**, vẫn chỉ bắt được **`99 / 220` (`45,00%`)** mục đã gắn nhãn tĩnh `"nang": "benh_nang"` — còn **`121 / 220` (`55,00%`)** mục nặng được nhận diện **nhờ ngữ nghĩa thủ công chứ không khớp từ khóa đơn**.
3. **Giải thích minh bạch trường hợp `toan_thu_q2.json` (`0` nhãn tĩnh ở Chuyên khảo `61`):**
   - Thực tế lúc chạy, `engine/tu_vi/toan_thu_q2.py` **tự động gắn nhãn qua `_nang(txt, loai)`**, cho ra **`36` `benh_nang` + `17` `loi_che` = `53 / 464` (`11,42%`)** (`411` mục không gắn nhãn).
   - Chỉ còn **`8`** mục khớp `cau_sach._NANG` chưa được `_nang()` gắn nhãn. Do đó muốn thay đổi hành vi thực tế cho *Toàn Thư Q2*, cần cập nhật hàm `_nang()` trong `toan_thu_q2.py` thay vì chỉ gắn nhãn tĩnh trong JSON.

---

## 1. Bảng so sánh chi tiết trên `7` cổ thư (`n = 4.029`)

| Tệp cổ thư | Số mục | `co_benh_nang` | `_NANG` | `NANG_LOI` | Hợp `3` regex | Nhãn `benh_nang` | Bắt bởi hợp `3` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `tan_bien_cung.json` | `767` | `40` | `81` | `26` | `81` | `103` | `66` |
| `toan_thu_q1.json` | `289` | `10` | `22` | `4` | `22` | `5` | `4` |
| `toan_thu_q2.json` | `464` | `13` | `36` | `0` | `37` | `0` *(động: `36`)* | `0` |
| `toan_thu_q3.json` | `1.054` | `1` | `5` | `0` | `5` | `36` | `2` |
| `toan_thu_q3_sau.json` | `160` | `0` | `1` | `0` | `1` | `9` | `0` |
| `trung_chau_q1.json` | `1.173` | `1` | `14` | `6` | `15` | `23` | `11` |
| `ham_so_han.json` | `122` | `6` | `16` | `8` | `16` | `44` | `16` |
| **Tổng cộng** | **`4.029`** | **`71`** | **`175`** | **`44`** | **`177`** | **`220`** | **`99` (`45,00%`)** |

---

## 2. Kết luận kiến trúc

- **Hợp nhất `1` cổng duy nhất:** Khi gọi trích dẫn cổ thư cho máy viết hay giao diện người đọc, nên kiểm theo quy tắc **`co_nhan_nang(row)` = `row.get("nang") in {"benh_nang", "tu_hai"}` OR `co_benh_nang(txt)` OR `_NANG.search(txt)`** (đồng bộ cả đường tĩnh lẫn đường động `toan_thu_q2._nang()`).
- **Tránh trùng lặp:** Vì `bien_tap.NANG_LOI` không bắt thêm bất kỳ mục độc lập nào (`0` `nang_loi_only`) trên `4.029` mục này, không cần tạo thêm regex thứ tư riêng lẻ.
- **Lưu ý phiên bản nền:** Số liệu đo trên `origin/main` trước khi gộp PR vá `Đợt 140` (`#576`) và `Đợt 141` (`ma=71144` `"chán sống"`).

# Giải Phẫu Thực Chứng Chặng 3 — Đông Y · Sức Khỏe · Hoàng Cực · Thần Số

> **Nguồn số liệu:** [so-lieu-chang-3.json](./so-lieu-chang-3.json) (`60` Hoa Giáp × `5` hành Ngũ Vận Lục Khí, `200` lá `suc_khoe`, `84` năm Hoàng Cực `2020–2103`, `10.000` ngày Thần Số `1900–2036`; chạy `0,20` giây). *(Lưu ý: `so-lieu-chang-3.json` giữ số đo gốc **TRƯỚC vá** để đối chiếu minh bạch.)*

## 1. Bảng Đối Chiếu Trước → Sau

| Mô-đun | TRƯỚC vá | SAU vá | Kết luận |
| --- | ---: | ---: | --- |
| `ngu_van_luc_khi.cross_dm_element` (`300` tổ hợp) | **`240 / 300` (`80,0%`) bỏ trống** *(chỉ xử lý `mộc`)* | **`0 / 300` (`0,0%`) bỏ trống** | Đủ 5 hành sinh/khắc/đồng-hành theo *Hoàng Đế Nội Kinh* |
| `bat_tu/suc_khoe.tang_phu_warnings` (`200` lá) | **`{"2": 200}` (`100%` gắn 2 cảnh báo)** | **`{"0": 4, "1": 16, "2": 180}`** *(ngưỡng `>=30%` / `<=10%`)* | Lá cân bằng (`max < 30%`, `min > 10%`) trả `[]` + `can_bang_ngu_hanh: true`; khóa chặt `Iron Rule #8/#9` |
| `cau_noi_suc_khoe.py` đọc khóa cảnh báo Bát Tự | Đọc `polarity` / `symptoms` (không tồn tại) → chuỗi rỗng | Đọc `kieu` / `loi_sach` | Khôi phục nội dung đối chiếu tạng phủ thật |
| `hoang_cuc/nam_que.py` vs `khoi_so.year_que_method` (`2020–2103`) | Ghi chung `2043–2044` nghi lỗi bảng | Chú giải kiểm chứng `30/84` năm trùng (`2044–2073`) | Giải mã trọn điểm nối `2043→2044` (`c60_step=0` duy nhất) |
| `than_so/method_audit.py` (`10.000` ngày) | Đã cài khóa *Campbell 1931* | Giữ nguyên khóa *Campbell 1931* (`true`) | Không phát sinh sửa mã thừa |

## 2. Phát Hiện Thực Chứng Chi Tiết

- **Ngũ Vận Lục Khí (`60` Hoa Giáp):** phân bố nền cân bằng tuyệt đối (`12` năm/hành Ngũ Vận, `10` năm/khí Lục Khí, `30` Thái Quá / `30` Bất Cập, `0` lỗi đối ngẫu `Tư Thiên ↔ Tại Tuyền` `+3/+6`).
- **Sức khỏe Bát Tự (`200` lá):** dải tỷ lệ lớn nhất là `25,9%–84,8%`, nhỏ nhất là `0,0%–15,3%`. Ngưỡng `25%/15%` quá chặt (`0/200` lá cân bằng); ngưỡng `30%/10%` (tức `1,5×` và `0,5×` mức đều `20%`) lọc được `4` lá cân bằng hoàn toàn (`0` cảnh báo, ví dụ `1967-03-17T10:30:00`: Mộc `22,9%`, Hỏa `17,6%`, Thổ `15,3%`, Kim `27,9%`, Thủy `16,2%`) và `16` lá chỉ `1` cảnh báo. Ngưỡng này được công bố thẳng là **quy ước thực nghiệm của máy**, không phải mốc số trong sách cổ. Đồng thời `batTuMau.json` đã được cập nhật đồng bộ qua `scripts/xuat_mau_giao_dien_bat_tu.py`.
- **Hoàng Cực (`2020–2103`, `84` năm):** hệ `flat` và `nested` (`khoi_so`) trùng khớp đúng **`30` năm liên tiếp (`2044–2073`)** ứng với trọn thế `大过`. Trên `_BANG_2020` chỉ có **đúng `1` bước nhảy ≠ `1`**: `2043 → 2044` (`大过 → 大过`, `c60_step = 0`), trong khi `khoi_so` cho `2043 = 颐 (Di)` và `2044 = 大过 (Đại Quá)`. *(Ghi chú thêm: `khoi_so.year_que_method` cũng có `2` bước nhảy tại ranh `2043→2044` (`c60_step=30`) và `2073→2074` (`c60_step=31`), đánh dấu để nghiên cứu sâu hơn nếu cần.)*
- **Thần Số (`10.000` ngày, `1900–2036`, bước `5` ngày):**
  - Tỷ lệ lệch giữa `Decoz Method A` và hai lối cộng tắt: **`2.112 / 10.000` (`21,12%`)** (`digit_string`: `1.359 = 13,59%`; `unit_sum`: `1.218 = 12,18%`).
  - **`karmic_debt` bị lối tắt che khuất:** **`1.179 / 2.519` (`46,80%`)**.
  - **Số `Master` bị bỏ lỡ:** `digit_string` trượt `407/1.015`, `unit_sum` trượt `641/1.015` — và **`unit_sum` hoàn toàn KHÔNG sinh ra được `Life Path 33` (`0` lần so với `61` lần ở Decoz và `385` lần ở `digit_string`)**.
  - Khóa bản quyền *Campbell 1931* (`không publish nguyên văn Campbell trước 2027`): **còn nguyên (`true`)**.

## 3. Bảng Phân Loại 3 Cột

| 1. Đã chứng minh chắc chắn | 2. Giả thuyết mở | 3. Lỗi đã diệt / Mê lầm bỏ |
| --- | --- | --- |
| - Ngũ Vận Lục Khí `60` Hoa Giáp cân bằng tuyệt đối, `0` lỗi đối ngẫu Tư Thiên/Tại Tuyền.<br>- Hoàng Cực trùng `30/84` năm (`2044–2073`), `2043→2044` là điểm nối duy nhất.<br>- Lối tắt `unit_sum` xóa sạch `Life Path 33` và che `46,8%` nợ nghiệp; khóa *Campbell 1931* nguyên vẹn. | - Kiểm định lâm sàng? **Không áp dụng** (chỉ giữ khung dưỡng–phòng, tuyệt đối không chẩn bệnh).<br>- Rà soát `2` bước nhảy ranh thế của `khoi_so.year_que_method` (`2043→2044`, `2073→2074`) so với bản gốc *Khang Tiết*. | - **ĐÃ DIỆT:** `cross_dm_element` bỏ trống `80%` (`4/5` hành).<br>- **ĐÃ SỬA:** cảnh báo cứng `2` tạng phủ lên `100%` lá (thêm ngưỡng `30%/10%` + `Iron Rule #8/#9`).<br>- **ĐÃ SỬA:** lệch khóa `polarity/symptoms → kieu/loi_sach` ở `cau_noi_suc_khoe.py`. |

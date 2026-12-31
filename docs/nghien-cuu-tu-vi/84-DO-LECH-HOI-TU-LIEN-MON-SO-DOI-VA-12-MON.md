# 84. Độ Lệch Cấu Trúc & Tỷ Lệ Nền Trong Hai Bộ Hội Tụ Liên Môn (`So Đôi` & `Trang Hội Tụ 12 Môn`)

> **Tóm tắt thực chứng (`Zero-PII`, `0` gọi LLM, `0` lỗi chạy):** Đo trực tiếp trên hai bộ điều phối liên môn đang vận hành tại `kinhdich.online` (`engine/cross_paradigm/couple_sync.py` qua **`400` cặp tổng hợp `20 nam × 20 nữ`** sinh `1984–2004`, và `engine/cross_paradigm/trang_hoi_tu.py` qua **`48` hồ sơ × `2` cấu hình hướng nhà = `96` lượt dựng**) bằng kịch bản xác định `scripts/tu_vi_lab/kiem_dinh_hoi_tu_lien_mon.py`. Kết quả phát hiện **ba độ lệch cấu trúc đo được bằng số**: **(1)** ép hòa trung tính thành *"thuận"* làm phồng **`60/182` (`32,97%`)** nhãn `đồng_tham` trong *So Đôi*, **(2)** đếm đôi `panorama_net` dịch điểm `overall_score` từ **`-24` đến `+15` điểm**, và **(3)** trong *Trang Hội Tụ*, `75,0%` hồ sơ ở chế độ 2 môn hòa `1–1` (`50,0%`) và `25,0%` ở chế độ 3 môn hòa `1–1–1` (`33,3%`), **cả `100%` lần hòa đều tự nghiêng về `bat_tu` do thứ tự chèn mảng**.

---

## 1. *So Đôi* (`engine/cross_paradigm/couple_sync.py`) — `400` cặp tổng hợp

Mẫu kiểm định gồm `20` lá nam (`1984–2003`) ghép chéo với `20` lá nữ (`1985–2004`), rải đều 12 tháng dương lịch và khung giờ `00:00–21:00` (múi giờ `Asia/Ho_Chi_Minh`, `errors = 0`).

### 1.1. Hai nút ép hòa thành *"thuận"* làm méo hướng từng môn

| Chỉ số (`N = 400` cặp) | Số liệu đang chạy trên `live` | Phân tích tách lớp trung tính | Nguồn trong mã |
| --- | ---: | ---: | --- |
| Bát Tự `bt_dir = "thuan"` | `338` (`84,50%`) | Gồm `107` cặp (`26,75%`) nhãn trung tính & `cang == lanh` bị ép thành `"thuan"` | `couple_sync.py:80` |
| Bát Tự `bt_dir = "cang"` | `62` (`15,50%`) | Không chịu ảnh hưởng ép hòa | `couple_sync.py:70-77` |
| Tử Vi `tv_dir = "thuan"` | `168` (`42,00%`) | Gồm **`60` cặp (`15,00%`)** có `sum(panorama_net) == 0` bị ép thành `"thuan"` | `couple_sync.py:99` |
| Tử Vi `tv_dir = "cang"` | `232` (`58,00%`) | Thực tế khi tách lớp `"trung"`: `232` căng · `108` thuận · `60` trung | `couple_sync.py:99` |

Hai môn mang thiên lệch **ngược dấu**:
- Bát Tự nghiêng mạnh về *"thuận"* (`338 / 62 = 5,45×`).
- Tử Vi Phu Thê (khi tách riêng `sum(nets) == 0`) nghiêng về *"căng"* (`232 / 108 = 2,15×`).

### 1.2. Hệ quả lên nhãn `đồng_tham` / `dị_tham`

| Nhãn đồng thuận | Đang chạy (`2` lớp `thuan`/`cang`) | Nếu tách riêng lớp trung tính (`trung`) | Chênh lệch |
| --- | ---: | ---: | ---: |
| `đồng_tham` (cùng *"thuận"* hoặc cùng *"căng"*) | `182` (`45,50%`) | `122` (`30,50%`) | **`-60` cặp (`-32,97%` nhóm `đồng_tham`)** |
| `dị_tham` hoặc có một phía trung tính | `218` (`54,50%`) | `278` (`69,50%`) | `+60` cặp |

Phân rã `60` cặp *"đồng thuận giả"* (nhãn live `đồng_tham` nhưng thực chất ít nhất một bên hòa `0`):
- **`27` cặp** do riêng Bát Tự hòa trung tính (`bt_neutral_tie_only`).
- **`33` cặp** do riêng Tử Vi có `sum(panorama_net) == 0` (`tv_zero_sum_only`).
- **`0` cặp** hòa đồng thời cả hai bên (`both_neutral`).

### 1.3. Đếm đôi `panorama_net` trong `overall_score`

Hàm `_pano_factor()` (`couple_sync.py:186-193`) đã quy đổi `panorama_net` của từng lá thành yếu tố `±8` điểm trong `factors` (`L251`), sau đó `L253` lại cộng thêm `3 × sum(nets)` lần thứ hai trước khi kẹp `[5, 95]`.

| Thống kê điểm (`N = 400` cặp) | Đang chạy (có cộng `3 × sum(nets)`) | Chỉ giữ `±8` mỗi yếu tố (bỏ đếm đôi) |
| --- | ---: | ---: |
| Nhỏ nhất (`min`) | `6` | `18` |
| Phân vị 10 (`p10`) | `30` | `42` |
| Trung vị (`median`) | `55,0` | `58,0` |
| Trung bình (`mean`) | `54,82` | `58,05` |
| Phân vị 90 (`p90`) | `80` | `74` |
| Lớn nhất (`max`) | `95` (`6` cặp chạm trần) | `95` |

Riêng phần cộng thêm `3 × sum(nets)` làm điểm lệch từ **`-24` đến `+15` điểm** (trung bình `-3,23` điểm), mở rộng khoảng trải `[p10, p90]` từ `32` lên `50` điểm.

---

## 2. *Trang Hội Tụ 12 Môn* (`engine/cross_paradigm/trang_hoi_tu.py`) — `48` hồ sơ × `2` cấu hình

Chạy cố định `as_of_datetime_local = "2026-12-31T12:00:00"` trên `48` hồ sơ tổng hợp (`24` nam, `24` nữ; `errors = 0`).

### 2.1. Phân bố `concordance_pct` và tỷ lệ hòa bị quyết theo thứ tự mảng

| Cấu hình | Mẫu số môn (`denominator`) | Phân bố `concordance_pct` | Số ca hòa | Tỷ lệ hòa được gán theo `bat_tu` (môn chèn đầu) |
| --- | ---: | --- | ---: | ---: |
| Không nhập hướng nhà (`facing_deg = None`) | `2` (`bat_tu`, `tu_vi`) | `50,0%`: `36` · `100,0%`: `12` | **`36 / 48` (`75,00%`)** | **`36 / 36` (`100,0%`)** |
| Có hướng nhà (`facing_deg = 180.0`) | `3` (`bat_tu`, `tu_vi`, `phong_thuy`) | `33,3%`: `12` · `66,7%`: `32` · `100,0%`: `4` | **`12 / 48` (`25,00%`)** | **`12 / 12` (`100,0%`)** |

Nguyên nhân kỹ thuật: `Counter(directions).most_common(1)[0]` (`trang_hoi_tu.py:998`) phá hòa theo thứ tự phần tử xuất hiện đầu tiên trong danh sách `directions`. Vì `bat_tu` luôn được `append()` trước `tu_vi` và `phong_thuy`, mọi ca hòa `1–1` hoặc `1–1–1` đều lặng lẽ hiển thị `dominant_tempo_vi` theo Bát Tự mà không thông báo *"đang hòa phiếu"*.

### 2.2. Không gian nhãn bất đối xứng giữa các môn (`3` lớp vs `2` lớp)

| Trường phái | `can_bang` | `can_boi_duong` | `can_tiet_giam` | Ghi chú cấu trúc |
| --- | ---: | ---: | ---: | --- |
| `bat_tu` (`L472-476`) | `9` (`18,8%`) | `20` (`41,7%`) | **`19` (`39,6%`)** | Đủ 3 hướng (riêng nhánh `pct is None` chưa tách khỏi `can_boi_duong`; trên mẫu này `bt_pct_none = 0`) |
| `tu_vi` (`L545`) | `23` (`47,9%`) | `25` (`52,1%`) | **`0` (`0,0%`)** | Chỉ nhị phân theo có/không Lục Sát tại Mệnh |
| `phong_thuy` (`L817`) | *(theo `climate_score >= 60`)* | *(theo `< 60`)* | **`0` (`0,0%`)** | Chỉ nhị phân theo điểm khí hậu; không trả hướng riêng trên `school_details.phong_thuy` |

Hệ quả toán học: bất kỳ hồ sơ nào có tỷ lệ lực bản mệnh Bát Tự `> 55%` (**`19 / 48 = 39,58%`** trong mẫu này) đều mang nhãn `can_tiet_giam` — một nhãn mà cả `tu_vi` lẫn `phong_thuy` **không bao giờ sinh được trong mã hiện tại**. Do đó, các hồ sơ này **bị khóa trần toán học không thể đạt `concordance_pct = 100,0%`** dù các môn khác đồng thuận đến đâu.

---

## 3. Đề xuất hiệu chỉnh tương lai (tách khỏi đợt đo lường này)

1. **Hiển thị rõ tỷ lệ nền & mẫu số trên giao diện *Trang Hội Tụ*:** Thay vì chỉ ghi *"Đồng thuận: 50%"* hay *"33,3%"*, cần nêu rõ `1/2 môn` hoặc `1/3 môn (đang hòa phiếu — giữ song song cả hai nhịp)` và tránh âm thầm phá hòa bằng thứ tự `append()`.
2. **Đồng nhất không gian nhãn `2` hoặc `3` lớp:** Bổ sung định nghĩa rõ ràng cho `can_tiet_giam` hoặc chuyển phép so đồng thuận liên môn về cặp chỉ số *cân bằng / cần điều tiết* thay vì so sánh nhãn `3` lớp của Bát Tự với nhãn `2` lớp của Tử Vi và Phong Thủy.
3. **Tách rõ lớp trung tính (`trung`) trong *So Đôi*:** Đề xuất giữ nguyên tương thích API cũ, bổ sung trường phụ nêu rõ `bt_neutral_tie` / `tv_zero_sum` và giải thích minh bạch vì sao điểm tổng hợp cộng cả trọng số `±8` lẫn `3 × net` (hoặc loại bỏ phần đếm đôi trong phiên bản tính điểm mới).

---

*Lưu ý phương pháp: Toàn bộ số liệu trong chuyên khảo được tính từ dữ liệu ngày sinh tổng hợp cố định trong `scripts/tu_vi_lab/kiem_dinh_hoi_tu_lien_mon.py` (`tests/tu_vi_lab/test_dot258_cross_paradigm_baseline.py`), không dùng bất kỳ dữ liệu cá nhân thật nào và giữ tôn trọng nguyên tắc đọc đồng dạng đa phái — không phán định số phận cứng.*

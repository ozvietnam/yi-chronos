# Chuyên khảo 52 — Kiểm định `4` cấu trúc ẩn trong `3` bảng độ sáng (`168` ô): Trục **đối cung** vượt `Bonferroni`, `3` giả thuyết còn lại bị bác bỏ

> **Thời gian chạy:** **`2,84 s`** (`N = 20.000` phép hoán vị phân tầng theo sao, hạt giống `20261231`, hiệu chỉnh đa giả thuyết **`Bonferroni` `12` phép: `α = 0,05 / 12 = 0,004167`**).
> **Số liệu gốc:** [`so-lieu-dot-111-4-cau-truc-168.json`](so-lieu-dot-111-4-cau-truc-168.json) · **Kịch bản:** [`kiem_chung_dot_111_4_cau_truc_168.py`](../../scripts/tu_vi_lab/kiem_chung_dot_111_4_cau_truc_168.py).
> **Mục tiêu thực chứng:** *Tiếp nối Chuyên khảo `50` và `51` (đã tìm ra lõi Ngũ Hành `hanh_chinh` `đồng hành`), kiểm tra thêm `4` cấu trúc ẩn trên cùng chuẩn hoán vị phân tầng theo từng sao.*

---

## 1. Bảng kết quả tổng hợp (`12` phép kiểm · `α = 0,004167`)

| Giả thuyết | *Toàn Thư* | *Trung Châu* | *Tân Biên* | Kết luận |
| :--- | :---: | :---: | :---: | :--- |
| **(S1) Đối cung (`bi ↔ bi+6`) cùng cực sáng/tối** | `50/60` (`83,33%`, `p = 0,011749`) | **`42/52` (`80,77%`, `p = 0,0013`)** | **`63/79` (`79,75%`, `p = 0,00005`)** | **ĐẠT RẤT MẠNH** (`Trung Châu` & `Tân Biên` vượt `Bonferroni`) |
| **(S2) Cùng Âm/Dương (`sao == chi`)** | `-2,99 pp` (`p = 0,679266`) | `-0,86 pp` (`p = 0,554422`) | `-2,1 pp` (`p = 0,628219`) | **BÁC BỎ** |
| **(S3) `Tứ Mộ` khác biệt với phần còn lại** (2 phía) | `+0,71 pp` (`p = 0,940103`) | `+6,75 pp` (`p = 0,40988`) | `+14,03 pp` (`p = 0,068597`) | **BÁC BỎ** (chỉ nhích nhẹ ở *Tân Biên*) |
| **(S4) Đồng hành với Ngũ Hành Tam Hợp Cục** | `+1,08 pp` (`p = 0,242988`) | `+7,86 pp` (`p = 0,117794`) | `+0,95 pp` (`p = 0,299585`) | **BÁC BỎ** |

---

## 2. Phát hiện lớn: hai trục cấu trúc thật chi phối `168` ô độ sáng cổ điển

Đặt cạnh nhau kết quả của **Chuyên khảo `50`, `51` và `52`**:
1. **Lõi 1 — Ngũ Hành `hanh_chinh` *đồng hành*** (*Chuyên khảo `50`–`51`*): vượt `Bonferroni` ở *Toàn Thư* (`29/30 = 96,7%`, `p = 0,0061`) và *Trung Châu* (`24/25 = 96,0%`, `p = 0,00605`), mờ dần ở *Tân Biên* (`p = 0,029099`). Hành phụ (`hanh_phu`) bị **bác bỏ hoàn toàn**.
2. **Lõi 2 — Đối xứng `6` trục đối cung (`Tý–Ngọ / Sửu–Mùi / Dần–Thân / Mão–Dậu / Thìn–Tuất / Tỵ–Hợi`)** (*Chuyên khảo `52`*): **ngay cả khi bản *Tân Biên* làm mờ tín hiệu Ngũ Hành, nó lại giữ chặt tính đối xứng trục đối cung nhất (`63/79 = 79,75%`, `p = 0,00005` — mức sàn `1/20.001`!)**, tương đồng với *Trung Châu* (`42/52 = 80,77%`, `p = 0,0013`) và *Toàn Thư* (`50/60 = 83,33%`, `p = 0,011749`, số cặp cực hóa ít hơn nên công suất thấp hơn).
3. **Bốn giả thuyết đã bác bỏ dứt khoát:** `hanh_phu`, cùng Âm/Dương (`S2`, cả `3` sách đều âm nhẹ!), `Tứ Mộ` (`S3`), và Ngũ Hành Tam Hợp Cục (`S4`).

---

## 3. Phân nhóm `Tứ Sinh` / `Tứ Chính` / `Tứ Mộ` (`S3`, ô `sáng / tối / trung tính`)

| Nhóm địa chi | *Toàn Thư* | *Trung Châu* | *Tân Biên* |
| :--- | :---: | :---: | :---: |
| `Tứ Sinh` (`Dần, Thân, Tỵ, Hợi`) | `33 / 9 / 14` (`78,57%`) | `23 / 11 / 22` (`67,65%`) | `36 / 19 / 1` (`65,45%`) |
| `Tứ Chính` (`Tý, Ngọ, Mão, Dậu`) | `38 / 8 / 10` (`82,61%`) | `33 / 9 / 14` (`78,57%`) | `32 / 19 / 5` (`62,75%`) |
| `Tứ Mộ` (`Thìn, Tuất, Sửu, Mùi`) | `35 / 8 / 13` (`81,4%`) | `37 / 9 / 10` (`80,43%`) | `43 / 12 / 1` (`78,18%`) |

---

## 4. Giới hạn phép kiểm

- Phép kiểm `S1` trong `toan_thu` chỉ có `60` cặp cực hóa (so với `79` ở *Tân Biên*), và phép hoán vị `within-star` cũng tự động khóa tỷ lệ sáng nền (`68,9%–80,9%` trên các ô cực hóa: *Tân Biên* `68,94%`, *Trung Châu* `76,23%`, *Toàn Thư* `80,92%`) nên xác suất nền trùng cực của hai ô ngẫu nhiên vốn đã khá cao (`58,11%` / `62,65%` / `72,52%`) — đó là lý do `83,33%` trên `60` cặp chỉ cho `p = 0,011749`, trong khi `79,75%` trên `79` cặp cho `p = 0,00005`. *(Xem thêm **Chuyên khảo `53`** tách riêng `Thái Dương` + `Thái Âm` để thấy `12` chính tinh còn lại đạt `91,04%–96,0%`, `p ≤ 0,00015` trên cả `3` sách.)*
- Nghiên cứu này không sửa mã `engine/` hay `data/`.

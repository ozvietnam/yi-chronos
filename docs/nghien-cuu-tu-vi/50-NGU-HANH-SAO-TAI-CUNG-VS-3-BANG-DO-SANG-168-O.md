# Chuyên khảo 50 — Kiểm định *Ngũ Hành* `sao_tai_cung()` × `3` bảng độ sáng (`168` ô, `20.000` phép hoán vị phân tầng theo sao)

> **Thời gian chạy:** **`3,16 s`** (`N = 20.000` phép hoán vị cố định hạt giống `20261231`, hiệu chỉnh đa giả thuyết `Bonferroni` `6` phép kiểm: **`α = 0,05 / 6 = 0,008333`**).
> **Số liệu gốc:** [`so-lieu-dot-106-ngu-hanh-168-va-paradigm.json`](so-lieu-dot-106-ngu-hanh-168-va-paradigm.json) · **Kịch bản:** [`kiem_chung_dot_106_ngu_hanh_168_va_paradigm.py`](../../scripts/tu_vi_lab/kiem_chung_dot_106_ngu_hanh_168_va_paradigm.py).
> **Tinh thần thực chứng:** *Phép hoán vị phân tầng theo từng sao (`within-star permutation`) khóa chặt độ sáng riêng của mỗi chính tinh, loại bỏ hoàn toàn nhiễu do những sao vốn sáng nhiều (như Tử Vi, Thiên Phủ). Kiểm định này trực tiếp trả lời câu hỏi gốc: liệu có quy luật Ngũ Hành thật ẩn sau bảng miếu–hãm cổ điển hay không.*

---

## 1. Kết quả chính: **`đồng hành` vượt ngưỡng `Bonferroni` ở *Toàn Thư* và *Trung Châu*, mờ dần ở *Tân Biên***

Với mỗi ô `(sao, chi)` trong `14 × 12 = 168` ô, đặt **`thuận = {đồng hành, cung sinh sao}`** và **`nghịch = {sao sinh cung, cung khắc sao}`**, tính tỷ lệ sáng trên các ô phân cực rõ `sáng / (sáng + tối)`:

| Bảng độ sáng | Tương phản | Chênh lệch (`pp`) | `p` toàn cục (1 phía) | `p` **phân tầng theo sao** (1 phía) | Vượt `Bonferroni` `α = 0,008333`? |
| :--- | :--- | :---: | :---: | :---: | :---: |
| ***Toàn Thư*** | `thuận` vs `nghịch` | **`+22,27 pp`** | `0,00215` | **`0,00765`** | **ĐẠT** |
| ***Toàn Thư*** | **`đồng hành`** vs còn lại | **`+20,43 pp`** | `0,00255` | **`0,0061`** | **ĐẠT** |
| ***Trung Châu*** | `thuận` vs `nghịch` | `+21,07 pp` | `0,00705` | `0,022699` | Chưa vượt |
| ***Trung Châu*** | **`đồng hành`** vs còn lại | **`+24,87 pp`** | `0,00265` | **`0,00605`** | **ĐẠT** |
| ***Tân Biên*** | `thuận` vs `nghịch` | `+11,75 pp` | `0,078846` | `0,153692` | Chưa vượt |
| ***Tân Biên*** | `đồng hành` vs còn lại | `+20,0 pp` | `0,013649` | `0,029099` | Chưa vượt |

Chi tiết số ô `(sáng / tối / trung tính)` theo `5` quan hệ Ngũ Hành:

| Quan hệ (`A = sao`, `B = đất cung`) | *Toàn Thư* | *Trung Châu* | *Tân Biên* |
| :--- | :---: | :---: | :---: |
| **`dong_hanh`** (sao = cung) | **`29 / 1 / 4`** (`96,7%` sáng) | **`24 / 1 / 9`** (`96,0%` sáng) | **`28 / 5 / 1`** (`84,8%` sáng) |
| **`b_sinh_a`** (cung sinh sao) | `23 / 3 / 6` | `22 / 5 / 5` | `21 / 11 / 0` |
| `a_khac_b` (sao khắc cung) | `18 / 6 / 8` | `16 / 8 / 8` | `20 / 10 / 2` |
| `b_khac_a` (cung khắc sao) | `20 / 7 / 11` | `16 / 8 / 14` | `22 / 14 / 2` |
| `a_sinh_b` (sao sinh cung) | `16 / 8 / 8` | `15 / 7 / 10` | `20 / 10 / 2` |

- **Kết luận trung thực đa tầng:**
  1. **Không phải ngẫu nhiên hoàn toàn!** Trong hai bảng cổ/kinh điển (*Toàn Thư* và *Trung Châu*), khi sao về **đúng hành đất cung (`đồng hành`)**, tỷ lệ sáng đạt **`29/30` (`96,7%`)** và **`24/25` (`96,0%`)** — vượt kiểm định hoán vị phân tầng theo sao và hiệu chỉnh `Bonferroni` `6` phép kiểm (`p = 0,0061` và `0,00605`).
  2. **Nhưng Ngũ Hành hành đơn KHÔNG giải thích trọn bảng `168` ô!** Tín hiệu ở bản hiện đại *Tân Biên* yếu đi rõ rệt (`thuận vs nghịch` còn `+11,75 pp`, `p = 0,153692`), khớp giả thuyết *có lõi Ngũ Hành cổ, sau đó chồng lớp ngoại lệ (Nhật Nguyệt, cách cục) và phai mờ dần khi chép lại qua nhiều đời*.

---

## 2. Mức lệch thực tế trong `engine/tu_vi/ngu_hanh_nen.py` (`sao_tai_cung()`)

Hàm `sao_tai_cung()` so sánh hành đơn của sao với bảng *Tân Biên* mặc định trên `168` ô:
- **Gắn cờ `ghi_chu_lech`:** **`45 / 168` ô (`26,79%`)**, gồm **`29` ô `miếu/vượng` nhưng hành nghịch** và **`16` ô `hãm/lạc` nhưng hành thuận**.
- **Top sao lệch nhiều nhất:** `Thất Sát` (`7`), `Liêm Trinh` (`5`), `Phá Quân` (`5`), `Thiên Cơ` (`5`), `Thiên Lương` (`4`, đồng hạng `Thiên Tướng` `4`).

---

## 3. Phân bố `60` Hoa Giáp của `engine/tu_vi/paradigm/`

- **`bac_tuoi()` (5 bậc tuổi cụ Thiên Lương):** phân bố đều tuyệt đối **`12 / 12 / 12 / 12 / 12`** (`20,0%` mỗi bậc).
- **`tam_hop_loc_ton()`:** **`12 / 60` (`20,0%`)** tuổi thuộc tam hợp hưởng Lộc Tồn, `48 / 60` (`80,0%`) không thuộc.
- **`is_nhan_cung()`:** **`15 / 168` ô (`8,93%`)** thuộc danh sách nhàn cung.

---

## 4. Giới hạn phép kiểm

- Kiểm định chỉ xét **hành chính (`hanh_sao`)**, chưa tách riêng hiệu ứng của hành phụ (`hanh_phu`, ví dụ `mộc / thủy`); bảng *Toàn Thư* từ `nhom_sang()` có điền `7` ô trống từ lời quyển `2` (`loi_quyen_2.bu`).
- Phép thử `within-star` là `1` phía theo đúng giả thuyết *thuận/đồng hành → sáng hơn* đã nêu trong `ngu_hanh_nen.py`; phép này khóa biên sao nhưng chưa khóa biên địa chi (`14` sao dùng chung `12` cung). Nếu lấy cận trên bảo thủ `2 × p_1` thì `đồng hành` là `0,0122` / `0,0121` và *Toàn Thư* `thuận vs nghịch` là `0,0153` (riêng `b_sinh_a` đứng riêng ở *Tân Biên* giảm về `65,62%`, ngang `a_sinh_b`/`a_khac_b` `66,67%`, củng cố rằng tín hiệu chính nằm ở `đồng hành`). Do đó kết quả nên được hiểu là **bằng chứng mạnh có hướng (`directional evidence`)**, không phải chứng minh đóng `100%` công thức gốc.

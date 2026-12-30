# Chuyên khảo 53 — Định lý tách đôi **Nhật–Nguyệt** & **`12` chính tinh** trong `3` bảng độ sáng (`168` ô): `96,0%` đối xứng chẵn (`p = 0,00005–0,00015`)

> **Thời gian chạy:** **`1,06 s`** (`N = 20.000` phép hoán vị phân tầng theo từng sao, hạt giống `20261231`, **`Bonferroni` `6` phép: `α = 0,05 / 6 = 0,008333`**).
> **Số liệu gốc:** [`so-lieu-dot-112-doi-cung-nhat-nguyet.json`](so-lieu-dot-112-doi-cung-nhat-nguyet.json) · **Kịch bản:** [`kiem_chung_dot_112_doi_cung_nhat_nguyet.py`](../../scripts/tu_vi_lab/kiem_chung_dot_112_doi_cung_nhat_nguyet.py).
> **Thành quả khép kín chuỗi `50 → 51 → 52 → 53`:** *Lý giải trực tiếp vì sao bảng miếu–hãm cổ điển trong Tử Vi Đẩu Số KHÔNG phải bịa đặt ngẫu nhiên cảm tính — và chỉ rõ chính xác `3` trục cấu trúc chi phối nó.*

---

## 1. Bảng chứng minh tách đôi `12` sao phi Nhật–Nguyệt vs `2` sao Nhật–Nguyệt

| Bảng độ sáng | **`12` sao phi Nhật–Nguyệt** (cùng cực `bi == bi+6`) | Sao hoàn hảo (`0` lệch) | `p` (`within-star`) | Vượt `Bonferroni` `α = 0,008333`? | **`Thái Dương + Thái Âm`** (phản đối xứng `bi ≠ bi+6`) | Tỷ trọng trong mọi cặp lệch của `14` sao | `Dương(i) ≠ Âm(i)` cùng chi | `p` (`bi ≠ bi+6`, `within-star`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| ***Toàn Thư*** | **`48 / 50` (`96,0%`)** | **`10 / 12`** | **`0,0001`** | **VƯỢT (`83×` nhỏ hơn `α`)** | `8 / 10` (`80,0%`) | **`80,0%`** (`8/10`) | **`9 / 10` (`90,0%`)** | `0,073996` (mẫu nhỏ) |
| ***Trung Châu*** | **`42 / 46` (`91,3%`)** | **`8 / 12`** | **`0,00015`** | **VƯỢT (`55×` nhỏ hơn `α`)** | **`6 / 6` (`100,0%`)** | **`60,0%`** (`6/10`) | **`7 / 7` (`100,0%`)** | `0,034898` (mẫu nhỏ) |
| ***Tân Biên*** | **`61 / 67` (`91,04%`)** | **`8 / 12`** | **`0,00005`** | **VƯỢT (chạm sàn `1/20.001`)** | `10 / 12` (`83,33%`) | **`62,5%`** (`10/16`) | **`10 / 12` (`83,33%`)** | `0,061447` (mẫu nhỏ) |

- **Trong *Toàn Thư* (nhà Minh):** trên cả `12` chính tinh ngoài Mặt Trời/Mặt Trăng, **chỉ duy nhất `2` cặp lệch cực** (`Thiên Lương` `Dần–Thân` và `Thiên Đồng` `Tý–Ngọ`); **`10 / 12` sao còn lại đối xứng chẵn `100,0%`**! *(Kiểm độ bền khi loại các sao toàn sáng `T=0` — `4` sao ở *Toàn Thư*, `2` sao ở *Trung Châu*/*Tân Biên*: tỷ lệ cùng cực vẫn đạt `90,00%–93,33%`, đều `p = 0,0001`.)*
- **Ở `Thái Dương` & `Thái Âm`:** chúng tạo thành **`60,0%–80,0%` tổng số cặp bất đối xứng của cả bảng `14` sao**, và **nghịch cực nhau trực tiếp** (`9/10` ở *Toàn Thư*, **`7/7 = 100,0%`** ở *Trung Châu*, `10/12` ở *Tân Biên*) — khớp hoàn hảo nhịp ngày/đêm thiên văn. *(Trung thực thống kê: vì chỉ có `2` sao × `6` trục = `6–12` cặp cực hóa, kiểm định hoán vị riêng `2` sao có `p = 0,0349–0,0740`, mang tính **bằng chứng cấu trúc gợi ý mạnh**, chưa đủ công suất vượt `Bonferroni` `α = 0,008333`.)*

---

## 2. Tổng kết giải mã `168` ô độ sáng (*Chuyên khảo `50` → `53`*)

| Nhóm | Kết luận thực chứng |
| :--- | :--- |
| **`3` quy luật cấu trúc THẬT** | (1) **Đối xứng chẵn `180°` của `12` sao phi Nhật–Nguyệt:** **`91,04%–96,0%`**, `p = 0,00005–0,00015` trên **cả `3` sách**; (2) **Phản đối xứng ngày–đêm của `Thái Dương`/`Thái Âm`:** `80%–100%` nghịch cực (`83,33%–100%` `Dương ≠ Âm`); (3) **Ngũ Hành `hanh_chinh` *đồng hành*:** `96,7%` (*Toàn Thư*, `p = 0,0061`) và `96,0%` (*Trung Châu*, `p = 0,00605`), mờ dần ở *Tân Biên* (`p = 0,0291`). |
| **`4` giả thuyết BÁC BỎ** | (1) `hanh_phu` ở `3` sao song hành (*Chuyên khảo `51`*); (2) Cùng Âm/Dương (`S2`); (3) `Tứ Mộ` (`S3`); (4) Ngũ Hành Tam Hợp Cục (`S4`) (*Chuyên khảo `52`*). |

---

## 3. Giới hạn phép kiểm

- Nghiên cứu này kiểm tra tính cực hóa `sáng / tối` (bỏ qua ô `bình` / trống / `nhàn`), không tuyên bố công thức sinh chính xác cả `5` cấp `miếu / vượng / đắc / bình / hãm`.
- Cặp `Thái Dương` ↔ `Thái Âm` chỉ có `6–12` cặp cực hóa trên từng sách nên cần nêu rõ độ lớn hiệu ứng (`80%–100%`) đi kèm `p = 0,0349–0,0740` (không phóng đại thành vượt `Bonferroni`).
- Không sửa mã `engine/` hay `data/`.

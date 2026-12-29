# Giải Phẫu Thực Chứng Chặng 2 — Tình Duyên · Liên Môn · `gieo_duyen._pair_score`

> **Nguồn số liệu:** [so-lieu-chang-2.json](./so-lieu-chang-2.json) (`10.000` cặp `gieo_duyen._pair_score`, `600` lá `cham_cap` = `300` nữ + `300` nam, `10.000` cặp ghép đôi, `200` lá `hon_nhan_song_phai`; chạy `2,48` giây). *(Lưu ý: `so-lieu-chang-2.json` lưu số đo gốc **TRƯỚC vá** để đối chiếu minh bạch.)*

## 1. Bảng Đối Chiếu Trước → Sau

| Hạng mục kiểm định | TRƯỚC vá | SAU vá | Kết luận |
| --- | ---: | ---: | --- |
| `_pair_score(a, b) != _pair_score(b, a)` trên `10.000` cặp trộn `classical/balanced` | **`2.513 / 10.000` (`25,13%`)** | **`0 / 10.000` (`0,00%`)** | Diệt lỗi bất đối xứng phụ thuộc thứ tự truyền tham số |
| Ma trận `5×5` Nạp Âm `_nap_am_points` bất đối xứng | **`0 / 25`** | **`0 / 25`** | Đã đối xứng sẵn |
| `cham_cap` `L4 + L5` (tỷ lệ nền `Base Rate`) | Nữ `1,00%` (`3/300`) · Nam `2,00%` (`6/300`) · Cặp `2,82%` | Giữ nguyên | **Không** có lạm phát `L4–L5` (cơ chế `doi_chieu_cheo` đã hạ `31/600 = 5,17%`) |
| `cham_cap` tỷ lệ gắn cờ `ranh_gioi` (`600` lá) | **`463 / 600` (`77,17%`)** *(gồm `248` lá `L1`!)* | **`214 / 600` (`35,67%`)** *(chỉ `L3` hoặc có core cấp cao hơn)* | Giảm `41,50` điểm % ảo giác `Barnum` "ai cũng giáp ranh" |
| `hon_nhan_song_phai` mục `5` (*lực Thê tinh*) gắn `đồng_tham` | **`186 / 200`** *(dù `187/200` rỗng vế Tử Vi!)* | **`6 / 200`** (`187/200` báo trung thực `một_phía`) | Diệt `đồng_tham` ảo khi thiếu tín hiệu |
| `hon_nhan_song_phai` mục `6` (*Hợp đôi*) gắn `đồng_tham` | **`200 / 200` (`100%`)** *(dù `125/200` rỗng vế Tử Vi!)* | **`75 / 200`** (`125/200` báo trung thực `một_phía`) | Diệt đồng thuận giả |
| `hon_nhan_song_phai` mục `8` (*Con cái*) gắn `đồng_tham` | `111 / 200` *(dù `5/200` rỗng vế Tử Vi!)* | **`106 / 200`** (`5/200` báo trung thực `một_phía`, `dị_tham 89`) | Xóa `5` ca đồng thuận ảo |
| `hon_nhan_song_phai` mục `12` (*Định khắc giờ sinh*) gắn `dị_tham` / `đồng_tham` | `dị_tham 143` · `đồng_tham 57` *(dù `147/200` rỗng vế Tử Vi!)* | `dị_tham 6` · `đồng_tham 47` (`147/200` báo `một_phía`) | Chấm dứt kết luận chéo khi thiếu văn bản vế đối ứng |

## 2. Phân Bố Tỷ Lệ Nền (`Base Rate`) `cham_cap` (`600` lá)

- **Nữ (`300` lá):** `L1: 135 (45,0%)` · `L2: 37 (12,3%)` · `L3: 125 (41,7%)` · `L4: 3 (1,0%)` · `L5: 0 (0,0%)`.
  - Nguyên nhân `L3` chiếm `41,7%` ở nữ (so với `29,7%` ở nam): `tq_vuong_co_che_hoa` (`88` nữ vs `45` nam), `sao_cuong_bien_ham` (`29` nữ vs `33` nam), `ha_tu_L4_doi_chieu_cheo` (`14` nữ vs `17` nam).
- **Nam (`300` lá):** `L1: 162 (54,0%)` · `L2: 43 (14,3%)` · `L3: 89 (29,7%)` · `L4: 6 (2,0%)` · `L5: 0 (0,0%)`.
- **10.000 cặp nam–nữ (`max(L_nam, L_nữ)`):** `L1: 23,90%` · `L2: 15,44%` · `L3: 57,84%` · `L4: 2,82%` · `L5: 0,00%`.
- **Gốc lỗi đã vá thêm ở `hon_nhan_song_phai.py`:**
  - Dòng `451` (`_asp9_cha_me`): toán tử ba ngôi `("thuan" if p72.get("is_cat") else "thuan")` trả `"thuan"` cho cả hai nhánh → sửa phân nhánh `cang` khi `p72.detected` và không cát, `None` khi không có cờ.
  - Dòng `613` và `615`: gán `lead_dir`/`cross_dir` bằng hướng tổng ngay cả khi văn bản vế đó rỗng (`FALLBACK_USER`) → nay chỉ gán hướng khi có văn bản thật, nếu không ép về `None` (`một_phía`).

## 3. Bảng Phân Loại 3 Cột

| 1. Đã chứng minh chắc chắn | 2. Giả thuyết mở | 3. Lỗi đã diệt / Mê lầm bỏ |
| --- | --- | --- |
| - `_pair_score` sau vá giao hoán `100%` (`0/10.000` lệch).<br>- `L4+L5` thấp (`1%` nữ / `2%` nam), không bị lạm phát.<br>- Đối chiếu chéo hạ cấp hoạt động đúng (`31/600 = 5,17%`). | - Kiểm chứng ngoại mẫu vì sao `tq_vuong_co_che_hoa` lệch giới (`88` nữ vs `45` nam) và cân nhắc bổ sung vế Tử Vi cho mục `5, 6, 12` để giảm `một_phía` (`62,5%–93,5%`).<br>- Mục `9` (*Cha mẹ/anh em*) vẫn `200/200 đồng_tham` do cả hai phái hầu như luôn trả `"thuan"` nền — cần đo độ nhạy bằng tín hiệu lục thân riêng. | - **ĐÃ DIỆT:** bất đối xứng `trung_cung_mode` (`25,13%` cặp).<br>- **ĐÃ GIẢM `Barnum`:** `ranh_gioi` `77,17% → 35,67%`.<br>- **ĐÃ DIỆT:** `đồng_tham` / `dị_tham` ảo trên `FALLBACK_USER` ở mục `5, 6, 8, 12` và nhánh ternary chết dòng `451`. |

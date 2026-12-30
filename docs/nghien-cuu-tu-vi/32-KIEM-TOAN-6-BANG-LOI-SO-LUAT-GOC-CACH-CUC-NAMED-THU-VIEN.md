# 32. Kiểm Toán `6` Bảng Dữ Liệu Lõi Tử Vi (`so_luat_goc`, `cach_cuc_named`, `thu_vien`, `10_buoc_luan`, `chinh_tinh`, `sao_dinh_nghia_co_nguon`)

Nghiên cứu **Đợt 60** của **Viện Tử Vi Thực Chứng & Tự Điển (`yi-tu-vi`)** khép kín kiểm toán toàn vẹn cho `6` bảng lõi còn lại trong `data/tu_vi/` chưa từng có chuyên khảo riêng trong `tu_vi_lab/`. Mọi số liệu gốc lưu tại `docs/nghien-cuu-tu-vi/so-lieu-dot-60-6-bang-loi.json`, tái lập bằng `scripts/tu_vi_lab/kiem_chung_dot_60_6_bang_loi.py` (không dùng mô hình ngôn ngữ, không suy diễn số phận).

---

## 1. Bảng tổng hợp kết quả kiểm toán `6` bảng lõi

| Tệp dữ liệu | Quy mô | Kết quả toàn vẹn | Ghi chú cấu trúc |
| --- | ---: | --- | --- |
| `so_luat_goc.json` | **`86`** luật an sao | **`98 / 98`** tham chiếu hàm Python hợp lệ; **`0`** mã sách sai; **`0`** khuyết `nguon` / `phep`; **`0`** trùng tên | `8` mã sách (`AB, DS, HS, ML, TB, TC, TH, TT`); `28` luật có nguyên văn chữ Hán (`chu`), `58` chưa chép `chu`; `23` luật ghi dị biệt phái (`khac`); `3` mục `khong_phai_phep_an` |
| `cach_cuc_named.json` | **`40`** cách cục | **`0`** trùng `slug`; **`0`** `condition_type` sai; **`17 / 17`** mục thiếu `nguon` đều thuộc `THEO_SACH` (`missing_nguon_and_not_theo_sach = []`) | Dùng `21 / 23` loại điều kiện (`2` loại khai báo chưa dùng: `hoa_all_in_tu_chinh_of_star`, `tuan_triet_at_chi`); `loai`: `cat: 23`, `hung: 12`, `trung_tinh: 3`, `hung_hoa_cat: 2`; `4` `match_rule = null`; `2` thuộc `THEO_KHOP_LA` |
| `thu_vien.json` | **`59`** nguồn | **`0`** trùng `ma` | `45` tệp chữ sẵn, `10` bản quét OCR, `4` nguồn không có trang cố định (`trang = null`: `tuvi-bon-ba-tiktok`, `tu-vi-huy-tuan-tiktok`, `nguyet-do-so-menh-tiktok`, `tu_vi_tianji`); `12` nguồn có `bo_y`, `9` có `ban_chep`, `5` có `trang_hong` |
| `10_buoc_luan.json` | **`10`** bước (`1..10`) | Đủ `name_vi`, `name_zh`, `description`, `engine_module` (chuỗi không rỗng; chưa kiểm `import` tự động) cho **`10 / 10`** bước | Chỉ bước `1` có trường `source_detail` riêng; **`8` bước (`2–3`, `5–10`) lưu `key_factors`**, riêng **bước `4` lưu `covered_by: "Q2"`** |
| `chinh_tinh.json` | **`14`** chính tinh | **`14 / 14`** mã sao duy nhất | `thuoc_dau`: `Nam Đẩu: 6`, `Bắc Đẩu: 5`, `Nam Bắc Đẩu: 3`; `am_duong`: `âm: 8`, `dương: 6`; `ngu_hanh`: `thủy: 4`, `thổ: 3`, `hỏa: 2`, `mộc: 1`, `kim: 1` và `3` sao lưỡng hành; trường thưa: `uy_che` (`13` trống), `lac_dia` (`12` trống), `bias_nam_sinh` (`7` trống) |
| `sao_dinh_nghia_co_nguon.json` | `3` + `14` + `6` | **`14 / 14`** mục `registry_14_chinh_tinh` là chuỗi không rỗng | `3` định nghĩa chi tiết (`Lộc Tồn`, `Thiên Phủ`, `Thiên Tướng`); `6` mục `chan_ly_pho_quat` |

---

## 2. Chi tiết các điểm cần lưu ý (không phải lỗi chạy thật)

1. **`so_luat_goc.json` (`58 / 86` luật chưa có `chu` chữ Hán):** toàn bộ `86` luật đều đã gắn `phep`, `nguon` và `98 / 98` hàm thực thi thật (`an_sao.*`, `paradigm.*`). Việc bổ sung câu quyết chữ Hán (`chu`) cho `58` luật còn lại là hạng mục làm giàu học liệu, không chặn vận hành.
2. **`cach_cuc_named.json`:**
   - `4` mục để `match_rule = null`: gồm `1` mục nằm trong `THEO_SACH` (`phong_luu_thai_truong`) và `3` mục có `nguon` + `di_biet` chủ đích không tự khớp (`loc_trung_diep`, `nguong_dien_trieu_dau`, `tu_ma`).
   - `2` loại điều kiện khai báo trong `_meta.condition_types` chưa được luật nào gọi: `hoa_all_in_tu_chinh_of_star`, `tuan_triet_at_chi`.
   - Đối chiếu với `engine/tu_vi/cach_cuc_named.py:232` (`THEO_SACH`): cả **`17 / 17`** cách thiếu trường `nguon` trong JSON đều đã chuyển sang lấy điều kiện trực tiếp từ *Toàn Thư* quyển 1 (`THEO_SACH`), tuân thủ đúng `_meta.limitation`.
3. **`thu_vien.json`:** `4` nguồn có `trang = null` và `cach_doc = null` gồm `3` kênh video TikTok và `1` bản văn chữ Hán trực tuyến (`tu_vi_tianji` — *«Thiên Kỷ», phần Tử Vi* của Nghê Hải Hạ), đều không phải sách in phân trang cố định.
4. **`10_buoc_luan.json`:** chỉ kiểm chuỗi `engine_module` không rỗng (`5` đường dẫn ghi cũ không còn khớp trực tiếp tệp/gói hiện hành: `engine.chronos`, `engine.tu_vi.cach_cuc_dict`, `engine.tu_vi.analyzer.dai_van_annotate`, `engine.tu_vi.analyzer.luu_nien`, `engine.tu_vi.analyzer.phe_menh`); có thể bổ sung `source_detail` cho bước `2–10` ở các đợt biên khảo tiếp theo. *(Tham chiếu chéo: `18-...md` từng nhắc `10_buoc_luan.json`, `16-...md` từng kiểm `chan_ly_pho_quat.tam_hop_ngu_hanh_sinh` trong `sao_dinh_nghia_co_nguon.json`.)*

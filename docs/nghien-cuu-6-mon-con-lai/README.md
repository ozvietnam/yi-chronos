# Viện Nghiên Cứu Thực Chứng — Kiểm Định Toán Học 6 Môn Còn Lại

Thư mục lưu **báo cáo kiểm định đại số / lịch pháp** cho `6` môn (*Lục Hào*, *Mai Hoa*, *Hoàng Cực*, *Liên Hoa*, *Thần Số*, *Đông Y*) cùng đồng bộ `tuổi mụ âm lịch` và rào chắn múi giờ (`ADR-0040`).

> **Lưu ý mốc đo:** Báo cáo [01-KIEM-DINH-TOAN-HOC-6-MON-CON-LAI.md](01-KIEM-DINH-TOAN-HOC-6-MON-CON-LAI.md) phản ánh ảnh chụp đo ngày **`2026-12-29`**. Một mục còn mở tại ngày đo (*`cast_luc_hao` gán cứng hào `Thế = 3, Ứng = 6`*) hiện đã được cập nhật trên `main` (`engine/luc_hao/cast.py:103-104` đã lấy trực tiếp `primary_jingfang.shih_yao_position` và `ying_yao_position`).

## Mục Lục

| Chuyên khảo | Báo cáo | Số liệu JSON | Script tái lập | Kiểm thử |
| --- | --- | --- | --- | --- |
| **01 — Kiểm Định Toán Học 6 Môn Còn Lại** (`2026-12-29`) | [01-KIEM-DINH-TOAN-HOC-6-MON-CON-LAI.md](01-KIEM-DINH-TOAN-HOC-6-MON-CON-LAI.md) | [so-lieu-6-mon.json](so-lieu-6-mon.json) | `scripts/audit_6_schools_lab/kiem_chung_6_mon.py` | `tests/test_m7_tuoi_mu_adr0040_and_6schools.py` |

## 6 Kết Quả Kiểm Chứng Chính

1. **Lục Hào (`64 × 8 × 60`):** `8` cung × `8` quẻ cân bằng, `64/64` Nạp Giáp đủ `6` hào, `64/64` `|Thế − Ứng| = 3`, `64/64` Phục thần bù đủ `5` Lục Thân. Đã vá *Tuần Không* từ `10/60 → 60/60` qua `void_branches_for_day_pillar(day_stem, day_branch)` và bỏ hàm `luc_than_of` trùng lặp.
2. **Mai Hoa (`8×8` & `64×6 = 384`):** đối xứng ngược Thể–Dụng `64/64`; khớp chéo Hỗ/Biến giữa hai động cơ `384/384`; Càn/Khôn mượn Hỗ từ Biến `12/12`; kiểm thử tháng `6` nhuận `2025-07-30T09:00` đạt.
3. **Hoàng Cực (`129.600` năm):** bất biến Nguyên–Hội–Vận–Thế `129.600/129.600` năm (`12` Hội, `360` Vận, `4.320` Thế); mốc năm `304` CN khớp Thế `2245`, Vận `188`, Hội `7`, năm `1` trong Thế; biên trung thực `nam_que` giữ `32/32` năm `1988–2019` trả `None`.
4. **Liên Hoa (`64 × 2 = 128` bộ):** tất định `128/128`, đủ ngũ hành tham chiếu `TA` và nhãn *Lục Thân Không Thời* (`[5, 9, 13]`).
5. **Thần Số (`Campbell 1931`):** chuẩn hóa dấu Việt `3/3`, Pytago `26` chữ (`1..9`), Chaldean `26` chữ (`1..8`, không có `9`), rào chắn bản quyền `locked_clean` với `0` đoạn nguyên văn dài (`>220` ký tự) rò rỉ.
6. **Đông Y (`60/60` Hoa Giáp):** Thái Quá `30/60`, Bất Cập `30/60`, đối xung cặp chi `+6 mod 12` cùng *Tư Thiên* `60/60`, phép đối hợp *Tư Thiên ↔ Tại Tuyền* `+3 mod 6` đạt `60/60`; đồng bộ `tuổi mụ = 38` và `0` lời gọi `ZoneInfo` động ngoài `doi_gio`.

## Chỉ Mục Liên Quan

- [Lục Hào · Mai Hoa · Liên Hoa](../nghien-cuu-luc-hao-mai-hoa-lien-hoa/README.md)
- [Đông Y · Hoàng Cực · Thần Số 200 Năm](../nghien-cuu-dong-y-hoang-cuc-than-so/README.md)
- [Ấn bản PDF Thần Số Học tổng hợp](../../data/published/than-so-thuc-chung-tong-hop-v1.0.pdf) (`7` trang A4, `24` mục lục, `PUBLIC-DOMAIN`)

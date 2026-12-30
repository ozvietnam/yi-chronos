# Báo cáo Đợt 3 Đón Tết: So sánh 6 Trường Phái Tử Vi & Hợp Tuổi Đầu Năm (`3.600` cặp Hoa Giáp)

- **Mô-đun:** [`engine/tu_vi/so_sanh_6_phai_hop_tuoi.py`](../../engine/tu_vi/so_sanh_6_phai_hop_tuoi.py) (`0-LLM`, `Zero-PII`, giao hoán tuyệt đối).
- **Kiểm thử:** [`tests/test_tu_vi_6_phai_hop_tuoi.py`](../../tests/test_tu_vi_6_phai_hop_tuoi.py) (`2 passed in 0.13s`).

## 1. Ma trận đồng thuận độ sáng thực tế trên 3 bảng sách đã chép

| Cặp sách đối chiếu | Số ô chung | Số ô khớp y hệt | Tỷ lệ khớp |
|---|---:|---:|---:|
| `tan_bien` ↔ `toan_thu_zh` | `161` | **`54`** | **`33,54%`** |
| `tan_bien` ↔ `trung_chau` | `168` | **`61`** | **`36,31%`** |
| `toan_thu_zh` ↔ `trung_chau` | `161` | **`102`** | **`63,35%`** |

*(Ghi chú: ô `('Phá Quân', 'Mùi')` đánh dấu `ghi_hai_lan` trong `ghi_chu_ban_in` của `do_sang_toan_thu_zh.json` được loại ra thay vì đoán ngầm, khớp đúng `TT_161` của báo cáo 01.)*

- Đối chiếu đủ **`6` trường phái** (`mac_dinh`, `toan_thu_gian_the`, `toan_thu_ban_dich`, `trung_chau`, `thien_luong`, `dang_son`), chỉ rõ bất đồng Tứ Hóa ở **3 can `Mậu, Canh, Nhâm`**; riêng ẩn dụ trường khí phái *Đằng Sơn* luôn gắn cờ **`metaphor_not_proof`**.

## 2. Tỷ lệ nền thật Hợp Tuổi Đầu Năm (`144` cặp Địa Chi & `3.600` cặp Hoa Giáp)

- **Kiểm giao hoán:** `asymmetry_violations = 0 / 3.600` (`hop_tuoi_dau_nam(a, b) == hop_tuoi_dau_nam(b, a)` khớp từng byte).
- **144 cặp Địa Chi (`12 × 12`):** `trung_tinh 72 (50,00%)` · `tam_hop 24 (16,67%)` · `dong_chi 12 (8,33%)` · `luc_hop 12 (8,33%)` · `luc_xung 12 (8,33%)` · `luc_hai 12 (8,33%)`.
- **3.600 cặp Hoa Giáp (`60 × 60`, `1960–2019`):** `can_bang_trung_tinh 1.950 (54,17%)` · `tuong_tro_cao 1.160 (32,22%)` · `can_giao_tiep_kheo 490 (13,61%)`.

> **Khuyến nghị `ADR-0002`:** Tuyệt đối không dùng nhãn `Lục Xung` (`8,33%` nền ngẫu nhiên) hay `Lục Hại` (`8,33%`) để kiêng kỵ xông đất hay phán rạn nứt đầu năm.

# 08 — Đợt 6: Kiểm định bất biến ánh sáng & cự ly (`Ngũ Nhạc · Tam Đình`)

> **Dữ liệu hoàn toàn tổng hợp (không chứa ảnh/dữ liệu người thật).** Tái lập bằng `scripts/nhan_tuong_lab/dot6_invariance_lab.py`.

## 1. Tóm tắt kết quả đo thật

- Tổng ma trận thử nghiệm: **20 cấu hình** (5 mức ánh sáng × 4 cự ly `30–180 cm`).
- Độ lệch mặt phẳng đầu mũi hiệu chuẩn theo mô hình lỗ kim Ward (2018): **`81.22 mm`** (khớp mức phóng đại mũi `+29,7%` ở `30 cm` so với chuẩn `150 cm`).
- Cổng khóa méo góc chụp gần (`<= 50 cm`): bắt trúng **`10/10`**, báo nhầm ở `>= 100 cm`: **`0/10`**.
- Cổng khóa ánh sáng kém (tối, ngược sáng, ám vàng gắt, tương phản phẳng): bắt trúng **`16/16`**, báo nhầm ở ánh sáng tự nhiên đều: **`0/4`**.
- Chỉ số đối xứng ảnh chuẩn (`180 cm`, ánh sáng tự nhiên): **`0.998`**.

## 2. Bảng chi tiết 20 phép đo

| Cự ly (cm) | Điều kiện sáng | Phóng đại mũi lý thuyết (%) | Khóa selfie | Khóa sáng kém | Nguồn Tam Đình |
|---:|---|---:|:---:|:---:|---|
| 30 | `daylight_even` | +29.7% | Có | Không | `image_ram_proxy_blocked_selfie` |
| 30 | `dim_indoor` | +29.7% | Có | Có | `image_ram_proxy_blocked_selfie` |
| 30 | `harsh_backlight` | +29.7% | Có | Có | `image_ram_proxy_blocked_selfie` |
| 30 | `strong_warm_cast` | +29.7% | Có | Có | `image_ram_proxy_blocked_selfie` |
| 30 | `flat_low_contrast` | +29.7% | Có | Có | `image_ram_proxy_blocked_selfie` |
| 50 | `daylight_even` | +12.93% | Có | Không | `image_ram_proxy_blocked_selfie` |
| 50 | `dim_indoor` | +12.93% | Có | Có | `image_ram_proxy_blocked_selfie` |
| 50 | `harsh_backlight` | +12.93% | Có | Có | `image_ram_proxy_blocked_selfie` |
| 50 | `strong_warm_cast` | +12.93% | Có | Có | `image_ram_proxy_blocked_selfie` |
| 50 | `flat_low_contrast` | +12.93% | Có | Có | `image_ram_proxy_blocked_selfie` |
| 100 | `daylight_even` | +2.95% | Không | Không | `image_ram_skin_roi` |
| 100 | `dim_indoor` | +2.95% | Không | Có | `image_ram_skin_roi` |
| 100 | `harsh_backlight` | +2.95% | Không | Có | `image_ram_skin_roi` |
| 100 | `strong_warm_cast` | +2.95% | Không | Có | `image_ram_proxy` |
| 100 | `flat_low_contrast` | +2.95% | Không | Có | `image_ram_skin_roi` |
| 180 | `daylight_even` | +-0.95% | Không | Không | `image_ram_skin_roi` |
| 180 | `dim_indoor` | +-0.95% | Không | Có | `image_ram_skin_roi` |
| 180 | `harsh_backlight` | +-0.95% | Không | Có | `image_ram_skin_roi` |
| 180 | `strong_warm_cast` | +-0.95% | Không | Có | `image_ram_proxy` |
| 180 | `flat_low_contrast` | +-0.95% | Không | Có | `image_ram_skin_roi` |

## 3. Khuyến nghị sản phẩm
- Giữ nguyên ngưỡng khóa góc chụp gần ở `<= 50 cm` và hướng dẫn người dùng đứng cách máy **`~1,5 m`** dưới ánh sáng ban ngày đều hai bên.
- Khi người dùng chụp ngược sáng hoặc ám đèn vàng gắt, tự động tạm gác nhận xét sắc mặt quang học thay vì đoán bừa.
- Mọi nhận định tuân thủ thứ bậc `Hình < Khí < Thần < Tâm`, không đánh giá sang hèn hay chẩn đoán bệnh lý từ ảnh.

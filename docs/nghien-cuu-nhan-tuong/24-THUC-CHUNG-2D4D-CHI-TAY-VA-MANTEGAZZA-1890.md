# Báo cáo 24 — Kiểm chứng thực chứng 2D:4D, Chỉ tay cơ học & Mantegazza (1890)

> **Phạm vi:** Tái lập hoàn toàn bằng `scripts/nhan_tuong_lab/kiem_chung_2d4d_va_chi_tay.py` và khóa kiểm thử tại `tests/test_nhan_tuong_empirical_2d4d_palm.py`. Toàn bộ kiểm toán chạy trên 4 hồ sơ tổng hợp `0` dữ liệu cá nhân.

## 1. Vì sao không thể đoán tính cách hay năng lực từ một phép đo `2D:4D`?

Để tránh suy diễn từ những con số chênh lệch trung bình nhỏ, ta tính trực tiếp độ chồng lấp hai phân phối chuẩn lý thuyết (`OVL = 2Φ(−|d|/2)`) và xác suất phân biệt cặp ngẫu nhiên (`AUC = Φ(d/√2)`) trên dải kích thước hiệu ứng thường được nêu cho chênh lệch `2D:4D` (Hönekopp & Watson, 2010 — đây là **minh họa phân phối chuẩn lý thuyết**, không suy diễn thành khẳng định tuyệt đối cho từng cá nhân):

| Cohen's `d` giả định | Độ chồng lấp (`OVL`) | Xác suất phân biệt (`AUC`) | Ý nghĩa thực tế |
|---:|---:|---:|---|
| `0.35` | `86,11%` | `59,77%` | Gần 9/10 vùng phân phối trùng nhau hoàn toàn |
| `0.40` | `84,15%` | `61,14%` | Nhỉnh hơn tung đồng xu (`50%`) khoảng 11 điểm phần trăm |
| `0.46` | `81,81%` | `62,75%` | Vẫn quá chồng lấp để gán nhãn cho bất kỳ cá nhân nào |

## 2. Suy giảm tín hiệu khi người dùng tự đo trên ảnh điện thoại

Khi độ tin cậy tự đo chỉ đạt xấp xỉ `0,46` (theo cảnh báo của hệ thống dẫn từ Hönekopp & Watson, 2010), hệ số suy giảm tương quan lý thuyết là `√0,46 ≈ 0,6782`:

| Tương quan thật giả định (`r_true`) | Tương quan quan sát (`r_obs`) | Phương sai giải thích (`R²`) |
|---:|---:|---:|
| `0.10` | `0.0678` | **`0,46%`** |
| `0.15` | `0.1017` | `1,035%` |
| `0.20` | `0.1356` | `1,84%` |

Kết luận thực chứng: ngay cả khi tồn tại liên hệ yếu trong phòng thí nghiệm, phép tự đo một lần trên ảnh điện thoại chỉ giải thích khoảng **0,5%–1,8%** biến thiên — tuyệt đối không đủ cơ sở phán tính cách, năng lực lãnh đạo hay mức chịu rủi ro.

## 3. Kiểm toán 4 hồ sơ bàn tay tổng hợp qua động cơ thật (`phan_tich_nhan_tuong`)

| Hồ sơ tổng hợp | Tỷ lệ `2D:4D` | Số cảnh báo bật | Lọt thuật ngữ máy | Lưu đĩa |
|---|---:|---:|---:|---|
| `right_self_measured` | `0.972` | 1 (cảnh báo tự đo) | 0 | `false` |
| `left_self_measured` | `1.007` | 2 (tự đo + tay trái) | 0 | `false` |
| `right_calibrated_band` | `1.042` | 0 (trong chuẩn, đo chuẩn) | 0 | `false` |
| `outlier_ratio` | `1.286` | 2 (tự đo + ngoài dải `[0.80, 1.15]`) | 0 | `false` |

Cùng với cảnh báo của Galton (1892) rằng nếp gấp lòng bàn tay là dấu co duỗi cơ học (*lines of most frequent flexure*), kết quả này củng cố ranh giới **không đo tuổi thọ, bệnh tật hay định mệnh qua đường chỉ tay**.

## 4. Cầu nối sang ấn phẩm #11 (*Paolo Mantegazza, 1890*)

Cuối thế kỷ XIX, bác sĩ thần kinh Ý Paolo Mantegazza (*Physiognomy and Expression*, 1890 — PR `#785`, 11 trang A5, 8 chuyên khảo) tiếp nối Darwin (1872) và đưa ra tuyên bố tương đồng sâu sắc: **cảm xúc đơn lẻ hiếm khi xuất hiện thuần nhất trên gương mặt; nét biểu cảm luôn là hợp lực giữa nhiều trạng thái và yếu tố làm nhiễu** (*Ch. XIX*). Bởi vậy, mọi kênh Hình tĩnh — dù là diện tướng, chỉ tay hay tỷ lệ ngón tay — luôn phải xếp dưới **`Khí sắc < Thần thái < Tâm & Ngôn hành`**.

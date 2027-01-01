# ADR-0055 — Đồng bộ `10×12=120` Hình tượng Mùa sang Chu Dịch (12 Quẻ Tiêu Tức) & Đông Y (*Nội Kinh*)

- **Ngày:** 2027-01-01
- **Trạng thái:** Đang triển khai (Đợt 287: dựng `engine/bat_tu/seasonal_bridges.py` liên thông 3 môn)
- **Liên kết:** Nối tiếp `ADR-0052`, `ADR-0053`, `ADR-0054`.

## Quyết định 1 — Giữ nguyên biên bảo mật `HTTP 401` trên `POST /api/bat-tu/holistic`
- Trên máy chủ thật (`kinhdich.online`), `POST /api/bat-tu/holistic` trả `HTTP 401` khi gọi không kèm khóa xác thực.
- **Chủ đích thiết kế:** Cổng này nhận **ngày giờ sinh, tỉnh sinh và kinh độ sinh** — cùng nhóm đầu vào nhạy cảm với `POST /api/bat-tu/cast` (`api/main.py:1986`, dùng `Depends(require_caller)`). Giữ nguyên rào xác thực để không mở lỗ hổng lộ dữ liệu hay lạm dụng tính toán; không hạ rào bảo mật. (Các cổng tóm tắt thuần tra cứu không chứa đầu vào riêng tư có thể giữ phạm vi riêng.)

## Quyết định 2 — Cầu nối Vòng 3 (0-LLM, `PUBLIC-DOMAIN`)
1. **Chu Dịch (12 Quẻ Tiêu Tức — *Kinh Dịch*, phạm vi công cộng):** Ánh xạ chính xác 12 chi tháng (`Tý..Hợi`) sang 12 quẻ âm dương (`Phục`, `Lâm`, `Thái`, `Đại Tráng`, `Quải`, `Càn`, `Cấu`, `Độn`, `Bĩ`, `Quan`, `Bác`, `Khôn`), luôn đảm bảo `yang_lines + yin_lines == 6`.
2. **Đông Y (*Hoàng Đế Nội Kinh · Tứ Khí Điều Thần Đại Luận*, phạm vi công cộng):** Chỉ nêu **nhịp sinh hoạt theo mùa** (ngủ nghỉ, vận động nhẹ, giữ ấm/hạ nhiệt) kèm quy chiếu văn hóa tạng phủ; **tuyệt đối không tuyên bố chẩn đoán, chữa bệnh hay kê đơn**.
3. **An toàn:** Giữ mô-đun độc lập `engine/bat_tu/seasonal_bridges.py`, không chạm prompt LLM `L1`, không trích dẫn sách bản quyền hiện đại, không đoán vận (`ADR-0037`).

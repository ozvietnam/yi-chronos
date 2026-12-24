# 📅 Hệ phái 06 — TRẠCH CÁT / LỊCH

> Chọn ngày tốt + tham khảo lịch âm dương + sao chiếu mệnh.
> 5 cuốn · ~8.9 MB.

## 📚 Danh sách

### hoang-lich (Hoàng Lịch)
- Lịch chính thống TQ cổ — tham khảo ngày tốt xấu
- Cơ sở cho trạch cát

### chon-viec-theo-lich-am
- Ứng dụng VN — chọn việc theo ngày âm

### 12-con-giap-theo-lich-van-nien
- Lịch vạn niên — 12 con giáp + can chi
- Tham khảo nhanh

### so-tien-dinh-lap-thanh (Số Tiền Định Lập Thành)
- "Số tiền định" cách cục lập thành
- Cổ điển VN

### tam-thien-dich-so (Tam Thiên Dịch Số)
- "Tam thiên" — 3 thiên đoạn về Dịch + số

## 🎯 Chuẩn trạch cát

3 hệ trạch cát phổ biến:
1. **Theo Lịch Âm Dương** — Hoàng đạo / Hắc đạo
2. **Theo Bát Tự** — đối chiếu can chi ngày với mệnh chủ
3. **Theo Phong Thủy** — sao chiếu mệnh tháng/năm

## 🔗 Engine + ứng dụng

- Engine: `engine/yi_wiki/auspicious_day.py` (lịch ngày theo sách «Chọn việc theo lịch âm»: hoàng đạo, hắc đạo, ngày kỵ tuổi; không chấm điểm — ADR-0037, bổ sung 20). Máy chấm điểm `engine/bat_tu/auspicious_event.py` đã gỡ ngày 24/12/2026 vì không có nguồn và không nơi nào gọi.
- API: `/api/bat-tu/auspicious-day`
- UI: `AuspiciousDayPanel.vue`
- Cross-reference: nguyen-ly-chon-ngay-theo-bat-tu-ha-lac (folder 02)

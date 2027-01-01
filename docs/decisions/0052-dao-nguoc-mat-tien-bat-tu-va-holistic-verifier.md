# ADR-0052 — Đảo ngược mặt tiền Bát Tự đời thường 100% & dựng `holistic_verifier` chống Đoạn kiến

- **Ngày:** 2027-01-01
- **Trạng thái:** Đã hoàn tất & gộp `main` (`#1371`, `#1374`, `#1388`, `#1398`, `#1409`, `#1461` `verifier_revision: 2` — 2027-01-01)
- **Phạm vi:** `engine/bat_tu/holistic_verifier.py` (tất định 0-LLM, `PUBLIC-DOMAIN`) và lớp trình bày Tầng 1 của `BatTuPanel.vue` ở các đợt nối tiếp.

## Bối cảnh
Mặt tiền Bát Tự trước đây còn đặt thuật ngữ nghề Hán–Việt dày đặc (`Tỷ Kiên`, `Kiêu Thần`, `Dụng Thần`, `Thực Thần chế Sát`) ngay lớp đọc đầu tiên, dễ khiến người đọc phổ thông hiểu nhầm hoặc sa vào lối đọc đơn biến 1 chữ (*Đoạn kiến*).

## Quyết định
1. **Tầng 1 (đời thường 100%):** Trình bày trực tiếp bằng tiếng Việt dễ hiểu (mạch tổng thể, 5 nhóm khí chất có tổng 100%, lưu ý lệch giờ Mặt Trời thật). Không xếp hạng hơn–kém hay đoán vận (`ADR-0037`).
2. **Tầng 3 (ngăn kéo cổ thư):** Giữ nguyên thuật ngữ Hán–Việt và trích dẫn phạm vi công cộng (*Trích Thiên Tủy*, *Tam Mệnh Thông Hội*) cho người muốn tra sâu.
3. **Ba lớp kiểm định toàn cục (`engine/bat_tu/holistic_verifier.py`):**
   - Hiệu chỉnh **Giờ Mặt Trời thật** (Spencer 1971 + kinh độ) để phát hiện ca sát/vượt ranh chuyển chi giờ.
   - Tính **chỉ số Thanh–Trọc toàn cục** trên trọn 4 trụ + `TANG_CAN_DO` + mọi cặp `LUC_XUNG`/`LUC_HOP` + độ cân bằng 5 hành.
   - **Tách phổ tài năng** 5 trục không nhãn phán xét, tổng luôn đúng `100,0%`.

## Hậu quả & ranh giới an toàn
- Không đụng `api/main.py` hay chuỗi gọi LLM (`L1`), không dùng dữ liệu founder/PII, không trích dẫn sách bản quyền hiện đại.
- Đợt 277 dựng và kiểm thử lõi độc lập trước; các đợt tiếp theo mới nối API/UI Tầng 1–3 để giữ PR gọn và dễ kiểm toán.

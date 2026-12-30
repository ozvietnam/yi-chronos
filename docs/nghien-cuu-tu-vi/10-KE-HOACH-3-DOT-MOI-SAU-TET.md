# Kế hoạch 3 Đợt Nghiên Cứu Mới Sau Chiến Dịch Tết (`Đợt 8 · Đợt 9 · Đợt 10`)

- **Ngày lập:** `2026-12-30` · **Chủ trì:** Viện Tử Vi Thực Chứng (`yi-tu-vi`) · **Nguyên tắc:** `0-LLM` ưu tiên, `Zero-PII`, tôn trọng cổ nhân (`ADR-0002`), không tự gộp `gh pr merge`.

| Đợt | Tên chiến dịch | Câu hỏi khoa học / đầu ra thật cho khách | Điều kiện bác bỏ `H0` / cổng xanh |
|---|---|---|---|
| **Đợt 8** | **Kiểm định thực nghiệm tổng hợp sau Tết (`Đinh Mùi 2027`)** | Đo đồng thời độ phân hóa `Jaccard` của `Lưu Niên 12 tháng` trên `N=120` hồ sơ ngẫu nhiên, xác nhận ổn định tháng nhuận qua `19` năm Chu kỳ Meton (`2014–2032`), và đo tỷ lệ trùng cặp `Hợp Tuổi` theo đủ `3.600` Hoa Giáp. | Đã khởi chạy kịch bản đầu tiên `scripts/tu_vi_lab/kiem_chung_dot_8_tet.py`; khóa `mean_jaccard < 0,15`, `asymmetry = 0`. |
| **Đợt 9** | **Mở khóa & đối chiếu *Florence Campbell 1931* sau `2027-01-01`** | Sau khi hết thời hạn bản quyền (`2027-01-01T00:00:00Z`), kiểm tra `check_campbell_1931_gate.py` chuyển sang `allowed`, sau đó đối chiếu công thức *Inclusion Table* `1–9` với *Cheiro 1897* và *Hệ Từ Đại Diễn* (`0` trích sai, giữ tỷ lệ nền `11,1%`). | Cấm chạy trước `2027-01-01`; phải có kiểm toán bản quyền độc lập trước khi mở trích. |
| **Đợt 10** | **Nối vòng phản hồi ẩn danh `SPRT` (Postgres RLS → `wilson_95`)** | Khi *Trang Hội Tụ 12 Môn* chạy thật đủ mẫu, tổng hợp ẩn danh `SELECT outcome, zi_convention, COUNT(*)` (tách `dang_theo_doi`, `0` đọc `user_id`/`person_key`/`note`), tự động gắn nhãn *"chưa đủ mẫu (`N < 30`)"* hoặc khoảng tin cậy `Wilson 95%` + biên dừng sớm `SPRT`. | Cấm công bố tỷ lệ % nếu `N_resolved < 30` hoặc chưa vượt `Bonferroni` `6` miền (`alpha = 0,008333`). |

## Nối mạch điều phối
- `autoResume` giữ **`true`** để tiếp nhận phản hồi kiểm toán, gỡ PR tồn và triển khai Đợt 9 đúng mốc `2027-01-01`.
- Không chạm các tệp giao diện dùng chung (`App.vue`, `ThanSoPanel`, `GieoDuyenPanel`, `SchoolIcon`, `styles/main.css`, `VuTruLucNay`, `LienHoa`, `LucHao`).

# 19. Kiểm Toán Hình Học 14 Chính Tinh Trên 4.117 Luật Cốt Lõi & 4 Ngoại Lệ Cổ Tịch `0 / 518.400` (Đợt 28)

- **Nguyên tắc:** 100% tái lập bằng Python (`scripts/tu_vi_lab/kiem_chung_dot_28_bat_kha_thi_q2_q3.py`), không dùng mô hình ngôn ngữ (Zero-LLM), không dữ liệu đời tư (Zero-PII).
- **Tệp số liệu gốc:** `docs/nghien-cuu-tu-vi/so-lieu-dot-28-bat-kha-thi-q2-q3.json`.
- **Thái độ học thuật:** Giữ nguyên văn bản cổ và chỉ ra mâu thuẫn hình học bằng chứng minh đồng dư `mod 12`, tôn trọng tác giả cổ nhân (không tự ý xóa dữ liệu cổ tịch).

## 1. Kết quả quét 4.117 dòng (2.146 dòng thực kiểm `≥1` điều kiện) trên 6 bảng cốt lõi

Phạm vi bộ quét chỉ xét ràng buộc cùng cung (`noi == ""`) với 5 toán tử thuần hình học 14 chính tinh (`co`, `hoi`, `hoimot` thuần chính tinh, `chi`, `khong`); bộ quét bỏ qua các dòng `khi=""`, dòng thiếu `base_sao` chính tinh, `noi != ""`, `tai:`, `sang:/toi:`, `hoa:`, `mot`, `khonghoi`, `it2`, `vcd/cochinh/don/hai`.

| Bảng dữ liệu | Tổng số dòng | Dòng thực kiểm | Số luật bất khả thi (`0/12` vị trí `Tử Vi`) |
| --- | ---: | ---: | ---: |
| `toan_thu_q1.json` | 289 | 67 | **0** |
| `toan_thu_q2.json` | 464 | 242 | **2** |
| `toan_thu_q3.json` | 1.054 | 464 | **2** |
| `trung_chau_q1.json` | 1.172 | 593 | **0** |
| `nguyet_do_dieu_kien.json` | 371 | 213 | **0** |
| `tan_bien_cung.json` | 767 | 567 | **0** |

## 2. Năm bất biến đồng dư `mod 12` chứng minh trên cả 12 vị trí `Tử Vi`

- `(Thiên Phủ − Phá Quân) mod 12`: **`[2]`** (luôn bằng `2`, không bao giờ thuộc `{0, 4, 6, 8}` đồng cung / tam hợp / xung chiếu).
- `(Thiên Lương − Phá Quân) mod 12`: **`[7]`** (luôn bằng `7`, không bao giờ thuộc `{0, 4, 6, 8}`).
- `(Thái Dương − Thiên Đồng) mod 12`: **`[2]`** (luôn bằng `2`, không bao giờ thuộc `{0, 4, 6, 8}`).
- Cung đồng cung của `Thiên Cơ` và `Thiên Lương`: **`['Thìn', 'Tuất']`** (không bao giờ ở `Dần/Thân`).
- Cung đồng cung của `Thiên Đồng` và `Thiên Lương`: **`['Dần', 'Thân']`** (đúng ở `Dần/Thân`!).

## 3. Phân tích 4 luật `0 / 518.400` phát hiện trong *Toàn Thư* Quyển 2 và Quyển 3

### 3.1. `toan_thu_q2.json #175` (tr. 108) — `pha_quan`, `hoimot:thien_luong,thien_phu`
- **Câu dẫn:** "Thiên Lương, Thiên Phủ chế được cái ác của nó".
- **Chứng minh:** Vì `(Thiên Phủ − Phá Quân) ≡ 2 (mod 12)` và `(Thiên Lương − Phá Quân) ≡ 7 (mod 12)`, nên `Phá Quân` không bao giờ đồng cung, tam hợp hay xung chiếu với `Thiên Phủ` hoặc `Thiên Lương` (`0 / 518.400`). Chữ "chế" trong cổ văn chỉ có thể hiểu theo nghĩa tượng/tính chất hoặc nằm ở cung lân cận (nhị hợp/giáp), không phải hội chiếu `tam phương tứ chính`.

### 3.2. `toan_thu_q2.json #270` (tr. 122) — `hoa_loc`, `co:thien_dong hoi:thai_duong`
- **Câu dẫn:** "Lộc chủ, Thiên Đồng gặp Thái Dương, thường dân đại phú, ruộng vườn đầy đủ...".
- **Chứng minh:** Vì `(Thái Dương − Thiên Đồng) ≡ 2 (mod 12)`, hai sao này luôn cách nhau đúng 2 cung (không bao giờ đồng cung, tam hợp hay xung chiếu: `0 / 518.400`). Do đó nếu hiểu chữ "gặp" là hội chiếu `tam phương tứ chính` thì mệnh đề không bao giờ kích hoạt.

### 3.3. `toan_thu_q3.json #10228` & `#10229` (tr. 131, cung Tử Tức) — Nghi nhầm `Thiên Cơ` ↔ `Thiên Đồng`
- **`#10228`:** `sao=thien_co`, `khi=co:thien_luong chi:dan`, Hán văn: `天梁同,在寅宫,有二、三人` ("hai, ba con").
- **`#10229`:** `sao=thien_co`, `khi=co:thien_luong chi:than`, Hán văn: `在申宫,女多男少,只可一子` ("gái nhiều trai ít, chỉ một con trai").
- **Chứng minh:** Trên cả 12 vị trí `Tử Vi`, `Thiên Cơ + Thiên Lương` chỉ đồng cung tại **`Thìn, Tuất`** (`0 / 518.400` tại `Dần, Thân`), trong khi cặp đồng cung tại **`Dần, Thân`** chính là **`Thiên Đồng + Thiên Lương`**. Nhiều khả năng đây là lỗi khắc nhầm hoặc xếp lạc dòng ở chính bản in cổ *Toàn Thư* quyển 3 (tr. 131) — minh chứng thực nghiệm rõ nét của hiện tượng *tam sao thất bản* (lưu ý mục `thien_dong` cùng trang đã có sẵn `#10247`, `#10248`, `#10249` với lời văn khác).

## 4. Kết luận ứng dụng

1. Bốn bảng `toan_thu_q1.json` (289), `trung_chau_q1.json` (1.172), `nguyet_do_dieu_kien.json` (371) và `tan_bien_cung.json` (767) đều **không có luật bất khả thi dưới phạm vi 5 toán tử cùng cung (`co/hoi/hoimot/chi/khong`) đã quét** (kiểm tra chéo khác cung `noi != ""` được xử lý lúc chạy trong `engine/tu_vi/nguyet_do.py`, không thuộc bộ quét này; kiểm tra độ sáng `sang:/toi:` theo bảng riêng từng sách có thể tách sang đợt kiểm toán tiếp theo).
2. Giữ nguyên văn bản cổ 4 mục `#175`, `#270`, `#10228`, `#10229` trong kho dữ liệu để bảo toàn chứng cứ văn bản học; chỉ ghi chú rõ ràng khi bình giải để không suy diễn sai lệch.

# Báo Cáo Nghiệm Thu 58 — Thị Giác Cục Bộ, `40` Thẻ AST & Đo Nét Trực Tiếp (`decisions/0058`)

- **Ngày:** 2027-01-02
- **Mục tiêu:** Nâng cấp Phòng Tự Soi cục bộ (`0` byte ảnh gửi máy chủ) với `3` mô-đun thị giác JavaScript thuần, `40` thẻ quy tắc AST phạm vi công cộng nối thẳng `4` trạm (`10` mỗi trạm), và bộ giải AST `fail-closed` khớp ngữ nghĩa máy chủ.
- **Tổ chức thực thi:** `1` Chúa + `5` Ong song song (`A ∩ B = ∅`) + `1` Ong Kiểm Toán độc lập (`oz-pr-auditor`).

## 1. Bảy PR đã gộp lên `origin/main` & PR tích hợp cuối

| PR | SHA trên `main` | Phạm vi | Kiểm chứng & Kiểm toán |
|---:|---|---|---|
| `#2073` | `7a9acd72f` | Đúc `20` thẻ AST `PUBLIC-DOMAIN` cho Trạm 3 Vân Tay & Trạm 4 Thanh Âm (`pack_nhan_tuong_tu_soi_van_thanh_ast.json`) | `strata12_ratchet --strict` `ĐẠT` · `ĐẠT` |
| `#2071` | `bcb324387` | `nhanTuongFaceAuto.js` — tự gợi ý đường mốc Tam Đình & trục đối xứng mặt + `zeroize` mảng tạm | `7/7` vitest · `ĐẠT` |
| `#2067` | `c56b921c4` | `nhanTuongPalmFilter.js` — bộ lọc biên Sobel tô nổi `3` dải chỉ tay chính + `zeroize` trong `finally` | `6/6` vitest · `ĐẠT` |
| `#2074` | `eadc6e07a` | Đúc `20` thẻ AST `PUBLIC-DOMAIN` cho Trạm 1 Tướng Mặt & Trạm 2 Chỉ Tay (`pack_nhan_tuong_tu_soi_mat_tay_ast.json`) | `strata12_ratchet --strict` `ĐẠT` · `ĐẠT` |
| `#2066` | `e9b627704` | `nhanTuongFpSharpness.js` — thước đo độ nét vân tay `0–100` & dò khả năng camera (`torch`, `continuous focus`, `zoom`) | `7/7` vitest · `ĐẠT` |
| `#2083` | `2dc950f57` | `nhanTuongAstEval.js` (bộ giải AST 3 trạng thái `fail-closed`, `toFinite()`, không phát khóa giả cho `HAS_KEY`) & `sync_local_ast_cards.py` | `3/3` vitest · `40` thẻ đối soát · `ĐẠT` |
| `#2085` | `071409021` | Vá truy vấn SQLite trong `tests/test_nhan_tuong_tu_soi_mat_tay_ast.py:127` (khoanh đúng `card-nt-ts-mat-%` / `card-nt-ts-tay-%` sau khi cả 2 gói cùng gộp thành `40` thẻ) | `7 passed` pytest · `ĐẠT` |
| `#2091` | *(đang chạy CI @ `ac1c34cc3`)* | Tích hợp cả `3` mô-đun thị giác + đo nét **live `700ms`** khi mở camera vân tay + `40` thẻ AST (`nhanTuongTuSoiCards.json`) + `tests/test_sync_local_ast_cards.py` + đóng `P2-1` (xóa gợi ý mặt cũ khi đổi ảnh) & `P3-1` (`isReadyForLoupe` khóa `exposureIssue === "on"`, lọc `published` + `PUBLIC-DOMAIN` + `exact_span_verified`) | `52/52` vitest · `8 passed` pytest · `ĐẠT` |

*(Nối tiếp `#2050` `56b613ebd` đặt lại chấm báo trạm khi xóa phiên và `#2055` `b241dab24` xuất thẻ ảnh Sơn mài `1080×1350 PNG`.)*

## 2. Nghiệm thu trực tiếp `https://kinhdich.online` (`index-BeIZCLLL.js`)

- **Chính sách máy chủ (`GET /api/nhan-tuong/meta`):** `server_image_upload_enabled: false`, `local_only_mode: true`, `disk_persisted: false`, `db_persisted: false`, `biometric_vector_persisted: false`, `default_mode: "svg_no_photo"`.
- **Khóa API cũ:** `POST /api/nhan-tuong/phan-tich-anh` trả **`HTTP 410 Gone`**.
- **QA trình duyệt thật (desktop `1280×800` & mobile `390×844`):**
  - `0` lỗi console · `0` request `/phan-tich-anh` · `0` chuỗi kỹ thuật thừa (`Căn cứ 12 tầng áp dụng`, `t_now`, `Iron Rule`, `Zero-Storage`, `PII`, `card-nt-`).
  - Thử nhanh `Ngủ đủ, tinh thần sáng` xuất trọn báo cáo 3 tầng; `Xóa sạch phiên` gỡ sạch báo cáo (`articleCountAfter = 0`).
  - Không tràn ngang: desktop `maxRight = 1200` (`<= 1280`), mobile `maxRight = 390` (`<= 390`, `overflowEls = 0`).

## 3. Hạng mục nối tiếp sau `#2091`

1. Đồng bộ màu vàng đồng `accent-color: var(--read-btn-bg, #e5b74c)` cho `7` thanh trượt `range` trong `.lsm-slider` của `LocalSelfMirrorStudio.vue` (đã phát hiện qua ảnh kiểm sống di động `390×844`; các công cụ khác trong Viện Nhân Tướng đều đã gắn `--read-han`).
2. Kiểm sống lại sau khi Docker VPS kéo bản `#2091` lên `kinhdich.online`.

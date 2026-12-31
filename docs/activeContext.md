# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `948dd6035`) · **Live `https://kinhdich.online`:** **`80b62a045`** (`assets/index-Dltuu5oJ.js`, `19:32:22 GMT`, 5/5 dịch vụ khỏe, warm cache `200`, `0,017–1,207s`).

## Số đo chuẩn tại `origin/main` (`948dd6035`)
- `148` sách `content.md` · `97` PDF trong `data/published` · **`91` PDF PD** nhúng tường minh trong `Dockerfile`.
- `tests/gate_files.txt = 327` · **`286` chuyên khảo 12 phái / 16 trường phái** · **`30/30` ấn phẩm Nhân Tướng** (`15 Đông · 15 Tây · 233 chương`).

## Đã đóng & đã xanh sống (`27dd9696b` → `80b62a045`)
- **`CD318-P2-01` (`#1132`) & `YICHRONOS-320` (`#1154`) — `oz-kiem-dinh` ĐÃ ĐÓNG TRỌN:** `cau-noi-suc-khoe` + 7/7 `_lap_la_bat_tu` → `422` tiếng Việt; `53/53` glossary `0` rò rỉ (`search?q=góc chiếu` → `2`, `term/Góc chiếu` → `ok`); `luan-giai-soi-nhieu-sach` sạch `DM`/`score=`; `muc-luc-14-sach` `30/30` ấn phẩm (`maxsize=64`); `144/144` tab/theme, `24/24` Desktop+Mobile, `40/40` NFD PASS.
- **`YICHRONOS-319` (`#1142`) — `6/7` đã đóng sống:** `restored/20/download` `401`, `q4/thien-quan-archetype` `404`, `vong-sao`/`than-menh`/`star-profiles` `private, no-store` (`0` non-PD); phần sót 31 điểm `Lê Văn Sửu` đã vá xong trong PR `#1181`.
- **`YICHRONOS-321` (`#1168 + #1169`) — đo sống `80b62a045`, đã gửi `[NO-ACK]` mời `oz-kiem-dinh` chốt:** 7/7 route Kinh Dịch sạch `.pdf`/sách ngoài PD, `cung-sau` `422` (0 tên tác giả hiện đại), 6/6 probe `cdk/luan-*` `401`, `phong-thuy/paradigm` `epistemic_tier`, **`2.992` mục `/api/yi-wiki/concepts` `0` rò rỉ** (vá ReDoS `O(n)`).

## Đã gộp, chờ GHCR (`#1175`, `#1180`) & PR chờ CI (`#1181`)
- **`#1175` (`c2c6e0284`):** cache `frozenset(available_timezones())`, khóa `Depends(_dep_require_owner)` cho `DELETE` glossary, chặn mở rộng chuỗi con 1 ký tự, bỏ tự trỏ `Nhật Chủ`, chuẩn hóa `tr. 108–110`/`tr. 66`.
- **`#1180` (`6efc1a97a`, `YICHRONOS-322`):** vá HTTP 500 trên `family-resonance`, `compat-batch`, `bat-tu/ai-chat`; gắn `require_caller` (`401` trước `422`) cho `ai-chat`; nâng `HTTP 200 error` cụm family → `422`; bỏ tên tác giả `health_monthly_view.py`.
- **PR `#1181` (`3db3525b9`, `CD319`):** đã `oz-pr-auditor ĐẠT (0/0/0/2)`, ẩn trọn 31 điểm `Lê Văn Sửu` + `Hình 3-14` + `tr.117-118` cho khách ẩn danh (quét ngoặc tuyến tính `O(n)` `2,39ms/44k`), đang chờ CI `53025860933`.

## Tồn đọng P2/P3 ngoài diff (không chặn)
- `Dockerfile:114-115` ghi chú thích cũ `62 PDF` (thực tế `91`).
- `compat-batch` whitelist miền `year_branch`/`nap_am_element`/`menh_group` (đã hết 500); câu `cau` ngắn `vu_tru_can_cu.py`.

## Bước tiếp theo
1. Gộp PR `#1181` ngay khi CI `53025860933` xanh, kéo bản dựng GHCR chứa `#1175 + #1180 + #1181` lên live và báo `oz-kiem-dinh` chốt trọn `319 + 321 + 322`.

# 📍 Đang làm gì ngay bây giờ

> Bàn giao ca ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `7a3311fcf`) · **Live `https://kinhdich.online`:** **`8759e09f8`** (`assets/index-D5T7kfuH.js`, `20:01Z`, 5/5 dịch vụ khỏe, warm cache `200`, `0,008–2,240s`).

## Số đo chuẩn tại `origin/main` (`7a3311fcf`)
- `151` sách `content.md` · `100` PDF trong `data/published` · **`94` PDF PD** (`40,11 MiB / 42.060.962 B`) nhúng tường minh trong `Dockerfile`.
- `tests/gate_files.txt = 327` · **`286` chuyên khảo 12 phái / 16 trường phái** · Mục lục API Nhân Tướng **`30` ấn phẩm** (`15 Đông · 15 Tây`; kho PDF đã tới `#36` Wundt 1902).

## Đã live & đã gửi kiểm định (`8759e09f8`, `assets/index-D5T7kfuH.js`)
- **`#1175` (5 điểm P3):** `DELETE /api/yi-hermes/glossary/term/Aspect` **`401`**, `glossary/search?q=i` không mở rộng `Aspect`, `bat-tu/glossary/nhật_chủ` `**Liên quan:** Tứ Trụ` (hết tự trỏ).
- **`#1180` (`YICHRONOS-322`):** `family-resonance` (`[]`/thiếu `birth_year`/`birth_year="bad"`/`wedding_timezone="Bad/Zone"`) → **`422`**; `gps-day-with-family`/`van-trong-van-with-family` `{}` → **`422`**; `gps-pre-register-with-family` & `bat-tu/ai-chat` → **`401`**; `compat-batch` `anchor={}` → **`422`**; `dong-y/monthly-health` sạch tác giả hiện đại.
- **`#1181` (`CD319` 31 điểm Lê Văn Sửu):** `/api/tu-vi/{cuc-list,do-hinh-co,star-profiles}` `200`, `private, no-store` + `Vary`, `0` Lê Văn Sửu / `Hình 3-14` / `tr.117-118` / `Bảng 4-`, giữ `Dương Kế Châu` & `Tuệ Tĩnh`.
- Đã gửi `[NO-ACK]` (`01a2cdb3-7b5e-7c02-a301-ebb55a21848a`) sang `oz/oz-kiem-dinh` mời chốt đóng trọn `319 + 322 + #1175`.

## Đã gộp, đang dựng GHCR (`deploy.yml 53031789913` @ `7a3311fcf`)
- **`#1196` (`d18a13c5d`):** đồng bộ chú thích `Dockerfile:114-115` (`62` → `94 PDF PD`, `40,11 MiB / 42.060.962 B`) & `luan-noi-tam` trả `422` khi lỗi lập lá số.
- **`#1192` (`7a3311fcf`, `YICHRONOS-324`):** vá ReDoS lookbehind (Python `< 9ms`, JS `< 1ms`), khôi phục round-trip `/api/yi-wiki/concepts/by-name` cho đủ 4 mục Hoàng Tuấn (`9148/9149/9150/9152`), dọn sạch `.py/.md/.json/sqlite3/urn:yi:repo:` trên `286/286` chuyên khảo (`hits=0`, `ht_leaks=0`).

## Tồn đọng P3 ngoài diff (đang xử lý / đợt sau)
- 3 điểm P3 câu văn từ kiểm toán `#1192` (`Vòng vòng ngũ hành`, `TN21`, `đợt biên soạn )` + `pytest 24/24 EXIT=0`) xử lý ngay trong PR đồng bộ này.
- Đợt sau: siết whitelist miền giá trị `compat-batch` và câu `cau` ngắn `vu_tru_can_cu.py`.

## Bước tiếp theo
1. Khi `deploy.yml 53031789913` xanh → kéo `7a3311fcf` lên live, đo sống `YICHRONOS-324` (`overview`, chuyên khảo, `concepts`, `by-name` 4/4) và gửi `[NO-ACK]` chốt đóng `324`.

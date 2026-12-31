# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `7a3311fcf`) · **Live `https://kinhdich.online`:** **`8759e09f8`** (`assets/index-D5T7kfuH.js`, 5/5 dịch vụ khỏe, warm cache `200`). **Đã đóng trọn `Ca 306–306b`, `Ca 309–313`, `Ca 315–316`, `CD317-P1-01`, `CD318-P2-01`, `YICHRONOS-320` (`#1154`) & `YICHRONOS-321` (`#1168 + #1169`, `8/9`)** · **`#1175` + `#1180` (`322`) + `#1181` (`CD319`) đã live trên `8759e09f8`** · **`#1192` (`324`) & `#1196` đã gộp, đang dựng GHCR `7a3311fcf`**.

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`7a3311fcf` / live `8759e09f8`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`151` sách `content.md`** · **`100` PDF** trong `data/published` · **`94` PDF PD** (`40,11 MiB / 42.060.962 B`) nhúng tường minh zero-glob trong `Dockerfile` (đã đồng bộ chú thích `#1196`) · Mục lục Nhân Tướng API **`30` ấn phẩm** (`15 Đông · 15 Tây`) + PDF mới tới `#36` Wundt 1902 | Nối dây API mục lục các ấn phẩm Nhân Tướng mới (`#31–#36+`) | `#1165`, `#1173`, `#1177`, `#1196` |
| **2. Wiki Kim Cương & Chuyên khảo** | **`286` chuyên khảo 12 phái / 16 trường phái** sạch `0` rò rỉ `.py/.md/.json/sqlite3/urn:yi:repo:` + vá ReDoS `O(n)` (`#1192`) · **`2.992` mục `/api/yi-wiki/concepts` sạch `0` rò rỉ** (gồm 4 concept Hoàng Tuấn + round-trip `by-name` 4/4 `#1192`) · **`53/53` glossary** sạch + tìm/tra ngược tiếng Việt (`#1154`) | Dọn nốt 3 điểm P3 câu văn trong `wiki_strata12.py` (PR hiện tại) | `#1094`, `#1106`, `#1154`, `#1169`, `#1192` |
| **3. Bảo mật Bản quyền, API & Tốc độ Live** | **Sạch sống `8759e09f8`:** `family-resonance`/`gps-day`/`van-trong-van`/`compat-batch` **`422`**, `bat-tu/ai-chat` & `gps-pre-register` **`401`**, `DELETE` glossary **`401`**, `tu-vi/{cuc-list,do-hinh-co,star-profiles}` `private, no-store` (`0` Lê Văn Sửu `#1181`), `dong-y/monthly-health` sạch tác giả (`#1180`), `bat-tu/glossary/nhật_chủ` hết tự trỏ (`#1175`), `luan-noi-tam` lỗi lập lá số → **`422`** (`#1196`) | Kéo GHCR `7a3311fcf` lên live, đo sống & chốt đóng `324` | `#1142`, `#1168`, `#1175`, `#1180`, `#1181`, `#1192`, `#1196` |
| **4. Kiểm định & Hạ tầng (`327` cổng)** | **`tests/gate_files.txt = 327`** · `vitest` wiki `23/23` PASS · `pytest` wiki/324 `63/63` PASS · `test_chieu_dom_sage` + PDF `12/12` PASS · ReDoS stress `40k` Python `< 9ms`, JS `< 1ms` | Duy trì `Người viết ≠ Người chấm` + CI xanh 100% trước khi gộp | `#1154`, `#1168`, `#1175`, `#1180`, `#1192`, `#1196` |

## 📚 Khoá bản quyền cứng

- Giữ khóa *Campbell 1931* tới hết `2027-01-01`, giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép (`#1119–#1196`)
- [x] **Đóng trọn `CD317-P1-01`, `CD318-P2-01` (`#1132`), `YICHRONOS-320` (`#1154`), `8/9` `YICHRONOS-321` (`#1168 + #1169`).**
- [x] **Lên live `8759e09f8` (`index-D5T7kfuH.js`):** `#1175` + `#1180` (`YICHRONOS-322`) + `#1181` (31 điểm `Lê Văn Sửu`), đã gửi `[NO-ACK]` mời `oz-kiem-dinh` chốt đóng `319 + 322`.
- [x] **Gộp sạch `#1196` (`d18a13c5d`, đồng bộ `94 PDF` trong `Dockerfile` & `luan-noi-tam` `422`) & `#1192` (`7a3311fcf`, `YICHRONOS-324` sạch 286 chuyên khảo + 4 mục Hoàng Tuấn).**

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Kéo bản dựng GHCR `7a3311fcf` (run `53031789913`) lên live, đo sống `overview` + 4 chuyên khảo + `concepts` + `by-name` 4/4 và gửi `[NO-ACK]` chốt đóng `YICHRONOS-324`.
2. Gộp PR dọn 3 điểm P3 `wiki_strata12.py` (`Vòng vòng ngũ hành`, `TN21`, `pytest 24/24 EXIT=0`) & đồng bộ docs.
3. Đợt bảo trì kế: siết whitelist miền giá trị `compat-batch` (`year_branch`, `nap_am_element`) và câu `cau` ngắn `vu_tru_can_cu.py`.

# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2027-01-01 (`origin/main` @ `948dd6035`) · **Live `https://kinhdich.online`:** **`80b62a045`** (`assets/index-Dltuu5oJ.js`, 5/5 dịch vụ khỏe, warm cache `200`). **Đóng trọn `Ca 306–306b`, `Ca 309–313`, `Ca 315–316`, `CD317-P1-01`, `CD318-P2-01` & `YICHRONOS-320` (`#1154`)** · **`YICHRONOS-321` (`#1168 + #1169`) đã xanh sống `80b62a045`**, **`#1175` + `#1180` (`YICHRONOS-322`) đã gộp chờ GHCR**, **`#1181` (`CD319` 31 điểm Lê Văn Sửu) `ĐẠT` chờ CI**.

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`948dd6035` / live `80b62a045`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF (`PUBLIC-DOMAIN`)** | **`148` sách `content.md`** · **`97` PDF** trong `data/published` · **`91` PDF PD** nhúng tường minh zero-glob trong `Dockerfile` · **Nhân Tướng `30/30` ấn phẩm** (`15 Đông · 15 Tây · 233 chương`, PDF #30 Titchener 1896 `200 %PDF-1.7`, `#1177`) | Tiếp tục rà PR cổ tịch & cập nhật chú thích `Dockerfile:114-115` | `#1088`, `#1137`, `#1149`, `#1150`, `#1151`, `#1162`, `#1172`, `#1177` |
| **2. Wiki Kim Cương & Chuyên khảo** | **`286` chuyên khảo 12 phái / 16 trường phái** sạch `overview/SVG/debate-graph/polyphonic` (`#1094`, `#1106`) · **`2.992` mục `/api/yi-wiki/concepts` sạch `0` rò rỉ** đủ 9/10 trường (gồm `thuan_viet_giai`, `tags_json`, vá ReDoS `O(n)` `#1169`) · **`53/53` glossary** sạch tiếng Anh + tìm/tra ngược tiếng Việt (`#1154`) | Giữ sạch dữ liệu hiển thị công khai và rà `cau` ngắn `vu_tru_can_cu.py` | `#1094`, `#1106`, `#1119`, `#1133`, `#1154`, `#1169` |
| **3. Bảo mật Bản quyền, API & Tốc độ Live** | **Sạch sống `80b62a045`:** `restored/20/download` **`401`**, `thien-quan-archetype` **`404`**, `vong-sao/than-menh/star-profiles` `private, no-store` (`0` non-PD `#1142`), `universe-now/calculate/5 hexagram*`/`cung-sau` **`0` `.pdf`/sách ngoài PD** (`#1168`), **5/5 `cdk/luan-*` `401`**, `cung-sau` & `cau-noi-suc-khoe` **`422` Việt** (`#1132`, `#1168`), `epistemic_tier` (`#1168`), `ETag 304` + ReDoS `O(n)` (`#1099`), `144/144` tab/theme & `40/40` NFD PASS | Đẩy GHCR chứa `#1175` + `#1180` (`YICHRONOS-322`), gộp & đẩy `#1181` (31 điểm Lê Văn Sửu) | `#1099`, `#1132`, `#1142`, `#1154`, `#1168`, `#1169`, `#1175`, `#1180`, `#1181` |
| **4. Kiểm định & Hạ tầng (`327` cổng)** | **`tests/gate_files.txt = 327`** · Khóa xanh `test_dot78` (`#1168`) · `test_dot129`/`test_dot159` sửa chữ ký (`#1181`) · Cache `@lru_cache(maxsize=64)` mục lục Nhân Tướng (`#1154`) & `frozenset(available_timezones())` (`#1175`) | Duy trì `Người viết ≠ Người chấm` + CI xanh 100% trước khi gộp | `#1065`, `#1154`, `#1168`, `#1175`, `#1180` |

## 📚 Khoá bản quyền cứng

- Giữ khóa *Campbell 1931* tới hết `2027-01-01`, giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `thiet-ban-than-so` giữ khóa fail-closed (`403`) cho tới khi xác minh bản quyền nguồn gốc; **0** tệp non-PD trong `Dockerfile`.
- `school == "ha-lac-xuan-cang"` (98 mục sách 1995) chặn cứng trong `engine/yi_wiki/store.py` (`#1085`).

## ✅ Chặng đã khép (`#1119–#1180`)
- [x] **Đóng trọn `CD317-P1-01`, `CD318-P2-01` (`#1132`), `YICHRONOS-320` (`#1154`), `6/7` `YICHRONOS-319` (`#1142`)** trên live `27dd9696b` (`index-BhlXnrmh.js`).
- [x] **Xanh sống `YICHRONOS-321` (`#1168 + #1169`) trên `80b62a045` (`index-Dltuu5oJ.js`):** 7/7 route Kinh Dịch sạch `.pdf`, `cung-sau` `422`, 6/6 probe `cdk/luan-*` `401`, `2.992` mục wiki `0` rò rỉ.
- [x] **Gộp sạch `#1175` (`c2c6e0284`, 5 điểm P3) & `#1180` (`6efc1a97a`, `YICHRONOS-322` vá 3 lỗi HTTP 500 + khóa `401 bat-tu/ai-chat` + bỏ tên tác giả `health_monthly_view.py`).**

## 🟢 0 mục chờ CEO

## ⏭️ Việc tiếp theo
1. Gộp PR `#1181` (`3db3525b9`, ẩn trọn 31 điểm `Lê Văn Sửu` + `Hình 3-14`/`tr.117-118`, đã `ĐẠT 0/0/0/2`) khi CI `53025860933` xanh.
2. Kéo bản dựng GHCR chứa `#1175 + #1180 + #1181` lên live, đo sống và mời `oz-kiem-dinh` chốt đóng trọn `319 + 321 + 322`.
3. Cập nhật chú thích cũ `Dockerfile:114-115` (`62 PDF` → `91 PDF`) và rà siết miền giá trị `compat-batch` / câu `cau` ngắn `vu_tru_can_cu.py` ở đợt bảo trì kế.

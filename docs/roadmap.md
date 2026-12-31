# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ gọn (`<= 80` dòng / `<= 8 KB`). Lịch sử chi tiết lưu tại [roadmap-den-2026-12-28.md](lich-su/roadmap-den-2026-12-28.md).

**Cập nhật:** 2026-12-31 (`origin/main` @ `b23024dc7`) · **Live `https://kinhdich.online`:** **ĐẠT ĐÓNG `Ca 304–304f`** (`index-4fJdZUh6.js`, `0 P0 / 0 P1 / 0 P2 / 0 P3`!) · **Tàu Gộp Mode A:** `allow_auto_merge=true`, `ci.yml` chống chạy trùng.

## 🎯 Bảng Đích Sứ Mệnh 4 Cột

| Cột đích | Trạng thái đo thật (`b23024dc7`) | Đích tiếp theo | Bằng chứng |
| :--- | :--- | :--- | :--- |
| **1. Sách PDF 6/6 (`PUBLIC-DOMAIN`)** | **`119` sách có `content.md` (`74` chuẩn `PUBLIC-DOMAIN`, `45` non-PD)** · **`59` PDF PD** (`#867` nhúng tường minh **`55/55`** vào Docker, bỏ hoàn toàn glob, `0` non-PD) · Bát Tự `v10.0` (`#848`) & **`v11.0`** (`#863`, `94` tr, `tu_bad=[]`, `0` dấu `*`) · *Ngọc Hạp Ký* (`#854`) & *Thương Hàn Luận* (`#859`) sạch `/ToUnicode` Pinyin · *Hiệp Kỷ Q.3–4* (`#865`), *Lục Nhâm Q.3–4* (`#871`) | Vá `/ToUnicode` Pinyin hậu gộp `#851` (*Linh Khu*) & `#855` (*Tiềm Hư Luận*); mở PR Docker tường minh `55 → 58+` (`#861`, `#865`, `#871`, `#872`); **giữ `#873` (*Ngũ Vận Lục Khí*) ngoài Docker** tới khi sửa `content.md` P1 | `#848`, `#854`, `#859`, `#861`, `#863`, `#865`, `#867`, `#871` |
| **2. Wiki Kim Cương & Chuyên khảo** | **Tử Vi:** `79` chuyên khảo (`#803`) · **Bát Tự:** `32` chuyên khảo đánh số (`01..32`, `#868` Ch. `31` + `#869` Ch. `32`) · **Nhân Tướng:** `27` báo cáo đánh số (`01..27`, `#861` ấn phẩm `#14` Duchenne, `#860` Hoa tay) · **Bàn duyệt Atoms:** mở mù **`72.364/72.364`**, sạch tím AI (`#781`) | Đóng băng sửa lỗi dữ liệu *Mantegazza* / *William James* (`4→5`) và PR `#870` (gỡ xung đột `#867`); tái kiểm `#874`, `#875`, `#876` | `#781`, `#816`, `#825`, `#850`, `#860`, `#861`, `#868`, `#869` |
| **3. Bảo mật Bản quyền & Live `kinhdich.online`** | **Vách bản quyền sống ĐẠT (`ok: true`):** `73/73` PD, **`0` non-PD lộ** (giảm `43 → 0`), `403` + `private, no-store` + `Vary` (`#801`, `#807`, `#833`, `#811`) · **ĐẠT ĐÓNG `Ca 304–304f`:** `12-mon 10/10`, `24-tab 24/24` Desktop & Mobile, `144/144` ma trận | Kéo bản dựng GHCR mới (`>= 73ce1d5a1`) lên live để phủ `#854` (*Ngọc Hạp Ký* `118.491 B`), `#859` (*Thương Hàn Luận* `110.776 B`) & `#867` (`55/55` PDF) | `index-4fJdZUh6.js`, `#801`, `#807`, `#811`, `#833`, `#814`, `#867` |
| **4. Kiểm định & Hạ tầng (`319` cổng)** | **`tests/gate_files.txt = 319`** · Quét `/ToUnicode` toàn bộ `75` PDF tracked xác nhận chỉ còn `#851` & `#855` (ngoài bộ lịch sử `v1–v7`) bị vỡ caron | Sửa `test_dot215_index_209.py` (`366` vs `363` do `#856`); khóa kiểm `/ToUnicode` cho các PDF mới; theo dõi `#779/#791/#792/#820/#828/#837/#846/#870` | `#814`, `#832`, `#854`, `#859`, `#867` |

## 📚 Khoá bản quyền cứng

- Giữ khóa *Campbell 1931* tới hết `2027-01-01`, giữ khóa *Cheiro 1959*, cấm dịch *Kim Thuyết*.
- `45/119` sách non-PD khóa cứng ở tầng API (`401/403`) và **0** tệp non-PD trong `Dockerfile` / `.dockerignore`.

## ✅ Chặng đã khép (`#814–#871` & Ca 304–304f)
- [x] **Đạt đóng `Ca 304–304f`** trên `https://kinhdich.online` (`index-4fJdZUh6.js`, `0 P0/P1/P2/P3`).
- [x] **Vách bản quyền & Docker zero-glob:** `#811`, `#814`, `#833`, `#867` (`55/55` PDF tường minh, bỏ glob).
- [x] **Sửa P1 `/ToUnicode` Pinyin & Toán học:** `#816`, `#825`, `#832` (`#815` + `#843`), `#835` (`<hr />`), `#848`, `#850`, `#854`, `#859`.
- [x] **Ấn phẩm & Chuyên khảo:** `#821`, `#824`, `#826`, `#827`, `#829`, `#830`, `#834`, `#860`, `#861`, `#863`, `#865`, `#868`, `#869`, `#871`.

## 🟢 0 mục chờ CEO (đã đóng băng toàn bộ ngày 30/12/2026)

## ⏭️ Việc tiếp theo
1. **Gộp ngay khi CI xanh:** PR vá `/ToUnicode` Pinyin **`#851` (*Linh Khu*) + `#855` (*Tiềm Hư Luận*)**, và **`#872`** (*Lục Nhâm Q.5–6*, đã `ĐẠT`).
2. **Mở PR Docker tường minh `55 → 58+`** (`#861`, `#865`, `#871`, `#872` — **loại trừ `#873`** cho tới khi sửa xong P1 trong `content.md`).
3. **Kéo GHCR mới (`>= 73ce1d5a1`) lên `https://kinhdich.online`**, xác nhận `ngoc-hap-ky` (`118.491 B`) & `thuong-han-luan` (`110.776 B`).
4. **Hậu kiểm & chặn lỗi:** sửa P1 `content.md` của **`#873`** (`岐伯 → Khổng Tử ×5`, trùng heading, nhãn bản nháp, cắt 478 ký tự); giữ chặn `#779/#791/#792/#820/#828/#837/#846/#870`; xử lý P2 `#835` (vòng `<ul>` bỏ `- - -`, cache PDF `"v2|"→"v3|"`).

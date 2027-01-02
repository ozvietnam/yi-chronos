# ADR-0058: SEO/GEO Tết Đinh Mùi 2027, thẻ ảnh chia sẻ Zero-PII & khóa chịu tải 20×

- **Ngày:** 2027-01-02
- **Người/AI quyết:** Điều phối `yi-chronos` (đóng P2 của PR cập nhật bản đồ `#2108`, triển khai chuẩn vận hành `0058`)
- **Trạng thái:** **đã chốt** (`5/5` PR đã gộp vào `main`: `#2064`, `#2065`, `#2068`, `#2069`, `#2081`)
- **Nền tảng kế thừa:** `ADR-0040` (mốc âm lịch/múi giờ), `ADR-0052` (mặt tiền đời thường Tầng 1), `ADR-0054` (hình tượng đời sống hiện đại 2027), `ADR-0056` (phủ bảng từ điển Tầng 1), `ADR-0057` (xử lý cục bộ trình duyệt)
- **Phạm vi:** `engine/cross_paradigm/tong_van_2027.py`, `client/webapp/src/utils/hoiTuCardPng.js`, `client/webapp/src/utils/tongVan2027CardPng.js`, `client/webapp/src/components/TrangHoiTuPanel.vue`, `client/webapp/src/components/TongVan2027Card.vue`, `client/webapp/index.html`, `client/webapp/public/{llms.txt,sitemap.xml,robots.txt,og-tet-2027.png}`, `engine/yi_library/restored_books.py`, `api/main.py`, `scripts/bench_load_20x_2027.py`, `docs/design/ZERO-DOWNTIME-DEPLOY-PLAN.md`

## Bối cảnh
Dịp cao điểm Tết Đinh Mùi 2027 (Lập Xuân `04/02/2027 08:45:59`, 29 Chạp `05/02/2027`, Mùng 1 Tết `06/02/2027`), lượng truy cập và nhu cầu chia sẻ kết quả dự kiến tăng mạnh, đồng thời bộc lộ bốn khoảng trống cụ thể trên `origin/main`:
1. Văn bản Tầng 1 của `POST /api/cross-paradigm/tong-van-2027` vẫn sót một số từ chuyên môn và con số phần trăm (`Nhật chủ`, `nội lực X%`, `đại vận`, `hào N động`, `Thể và Dụng`) gây khó đọc cho người mới.
2. Người dùng chưa có ảnh thẻ gọn sạch để chia sẻ Hội Tụ 2027 và Tổng Vận Đinh Mùi 2027 mà không lộ ngày sinh hay dữ liệu cá nhân (`Zero-PII`).
3. Siêu dữ liệu SEO/GEO (OpenGraph, Twitter Card, JSON-LD `@graph`, `llms.txt`, `sitemap.xml`, `robots.txt`, ảnh xem trước `1200×630`) chưa đồng bộ cho chủ đề Tết Đinh Mùi 2027.
4. Tuyến `GET /api/library/restored-books/list` phải quét thư mục và tuần tự hóa toàn bộ danh mục sách cổ trên mỗi yêu cầu (`p50 969.18 ms`, `p95 1658.13 ms` khi đo `20` luồng đồng thời), đồng thời cần kế hoạch giảm gián đoạn triển khai (`~15s HTTP 502 → Traefik 404` đã ghi nhận ở Ca 389).

Ngoài ra, việc vận hành nhiều PR song song cần được ghi thành chuẩn cố định để tránh chồng tệp, phình cây làm việc phụ (`worktree`) hoặc làm gãy bất biến xác thực.

## Các phương án đã cân nhắc
- **A. Dựng ảnh chia sẻ ở máy chủ + tối ưu SEO bằng trang tĩnh mới + tăng số máy chủ để chịu tải.**
  Loại vì đẩy dữ liệu đọc của người dùng lên máy chủ làm tăng bề mặt lộ thông tin cá nhân, dễ tốn tài nguyên đồ họa ở cao điểm Tết và tăng chi phí mà không gỡ nghẽn gốc tại `restored_books.py`.
- **B. Sửa tuần tự một PR lớn gộp cả nội dung Tầng 1, giao diện, SEO/GEO và hiệu năng.**
  Loại vì khó kiểm toán độc lập, dễ xung đột khi hoàn tác từng phần và kéo dài thời gian chờ kiểm tra tự động (`CI`).
- **C. Tách 5 PR vùng tệp rời nhau: làm sạch ngôn ngữ Tầng 1, vẽ thẻ ảnh `1080×1350` cục bộ Zero-PII, nâng cấp SEO/GEO tĩnh, bộ đệm danh mục sách có khóa chống tràn + đo tải `20×` và kế hoạch triển khai không gián đoạn.**
  Chọn phương án này.

## Quyết định

### 1. Năm hạng mục kỹ thuật đã chốt và gộp vào `main`

| PR | Mã cam kết | Hạng mục & quyết định chính | Bằng chứng kiểm chứng |
| :--- | :--- | :--- | :--- |
| `#2064` | `06b34f368` | **Việt hóa Tầng 1 `tong-van-2027` (`[387-TV27-HV-01]`):** `Nhật chủ` → `Bản chất gốc`; bỏ `%` và `nội lực X%` sang mô tả mức nền đời thường (`< 20`, `20–<45`, `45–<70`, `>= 70`, giữ `bat_tu.phe_minh_pct` cho Tầng 2/3); `đại vận` → `chu kỳ 10 năm ...`; `hào N động` → `điểm chuyển ở bước thứ ...`; `mai_hoa_tet.the_dung_summary_vi` đổi `Thể và Dụng` sang `phần gốc` / `hoàn cảnh bên ngoài` (đủ 5 quan hệ, giữ `the_dung_code`). | `tests/test_387_tv27_clean.py`: `0 hits` / `16` mẫu cấm; `MAX_JACCARD4` `P1..P4` `0.2476`, `P1..P4+ref` `0.2477`, `_PROFILES` `0.1486`, `_PROFILES_CA388B` `0.2443` (`< 0.35`), `N1–N4` `0.3756` (`< 0.40`) (4 tệp test liên quan: `18 passed`; riêng `test_387_tv27_clean.py` có `7` ca). |
| `#2065` | `705c1f29e` | **Thẻ ảnh Trang Hội Tụ `1080×1350` PNG cục bộ Zero-PII:** thêm `client/webapp/src/utils/hoiTuCardPng.js` vẽ 100% bằng Canvas 2D thuần tại trình duyệt (không gọi mạng, không phông ngoài), gắn nút trong `TrangHoiTuPanel.vue` (`min-height: 44px`, dự phòng Web Share API, thu hồi canvas `0×0` trong `finally`). Bảng màu giấy dó (`#F8F4EC`), mực tàu (`#1F1C18`), son ấn (`#A62C2B`), vàng kim trầm (`#B08D57`), `0` tím AI. | Lọc sạch thông tin định danh, `%`, mã nội bộ (`ADR-`, `TIER_`, `card-`), dịch giả/sách ngoài phạm vi PD và từ chuyên môn. Vitest `2 files, 16/16 passed` (`hoiTuCardPng.test.js`: `6`, `TrangHoiTuPanel.test.js`: `10`); `npm run build` đạt. |
| `#2068` | `23ab43aa7` | **SEO/GEO Tết Đinh Mùi 2027:** cập nhật `client/webapp/index.html` (`title`, `meta description` 137 ký tự giải mã / 141 thô, `og:*`, `twitter:*`, JSON-LD `@graph` gồm `WebSite`, `WebApplication`, `Organization`, `FAQPage` 4 câu hỏi giữ `url`/`inLanguage: "vi"`/`0` `offers`); `public/llms.txt` (mốc Lập Xuân `04/02/2027 08:45:59`, 29 Chạp `05/02/2027`, Mùng 1 Tết `06/02/2027`; tại thời điểm PR ghi nhận `734` thư mục kho cổ tịch, `689` ấn phẩm PD mở công khai); `public/sitemap.xml` (`lastmod 2027-01-02`); `public/robots.txt` (cho phép `/` và `/api/library/restored-books/list`, chặn `/api/` và `/api/admin/`); ảnh `public/og-tet-2027.png` (`1200×630` RGB, `258066` byte, Tiên Thiên Bát Quái đúng chuẩn, bảng màu giấy dó, `0` tím AI). | `xmllint --noout` đạt; JSON-LD hợp lệ; `pytest tests/test_seo_geo_cache_headers.py` `7 passed`; `vitest` `chunkReload.test.js` `18/18 passed`; `npm run build` đạt. |
| `#2069` | `ff252ce22` | **Thẻ ảnh Tổng Vận Đinh Mùi `1080×1350` PNG cục bộ Zero-PII:** thêm `client/webapp/src/utils/tongVan2027CardPng.js` vẽ Canvas 2D thuần theo danh sách trường cho phép (`allowlist`) phi định danh, gắn nút trong `TongVan2027Card.vue` (ưu tiên `navigator.share` khi hỗ trợ, rơi xuống tải PNG, giữ nguyên `AbortError`, thu hồi canvas `0×0`, `min-height: 44px`, tôn trọng `prefers-reduced-motion`). Cùng bảng màu giấy dó, `0` tím AI. | Lọc sạch `%`, `dụng/hỉ/hỷ/kỵ thần`, `Nhật chủ`, `đại vận`, `hào <n> động`, `Thể và Dụng`, tên dịch giả ngoài PD. Vitest `24/24 passed` (`tongVan2027CardPng.test.js`: `11`, `TongVan2027Card.test.js`: `13`); `npm run build` đạt. |
| `#2081` | `c7d5af93a` | **Khóa chịu tải `20×` & kế hoạch triển khai không gián đoạn:** thêm công cụ đo `scripts/bench_load_20x_2027.py` (`20×10 = 200 req/tuyến`, mặc định chỉ loopback), `tests/test_bench_load_20x_smoke.py`, và `docs/design/ZERO-DOWNTIME-DEPLOY-PLAN.md` (phân tích lỗi `~15s HTTP 502 → Traefik 404`, đề xuất Blue/Green Traefik hoặc `docker-rollout` `start-first`, chưa sửa tệp deploy live). Gỡ nghẽn `GET /api/library/restored-books/list` bằng bộ đệm an toàn đa luồng có khóa chống tràn (`engine/yi_library/restored_books.py`, `api/main.py`) theo vân tay `(mtime_ns, size)` (`sig_ttl_sec=0.0` cho `list_books()`/owner; `sig_ttl_sec=5.0` đệm JSON UTF-8 cho `public_only=True`, giữ nguyên schema và header `Vary`/`Cache-Control`). | Đo loopback `200 req/tuyến`: `restored-books/list` `p50` `969.18 → 23.54 ms` (`~41×`, `workers=2`) / `13.85 ms` (`~70×`, `workers=4`); `p95` `1658.13 → 283.98 ms` (`workers=2`) / `33.32 ms` (`workers=4`). `6/6` tuyến `err=0`, `p95 < 400 ms`. `pytest` `47 passed` (sau vá 2 P2 + P3). |

### 2. Số đo chịu tải `20×` chi tiết (`#2081`, `200 req/tuyến`)

| Tuyến API | Trước (`w=2`) `p50 / p95 ms` | Sau (`w=2`) `p50 / p95 ms` | Sau (`w=4`) `p50 / p95 ms` | Lỗi |
| :--- | ---: | ---: | ---: | ---: |
| `GET /api/health` | `2.42 / 3.75` | `7.54 / 12.34` | `1.97 / 4.02` | `0` |
| `GET /api/library/restored-books/list` | `969.18 / 1658.13` | `23.54 / 283.98` | `13.85 / 33.32` | `0` |
| `GET /api/tu-vi/luu-nien-12-thang` | `19.72 / 31.19` | `37.57 / 65.83` | `13.20 / 22.17` | `0` |
| `POST /api/cross-paradigm/tong-van-2027` | `17.94 / 55.89` | `53.07 / 166.56` | `23.70 / 42.80` | `0` |
| `GET /api/wiki-12-tang/overview` | `1.80 / 124.20` | `4.78 / 10.54` | `1.85 / 3.30` | `0` |
| `GET /api/yi-wiki/case-studies` | `390.87 / 588.30` | `140.29 / 292.27` | `10.17 / 375.17` | `0` |

### 3. Quy chuẩn vận hành bầy ong song song (bắt buộc cho các đợt kế tiếp)
1. **Phân vùng tệp rời nhau (`A ∩ B = ∅`):** mỗi tác nhân phụ (`PR`) sở hữu một tập tệp không giao nhau với các nhánh đang mở; tách riêng nhánh cô lập và `worktree` riêng.
2. **Kiểm toán độc lập chỉ đọc trước khi gộp:** người viết khác người chấm; mọi PR phải được soát độc lập và vá xong các điểm P0/P1/P2 trước khi gộp.
3. **Trần cây làm việc phụ (`worktree`):** giữ tổng số `worktree` đang mở `< 30` (thực tế tại thời điểm lập ADR: `29`), dọn ngay sau khi nhánh đã gộp.
4. **Cổng CI xanh trên mã băm đầy đủ (`40` ký tự):** mọi quyết định gộp đều phải kiểm tra trạng thái CI xanh khớp đúng mã băm `HEAD` đầy đủ 40 ký tự cuối cùng của PR.
5. **Bảo toàn bất biến xác thực:** giữ `grep -c '^def _dep_require_' api/main.py == 2` (đã xác minh trực tiếp trên `1c25831af`) và không động chạm tệp deploy live hay `tests/gate_files.txt` khi không nằm trong phạm vi PR.

## Vì sao ⭐
- **Không đánh đổi quyền riêng tư để lấy tính năng lan tỏa:** vẽ thẻ ảnh `1080×1350` hoàn toàn cục bộ trên Canvas 2D giúp khách chia sẻ đẹp ngày Tết mà không gửi bất kỳ byte ảnh hay ngày sinh nào lên máy chủ.
- **Đọc được cho người mới mà không mất độ chính xác nền:** thay thuật ngữ và `%` ở Tầng 1 nhưng giữ nguyên trường số (`bat_tu.phe_minh_pct`, `the_dung_code`) giúp Tầng 2/3 và các cổng kiểm thử khoa học không bị sai lệch.
- **Sửa đúng điểm nghẽn có số đo:** bộ đệm danh mục sách giải quyết đúng nguyên nhân `969 ms → 13.85 ms` (`~70×` ở `4` worker) thay vì mở rộng hạ tầng mù quáng, đồng thời giữ `sig_ttl_sec=0.0` cho đường quản trị để không hiển thị dữ liệu cũ.
- **Kỷ luật bầy ong giúp tốc độ cao mà vẫn an toàn:** tách vùng tệp rời nhau + kiểm toán độc lập + khóa CI `40`-char SHA + trần `< 30` `worktree` ngăn chặn xung đột và hồi quy dây chuyền.

## Hệ quả
- **Được:**
  - Bộ ba sẵn sàng cho Tết Đinh Mùi 2027: nội dung Tầng 1 đời thường sạch, 2 thẻ ảnh chia sẻ Zero-PII (`1080×1350`), siêu dữ liệu SEO/GEO đầy đủ kèm `og-tet-2027.png` (`1200×630`).
  - Hiệu năng chịu tải cục bộ `20×` đạt `6/6` tuyến `err=0` và `p95 < 400 ms`; có sẵn lộ trình triển khai không gián đoạn để thực thi có kiểm soát ở bước sau.
  - Chuẩn phối hợp bầy ong song song được văn bản hóa rõ ràng, đóng dứt điểm mục P2 của kiểm toán `#2108`.
- **Mất / đánh đổi:**
  - Đệm JSON UTF-8 ở đường khách công khai (`public_only=True`) có độ trễ tối đa `5.0` giây khi danh mục sách vừa cập nhật; đường quản trị (`owner`) vẫn tức thời (`0.0` giây).
  - Kế hoạch `ZERO-DOWNTIME-DEPLOY-PLAN.md` mới ở mức thiết kế; việc chuyển hẳn sang Blue/Green hoặc `docker-rollout` cần cửa sổ triển khai và kiểm chứng riêng trên môi trường thật.
  - Phông chữ thẻ ảnh dùng phông hệ thống cục bộ để tránh tải mạng ngoài, nên nét chữ có thể khác nhau nhẹ giữa iOS, Android và máy tính để bàn.
- **Ảnh hưởng tới:** `engine/cross_paradigm/tong_van_2027.py`, `client/webapp/` (Hội Tụ, Tổng Vận 2027, SEO/GEO tĩnh), `engine/yi_library/restored_books.py`, `api/main.py`, quy trình kiểm thử tải và vận hành PR song song toàn kho `ozvietnam/yi-chronos`.

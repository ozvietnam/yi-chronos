# 📍 Đang làm gì ngay bây giờ

> "Bàn giao ca" ngắn gọn (`<= 60` dòng / `<= 6 KB`). Lịch sử chi tiết lưu nguyên văn tại [activeContext-den-2026-12-28.md](lich-su/activeContext-den-2026-12-28.md).

**Cập nhật:** 2026-12-29 (khuya) · Đã gộp trọn `#197..#202` (`main @ 4beb2c64`); đang nối cổng `245` tệp lên live `https://kinhdich.online`.

## Vừa hoàn tất (`oz-pr-auditor` `ĐẠT` & GitHub Actions `CI` 2/2 xanh)
- **PR `#202` (Đợt 6 `yi-tu-vi` `TN20–TN22`):** `N=600` Wikidata cân bằng kép (`p=1.0`, `0/6` Bonferroni, `MDE=0.5940`), `122/122` luật thỏa, cắt nhánh chết `30094`, sổ `101` dị bản, `Dual Barnum 95,92% → 33,98%`, dọn `cdk_cung_analyzer.py` tuổi mụ & import thừa.
- **PR `#201` (`326b2953`):** nối `test_c1`, `test_c2`, `test_c3` vào `tests/gate_files.txt` (`244`).
- **PR `#197..#200` (`e05cc5a2`):** dứt `9` thẻ `warn` (`144/144 ok`, `0` đổi `sourceQuote`), gộp chéo `source_pdf`, sửa mốc `1944` `ADR-0040`, diệt P0 LCG `%2`, `cross_dm` phủ `5` hành, đối xứng `_pair_score` (`0/10.000`).
- **PR `#196` (`eb5b80cce` live):** nền cổng `241` tệp, kiểm sống `https://kinhdich.online` ĐẠT (`PDF` ấm `0,62s`).

## Đang hoàn tất
- **PR `agy/wire-tu-vi-dot6-gate`:** thêm `tests/test_tu_vi_dot_6_wrapper.py` (`EXPECTED_FILES=245`), sửa `CACHE_DIR` `fetch_cohort_600_wikidata.py` sang `tempfile.gettempdir()` → kiểm toán → CI xanh → gộp → GHCR → deploy live `https://kinhdich.online`.
- **Lô `4.370` Thiết Bản GPU `0đ`:** đang dịch nền (`gpu-5060/qwen3.5:9b`, `--throttle-sec 0.65 --retries 3 --resume`, kiểm định trước khi nạp `WAL`).

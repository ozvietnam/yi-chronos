# 📍 Đang làm gì ngay bây giờ

> "Bàn giao ca" giữa các phiên. **Cập nhật CUỐI mỗi phiên.**

**Cập nhật lần cuối:** 2026-12-19 bởi Claude (Opus 5.5)

## Phiên gần nhất (2026-12-19: GĐ 1 ghim nguồn)
- **Đã làm:** gộp PR #81 (kế hoạch + ADR-0004). Dựng GĐ 1 trên nhánh `feat/ghim-nguon`, PR #82:
  `engine/atomization/ghim.py` + bảng `atom_ghim` / sổ `atom_ghim_ha_dau`; sage tách `>` lời sách / `~` diễn giải;
  2 bảng giao diện hiện nhãn "Diễn giải"; tách ý mới ghim ngay khi ghi; `test_ghim_nguon.py` vào cổng (180 tệp).
  **Kho Mac đã ghi** (sao lưu `data/yi_wiki/wiki.sqlite3.bak-ghim-20261219-001347`): 67.503 ý có trạng thái,
  hạ dấu 3.423 ý, lô `ghim_v1-20261219`.
- **Dừng ở đâu:** chờ CI PR #82 → gộp → deploy.
- **Việc tiếp theo:** sau deploy, đồng bộ máy chủ: sao lưu DB máy chủ → chép 2 bảng `atom_ghim` + `atom_ghim_ha_dau`
  (dump từng bảng, KHÔNG chép cả DB vì bảng sqlite-vec) → trong container chạy
  `engine.atomization.ghim.ap_dung_lo(conn, "ghim_v1-20261219")` (ảnh Docker không có `scripts/`) → kiểm số.
  Rồi GĐ 2 theo ADR-0004.

## Phiên trước (2026-12-18: "học hs-code-api, nâng cấp kho tri thức")
- **Đã làm:** đọc hs-code-api (ADR-0002/0005/0011/0012/0013/0014/0017/0020, `lib/tri-thuc/`); đo kho yi bằng
  `scripts/do_ghim_trich.py` (chỉ đọc); CEO chốt [ADR-0004](decisions/0004-nang-cap-tri-thuc-ghim-nguon.md): đi 5 giai
  đoạn theo thứ tự, hạ dấu duyệt 3.433 ý không ghim được (có sổ khôi phục), giữ 2.032 ý kho nội-dung-sao.
  Gộp PR #80 (bản đồ tiến độ). Đăng ký việc GPU #133/#134 (tách ý 286 đoạn Tử Vi) trên bảng việc .131.
- **Còn treo:** khi QT duyệt và chạy xong GPU #133/#134 thì nhập kết quả **qua bước ghim**, embed bge-m3, đồng bộ máy chủ.

## Phiên trước nữa (2026-12-04 → 05: "tối ưu dự án")
- **Đã làm:** PR #79 (34 commit) gộp vào `main` bằng fast-forward ở `d1e85c88`, deploy xanh. Kiểm trên trang
  thật: `/` no-cache; asset gzip + immutable; asset không có → 404; Kp `NOAA_SWPC` số thật (3.0), không stale;
  planet-positions 5,03 s → 0,18 s lần hai; khách bị chặn ở `/api/yi-hermes/context/founder` (403) và
  `/api/auth/persons` (401); restored-books 200; container healthy; nhật ký 30 phút 0 lỗi; van an toàn không bật
  (Traefik chuyển đúng địa chỉ khách); Celery đủ 6 việc.
- **Đã bỏ hẳn auto-sync trên Mac** (CEO chốt, ADR-0002). Mac đang ở `main` sạch.
- **Dừng ở đâu:** bản đồ tiến độ này (nhánh `docs/ban-do-tien-do`, PR riêng).
- **Việc tiếp theo:** sáng 2026-12-06 xem lại máy chủ (mục 7 bước 15 của `docs/design/TOI-UU-2026-12-04.md`);
  rồi làm theo các quyết định CEO đưa ra ở mục 5.

## Lưu ý cho phiên sau
- **Mọi đẩy lên `main` đều deploy thật** (kể cả chỉ sửa test/script). Làm trên nhánh + PR.
- Lùi phiên bản nếu cần: image `ghcr.io/ozvietnam/yi-chronos:sha-b275ac8` là bản trước PR #79 (mục 7 bản ghi).
- Plugin claude-mem có thể tự chèn khối `<claude-mem-context>` vào `AGENTS.md` / `CLAUDE.md` trên Mac — đừng commit khối đó (kho công khai).
- Máy dev `.venv` thiếu `fpdf2` + `redis` → 6 test của cổng bị bỏ qua ở Mac; CI chạy đủ.

## Câu hỏi đang mở (cần người quyết)
- 16 việc ở mục 5 của `docs/design/TOI-UU-2026-12-04.md` (DB path, xoay khoá, cron Mac, số worker, Vercel dựng trùng,
  dọn ~11 GB Mac, lịch sử git, bản wiki gốc, tách main.py…).

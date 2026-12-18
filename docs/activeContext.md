# 📍 Đang làm gì ngay bây giờ

> "Bàn giao ca" giữa các phiên. **Cập nhật CUỐI mỗi phiên.**

**Cập nhật lần cuối:** 2026-12-18 bởi Claude (Opus 5.5)

## Phiên gần nhất (2026-12-18: "học hs-code-api, nâng cấp kho tri thức")
- **Đã làm:** đọc hs-code-api (ADR-0002/0005/0011/0012/0013/0014/0017/0020, `lib/tri-thuc/`); đo kho yi bằng
  `scripts/do_ghim_trich.py` (chỉ đọc); CEO chốt [ADR-0004](decisions/0004-nang-cap-tri-thuc-ghim-nguon.md): đi 5 giai
  đoạn theo thứ tự, hạ dấu duyệt 3.433 ý không ghim được (có sổ khôi phục), giữ 2.032 ý kho nội-dung-sao.
  Gộp PR #80 (bản đồ tiến độ). Đăng ký việc GPU #133/#134 (tách ý 286 đoạn Tử Vi) trên bảng việc .131.
- **Dừng ở đâu:** bắt đầu GĐ 1 (ghim nguồn) trên nhánh riêng.
- **Việc tiếp theo:** GĐ 1 → chạy nâng cấp DB trên máy chủ sau deploy (sao lưu trước, chỉ thêm cột + bảng sổ);
  khi QT duyệt và chạy xong #133/#134 thì nhập kết quả **qua bước ghim**, embed bge-m3, đồng bộ máy chủ.

## Phiên trước (2026-12-04 → 05: "tối ưu dự án")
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

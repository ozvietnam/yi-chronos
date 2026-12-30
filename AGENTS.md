# YI-Chronos — AGENTS.md

> Cửa vào cho **mọi AI + mọi người** (chuẩn mở AGENTS.md — Claude Code, Cursor, Copilot, Codex, Gemini đều đọc).
> Đây cũng là **HARNESS TIẾN ĐỘ**: giao thức bên dưới giữ cho dự án luôn có người cầm bản đồ, đưa về đích —
> không phụ thuộc trí nhớ của riêng ai. Luật làm việc chi tiết (Iron Rules) ở `CLAUDE.md`.

## Dự án này là gì
YI-Chronos (kinhdich.online) — nhà xuất bản Đông phương học AI-driven: phục dựng + dịch sách cổ (Kinh Dịch,
Mai Hoa, Tử Vi, Bát Tự, Hoàng Cực, Thiết Bản…) thành sách PDF, và một trang web chiêm-cứu đọc lá số / quẻ theo
lối **đọc đồng dạng, không đoán vận** (Iron Rules #4/#6/#8/#9). Chi tiết ở `docs/projectbrief.md`.

---

## 🧭 GIAO THỨC BẢN ĐỒ TIẾN ĐỘ — BẮT BUỘC

### 1) ĐẦU phiên — ĐỌC bản đồ (2 phút, không bỏ qua)
1. `docs/projectbrief.md` — dự án là gì, kiến trúc, ranh giới.
2. `docs/roadmap.md` — **đang ở mốc nào, việc kế tiếp là gì**.
3. `docs/activeContext.md` — phiên trước dừng ở đâu, việc đang dở.
4. Lướt `docs/decisions/` — các quyết định đã chốt (**KHÔNG được phá âm thầm**).
→ Mở đầu bằng 1 câu: *"Ta đang ở mốc **X**, việc tiếp theo là **Y**."*

### 2) TRONG phiên — LÁI về đích
- Bám `roadmap.md`. Việc mới phát sinh → ghi vào `roadmap.md` mục **Sắp tới**, rồi quay lại việc chính.

### 3) KHI có QUYẾT ĐỊNH / đổi hướng — GHI ADR
- Mỗi quyết định thật → `docs/decisions/NNNN-tieu-de.md` theo mẫu `docs/decisions/0000-template.md`.
- Vì sao: AI và người mới không thấy *lý do* sẽ vô tình sửa mất chính lý do đó.

### 4) CUỐI phiên — CẬP NHẬT bản đồ (bắt buộc — phần hay bị quên nhất)
1. `docs/roadmap.md`: tick việc xong, thêm việc mới, dời "mốc hiện tại".
2. `docs/activeContext.md`: *"phiên này làm gì · dừng ở đâu · việc tiếp theo"*.
3. Commit trên nhánh + Pull Request. **Sau khi gộp `main` và đợi dựng xong image GHCR (`ADR-0026`), BẮT BUỘC đưa thẳng lên máy chủ `kinhdich.online` + kiểm sống (API & trình duyệt) rồi mới báo cáo CEO** — CEO không review code hộ (luật 2026-12-29).
4. **Quy chế Tàu Gộp Mode A (`ozvietnam/yi-chronos`):** `allow_auto_merge=true`, `delete_branch_on_merge=true`. Mọi PR đạt kiểm toán độc lập (`oz-pr-auditor` 0 P0/P1/P2) và CI xanh thì gộp ngay (`gh pr merge --squash` hoặc `--merge` khi xếp tầng); nếu repo chưa có required check khiến `--auto` không tự chờ, dùng timer kiểm CI xanh rồi gộp, cấm dừng ngồi đợi.

---

## Quy ước dự án
- **Cổng kiểm tra** (phải xanh trước khi deploy): `PYTHON=.venv/bin/python3 bash scripts/ci/gate.sh` (~90 giây).
- **Webapp:** `cd client/webapp && npx vitest run && npm run build`.
- **Chạy thử API:** `.venv/bin/python3 -m uvicorn api.main:app --port 8000` · webapp `npm run dev` (5173).
- **Secrets:** khoá API nhập qua tab ⚙️ Cài đặt (lưu `data/ai_keys.json`, gitignored). KHÔNG dán khoá vào chat, KHÔNG commit `.env`, `auth.json`, `*.db`, `*.sqlite3` (Iron Rule #7).
- **Kho này CÔNG KHAI trên GitHub** — không đưa dữ liệu cá nhân (ngày sinh, lá số của người thật) vào tệp được theo dõi.

## Runtime Execution Policy (User Preference)
- Prefer external model APIs first for heavy processing and large-batch workloads.
- Reserve Cursor model/token usage for hard reasoning, architecture decisions, and complex problem solving.
- Keep API keys in `.env.local` only (never commit secrets into repository files).

## Bản đồ tài liệu (3 tầng tri thức)
- 📐 **Blueprint** → `docs/projectbrief.md`
- 🗺️ **Lộ trình** → `docs/roadmap.md` · **Đang làm** → `docs/activeContext.md`
- 🧾 **Quyết định** → `docs/decisions/`
- 🕸️ **Bản đồ CODE** (tự động) → `.codegraph/` — `codegraph explore "<câu hỏi>"`
- 🏗️ **Hạ tầng / deploy** → `docs/design/TOI-UU-2026-12-04.md` mục 7 (kiểm sau deploy, lùi phiên bản) + repo `oz-infra-codex` (Gitea)

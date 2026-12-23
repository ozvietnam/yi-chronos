# Blueprint — YI-Chronos

> Bản thiết kế gốc. Ít thay đổi. Khi kiến trúc đổi lớn → cập nhật ở đây + ghi 1 ADR.

## 🎯 Mục tiêu
Phục dựng, dịch và xuất bản kho sách Đông phương học (Hán / Hán Nôm → Việt) thành **sách PDF** có mục lục, chú
thích, hình vẽ lại; đồng thời dùng chính tri thức đó cho một trang web chiêm-cứu (kinhdich.online) đọc lá số /
quẻ theo lối **đọc đồng dạng** của các Tổ sư — không đoán vận.

## 👤 Người dùng & giá trị
- **CEO (chủ dự án, đồng tác giả)**: dịch giả + biên tập; đọc sâu từng cuốn (Phase 2), duyệt tri thức vào wiki.
- **Người dùng web** (hiện chủ yếu là CEO và người thân): xem lá số Tử Vi / Bát Tự / quẻ Mai Hoa…, được dẫn về
  câu chữ gốc của sách, ra về **bớt dính mắc** chứ không phải "biết trước tương lai".

## 📦 Phạm vi
- **Làm:** bookflow 6 bước (`docs/BOOKFLOW-V2.md`) · wiki tri thức có nguồn (`data/yi_wiki/wiki.sqlite3`) ·
  các engine tính toán (Tử Vi, Bát Tự, Mai Hoa, Hoàng Cực, Thiết Bản, Kỳ Môn…) · web chiêm-cứu · ví xu.
- **KHÔNG làm:** đoán giàu-nghèo / sống-chết / cờ bạc (Iron Rule #9); trộn các trường phái thành một
  (Iron Rule #3); nhảy phase khi CEO chưa quyết (Iron Rule #2); điền nghĩa không có nguồn (quote-or-silence).

## 🏛️ Kiến trúc tổng
```
Trình duyệt ── Vue 3 + Vite (client/webapp, build ra dist/)
     │
Traefik (TLS) ── gunicorn + 9 UvicornWorker: FastAPI (api/main.py) ── engine/* (tính toán, 0-LLM khi được)
     │                                   │                              └─ engine/ai/providers (8 nhà cung cấp LLM)
     │                                   ├─ SQLite: data/yi_users (tài khoản), wiki.sqlite3, yi_chronos.sqlite3…
     │                                   └─ collectors/ (NASA JPL, NOAA Kp — có bộ đệm dùng chung)
     └─ Celery worker + beat ── Redis (hàng đợi, giới hạn tần suất)
```
- Máy chủ thật: VPS 4 nhân / 16 GB, Docker Compose (`docker-compose.prod.yml`), ổ dữ liệu `/opt/yi-chronos/data`
  gắn đè lên `data/` của image.
- Đưa lên: đẩy `main` → GitHub Actions `deploy.yml`: cổng kiểm tra → dựng image GHCR (`:latest` + `:sha-<7>`)
  → đưa lên máy chủ bằng tay qua SSH, kiểm sức khoẻ từ chính VPS (ADR-0025).
- Máy dev: Mac M4 (Ollama / LM Studio cho việc nặng miễn phí; OCR MinerU, qwen-vl).

## 🧰 Công nghệ
Python 3.14 (dev) / 3.12 (CI, image) · FastAPI · SQLite (+ sqlite-vec) · Celery + Redis · Vue 3 + Vite ·
Pandoc + WeasyPrint (xuất PDF) · MinerU / qwen2.5-VL (OCR) · nhiều LLM qua `engine/ai/providers`.

## ⛓️ Ràng buộc & nguyên tắc bất biến
- Iron Rules trong `CLAUDE.md` (nghiên cứu giải pháp sẵn trước, phase, đa phái, đọc đồng dạng, git safety…).
- Kho mã CÔNG KHAI: không dữ liệu cá nhân, không secrets trong git.
- Cổng kiểm tra xanh mới được deploy; mọi đẩy `main` đều deploy (ADR-0003).
- Chi phí: LLM miễn phí / local trước, trả phí khi cần (mục "Cost-aware compute" trong `CLAUDE.md`).

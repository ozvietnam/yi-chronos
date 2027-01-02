# Kế hoạch triển khai không gián đoạn (Zero-Downtime Deploy) cho YI-Chronos

> Trạng thái: **Bản thiết kế (`decisions/0058`)** — **chưa** sửa `docker-compose.prod.yml`, `deploy/remote_deploy.sh` hay `gunicorn.conf.py` đang chạy thật.  
> Phạm vi: 1 máy chủ VPS Linux chạy Docker Compose + Traefik v3 (host network) + ổ bind-mount SQLite dùng chung.

---

## 1. Nguyên nhân gốc của ~15 giây `HTTP 502 → Traefik 404` (Ca 389, Wave 46 → 47)

Đối chiếu trực tiếp cấu hình hiện tại trên `origin/main` (`docker-compose.prod.yml`, `deploy/remote_deploy.sh`, `gunicorn.conf.py`, `Dockerfile`):

| Thành phần | Hiện trạng trong repo | Hệ quả khi hoán đổi bản mới |
|---|---|---|
| `docker-compose.prod.yml` | Gắn cứng `container_name: yi-chronos` và dùng tag động `image: ghcr.io/ozvietnam/yi-chronos:latest` | Docker **không thể** bật container mới song song trước khi tắt container cũ; bắt buộc dừng/xóa bản cũ trước. |
| `deploy/remote_deploy.sh` | `docker compose pull` → `docker compose up -d --remove-orphans` (hoặc `--force-recreate` khi vận hành tay) → `sleep 8` → `docker exec ... cp -rf embedded_data/. data/` | Ngoài khoảng chết mạng, dữ liệu tĩnh (`tu_vi`, `seeds`, `than_so`, `restored_books`, `yi_publishing`) còn bị chép đè **sau** khi container mới đã bật, dễ gây race đọc tệp dở. |
| `gunicorn.conf.py` | `preload_app = False`, `workers = max(3, 2*cpu+1)`, `timeout = 180`, `graceful_timeout = 30`, `keepalive = 5` | Mỗi worker tự import Python/FastAPI/engine độc lập sau khi container bật nên thời gian sẵn sàng (ready) kéo dài nhiều giây. |
| `Dockerfile` | `HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 CMD curl -f http://127.0.0.1:8000/api/health \|\| exit 1` | Trong Compose không ghi đè chu kỳ ngắn hơn, và Traefik không khai báo active `loadbalancer.healthcheck` — nên Traefik chỉ biết trạng thái qua Docker event/nhãn. |
| `deploy/remote_deploy.sh` | `sleep 45` sau log để chờ `worker` | Tăng tổng thời gian giữ khóa deploy nhưng không giúp lấp khoảng trống `yi-chronos`. |

Diễn tiến chính xác tạo ra **~15 giây gián đoạn** (`HTTP 502 → Traefik 404 → HTTP 200`):

```text
t = 0s       Compose gửi SIGTERM, dừng và gỡ container cũ `yi-chronos` (do trùng container_name).
t ≈ 0–2s     Traefik vẫn giữ IP container cũ trong bộ nhớ tạm khi socket :8000 đã đóng
             → khách gặp HTTP 502 Bad Gateway.
t ≈ 2–12s    Không còn container nào chạy mang nhãn `traefik.http.routers.yi-chronos`
             → Traefik gỡ router hoàn toàn → khách gặp HTTP 404 ("404 page not found").
t ≈ 12–15s+  Container mới tạo xong, Gunicorn master khởi động N worker (`preload_app = False`),
             mở lại :8000, Traefik bắt sự kiện Docker và khôi phục router → HTTP 200.
             (Cùng lúc script vẫn còn đang chạy `cp -rf embedded_data/. data/` sau `sleep 8`.)
```

---

## 2. So sánh phương án chuyển đổi không gián đoạn

| Tiêu chí | PA1: Blue/Green Traefik (Khuyến nghị) | PA2: `docker-rollout` (`start-first`) | PA3: Docker Swarm / K8s |
|---|---|---|---|
| Độ phức tạp vận hành trên 1 VPS | Trung bình (thêm file provider động) | Thấp (ít đổi cấu trúc nhất) | Rất cao (quá khổ cho 1 máy) |
| Chặn `502` và `404` khi đổi bản | **Triệt để (~0s)** nếu hoán đổi file YAML nguyên tử | Tốt nếu Traefik có active healthcheck + `interval` ngắn | Triệt để |
| Rollback nóng | **< 5 giây** (trỏ lại slot cũ còn sống) | Chậm hơn (phải rollout lại tag cũ) | Nhanh nhưng cồng kềnh |
| Kiểm soát smoke trước khi nhận khách | **Kiểm thẳng trên slot mới trước khi mở router** | Không (nhận tải ngay khi `healthy`) | Có (`readinessProbe`) |
| Seed `embedded_data` an toàn | Chạy container tạm `--rm` trước khi đổi router | Chạy container tạm `--rm` trước khi rollout | InitContainer |

### Đề xuất lộ trình 2 nấc (ít rủi ro nhất)
1. **Nấc 1 (nhanh, ít sửa — 1 PR riêng):** Bỏ `container_name: yi-chronos`, pin tag `sha-<short>` thay cho `:latest` khi deploy, thêm Traefik active healthcheck + `stop_grace_period: 35s`, đưa bước seed `embedded_data` lên chạy bằng container tạm trước khi chuyển đổi, dùng `docker-rollout` với `interval: 5s` cho `HEALTHCHECK`.
2. **Nấc 2 (chuẩn đích — Blue/Green nhẹ với Traefik):** Chạy 2 slot `yi-chronos-blue` / `yi-chronos-green` đứng sau 1 file cấu hình động Traefik (`/etc/traefik/dynamic/yi-chronos.yml` hoặc cấu hình tương đương), giữ slot cũ nóng 10 phút sau mỗi lượt lên bản mới.

---

## 3. Quy trình chuẩn PA1 (Blue/Green Traefik, tag bất biến `sha-<short>`)

1. **Chuẩn bị & chốt phiên bản bất biến**
   - Lấy tag cụ thể `ghcr.io/ozvietnam/yi-chronos:sha-<short>` (đồng nhất image build trên GHCR, không kéo `:latest` mù).
   - Kiểm dung lượng RAM trống trên host (`free -h`) trước khi dựng slot thứ hai (xem cảnh báo RAM ở mục 5).
   - Sao lưu nóng các tệp SQLite quan trọng (`yi_chronos.sqlite3`, dữ liệu người dùng) bằng cơ chế backup an toàn WAL trước khi thay đổi.
2. **Seed dữ liệu tĩnh TRƯỚC khi chuyển tải (chống race volume shadow)**
   - Chạy một container tạm `docker run --rm -v <DATA_DIR>:<APP_DATA_DIR> <IMAGE_SHA> sh -c ...` chỉ chép các thư mục tĩnh từ `embedded_data/` sang thư mục tạm cùng filesystem rồi `mv` nguyên tử (tuyệt đối không đụng `*.sqlite3`, `ai_keys.json` hay dữ liệu người dùng).
   - Nhờ đó khi slot mới (và slot cũ còn đang drain) đọc JSON/sách phục dựng sẽ không bao giờ gặp tệp đang ghi dở.
3. **Bật slot chờ (`green` khi `blue` đang live)**
   - Khởi động `yi-chronos-green` với cùng `env_file`, `redis`, `tei`, volume `<DATA_DIR>`, và cổng loopback nội bộ (hoặc mạng bridge riêng) — **chưa** gắn vào router chính `kinhdich.online`.
   - Lưu ý: giữ riêng route `/api/ai/` (`yi-settings-auth`, `priority: 100`) trỏ cùng service active để không hở bảo mật trong lúc đổi.
4. **Kiểm sức khỏe & smoke trực tiếp trên slot mới (bỏ qua Traefik)**
   - Chờ `docker inspect` báo `State.Health.Status == healthy`.
   - Gọi trực tiếp loopback vào slot `green`:
     - `GET /api/health` → `HTTP 200`
     - `POST /api/than-so/cast` → `HTTP 200` và có đủ khóa `core`, `balliett`
     - `POST /api/cross-paradigm/tong-van-2027` (payload chuẩn không PII) → `HTTP 200`, độ trễ hợp lệ
     - `GET /api/library/restored-books/list` và `GET /api/wiki-12-tang/overview` → `HTTP 200`
   - Nếu **bất kỳ** phép thử nào fail → dừng ngay, gỡ slot `green`, **lưu lượng khách ở `blue` không bị ảnh hưởng 1 ms nào**.
5. **Chuyển router nguyên tử & Drain an toàn**
   - Ghi tệp tạm `/etc/traefik/dynamic/yi-chronos.yml.tmp` trỏ `loadbalancer.servers` sang slot `green` (giữ `healthCheck: path=/api/health, interval=5s, timeout=3s`, `passHostHeader: true`), kiểm cú pháp YAML rồi `mv` nguyên tử đè lên `/etc/traefik/dynamic/yi-chronos.yml`.
   - Giữ slot `blue` sống tối thiểu **`35s` drain** (> `graceful_timeout = 30s` trong `gunicorn.conf.py`) để hoàn tất mọi kết nối keep-alive và request đang xử lý dở.
   - Chạy `deploy/verify_health.sh` qua loopback SNI `kinhdich.online:443:127.0.0.1` xác nhận Traefik → TLS → slot mới đều `200`.
6. **Cập nhật `worker`/`beat` sau web**
   - `worker` đã có `stop_grace_period: 5m` trong `docker-compose.prod.yml` để hoàn tất job Celery đang chạy trước khi tắt. Không restart đồng thời `redis` hay `tei` trong lượt release app thông thường.
   - Sau 10 phút theo dõi ổn định mới dừng slot `blue` (giữ image tag cũ để rollback nhanh).

---

## 4. Tiêu chí & thao tác Rollback (< 5 giây)

Kích hoạt rollback **ngay lập tức** nếu trong 5–10 phút đầu sau switch xuất hiện một trong các dấu hiệu:
- `GET /api/health` hoặc `POST /api/than-so/cast` trả khác `200` ở ≥ 2 lần probe liên tiếp.
- Tỷ lệ `HTTP 5xx > 1%` hoặc log container xuất hiện `Traceback` / `Worker failed to boot` lặp lại.
- Độ trễ `p95` trên tuyến lõi (so sánh bằng `scripts/bench_load_20x_2027.py --only ...` ở chế độ tải nhẹ nội bộ hoặc log Traefik) vượt `800 ms` kéo dài.

Thao tác rollback:
- **Với PA1 (Blue/Green):** Ghi lại `yi-chronos.yml.tmp` trỏ về slot cũ `blue` (còn ấm) → `mv` nguyên tử. Toàn bộ chuyển ngược hoàn tất `< 5s`.
- **Nếu slot cũ đã dừng:** Khởi động lại container từ `sha-<prev>` đã ghim cục bộ, kiểm `/api/health == 200` rồi mới chuyển `mv`.
- **Với `worker`/`beat`:** Chỉ rollback kèm khi chữ ký task Celery có thay đổi phá tương thích.

---

## 5. Cảnh báo an toàn bắt buộc trước khi áp dụng thật

1. **Giới hạn RAM máy chủ (cạnh `yi-tei` 5 GB):** `docker-compose.prod.yml` đang đặt `mem_limit: 5g` cho `yi-tei`, `1g` cho `yi-worker`, `512m` cho `yi-beat`, `256m` cho `yi-redis`. Khi bật đồng thời 2 slot `yi-chronos`, **bắt buộc** kiểm `free -h` và `docker stats` trước (bảo đảm dư tối thiểu ~1.5 GB RAM khả dụng, tránh đẩy host vào swap). Nếu thiếu RAM, giới hạn `WEB_CONCURRENCY` hợp lý cho mỗi slot thay vì tắt `yi-tei`.
2. **SQLite WAL khi 2 container cùng gắn bind-mount:** Chỉ an toàn khi volume nằm trên filesystem cục bộ của cùng 1 host (không NFS). Mọi thay đổi schema phải tuân thủ **expand → migrate → contract** (chỉ thêm cột nullable ở bản chuyển tiếp; **tuyệt đối cấm** `DROP`/`ALTER` phá tương thích ngược khi slot cũ còn phục vụ).
3. **Bí mật & route quản trị `/api/ai/`:** Route `yi-chronos-settings` (`PathPrefix('/api/ai/')`, `priority=100`, `basicauth`) phải đi kèm chính xác khi chuyển sang Traefik file provider để không bao giờ để hở khóa API quản trị.
4. **Không ghi đè `yi-chronos` trong giờ có lượt deploy chồng:** Tiếp tục giữ khóa tuần tự ở workflow/runbook (1 lượt deploy tại 1 thời điểm — ADR-0026).
5. **Tệp dữ liệu runtime (`data/ephemeris`, `data/yi_wiki`):** Không bao giờ đưa dữ liệu cá nhân thật, khóa bí mật hay tệp SQLite người dùng vào Git hay image `embedded_data/`.

# API Contract — Tích hợp "Tử Vi" cho App Chat

> **Đối tượng đọc:** đội phát triển app chat (client + backend của app chat).
> **Backend cung cấp:** YI-Chronos (FastAPI, `api/main.py`).
> **Cập nhật:** 2026-06-13. Mọi schema dưới đây **introspect trực tiếp từ Pydantic model thật** + smoke test live (`TestClient`), không phải tài liệu giả định.

"Tử Vi" là **tên gọi chung** user nhìn thấy. Thực tế backend phục vụ nhiều môn: **Tử Vi Đẩu Số, Tứ Trụ (Bát Tự), Kinh Dịch (Lục Hào / Hà Lạc), So khớp tình duyên, và module Tìm lại giờ sinh**. App chat có thể bắt đầu với một mặt và mở dần.

---

## 0. Trạng thái sẵn sàng (đọc trước)

| Khối | Trạng thái | Ghi chú |
|---|---|---|
| Lập lá số: Tử Vi / Bát Tự / Hà Lạc | ✅ **LIVE** | Không cần LLM, không cần DB. 200 OK đã verify. |
| Lập quẻ: Lục Hào | ✅ **LIVE** | Cần `interaction_signal` (entropy động tác). |
| So khớp tình duyên (Bát Tự + Hôn nhân nạp âm) | ✅ **LIVE** | Offline, không cần LLM/DB. |
| **Tìm lại giờ sinh** | ✅ **ĐỔI 2026-12-23** (ADR-0033) | Không cần LLM, không cần DB, mở cho khách. Bốn cổng `birth-hour-quiz-v2` đã gỡ, xem §4. |
| Hiệu chỉnh giờ theo **khu vực sinh** (true-solar-time) | ✅ **LIVE 2026-06-18** | `birth_province`/`birth_longitude` optional trên `tu-vi/cast` + `bat-tu/cast`. Xem §6. |
| Auth / rate-limit | 🟡 **ĐỀ XUẤT** | Xem §1. Hiện endpoint public. |

---

## 1. Auth — đề xuất (chưa implement)

App chat đã xác thực user bằng **SĐT + email**. Không nên dựng lại auth ở YI-Chronos. Đề xuất mô hình **server-to-server tin cậy**:

- App chat gọi YI-Chronos **từ backend của app chat** (không gọi trực tiếp từ mobile client).
- Mỗi request kèm header:
  - `X-API-Key: <khóa dịch vụ dùng chung>` — xác thực rằng caller là app chat.
  - `X-User-Id: <id user đã đăng nhập bên app chat>` — để rate-limit theo user + gắn hồ sơ person.
- YI-Chronos **tin** `X-User-Id` (đã được app chat xác thực), không tự verify SĐT/email.
- Rate-limit: theo `X-User-Id` (vd quiz giờ sinh tốn LLM → giới hạn N session/ngày/user).

> Em (YI-Chronos) implement lớp này khi anh duyệt. Trước khi có, endpoint đang public — app chat **phải** gate ở tầng của mình.

**Base URL (prod):** `https://<yi-chronos-host>` · **Content-Type:** `application/json`.

---

## 2. Quy ước chung

| Mục | Quy ước |
|---|---|
| **Định dạng giờ** | `birth_datetime_local` / `datetime_local` = ISO local, vd `"1990-08-20T09:30:00"`. **Không** kèm offset — timezone tách riêng. |
| **Timezone** | mặc định `"Asia/Ho_Chi_Minh"`. |
| **Giới tính** | **BẮT BUỘC đúng chuỗi `"nam"` hoặc `"nữ"` (có dấu).** Gửi `"nu"`, `"female"`… → engine raise lỗi. |
| **Ngày âm/dương** | Tử Vi nhận **cả 2 mode** (xem §3.1). Bát Tự/Hà Lạc nhận **dương lịch**, tự convert nội bộ. |
| **Paradigm guardrail** | Output là **"đọc đồng dạng"**, KHÔNG phải tiên tri cát/hung. UI/copy app chat **không** được khung kiểu bói tương lai (xem field `paradigm_guard` trong response). |

---

## 3. BÀI TOÁN A — Lập lá số / quẻ

### 3.1 Tử Vi Đẩu Số — `POST /api/tu-vi/cast`

**Request** (2 mode, chọn 1):

```jsonc
// Mode tiện lợi (khuyến nghị cho app chat): dương lịch
{ "birth_datetime_local": "1990-08-20T09:30:00", "timezone": "Asia/Ho_Chi_Minh",
  "gender": "nữ", "include_interpretation": true }

// Mode trực tiếp: nhập thẳng can/chi âm lịch (khi đã biết)
{ "lunar_month": 7, "lunar_day": 1, "hour_branch": "Tỵ",
  "year_stem": "Canh", "year_branch": "Ngọ", "gender": "nữ" }
```

| Field | Kiểu | Bắt buộc | Mặc định |
|---|---|---|---|
| `birth_datetime_local` | string ISO | mode tiện lợi | `null` |
| `lunar_month`,`lunar_day` | int | mode trực tiếp | `null` |
| `hour_branch`,`year_stem`,`year_branch` | string | mode trực tiếp | `null` |
| `gender` | `"nam"\|"nữ"` | — | `"nam"` |
| `timezone` | string | — | `Asia/Ho_Chi_Minh` |
| `target_year` | int | — | `null` (lưu niên) |
| `include_interpretation` | bool | — | `true` |

**Response 200:** `{ algorithm_version, input_resolved, la_so{ menh_index, menh_branch, than_index, 12 cung + sao… }, interpretation }`.

### 3.2 Tứ Trụ / Bát Tự — `POST /api/bat-tu/cast`

```json
{ "birth_datetime_local": "1990-08-20T09:30:00", "timezone": "Asia/Ho_Chi_Minh", "gender": "nữ" }
```
**Response 200:** `{ algorithm_version, bat_tu_state{ tu_tru, thap_than_meanings, thap_than_distribution, ngu_hanh, truong_sinh, than_sat, … } }`.

**Luận giải sâu (cùng request shape, thêm `current_age?`):**
`/api/bat-tu/luan-giai` · `/luu-nien` · `/hon-nhan` · `/su-nghiep` · `/tai-van` · `/suc-khoe` · `/luc-than` · `/bao-menh-pdf` (trả PDF).

### 3.3 Kinh Dịch — Hà Lạc — `POST /api/ha-lac/cast`

```json
{ "birth_datetime_local": "1990-08-20T09:30:00", "timezone": "Asia/Ho_Chi_Minh", "gender": "nữ" }
```
**Response 200:** `{ algorithm_version, ha_lac_state{ 2 quẻ Tiên/Hậu thiên + decade trajectory } }`.

### 3.4 Kinh Dịch — Lục Hào — `POST /api/luc-hao/cast`

Quẻ sinh từ **entropy động tác** của user (giữ + di chuyển ngón tay trên màn hình). App chat **bắt cử chỉ** rồi gửi 4 chỉ số:

```json
{ "datetime_local": "2026-06-13T11:40:00", "timezone": "Asia/Ho_Chi_Minh",
  "question_text": "Câu hỏi của user",
  "interaction_signal": { "hold_duration_ms": 1200, "move_event_count": 3,
                          "path_length_px": 42.5, "release_timestamp_ms": 1718276400000 } }
```
**Tất cả 4 field `interaction_signal` đều bắt buộc.** **Response 200:** `{ luc_hao_state{ primary_hexagram, transformed_hexagram, moving_lines, the_line, ung_line, dung_than, timing_prediction, … } }`.

> Nếu app chat chỉ có text-box (không bắt được cử chỉ): báo em thêm **mode gieo thủ công** (6 hào / 3 đồng xu). Chưa có sẵn.

---

## 4. BÀI TOÁN B — Tìm lại giờ sinh (user không chắc giờ)

> **Đổi ngày 2026-12-23 (ADR-0033).** Bản `birth-hour-quiz-v2` đã gỡ: các bảng của nó không có nguồn sách, phải có LLM mới chạy,
> và cổng `save-result` ghi vào hồ sơ theo mã do bên gọi tự gửi. Bản mới lập lá số Tử Vi cho từng giờ còn ngờ rồi hỏi mấy câu mà sách
> dùng để phân biệt các lá ấy. Không LLM, không DB, không session, không lưu gì.

| Cổng cũ (đã gỡ, trả 404) | Thay bằng |
|---|---|
| `POST /api/yi-wiki/birth-hour-quiz-v2/start` | `POST /api/gio-sinh/tim` không kèm `tra_loi` |
| `POST /api/yi-wiki/birth-hour-quiz-v2/submit-round` | `POST /api/gio-sinh/tim` kèm `tra_loi` (một lượt, không chia vòng) |
| `GET /api/yi-wiki/birth-hour-quiz-v2/session/{id}` | không còn: bên gọi tự giữ đầu vào và câu trả lời |
| `POST /api/yi-wiki/birth-hour-quiz-v2/save-result` | không còn: lấy `ung_vien[].giay` + `ung_vien[].timezone` rồi tự cập nhật hồ sơ qua `/api/sync/persons` |
| `GET/POST /api/yi-wiki/birth-hour-quiz/*` (bản 1) | không còn |

### 4.1 Hỏi — `POST /api/gio-sinh/tim`

Không cần đăng nhập. Giới hạn 120 lượt mỗi giờ cho mỗi người gọi (theo `X-User-Id` nếu có khoá dịch vụ, không thì theo IP).

```jsonc
{ "ngay": "1970-06-15",          // dương lịch, ngày ghi trên giấy tờ
  "gioi": "nam",                 // "nam" | "nữ"
  "mien": "nam",                 // "bac" | "nam" | null. Chỉ cần khi sinh 1943–1975 (ranh là vĩ tuyến 17)
  "biet": { "kieu": "gan", "gio": "07:30" } }
```
`biet` có bốn kiểu:

| `kieu` | Thêm | Nghĩa |
|---|---|---|
| `gan` | `gio: "HH:MM"` | có một giờ trên giấy hay nghe nói, nhưng còn ngờ → so với giờ kề gần nhất |
| `khoang` | `tu`, `den: "HH:MM"` | chỉ nhớ một khoảng giờ đồng hồ |
| `luc` | `luc: "<mã>"` | chỉ nghe kể "lúc gà gáy"… Mã lấy từ `GET /api/gio-sinh/luc` |
| `khong` | | không biết gì → xét cả mười hai giờ (mười ba lá: giờ Tý đầu ngày và cuối ngày là hai lá) |

**Response 200:**
```jsonc
{ "doi_gio": null,               // hoặc { tru, khac, dong_ho, gio_lap_la, lui_ngay, ly_do, nguon[] } khi đồng hồ năm ấy chạy sớm
  "nam_co_doi_gio": false,
  "ung_vien": [ { "ma": "1970-06-15T06:00",   // giờ đại diện, ĐÃ lùi đồng hồ. KHÔNG lưu làm giờ sinh
                  "giay": "1970-06-15T07:00", "timezone": "Etc/GMT-8",   // lưu hai ô này vào hồ sơ và gửi khi lập lá
                  "gio": "Mão", "ten": "Mão", "khoang": "5 đến 7 giờ",
                  "menh": "Sửu", "chinh_tinh": ["Thiên Lương"], "than_cu": "Thiên Di", … } ],
  "cau_hoi": [ { "ma": "tinh_net", "cau": "…", "vi_sao": "…", "tuy_chon": false,
                 "lua_chon": [ { "gia_tri": "can_than", "nhan": "…" }, …, { "gia_tri": "khong_ro", "nhan": "Khó nói…" } ],
                 "nguon": [ { "sach": "…", "tac_gia": "…", "trang": "…", "cau": "…" } ] } ],
  "ket_qua": null,               // có ngay khi chỉ còn một giờ ứng viên
  "sach_con_ghi": [ … ],         // điều sách có ghi mà máy chưa chấm, kèm lý do
  "luu_y": "Đây là phép phối kiểm… không phải phép đo giờ." }
```
`cau_hoi` chỉ gồm câu mà các giờ ứng viên trả lời khác nhau, nên số câu đổi theo từng ngày sinh. Hãy hiện `nguon` và `luu_y` cho người dùng.

### 4.2 Chấm — cùng cổng, gửi lại đầu vào kèm `tra_loi`

```jsonc
{ "ngay": "…", "gioi": "…", "mien": …, "biet": { … },
  "tra_loi": { "tinh_net": "can_than", "suc_voc": "chinh" } }     // map cau_hoi[].ma → lua_chon[].gia_tri
```
`ket_qua`:
```jsonc
{ "muc": "nghieng",              // mot_gio | nghieng_ro | nghieng | chua_tach | chua_tra_loi
  "dau": "1970-06-15T08:00",     // giờ đứng đầu
  "con_lai": ["1970-06-15T08:00", "1970-06-15T06:00"],   // các giờ nên đưa cho người dùng tự so
  "xep_hang": [ { "ma": "…", "phan": 0.7, "ly_do": [ { "ma": "tinh_net", "hop": true, "tra_loi": "…" } ] } ],
  "so_cau_co_tin": 1 }
```
- Không có mức "chắc chắn". Đừng hiện `phan` như xác suất; web hiện "hợp mấy trên mấy câu".
- `chua_tach`: phép của sách chỉ đủ sức tách hai giờ liền nhau. Người chọn `khong` thường còn hai giờ cách nhau sáu tiếng.
- Lỗi đầu vào → `422` với `detail` là chuỗi.

> **Luồng app chat đề nghị:** user không chắc giờ → `tim` (hỏi) → hiện `doi_gio` nếu có → user trả lời → `tim` (chấm) → cho user mở lá số
> của từng giờ trong `con_lai` bằng `ung_vien[].ma` qua `/api/tu-vi/cast` → user tự chọn → app cập nhật hồ sơ.

---

## 5. BÀI TOÁN C — So khớp tình duyên

App chat cần **ghi nhận đường tình duyên** của user và **so khớp khi user yêu cầu**.

### 5.1 Đọc tình duyên từ chính lá số user

- `POST /api/bat-tu/hon-nhan` — luận hôn nhân (request = `{birth_datetime_local, timezone, gender}`).
- `POST /api/tu-vi/cung-phu-the/bac-phai` — cung Phu Thê + **đặc điểm bạn đời dự kiến**.
- Trait `marriage_timing_rough` (thời điểm kết hôn ước lệ) cũng có trong quiz §4.

### 5.2 So khớp 2 người — `POST /api/bat-tu/compatibility` ✅ (offline)

```json
{ "person_a_birth": "1990-08-20T09:30:00", "person_a_gender": "nữ",
  "person_b_birth": "1988-03-15T07:30:00", "person_b_gender": "nam",
  "timezone": "Asia/Ho_Chi_Minh", "relationship_type": "spouse" }
```
`relationship_type` ∈ `"spouse"` · `"partner"` · `"parent_child"` · `"sibling"` (mặc định `"spouse"`).

**Response 200:** `{ chart_a, chart_b, compatibility{ paradigm_guard, nap_am, day_master_compat, cung_phoi, ngu_hanh_dynamics, spouse_check, overall, closing } }`.

### 5.3 So khớp hôn nhân nhanh (nạp âm) — `POST /api/yi-wiki/marriage-compat` ✅

```json
{ "birth_a_iso": "1990-08-20T09:30:00", "birth_b_iso": "1988-03-15T07:30:00",
  "name_a": "An", "name_b": "Bình" }
```
**Response 200:** `{ status, person_a, person_b, nap_am_relation, chi_relation, nhat_chu_relation, total_score, grade, summary, blessings, warnings }`. Nhẹ, hợp cho preview/kết quả nhanh.

### 5.4 Lưu hồ sơ "đối tượng so khớp" — person store qua `/api/sync/persons` ✅ (#36, Y5)

**Chốt (§7 item 4):** YI là sổ cái. Compatibility (§5.2/§5.3) **stateless** (nhận birth inline) — nhưng để **so khớp lại nhiều lần** không phải nhập lại, AppChat lưu đối tượng vào YI per `firebase_uid`. (`/api/yi-hermes/persons` là **owner-only** — KHÔNG dùng cho user app.)

Tất cả service-keyed (`X-API-Key`). `'self'` set qua `/api/sync/upsert-from-firebase`; đối tượng so khớp set qua đây.

### § Tình duyên — schema `sections` (trình bày dùng chung web + AppChat)

`POST /api/sync/tinh-duyen` (AppChat) và `POST /api/cross-paradigm/tinh-duyen` (web) **đều trả thêm key `display`** (additive — mọi key engine cũ giữ nguyên). `display` là lớp **trình bày dùng chung**: SẠCH, CÓ THỨ TỰ, đã ẨN internal (`base_12_khia_canh`, `scrub_caution_count`, các `_nguon` rải rác đã GOM vào section `nguon`). **prvchat render theo `kind`** — `sections` là **JSON thuần, KHÔNG HTML**.

```json
{
  "display": {
    "meta": {
      "title": "Tình duyên — người chồng",
      "gender": "nữ", "phoi_ngau": "chồng",  // gender-aware: nữ→chồng, nam→vợ
      "tuoi": 35, "stage_id": "lam-lai-tai-hop", "moi_truong": "...",
      "disclaimer": "đọc đồng dạng — KHÔNG bói...",  // paradigm Iron #4/#6/#8
      "method_id": "tinh_duyen_nu_menh_v1", "paradigm_ok": true
    },
    "sections": [ /* THỨ TỰ ưu tiên, section RỖNG đã bị bỏ */ ]
  }
}
```

**`kind` → widget prvchat render** (mỗi section có `id` + `icon` + `title` + `kind`):

| `kind` | Widget gợi ý | Trường dữ liệu |
|---|---|---|
| `cap_do` | **Gauge 1-5 (KILLER, luôn lên đầu)** | `data{cap_do,max:5,ten_cap,do_thay_doi_duoc,phan_loai,muc_do_thu_thach,tin_hieu[],lo_trinh[],nguyen_tac}` + `refs[]` |
| `qa` | Accordion câu hỏi-đáp | `items[]{hoi,dap,he('tu_vi'|'bat_tu'|'mai_hoa'),cta_gieo_que:bool}` — `cta_gieo_que=true` → nút gieo quẻ Mai Hoa |
| `prose_list` | Danh sách tiêu đề + đoạn văn | `items[]{ten,noi_dung}` + `refs[]` |
| `pairs` | 2 cột so sánh + nhãn trạng thái | `items[]{chu_de,tu_vi,bat_tu,trang_thai('hội tụ'|'dị biệt')}` |
| `timeline` | Dòng thời gian + chip loại | `items[]{loai('kích hoạt'|'giữ gìn'),mo_ta,start_age,end_age,branch}` |
| `list` | Danh sách + tone | `items[]{ten,noi_dung,tone('the_manh'|'can_chu_y'|'trung_tinh')}` |
| `collapsible` | Khối thu gọn "Luận chi tiết" | `data{kim_tu_thap,xep_hang{truc_tiep,gian_tiep,tiem_an},buoc_tu_vi[]{ten_buoc,luan},buoc_bat_tu[]}` |
| `narration` | Khối "Lời thầy" (fetch sau) | `content:null` + `fetch_action:'/api/cross-paradigm/tinh-duyen/narrate'` |
| `cta` | Nút hành động (phác họa) | `action`, `note` (disclaimer biểu tượng) |
| `cta_gieo_que` | Nút gieo quẻ quyết định | `action:'/api/cross-paradigm/tinh-duyen/gieo-que'` |
| `refs` | Danh sách nguồn cuối trang | `items[]` (string) |

Section `id` cố định theo thứ tự: `cap_do · hoi_dap · cung_phu_the · song_phai · dinh_thoi · cach_cuc · luan_chi_tiet · loi_thay · phac_hoa · gieo_que · nguon`. **Section thiếu data → KHÔNG xuất hiện** (prvchat không cần xử lý rỗng). Web dùng `--read-*` tokens (dark-mode safe); AppChat render JSON thuần. Đây là PRESENTATION — KHÔNG đổi mệnh-lý.

- **`POST /api/sync/persons`** — upsert (idempotent theo `person_key`):
  ```json
  { "firebase_uid":"abc", "person_key":"partner", "name":"Người thương",
    "gender":"nam", "birth_datetime_local":"1988-03-15T07:30:00",
    "timezone":"Asia/Ho_Chi_Minh", "relationship":"crush" }
  ```
  → `{ yi_user_id, person_key, created }`. `404` nếu user chưa sync (gọi `/upsert-from-firebase` trước).
- **`GET /api/sync/persons/{firebase_uid}`** → `{ found, yi_user_id, persons:[{person_key,name,relationship,gender,birth_datetime_local,timezone,birth_place}] }` (gồm cả `self`).
- **`DELETE /api/sync/persons/{firebase_uid}/{person_key}`** → `{ deleted, person_key }`. Cấm xóa `'self'` (→ `400`).

**Luồng Track E (#28) — so khớp với person đã lưu:** (1) `POST /persons` lưu đối tượng → (2) `GET /persons/{uid}` đọc birth của `self` + đối tượng → (3) gọi `POST /api/bat-tu/compatibility` (hoặc `/marriage-compat`) **stateless** với 2 birth đó. Không cần endpoint compatibility-by-id riêng.

---

## 6. Khu vực sinh → hiệu chỉnh giờ mặt trời thật (✅ LIVE 2026-06-18)

Backend hiệu chỉnh **true-solar-time** theo kinh độ nơi sinh (lệch giữa giờ đồng hồ và giờ mặt trời thật) — quan trọng vì **giờ là biến bất định nhất**, ảnh hưởng trụ Giờ ở ranh giới canh.

`POST /api/tu-vi/cast` và `POST /api/bat-tu/cast` nhận thêm 2 field **optional** (backward-compatible — thiếu cả 2 → giữ nguyên hành vi timezone cũ):
```jsonc
{ "birth_province": "Lạng Sơn" }      // tên tỉnh/thành VN (không phân biệt dấu), hoặc:
{ "birth_longitude": 106.76 }          // độ kinh Đông (CHÍNH XÁC — ưu tiên hơn province)
```
- Công thức: `Δphút = (kinh_độ − 105.0) × 4 + equation_of_time(ngày)`; dịch giờ sinh civil → giờ mặt trời thật TRƯỚC khi lập trụ Giờ (và xét 早子時 đổi ngày nếu vượt 23h).
- `birth_longitude` chính xác > `birth_province`. Tỉnh không có trong map → bỏ qua (giữ civil time). App chat nên thu **khu vực sinh** từ form; gửi `birth_longitude` nếu có toạ độ chính xác.
- Engine: `core/true_solar_time.py` (map tỉnh + EoT). Có thể mở rộng map tỉnh khi cần.
- **Sinh 1943–1975 (ADR-0040, 2026-12-24): mọi cổng nhận ngày sinh tự lùi giờ đồng hồ.** Gửi giờ ĐÚNG NHƯ TRÊN GIẤY, đừng tự trừ. Có quãng hai
  nơi trong nước để đồng hồ khác nhau, khi ấy phải hỏi khách rồi gửi nơi sinh bằng `timezone`: `Etc/GMT-8` (đồng hồ sớm một giờ, như miền Nam
  1960–1975) hay `Etc/GMT-7` (miền Bắc). Gửi `Asia/Ho_Chi_Minh` trong quãng ấy thì backend không lùi. Muốn biết có phải hỏi không:
  `GET /api/gio-sinh/doi-gio?luc=1970-06-15T07:30&timezone=Asia/Ho_Chi_Minh` → `can_hoi`, `lua_chon: [{nhan, timezone}]`, `lap_la`, `ly_do`.
- **Khi có `birth_province` (2026-12-23, ADR-0033):** những năm ấy đồng hồ Việt Nam có lúc chạy sớm một, hai giờ. Trước đây phép chỉnh coi đồng hồ
  luôn ở múi giờ thứ 7 nên lệch đúng một, hai tiếng. Nay khi gửi `birth_province` backend lùi đúng theo miền (Sài Gòn 1970: 7:30 → khoảng 6:37,
  giờ Mão). Chỉ gửi `birth_longitude` thì backend không biết miền: quãng nào hai miền khác nhau thì giữ như cũ. Bảng mốc: `core/doi_gio.py`.

---

## 6b. Lịch sử & version (✅ LIVE 2026-06-17) — H1/H2/H3

Hợp đồng để **mọi lần hỏi / lá số / so khớp đều được lưu thành lịch sử**, và để cache
diễn giải bên app chat **tự làm tươi** khi YI nâng cấp engine ("mỗi tuần một khám phá").
Tất cả dùng auth **service-to-service** giống §1 (`X-API-Key` + `firebase_uid` trong body/path).
Điều kiện: user đã được sync trước qua `POST /api/sync/upsert-from-firebase` (nếu chưa → `404`).

### H3 — Version contract

`GET /api/version` (nhẹ, không auth — chỉ là số version):
```json
{ "algo_version": "mvp-0.1.0",
  "ziwei_ruleset": "bac_phai_v1",
  "methods": { "tu_vi": "tu_vi-1", "bat_tu": "bat_tu-1", "couple_match": "couple_match-1", "...": "..." },
  "server_time": 1750000000 }
```
App chat lưu `algo_version` (toàn cục) **và** `methods[<method>]` kèm mỗi reading đã cache.
Khi gọi lại: **khác version → refetch** (ghi đè cache); **trùng version nhưng quá TTL 24h → refetch**;
**trùng + trong TTL → dùng cache**. (Chi tiết §5bis spec gieo duyên.)

### H1 — Lưu lịch sử (app chat đẩy sang sau khi cast/so khớp)

`POST /api/sync/castings` — một lần cast/luận:
```json
{ "firebase_uid": "abc", "method": "tu_vi",
  "subject_person_key": "self", "question": "Lá số của tôi?",
  "input_json": { "...": "đầu vào" }, "result_json": { "...": "kết quả engine" },
  "verdict": null, "tags": null, "note": null }
```
→ `200 { "status":"ok", "id": 12, "algo_version": "mvp-0.1.0+tu_vi-1" }`
(YI tự đóng dấu `algo_version` theo `method` — app chat không cần gửi.)

`POST /api/sync/favorites` — một mục đã lưu (vd gieo duyên):
```json
{ "firebase_uid": "abc", "kind": "couple_match",
  "label": "Tôi × Lan Anh", "payload_json": { "score": 82 } }
```
→ `200 { "status":"ok", "id": 5 }`

### H2 — Đọc lịch sử hợp nhất (dựng tab "Lịch sử")

`GET /api/sync/history/{firebase_uid}?type=&method=&kind=&limit=50&offset=0`
- `type`: `casting` | `favorite` | bỏ trống (cả hai)
- `method`: lọc trong castings · `kind`: lọc trong favorites
```json
{ "found": true, "yi_user_id": 3, "total": 12, "count": 2,
  "items": [
    { "type":"casting", "id":12, "method":"tu_vi", "question":"…",
      "result":{…}, "verdict":null, "algo_version":"mvp-0.1.0+tu_vi-1", "created_at":1750000000 },
    { "type":"favorite", "id":5, "kind":"couple_match", "label":"Tôi × Lan Anh",
      "payload":{"score":82}, "created_at":1749990000 }
  ] }
```
Mới nhất trước. `found:false` nếu uid chưa sync. Test: `tests/test_sync_history.py`, `tests/test_version_contract.py`.

---

## 6c. Gieo Duyên — Tử Vi & Gợi ý bạn đời (✅ LIVE 2026-06-17) — G1/G2/G3/G4

Hàm thuần xác định (KHÔNG cần LLM/DB), mỗi response mang `algo_version` (freshness §5bis).
Paradigm guard "đọc đồng dạng, không tiên tri" có trong mọi response (mặt tiền diễn đạt lại — Q1).

### G1 — Hồ sơ suy diễn (cụm A): nạp âm + cung mệnh Bát Trạch
`POST /api/bat-tu/profile-derived` → `{ "birth_year": 1986, "gender": "nam" }`
```json
{ "algo_version": "mvp-0.1.0+profile_derived-1",
  "profile_derived": {
    "nap_am": { "element":"hỏa", "name":"Lư Trung Hỏa", "can_chi":"Bính Dần" },
    "cung_menh": { "quai":"...", "element":"...", "menh_group":"dong|tay",
                   "menh_group_label":"Đông/Tây Tứ Mệnh", "label":"..." },
    "paradigm_guard": "..." } }
```

### G2 — Tuổi hợp (cụm B)
`POST /api/bat-tu/compatible-years` → `{ "birth_year":1990, "gender":"nam", "span":10, "top":6 }`
```json
{ "algo_version":"mvp-0.1.0+compatible_years-1", "paradigm_guard":"...",
  "compatible_years":[ {"year":1991,"can_chi":"Tân Mùi","age_gap":-1,
                        "score":5,"grade":"Rất hợp","reason":"Ngọ+Mùi lục hợp; ..."} ] }
```

### G3 — Tuổi kết hôn (cụm C) — cần giờ sinh
`POST /api/bat-tu/marriage-years` → `{ "birth_datetime_local":"1990-08-20T09:30:00",
"gender":"nam", "timezone":"Asia/Ho_Chi_Minh", "from_year":2026, "count":3, "scan":6 }`
```json
{ "algo_version":"mvp-0.1.0+marriage_years-1", "paradigm_guard":"...",
  "marriage_years":[ {"year":2026,"can_chi":"Bính Ngọ","score":3,"grade":"Hợp","reason":"..."} ] }
```

### G4 — So khớp hàng loạt (cụm D): compatKey + batch
Trước hết AppChat lưu sẵn **compatKey** mỗi người (rẻ, không cần giờ sinh): can-chi năm +
nạp âm (+ nhật chủ nếu có). Hình dạng compatKey = `{year, year_can_chi, year_branch, nap_am_element, day_master?}`.
`POST /api/bat-tu/compat-batch`:
```json
{ "anchor": {"year":1990,"year_branch":"Ngọ","nap_am_element":"thổ","day_master":"Giáp"},
  "candidates": [ {"id":"u1","year":1991,"year_branch":"Mùi","nap_am_element":"thổ","day_master":"Kỷ"} ] }
```
→
```json
{ "algo_version":"mvp-0.1.0+couple_match-1", "paradigm_guard":"...", "count":1,
  "scores":[ {"id":"u1","score":8,"percent":99,"stars":5,"grade":"Rất hợp","highlight":"..."} ] }
```
1 lời gọi cho N ứng viên (giữ YI single-source, tránh O(N) request). Lưu kết quả là `couple_match` qua §6b/H1.
Test: `tests/test_gieo_duyen.py`.

---

## 7. Hạng mục cần chốt tiếp (roadmap)

| # | Hạng mục | Trạng thái |
|---|---|---|
| 1 | Wire **MiniMax** cho quiz giờ sinh + chạy E2E start→submit→save | ✅ provider đã chốt — chờ em wire |
| 2 | **True-solar-time** theo khu vực sinh (§6) | đã duyệt — chờ em làm |
| 3 | **Auth + rate-limit** (§1) | em đề xuất — chờ anh duyệt |
| 4 | Chuẩn lưu **hồ sơ tình duyên / person** (yi_hermes vs app chat tự lưu) | ✅ chốt + **IMPL (#36)**: YI là sổ cái — person qua `/api/sync/persons` (**§5.4**), lịch sử qua §6b (H1/H2) |
| 5 | **Mode gieo Lục Hào thủ công** (nếu app chat không bắt cử chỉ) | tùy nhu cầu |

---

## 8. Mã trạng thái

- `200` + body: thành công (lưu ý vài endpoint trả `{"status":"error", …}` trong body 200 — app chat phải đọc field `status`, không chỉ HTTP code).
- `422`: sai schema request (thiếu field bắt buộc, sai kiểu). Body liệt kê field lỗi.
- `500`: lỗi engine (vd thiếu provider ở endpoint cần LLM).

> Mọi schema trong doc này khớp Pydantic model tại thời điểm cập nhật. Khi engine đổi, doc cập nhật theo cùng commit.

## 6d. Luận sâu DeepSeek — H5 (✅ orchestration 2026-06-17, async, gói trả phí)

Job dài (~30–90s) → **async qua Celery `q_deepread`**. Gói trả phí (`tu_vi_phe_menh_sau`).
Bọc engine `TuViAnalyzer.phe_menh()` + gating + hard-stop ngân sách LLM + lưu lịch sử + trừ lượt.

### Tạo job
`POST /api/sync/deep-reading` (service key) → `{ "firebase_uid":"abc", "person_key":"self" }`
- Pre-check nhanh: `404` chưa sync · `422` thiếu giờ sinh · `403` không có quyền (gói).
- Hợp lệ → `200 { "status":"processing", "job_id":"<celery-id>" }`.

### Poll trạng thái
`GET /api/sync/deep-reading/{job_id}` (service key) →
`{ "job_id", "state":"PENDING|STARTED|SUCCESS|FAILURE", "result"?: {...} }`
- `state=SUCCESS` → `result = { "status":"done", "casting_id", "algo_version", "provider", "remaining_uses" }`.
- Kết quả luận sâu lưu vào `user_castings` (method `tu_vi`, tag `deep,phe_menh`) → đọc lại qua §6b history.

### An toàn
- **Hard-stop ngân sách**: nếu chi LLM ngày ≥ `LLM_DAILY_BUDGET_USD` → job trả `budget_exceeded`, KHÔNG gọi LLM.
- **Không tính phí khi lỗi**: generation lỗi → KHÔNG `consume_use`, KHÔNG `record_spend`.
- **Pseudonymize**: chỉ chart facts vào LLM (không tên/uid). Test: `tests/test_deep_reading.py`.

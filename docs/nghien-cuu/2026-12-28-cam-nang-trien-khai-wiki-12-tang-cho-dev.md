# Cẩm nang triển khai Wiki Khoa học 12 Tầng & Vòng 12 Góc cho Dev (`yi-chronos`)

> **Mục đích:** Đúc kết ngay từ **lát cắt dọc thí điểm Chặng 1–2 + Hạt giống 12/12 phái** (`ADR-0048`, `engine/yi_wiki/strata12*.py`) để mọi dev và trạm máy (`Mac`, `5060`, `gpu-nha`, frontend/backend) nhân rộng Chặng 3–6 song song **không vấp bẫy, không đụng tệp, không tụt chất lượng**.

---

## 1. Khuôn mẫu 5 bước: biến 1 chương sách cổ thành thẻ vị từ (`0` dòng Python mới cho từng sách)

Thay vì tạo thêm `sach_moi_q1.py` với hàng trăm `if/else` và `regex`, mỗi chương sách cổ đi đúng 5 bước sau:

1. **Xác minh nguồn `PUBLIC-DOMAIN` thật (`HTTP 200`):** Ghi `source_license_spdx = "PUBLIC-DOMAIN"` (hoặc mã SPDX sạch khác trong `COMMERCIAL_CLEAN_LICENSES`). Cấm đưa `CC-BY-NC`, `ZONE_B`, sách `local://` chưa rõ quyền hoặc URL Wikisource trả `404` vào tập xuất bản.
2. **Dựng 1 bản ghi `wiki_monographs`:** Khai rõ `cts_urn`, `school` (thuộc đúng 12 khóa trong `SCHOOL_PROJECTION_REGISTRY`), `rhetoric_operators` (chọn trong 7 thủ pháp nén chữ cổ văn), `source_quote_zh` nguyên văn, và `epistemic_tier` (`TIER_A..D`).
3. **Biên dịch điều kiện sang AST khai báo (`when_ast` + `unless_reversal_ast`):**
   ```python
   card = {
       "card_id": "card-bat-tu-trung-hoa-01",
       "monograph_slug": "bat-tu-trung-hoa-va-dao-chieu-80",
       "school": "bat_tu",
       "root_principle_id": "ROOT_FIVE_PHASES",
       "root_relation": "DONG_DANG",
       "khi_vector": "CHUYEN_HOA",
       "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
       "when_ast": {"op": "HAS_KEY", "field": "school_active"},
       "unless_reversal_ast": {"op": "GTE", "field": "self_party_pct", "value": 80},
       "primary_statement_vi": "Lá thường lấy cân bằng Trung Hòa quanh Nhật Chủ...",
       "reversed_statement_vi": "Phe mình >= 80%: nêu song song hai nhà, KHÔNG tự đổi dụng thần (ADR-0042).",
       "replaces_legacy_atom_ids": [1042],   # 1 vào - 1 nghỉ: tự thu hồi atom cũ
       "source_license_spdx": "PUBLIC-DOMAIN",
       "exact_span_verified": True,
       "status": "published",
   }
   ```
   Các toán tử AST được phép: `ALL`, `ANY`, `NOT`, `EQ`, `NEQ`, `IN`, `GTE`, `LTE`, `GT`, `LT`, `CONTAINS_ALL`, `CONTAINS_ANY`, `HAS_KEY` (mọi số `NaN`/`Inf`/`bool` hoặc độ sâu vượt trần đều tự fail-closed về `False`).
4. **Khai báo `replaces_legacy_atom_ids` (`1 vào - 1 nghỉ`):** Khi thẻ Bậc 1 khớp lá/quẻ, `route_progressive_reading()` tự động đưa các `atom_id` cũ vào `retired_atom_ids` để không in lặp hai lời trái nhau. Phần nào chưa xây tới tự rơi an toàn xuống Bậc 2 (`TIER_2_LEGACY_PINNED`).
5. **Chạy chốt chặn đơn điệu trước khi mở PR:**
   ```python
   from engine.yi_wiki.strata12 import verify_monotonic_ratchet
   res = verify_monotonic_ratchet(before_metrics, after_metrics)
   assert res["ok"], res["violations"]
   ```

---

## 2. Bảy bẫy xương máu trên `yi-chronos` (vừa bắt sống khi thi công)

| # | Bẫy thực tế | Dấu hiệu hỏng | Cách khóa vĩnh viễn |
|---|---|---|---|
| **1** | **Docker `data/` volume shadow & `.dockerignore` cắt `docs/`** | `corpus_waves.py` chạy xanh trên máy dev nhưng lên container sản xuất trả `0` mục mà không báo lỗi (`PR #156`). | Mở đường dẫn JSON cụ thể trong `.dockerignore`, thêm `COPY ... ./embedded_data/...` trong `Dockerfile`, thêm fallback trong mã đọc, và khóa bằng `tests/test_loi_nhac_len_may_chu.py`. |
| **2** | **Cổng `scripts/ci/gate.sh` khóa chặt số tệp & cấm `skip`** | Thêm tệp test mới quên sửa `EXPECTED_FILES` → cổng đỏ; dùng `pytest.skip` khi thiếu `wiki.sqlite3` → đỏ trên `CI=true`. | Đồng bộ `tests/gate_files.txt` (theo thứ tự chữ cái) + `EXPECTED_FILES` trong cùng commit; viết test bằng `:memory:` / `tmp_path` để đạt `0 skipped`. |
| **3** | **Bơm chữ Hán thô vào lời nhắc LLM hội đồng & rò chéo phái (`ADR-0044`)** | LLM thấy chữ Hán sẽ tự dịch lại làm sai lời kinh; hoặc câu hỏi Tử Vi lọt sang `mai_hoa`/`luc_hao`. | Đi qua `strata12_grounding._strip_cjk()` (chữ Hán chỉ giữ cho màn Wiki/UI, không đưa vào prompt hội đồng); chặn `_is_cross_school_tuvi_only()`; giữ `mai_hoa` ngoài `_STRATA12_AGENTS`. |
| **4** | **Bát Tự cực biên `>= 80%` (`ADR-0042`)** | Gặp lá phe mình `>= 80%`, AI tự ý đổi luôn `dung_than` đã tính làm sai hợp đồng máy chủ. | Dùng `unless_reversal_ast` nêu song song lẽ thuận thế của Nhậm Thiết Tiều và ghi rõ *không tự đổi dụng thần đã tính*. |
| **5** | **Kho `PUBLIC` & bẫy bản quyền / URL `404`** | Lẫn nguồn `CC-BY-NC` (`work_id=18`), `ZONE_B`, sách `local://` chưa rõ quyền, hoặc URL trần `麻衣神相` / `神相全編` (`404`). | Mọi thẻ xuất bản đi qua `is_commercial_clean_license()` fail-closed (`is_paid_reading=True` mặc định); chỉ dùng câu trích đã kiểm sống `zh.wikisource.org` hoặc gói `NGUYEN_VAN` trong `W01..W04`. |
| **6** | **Ranh giới đạo đức Phái 12 (`nhan_tuong_hoc`)** | Dùng câu phán tĩnh hoặc lưu ảnh/đặc trưng khuôn mặt người thật lên kho công khai. | Khóa thứ bậc **`Hình < Khí < Thần < Tâm`**, luôn phân biệt nguồn *Tuân Tử* (`形不勝心，心不勝術`) với *Băng Giám / Nhân Luân Đại Thống Phú*, cấm kỳ thị ngoại hình bẩm sinh và cấm lưu sinh trắc `PII`. |
| **7** | **Xung đột `worktree` & thiếu `data/ephemeris` khi chạy cổng offline** | Sửa trực tiếp trên cây làm việc chính có nhánh dev khác, hoặc cổng đỏ 4 test thiên văn do thiếu `de440s.bsp`. | Luôn tạo `git worktree add -b agy/<ten> /tmp/<ten> origin/main`, nối tạm symlink `data/ephemeris` lúc chạy `gate.sh`, rồi **tháo symlink trước khi commit** và dọn `worktree` sau khi đẩy PR. |
| **8** | **Thêm router API mới quên cập nhật `tests/test_route_inventory.py`** | Cổng `gate.sh` đỏ ở `test_every_endpoint_is_listed` và `test_the_router_list_above_matches_what_main_mounts`. | Đăng ký router vào `_ROUTERS` trong `tests/test_route_inventory.py` rồi chạy `YI_UPDATE_ROUTE_INVENTORY=1 .venv/bin/python3 -m pytest tests/test_route_inventory.py -q` và commit `tests/api_route_inventory.txt` cùng PR. |

---

## 3. Long mạch "không đụng tệp" & Phân giao 5 gói `W-STRATA-01..05`

Từ Mũi Khoan Kim Cương (`PR #162`), mọi gói chuyên khảo & thẻ vị từ đặt trong **`engine/yi_wiki/packs/*.json`** — tự động đi vào ảnh Docker qua `COPY engine/ ./engine/`, **không** bị ổ gắn ngoài `/app/data` che khuất và **không** cần sửa tệp Python dùng chung. Bám 3 gói mẫu (`diamond_t0_bat_tu.json`, `diamond_tq_mai_hoa_luc_hao.json`, `diamond_tnow_nhan_tuong_hoc.json`).

| Gói | Phạm vi & quy luật `W01..W04` chờ biên | Tệp sở hữu độc quyền (`0` đụng nhau) | Gợi ý đội nhận |
|---|---|---|---|
| **`W-STRATA-01`** | Bát Tự (`22` quy luật + kết quả `yi-bat-tu`, giữ `ADR-0042` `>= 80%`) | `engine/yi_wiki/packs/pack_bat_tu.json` | Nhánh thực chứng `yi-bat-tu` |
| **`W-STRATA-02`** | Tử Vi (`15` quy luật + kết quả `yi-tu-vi`, 144 khuôn & Tứ Hóa) | `engine/yi_wiki/packs/pack_tu_vi.json` | Nhánh thực chứng `yi-tu-vi` |
| **`W-STRATA-03`** | Chiêm sự `t_query`: Chu Dịch, Mai Hoa, Lục Hào, Kỳ Môn (`85` quy luật) | `engine/yi_wiki/packs/pack_chiem_su_tq.json` | Đội Dịch học + Đội Thợ `0-Token` |
| **`W-STRATA-04`** | Mệnh số & Chu kỳ: Hà Lạc, Hoàng Cực, Thiết Bản (`30` quy luật, không bịa số điều văn) | `engine/yi_wiki/packs/pack_menh_so_chu_ky.json` | Đội Cổ số |
| **`W-STRATA-05`** | Hiện trường `t_now`: Phong Thủy, Đông Y (`W05` *Nội Kinh*), Nhân Tướng (`15` quy luật + tướng cổ `HTTP 200`, `0` `PII`) | `engine/yi_wiki/packs/pack_hien_truong_tnow.json` | Đội Hiện trường & `W05` |

---

## 4. Lệnh kiểm chứng & giữ đích bắt buộc trước khi mở PR

```bash
# 1. Cổng giữ đích 8 cửa ải (bắt buộc EXIT=0 trước khi La Hán nghiệm thu lên DA_DO)
.venv/bin/python3 -m engine.yi_wiki.strata12_ratchet --strict

# 2. Kiểm thử mục tiêu của Tháp 12 Tầng, API, lá số thật & đóng gói Docker
.venv/bin/python3 -m pytest \
  tests/test_strata12_diamond_api.py \
  tests/test_strata12_wiki.py \
  tests/test_route_inventory.py \
  tests/test_loi_nhac_len_may_chu.py \
  tests/test_corpus_waves.py \
  tests/test_hoi_dong_ban_han.py \
  tests/test_expert_context.py \
  tests/test_la_cho_sage.py -q

# 3. Kiểm thử & build giao diện web
cd client/webapp && npx vitest run && npm run build

# 4. Chạy trọn cổng CI chính thức (231 tệp, bắt buộc xanh)
PYTHON=.venv/bin/python3 bash scripts/ci/gate.sh
```

# ADR-0048: Tháp Đồng Nguyên 12 Tầng, Vòng 12 Góc Tham Chiếu & Cấm viết tay từng cuốn sách

- **Ngày:** 2026-12-28
- **Trạng thái:** Đề xuất (mã thí điểm Chặng 1–2 + hạt giống 12/12 phái đã lên PR, chờ CEO/dev chính duyệt gộp)
- **Liên kết:** [`PR #160`](https://github.com/ozvietnam/yi-chronos/pull/160) (tài liệu kiến trúc v2.1), [Cẩm nang triển khai cho dev](../nghien-cuu/2026-12-28-cam-nang-trien-khai-wiki-12-tang-cho-dev.md)

## Bối cảnh
1. Bốn mươi bảy đến hơn một trăm đầu sách cổ hiện khó nhân rộng nếu mỗi cuốn lại viết một tệp Python riêng (`toan_thu_q1.py`, `toan_thu_q2.py`, `trung_chau_q1.py`, `mai_hoa_sach.py`).
2. Trong `engine/ai/expert_context.py`, trước bản vá này chỉ có **`4` agent** (`tu_vi`, `chieu_dom`, `hoang_cuc`, `thiet_ban`) nối kho; các môn `bat_tu`, `luc_hao`, `ky_mon`, `ha_lac`, `chu_dich`, `phong_thuy`, `dong_y_van_khi`, `nhan_tuong_hoc` chưa có đường căn cứ sách an toàn.
3. Gói dữ liệu sách cổ `W01..W04` mà `engine/yi_lexicon/corpus_waves.py` (`PR #156`) đọc nằm trong `docs/nghien-cuu/du-lieu-thi-diem/`, nhưng `.dockerignore` loại cả thư mục `docs/` và `Dockerfile` không chép sang `embedded_data/`, khiến lên máy chủ thật dữ liệu rỗng `0` mục mà không báo lỗi.

## Quyết định
1. **Dựng 6 bảng SQLite song song không chạm bảng cũ** (`engine/yi_wiki/strata12.py`): `cosmology_roots`, `wiki_monographs`, `discourse_claims`, `discourse_edges`, `image_schemas`, `compiled_rule_cards` với `PRAGMA foreign_keys = ON`.
2. **Chốt Vòng 12 Góc Tham Chiếu (`3 Trục × 4 Góc = 12 Trường Phái`)** trên gốc đồng nguyên `6` tiên đề đo/tính được (`TIER_A_DERIVABLE`) + `1` tiên đề đồng dạng chưa chứng minh (`TIER_D_AXIOM_UNPROVEN`):
   - `t_0` (Mệnh lý khởi sinh): `bat_tu`, `tu_vi`, `ha_lac`, `thiet_ban`
   - `t_query` (Chiêm sự biến dịch): `chu_dich`, `mai_hoa`, `luc_hao`, `ky_mon`
   - `t_now` (Thực tại hiện trường): `hoang_cuc`, `phong_thuy`, `dong_y_van_khi`, `nhan_tuong_hoc`
   - Riêng `nhan_tuong_hoc` khóa thứ bậc **`Hình < Khí < Thần < Tâm`**, cấm kỳ thị ngoại hình bẩm sinh, cấm phán định mệnh sang hèn từ nét mặt tĩnh, cấm lưu dữ liệu sinh trắc định danh cá nhân (`PII`) ra kho công khai.
3. **Thay mã viết tay từng cuốn bằng thẻ vị từ khai báo (`CompiledRuleCard`) + bộ giải AST fail-closed (`evaluate_rule_ast`)** và **bộ định tuyến thay lõi sống 3 bậc (`route_progressive_reading`)**:
   - Bậc 1 (`TIER_1_12STRATA`) tự thu hồi `atom_id` cũ (`1 vào - 1 nghỉ`) qua `replaces_legacy_atom_ids` và tự bẻ sang `reversed_statement_vi` khi trúng `unless_reversal_ast`.
   - Bậc 2 (`TIER_2_LEGACY_PINNED`) giữ nguyên câu sách cũ đã ghim khi chương/cung chưa xây tới.
   - Bậc 3 (`TIER_3_SILENCE`) im lặng trung thực khi thiếu nguồn sạch hoặc dính bản quyền cấm (`CC-BY-NC*`, `ZONE_B*`, `INTERNAL*`).
4. **Mở khóa căn cứ sách sạch cho `8` môn trong `expert_context.py`** (`engine/yi_wiki/strata12_grounding.py`):
   - Giữ nguyên `mai_hoa` ngoài `_STRATA12_AGENTS` (tôn trọng `ADR-0044`: hội đồng chỉ gieo & đọc Mai Hoa khi khách chọn).
   - Chặn tuyệt đối rò chéo câu Tử Vi sang môn khác.
   - Lọc bỏ chữ Hán thô trước khi bơm vào lời nhắc LLM hội đồng (`ADR-0044` mục 5).
5. **Vá bẫy đóng gói Docker cho `W01..W04`:** mở riêng `docs/nghien-cuu/du-lieu-thi-diem/*.json` trong `.dockerignore`, chép sang `./embedded_data/du-lieu-thi-diem/` trong `Dockerfile`, và thêm fallback trong `corpus_waves.py`.

## Hệ quả & Kiểm chứng
- Mọi đợt xây lại Chặng 3–6 phải đi qua chốt chặn chất lượng đơn điệu `verify_monotonic_ratchet` (`After >= Before`).
- Kiểm chứng cổng: `tests/test_strata12_wiki.py` (không skip, chạy `:memory:`) và `test_goi_du_lieu_sach_co_w01_w04_vao_duoc_may_chu` trong `tests/test_loi_nhac_len_may_chu.py`.
- Danh sách cổng `tests/gate_files.txt` tăng từ `229` lên `230` tệp (`EXPECTED_FILES=230` trong `scripts/ci/gate.sh`).
- Lưu ý: hạt giống `dong_y_van_khi` hiện tạm gắn câu gốc chu kỳ từ *Chu Dịch — quẻ Phong* (`PUBLIC-DOMAIN`); cần đợt `W05` bổ sung nguyên văn *Hoàng Đế Nội Kinh — Tố Vấn* từ URL đã kiểm `HTTP 200`. Hạt giống `thiet_ban` hiện gắn nền *Hà Lạc Tinh Uẩn* (`vị` và `số`), không bịa số điều văn Thiết Bản.

# Gói Dữ Liệu Sạch Đợt 3 (`W03` — Tứ Thư, Hoàng Cực Kinh Thế, Tam Mệnh Thông Hội)

> **Ngày cập nhật:** `2026-12-28`  
> **Nguồn kiểm chứng:** `ozvietnam/oz-deep-research#139` (`c77e97d`, `181/181` khớp từng ký tự offset trên `zh.wikisource.org`, `oz-pr-auditor`: `VERDICT ĐẠT`).  
> **Lũy kế hiện có (`W00..W03`):** **`363`** mục Từ điển 4 cột `NGUYEN_VAN` (`270/270` `W01..W03` duy nhất) + **`135`** quy luật nhân quả + **`120`** thẻ 4 tầng năm 2026 + **`15`** cặp phân giới đồng danh + **`16/16`** sổ Google NotebookLM sống `W00..W04`.

## Thành Phần Bàn Giao `W03` (`du-lieu-thi-diem/`)
- `yi-corpus-w03-lexicon-4-cot.json`: **`90/90`** mục Từ điển 4 cột `NGUYEN_VAN` (`30 chu_dich`, `30 ha_lac`, `30 bat_tu`), `0` trùng ID với `W01+W02`, `0` chữ Hán rớt trường Việt, ghi chú `[sic]` OCR gốc trong `sourceOcrNote`.
- `yi-corpus-w03-nguyen-ly-va-dong-danh.json`: **`45/45`** quy luật (`15+15+15`) và **`5/5`** cặp phân giới đồng danh đa phái (Trung Hòa, Thái Cực, Nguyên-Hội, Không Vong, Dịch Mã).
- `yi-corpus-w03-4-tang-cards.json`: **`36/36`** thẻ chuyển hóa 4 tầng năm 2026 (`6×6`, `atomIds 4001..4036`, giữ rõ `crossFamilyPendingExternalJudge: true` chờ chấm chéo khác họ).
- `yi-corpus-w03-notebooks-manifest.json`: `16/16` trang `zh.wikisource.org` (`179.019` ký tự, `0` redirect) + `3` sổ `W03-N1..N3` (`d699246c...`, `c18bb5a0...`, `70159a31...`).
- `yi-library-wave-queue.json`: cập nhật **`W00..W03 DONE`**, phát đơn **cuối cùng `W04`** (`ORD-2026-12-28-YI-CORPUS-W04`).

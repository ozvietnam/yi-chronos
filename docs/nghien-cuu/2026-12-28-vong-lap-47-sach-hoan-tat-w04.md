# Hoàn Tất Vòng Lặp `47/47` Sách × Google NotebookLM — Gói Cuối `W04` (`PUBLIC-DOMAIN`)

> **Ngày chốt:** `2026-12-28`  
> **Nguồn kiểm chứng:** `ozvietnam/oz-deep-research#141` (`1d3f89b`, `183/183` khớp từng ký tự offset `zh.wikisource.org`, `oz-pr-auditor`: `VERDICT ĐẠT 0/0/0`).  
> **Trạng thái vòng lặp:** **`5/5` đợt `W00..W04` `DONE` (`remainingExecutableWaves = 0`)**.

## 1. Thành Phần Bàn Giao `W04` (`du-lieu-thi-diem/`)
- `yi-corpus-w04-lexicon-4-cot.json`: **`90/90`** mục Từ điển 4 cột `NGUYEN_VAN` (`30 ha_lac`, `30 phong_thuy`, `24 trach_nhat`, `6 than_so` neo `河洛精蘊` kèm `balliett1917PublicDomainReference`), **`360/360`** ID duy nhất xuyên `W01..W04`, `0` chữ Hán rớt trường Việt.
- `yi-corpus-w04-nguyen-ly-va-dong-danh.json`: **`45/45`** quy luật nhân quả + ngoại lệ (`15+15+15`) và **`6/6`** cặp phân giới đồng danh (`Khí`, `Mệnh Cung`, `Tam Sát`, `Thái Tuế`, `Sinh Vượng/Trường Sinh`, và **`Lục Hợp 六合` thống nhất xuyên `W01..W04`**).
- `yi-corpus-w04-4-tang-cards.json`: **`36/36`** thẻ chuyển hóa 4 tầng năm 2026 (`6×6` miền, `atomIds 5001..5036`, **`144/144`** duy nhất `W01..W04`, giữ `crossFamilyPendingExternalJudge: true` chờ chấm chéo họ mô hình khác).
- `yi-corpus-w04-notebooks-manifest.json`: `10/10` trang `zh.wikisource.org` (`134.473` ký tự, `0` redirect) + `OpenLibrary OL18052714W` (*Balliett 1908*) + `4` sổ sống `W04-N1..N4`.
- `yi-library-wave-queue.json`: chốt **`W00..W04 DONE`**, lũy kế **`453` từ điển / `180` quy luật / `156` thẻ / `21` đồng danh / `16/16` sổ Google NotebookLM sống** (`27` sách `ZONE_B` + `1` *Campbell 1931* khóa chờ `2027-01-01`).

## 2. Hai Lưu Ý Hậu Kiểm Trước Khi Đưa Lên Sản Phẩm Thu Xu (P2 Từ Kiểm Toán)
1. **Chuẩn hóa phân giới đồng danh chéo đợt khi gộp đủ `360` mục vào `corpus_waves.py` (`#156`):** Bổ sung chú giải `falseFriendVi` phân tách giữa các đợt cho `3` nhóm chữ đồng diện mới phát hiện khi gộp `W01..W04`: `玄武` (`phong-thuy-son-hoa-huyen-vu` vs `luc-hao-huyen-vu-cau-tran`), `三合` (`trach-nhat-tam-hop` vs `bat-tu-tam-hop`), `天德` (`trach-nhat-thien-duc` vs `bat-tu-thien-duc`), cùng `bat-tu-luc-hop` / `bat-tu-truong-sinh`.
2. **Chấm chéo khác họ mô hình:** Toàn bộ **`144`** thẻ 4 tầng `W01..W04` giữ `crossFamilyPendingExternalJudge: true` — chạy vòng chấm chéo họ mô hình ngoài Google trước khi bật tính năng trả xu.

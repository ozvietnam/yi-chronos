# Gói Dữ Liệu Sạch Đợt 2 (`W02`) & Đủ `16/16` Sổ Google NotebookLM Sống (`W00..W04`)

> **Ngày cập nhật:** `2026-12-28`  
> **Nguồn kiểm chứng:** `ozvietnam/oz-deep-research#137` (`d841127`, `181/181` câu trích khớp sống `zh.wikisource.org`, `oz-pr-auditor`: `VERDICT ĐẠT`).  
> **Lũy kế hiện có (`W00 + W01 + W02`):** **`273`** mục Từ điển 4 cột `NGUYEN_VAN` + **`90`** quy luật nhân quả + **`84`** thẻ 4 tầng năm 2026 + **`10`** cặp phân giới đồng danh + **`16/16`** sổ Google NotebookLM sống phủ đủ `W00..W04`.

## 1. Thành Phần Bàn Giao `W02` (`du-lieu-thi-diem/`)
- `yi-corpus-w02-lexicon-4-cot.json`: **`90/90`** mục Từ điển 4 cột `NGUYEN_VAN` (`30 chu_dich`, `30 luc_hao`, `30 ky_mon`; `0` trùng ID với W01 -> `180/180` duy nhất, `12` nhóm đồng danh). Lưu ý dùng trường `hanCo.w01SourceId` để khử trùng `luc-hao-phan-ngam-tsbd` với `luc-hao-phan-ngam` của `W01`.
- `yi-corpus-w02-nguyen-ly-va-dong-danh.json`: **`45/45`** quy luật nhân quả + ngoại lệ `NGUYEN_VAN` (`15+15+15`) và **`5/5`** cặp phân giới đồng danh đa phái (Phục Ngâm, Phản Ngâm, Cảm Ứng vs Định Ứng, Lục Hợp, Nhập Mộ).
- `yi-corpus-w02-4-tang-cards.json`: **`36/36`** thẻ chuyển hóa đẳng cấu 4 tầng năm 2026 (`6/6` miền × `6` thẻ, ghi rõ `crossFamilyPendingExternalJudge: true` chờ chấm chéo họ mô hình khác ngoài Google).
- `yi-corpus-w02-notebooks-manifest.json`: `21/21` trang `zh.wikisource.org` (`154.998` ký tự, gồm *Hoàng Kim Sách* & *Hỏa Châu Lâm*) + `3` sổ `W02-N1..N3`.
- `yi-library-wave-queue.json`: cập nhật `W00..W02 DONE`, `W03 DISPATCHED`, `W04 QUEUED`, đủ **`16/16` sổ Google NotebookLM sống `W00..W04`** và khóa file tái bản `1959` của *Cheiro* (`4 A1 / 15 A2 / 27 B / 1 chờ 2027-01-01`).

## 2. Toàn Bộ `10` Sổ Mới Mở Cho `W02 + W03 + W04` (Cộng `6` Sổ `W00..W01` = `16/16`)
- `W02-N1` (*Chu Dịch 64 Quẻ*, `6` nguồn): https://notebook.google.com/notebook/2702ab6f-3b9d-4fd9-86da-69a5d34aa921
- `W02-N2` (*Hoàng Kim Sách & Hỏa Châu Lâm*, `3` nguồn): https://notebook.google.com/notebook/9ad57f56-3b9e-4fa8-be68-019ab4c2a789
- `W02-N3` (*Kỳ Môn Cổ Tịch*, `3` nguồn): https://notebook.google.com/notebook/f29a1990-f95a-4344-b094-2537c00f4c4b
- `W03-N1..N3` (*Tứ Thư*, *Hoàng Cực Kinh Thế*, *Tam Mệnh Thông Hội*, `16` nguồn): `d699246c-f129-4199-8b73-3d50a05d70b0`, `c18bb5a0-4df2-482d-87e7-f6d98dff8c5f`, `70159a31-2b25-4eb7-a63b-388d65f1abf4`
- `W04-N1..N4` (*Hà Lạc*, *Phong Thủy Cổ*, *Ngọc Hạp Ký*, *Balliett 1908* `OL18052714W`, `12` nguồn): `aa4bdc3e-f073-4a62-bea3-5def4d75d6a1`, `250a9360-bfa8-4db9-9841-df99a31c9b39`, `f38041fe-7ce4-47df-a502-2a42dd45e90d`, `2db08033-1419-492c-a712-8ba7dac3726d`

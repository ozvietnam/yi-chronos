# 🗺️ Roadmap — YI-Chronos

> Bản đồ tiến độ. **Cập nhật CUỐI mỗi phiên.** Trả lời "ta đang ở đâu, còn bao xa tới đích".
> Bản đồ dựng lần đầu 2026-12-05 — phần "Đã xong" chỉ ghi các mốc lớn gần đây; lịch sử dài hơn ở `CLAUDE.md`
> (mục "Project history") và `docs/HANH-TRINH-NHAP-DAO.md`.

**Cập nhật lần cuối:** 2026-12-26 bởi Claude (máy tìm giờ sinh thêm lớp kiểm thứ hai, hội đồng có lưới cho câu bản dịch chữ Hán: ADR-0045. Trước đó: Toàn Thư quyển 2 từ chữ Hán, phép an sao soát theo sách: ADR-0016. Trước đó: Toàn Thư quyển 1, cách cục theo điều kiện sách, vá bài lưu dùng chung: ADR-0015. Trước đó: đọc cả thư viện bằng lớp chữ và hai máy Google, từ điển có nguồn, 114 lá số mẫu làm bộ thử cho máy an sao, bảng Tứ Hóa theo sách; ADR-0011, đã gộp PR #91. Tử Vi, PR #90 đã gộp: bảng độ sáng mặc định = Tân Biên; giữ lời sách về số con; ADR-0010 và ADR-0005 bổ sung)

## 🏁 Đích cuối (định nghĩa "về đích")
1. Mỗi cuốn sách trong kho đi hết bookflow 6 bước và có **bản PDF xuất bản** ghi trong `docs/PUBLISHING-LEDGER.md`.
2. Wiki tri thức có nguồn cho từng trường phái, được engine + sage trích dẫn (quote-or-silence).
3. kinhdich.online chạy ổn định trên máy chủ: cổng kiểm tra xanh mới deploy, có số đo, có cách lùi phiên bản.

## ✅ Đã xong (mốc lớn gần đây)
- [x] Bản đồ tiến độ (PR #80) + kế hoạch nâng cấp kho tri thức (PR #81) — 2026-12-18
- [x] Tối ưu dự án (PR #79): trang nhẹ ~12 lần, Kp/NASA thật + bộ đệm, cổng kiểm tra 5 → 179 tệp / 2.544 test — 2026-12-05 (đã lên máy chủ)
- [x] Vá đọc tệp ngoài thư mục web ở SPA fallback (PR #78) — 2026-12-04
- [x] Tử Vi dùng năm âm lịch, không Lập Xuân (đối chiếu 320/320 lá với engine mở) — 2026-11-06
- [x] Nạp nguyên văn phái #7 Thiên Kỷ / Nghê Hải Hạ (1.848 trích) — 2026-11-06
- [x] Hoàng Cực + Thiết Bản vào hệ (engine + UI + LIVE) — 2026-06

## 🔄 Đang làm — MỐC HIỆN TẠI
- [ ] **Rà soát và nâng cấp trường phái Tử Vi** (CEO giao 22/12; [báo cáo](design/RA-SOAT-TU-VI-2026-12-22.md),
      [ADR-0009](decisions/0009-tu-vi-nam-am-lich-moi-cong-va-luat-trinh-bay.md),
      [ADR-0010](decisions/0010-tu-vi-cau-sach-phai-hop-la-va-bang-do-sang-co-nguon.md)):
  - [x] Vá lỗi năm sinh quanh Tết ở cổng `/api/tu-vi/cast` và chín chỗ khác (2,05% ngày sinh từng ra sai Cục);
        tuổi mụ theo âm lịch; bỏ câu lặp giữa các cung (trung vị 6 lần → 2 lần); sửa "Nhân Cung" thành nhàn cung, ghi
        đúng nguồn; xưng hô theo giới. **Đã gộp (PR #87, `main` = `858a6651`) và đã lên máy chủ 22/12** (deploy tay vì
        Tailscale máy chủ vẫn đăng xuất; kiểm trong container: sinh 10/02/1950 ra Kỷ Sửu, Kim Tứ Cục)
  - [x] Câu sách phải hợp lá mới hiện (`engine/tu_vi/khop_la.py`, đọc điều kiện trên chữ, không dùng AI): lá của CEO
        99 → 84 câu, hết 23 câu lạc; lớp 1 viết lại thành bản đồ lá số bằng lời thường. Nhánh
        `feat/tu-vi-cau-sach-hop-la` → **đã gộp và đã lên máy chủ thật 22/12 (PR #88, `main` = `313702ed`)**
  - [x] Luật cho cung nhạy cảm ở trang tinh hoa (Tật Ách, Tử Tức: phải ghi rõ là lời sách, có lời nhắc cố định); bỏ
        nhãn phán "(hung)", "điểm cần lưu tâm" ở mục điểm nhấn. PR #89, đã gộp và lên máy chủ 23/12
  - [ ] Đưa trang tinh hoa lên màn hình luận (ADR-0005): **tạm dừng**, máy rẻ soạn 168 trang sẽ lặp lại loại lỗi đo được ở
        ADR-0017. Phần "Mười hai cung" (dưới đây) lo việc dễ đọc trước
  - [x] Phần "Mười hai cung" mở sẵn: mỗi cung vài câu sách đã đổi chữ nghề thành lời thường theo bảng cố định, bấm là ra nguyên
        văn, không gọi AI ([ADR-0017](decisions/0017-tu-vi-muoi-hai-cung-doi-chu-nghe-khong-viet-lai.md)). Hai thế "giáp Ấn" của
        Thiên Tướng đối chiếu theo định nghĩa trong sách. PR #99, đã gộp và lên máy chủ 23/12 (`main` = `26102180`)
  - [x] Cách cục ở trang luận về một nguồn với ADR-0015 (17 cách bỏ luật tự đặt); sửa lỗi trình bày thấy khi mở trang thật
        (gọi khách nữ là "anh", tên cung bằng mã máy, chữ kem trên nền trắng). PR #99
  - [x] Mỗi cung mở đầu bằng "Các sách gặp nhau, và chỗ nói khác" (bảng 1.008 mệnh đề đọc tay), nối bộ Nguyệt Đồ (139 trên 180 ý)
        ([ADR-0019](decisions/0019-tu-vi-dong-dang-giua-cac-sach-va-nguyet-do.md)). PR #101 đã gộp và lên máy chủ 23/12
  - [x] **Tìm nguyên lý gốc** (CEO giao 23/12): mỗi sao một chữ, 14 sao trên hai vòng cứng, 144 khuôn; bảng 141 lối dẫn, mục "Vì sao" trong bài
        ([ADR-0020](decisions/0020-tu-vi-nguyen-ly-goc-khi-va-khung-sao.md), [vòng 5](design/NGUYEN-LY-GOC-vong-5-tu-vi.md)). PR #102, đã gộp và lên máy chủ 23/12
  - [x] **Dọn sạch mảng Tử Vi** (CEO giao 23/12): [kế hoạch năm đợt](design/KE-HOACH-DON-SACH-TU-VI-2026-12-23.md), CEO chốt 23/12
    - [x] Đợt 1, cửa vào bài luận ([ADR-0022](decisions/0022-tu-vi-cua-vao-bai-luan.md)): PR #104, đã gộp và lên máy chủ 23/12
    - [x] Đợt 2, sổ luật gốc ([ADR-0025](decisions/0025-so-luat-goc-tu-vi-va-phai-tu-hoa-toi-moi-man-hinh.md)): PR #106, đã gộp và lên máy chủ 23/12.
          Phần còn nợ (bài 99 xu, hợp tuổi theo phái Tứ Hóa khách chọn) đã làm ở đợt 5
    - [x] Đợt 3, kho và thư viện ([ADR-0029](decisions/0029-toan-thu-chu-han-vao-bai-va-danh-muc-tu-dem.md)): PR #110, đã gộp và lên máy chủ 23/12.
    - [x] Đợt 4, sách đọc tiếp ([ADR-0030](decisions/0030-sach-doc-tiep-thanh-bang-dieu-kien.md)): PR #111, đã gộp và lên máy chủ 23/12.
      Nợ Toàn Thư quyển 1 và thân Trung Châu quyển 1 đã trả 24/12 ([ADR-0038](decisions/0038-loi-tung-sao-hai-quyen-dau-va-cap-sao.md)): PR #124, đã gộp và lên máy chủ 24/12 (`8687bc79`).
    - [x] Đợt 5, nguyên lý gốc và dọn mã ([ADR-0032](decisions/0032-goc-tu-hoa-va-don-ma-tu-vi.md)): PR #113, đã gộp và lên máy chủ 23/12.
      Ảnh lá bài: bản gốc đã cất ở máy chủ công ty, trang dùng ảnh nhẹ ([ADR-0035](decisions/0035-anh-goc-la-bai-ve-may-chu-cong-ty.md)): PR #119, đã gộp và lên máy chủ 24/12.
  - [x] Đọc kỹ các ý nhiều sách cùng nói mà chưa dẫn được, tìm gốc của Tứ Hóa ([vòng 6](design/NGUYEN-LY-GOC-vong-6-tu-hoa-va-sao-phu.md)) — 23/12
  - [x] Dẫn theo cặp sao: 50 trên 61 ý, 11 ý để trống; gốc Hóa Khoa tìm được một nửa ([vòng 7](design/NGUYEN-LY-GOC-vong-7-cap-sao-va-hoa-khoa.md)): PR #124, đã gộp và lên máy chủ 24/12 (`8687bc79`)
  - [x] Soát bài 99 xu với lá số từng câu ([ADR-0036](decisions/0036-soat-bai-may-viet-voi-la-so.md)): PR #120, đã gộp và lên máy chủ 24/12
  - [x] Câu về cái chết, tự hại, chuyện chăn gối của Trung Châu quyển 1 (CEO: "Đưa vào"): PR #130, đã gộp và lên máy chủ 24/12 (`70fc110e`)
  - [x] Ba lỗi còn lọt khi đọc hai bài trên trang thật (lẫn năm sinh với vận, thiếu bốn sao năm sinh, tên sao gõ sai): PR #123, đã gộp và lên máy chủ 24/12 (`8687bc79`)
  - [x] Chép hình độ sáng của Toàn Thư (quyển 2, trang in 87) thành `data/tu_vi/do_sang_toan_thu_zh.json`, có test tự
        kiểm: bảng đang dùng chỉ giống hình 66 ô, khác 95 ô
  - [x] Chép bảng độ sáng của «Tử Vi Đẩu Số Tân Biên» (trang 3–8) thành `data/tu_vi/do_sang_tan_bien.json`: bảng đang
        dùng giống Tân Biên 67 ô, giống Toàn Thư 66 ô; hai sách giống nhau 54/161 ô
  - [x] Bảng độ sáng mặc định = «Tân Biên» (CEO chọn 23/12; đổi 101 ô, test buộc khớp bản chép có trang). Nhánh
        `feat/tu-vi-bang-do-sang-tan-bien`
  - [x] CEO quyết 23/12: trang Tử Tức GIỮ lời sách về số con (ADR-0005); chỉ bỏ khi phản biện được sách sai
  - [x] Trang tinh hoa cung Tử Tức in đủ mọi ý sách, giữ đúng con số (ADR-0005). PR #92, đã gộp 23/12
  - [x] CEO quyết 23/12: cung Tật Ách đưa câu sách nêu bệnh nặng lên phần chính, kèm lời nhắc không phải chẩn đoán (ADR-0019)
  - [x] Bộ lọc câu sách: hết gạt oan (Tí, Quí, "hợp với tuổi…"), nhàn cung có gốc chữ Hán, gỡ thẻ sao gắn nhầm tên cụ
        Thiên Lương (ADR-0010, bổ sung đợt 5). PR #93, đã gộp 23/12
  - [x] Bài luận do máy viết: hỏng từ khoảng 07/2026, nay viết được; ngắn còn một nửa, chỉ dùng câu tả đúng lá (ADR-0012).
        PR #94, đã gộp và lên máy chủ 23/12 (`main` = `51b1f847`); thử trên máy chủ: bài mở đầu 46 giây, bài chủ đề 27 giây
  - [ ] **Chờ CEO:** nhập lại khóa Gemini / DeepSeek ở ⚙️ Cài đặt (khóa cũ hết hiệu lực) để bài viết tốt hơn
  - [x] Câu của sách nào thì "sáng", "tối" xét theo bảng của sách ấy; thêm bảng Trung Châu ([ADR-0041](decisions/0041-sang-toi-theo-bang-cua-tung-sach.md)): PR #131, đã gộp và lên máy chủ 24/12 (`09984284`)
  - [x] Câu của kho cũ hiện trái với lá: xét riêng phần mở đầu của lời sách (ADR-0041, bổ sung). Thử 400 lá: 341 lá có ít nhất một câu như vậy, trung bình 2,9 câu mỗi lá, 64 câu khác nhau. PR #136, đã gộp và lên máy chủ 24/12 (`ac4c19ad`)
  - [x] Câu cặp sao Trung Châu bị rơi dấu ngoặc trong kho: PR #138, đã gộp và lên máy chủ 24/12 (gói `6a77d4dd`). Thử 40 lá trên trang thật, 4.341 câu: còn 1 câu trái lá
  - [ ] Ý 1045654: lời trích ghi "Thiên Đồng, Cự Môn", trang sách ghi "Thiên Đồng, Thái Âm" nên lọc sai lá. Chỉ một ý như vậy trong 61.779 ý có ghim; sửa kèm lần đổi sau
  - [x] **Luật vận hạn hiện sai cung, không lọc theo lá**: 55 dòng đã đọc tay thành bảng điều kiện, khớp mới hiện
        ([ADR-0046](decisions/0046-loi-sach-ve-cac-cung-cua-van.md), PR #144, đã gộp và lên máy chủ 26/12, bản `68a3c92e`). Trước đó 3.151 trên 3.451 lượt gắn lệch cung
    - Còn: an thêm Lưu Xương, Lưu Khúc, Niên Giải; chồng sao lưu của đại vận lên năm
    - Kèm: 20 câu «Tử Vi Hàm Số» bị máy nối sai tên cung đã đặt lại. Sáu ý chép lại từ bảng lời sao (1037802, 1037805, 1038510, 1039128, 1039246, 1039252) chưa sửa
      trong kho; chỉ đường tìm sách của hội đồng còn có thể gặp
  - [ ] **`bien_tap.bo_hoa_la` còn để lọt câu nói sai sao hóa** (phiên "dev local" đo 26/12, CHƯA đo lại): 3.012 trên 22.355 cặp sai (13,5%) lọt, vì sao đứng cùng dòng với
        sao mang hóa, hoặc vì chữ "Lộc" trong "Quan Lộc", "Lộc Tồn". Hướng sửa: so với các cặp ghi nguyên văn trong dữ liệu; hàm này dùng cho mọi sage nên phải nhận đủ khuôn viết
  - [ ] **Phần làm nóng lúc khởi động chạy trước bước chép dữ liệu** (thấy khi đưa #144 lên, 26/12): `api/main.py::_lam_nong` đọc `data/tu_vi/` trong khi
        `remote_deploy.sh` mới chép tệp của gói sau đó chừng 8 giây. Tệp mới thì báo lỗi rồi tự lành; tệp đã có mà đổi nội dung thì tiến trình có thể giữ bản cũ trong bộ nhớ
        tới lần khởi động sau (vd `build_mapping` với `y_mo_cua.json`). Hướng sửa: chép dữ liệu trước khi máy chủ web nhận việc
  - [ ] **"Quan Phù" là tên của hai sao** (官符 vòng Thái Tuế, 官府 vòng Bác Sĩ): câu "Quan Phù ở cung Tài Bạch…" hiện khi một trong hai đứng đó. Phải mở sách xem câu nói về sao nào.
        Lời về hạn của Quan Phù («Hàm Số», trang quét 198) chưa có trong `ham_so_han.json`, chờ cùng việc này
  - [ ] **Thiếu năm sinh hợp cách theo từng cung** ở hai cách nữ mệnh trong `cach_cuc_toan_thu.json` (phiên "dev local" báo, đã đối chiếu trang tệp 60): `nu_phu_tuong` (Ngọ: Giáp, Tý: Kỷ, Thân: Canh),
        `nu_liem_trinh` (Mùi: Giáp, Thân: Quý, Dần: Kỷ). `hop_can` hiện chỉ nhận một danh sách chung, cần ghép được theo cung; vẫn là lời nói thêm như các cách khác, không phải điều kiện chặn. Câu «更有天同理亦然» cùng trang chưa có trong bảng.
  - Đã xét, giữ nguyên: «加羊、陀、火、铃、劫、空» đọc là gặp MỘT trong sáu sao. Kình Dương và Đà La không bao giờ cùng cung (0 trên 3.000 lá) nên không thể đòi đủ sáu. Câu "không có con" hiện ở 370 trên 3.000 lá, riêng dòng 10231 ở 60 lá.
  - [ ] **Câu «Toàn Thư» bản dịch chữ Hán lọt lưới `bien_tap.cau_hop`** (cùng nguồn báo, CHƯA đo lại): câu kể nhiều sao chỉ cần một sao là qua, tên gọi tắt không được xét, bản dịch trùng nhau, ý cụt đầu. PR #142 đặt lưới tạm ở hội đồng; phiên ấy có danh sách 167 câu kèm lý do giữ hay bỏ
  - [x] Sổ nối thư viện với kho ý (báo cáo mục 11): 12 bộ trong kho, 8 bộ tới được bài luận
  - [x] Ba bộ đã tách ý mà chưa tới bài luận: đã soát, **không nối bản hiện có**. Toàn Thư bản Hán chỉ thêm 111 câu dùng được
        và chưa có nghĩa Việt; Tường Tế là bản dịch máy hỏng; Nguyệt Đồ: CEO cho nối 23/12 (ADR-0019)
  - [ ] Gộp 12 mục trùng trong danh mục sách (việc của phiên đọc sách)
  - [x] Bỏ hẳn Tailscale khỏi dự án (CEO 23/12), không cần đăng nhập lại: [ADR-0026](decisions/0026-bo-tailscale-khoi-buoc-dua-len-may-chu.md)
- [ ] **Đọc «Tử Vi Đẩu Số Toàn Thư» từ chữ Hán** ([ADR-0015](decisions/0015-tu-vi-cach-cuc-theo-dieu-kien-sach-va-bai-luu-khong-dung-chung.md),
      nhật ký [quyển 1](design/tu-vi-toan-thu-quyen-1-tu-chu-han.md) · [quyển 2](design/tu-vi-toan-thu-quyen-2-tu-chu-han.md)); quyển 1 đã gộp
      (PR #97, 23/12):
  - [x] Quyển 1 (64 trang): dịch từ chữ Hán, một lượt soát độc lập, nạp và tách ý vào kho trên máy phát triển
        (cuốn riêng `tu-vi-toan-thu-han`), đã đưa lên kho máy chủ 23/12
  - [x] Cách cục đối chiếu theo điều kiện của sách: 134 cách, đếm độ hiếm trên 518.400 lá. Bản đang chạy đưa cùng 30 cách
        cho mọi người
  - [x] Vá bài phê mệnh ở chỗ lưu chung hiện cho tài khoản khác và khách (đã lên máy chủ 23/12)
  - [x] Quyển 2 (62 trang): dịch, hai lượt soát, đối chiếu bản in thứ hai (101 chỗ dị bản); nạp và tách ý trên máy phát triển
  - [x] Phép an soát theo quyển 2 ([ADR-0016](decisions/0016-tu-vi-phep-an-theo-toan-thu-quyen-2.md)): Đẩu Quân, vận tháng, tháng nhuận, Giải
        Thần. PR #98, CEO duyệt gộp 23/12 (đổi cung của vận tháng đã đọc)
  - [x] Nói "vì sao" cho câu "người năm X ở cung Y": quyển 2 ở ADR-0032, quyển 1 ngày 24/12 (nhật ký quyển 2 mục 2, có phép thử lại)
  - [x] Lời dẫn về Hóa Kỵ xét thêm độ sáng của sao mang Kỵ (ADR-0025, `engine/tu_vi/hoa_ky.py`)
  - [x] Quyển 3 thành bảng điều kiện (ADR-0030); quyển 4 là lá mẫu, mẫu thơ, không dùng được
  - [x] Quyển 2 đã lên kho máy chủ; 6.998 ý tách từ bản phiên âm đã về "cần soát lại" ở cả hai kho (CEO duyệt 23/12). Khôi phục:
        `scripts/ghim_nguon.py --khoi-phuc phien_am-20261223`
  - [x] Hội đồng ưu tiên bản dịch từ chữ Hán, ý phiên âm xếp sau (CEO duyệt 23/12): xem ADR-0023
- [x] **Bài đọc sâu dẫn câu sách thật** ([ADR-0021](decisions/0021-bai-doc-sau-cau-sach-that-so-lieu-tinh-san.md)): PR #103 đã gộp, đã lên máy chủ 23/12;
      dòng máy chế trong kho đã xoá. Còn lại: soát các bài luận khác (luận cung, Chiếu Đởm, vận năm, vận tháng) theo cùng bảng
- [x] **Hội đồng ưu tiên bản dịch từ chữ Hán, tìm đúng chuyện đang hỏi** ([ADR-0023](decisions/0023-hoi-dong-uu-tien-ban-dich-tu-chu-han.md)): 42 câu hỏi mẫu,
      ý phiên âm 12 → 0, bản chữ Hán 0 → 32. PR #105, đã gộp và lên máy chủ 23/12
- [x] **Bài 99 xu viết ở nền** ([ADR-0024](decisions/0024-bai-doc-sau-viet-o-nen.md)): khách đóng trang được, viết xong mới trừ xu. PR #105, đã gộp và lên máy chủ 23/12
- [ ] **Nâng cấp kho tri thức theo bài học hs-code-api** ([ADR-0004](decisions/0004-nang-cap-tri-thuc-ghim-nguon.md),
      kế hoạch `docs/design/NANG-CAP-TRI-THUC-2026-12-18.md`). Đi đúng thứ tự, đạt cổng mới sang bước sau:
  - [x] GĐ 1 — Ghim nguồn (PR #82, deploy + đồng bộ máy chủ 20/12: `atom_ghim` 67.503 ý, sổ hạ dấu 3.423 ý,
        sao lưu `/opt/yi-chronos/data/yi_wiki/wiki.sqlite3.bak-20261220-ghim`)
  - [ ] GĐ 2 — Tìm chữ Hán (hiện `chunks_v2` 0/150, `passages` 144/407, `tabular_verses` 0/15)
  - [ ] GĐ 3 — Máy kiểm vết đầu ra sage + nhãn căn cứ
  - [ ] GĐ 4 — Phản biện khi tách ý; áp cho kết quả GPU #133/#134
  - [ ] GĐ 5 — Củng cố ban đêm + lan đồ thị nhiều bước
- [ ] **Thử trang tinh hoa** ([ADR-0005](decisions/0005-lop-tinh-hoa-trang-sao-cung.md), nhánh `feat/tinh-hoa-thu`):
      mỗi cặp sao × cung một trang 5 phần, mọi ô trỏ về ý sách đã ghim, máy kiểm điều kiện trên lá số. Bản thử 14
      trang trên lá founder → **chờ CEO đọc bản so trước/sau rồi quyết làm rộng** (168 trang + bàn duyệt + nối Lớp 1)
- [ ] **Tìm hiểu nguyên lý gốc** (CEO giao 21/12): vòng 1 xong — [sáu gốc + một tiên đề](design/NGUYEN-LY-GOC-vong-1.md).
      Vòng 2 xong — [quy tắc sinh ra từng bảng](design/NGUYEN-LY-GOC-vong-2.md): xung / hợp / hại / tam hợp / hình /
      độn / hợp hóa / nạp âm đều do máy sinh lại được 100%; ngũ khí khớp khí hậu; trục ẩm của mô hình nhiệt × ẩm
      không khớp theo mùa. Vòng 3 xong — [luật gốc trong Kinh Dịch](design/NGUYEN-LY-GOC-vong-3-kinh-dich.md):
      lớp hình (64 quẻ, 32 đôi, quẻ hỗ, tám cung, Lạc Thư) máy dựng lại 100% từ "sáu vạch hai trạng thái"; lớp
      lời (384 lời hào) đi theo ba nấc đáy "không lỗi" – giữa "cát" – đỉnh "hung"; chưa rút được thứ tự 32 đôi.
      **CEO chỉnh hướng 21/12:** gốc là cơ chế (gieo → cấu trúc → vì sao biết), không phải đếm chữ → vòng 4 xong —
      [từ cách gieo quẻ tới vì sao đoán biết](design/NGUYEN-LY-GOC-vong-4-vi-sao-doan-biet.md): bốn trụ + một tiên đề.
      **Chờ CEO:** (a) thêm phần "Gốc" vào trang tinh hoa, (b) sửa lời chú đồ hình "Nhiệt · Ẩm", (c) nạp cổ
      thư thiên văn – âm luật, (d) lấp lời hào cho máy Mai Hoa (đang chỉ có 9/384), (e) thêm dòng "chỗ đứng của
      hào", (f) bảng đính chính bản Ngô Tất Tố
      **CEO chọn "đọc sâu" 21/12:** bốn vòng xong (Mai Hoa quyển 3 tr.161–200; Hoàng Cực Quan Vật Nội Thiên
      tr.95–114 và tr.275–296) → [đúc kết: vì sao người xưa đoán biết](design/doc-sau-vi-sao-nguoi-xua-doan-biet-duc-ket.md).
      **Chờ CEO thêm:** (g) đổi nhãn "TAM YẾU", (h) máy đọc dấu ngoài theo lối Thập Ứng, (i) gắn cờ ý #1080239
- [ ] **Dịch lại từ chữ Hán các chương nêu nguyên lý của Hoàng Cực** (CEO ra lệnh 21/12,
      [ADR-0006](decisions/0006-dich-lai-tu-chu-han-chuong-nguyen-ly.md)): 71 trang (Quan Vật Nội Thiên ch.1, 2, đầu ch.3,
      ch.12) dịch theo đoạn từ chữ Hán, ba lượt soát, 80 chỗ sửa có sổ.
  - [x] Kho máy dev: chữ trang mới + giữ bản cũ và nguyên văn chữ Hán (`chunk_ban`); 1.070 ý cũ cho nghỉ (có sổ),
        1.525 ý mới "chờ duyệt" (1.460 trích đúng nguyên văn trang)
  - [x] Diễn tập khôi phục + áp gói; kiểm khô trên máy chủ (chỉ đọc): áp được
  - [x] Máy chủ (22/12): CEO cho gộp PR #83 → `main` `f4791c56` → deploy tay (Tailscale máy chủ vẫn đăng xuất)
        → áp gói trong container, có sao lưu `wiki.sqlite3.bak-dichlai-20261222-070327`; kho máy chủ khớp kho máy dev
  - [x] **Vẽ lại hình** (CEO chỉnh 22/12: sách có hình thì hình trước, chữ sau;
        [ADR-0007](decisions/0007-sach-co-hinh-ve-lai-hinh-truoc.md)): bảy hình thay cho hình và bảng ở 14 trang,
        có tự kiểm, gắn vào tệp đọc song ngữ, có tệp PDF; tìm ra chỗ in sai ở tr.89, 92, 104, 105, 273, 281–283
  - [x] **Chữ Hán cả cuốn bằng hai máy đọc của Google, có bỏ phiếu** (CEO giao 22/12;
        [ADR-0008](decisions/0008-chu-han-sach-quet-hai-may-doc-bo-phieu.md)): 487 trang, 275.114 chữ, 955 chỗ còn gắn cờ;
        bộ sàng trang có hình + [danh mục hình cả cuốn](design/HOANG-CUC-DANH-MUC-HINH.md); hình 8 (Hà Đồ, Lạc Thư), hình 9
        (tám quẻ Tiên Thiên), hình 10 (64 quẻ Tiên Thiên: hoành đồ và vòng tròn), hình 11 (trăng tròn khuyết và nạp giáp), hình 12 (quẻ chính, quẻ biến); đã gộp vào `main` 22/12 (PR #84, #85)
  - [x] Mẻ hình thứ ba (CEO 22/12: "vẽ tiếp mẻ kế"): hình 13 (một nhà tám quẻ ở Tiên Thiên và Hậu Thiên; tr.409–410), hình 14
        (vòng 56 quẻ đi trái, vòng 48 quẻ đi phải, bậc thang số 36, 32, 28, 24; tr.426–433); bản SVG của mười bốn hình ở
        `docs/hinh/hoang-cuc/`
  - [ ] Còn 9 trang hình vẽ và 24 trang bảng của Hoàng Cực chưa vẽ lại (mẻ kế: Hình 1-5 đến 1-7 ở tr.355–356; hình của lời
        dẫn ở tr.43, 44, 62; Hình 4-1 đến 4-3 ở tr.470, 475; đối chiếu hai bản in ở tr.315 và tr.460);
        chữ Hán mới chưa thay chữ MinerU trong bước dịch lại
  - [ ] Hình vẽ lại chưa lên web và chưa vào sách xuất bản; các sách khác có hình chưa vẽ lại (thứ tự do CEO quyết)
  - [ ] Phản biện ý mới rồi duyệt (GĐ 4 ADR-0004) · véc-tơ nhúng cho ý mới · màn "Dịch sách" còn bản cũ
  - [ ] **Chờ CEO:** lời Iron #8 "việc XỬ LÝ tính" theo cách ngắt câu của người soạn hiện đại; ba nhà chú xưa ngắt
        "mệnh là cái đặt để lý và tính" (ý "mệnh là động từ" đứng được ở cả hai)
  - [ ] 414 trang còn lại của sách vẫn là bản dịch máy cũ (5.466 ý mang dấu "đã duyệt") — dịch tiếp hay không do CEO quyết
- [ ] **Đọc cả thư viện: lớp chữ trước, hai máy Google sau; từ điển có nguồn** (CEO giao đêm 22/12, tự hành;
      [ADR-0011](decisions/0011-doc-ca-thu-vien-lop-chu-truoc-hai-may-sau-co-thang-do.md)); PR #91 **đã gộp 23/12**
  - [x] Kiểm kê thư viện: 72 cuốn đã có chữ trong tệp (18.173 trang) lấy thẳng, sách gõ bộ mã VNI / TCVN3 giải về Unicode;
        41 cuốn bản quét (15.677 trang) đọc bằng hai máy trên máy chủ, không lô nào hỏng; cả kho 114 cuốn, 34.142 trang về một khuôn
        `data/yi_publishing/doc_gg/<sách>/trang.jsonl` (ngoài git), mục lục ở `doc_gg/MUC-LUC.md`
  - [x] Đo độ đúng bằng bộ thử 330 trang có đáp án (trang sạch đúng chừng 98% số từ); thang quy đổi mức khớp → độ đúng;
        mỗi cuốn có báo cáo trang sạch / dùng được / kém / hỏng
  - [x] Từ điển có nguồn (`data/tu_dien_co_nguon/`): bảng độ sáng «Tân Biên» 168 ô, danh sách quyển 3 «Toàn Thư» 130 ô,
        386 cặp chữ Hán – Hán Việt đã neo vào bản chữ Hán, 670 thuật ngữ gặp trong 106 cuốn, 400 thuật ngữ có câu định nghĩa kèm trang
        ([so ba bảng độ sáng](design/BANG-DO-SANG-CO-NGUON.md))
  - [x] «紫微斗数全书» bản chữ Hán ([báo cáo](design/TOAN-THU-HAN-HINH-VA-LA-SO-MAU.md)): 66 trang có hình; vẽ lại hai hình an
        Tử Vi (`docs/hinh/tu-vi-toan-thu/`); 114 lá số mẫu và 150 ô của năm hình Cục thành **bộ thử cho máy an sao** trong cổng
        kiểm tra: không lá nào cho thấy máy sai, còn bản in của sách có lỗi ở 23 trên 113 lá
  - [x] Bảng Tứ Hóa theo can năm của 22 tệp sách, có trang ([báo cáo](design/TU-HOA-THEO-SACH.md)): sáu can mọi sách như nhau;
        can Nhâm máy ghi Tả Phù, cả ba tệp «Toàn Thư» ghi Thiên Phủ
  - [x] Chọn bảng Tứ Hóa theo phái ở lá số và vận hạn, năm bảng, mặc định như cũ
        ([ADR-0014](decisions/0014-tu-hoa-chon-bang-theo-phai.md), nhánh `feat/tu-vi-tu-hoa-theo-phai`)
  - [ ] Để ngỏ: bài luận ba tầng, chân dung, đọc sâu theo phái Tứ Hóa đã chọn (nay vẫn theo bảng mặc định)
  - [x] Soát bảng điều văn Thiết Bản bằng bản đọc lại ([báo cáo](design/DOI-CHIEU-DIEU-VAN-THIET-BAN.md)): lần đo đầu kết luận
        sai, đã đính chính
  - [x] **Đánh lại số và sửa chữ bảng điều văn Thiết Bản** (CEO cho làm 23/12; [ADR-0013](decisions/0013-thiet-ban-so-dieu-theo-vi-tri-in.md)):
        3.259 số mang câu của số khác, 1.930 số sai chữ, 1.035 số sách để trống. Đo lại bằng tuổi in cạnh câu: số chỗ khớp từ 145 lên 446
  - [ ] Nợ của bảng này: 4.361 câu chưa có lời dịch, lời dịch cũ phần lớn dịch máy kém; bảng tra tuổi (`luu_nien_by_letter_age`) còn
        chừng một phần ba chỗ lệch tuổi in trong sách
  - [ ] **Chờ CEO:** (c) cuốn nào
        trong số vừa đọc thì tách ý và thêm vào danh mục sách; (d) tìm bản quét khác cho «Tử vi nghiệm lí» và «Tam Hợp Phái»
        quyển 1; (e) vẽ lại hình sách nào kế tiếp (hai tập «Tử Vi hoàn toàn khoa học» có 113 hình và bảng đánh số, máy đã lập danh sách)
  - [ ] Nợ: chép các sao trong 12 ô của 114 lá số (máy đọc gộp chữ dọc qua ô, phải chép bằng mắt); 3 lá chưa phân xử, 6 lá
        ngày in không khớp lá vẽ; danh mục hình các cuốn Tử Vi tiếng Việt mới sàng bằng máy; kho chữ bỏ phiếu chưa dựng lại
        sau khi giải mã lại bộ mã cũ
- [ ] Việc GPU #133/#134 (tách ý 286 đoạn Tử Vi còn tồn) — chờ quản trị .131 duyệt; về thì nhập qua bước ghim
- [ ] Theo dõi máy chủ sau PR #79 (sáng 2026-12-06: container healthy, nhật ký không lỗi mới)
- [ ] Chờ CEO quyết các việc trong `docs/design/TOI-UU-2026-12-04.md` mục 5 (16 việc)

## ⏭️ Sắp tới (theo thứ tự ưu tiên)
0. **Người dùng thật đầu tiên** (CEO duyệt 23/12, [ADR-0031](decisions/0031-dem-buoc-khach-di-va-trang-dau-cho-nguoi-moi.md)) — làm trước mọi việc dưới đây
   - [x] Đi thử như người mới trên trang thật, ghi chỗ vướng
   - [x] Trang đầu mới, lời mời thay cho báo lỗi, đếm chín bước, ô góp ý; sửa báo cáo Bát Tự và đại vận Hà Lạc
   - [ ] Khoá máy viết riêng cho trang (DeepSeek hoặc gói MiniMax khác), trước khi mời khách — **CEO làm**
   - [ ] CEO gửi link cho chừng 10 người quen; đọc bảng "Khách dừng ở đâu" và góp ý, sửa bước rơi nhiều nhất
   - [x] **Tìm lại giờ sinh** dựng lại theo phép phối kiểm của sách, mở cho khách, không cần máy viết; bảng đổi giờ đồng hồ 1943–1975
         ([ADR-0033](decisions/0033-tim-gio-sinh-theo-sach-va-gio-dong-ho-1943-1975.md)) — PR #116, **CEO duyệt gộp 23/12** ("Chưa gọi, gộp được"),
         lên máy chủ 23/12 (`0b58e9fa`), thử như khách chưa đăng nhập: đúng
   - [x] Máy tìm giờ sinh thêm lớp kiểm thứ hai (vòng Thái Tuế, cung Thân, các đại vận đã qua) để tách được ba giờ liền nhau
         ([ADR-0045](decisions/0045-tim-gio-them-lop-kiem-va-luoi-cau-ban-han.md)) — PR #142, CEO lệnh đưa vào trang 26/12, đã gộp và lên máy chủ 26/12
         (`f4a6a11a`), thử như khách chưa đăng nhập: đúng
   - [ ] Đo máy tìm giờ trên người biết chắc giờ sinh (số đo hiện có chỉ là máy so với luật của sách)
   - [x] Cửa sổ nổi trong các khung lớn (tìm giờ sinh ở mục Bát Tự, chi tiết quẻ, Phú Thái Vi) mở ra ngoài màn hình: sửa ở khung chung,
         có test — PR #122, CEO duyệt gộp, lên máy chủ 24/12
   - [x] Lùi giờ đồng hồ cho mọi lá số của người sinh 1943–1975, hỏi nơi sinh khi hai nơi để đồng hồ khác nhau
         ([ADR-0040](decisions/0040-lui-gio-dong-ho-cho-moi-la-so.md)), PR #128, **CEO duyệt gộp và đưa lên 24/12**
   - [x] Ứng dụng chat chưa gọi cổng `birth-hour-quiz-v2` (CEO xác nhận 23/12); khi làm thì gọi thẳng `POST /api/gio-sinh/tim`
   - [ ] Mục riêng cho nữ mệnh trong bài Bát Tự: soát lời theo sách rồi mới bật
   - [x] **Rà soát trang Tứ Trụ theo sách** (CEO giao 24/12): lịch theo giờ giao tiết, thần sát, vượng suy, cách cục, dụng thần,
         bài luận và năm mục đời sống chỉ còn câu sách có số trang, khớp lá mới hiện, kèm tỉ lệ
         ([báo cáo](design/RA-SOAT-TU-TRU-2026-12-24.md), [ADR-0037](decisions/0037-tu-tru-chi-con-loi-sach-co-so-trang.md)) — nhánh
         `fix/tu-tru-ra-soat-theo-sach`, PR #121 đã gộp + lên máy chủ 24/12 (`01600b1b`)
   - [x] **Hà Lạc lập quẻ đúng sách Xuân Cang** (24/12, đợt hai): mười một cấu trúc mẫu của sách ra đúng; gỡ khỏi trang "mệnh hợp cách", "thời quẻ", "luận giải sâu", "Soi 4 Sách"; mục Lục thân có 36 câu sách (ADR-0037, bổ sung)
   - [x] **Tứ Trụ đợt ba** (24/12): nạp âm, thai nguyên, cung mệnh; chương 13 vào sổ; bảy cổng luận lập lá chung một hàm, tuổi đếm theo sách; vận năm, vận tháng Hà Lạc; bày chỗ «Dự báo theo Tử Bình» nói khác về quý nhân của can Canh (ADR-0037, bổ sung 14–19)
   - [x] **Tứ Trụ đợt bốn** (24/12): mở trang thật bằng tài khoản thử, sửa bảy chỗ đọc thấy (mã máy lộ ra trang, nhãn bốn trụ không nguồn…); mục chọn ngày dựng lại thành lịch ngày chép theo «Chọn việc theo lịch âm» (hoàng đạo, hắc đạo, ngày kỵ tuổi), bỏ điểm số; gỡ máy chọn ngày thứ hai không nguồn, không nơi gọi (ADR-0037, bổ sung 20–24)
   - [x] **Tứ Trụ đợt năm** (24/12): chương 22 «Tính cách» vào sổ (38 câu); so máy vượng nhược và dụng thần với 40 lá sách tự luận (tr. 397–431): trùng 20 trên 30 và 16 trên 40; trang bày cách đọc thứ hai cho chừng một phần ba số lá, in số đo lên trang; sửa điều kiện cách nhuận hạ theo chữ sách.
   - [x] **Tứ Trụ đợt sáu** (24/12): các mục đời sống xét lại theo cách đọc thứ hai (đo 2.000 lá: 37,2% có cách đọc thứ hai, 99,6% trong đó có câu sổ đổi); chương 23 đem ra so (sáu lá mới: vượng nhược trùng 6/6, dụng thần 3/6); chương 20 «Công danh» vào sổ (28 câu, tám lá ví dụ của sách ra đúng câu sách dẫn); chương 17 «Tu hành» để ngoài sổ kèm số đo (báo cáo, mục 2g).
   - [x] **Tứ Trụ đợt bảy** (24/12): bảng điều hầu đo trên 46 lá sách tự luận (hành đầu của bảng trùng sách 26 lá, phép tính điểm 19 lá) và đưa lên ngay dưới dụng thần; ba lá «tuế vận cùng gặp» (tr. 567–568) thành bài kiểm cho đại vận và năm hạn; mục Lục thân bày thêm cách xếp bốn cung của phần «Nhập môn» (báo cáo, mục 2h).
   - [x] **Tứ Trụ đợt tám** (24/12): sửa câu dẫn sai ý sách về đại vận (tr. 284: can và chi cùng tác dụng cả mười năm); mười lăm lá mới của phần «Nhập môn» đem ra đo (dụng thần: phép tính điểm 6, bảng điều hầu 5, nên không đổi dụng thần chính); hai lối đếm tuổi khởi vận; Ngọ–Mùi hoá thổ (báo cáo, mục 2i).
   - [x] **Tứ Trụ đợt chín** (24/12): mục «Mười thần ở từng trụ» (36 câu, tr. 89–96); dụng thần vắng mặt thì lấy bậc thay thế của tr. 99 (chừng 6% số lá); đo trên lá của «Trích Thiên Tủy» (vượng nhược 32/34, dụng thần 33/86); bỏ mười tám khối ẩn không nguồn của bài luận (báo cáo, mục 2j).
   - [x] **Tứ Trụ đợt mười** (24/12): đối chiếu lời luận với «Trích Thiên Tủy», «Dự báo theo Tử Bình», «Tự xem vận mệnh»; trang bày chỗ các sách cùng nói và nói khác theo từng lá; đọc lại trọn trang sau khi gộp, sửa ba lỗi (tỉ lệ 100%, hình của đại vận, bán hợp) (báo cáo, mục 2k).
   - [x] **Tứ Trụ đợt mười một** (24/12): dụng thần có lực hay không (tr. 97, 382); vận và năm bị chữ trong lá chặn (tr. 282); can với chi trong một vận; đọc nốt phần lý của «Trích Thiên Tủy»; đọc trọn hai lá nữ trên trang thật, sửa sáu chỗ; gộp PR #123–#125 (báo cáo, mục 2l).
  - [ ] **Nguyên lý gốc của Tứ Trụ** (24/12, ADR-0042): mục «Vì sao lá này đọc như vậy», bộ đo 386 lời bình vận, tài liệu vòng 8; chờ CEO duyệt gộp. Còn ngỏ: lá yếu, và chọn dụng thần.
   - [ ] Tứ Trụ: mười câu tính cách theo tên dụng thần, chương «Tu hành», việc trang báo «nên đọc hai cách» cho hơn một phần ba số lá — **chờ CEO quyết** (báo cáo, mục 6).
   - [ ] Tám loại câu sách Tứ Trụ để ngoài sổ (sống chết, chê hạnh kiểm, nhiều vợ, bệnh nặng, chức quan xưa, người thân sống chết, sinh trai gái, cha mẹ tái hôn) — **chờ CEO quyết** (báo cáo, mục 6)
   - [ ] "Soi 4 Sách" dựng lại hay bỏ; "mệnh hợp cách" dựng đủ mười tiêu chuẩn; lời 384 hào cho đại vận Hà Lạc — **chờ CEO quyết** (báo cáo, mục 6)
   - [ ] Tứ Trụ, bước kế: máy hợp hôn (trang Gieo Duyên) chưa có nguồn từng dòng; chép câu luận đời sống của «Trích Thiên Tủy» nếu cần; nơi sinh cho cả hai trang Tử Vi, Tứ Trụ (đi cùng ADR-0033); lịch ngày: mười hai trực, hai mươi tám sao, sách Hoàng Tuấn; Hà Lạc: lời 384 hào, vận ngày, máy tật ách
   - [x] Trang "Vũ trụ hiện tại" cho người mới ([ADR-0034](decisions/0034-vu-tru-hien-tai-ba-vong-quay.md)): ba vòng quay thật → bốn trụ →
         mười hai quẻ → từng môn → lúc bạn sinh. Có nút bật tắt vành của tám phái trên cảnh 3D. CEO duyệt gộp 24/12, PR #117
   - [ ] **Nối tri thức vào bài luận Mai Hoa** ([kế hoạch](design/KE-HOACH-NOI-TRI-THUC-2026-12-24.md), [ADR-0043](decisions/0043-mai-hoa-gieo-theo-am-lich.md)):
         - [x] Gieo theo âm lịch, khoá sổ quẻ, chữa «Luận sâu»: PR #133, đã gộp và lên máy chủ 24/12
         - [x] Lời Kinh đủ 64 quẻ, 384 hào; 231 câu sách theo điều kiện; màn hình theo bốn bước của sách; hội đồng gieo quẻ thật: nhánh
               `feat/mai-hoa-cau-sach-theo-dieu-kien` ([ADR-0044](decisions/0044-mai-hoa-cau-sach-theo-dieu-kien.md)), PR #134, đã gộp và lên máy chủ 24/12
         - [x] Soát thế trong bài máy viết; câu về bệnh, sinh nở đăng như mọi câu sách, không kèm lời nhắc y tế (ADR-0044, bổ sung): PR #140, đã gộp và lên máy chủ 25/12; sáu câu nặng nhất cũng hiện thẳng, CEO chốt 25/12 (PR #141, đã lên máy chủ 25/12)
   - [ ] Bảy việc lộ ra khi làm trang ấy (mục "Việc lộ ra" của ADR-0034); việc 1 (tuổi khởi vận) đã xong ở PR #121, việc 7 (trụ tháng theo phút giao tiết) đã sửa ở [ADR-0039](decisions/0039-tru-thang-tru-nam-theo-phut-giao-tiet.md) và PR #121; Kỳ Môn sửa cùng cách ở PR #137, đã lên máy chủ; bàn theo khắc và lùi giờ 1943–1975 cho Kỳ Môn: chờ CEO duyệt gộp
1. [x] Sửa đường dẫn DB chính trên máy chủ (3 → 4 gạch, `docker-compose.prod.yml` dòng 13/106/141) — CEO đồng ý 23/12, [ADR-0027](decisions/0027-kho-chinh-nam-trong-o-luu-ben.md)
2. [ ] Xoay khoá các nhà cung cấp LLM trên máy chủ (sau vá PR #78) — **chờ CEO**
   - [x] Thử bài thật sau PR #105 và sửa các bài trả xu và hội đồng — [ADR-0028](decisions/0028-bai-tra-xu-chi-noi-lai-cau-hop-la.md), PR #108, đã gộp và lên máy chủ 23/12 (`2c6fda4c`)
   - [ ] Các bài Chiếu Đởm còn lại (từng cung, toàn bộ, đại hạn, lưu niên): đổi sang `bien_tap` như bài nội tâm
   - [ ] Hội đồng: nối dữ liệu cho Chiêm tinh, Thần số rồi mới mời lại (Mai Hoa đã nối, ADR-0044)
   - [x] Hội đồng: nhận ra câu hỏi về tiền và về thời điểm ("Bao giờ thì tôi giàu"); câu bản dịch chữ Hán của «Toàn Thư» qua lưới điều kiện rồi mới
         tới sage (ADR-0045) — PR #142, đã gộp và lên máy chủ 26/12; đã đọc một bài sage Tử Vi thật trên máy chủ
   - [x] Hội đồng: dòng đầu bảng mười hai cung từng nói "sao ngoài bảng này là không có" trong khi mục đọc kỹ có câu về sao nhỏ; nay kể tên từng sao
         bảng chịu trách nhiệm và nói riêng về sao nhỏ (`la_cho_sage._bang_tu_vi`, ADR-0045 bổ sung thứ hai) — PR #143
   - [ ] Hội đồng, việc còn lại sau ADR-0045: bảng điều kiện đọc tay cho 167 câu bản dịch chữ Hán (việc của phiên giữ kho câu); bộ lọc câu gán Hóa
         sai (`bien_tap.bo_hoa_la`) còn thưa, đã chuyển cho phiên Tử Vi; một lượt hội đồng đủ nhiều sage
3. [ ] Nhập khoá Resend qua ⚙️ Cài đặt để thư đặt lại mật khẩu tới được người dùng — **CEO làm**
4. [x] (Bỏ, xem ADR-0026) Đăng nhập lại Tailscale trên máy chủ (bước deploy CI qua Tailscale hỏng từ 20/12: "Logged out"; tạm đẩy tay
       bằng SSH công khai) — **chờ CEO**
5. [ ] Dán lại khoá Gemini (sai) + DeepSeek (khoá giữ chỗ) qua ⚙️ Cài đặt — chuỗi soạn rẻ đang chỉ còn MiniMax — **CEO làm**
6. [ ] Gỡ 3 cron Mac đang chạy hụt mỗi đêm (macOS chặn đọc Desktop); dời việc còn cần lên máy chủ — **chờ CEO**
5. [ ] PR sau của đợt tối ưu: một cửa mở DB người dùng; tệp khoá thư viện dựng trên Linux; Dockerfile sắp lại lớp;
       bỏ `sleep 45` trong deploy; dọn 449 MB `oracle_cards` cũ trên ổ máy chủ (chi tiết mục 6 của bản ghi)
6. [ ] Các điểm nhỏ còn lại sau lượt soát cuối (mục 3E bản ghi): đăng nhập sai song song vượt ngưỡng, Kp 2.0 giữ
       chỗ vẫn vào điểm khi NOAA lỗi, lớp chặn thứ hai của auto-sync (nếu còn dùng script đó)
7. [ ] Thiên Kỷ: embed bge-m3 + dịch + dựng sage — **chờ CEO sắp xếp máy**

## 💡 Ý tưởng / để sau
- Tách `api/main.py` (~9.000 dòng) theo nhóm, mỗi PR một nhóm.
- Tính vị trí hành tinh tại chỗ (bỏ 5,5 giây gọi NASA), giữ NASA làm đối chiếu.
- 117 ảnh PNG bộ bài → WebP chất lượng 90 (thử 5 ảnh cho CEO xem trước).

## 🚧 Đang vướng / chờ
- 16 việc chờ CEO quyết — `docs/design/TOI-UU-2026-12-04.md` mục 5.
- Dữ liệu cá nhân còn trong lịch sử git công khai — CEO chọn: chấp nhận / chuyển kho riêng tư / viết lại lịch sử.

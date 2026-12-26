# ADR-0037: Trang Tứ Trụ chỉ còn lời sách có số trang, khớp lá mới hiện, kèm tỉ lệ

- Ngày: 2026-12-24
- Trạng thái: có hiệu lực; CEO duyệt gộp 24/12 ("Duyệt gộp"), PR #121 đã gộp + lên máy chủ 24/12 (`01600b1b`)
  (CEO giao: "rà soát sách vở, thư viện, làm thật kỹ kết quả trang tứ trụ giúp anh nhé.")

## Bối cảnh
Soát trang Tứ Trụ với «Dự đoán theo Tứ trụ» (Thiệu Vĩ Hoa, Trần Viên) thì thấy hai tầng lỗi:

- **Phép tính**: trụ tháng, trụ năm đổi theo ngày giao tiết thay vì giờ (sai 1,64% trụ tháng); tuổi khởi vận lệch ở 63% lá;
  thần sát, vượng suy, cách cục, dụng thần tính bằng luật không trang sách nào ghi.
- **Lời luận**: gần như toàn bộ do máy tự đặt. Có điểm số ("điểm cấu hình", "tổng điểm sức sống"), nhãn phán
  (THUẬN, THỬ THÁCH), thực đơn theo hành, lời đoán về người thân ("cha có thể mất sớm"), và một câu trong ngoặc kép gán cho
  tác giả mà sách không có. Mọi tệp đều ghi nguồn "Thiệu Vĩ Hoa" ở đầu.

Test cũ vẫn xanh vì chúng so máy với chính máy.

## Quyết định
1. **Một cuốn làm chuẩn.** Mọi phép tính và lời luận của trang Tứ Trụ lấy từ «Dự đoán theo Tứ trụ». Sách khác đưa vào sau,
   theo nếp đồng dạng trước, dị biệt bổ sung (ADR-0019).
2. **Sổ câu sách.** Mỗi lời luận là một dòng trong sổ: câu chép nguyên, số trang, điều kiện tính được, và câu "vì sao khớp".
   Không có dòng trong sổ thì trang không nói.
3. **Khớp lá mới hiện.** Câu chỉ hiện khi lá có đúng điều kiện câu ấy nêu.
4. **Kèm tỉ lệ.** Mỗi câu đo trên 3.000 lá mỗi giới; trang ghi "khoảng N% lá số cũng có dấu hiệu này". Câu khớp hơn 35% số
   lá xếp vào mục gập riêng. Câu dùng để chia nhóm (ví dụ chi ngày thuộc nhóm nào) thì không ghi tỉ lệ.
5. **Không điểm, không nhãn phán.** Chỗ cần tóm thì đếm: "khớp 2 câu sách khen, 1 câu sách dặn", và nói rõ đó là phép đếm.
6. **Chỗ sách tự lệch thì ghi sổ** (`CHO_SACH_LECH`), nêu bản in ghi gì, nên đọc là gì, vì sao. Không sửa lặng lẽ.
7. **Năm loại câu để ngoài sổ, chờ CEO quyết**: sống chết, chê hạnh kiểm, nhiều vợ, bệnh nặng, chức quan xưa
   (`so_doi_song.CAU_DE_LAI`). Lý do và ví dụ ở báo cáo, mục 6.
8. **Phần chưa có sổ thì chỉ kê, không luận.** Lục thân giờ chỉ kê sao, cung và vị trí trong lá.

## Test giữ quyết định này
- Chép phép của SÁCH thành phép tính rồi so với máy; chép các lá ví dụ sách tự luận (chín lá ở năm mục đời sống, 39 lá ở
  cách đặc biệt, bảy lá ở phép chấm điểm).
- Mọi câu trong ngoặc «» trên trang phải có trong sổ; đo trên 250–600 lá ngẫu nhiên.
- Mỗi câu phải có tỉ lệ đã đo; không câu nào 0%; đo lại trên mẫu khác phải gần số đã ghi.
- Trang dựng bằng dữ liệu thật của máy (`batTuMau.json`); test Python đòi tệp ấy khớp với máy.

## Hệ quả
- Trang nói ít hơn trước. Lá nào không khớp câu nào của một mục thì mục ấy nói rõ "không có câu nào trong sổ khớp", không lấp chỗ.
- Thêm một câu sách = thêm một dòng sổ + chạy lại `scripts/do_ty_le_so_doi_song.py` + chạy lại `scripts/xuat_mau_giao_dien_bat_tu.py`.
- Các máy khác đọc kết quả hôn nhân (hợp hôn, tình duyên) vẫn chạy: khoá cũ giữ nguyên, chỉ đổi nội dung.
- Khoá `method_id` của năm mục và lục thân lên `_v2`.

## Bổ sung 24/12/2026 (đợt hai): Hà Lạc, "Soi 4 Sách", lục thân
9. **Khối Hà Lạc trên trang Tứ Trụ theo cùng luật.** Phép lập quẻ lấy sách Xuân Cang, «Tám chữ Hà Lạc và quỹ đạo đời người»
   (tr. 29–40) làm chuẩn; mười một cấu trúc làm sẵn của sách là test. Không còn quẻ "dự phòng": sách có phép cho mọi trường hợp,
   thiếu dữ kiện thì máy báo lỗi.
10. **Một hàm tính tuổi cho Hà Lạc** (`engine.ha_lac.tuoi_ha_lac`): năm sinh là tuổi 1, năm tính theo âm lịch (tr. 40, 43). Nơi
    nào cần biết "đang ở đại vận nào" đều gọi hàm này.
11. **Mục chưa đủ nguồn thì gỡ khỏi trang, giữ mã, ghi vào báo cáo**: chấm điểm "mệnh hợp cách" (ba trên mười tiêu chuẩn chưa
    dựng), "thời quẻ", "luận giải sâu", "Soi 4 Sách". Một phép chấm chưa dựng đủ thì không được ra kết luận.
12. **Câu sách nói chuyện giàu, sang** (Hóa công, Nguyên khí) giữ nguyên là lời sách, chỉ hiện khi lá có tín hiệu, và luôn kèm
    tỉ lệ số lá cùng có (ở đây 40–63%).
13. **Lục thân có sổ**: 36 câu của chương 12, 14, 16. Thêm ba loại câu để ngoài sổ: người thân sống chết, sinh trai hay gái,
    cha mẹ tái hôn. Quyết định 8 ở trên ("chỉ kê, không luận") nay chỉ còn đúng với chương 13.

## Bổ sung 24/12/2026 (đợt ba): lấy cung, tổ nghiệp, vận năm, đối chiếu sách
14. **Nạp âm, thai nguyên, cung mệnh** vào lá số (`engine/bat_tu/lay_cung.py`), theo tr. 260–264, 290–292. Bảng nào bản chữ
    máy đọc lộn cột thì chép từ ảnh trang.
15. **Chương 13 vào sổ** (16 câu). Quyết định 8 hết hiệu lực: bốn chương lục thân đều có sổ.
16. **Câu tính được mà ví dụ của chính sách không cho biết chắc cách xét thì để lại**, ghi lý do ngay trong sổ
    (câu «can năm đóng ở tử tuyệt, mộ», tr. 451).
17. **Tuổi không tính ở cổng API.** Cổng dùng tuổi máy đại vận đã tính; lưu niên đếm «năm đang xét trừ năm sinh, theo trụ
    năm» (tr. 652). Các cổng luận lập lá bằng một hàm chung với cổng lập lá.
18. **Vận năm, vận tháng Hà Lạc** theo Xuân Cang tr. 41–46 (`engine/ha_lac/van_nam.py`); trang chỉ bày cấu trúc cho tới khi
    có lời hào đã soát.
19. **Chỗ sách khác nói khác thì bày cạnh, không thay bảng** (`engine/bat_tu/di_biet_sach.py`), đúng nếp ADR-0019. Sách chép
    lại sách làm chuẩn không tính là nguồn độc lập.

## Bổ sung 24/12/2026 (đợt bốn): mở trang thật, lịch ngày theo sách
20. **Mục chọn ngày chỉ còn là lịch chép theo sách, không chấm điểm, không xếp hạng** (`engine/yi_wiki/auspicious_day.py`).
    Nguồn: «Chọn việc theo lịch âm» (Nguyễn Văn Chính hiệu đính): thần của ngày theo tháng âm lịch (tr. 39–40), giờ hoàng đạo
    theo chi ngày (tr. 38), lời về mười hai thần (tr. 36–38), bảng ngày kỵ theo tuổi (tr. 22–23). Điểm số, cờ, trọng số theo
    loại việc, hướng cửa, khu vực sống của bản cũ bỏ hẳn. Lời sách tự dặn về hắc đạo (tr. 37) và nhận xét của Hoàng Tuấn về cả
    phép này (tr. 149) đứng ngay dưới bảng: trang không nhân danh sách để khuyên làm hay kiêng việc gì.
21. **Bảng của sách chép nguyên vào test, kể cả dòng in sai.** Máy tính bốn ngày kỵ bằng quy luật đọc ra từ bảng; test so với
    60 dòng chép từ sách và chỉ cho lệch đúng một dòng (tuổi Ất Tỵ, sách in sai chi), trang ghi rõ chỗ ấy.
22. **Máy chấm điểm không nguồn, không nơi gọi thì gỡ** (`engine/bat_tu/auspicious_event.py`, cổng
    `/api/bat-tu/auspicious-event`, cổng `/api/yi-wiki/auspicious-intents`), theo nếp ADR-0032.
23. **Chữ hiện trên trang không được chứa mã máy**; nhãn bốn trụ lấy từ sách (tr. 149, tr. 454), không tự đặt khoảng tuổi.
    Có test giao diện giữ.
24. **Nơi sinh chưa dùng ở cả hai trang Tử Vi và Tứ Trụ; không sửa riêng một trang.** Chờ quyết định ở ADR-0033.

## Bổ sung 24/12/2026 (đợt năm): chương Tính cách, 40 lá sách tự luận

25. **Bốn mươi lá sách tự luận (tr. 397–431) là mốc ngoài mã cho vượng nhược và dụng thần** (`engine/bat_tu/vi_du_dung_than.py`,
    `tests/test_bat_tu_vi_du_chon_dung_than.py`). Máy không buộc phải trùng hết: sách có hai lối (tính điểm theo bảng, luận bằng
    lời) và hai lối ấy tự lệch nhau. Bài kiểm buộc ba điều: con số trang in ra đúng bằng số đo; lá lệch thì trang phải có cách
    đọc thứ hai hoặc lời dè dặt; số trùng đổi thì bài kiểm đỏ.

26. **Lá mà sách tự đọc hai cách thì trang bày cả hai, không chốt một** (`dung_than.cach_doc_thu_hai`). Bốn loại: phe mình được
    40–55% số độ («khoảng giữa»; mốc 55% là mốc máy đặt, chỗ dựa là 9 trên 9 lá từ 55% trở lên đều trùng); kém mốc 40% chưa tới
    hai điểm; lá máy xét là cách đặc biệt; lá mà can ngày hợp hoá đổi hành (loại này mới có lời dè dặt, chưa có cách đọc thứ hai).
    Cách đọc thứ nhất vẫn là lối tính điểm, vì mốc 40% là chữ của sách (tr. 352).

27. **Chữ «nhiều» của điều kiện cách chuyên vượng đếm theo địa chi** (tr. 373): có cục hoá, hoặc từ ba chi cùng hành. Mốc ba chi là
    mốc máy đặt; lá mẫu không có cục của sách có bốn chi cùng hành (tr. 372).

28. **Không siết điều kiện của sách bằng suy luận riêng khi lá mẫu của sách không theo.** Hai điều kiện em định thêm cho cách hoá
    khí đều bị lá mẫu tr. 375 bác, đã trả lại.

29. **Câu sách mà điều kiện là một kết luận máy chưa chắc thì để ngoài sổ, ghi số đo làm lý do** (mười câu tính cách theo tên dụng
    thần, tr. 581). Câu có hai vế trái nghĩa thì mỗi vế một dòng sổ, mỗi vế một tỉ lệ.

30. **Lá có cách đọc thứ hai thì mọi mục đời sống xét lại theo cách ấy** (`engine/bat_tu/doc_hai.py`). Không có phép mới: dựng
    lại lá với kết luận vượng nhược kia rồi gọi lại đúng các hàm cũ. Sổ ghi câu nào chỉ khớp theo cách thứ nhất, câu nào khớp
    thêm; Sự nghiệp và Lưu niên bày thêm nghề, phương, lời xét năm theo cách thứ hai. Lời «vì sao khớp» của câu khớp thêm phải
    nói «coi là», không nói như kết quả phép chấm điểm.

31. **Chương 23 là mốc thứ hai cho vượng nhược và dụng thần** (`VI_DU_CHUONG_23`, sáu lá mới; bốn lá kia đã nằm trong bảng 40 lá).
    Số đo (6 trên 6 về vượng nhược, 3 trên 6 về dụng thần) in trong lời đối chiếu của trang, có bài kiểm giữ.

32. **Điều kiện của một câu đọc theo lá ví dụ sách tự dẫn câu ấy** (chương 20 «Công danh», 28 câu, tám lá ví dụ tr. 549–556).
    Hai nơi trong sách in một câu theo hai nghĩa trái nhau (tr. 548 «học tốt», tr. 551 «sợ đi học») thì chép câu có lá ví dụ đi
    kèm và ghi chỗ kia ra trang.

33. **Số đo là căn cứ để nói sách nói quá.** Chương 17 «Tu hành» gắn «mệnh đi tu» vào dấu hiệu 5–17% số lá có; cả chương để ngoài
    sổ, ghi trong `CAU_DE_LAI["di_tu"]` kèm số đo, chờ CEO quyết.

34. **Bảng điều hầu đứng ngang với hai cách đọc, không còn là «tham khảo»** (`KET_QUA_DIEU_HAU`, `dung_than.dieu_hau.loi_o_la`).
    Căn cứ là số đo trên 46 lá sách tự luận: hành đầu của bảng trùng sách 26 lá, phép tính điểm 19 lá (xem 38: mẫu mới đảo chiều). Dụng thần chính của trang
    chưa đổi (tác giả không rõ nguồn của bảng, mẫu nhỏ); việc đổi hay không chờ CEO quyết.

35. **Lá ví dụ có ghi đại vận và năm là mốc ngoài mã cho đại vận và sổ «năm hạn»** (ba lá «tuế vận cùng gặp», tr. 567–568). Lá
    sách tự lệch với bốn trụ nó in thì máy theo bốn trụ, và có bài kiểm ghi rõ lý do để không ai sửa máy cho khớp câu lệch.

36. **Hai phần của bộ sách nói khác nhau thì bày cả hai** (bốn cung: phần chính tr. 454, phần nhập môn tr. 149). Câu xếp lá vào
    mệnh giàu, nghèo và câu đoán tai hoạ cho một năm cụ thể để ngoài sổ (`CAU_DE_LAI`: `giau_ngheo`, `tai_hoa_theo_nam`).

37. **Câu dẫn phải là kết luận của tác giả, không phải thuyết tác giả nêu ra để bác** (24/12, đợt tám). Tr. 284: trang dẫn «thiên can
    quản năm năm đầu, địa chi quản năm năm sau», tác giả kết ngược lại: «Thiên can, địa chi của đại vận tác dụng trong mười năm».
    So chữ với trang sách không bắt được lỗi này; phải đọc hết đoạn chứa câu.

38. **Số đo so hai phép phải thử lại trên lá chưa từng dùng** (`VI_DU_CHUONG_13`). Trên mười lăm lá mới, bảng điều hầu trùng sách 5
    lá, phép tính điểm 6 lá, ngược chiều với 26 và 19 của mẫu trước. Bỏ câu nói bảng điều hầu đi cùng sách nhiều hơn; đề nghị không đổi
    dụng thần chính. Phép «bốn điều» (tr. 70–71) đo không hơn phép tính điểm nên không dựng vào máy.

39. **Tuổi khởi vận giữ lối đếm trọn giờ (tr. 277), nói thêm khi lối đếm cả hai đầu (tr. 120) ra số khác** (`dem_ca_hai_dau`,
    `KET_QUA_KHOI_VAN`): 55 lá sách in tuổi, trọn giờ trùng 37, hai đầu trùng 48.

40. **Ngọ hợp Mùi hoá thổ** (tr. 55, 253). Bảng lục hợp của lưu niên và của phép tính độ có bài kiểm buộc giống nhau.

41. **Nhóm sách nêu không có trong lá thì lấy bậc thay thế của tr. 99** (`dung_than._thay_the_nhap_mon`, bảng tr. 108, giảng ở tr. 102–106).
    Khi ấy bỏ dòng vận tốt, vận xấu của câu gốc và suy hỉ, kỵ theo tr. 382. Bảng không kê trường hợp của lá thì trang nói máy theo dòng nào.

42. **Mốc đo phải có lá của nhà khác** (`vi_du_trich_thien_tuy.py`: 86 lá có dụng thần, 34 lá có vượng nhược). Số đo in lên trang và có bài
    kiểm giữ. Một phép sửa phải không làm kém đi trên cả hai nhà mới được nhận.

43. **Khối nào không hiện ra cho khách thì không nằm trong bài luận.** Bỏ mười tám khối ẩn, xoá năm tệp mã; bài kiểm so đúng tập khoá.

44. **Sổ câu theo một sách làm chuẩn; sách khác bày ở chỗ nói khác, xét trên từng lá** (`di_biet_sach.py`, theo ADR-0019). Mỗi mục có câu, trang
    của cả hai bên và kết quả trên lá ấy nếu theo sách kia; máy không phân xử. Phần cùng nói chỉ nhận khi có hai nguồn viết độc lập.

45. **Câu nhiều vế thì tỉ lệ là của vế lá ấy thuộc** (`Luat.ve`, bảng `TY_LE_VE`), không phải số gộp của cả câu.

46. **Quan hệ giữa hai chi chỉ xét bằng một hàm** (`luu_nien._branch_interaction`, `tam_hop_voi_la`), dùng cho cả đại vận lẫn lưu niên. Bán hợp phải
    có chi giữa của cục (tr. 67, 255).

47. **Dụng thần chọn xong thì kê nó có lực hay không** (`suc_dung_than.py`, tr. 97, 382): độ, thấu, gốc, sinh, khắc, hợp xung. Không đặt mốc, không
    chấm điểm vì sách không cho mốc. Phép chọn dụng thần giữ nguyên: chỗ lệch với «Trích Thiên Tủy» là hai nhà chọn khác nhau.

48. **Vận và năm tốt, xấu phải xét có bị chữ trong lá chặn không** (`luu_nien.chu_bi_chan`, tr. 282); trong một vận xét can với chi (tr. 123, «Trích
    Thiên Tủy» tr. 197–198). Hai mục dùng chung một hàm.

49. **Sách tự nói hai, ba cách thì bày đủ các chỗ** (sửa mục 37). Đại vận: tr. 284, tr. 281 và tr. 382 của cùng cuốn nói khác nhau; trang theo tr. 284
    vì ở đó tác giả nói đã kiểm nghiệm. Trước khi viết «sách không theo» phải tìm ý ấy trong cả cuốn.

50. **Câu cùng nói, nói khác chọn theo giới của lá**; thêm hai thế «thương quan gặp quan», «quan sát hỗn tạp» và chỉ hiện khi hai sách cho kết quả khác nhau.

51. **Hai câu hôn nhân nữ xét đủ điều kiện (27/12).** «Quan, sát vượng làm dụng thần» (tr. 466): quan sát phải là nhóm nhiều độ nhất của lá,
    vì cách hiểu này khớp các lá sách tự gọi tên (tr. 402, 420 «vượng»; tr. 418 «không vượng»); tỉ lệ từ 36,8% còn 2,1% số lá nữ.
    «1 kỉ 2 giáp… 1 quý 2 mậu» (tr. 478): can đứng một phải là can ngày, theo lá tr. 415, 618, 620 «hai quan tranh hợp nhật chủ».

## Việc để lại
Xem báo cáo [RA-SOAT-TU-TRU-2026-12-24](../design/RA-SOAT-TU-TRU-2026-12-24.md), mục 6 và 7.

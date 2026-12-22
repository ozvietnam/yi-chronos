# Đối chiếu bảng điều văn Thiết Bản với hai máy Google đọc ảnh quét

**Ngày:** 2026-12-23 · **Người làm:** Claude (phiên đọc sách đêm 22/12) · **Trạng thái:** báo cáo lần đầu, **kết luận đã bị thay**.

> **Đính chính (23/12, sau khi soi kỹ).** Bản báo cáo này kết luận "bảng sai quãng một phần mười, do chép sai chữ". Kết luận ấy **sai
> về cả con số lẫn nguyên nhân**. Phép so ở dưới chỉ hỏi "câu này có nằm đâu đó gần đấy không" mà không hỏi "câu này có đúng **số** không",
> nên không thấy lỗi lớn nhất: 3.259 số mang câu của số khác. Bảng đã được đánh lại số theo vị trí in và sửa chữ; số liệu đúng, cách làm và
> bằng chứng ở [ADR-0013](../decisions/0013-thiet-ban-so-dieu-theo-vi-tri-in.md). Các bảng dưới đây giữ lại làm hồ sơ của lần đo đầu, đừng trích làm kết luận.

## Vì sao làm

Bảng điều văn (`tabular_verses`, 18.767 dòng) là bảng tra của máy Thiết Bản: máy tính ra số điều, rồi tra bảng lấy câu chữ
Hán. Bảng dựng hồi tháng 6 bằng máy tách trang MinerU ghép với mô hình đọc ảnh chạy tại chỗ. Đêm 22/12 hai máy Google
(Document AI và Vision) đọc lại cả hai cuốn từ ảnh quét, độc lập với lần dựng bảng. Có ba bản đọc cùng một trang thì
biết được bảng đúng tới đâu.

## Cách làm

`scripts/doi_chieu_dieu_van.py` (chỉ mở kho ở chế độ đọc). Với từng điều, lấy riêng chữ Hán rồi tìm trong chữ mỗi máy:
có nguyên văn thì là «khớp»; không có thì tìm dòng gần nhất (lệch không quá hai chữ). Dòng của máy thường dính số thứ tự
hoặc số tuổi viết bằng chữ Hán, nên trình trượt một cửa sổ dài xấp xỉ điều ấy trên dòng.

## Kết quả

### Bộ `thiet-ban-than-so` («铁板神数», 588 trang ảnh, 12.009 điều)

| Kết quả | Số điều | Phần |
|---|---:|---:|
| Cả hai máy có nguyên văn (ba bản như nhau) | 7834 | 65.7% |
| Một máy có nguyên văn, máy kia đọc khác | 1493 | 12.5% |
| Hai máy cùng đọc ra một dòng khác bảng (bảng có thể chép sai) | 1440 | 12.1% |
| Ba bản ba kiểu | 487 | 4.1% |
| Chỉ một máy có dòng gần giống | 147 | 1.2% |
| Không máy nào có dòng gần giống | 531 | 4.5% |

Tổng 11932 điều đem so (bỏ 77 điều dưới bốn chữ).

### Bộ `thiet-ban-than-so-tujie` («图解铁板神数», 347 trang ảnh, 6.758 điều)

| Kết quả | Số điều | Phần |
|---|---:|---:|
| Cả hai máy có nguyên văn (ba bản như nhau) | 5919 | 88.6% |
| Một máy có nguyên văn, máy kia đọc khác | 406 | 6.1% |
| Hai máy cùng đọc ra một dòng khác bảng (bảng có thể chép sai) | 250 | 3.7% |
| Ba bản ba kiểu | 87 | 1.3% |
| Chỉ một máy có dòng gần giống | 7 | 0.1% |
| Không máy nào có dòng gần giống | 9 | 0.1% |

Tổng 6678 điều đem so (bỏ 80 điều dưới bốn chữ).

## Soát bằng mắt trên ảnh quét

Hai máy cùng đọc khác bảng chưa chắc bảng sai, nên em mở ảnh trang sách.

**Bốn điều chọn có chủ ý** (trang 107 và 455 của «铁板神数»): cả bốn điều bảng chép sai, hai máy đúng.

| Điều | Bảng trong kho | Ảnh quét in |
|---|---|---|
| 子集 1004 | 苦雨连宵，行人**为难** | 苦雨连宵行人**泥滑** (lời giải thích đầu tiên, "lấy nhầm hai chữ của dòng trên", là sai: đây là chữ của bản số hoá, chép đè hồi tháng 6) |
| 子集 1006 | 家室亨通，心安意稳 | 家室亨通心安**而**意稳 |
| 申集 9711 | 眉尖开扬，事得施张闺中祥 | …闺中**吉**祥 |
| 申集 9715 | 吉庆双临妻妾**全**生子 | 吉庆双临妻妾**仝**生子 |

**Mười sáu điều lấy ngẫu nhiên** (hạt giống 20261223, trong 1.440 điều hai máy cùng khác bảng): cắt đúng dòng ấy trên ảnh
150 dpi theo toạ độ khối chữ của Document AI, xếp thành một tấm, đọc từng dòng.

| Kết luận | Số điều | Ví dụ (bảng → ảnh in) |
|---|---:|---|
| Bảng chép sai (thiếu, thừa hoặc sai chữ), hai máy đúng | 13 | 风暖鸟**儿**碎 → 风暖鸟**声**碎 · 慎固**卦**守 → 慎固**封**守 · 萱花已落三年泣血**二三** → 萱花已落三年泣血 (bảng dính số tuổi in bên lề) · 父母故于马年方合 → 父母故于马年**羊年**方合 |
| Bảng đổi chữ dị thể về chữ thường (cùng một từ) | 2 | 夫妻**同**辛卯 → 夫妻**仝**辛卯 |
| Bảng đúng, cả hai máy cùng sai | 1 | 父母**仝**属羊: hai máy đọc 仝 thành 全 |

Tức là trong nhóm «hai máy cùng khác bảng», khoảng tám phần mười là lỗi thật của bảng. Áp tỉ lệ ấy cho 1.440 điều thì
bảng «铁板神数» có chừng 1.100–1.200 điều chép sai, quãng một phần mười số điều. Đây là ước lượng từ 16 mẫu, chưa phải số
đếm. Bảng «图解» sạch hơn hẳn (88,6% ba bản như nhau, 250 điều hai máy cùng khác).

## Những điều chưa chắc

- **Chữ 仝, 同, 全:** bản in dùng 仝 (dị thể của 同). Máy đọc khi ra 仝, khi ra 全; bảng khi giữ 仝, khi đổi thành 同 hoặc
  全. Nhóm này phải xem ảnh từng điều, không sửa hàng loạt được.
- **Phồn thể và giản thể** (bảng «图解»): một phần 250 điều chỉ khác dạng chữ (殞 và 殒, 贈 và 赠, 轡 và 辔). Máy chưa có
  bảng đổi phồn – giản nên chưa tách riêng nhóm này; trong 15 điều đầu liệt kê dưới đây có 6 điều thuộc loại ấy.
- **«Không máy nào có dòng gần giống»** (531 và 9 điều): điều ấy có thể nằm ở trang hai máy đọc hỏng, hoặc bảng chép sai
  quá hai chữ. Chưa xem.
- **«Một máy có nguyên văn»** (1.493 và 406 điều): bảng đứng về phía đa số, coi là đúng cho tới khi có bằng chứng khác.
- Trang bảng của «铁板神数» là loại khó với máy đọc (ba cột: số thứ tự, số tuổi, câu): mức hai máy khớp nhau theo chữ
  chỉ 0,83 trên trang, phần lớn do thứ tự đọc cột và các số tuổi chữ nhỏ.

## Đã làm gì sau báo cáo này

CEO cho sửa (23/12). Bảng «铁板神数» đã đánh lại số và sửa chữ bằng một gói có sao lưu, trả lại được: [ADR-0013](../decisions/0013-thiet-ban-so-dieu-theo-vi-tri-in.md). Bảng «图解» đánh số tốt,
còn chừng 120 câu dính chữ của ô bên cạnh, chưa sửa.

## Chạy lại

```bash
.venv/bin/python3 scripts/doi_chieu_dieu_van.py --bo thiet-ban-than-so \
  --tho data/yi_publishing/doc_gg/thiet-ban-than-so-gg/tho \
  --ra data/yi_publishing/doc_gg/thiet-ban-than-so-gg/doi_chieu_dieu_van.json --bao-cao <tệp.md>
```

Danh sách đầy đủ (kèm cách đọc của từng máy và trang ảnh) nằm ngoài git:
`data/yi_publishing/doc_gg/thiet-ban-than-so-gg/doi_chieu_dieu_van.json` và
`data/yi_publishing/doc_gg/tu-jie-tie-ban-shen-shu/doi_chieu_dieu_van.json`.

## Bốn mươi điều đầu của mỗi bộ (bảng → hai máy cùng đọc)

### `thiet-ban-than-so`

- 子集 1004: 苦雨连宵，行人为难。 → 苦雨连宵行人泥滑 (trang 107, lệch 2 chữ)
- 子集 1021: 乾元用九，动而有成。 → 乾元月九动而有成 (trang 107, lệch 1 chữ)
- 子集 1022: 能刚断而往事，决不类流俗。 → 能刚断而任事决不类流俗 (trang 107, lệch 1 chữ)
- 子集 1023: 无端生非，破财难免。 → 无端忽生非破财难免 (trang 108, lệch 1 chữ)
- 子集 1035: 拖泥带水，征途崎岖。 → 拖泥带水挣过崎岖 (trang 108, lệch 2 chữ)
- 子集 1039: 平安年吉，人乐尧天。 → 平安叶吉人乐尧天 (trang 108, lệch 1 chữ)
- 子集 1042: 功名成就，国学名香。 → 功名成就国学姓名香 (trang 108, lệch 1 chữ)
- 子集 1046: 命带大凶，妄想无本全利难。 → 命带大凶妄想无本全利之 (trang 108, lệch 1 chữ)
- 子集 1052: 蛟龙困于渊，未可再施为。 → 蛟龙尚困于渊未可施为 (trang 109, lệch 2 chữ)
- 子集 1053: 数有一子送老。 → 数有一子以送老 (trang 109, lệch 1 chữ)
- 子集 1054: 流年运不通，冷落晚风来。 → 流年运不通冷落晚来 (trang 109, lệch 1 chữ)
- 子集 1061: 一字君记卜之曰守 → 一字君记卜之日守 (trang 109, lệch 1 chữ)
- 子集 1067: 绛帐橘泉名列客，不是儒林即杏林。 → 绛帐橘泉名利客不是儒林即杏林 (trang 109, lệch 1 chữ)
- 子集 1068: 乌围于樊笼神虽旺而不喜 → 乌囿于樊笼神虽旺而不喜 (trang 109, lệch 1 chữ)
- 子集 1070: 高山流水，幸有佳音。 → 高山流水幸有音 (trang 109, lệch 1 chữ)
- 子集 1072: 流年至此，事顺安吉。 → 流年至此须顺安吉 (trang 109, lệch 1 chữ)
- 子集 1074: 言公接踵图图之叹释 → 言公接踵囹圄之叹释 (trang 110, lệch 2 chữ)
- 子集 1079: 湘江游遍，衣食仅足。 → 湘江游偏衣食仅足 (trang 110, lệch 1 chữ)
- 子集 1084: 风钦通神人共仰，伏遇提携与成家。 → 风钦通神人共仰伏遇提携与起家 (trang 110, lệch 1 chữ)
- 子集 1085: 清间薄利与微名，做个都市卖卜人。 → 清间薄利与微名做个都城卖卜人 (trang 110, lệch 1 chữ)
- 子集 1095: 吉人偕同行，牵引无颠陷。 → 吉人同行牵引无颠陷 (trang 110, lệch 1 chữ)
-  1096: 言公接踵图圖之叹释 → 言公接踵囹圄之叹释 (trang 110, lệch 2 chữ)
- 子集 1114: 斯年四个宇，自在安乐。 → 斯年四个字自在安乐 (trang 111, lệch 1 chữ)
- 子集 1146: 为人多性良，一生无大患。 → 为人性良一生无大患 (trang 112, lệch 1 chữ)
-  1159: 福美玉无瑕玷晴天细雨飞 → 美玉无瑕玷晴天细雨飞 (trang 113, lệch 1 chữ)
-  1160: 南楼花影度栏杆，寂寞柴门夜色寒。 → 南楼花影度栏杆寂柴门夜色寒 (trang 113, lệch 1 chữ)
- 子集 1161: 托祖宗庇护，甘心守法律。 → 托祖宗庇护甘心守法 (trang 113, lệch 1 chữ)
- 子集 1167: 花发上林，锦乡夺目。 → 花发上林锦绣夺目 (trang 113, lệch 1 chữ)
- 子集 1174: 尘封宝镜，晦滞之中应有份。 → 尘封宝镜晦滞之中有分 (trang 113, lệch 2 chữ)
-  1177: 花发上林锦绣夺目七八 → 花发上林锦绣夺目 (trang 113, lệch 2 chữ)
- 子集 1181: 福兮祸所倚，祸兮福所伏。 → 福兮祸所基祸兮福所依 (trang 114, lệch 2 chữ)
- 子集 1187: 扫净风烟光会见，无名带励栋梁材。 → 扫净风烟光会见无名带砺栋梁材 (trang 114, lệch 1 chữ)
- 子集 1201: 春水乐流，付之往事。 → 春水东流付之往事 (trang 115, lệch 1 chữ)
- 子集 1212: 一生维绍福且隆，安然享福保其终。 → 一生维绍祖业隆安然享福保其终 (trang 115, lệch 2 chữ)
- 子集 1214: 南山松柏，岁寒之赠。 → 南山松柏有岁寒之 (trang 115, lệch 2 chữ)
- 子集 1217: 赤兔黑鸟，室家有忌。 → 赤兔黑乌室家有忌 (trang 115, lệch 1 chữ)
- 子集 1226: 福自天来事，为求而自合。 → 福自天来事不求而自合 (trang 115, lệch 1 chữ)
- 子集 1234: 辛苦经商，途中遇雨贵人扶。 → 辛苦经商途中遇雨有贵人扶 (trang 116, lệch 1 chữ)
- 子集 1238: 兄在东，弟在西。 → 兄在东时弟在西 (trang 116, lệch 1 chữ)
- 子集 1241: 月照楼台，怡时行乐。 → 月照楼台及时行乐 (trang 116, lệch 1 chữ)

(Còn 1400 điều nữa trong tệp kết quả.)

### `thiet-ban-than-so-tujie`

- 子集 1061: 一字君记卜之日守。 → 一字君记卜之曰守 (trang 121, lệch 1 chữ)
- 子集 1074: 言公接踵迟，图圖之叹惜。 → 言公接踵迟囹圄之叹惜 (trang 121, lệch 2 chữ)
- 子集 1109: 六十有七，不觉文星殞矣。 → 六十有七不觉文星殒矣 (trang 122, lệch 1 chữ)
- 子集 1214: 南山松柏，岁寒之贈。 → 南山松柏岁寒之赠 (trang 124, lệch 1 chữ)
- 子集 1229: 临风回首，揽轡三叹。 → 临风回首揽辔三叹 (trang 272, lệch 1 chữ)
- 子集 1286: 涸泽鮒鱼，涵咏升斗之水。 → 涸泽鲋鱼涵咏升斗之水 (trang 125, lệch 1 chữ)
- 子集 1298: 狼犯一生，名利无成。 → 狼狈一生名利无成 (trang 126, lệch 1 chữ)
- 子集 1306: 山风转过，尚有岐途。 → 山风转过尚有歧途 (trang 126, lệch 1 chữ)
- 子集 1359: 庭前芳草正萎萎，一夜风霜花色萎 → 庭前芳草正萋萋一夜风霜花色萎 (trang 128, lệch 2 chữ)
- 子集 1368: 深山大泽有伏蛇，吩附行人心仔细。 → 深山大泽有伏蛇吩咐行人心仔细 (trang 128, lệch 1 chữ)
- 子集 1389: 人事纷纷，鹊噪鸦呜。 → 人事纷纷鹊噪鸦鸣 (trang 129, lệch 1 chữ)
- 子集 1400: 长途躑躅，朝入燕来暮入秦。 → 长途踯躅朝入燕来暮入秦 (trang 129, lệch 1 chữ)
- 子集 1439: 舟在中流，帆枪顺风转悠悠。 → 舟在中流帆桅顺风转悠悠 (trang 130, lệch 1 chữ)
- 子集 1446: 海   马首载轡，驰骤千里。 → 马首载辔驰骤千里 (trang 131, lệch 2 chữ)
- 子集 1448: 金明月转东楼，朱衣暗点头。 → 明月转东楼朱衣暗点头 (trang 131, lệch 1 chữ)
- 子集 1450: 财  千里暮云路，迢迢莫问津。 → 千里暮云路迢迢莫问津 (trang 131, lệch 1 chữ)
- 子集 1516: 杨花扑面，三年泣血守亲韩。 → 杨花扑面三年泣血守亲帏 (trang 133, lệch 1 chữ)
- 子集 1552: 兄弟三人，数当尽责。 → 兄弟三人数当尽贵 (trang 277, lệch 1 chữ)
- 子集 1613: 阴螃不分，晚有景色。 → 阴蛴不分晚有景色 (trang 136, lệch 1 chữ)
- 子集 1642: 鱼化为龙，庆去相从。 → 鱼化为龙庆云相从 (trang 137, lệch 1 chữ)
- 子集 1665: 简在宸衷，抉命钰部。 → 简在宸衷抉命铨部 (trang 138, lệch 1 chữ)
- 子集 1671: 数难回头，实定一钰。 → 数难回头实定一铨 (trang 138, lệch 1 chữ)
- 子集 1683: 君子不锁，握有钰曹。 → 君子不锁握有铨曹 (trang 138, lệch 1 chữ)
- 子集 1685: 己知其足，自然无辱。 → 已知其足自然无辱 (trang 138, lệch 1 chữ)
- 子集 1698: 阴极一阳，天道还转。                     美 → 阴极一阳天道还转 (trang 139, lệch 1 chữ)
- 子集 1828: 官居桌司，不能高抬。 → 官居臬司不能高抬 (trang 141, lệch 1 chữ)
- 子集 1956: 秋天月色，上下清光。                     心 → 秋天月色上下清光 (trang 145, lệch 1 chữ)
- 丑集 2041: 守旧吉，动区。 → 守旧吉妄动 (trang 147, lệch 2 chữ)
- 丑集 2042: 思鮒得鲂，未知所愿。 → 思鲋得鲂未知所愿 (trang 147, lệch 1 chữ)
- 丑集 2064: 徽   云行雨施，品物流行。 → 云行雨施品物流行 (trang 148, lệch 1 chữ)
- 丑集 2067: 建   田翁乃积丰稔岁，不枉春犁带雨耕。 → 田翁乃积丰稔岁不枉春犁带雨耕 (trang 148, lệch 1 chữ)
- 丑集 2070: 静   小宋应熊，二子当先。 → 小宋应熊二子当先 (trang 148, lệch 1 chữ)
- 丑集 2079: 以    久居芝兰室，而不知其香。 → 久居芝兰室而不知其香 (trang 148, lệch 1 chữ)
- 丑集 2126: 江    母先故于水年，父生于金年方合。 → 母先故于水年父生于金年方合 (trang 149, lệch 1 chữ)
- 丑集 2130: 河  大生两口，任君详之。 → 大生两口任君详之 (trang 149, lệch 1 chữ)
- 丑集 2140: 品    再任黄堂，数皆前定。 → 再任黄堂数皆前定 (trang 149, lệch 1 chữ)
- 丑集 2159: 陟蛄兴嗟，趋庭之训。 → 陟岵兴嗟趋庭之训 (trang 150, lệch 1 chữ)
- 丑集 2208: 新   南山爽气欲投衿，怪鬼持戈正逐人。 → 南山爽气欲投衿怪鬼持戈正逐人 (trang 151, lệch 1 chữ)
- 丑集 2216: 惆帐多逆风，操辑费着力。 → 惆怅多逆风操辑费着力 (trang 151, lệch 1 chữ)
- 丑集 2221: 梦  行人不知，马失其足。 → 行人不知马失其足 (trang 151, lệch 1 chữ)

(Còn 210 điều nữa trong tệp kết quả.)

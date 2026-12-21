# Hướng dẫn dịch lại từ chữ Hán — «Hoàng Cực Kinh Thế Thư Kim Thuyết», các chương nêu nguyên lý

> Dùng cho người (hoặc máy) dịch các tệp `pNNNN.han.json` trong
> `data/yi_publishing/dich_lai/hoang-cuc-kinh-the-kim-thuyet-thuong/`. Quyết định nền: [ADR-0006](../decisions/0006-dich-lai-tu-chu-han-chuong-nguyen-ly.md).

## Sách này là gì

Nguyên tác là thiên «Quan Vật Nội Thiên» của Thiệu Ung (Thiệu Tử, Khang Tiết, đời Tống). Mỗi tiết gồm: lời Thiệu Tử
(cổ văn), lời các nhà chú xưa (Thiệu Bá Ôn, Hoàng Kỳ, Vương Thực, Lưu Tư Tổ; có khi dẫn Chu Tử), và lời người soạn hiện
đại (bạch thoại). Bản quét có sai chữ lẻ tẻ. Bản Việt cũ do máy dịch từng dòng, sai ở chính các câu nêu nguyên lý;
lần này dịch lại theo đoạn, từ chữ Hán.

## Việc phải làm với mỗi trang

1. Đọc `pNNNN.han.json`: `{"trang": N, "doan": [{"loai": "...", "zh": "..."}]}`.
2. Viết `pNNNN.vi.json`: `{"may": "<tên máy hoặc người dịch>", "doan": ["bản dịch đoạn 1", "bản dịch đoạn 2"], "ngo_quet": []}`.
   Số phần tử của `"doan"` phải **đúng bằng** số đoạn trong tệp chữ Hán, cùng thứ tự.
3. Dịch theo thứ tự trang để giữ mạch (câu bị cắt ngang trang đã được nối sẵn về trang trước).
4. Sau mỗi 5–7 trang, chạy lệnh kiểm ở cuối tệp này và sửa mọi dòng cờ.

Trong chuỗi JSON: dùng ngoặc kép cong “ ” cho lời dẫn và « » cho tên sách; **không** dùng ngoặc kép thẳng `"` bên trong
bản dịch. Thơ, kệ: mỗi câu một dòng, ngăn bằng `\n`.

## Luật dịch

1. **Đủ và sát.** Không thêm, không bớt, không tóm tắt, không gộp hay tách đoạn.
2. **Không có lời người dịch.** Không chú thích, không bình luận, không mở ngoặc giải thích thêm. Ngoặc đơn có sẵn
   trong nguyên văn (lời người soạn chua vào) thì dịch nguyên trong ngoặc.
3. **Không sót chữ Hán** trong bản dịch, trừ khi nguyên văn đang bàn về chính một chữ; khi đó ghi âm Hán–Việt, kèm
   chữ Hán trong ngoặc đơn.
4. **Hai giọng văn.** Cổ văn (lời Thiệu Tử, lời các nhà chú, thơ, câu dẫn kinh điển): câu Việt rõ nghĩa, gọn, trang
   trọng; thuật ngữ cốt lõi giữ âm Hán–Việt theo bảng dưới. Bạch thoại (lời người soạn): dịch tự nhiên, dùng từ thường
   ngày khi có; không chồng từ Hán–Việt hiếm.
5. **Xưng hô.** 我 / 吾 trong lời Thiệu Tử = «ta». Nói về Thiệu Tử, các nhà chú, người xưa: «ông». Tuyệt đối không
   dùng «tao», «mày», «hắn», «nó» cho người.
6. **Bản quét sai chữ.** Chữ nào rõ ràng quét nhầm thì dịch theo chữ đúng và ghi vào `"ngo_quet"` dạng
   `"đoạn N: X→Y"`. Không chắc thì dịch theo chữ đang có và cũng ghi vào `"ngo_quet"` kèm dấu hỏi.
7. **Loại đoạn.** `de_muc`: «第十二章 …» → «Chương 12. …», «第十四节 …» → «Tiết 14. …» (phần chữ sau số tiết là mấy
   chữ mở đầu tiết, dịch khớp với câu đầu của tiết). `hinh`: tên hình hoặc bảng → «Hình 1-1. …». `bang`: bảng HTML →
   dịch chữ trong ô, viết mỗi hàng một dòng, các ô ngăn bằng ` | `, bỏ thẻ HTML. `doan`: đoạn văn thường.

## Hư từ và cấu trúc hay bị dịch sai (đã gặp thật)

| Chữ Hán | Dịch đúng | Lỗi đã gặp |
|---|---|---|
| 乌 / 恶 / 安 / 焉 mở câu hỏi (乌足以…哉) | «sao, làm sao … được» | «con quạ», «ghét» |
| 按：… mở đoạn | «Xét: …» (người soạn nêu ý mình, thường là chỗ không đồng tình) | «Theo lời … tiên sinh» |
| 未若 / 不若 | «chưa bằng / không bằng» | «không gì bằng», «không như vậy» |
| 莫若 / 莫过于 | «không gì bằng / không gì hơn» | |
| 过此以往 | «qua đây trở đi» | «về trước» |
| 灵于万物 | «linh hơn muôn vật» (nhạy, sáng hơn) | «linh thiêng» |
| 损益 | «thêm bớt» | tên người «Tôn Ích» |
| 一 làm động từ (能一万物之形 / 之情) | «gom về một, thâu làm một» | «chứa đựng» |
| 所以谓之 X 者 | «cái sở dĩ gọi là X» / «sở dĩ gọi là X, là vì…» | «cho nên» |
| 万人之用 | «dụng của muôn người» | «người phàm» |
| 害道 | «hại đạo» | «hại đạo đức» |
| 诚明 (Trung Dung) | «thành và minh» | «chân minh» |
| 真知 / 至明 | «chân tri» / «chí minh» | «chân triết», «cực minh» |
| 格物致知 | «cách vật trí tri» | «nghiên cứu sự vật và chí tri» |
| 十六位 | «mười sáu ngôi» | «mười sáu chiều» |
| 自我出 | «từ ta mà ra» | «tự vi xuất» |
| 首先 | «trước hết» | «Phật tử» |
| 非复人间 | «chẳng còn là cõi người» | «không còn là chuyện hoang đường» |

Động từ 观 dịch là «xem»: 以物观物 «lấy vật xem vật», 以我观物 «lấy cái ta xem vật», 以一心观万心 «lấy một tâm xem
muôn tâm». Chỉ khi là tên thiên, tên phép thì viết «quan vật», «phản quan». Đừng chèn chữ «quan vật» vào chỗ động từ.

## Quy ước đã chốt khi soát 71 trang (21/12)

Những chỗ dưới đây ba người dịch đã làm lệch nhau hoặc gộp nghĩa; sau khi soát đã thống nhất, lần dịch sau giữ đúng.

| Chữ Hán | Bản Việt | Ghi chú |
|---|---|---|
| 性之走 · 情之飞 · 形之草 · 体之木 (X之走) | «loài chạy thuộc tính» · «loài bay thuộc tình»… | X là ô phân loại, chữ sau là loài |
| 走之性 · 飞之情 (走之X) | «tính của loài chạy» · «tình của loài bay»… | Ngược chiều với hàng trên; đừng gộp hai dạng làm một |
| 一一之物 · 一十之物 … 兆物之物 | «vật một-một» · «vật một-mười» … «vật đáng triệu vật» | 有一物之物 = «vật đáng một vật» |
| 一一之飞 · 一一之士 | «loài bay một-một» · «sĩ một-một» | Cùng khuôn với hàng trên ở chương 2 và chương 12 |
| 日日之物 · 日月之物 | «vật nhật-nhật» · «vật nhật-nguyệt» | |
| 能分一物 | «chỉ được chia phần trong một vật» | Không phải «chia được một vật» |
| 善色 · 善声 | «giỏi về sắc» · «giỏi về thanh» | Không phải «thiện với» |
| 兆 · 亿 | «triệu» · «ức» | Giữ bậc số của sách, không quy đổi |
| 尽人欲 | «dứt hết dục của người» | Không phải «thỏa hết» |
| 明四目，达四聪 | «sáng mắt bốn phương, thông tai bốn phương» | |
| 凿 (nói về lối giải thích) | «khiên cưỡng» | Không phải «đục» |
| 蔡氏 đứng trơ, mạch không cho biết là ai | «họ Thái» | Không tự điền tên |

**Câu về chữ mệnh (tr.114).** 「所以谓之命者，处理性者也」: ba nhà chú xưa trong sách (Thiệu Bá Ôn, Vương Thực,
Lưu Tư Tổ) ngắt 处 | 理性, «mệnh là cái đặt để lý và tính»; người soạn hiện đại ngắt 处理 | 性, «xử lý tính». Lời
Thiệu Tử dịch theo các nhà chú xưa, có kèm chữ 处 trong ngoặc; đoạn của người soạn dịch đúng theo cách ông ấy đọc.
Gặp chỗ các lớp chú đọc khác nhau thì giữ cả hai như vậy, không san cho giống nhau.

**Soát sau khi dịch.** Cổng máy chỉ bắt lỗi hình thức. Lỗi nghĩa (gộp «X之走» với «走之X», đại từ trỏ nhầm, bản quét
sai chữ) chỉ lộ ra khi đọc đối chiếu chữ Hán: người dịch tự soát, rồi một lượt người khác chỉ ghi chỗ ngờ. Mọi chỗ
sửa ghi vào `_soat.jsonl` (trang, đoạn, cũ, mới, vì sao, ai).

## Bảng tên

Thiệu Ung 邵雍 · Thiệu Tử 邵子 · Khang Tiết 康节 · Thiệu Bá Ôn 邵伯温 / 邵氏伯温 / 伯温 · Hoàng Kỳ 黄畿 / 黄氏畿 ·
Vương Thực 王植 / 王氏植 · Lưu Tư Tổ 刘斯祖 / 刘氏斯祖 · Chu Tử 朱子 · Chu Hy 朱熹 · Trình Tử 程子 · Trình Hạo 程颢 ·
Trình Di 程颐 · Chu Đôn Di 周敦颐 (Chu Liêm Khê 周濂溪) · Trương Tái 张载 · Khổng Tử 孔子 · Trọng Ni 仲尼 · Mạnh Tử 孟子 ·
Lão Tử 老子 · Trang Tử 庄子 · Tuân Tử 荀子 · Tử Trương 子张 · Phục Hy 伏羲 · Văn Vương 文王 · Chu Công 周公 · Nghiêu 尧 ·
Thuấn 舜 · Vũ 禹 · Thang 汤 · Kiệt 桀 · Trụ 纣 · Vương Mãng 王莽 · Quý Trát 季札 · Sư Khoáng 师旷 · Trâu Diễn 邹衍 ·
Bào Đinh 庖丁 · Hàn Dũ 韩愈 · Lý Cao 李翱 · Phú Bật 富弼 · Lã Công Trứ 吕公著 · Trương Thương Anh 张商英 ·
Tư Mã Quang 司马光 · Tư Mã Thiên 司马迁 · Đổng Trọng Thư 董仲舒 · Dương Hùng 扬雄 · Vương Bật 王弼 · Trần Đoàn 陈抟 ·
Trương Hành Thành 张行成 · Thái Nguyên Định 蔡元定 · Vương Quốc Duy 王国维 · Vương Dương Minh 王阳明 · Đỗ Mục 杜牧 ·
Hồng Quân 洪钧 · Itō Hirobumi (Y Đằng Bác Văn) 伊藤博文.
Chiến Quốc 战国 · «A Phòng Cung Phú» 阿房宫赋 · «Hệ Từ» 系辞 · «Thuyết Quái» 说卦 · «Trung Dung» 中庸 · «Xuân Thu» 春秋.

Dạng «王氏», «刘氏», «黄氏» đứng một mình: viết đủ họ tên người đang được nói tới theo mạch văn (ở tiết bàn về thơ từ,
«王氏» là Vương Quốc Duy; ở chỗ kể chuyện «cách trúc» là Vương Dương Minh; còn lại thường là Vương Thực).
Tên ngoài bảng: phiên âm Hán–Việt chuẩn. Tên quẻ: Càn, Khôn, Truân, Mông… theo âm Hán–Việt thông dụng.

## Bảng thuật ngữ

| Chữ Hán | Bản Việt |
|---|---|
| 皇极经世 · 观物内篇 · 观物外篇 | Hoàng Cực Kinh Thế · Quan Vật Nội Thiên · Quan Vật Ngoại Thiên |
| 元会运世 | Nguyên, Hội, Vận, Thế |
| 万物 · 天地 · 天下 · 圣人 · 君子 · 众人 | muôn vật · trời đất · thiên hạ · thánh nhân · quân tử · người thường |
| 理 · 性 · 命 · 情 · 道 · 心 | lý · tính · mệnh · tình · đạo · tâm |
| 体 · 用 · 变 · 化 · 感 · 应 | thể · dụng · biến · hóa · cảm · ứng |
| 性情形体 | tính, tình, hình, thể |
| 走飞草木 | loài chạy, loài bay, cỏ, cây |
| 声色气味 · 耳目口鼻 | thanh, sắc, khí, vị · tai, mắt, miệng, mũi |
| 日月星辰 · 水火土石 | nhật, nguyệt, tinh, thần · thủy, hỏa, thổ, thạch |
| 暑寒昼夜 · 雨风露雷 | nóng, lạnh, ngày, đêm · mưa, gió, sương, sấm |
| 太阳 太阴 少阳 少阴 · 太刚 太柔 少刚 少柔 | Thái Dương, Thái Âm, Thiếu Dương, Thiếu Âm · Thái Cương, Thái Nhu, Thiếu Cương, Thiếu Nhu |
| 皇帝王伯 · 易书诗春秋 | Hoàng, Đế, Vương, Bá · Dịch, Thư, Thi, Xuân Thu |
| 道德功力 · 化教劝率 | đạo, đức, công, lực · hóa, giáo, khuyến, suất |
| 士农工商 · 仁礼义智 | sĩ, nông, công, thương · nhân, lễ, nghĩa, trí |
| 先天 · 后天 · 太极 · 两仪 · 四象 · 八卦 | Tiên Thiên · Hậu Thiên · Thái Cực · Lưỡng Nghi · Tứ Tượng · Bát Quái |
| 反观 · 以物观物 | phản quan · lấy vật xem vật |
| 妄知 · 妄言 | biết bừa · nói bừa |

## Lệnh kiểm (chạy từ gốc kho)

```
.venv/bin/python3 scripts/dich_lai_tu_chu_han.py hoang-cuc-kinh-the-kim-thuyet-thuong \
    --ra data/yi_publishing/dich_lai/hoang-cuc-kinh-the-kim-thuyet-thuong --ghep --trang <a>-<b>
```

Lệnh in từng trang còn cờ: lệch số đoạn, JSON hỏng, còn chữ Hán ngoài ngoặc, nghi có lời người dịch, xưng hô sai
giọng, thiếu tên riêng theo bảng, độ dài lệch. Sửa tới khi lệnh báo `0 trang còn cờ hoặc thiếu`. Cờ «thiếu tên» có
thể là báo nhầm khi nguyên văn dùng chữ ấy không phải làm tên (ví dụ 春秋 là «xuân thu» chỉ mùa): khi đó giữ bản dịch
đúng và nêu trong báo cáo.

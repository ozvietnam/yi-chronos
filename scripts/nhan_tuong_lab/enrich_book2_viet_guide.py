#!/usr/bin/env python3
"""Bổ sung phần Dẫn đọc & Dịch ý tiếng Việt, Từ điển 4 cột, Lưu ý đọc phản biện cổ văn
và Gợi ý tự quán sát thực tế cho trọn bộ 6 chương của ấn phẩm #2:
`data/restored_books/nhan-tuong-ma-y-toan-bien-thai-thanh/content.md`.

Nguyên tắc:
- Giữ nguyên 100% mọi đoạn trích nguyên văn chữ Hán cổ bản để đối chiếu học thuật.
- Chạy lặp lại không nhân đôi nội dung (idempotent qua kiểm tra đề mục đã chèn).
- Sạch 100% mã máy và giữ nghiêm thứ bậc `Hình < Khí < Thần < Tâm`.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOOK2_MD = ROOT / "data" / "restored_books" / "nhan-tuong-ma-y-toan-bien-thai-thanh" / "content.md"

CH_ENRICHMENTS: dict[str, tuple[str, str]] = {
    "## Chương 1 · Ma Y Thần Tướng — Tương Thuyết & Thập Quan (Toàn văn cổ bản)": (
        """### Dẫn đọc & Dịch ý tiếng Việt
**Mạch chính của chương:** Bản *Tương Thuyết* mở đầu nhấn mạnh quy tắc đọc con người từ tổng thể tới chi tiết: trước hết quan sát khung vóc và thần khí (*cốt cách*, *ngũ hành*), sau mới xét Tam Đình (thượng – trung – hạ đình), Ngũ Nhạc (trán, cằm, mũi, hai gò má) và Ngũ Quan (mày, mắt, tai, mũi, miệng). Tác giả răn người học không được nịnh thời hay kết luận vội.

**Tóm lược mười phép quán sát (*Thập Quan*):**

1. **Uy nghi (一取威儀):** Phong thái trầm tĩnh, có sức nặng tự nhiên — không chỉ ở ánh mắt mà còn từ dáng đứng, sự đĩnh đạc.
2. **Tinh thần (二看精神):** Ví như con thuyền lớn vững giữa sóng, lâu ngồi vẫn sáng tỏ; mắt và sắc diện trong sáng, nhìn lâu không mệt mỏi.
3. **Thanh trọc (三取清濁):** Phân biệt vẻ sáng suốt, rành mạch (*thanh*) với vẻ nặng nề, rối đục (*trọc*); cổ văn ghi rõ người dù đậm đà nhưng có thần vẫn vững chãi.
4. **Đầu tròn (四看头圆):** Quan sát độ cân đối của phần đầu và vầng trán như một tham chiếu vóc dáng truyền thống.
5. **Ngũ Nhạc & Tam Đình (五看五岳三停):** Trán (Nam Nhạc), cằm (Bắc Nhạc), mũi (Trung Nhạc), hai gò má (Đông – Tây Nhạc) hướng về nhau; ba phần trên – giữa – dưới khuôn mặt hài hòa.
6. **Ngũ Quan (六取五官):** Gọi tên năm bộ phận mang ý nghĩa biểu tượng: lông mày (*Bảo Thọ quan*), mắt (*Giám Sát quan*), tai (*Thải Thính quan*), mũi (*Thẩm Biện quan*), miệng (*Xuất Nạp quan*).
7. **Lục Phủ & các phần sau (ở Chương 3 bản đầy đủ):** Chuyển dần từ diện mạo sang lưng, vai, tay chân, giọng nói và *tâm điền*.

**Lưu ý đọc phản biện cổ văn:** Những câu ví von động vật (*mắt rắn, mắt gà, mũi ưng...*) và gắn liền phúc họa hay yểu thọ là lối tu từ của xã hội phong kiến xưa. Độc giả hiện đại chỉ tham khảo cách phân vùng quan sát, tuyệt đối không lấy ngoại hình để đánh giá đạo đức hay phân biệt đối xử với bất kỳ ai.""",
        """| 骨肉 / 骨格 | 整體架構 | Cốt cách | Khung dáng tổng thể và sự vững vàng khi đứng ngồi. |
| 三停 | 上中下三部 | Tam đình | Ba phần cân đối trên khuôn mặt (trán – mũi – cằm). |
| 五岳 | 額顴鼻頷 | Ngũ nhạc | Năm điểm nổi tạo nhịp bố cục: trán, hai gò má, mũi, cằm. |
| 五官 | 眉眼耳鼻口 | Ngũ quan | Năm cơ quan cảm nhận chính được cổ học nhân hóa thành tên gọi. |
**Gợi ý tự quán sát thực tế:** Khi giao tiếp hay tự soi gương, thử chú ý xem hơi thở, tư thế vai và ánh mắt của mình lúc thư thả khác lúc căng thẳng ra sao — yếu tố thần thái luôn dễ nhận biết và dễ rèn hơn đường nét tĩnh.""",
    ),
    "## Chương 2 · Ma Y Thần Tướng — Ngũ Pháp & Luận Khí Sắc 24 tiết khí": (
        """### Dẫn đọc & Dịch ý tiếng Việt
**Mạch chính của chương:** *Ngũ Pháp* (năm phép chọn lọc cốt lõi) rút gọn cả pho sách dài về đúng bốn trục quan sát sống động: **ánh mắt** (để chọn bạn đồng hành và nhìn sự tỉnh táo), **mũi** (tham chiếu sự đầy đặn, ổn định), **thần** (sức bền tinh thần), và **giọng nói** (độ sáng rõ, vang gọn). Nguyên văn thẳng thừng chê lối thầy tướng chỉ soi vụn từng tai, mũi, ngón chân là *tầm thường* (*dung tướng sĩ*).

**Dịch ý *Luận Khí Sắc* & 24 tiết khí:**

- **Định luật biến đổi theo mùa:** Trời đất có 24 tiết khí trong năm thì sắc diện con người cũng đổi theo 24 nhịp nhỏ (khoảng nửa tháng một lần, chuyển rõ lúc giao tiết).
- **Điều kiện quan sát chuẩn:** Cổ nhân dặn *khí sắc khó xét nhất*, phải nhìn vào buổi sáng sớm thanh tĩnh, khi không mệt say, không bị ánh đèn màu chi phối. Sắc thật nằm ẩn nhẹ dưới da chứ không phải vết rám hay ánh phản chiếu bên ngoài.
- **Nhịp màu theo mùa (tính ẩm mượt làm chuẩn):** Xuân thiên xanh dịu, Hạ thiên hồng nhuận, Thu thiên trắng sáng, Đông thiên trầm sâu, bốn tháng cuối mùa thiên vàng ấm. Dù màu nào, hễ **nhuận trạch** (có độ ẩm, tươi tắn) được coi là thuận; **khô xạm** (*khô tiêu*) biểu thị mệt mỏi hoặc mất cân bằng.
- **Thần đứng trên Sắc:** Hai câu chốt rất sâu sắc: *“Sắc dù đẹp mà thần suy thì sắc cũng rỗng; sắc tạm kém mà thần vượng thì chẳng thể hại người.”*

**Lưu ý đọc phản biện cổ văn:** Bài vè *Thiết Tướng Ca* và các mục gắn màu da với *ngục tụng, bệnh nặng hay tử vong* chỉ phản ánh y học và tâm lý truyền miệng thời cổ. Trong đời sống hiện đại, sắc da xanh xao, đỏ bừng hay vàng sạm trước hết liên quan tới ánh sáng môi trường, giấc ngủ, dinh dưỡng hoặc cần gặp bác sĩ chuyên khoa — không phải điềm báo vận hạn.""",
        """| 五法 | 擇交問貴神聲 | Ngũ pháp | Năm trọng tâm rút gọn về ánh mắt, thần thái và giọng nói. |
| 氣色 | 皮內潤澤之象 | Khí sắc | Độ tươi nhuận hay mệt mỏi thoáng qua trên bề mặt da theo sinh hoạt. |
| 潤澤 / 乾焦 | 滋潤與暗啞 | Nhuận trạch / Khô tiêu | Tương phản giữa làn da đủ nước, nghỉ ngơi với vẻ khô sạm do mệt. |
| 交節 | 半月氣變 | Giao tiết | Khoảng chuyển nhịp giữa hai tiết khí (khoảng 15 ngày/lần). |
**Gợi ý tự quán sát thực tế:** Trong 7 ngày tới, ghi lại ánh mắt và sắc diện của bản thân mỗi sáng sau giấc ngủ 7–8 tiếng so với hôm thức khuya để tự kiểm chứng xem nhịp sinh hoạt ảnh hưởng tới thần sắc mạnh tới đâu.""",
    ),
    "## Chương 3 · Thần Tướng Toàn Biên — Quyển thủ (Tương Thuyết đối chiếu)": (
        """### Dẫn đọc & Dịch ý tiếng Việt
**Mạch chính của chương:** *Thần Tướng Toàn Biên* (bản tổng hợp đời Minh) giữ lại và chú giải kỹ hơn mạch văn *Ma Y*, giúp đối chiếu hai truyền bản trước 1912. Điểm nổi bật của chương này là mở rộng **thân tướng** sang tư thế ngực lưng – tay chân (**mục 7–8**) và đặc biệt đề cao **tâm điền cùng giọng nói từ đan điền** (**mục 9**).

**Những ý đáng đọc nhất trong bản đối chiếu:**

- **Lục Phủ (天府 – 人府 – 地府):** Chia khuôn mặt thành ba vùng rộng (trên, giữa, dưới) để xét sự nâng đỡ tổng thể thay vì chấm từng nét rời.
- **Lưng vai & tay chân (mục 7–8):** Nhấn mạnh tư thế ngay ngắn, cân đối, vai mở và bàn tay hài hòa — đọc dưới góc nhìn hiện đại tương ứng với thói quen vận động và sự tự tin.
- **Tâm điền đi trước diện mạo (mục 9):** Nguyên văn ghi rõ câu kinh điển *“Chưa xem hình mạo, trước xem tâm điền; có tướng không tâm thì tướng theo tâm mà mất, có tâm không tướng thì tướng theo tâm mà sinh.”* Sách dẫn điển tích Bùi Độ trả ngọc đai, Tống Giao cứu kiến để minh họa rằng lòng tốt và hành vi ngay thẳng chuyển hóa ấn tượng ngoại hình.
- **Giọng nói từ đan điền:** Phân biệt hơi thở sâu, vững, âm lượng rõ ràng (*xuất ư đan điền*) với giọng nông, gấp gáp, nói đứt hơi (*xuất ư thiệt đoan*).

**Lưu ý đọc phản biện cổ văn:** Các ví dụ gán nghề nghiệp (*nông phu, đồ tể, tôi tớ*) hay số năm *“mười năm quý lộc”* là sản phẩm của trật tự đẳng cấp phong kiến cũ, hoàn toàn không còn giá trị trong xã hội bình đẳng hôm nay.""",
        """### Từ điển 4 cột
| Thuật ngữ gốc | Bình giải cổ | Hán Việt / Thuật ngữ | Giải nghĩa hiện đại |
|---|---|---|---|
| 心田 | 內心善惡修養 | Tâm điền | Đời sống nội tâm, động cơ và nếp ứng xử nhân ái lâu dài. |
| 丹田 | 臍下深氣之源 | Đan điền | Cách lấy hơi sâu bằng cơ hoành giúp giọng nói vững và rõ. |
| 六府 | 天人地三區 | Lục phủ | Ba vùng cấu trúc hai bên mặt: trên (trán), giữa (má), dưới (hàm). |
| 舌端 | 淺浮急促之聲 | Thiệt đoan | Lối nói vội ở đầu lưỡi, thiếu nhịp thở và độ lắng. |

**Gợi ý tự quán sát thực tế:** Thử đọc to một đoạn văn ngắn bằng hai cách — nói nhanh bằng hơi cổ họng so với hạ vai, lấy hơi sâu từ bụng — để cảm nhận sự khác biệt rõ rệt về độ tin cậy và bình tĩnh của giọng nói.""",
    ),
    "## Chương 4 · Thần Tướng Toàn Biên — Quyển 1 (Ngũ Hình Trần Đồ Nam & Tâm ở trước Hình)": (
        """### Dẫn đọc & Dịch ý tiếng Việt
**Mạch chính của chương:** Quyển 1 đi từ nhập môn **Ngũ Hình** (*Kim – Mộc – Thủy – Hỏa – Thổ*, tương truyền từ Trần Đồ Nam) sang triết lý cốt lõi về **Tâm – Thần – Khí**. Nếu Chương 1–3 mô tả các bộ phận bên ngoài, thì Quyển 1 kéo toàn bộ lý thuyết quay trở lại gốc rễ bên trong con người.

**Bốn mạch tư tưởng chính:**

1. **Ngũ Hình như ẩn dụ khí chất:** *Kim* tượng trưng cho sự vuông vắn, cương nghị; *Mộc* vươn thẳng, bền bỉ; *Thủy* tròn đầy, linh hoạt; *Hỏa* sắc bén, nhiệt huyết; *Thổ* dày dặn, vững chãi. Cổ nhân cũng nhấn mạnh sự pha trộn hài hòa (*tương sinh*) quan trọng hơn khuôn mẫu thuần túy.
2. **Dẫn lại điển tích Tử Vũ & Trần Bình:** Câu *“Lấy mạo xem người, bỏ sót Tử Vũ”* (*以貌觀人，失之子羽*) nhắc rằng ngay từ thời Khổng Tử đã cảnh giác với việc đánh giá năng lực qua ngoại hình.
3. **Tâm là soái của thân (*心者身之帥*):** Nguyên văn dẫn câu *“Hữu tâm vô tướng, tướng trục tâm sinh; hữu tướng vô tâm, tướng trục tâm diệt”* — khẳng định nếp nghĩ, kỷ luật và lòng chân thành mới dẫn dắt phong thái.
4. **Dầu và ngọn đèn (*油若竭兮燈焰熄*):** Khí lực (giấc ngủ, sức khỏe, sự thư thái) giống như dầu; thần thái (tập trung, sáng suốt) giống như ngọn lửa. Khí cạn thì thần tán — nối trực tiếp sang dưỡng sinh Đông Y.

**Lưu ý đọc phản biện cổ văn:** Cách phân loại Ngũ Hình mang tính biểu tượng văn hóa để gợi hình, không phải phân loại y sinh hay công cụ gán nhãn tính cách cố định cho một cá nhân.""",
        """| 以貌失人 | 孔子戒看表象 | Dĩ mạo thất nhân | Cảnh báo kinh điển về sai lầm khi đánh giá người qua vẻ ngoài. |
| 心帥 | 心為一身主宰 | Tâm soái | Tâm ý và kỷ luật làm chủ hành vi lẫn phong thái bên ngoài. |
| 油盡燈熄 | 氣盡神散 | Du tận đăng tức | Phép ví von giữa thể lực dự trữ (dầu) và sự minh mẫn (ngọn đèn). |
**Gợi ý tự quán sát thực tế:** Mỗi khi gặp người mới, thử ghi nhận ba hành vi cụ thể của họ (giữ lời, lắng nghe, cách xử lý tình huống khó) trước khi để ấn tượng bề ngoài quyết định sự tin tưởng.""",
    ),
    "## Chương 5 · Thần Tướng Toàn Biên — Quyển 2 (Ngũ Quan Tổng Luận)": (
        """### Dẫn đọc & Dịch ý tiếng Việt
**Mạch chính của chương:** Quyển 2 chuyên bàn về **năm cơ quan cảm nhận** (*Ngũ Quan*): tai (*Thải Thính quan* — nghe và tiếp nhận thông tin), lông mày (*Bảo Thọ quan* — khung bảo vệ ánh mắt và biểu cảm), mắt (*Giám Sát quan* — quan sát và tự chủ), mũi (*Thẩm Biện quan* — cân đối trục giữa khuôn mặt), và miệng (*Xuất Nạp quan* — ăn nói và giao tiếp).

**Ý nghĩa tổng thể:**

- Văn bản mở đầu bằng câu *“Mày gọn, mũi ngay, tai rõ ràng”* — nhấn mạnh **sự hài hòa, cân đối và sáng sủa** chứ không đòi đường nét cực đoan.
- Sách dẫn chéo nhiều cổ bản (*Đại Thống Phú*, *Hứa Phụ*, *Thái Thanh Thần Giám*) để chỉ ra rằng cùng một bộ phận vẫn có nhiều quan điểm khác nhau giữa các trường phái, không có công thức tuyệt đối.
- Các phép đo khoảng cách (như *mắt dài*, *tai cao ngang mày*) phản ánh thị hiếu thẩm mỹ cổ đại hơn là tiêu chuẩn đo đạc sinh học.

**Lưu ý đọc phản biện cổ văn:** Những đoạn gán một đặc điểm tai/mũi/miệng cho *hại cha mẹ, mất gia sản* hay *giàu sang trăm phần trăm* bị loại bỏ khỏi giá trị ứng dụng hiện đại. Đọc chương này với tâm thế tư liệu lịch sử và lưu ý rằng hình ảnh khuôn mặt luôn thay đổi mạnh theo góc chụp và cự ly máy ảnh.""",
        """### Từ điển 4 cột
| Thuật ngữ gốc | Bình giải cổ | Hán Việt / Thuật ngữ | Giải nghĩa hiện đại |
|---|---|---|---|
| 采聽官 | 耳納聲音訊息 | Thải thính quan | Tên cổ của tai, biểu trưng cho năng lực lắng nghe. |
| 保壽官 | 眉護雙目神氣 | Bảo thọ quan | Tên cổ của lông mày, tạo khung biểu cảm phía trên mắt. |
| 監察官 | 眼察內外虛實 | Giám sát quan | Tên cổ của mắt, phản ánh độ tập trung và tỉnh táo. |
| 審辨官 / 出納官 | 鼻與口之協調 | Thẩm biện / Xuất nạp | Tên cổ của mũi và miệng — giữ nhịp trung tâm khuôn mặt và lời nói. |

**Gợi ý tự quán sát thực tế:** Trong giao tiếp trực diện, lắng nghe trọn câu trước khi đáp (*Thải thính*) và nói gọn, rõ ý (*Xuất nạp*) mang lại hiệu quả thực tế lớn gấp nhiều lần bất kỳ phân tích hình nét nào.""",
    ),
    "## Chương 6 · Thái Thanh Thần Giám — Bài tựa & Quyển 1 (Khí hòa thần định)": (
        """### Dẫn đọc & Dịch ý tiếng Việt
**Mạch chính của chương:** Tác phẩm đời Tống *Thái Thanh Thần Giám* được biên tập theo tinh thần hệ thống hóa các lưu phái trước đó (*Hứa Phụ, Viên Thiên Cương, Đào Ẩn Cư, Lý Thuần Phong*). Bài tựa thú nhận thẳng thắn rằng cổ thư nói *“khi giống khi khác, lắm chỗ rối rắm”*, và mục tiêu của sách là tìm sợi chỉ xuyên suốt: **Hình – Tính – Tâm**.

**Ba điểm sáng triết học của Quyển 1:**

1. **Lớp vỏ và chiều sâu (*肉隱骨中，色隱神中，神隱眸*):** Cốt lõi tinh thần nằm sâu dần từ thịt → xương → dáng vóc, từ sắc diện → thần thái → ánh mắt điềm đạm. Câu tiếp theo cảnh báo: *“Dễ mừng dễ giận là cạn; dễ kiêu dễ mãn là phù; thần không định thì cả đời hay lo âu.”*
2. **Đại đạo vốn không tướng cố định:** Đoạn thơ khẳng định *“Đại đạo vô hình cố vô tướng”*, khuyên người đọc *“chuyển điều ác về điều thiện”* và giữ tâm bình an. Đây là cầu nối chặt chẽ nhất giữa Nhân Tướng cổ điển với tinh thần tự tu dưỡng.
3. **Ẩn dụ dầu và đèn (*神氣若油，人若灯*):** Phần *Thần Bí Luận* nhắc lại quy luật sinh lý giản dị — ban đêm tâm yên nghỉ sâu (*dạ túc tịch tịch*), ban ngày mắt sáng tỉnh táo (*nhật cư tinh tinh*). Khi ngồi lâu vẫn giữ được vẻ điềm tĩnh tự nhiên thì khí lực vững bền.

**Lưu ý đọc phản biện cổ văn (đặc biệt quan trọng ở chương này):** Phần cuối chương (*Hựu Ca*, *Tương Pháp Diệu Quyết*, *Thần Bí Luận*) giữ nguyên văn bản lịch sử đời Tống nên chứa nhiều **định kiến giới phong kiến nặng nề** (gán phụ nữ với giọng nói, dáng tóc hay nốt ruồi thành lời nguyền *“khắc phu”*, *“yểu thọ”*, *“chết dữ”*, *“đói chết”*) và mê tín định mệnh. Những câu ấy được giữ nguyên **chỉ để lưu trữ kiểm chứng văn bản học**, và bị **phản bác dứt khoát** bởi khoa học hiện đại, đạo đức nhân quyền cũng như chính câu mở đầu *“đại đạo vô tướng, người có thể chuyển thiện”* trong cùng tác phẩm.""",
        """### Từ điển 4 cột
| Thuật ngữ gốc | Bình giải cổ | Hán Việt / Thuật ngữ | Giải nghĩa hiện đại |
|---|---|---|---|
| 氣和神定 | 氣息平穩神專 | Khí hòa thần định | Hơi thở đều và tâm trí an ổn, không nóng nảy hay dao động. |
| 神隱眸 | 精神內藏眼神 | Thần ẩn mâu | Độ tập trung lắng sâu trong ánh mắt tự nhiên, không gườm gắt. |
| 淺薄輕浮 | 易怒易驕不穩 | Thiển bạc khinh phù | Trạng thái dễ kích động, bốc đồng hoặc tự mãn thiếu kiểm soát. |
| 寂寂 / 惺惺 | 夜靜而晝明 | Tịch tịch / Tinh tinh | Quy luật nghỉ sâu ban đêm và tỉnh táo ban ngày. |

**Gợi ý tự quán sát thực tế:** Rèn thói quen nghỉ một nhịp 3 giây khi nảy sinh bực bội hay tự đắc — giữ nhịp *khí hòa thần định* giúp hành xử sáng suốt hơn hẳn bất kỳ mẹo đoán tướng nào.""",
    ),
}

MARKER = "### Dẫn đọc & Dịch ý tiếng Việt"


def enrich() -> bool:
    raw = BOOK2_MD.read_text(encoding="utf-8")
    if MARKER in raw:
        print("SKIP: Book #2 already enriched with Vietnamese reading guides.")
        return False

    updated = raw
    for heading, (top_guide, bottom_addon) in CH_ENRICHMENTS.items():
        if heading not in updated:
            raise ValueError(f"Không tìm thấy đề mục: {heading}")
        updated = updated.replace(heading, f"{heading}\n\n{top_guide}\n", 1)

        # Chèn bảng bổ sung (hoặc từ điển mới) ngay trước đề mục chương tiếp theo hoặc cuối tài liệu
        start = updated.index(heading)
        next_ch = updated.find("\n## Chương ", start + len(heading))
        block_end = len(updated) if next_ch == -1 else next_ch
        block = updated[start:block_end]

        if "### Từ điển 4 cột" in bottom_addon:
            # Chương chưa có bảng từ điển -> chèn ngay trước "**Giới hạn nhận thức:**" hoặc cuối chương
            ins_anchor = "\n**Giới hạn nhận thức:**"
            if ins_anchor in block:
                pos = block.index(ins_anchor)
                new_block = block[:pos].rstrip() + "\n\n" + bottom_addon + "\n\n" + block[pos:].lstrip("\n")
            else:
                new_block = block.rstrip() + "\n\n" + bottom_addon + "\n"
        else:
            # Chương đã có bảng từ điển -> nối các dòng từ điển mới + dòng gợi ý tự quán sát
            dict_rows, _, tip = bottom_addon.partition("\n**")
            tip_line = "**" + tip
            if "### Từ điển 4 cột" in block:
                # Tìm dòng cuối của bảng từ điển (bắt đầu bằng |)
                lines = block.splitlines()
                last_tbl = max(i for i, ln in enumerate(lines) if ln.startswith("|"))
                new_lines = lines[: last_tbl + 1] + dict_rows.splitlines() + [""] + [tip_line] + lines[last_tbl + 1 :]
                new_block = "\n".join(new_lines).rstrip() + "\n"
            else:
                new_block = block.rstrip() + "\n\n" + bottom_addon + "\n"

        updated = updated[:start] + new_block + updated[block_end:]

    BOOK2_MD.write_text(updated.rstrip() + "\n", encoding="utf-8")
    print(f"OK enriched {BOOK2_MD.name}: {len(raw)} -> {len(updated)} chars")
    return True


if __name__ == "__main__":
    enrich()

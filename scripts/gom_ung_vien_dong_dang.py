"""Gom câu ỨNG VIÊN cho phần "các sách gặp nhau" (ADR-0019), để người đọc duyệt rồi mới thêm vào `data/tu_vi/dong_dang.json`.

Bắt theo chữ sai chừng một phần tư (đo 23/12: "không phải là dấu hiệu xung khắc" vẫn bị bắt), nên kết quả ở đây KHÔNG được
đưa thẳng cho khách. Chạy: PYTHONPATH=. python scripts/gom_ung_vien_dong_dang.py 60   (60 lá ngẫu nhiên; chỉ in câu chưa có trong bảng)
"""
from __future__ import annotations

import asyncio
import random
import re
import sys
from datetime import datetime, timedelta

from engine.tinh_hoa.dong_dang import TACH, _bang

# cung → [(ý, nhóm chữ, ý trái lại hoặc None)]
CHU_DE: dict[str, list[tuple[str, str, str | None]]] = {
    "menh": [
        ("thông minh, học nhanh", r"thông minh|thông tuệ|nhanh trí|sáng dạ|đa mưu|mưu trí|trí tuệ|tiếp thu nhanh|lanh lợi", None),
        ("hiền hòa, nhân hậu", r"hiền lành|hiền hòa|hiền hậu|ôn hòa|nhân hậu|nhân từ|khoan hòa|lương thiện|từ thiện|đôn hậu", "nóng tính, cương"),
        ("nóng tính, cương", r"nóng tính|nóng nảy|cương cường|cương nghị|cứng rắn|dữ dằn|bốc đồng|hung hăng|quả quyết", "hiền hòa, nhân hậu"),
        ("có tố chất dẫn dắt người khác", r"lãnh đạo|chỉ huy|nắm quyền|uy quyền|quyền uy|uy nghi|thống lĩnh", None),
        ("giỏi việc tiền bạc", r"kiếm tiền|quản lý tài chính|tài chính tốt|giỏi (?:về )?(?:kinh doanh|buôn bán|tài chính)|tạo tiền|dùng tiền", None),
        ("có tài ăn nói, hợp nghề dùng lời nói", r"ăn nói|khẩu tài|hùng biện|biện luận|nói năng|tài nói|ngôn ngữ", None),
        ("hay lo nghĩ, sống nội tâm", r"hay lo|lo nghĩ|nghĩ (?:rất )?nhiều|đa sầu|đa cảm|nội tâm|suy tư|ưu tư|giấu cảm xúc", None),
        ("có sức hút, duyên với người khác phái", r"sức hút|quyến rũ|đa tình|phong lưu|đào hoa|hấp dẫn|dễ mến", None),
        ("thích đổi mới, không chịu ngồi yên", r"thích (?:sự )?(?:thay đổi|đổi mới|mạo hiểm|phiêu lưu)|đổi mới|mạo hiểm|bôn ba|biến động|năng động|hiếu động", "thích sự ổn định"),
        ("thích sự ổn định", r"ổn định|an phận|an nhàn|thích an|cẩn trọng|thận trọng|bảo thủ", "thích đổi mới, không chịu ngồi yên"),
        ("tuổi trẻ vất vả, về sau khá dần", r"(?:tiền vận|tuổi trẻ|thời trẻ|lúc trẻ|thuở nhỏ|thiếu thời)[^.;]{0,60}(?:vất vả|gian nan|khó khăn|lận đận|trắc trở|khổ)|"
         r"trước (?:khó|khổ|nghèo) sau|về sau[^.;]{0,30}(?:khá|vẫn bật|giàu)|muộn phát|hậu vận (?:khá|tốt|sung)", None),
        ("thích giúp người", r"giúp (?:đỡ )?(?:người|kẻ)|cứu giúp|trợ giúp người|hay giúp|nghĩa hiệp|bênh vực", None),
        ("dễ thấy cô đơn", r"cô đơn|cô độc|cô khắc|lẻ loi", None),
        ("ngay thẳng, giữ lời, có trách nhiệm", r"ngay thẳng|thẳng thắn|chính trực|cương trực|chữ tín|uy tín|trách nhiệm|đàng hoàng|đáng tin|trung hậu|quân tử|thật thà|trung thực|liêm khiết", None),
        ("có danh phận, địa vị", r"địa vị|chức vị|giàu sang|phú qu[ýí]|quý hiển|vinh hiển|hiển đạt|quyền qu[ýí]|vị thế|danh giá|quyền cao", "danh phận vừa phải, khó lên cao"),
        ("danh phận vừa phải, khó lên cao", r"hiếm đạt|khó bứt phá|không nên cố|công danh (?:muộn|trắc trở|lận đận)|bất đắc chí", "có danh phận, địa vị"),
        ("sống lâu", r"(?:sống |trường |đa |phúc )?thọ|sống lâu", None),
        ("có khiếu văn chương, yêu cái đẹp", r"nghệ thuật|văn chương|hội họa|âm nhạc|mỹ thuật|thẩm mỹ|văn nghệ|cái đẹp", None),
    ],
    "phu_the": [
        ("nên cưới muộn, hoặc duyên đến muộn", r"(?:kết hôn|cưới|thành hôn|lập gia đình|hôn nhân|lấy (?:vợ|chồng)|tình duyên)[^.;,]{0,14}(?:muộn|trễ|chậm)|muộn (?:vợ|chồng|hôn)|trì hôn", None),
        ("vợ chồng dễ cãi nhau", r"cãi (?:vã|cọ|nhau)|khắc khẩu|bất hòa|xung đột|mâu thuẫn|tranh cãi|khẩu thiệt|không nhường nhịn", "vợ chồng hòa thuận"),
        ("vợ chồng hòa thuận", r"hòa thuận|hòa hợp|êm ấm|đầm ấm|thắm thiết|mỹ mãn|hạnh phúc|tương kính|hòa hảo|bách niên|bạc đầu|trân trọng nhau", "vợ chồng dễ cãi nhau"),
        ("dễ dang dở, chia tay hoặc cưới hơn một lần", r"ly hôn|ly dị|ly thân|chia ly|sinh ly|chia tay|tái hôn|hai lần|(?:hai|ba|nhiều) (?:đời|lần) (?:vợ|chồng|hôn)|đổ vỡ|dang dở|tan vỡ|khó bền|hình khắc", "lứa đôi bền lâu"),
        ("lứa đôi bền lâu", r"bền (?:vững|lâu|chặt)|trọn đời|chung thủy|lâu dài|đến già|dài lâu|chung tình", "dễ dang dở, chia tay hoặc cưới hơn một lần"),
        ("người bạn đời giỏi giang, lo được việc", r"giỏi giang|tháo vát|quán xuyến|đảm đang|có năng lực|tài giỏi|tài năng|có tài|giỏi (?:quản|kinh|kiếm|việc)|năng nổ", None),
        ("người bạn đời có ngoại hình", r"(?:rất |cực |vợ |chồng |người )?(?:đẹp|xinh)(?! (?:thì|nhất của|cách))|ưa nhìn|ngoại hình|nhan sắc|dung mạo|mỹ lệ|thanh tú|sáng sủa", None),
        ("người bạn đời cứng cỏi, thích quyết", r"cứng rắn|cương cường|cương nghị|mạnh mẽ|nóng tính|nóng nảy|lấn át|lấn quyền|chuyên quyền|áp đặt|bá đạo|cá tính mạnh|có chính kiến", "người bạn đời hiền, mềm mỏng"),
        ("người bạn đời hiền, mềm mỏng", r"hiền (?:lành|hòa|thục|hậu|hơi|quá)|vợ hiền|chồng hiền|dịu dàng|ôn hòa|nhu thuận|hiền|dễ thương", "người bạn đời cứng cỏi, thích quyết"),
        ("người bạn đời khá giả, có vị thế", r"giàu(?: có| sang)?|khá giả|vị thế|địa vị|danh giá|quý hiển|kinh tế (?:khá|tốt)|sang trọng|có tiền|tài chính ổn định", None),
        ("hai người chênh tuổi", r"lớn tuổi|hơn tuổi|chênh (?:lệch )?tuổi|cách (?:biệt )?tuổi|tuổi tác|già hơn|trẻ hơn|nhỏ tuổi|ít tuổi", None),
        ("lấy người ở xa, hoặc hay phải xa nhau", r"yêu xa|xa quê|khác quê|xa nhau|xa cách|ở xa|xa xứ|ít gần|gần ít xa|phương xa", None),
        ("dễ có người thứ ba xen vào", r"người thứ ba|ngoại tình|nhân tình|vợ (?:lẽ|bé|nhỏ)|tình cảm bên ngoài|quan hệ bên ngoài|ngoại ngộ|rung động bên ngoài", None),
        ("người bạn đời đứng chủ, giỏi hơn mình", r"trội|nhân vật chính|nể|lãnh đạo|có sự nghiệp|sợ vợ|nhờ (?:vợ|chồng)|lấn át|quyền", None),
    ],
    "tu_tuc": [
        ("ít con", r"ít con|hiếm (?:con|muộn)|con ít|một con|không con|giảm số (?:lượng )?con|khó có con|con cái ít", "đông con (từ ba người)"),
        ("đông con (từ ba người)", r"đông con|nhiều con|con đông|tăng số (?:lượng )?con|(?:ba|bốn|năm|sáu|bảy) (?:người )?con", "ít con"),
        ("có con muộn", r"muộn (?:có )?con|có con muộn|sinh con muộn|muộn sinh|con muộn", None),
        ("con thông minh, học khá", r"thông minh|học hành tốt|sáng dạ|thông tuệ|học giỏi|lanh lợi", None),
        ("con ngoan, gần gũi cha mẹ", r"hiếu thảo|hiếu thuận|ngoan|hòa thuận|hài hòa|hiền|ôn hòa|gần gũi", "con cứng đầu, khó gần"),
        ("con cứng đầu, khó gần", r"ngang (?:bướng|ngạnh)|bướng|cứng đầu|ngỗ|phá phách|khó (?:dạy|nuôi|hòa hợp|bảo)|khắc khẩu|nóng tính|xung đột|bất hòa|cương cường|bất hiếu|không hợp", "con ngoan, gần gũi cha mẹ"),
        ("con ở xa, ít kề cận", r"ít gắn kết|xa (?:nhà|cách|cha mẹ)|học xa|ở xa|xa quê|mỗi người một|ít gần|không ở gần|ly biệt", None),
        ("nghiêng về con gái", r"con gái (?:nhiều|trước)|thiên (?:về )?con gái|dễ có con gái|nhiều con gái|sinh (?:con )?gái|gái nhiều", "nghiêng về con trai"),
        ("nghiêng về con trai", r"con trai (?:nhiều|trước)|thiên (?:về )?con trai|dễ có con trai|nhiều con trai|sinh (?:con )?trai|trai nhiều", "nghiêng về con gái"),
        ("có con riêng, con nuôi hoặc con hai dòng", r"con nuôi|con riêng|(?:hai|2) dòng|dị bào|khác (?:mẹ|cha)|vợ (?:lẽ|bé)[^.;]{0,20}con", None),
        ("con sau này có tiếng, có nghề", r"thành tựu|thành đạt|quý tử|nên danh|có danh|phú quý|sự nghiệp|làm nên|vẻ vang", None),
    ],
    "quan_loc": [
        ("hợp kinh doanh, buôn bán, tiền bạc", r"kinh doanh|buôn bán|thương (?:nghiệp|mại|nhân|trường)|ngân hàng|tài chính|kinh thương|kinh tế", None),
        ("hợp việc quân đội, công an, kỷ luật cao", r"quân (?:đội|nhân|sự|cảnh)|công an|cảnh sát|võ (?:nghiệp|chức|quan|nghệ)|binh nghiệp|lực lượng", None),
        ("hợp nghề kỹ thuật, khéo tay", r"kỹ thuật|công nghệ|kỹ sư|cơ khí|công nghiệp|xây dựng|thủ công|kỹ nghệ|chế tạo", None),
        ("hợp việc chữ nghĩa, dạy học, truyền thông", r"văn (?:hóa|chương|hoá|học|nghệ|chức|nghiệp)|giáo dục|dạy học|giáo viên|truyền (?:thông|bá)|báo chí|học thuật|nghiên cứu|luật sư|xuất bản|nhà văn", None),
        ("hợp làm việc công, tổ chức lớn", r"công (?:chức|chính|quyền|vụ)|viên chức|cơ quan|chính (?:trị|giới|quyền|phủ)|hành chính|nhà nước|tổ chức lớn|cơ cấu lớn", None),
        ("dễ lên vị trí quản lý", r"lãnh đạo|quản lý|chỉ huy|quyền (?:lực|hành|uy|cao)|chức (?:cao|vụ|vị)|nắm quyền|hiển đạt|địa vị", None),
        ("hay đổi việc, đổi hướng", r"(?:thay|hay|dễ) đổi (?:nghề|việc|công|chỗ|hướng|chức)|thay đổi|đổi nghề|biến động|biến đổi|bôn ba|không ổn định|kiêm nhiệm|thăng trầm", "công việc ổn định"),
        ("công việc ổn định", r"ổn định|vững (?:vàng|chắc|bền)|bền vững|lâu dài|yên ổn", "hay đổi việc, đổi hướng"),
        ("phải tự gây dựng, đi lên bằng sức mình", r"tự (?:lập|lực|tay|mình|gây)|tay trắng|khai (?:sáng|phá)|sáng (?:lập|nghiệp)|khởi nghiệp|gây dựng|vất vả|gian (?:khổ|nan)|lao (?:tâm|lực)", None),
        ("có chức quyền, được trọng", r"quyền qu[ýí]|vinh hiển|hiển đạt|chức vị|quan lớn|thăng tiến|danh|quý hiển", "công danh trắc trở, lên xuống"),
        ("công danh trắc trở, lên xuống", r"thất thường|thăng trầm|không bền|trắc trở|lận đận|không lâu bền|hư danh|chật vật", "có chức quyền, được trọng"),
    ],
    "tai_bach": [
        ("tự tay làm ra tiền, trước khó sau dễ", r"tay trắng|tự (?:tay|lực|lập|mình)|bạch thủ|vất vả|gian (?:khổ|nan)|lao (?:tâm|lực)|tốn sức|trước (?:khó|khổ|nghèo)|công sức", None),
        ("tiền vào rồi ra, khó giữ", r"hao (?:tán|tài|hụt|tốn)|phá (?:tán|tài|sản)|khó giữ|không giữ|tiêu (?:xài|hoang|tán)|tán tài|tụ tán|lúc (?:có|được) lúc|thất thường|lên xuống|(?:tiền|tài)[^.;,]{0,20}biến động|vào nhiều ra nhiều|kinh phá", "giữ được tiền, tích lũy dần"),
        ("giữ được tiền, tích lũy dần", r"tích (?:lũy|trữ|tụ|góp)|giữ (?:được )?(?:tiền|của)|tiết kiệm|dành dụm|cần kiệm|để dành|dự (?:trữ|phòng)|ổn định|tài khố|thủ tài", "tiền vào rồi ra, khó giữ"),
        ("dư dả, khá giả", r"giàu(?: có| sang)?|dư (?:dả|dật)|sung túc|phú (?:quý|hào|ông)|phong (?:túc|phú|hậu)|khá giả|đầy đủ|dồi dào|tài lộc", None),
        ("kiếm tiền từ kinh doanh, buôn bán", r"kinh doanh|buôn bán|thương (?:nghiệp|mại|nhân)|đầu tư|bất động sản|địa ốc|nhà đất|điền sản", None),
        ("tiền đến bất ngờ, nhanh", r"hoạnh (?:tài|phát)|bất ngờ|đột nhiên|bạo phát|phát (?:nhanh|mạnh)|thiên tài|tài lộc ngang|bộc phát", None),
        ("kiếm tiền bằng lời nói, đầu óc, tay nghề", r"khẩu tài|miệng|ăn nói|lời nói|trí (?:tuệ|óc)|đầu óc|mưu (?:trí|kế)|tay nghề|kỹ thuật|chuyên môn|nghệ thuật", None),
        ("dễ vướng tranh giành, kiện tụng vì tiền", r"tranh (?:chấp|đoạt|giành|cãi)|kiện tụng|tố tụng|thị phi|quan (?:phi|tụng)|lừa|lường gạt|bị gạt", None),
    ],
    "thien_di": [
        ("ra ngoài có người giúp", r"quý nhân|(?:người|được)[^.;,]{0,12}(?:giúp|nâng đỡ|đề bạt|dìu dắt|trợ)|trợ lực|giúp đỡ|nâng đỡ|kính trọng|kính nể", None),
        ("hợp đi xa, xa quê lập nghiệp", r"(?:lợi|nên|hợp|tốt|thích)[^.;,]{0,20}(?:đi xa|xuất ngoại|xa (?:nhà|quê)|ra ngoài|nước ngoài|viễn)|xa quê|nước ngoài|định cư|ra ngoài[^.;,]{0,24}(?:phát|tốt|lợi|gặp|được)|ly hương|tha hương", "ở yên một chỗ thì hơn"),
        ("ở yên một chỗ thì hơn", r"(?:không|chẳng) (?:nên|lợi|hợp|thích hợp)[^.;,]{0,20}(?:đi xa|ra ngoài|xuất ngoại|xa|rời)|nên ở (?:nhà|quê|yên|một)|nên tĩnh", "hợp đi xa, xa quê lập nghiệp"),
        ("ra ngoài nhiều việc, bôn ba", r"bôn ba|bận rộn|lao (?:lực|tâm|lục|đao)|vất vả|không yên|bất an|phiêu bạt|trôi nổi|nay đây mai đó|nhiều thay đổi", None),
        ("ra ngoài kiếm được tiền", r"(?:phát|đắc|kiếm|sinh|được|có) (?:tài|tiền|của|lợi)|tài lộc|giàu|cự phú|phú", None),
        ("dễ gặp cãi cọ, điều tiếng khi ra ngoài", r"thị phi|điều tiếng|cãi|khẩu thiệt|tranh (?:chấp|cãi|đấu)|tiểu nhân|kiện|quan phi|xung đột", None),
        ("nên giữ mình khi đi đường", r"tai nạn|bị thương|thương tích|tai (?:ách|họa)|nguy hiểm|trộm|cướp|tổn thương|xe cộ|bất trắc", None),
    ],
    "phuc_duc": [
        ("sống thảnh thơi, biết hưởng", r"an nhàn|nhàn (?:hạ|nhã)|hưởng (?:thụ|phúc|lạc)|thảnh thơi|thanh nhàn|an (?:nhiên|vui|lạc|ổn)|nhàn|vui vẻ|lạc quan", "hay lo, khó yên lòng"),
        ("hay lo, khó yên lòng", r"lao (?:tâm|thần|lực|lục)|lo (?:lắng|nghĩ|âu|buồn)|phiền (?:não|muộn)|bất an|không yên|ưu (?:tư|phiền|lự)|bôn ba|bận rộn|tinh thần[^.;,]{0,20}(?:trống|khổ|căng|mệt)|đa nghi|cô đơn|trống rỗng", "sống thảnh thơi, biết hưởng"),
        ("phúc nhà dày, được che chở", r"phúc (?:dày|lớn|thọ|lộc|ấm|trạch|tổ|đức (?:dày|tốt))|thọ|tổ tiên|họ hàng[^.;,]{0,20}(?:khá|giàu|quý)|dòng họ[^.;,]{0,30}(?:khá|giàu|quý)|người thương giúp|che chở", None),
    ],
    "phu_mau": [
        ("gần gũi, được cha mẹ lo cho", r"hòa thuận|hòa hợp|được (?:cha mẹ|che|thừa|hưởng|nhờ)|che chở|thương yêu|thân thiết|không (?:bị )?(?:hình )?khắc|song toàn|vẹn toàn|cảm tình", "khó gần hoặc xa cha mẹ sớm"),
        ("khó gần hoặc xa cha mẹ sớm", r"hình khắc|khắc (?:cha|mẹ|phá|hại)|bất hòa|bất đồng|xa (?:cách|cha|nhà)|xung đột|ly (?:tán|biệt|tổ)|mồ côi|duyên bạc|duyên mỏng|xung khắc|không hợp|lạnh nhạt|mâu thuẫn", "gần gũi, được cha mẹ lo cho"),
        ("cha mẹ khá giả, có tiếng", r"giàu|khá giả|phú quý|có danh|danh giá|địa vị|sung túc|hiển đạt|quyền (?:quý|thế)", None),
    ],
    "dien_trach": [
        ("có nhà đất, được thừa hưởng hoặc tự mua", r"thừa (?:hưởng|kế)|tổ (?:nghiệp|sản)|(?:nhiều|có|mua|tậu|tăng)[^.;,]{0,16}(?:nhà|đất|điền|ruộng|bất động)|tự (?:mua|tạo|sắm|lập)|sản nghiệp|điền sản", "nhà cửa hay đổi, khó giữ"),
        ("nhà cửa hay đổi, khó giữ", r"(?:dời|chuyển|đổi) (?:chỗ|nhà|nơi|đi|dời)|không ổn định|phá (?:tán|sản|tổ|hết|bại)|thay đổi|biến động|khó giữ|bán (?:hết|nhà|đi)|không (?:có|giữ)[^.;,]{0,12}(?:nhà|tổ|điền|ruộng)|phá", "có nhà đất, được thừa hưởng hoặc tự mua"),
        ("nhà ở sáng sủa, chỗ ở tốt", r"cao ráo|sang trọng|đẹp|rộng rãi|yên tĩnh|thanh (?:nhã|tĩnh)|mới mẻ|sân vườn", None),
    ],
    "no_boc": [
        ("có bạn, có người làm giúp sức", r"giúp (?:đỡ|sức|ích)|đắc lực|trợ (?:lực|giúp|thủ)|trung (?:thành|thực|tín)|bạn (?:tốt|hiền)|tận tâm|có (?:điều kiện|quyền thế)|trung nghĩa", "dễ bị bạn bè, người làm phụ lòng"),
        ("dễ bị bạn bè, người làm phụ lòng", r"phản (?:bội|chủ|phúc|trắc)|oán|bất (?:nghĩa|trung|hòa)|hãm hại|lừa|trộm|liên lụy|bán đứng|xâm (?:phạm|chiếm)|tiểu nhân|không (?:trung|đắc)|thị phi|phụ (?:ân|lòng)", "có bạn, có người làm giúp sức"),
        ("quen biết rộng", r"đông (?:bạn|người|đảo)|nhiều (?:bạn|người)|giao (?:du|tế|thiệp) rộng|quen (?:biết )?rộng|bạn bè (?:đông|nhiều|khắp)", None),
    ],
    "huynh_de": [
        ("anh chị em hòa thuận, đỡ nhau", r"hòa (?:thuận|hợp|hảo|mục)|giúp (?:đỡ|nhau|sức)|thân (?:thiết|ái)|tình cảm (?:tốt|sâu|đậm)|trợ (?:lực|giúp)|đùm bọc|nương tựa", "anh chị em khó hợp hoặc ở xa nhau"),
        ("anh chị em khó hợp hoặc ở xa nhau", r"bất (?:hòa|hợp)|hình khắc|xung (?:đột|khắc)|xa (?:nhau|cách)|tranh (?:chấp|cãi|giành)|ly (?:tán|biệt)|ít (?:gần|qua lại|hòa)|không (?:hòa|hợp|thuận)|mâu thuẫn|lạnh nhạt|cô đơn", "anh chị em hòa thuận, đỡ nhau"),
        ("đông anh chị em", r"đông anh|nhiều anh|(?:ba|bốn|năm|sáu|bảy|tám) (?:người|anh)", "ít anh chị em"),
        ("ít anh chị em", r"ít anh|(?:một|hai) (?:người|anh)|con một|không có anh|anh (?:chị )?em ít", "đông anh chị em"),
    ],
    "tat_ach": [
        ("gan, mật", r"gan(?! (?:dạ|góc|lì))|mật(?! (?:thiết|mã|vụ|độ))|can (?:đởm|hỏa|khí|dương|mộc)|đởm", None),
        ("tim mạch, huyết áp", r"tim|huyết áp|tâm (?:tạng|hỏa|huyết)|mạch máu|tuần hoàn|động mạch", None),
        ("dạ dày, tiêu hóa", r"dạ dày|bao tử|tiêu hóa|tiêu hoá|đường ruột|ruột|tỳ vị|tì vị|vị (?:hàn|nhiệt|tràng)|đau bụng|trường vị", None),
        ("thận, bàng quang, tiết niệu", r"thận|bàng quang|tiết niệu|đường tiểu|tiểu tiện", None),
        ("phổi, đường thở", r"phổi|phế|hô hấp|khí quản|ho (?:khan|lâu|lao|đờm)|hen|suyễn|mũi", None),
        ("thần kinh, giấc ngủ", r"thần kinh|mất ngủ|suy nhược|giấc ngủ|lo âu|căng thẳng", None),
        ("mắt", r"mắt|thị lực|nhãn", None),
        ("đầu, chứng đau đầu", r"đau đầu|nhức đầu|đầu phong|chóng mặt|đầu váng|choáng", None),
        ("da, mụn nhọt, dị ứng", r"da(?: liễu| dẻ)?(?= |,|;|\.)(?! (?:dày|dạng|đoan|số|phần))|mụn|nhọt|lở|ghẻ|dị ứng|mẩn|ung nhọt|thấp chẩn", None),
        ("tay chân, xương khớp, thương tích", r"tay chân|chân tay|tứ chi|xương|khớp|bị thương|thương tích|té ngã|gãy|phong thấp|lưng|eo", None),
        ("sinh sản, phụ khoa", r"phụ khoa|tử cung|kinh nguyệt|sinh dục|sinh sản|di tinh|tính dục|hạ bộ|buồng trứng|sẩy thai", None),
        ("đường trong máu, phù thũng", r"tiểu đường|đái tháo|tiêu khát|phù thũng|thủy thũng", None),
    ],
}
_PHU = re.compile(r"(?<!\w)(?:không|chẳng|chưa|khó|ít|kém|thiếu|tránh|kỵ|bớt|giảm|đừng|không còn|mất|hết|chớ|khỏi|miễn|phi)(?: \w+){0,2}\s*$|"
                  r"(?<!\w)(?:không|chẳng|chả) (?:phải|thể|hẳn|thích hợp|nên|được|bị|dễ)[^.;]{0,60}$", re.I)
_DIEU_KIEN = re.compile(r"(?<!\w)(?:nếu|gặp|hội|khi|ngược lại|hoặc|trường hợp|đồng cung|thêm|cùng|chiếu|giáp|kèm|phải có|cần có|trừ)(?!\w)", re.I)


def ung_vien(so_la: int):
    from api.tu_vi_3layer import BirthInput, render_from_birth
    may = {c: [(y, re.compile(rf"(?<!\w)(?:{mau})(?!\w)", re.I)) for y, mau, _ in ds] for c, ds in CHU_DE.items()}
    da = set(_bang())
    for _ in range(so_la):
        t = datetime(1955, 1, 1) + timedelta(minutes=random.randrange(55 * 525600))
        r = asyncio.run(render_from_birth(BirthInput(birth_datetime_local=t.strftime("%Y-%m-%dT%H:%M"), gender=random.choice(["nam", "nu"]))))
        for p in r["muoi_hai_cung"]:
            for c in p["cau"]:
                for md in TACH.split(c["loi"]):
                    if c["chua_chac"] or c["muon"] or (p["cung"], md.strip()) in da or (not c["rieng"] and _DIEU_KIEN.search(md)):
                        continue
                    for y, mau in may[p["cung"]]:
                        if any(not _PHU.search(md[:m.start()]) for m in mau.finditer(md)):
                            da.add((p["cung"], md.strip()))
                            yield p["cung"], y, c["atom_id"], md.strip()


if __name__ == "__main__":
    for x in sorted(ung_vien(int(sys.argv[1]) if len(sys.argv) > 1 else 20)):
        print(*x, sep=" | ")

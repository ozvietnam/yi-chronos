"""«Tử Vi Đẩu Số Toàn Thư» quyển 3: từng sao ở mười một cung còn lại (ADR-0030).

Tác giả soạn sẵn cho mỗi cung: sao này đứng đây thì sao, đi cùng sao kia thì sao, chỗ sáng chỗ tối, gặp sao dữ hay sao tốt. Bảng
`data/tu_vi/toan_thu_q3.json` chép từng câu chữ Hán kèm điều kiện và lời dịch. Lá có đúng thế ấy thì câu mới hiện; không dùng AI.

Hai điều phải biết khi đọc bảng:
- Sách viết "thêm / gặp Dương, Đà, Hỏa, Linh, Không, Kiếp". Ở đây chỉ tính khi sao ấy đứng CÙNG CUNG: tính cả ba cung chiếu thì gần như
  lá nào cũng gặp, câu thành vô nghĩa.
- Câu "đi cùng sao kia" là trường hợp riêng, sách nêu để THAY câu chung. Ở các cung nói về con số hay còn mất, câu chung nhường chỗ.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

from engine.tu_vi._data_path import resolve_tu_vi_data

from engine.tu_vi.khop_la import _CHINH, IDX_TO_CHI
from engine.tu_vi.nguyet_do import La, doc_dieu_kien
from engine.tu_vi.toan_thu_q2 import CORPUS, vi_nam
from engine.tu_vi.viet_names import vi_chi, vi_star

TEP = resolve_tu_vi_data("toan_thu_q3.json")
THAY_CAU_CHUNG = {"huynh_de", "tu_tuc", "phu_mau"}
_SO_NGUOI = re.compile(r"(?:có |chỉ |cũng )?(?:một|hai|ba|bốn|năm|sáu)(?: |,)")
TEN_HOA = {"loc": "Lộc", "quyen": "Quyền", "khoa": "Khoa", "ky": "Kỵ"}
_DU = {"kinh_duong", "da_la", "hoa_tinh", "linh_tinh", "dia_khong", "dia_kiep"}

# Câu nào nói cùng ý với các sách khác: xếp tay vào các ý của `dong_dang.Y`. Câu không có ở đây thì không tính.
DONG: dict[str, dict[str, tuple[str, ...]]] = {
    "huynh_de": {
        "anh chị em hòa thuận, đỡ nhau": ("có anh chị lớn để nương dựa", "hòa thuận, có hai, ba người", "có ba người, hòa thuận"),
        "anh chị em khó hợp hoặc ở xa nhau": (
            "xung khắc; có anh em thì cũng thiếu hòa thuận", "trái ý nhau, không một lòng", "có anh em nhưng xung khắc", "không hòa, ít giúp được nhau",
            "có hai người, lại không hợp nhau", "có một người, không hòa thuận", "ít anh em, nên ở riêng, không hòa", "dễ sinh oán giận", "xung khắc và không hòa",
            "không hòa", "có hai người, trái ý nhau, không một lòng", "có ba người, cũng không hòa", "ít giúp được nhau, không hòa", "xung khắc, sinh oán giận",
            "anh em xung khắc", "đơn chiếc, xung khắc"),
        "đông anh chị em": ("bốn, năm người", "năm người", "anh em năm người", "cũng năm, sáu người", "sáu, bảy người"),
        "ít anh chị em": ("đơn chiếc, ít anh em", "không có anh em", "ít anh em", "đơn chiếc, xung khắc", "một người", "chỉ một người", "ít anh em, nên ở riêng, không hòa"),
    },
    "phu_the": {
        "nên cưới muộn, hoặc duyên đến muộn": (
            "nên kết hôn muộn, sống với nhau tới già; bạn đời tính cứng rắn", "dễ phải sống xa nhau hoặc chia tay; cưới muộn thì tốt",
            "cưới muộn thì tốt, cưới sớm thì xung khắc; nhờ bạn đời mà được người trọng", "dễ xung khắc, nên cưới muộn; vợ chồng cùng tuổi cũng hợp",
            "cưới muộn thì không xung khắc", "cưới muộn thì sống với nhau tới già; chồng nên lớn tuổi, vợ nên trẻ hơn",
            "cưới muộn thì tránh được xung khắc và sống với nhau tới già", "nên cưới muộn", "cũng xung khắc; cưới muộn thì tránh được",
            "cưới muộn thì tránh được xung khắc, hoặc chỉ thiếu hòa thuận"),
        "vợ chồng dễ cãi nhau": ("khó tránh xung khắc", "càng xung khắc", "cũng có xung khắc", "có xung khắc, lại thiếu hòa thuận", "có xung khắc",
                                 "bạn đời nên lớn tuổi hơn; dễ xung khắc, thiếu hòa thuận", "ít hòa thuận", "không hòa thuận", "sớm có xung khắc",
                                 "cũng xung khắc, lại thiếu hòa thuận", "thiếu hòa thuận, dễ sống xa nhau hoặc chia tay"),
        "vợ chồng hòa thuận": ("vợ chồng thương yêu nhau, người chồng được trọng", "vợ chồng hòa nhã", "vợ chồng thuận nhau",
                               "vợ chồng thuận nhau, không xung khắc; vợ nên trẻ tuổi hơn", "vợ chồng rất đẹp đôi"),
        "dễ dang dở, chia tay hoặc cưới hơn một lần": (
            "xung khắc, dễ chia lìa", "dễ phải sống xa nhau hoặc chia tay; cưới muộn thì tốt", "thiếu hòa thuận, dễ sống xa nhau hoặc chia tay",
            "ba lần làm chú rể: hôn nhân dễ phải làm lại", "dễ phải sống xa nhau hoặc chia tay", "không khắc nhau nhưng dễ sống xa nhau hoặc chia tay",
            "nam hay nữ đều khó được trọn vẹn, hôn nhân dễ phải làm lại nhiều lần", "nam hay nữ đều có xung khắc; đi bước nữa cũng dễ xa nhau"),
        "lứa đôi bền lâu": ("sống với nhau tới già", "nên kết hôn muộn, sống với nhau tới già; bạn đời tính cứng rắn",
                            "sống với nhau tới già; bạn đời tính cứng thì không xung khắc", "cưới muộn thì sống với nhau tới già; chồng nên lớn tuổi, vợ nên trẻ hơn"),
        "người bạn đời giỏi giang, lo được việc": ("bạn đời đẹp người, biết lo việc nhà", "gặp bạn đời hiền và sáng dạ", "bạn đời biết lo việc nhà",
                                                   "bạn đời đẹp người, biết giúp đỡ", "bạn đời trẻ, thông minh, biết lo việc nhà"),
        "người bạn đời có ngoại hình": ("bạn đời đẹp người, biết lo việc nhà", "bạn đời đẹp người, biết giúp đỡ", "gặp bạn đời đẹp và hiền", "bạn đời đẹp người",
                                        "bạn đời đẹp và hiền; chồng nên lớn tuổi; hay cưới người vốn đã quen thân trong họ hàng", "vợ nên lớn tuổi hơn; bạn đời đẹp người"),
        "người bạn đời cứng cỏi, thích quyết": ("nên kết hôn muộn, sống với nhau tới già; bạn đời tính cứng rắn", "hợp với người vợ lớn tuổi hơn, cứng cỏi",
                                                "hợp với người vợ trẻ tuổi, cứng cỏi; chồng nên lớn tuổi hơn"),
        "người bạn đời hiền, mềm mỏng": ("gặp bạn đời đẹp và hiền", "bạn đời đẹp và hiền; chồng nên lớn tuổi; hay cưới người vốn đã quen thân trong họ hàng"),
        "người bạn đời khá giả, có vị thế": ("nhờ bạn đời mà có tiền", "cưới muộn thì tốt, cưới sớm thì xung khắc; nhờ bạn đời mà được người trọng", "được của cải nhờ bạn đời",
                                             "cả hai đều được người trọng, vợ chồng đẹp đôi", "vợ chồng thương yêu nhau, người chồng được trọng"),
        "hai người chênh tuổi": ("bạn đời nên lớn tuổi hơn", "gặp người lớn tuổi hơn thì mới hợp", "vợ nên lớn tuổi hơn", "hợp với người vợ lớn tuổi hơn, cứng cỏi",
                                 "cưới muộn thì sống với nhau tới già; chồng nên lớn tuổi, vợ nên trẻ hơn", "hợp với người vợ trẻ tuổi, cứng cỏi; chồng nên lớn tuổi hơn",
                                 "vợ nên lớn tuổi hơn; bạn đời đẹp người", "bạn đời nên lớn tuổi hơn; dễ xung khắc, thiếu hòa thuận", "bạn đời nên trẻ tuổi hơn"),
        "lấy người ở xa, hoặc hay phải xa nhau": ("dễ phải sống xa nhau hoặc chia tay", "không khắc nhau nhưng dễ sống xa nhau hoặc chia tay"),
    },
    "tu_tuc": {
        "ít con": ("hai con", "một con", "ít con", "hiếm con", "như vua cô độc, hiếm con", "chỉ một con", "có xung khắc, chỉ một con", "hiếm con, xung khắc",
                   "hiếm con, phần chỉ một người", "chỉ một đôi; không thì nhiều con với người vợ sau, hoặc nhận con nuôi làm con cả"),
        "đông con (từ ba người)": ("ba trai hai gái", "năm con", "ba con", "bốn, năm con", "ba trai hai gái, con sinh muộn được người trọng", "năm con, có người được trọng",
                                   "ba con, đều được người trọng", "ba gái hai trai, gái trước trai sau", "ba, bốn con", "ba con, tính cứng cỏi", "bốn con", "ba trai một gái",
                                   "nhiều con hơn", "có ba con", "ba con, trước khó sau dễ"),
        "có con muộn": ("muộn mới có, hai con", "ba trai hai gái, con sinh muộn được người trọng"),
        "con cứng đầu, khó gần": ("hai con, sớm có xung khắc", "ba con, tính cứng cỏi", "cha con có xung khắc", "sớm có xung khắc"),
        "nghiêng về con gái": ("ba gái hai trai, gái trước trai sau", "gái nhiều trai ít, chỉ một con trai"),
        "nghiêng về con trai": ("ba trai hai gái", "ba trai hai gái, con sinh muộn được người trọng", "ba trai một gái"),
        "có con riêng, con nuôi hoặc con hai dòng": (
            "hai con; có khi con với người vợ sau nhiều hơn", "nhận con nuôi trước, sau sinh một con", "nhận con nuôi trước làm con cả, rồi sinh một, hai con",
            "có xung khắc; con với người vợ sau thì hợp hơn", "hiếm con; hợp có con với người vợ sau, hoặc một con nuôi", "có con với người vợ sau",
            "chỉ một đôi; không thì nhiều con với người vợ sau, hoặc nhận con nuôi làm con cả"),
        "con sau này có tiếng, có nghề": ("có con được người trọng", "năm con, có người được trọng", "ba con, đều được người trọng", "ba trai hai gái, con sinh muộn được người trọng",
                                          "hai con, nên người"),
    },
    "tai_bach": {
        "tự tay làm ra tiền, trước khó sau dễ": (
            "trước khó sau dễ", "tay trắng làm ra tiền, dựng nên cơ nghiệp", "sau ba mươi tuổi mới phát tài", "tay trắng làm ra tiền, phát muộn", "trước khó, sau mới toại ý",
            "tay trắng dựng cơ nghiệp", "tay trắng làm ra tiền, hơn đời cha ông", "vất vả mới có tiền, trước khó sau được", "trước khó sau được, vừa đủ sống",
            "tuổi trẻ khi được khi mất, về giữa và cuối đời thì đầy đủ", "tay trắng làm nên, hợp kiếm tiền ở chỗ đông đúc; người tự cao thì mất nhanh",
            "tiền vào chỗ này ra chỗ kia, trước không sau có", "trước không sau có", "trước ít sau nhiều"),
        "tiền vào rồi ra, khó giữ": (
            "khi được khi mất", "cả đời khi được khi mất", "tiền khó tụ", "tiền bạc lúc tiến lúc lùi", "khi được khi mất, tiền khó tụ", "hao tiền vì nhiều chuyện",
            "khi được khi mất, không tích lại được", "hao của cha ông để lại, tiền khó tụ", "tiền vào chỗ này ra chỗ kia", "phát nhanh, mất cũng nhanh",
            "tiền vào chỗ này ra chỗ kia, khi được khi mất, không vừa ý", "tiền vào chỗ này ra chỗ kia, trước không sau có"),
        "giữ được tiền, tích lũy dần": ("đầy đủ, có của để dành", "tiền của tích lại được", "giàu đủ, giữ được suốt đời", "giàu đủ, có của để dành", "tích được nhiều",
                                        "giữ được cơ nghiệp sẵn có, về sau càng dồi dào", "giữ được cơ nghiệp sẵn có", "tích được nhiều vàng bạc, của quý", "giàu đủ, của cải chất đầy"),
        "dư dả, khá giả": ("đầy đủ, có của để dành", "giàu đủ, giữ được suốt đời", "đầy đủ", "phát tài không nhỏ", "gia tài rất lớn", "tiền bạc rất thịnh", "giàu đủ, có của để dành",
                           "giàu đủ", "thành người giàu sang", "tiền bạc thịnh", "giàu lớn", "giàu sang bậc trên", "tiền bạc cũng dồi dào", "giàu có", "giàu đủ, của cải chất đầy",
                           "tiền của dồi dào, gặp người giúp mà nên cơ nghiệp"),
        "kiếm tiền từ kinh doanh, buôn bán": ("kiếm tiền bằng buôn bán",),
        "tiền đến bất ngờ, nhanh": ("tiền đến bất ngờ và nhiều", "phát nhanh, mất cũng nhanh", "có món tiền đến bất ngờ", "phát nhanh và mạnh"),
        "kiếm tiền bằng lời nói, đầu óc, tay nghề": ("nhờ khéo tính mà có thêm tiền ngoài", "kiếm tiền bằng tay nghề"),
        "dễ vướng tranh giành, kiện tụng vì tiền": ("hay hao tiền vì chuyện cửa quan, giấy tờ",),
    },
    "tat_ach": {
        "tim mạch, huyết áp": ("dễ có chứng phong, bệnh về tim và hơi thở", "bệnh về tim và hơi thở"),
        "mắt": ("mắt kém, tay chân yếu", "mắt dễ bị thương", "mắt kém sáng", "bệnh ở mắt, tay chân, trĩ, lở ngứa", "bệnh mắt, hay đau ốm", "bệnh mắt", "bệnh về mắt", "nên để ý tai và mắt"),
        "đầu, chứng đau đầu": ("hay đau đầu, chứng đầu phong", "đau đầu, mụn nhọt ở đầu", "hay đau đầu hoặc tay chân yếu; đầu mặt có sẹo thì lại sống lâu"),
        "da, mụn nhọt, dị ứng": ("hay mụn nhọt, lở loét", "lúc nhỏ hay lở loét; bệnh ở lưng, chân", "tuổi nhỏ dễ mụn nhọt, chảy máu mủ", "đau đầu, mụn nhọt ở đầu",
                                 "lúc nhỏ hay lở ngứa, mụn nhọt, người gầy vàng", "bệnh ở mắt, tay chân, trĩ, lở ngứa"),
        "tay chân, xương khớp, thương tích": (
            "mắt kém, tay chân yếu", "lúc nhỏ hay đau ốm, tay chân đầu mặt dễ có vết thương", "lúc nhỏ hay lở loét; bệnh ở lưng, chân", "giữa đường đời dễ mang thương tật",
            "tay chân dễ bị thương", "tay chân dễ mang thương tật", "hay đau đầu hoặc tay chân yếu; đầu mặt có sẹo thì lại sống lâu"),
        "đường trong máu, phù thũng": ("ít đau ốm; da mặt vàng, hay phù, bệnh về khí huyết",),
    },
    "thien_di": {
        "ra ngoài có người giúp": (
            "ra ngoài có người giúp, thêm phúc", "được người trên quý, người dưới thì không bằng lòng", "ra ngoài gặp người giúp, ở nhà lại sinh chuyện", "ra ngoài gặp người giúp",
            "được người trên quý", "ra ngoài hanh thông, gần người có vị thế; ít ngày ở nhà", "ra ngoài gặp người giúp, có tiền", "ra ngoài có người nâng đỡ",
            "ra ngoài gần người có vị thế, nhờ họ mà nên việc", "ra ngoài gặp người giúp mà phát đạt, người dưới không bằng lòng", "ở ngoài gần người có vị thế",
            "hoạt động thì có người giúp, thêm phúc", "ra ngoài gặp người giúp mà phát đạt, không nên ngồi yên một chỗ", "ở ngoài gặp người giúp mà có tiền"),
        "hợp đi xa, xa quê lập nghiệp": ("hợp ra ngoài mà thêm phúc, không chịu được việc ngồi yên một chỗ", "ra ngoài thì vừa ý", "đi lại hanh thông", "ra ngoài thì tốt",
                                         "ra ngoài tay trắng làm nên cơ nghiệp", "ở ngoài thường được như ý", "đi lại, hoạt động thì tốt"),
        "ra ngoài nhiều việc, bôn ba": (
            "ra ngoài bận rộn mà tốt", "nhọc lòng", "ở ngoài thân tâm không được thảnh thơi", "thân tâm không ngồi yên được", "vất vả", "ngày ở ngoài nhiều, ngày ở nhà ít",
            "ở ngoài vất vả, nhưng có tiền đến bất ngờ ở chỗ đông đúc", "lo nghĩ không yên, hoặc phiêu bạt xa xứ", "bôn ba đường sá bằng nghề khéo tay",
            "ra ngoài nhọc lòng, không yên", "đi đây đi đó bằng tay nghề"),
        "ra ngoài kiếm được tiền": ("ra ngoài thì có tiền", "làm ăn buôn bán lớn", "ở ngoài kiếm được nhiều tiền", "kiếm tiền ở chỗ đông đúc, buôn bán lớn", "ra ngoài gặp người giúp, có tiền",
                                    "ở ngoài vất vả, nhưng có tiền đến bất ngờ ở chỗ đông đúc", "ra ngoài thì ra tiền", "có tiền", "có tiền ở chỗ đông đúc", "ở ngoài gặp người giúp mà có tiền"),
        "dễ gặp cãi cọ, điều tiếng khi ra ngoài": (
            "ở ngoài nhiều chuyện thị phi, thân không yên", "ở ngoài hay dính chuyện thị phi", "hay dính chuyện thị phi", "hay dính thị phi, người dưới không bằng lòng",
            "ra ngoài nhọc lòng, không yên, không vừa lòng người, nhiều thị phi", "người dưới không bằng lòng, hay dính thị phi", "ở ngoài hay tranh hơn thua với người",
            "dính thị phi, ở ngoài ít được như ý", "thiếu thốn, dính thị phi"),
        "nên giữ mình khi đi đường": ("có năm bị trộm cướp, loạn lạc làm hao của",),
    },
    "no_boc": {
        "có bạn, có người làm giúp sức": (
            "người giúp việc đông, được việc, lại làm ra tiền", "người dưới được việc", "người dưới giúp mình ra tiền", "người dưới được việc, đông đúc", "người dưới biết giúp mình",
            "người dưới đông và được việc", "người dưới làm mình thịnh lên", "người dưới giúp mình, giữ nhà", "nhiều người dưới, làm mình thịnh lên", "có người dưới biết giữ nhà",
            "người dưới được việc, biết giúp mình", "đông người giúp, gọi một tiếng nhiều người dạ", "gọi một tiếng nhiều người dạ", "người dưới bảo vệ mình, giúp dựng cơ nghiệp",
            "người dưới được việc, gọi một tiếng nhiều người dạ", "người dưới không ít, gọi một tiếng nhiều người dạ"),
        "dễ bị bạn bè, người làm phụ lòng": (
            "người dưới oán giận, bỏ đi", "người dưới oán mình", "có nhiều người mà hay oán", "người dưới trở mặt", "người dưới oán, bỏ đi; về già mới có người", "có người dưới trở mặt",
            "người dưới oán rồi bỏ đi", "người dưới trở mặt, về già mới tìm được người", "người dưới hay trở mặt, bỏ đi", "người dưới cứng đầu, lấn lướt mình, hay lấy của nhà",
            "người dưới oán, trở mặt", "có người mà hay trở mặt", "người dưới oán, bỏ đi", "người dưới trở mặt, khó tìm người", "người dưới trở mặt, lấy của",
            "người dưới trở mặt, oán giận, không được việc, có cũng không lâu", "ít duyên với người dưới; có thì cũng oán, rồi bỏ đi",
            "lúc đầu khó tìm người; dễ gặp người dưới làm hại mình"),
        "quen biết rộng": ("nhiều người giúp việc", "tìm được nhiều người"),
    },
    "quan_loc": {
        "hợp việc quân đội, công an, kỷ luật cao": (
            "làm việc võ thì nổi bật; người thường thì thêm phúc", "xuất thân và lập thân trong quân ngũ", "làm việc võ có quyền thế, nhưng không bền", "xuất thân trong quân ngũ",
            "làm việc võ, nắm quyền lớn", "làm việc võ có quyền thế; người theo việc văn thì không bền", "làm việc võ thì hơn người", "lợi nhất cho việc võ",
            "làm việc võ thì nổi bật, quyền thế không nhỏ; không hợp người theo việc văn", "hợp việc võ, không lợi cho người theo việc văn",
            "có tài cả văn lẫn võ, hợp nhất là việc võ, không lợi cho người theo việc văn"),
        "hợp kinh doanh, buôn bán, tiền bạc": ("làm việc trông coi tiền bạc, thuế khóa",),
        "hợp việc chữ nghĩa, dạy học, truyền thông": ("làm việc văn",),
        "hợp làm việc công, tổ chức lớn": ("làm việc văn phòng, thừa hành", "làm việc văn phòng, thừa hành mà có thế", "tiến thân ở chỗ đông đúc, đứng được ở việc văn phòng, thừa hành",
                                           "người theo việc văn thì không bền; việc văn phòng, thừa hành là hợp nhất"),
        "dễ lên vị trí quản lý": ("hơn người, chức vị rất cao", "làm việc võ, nắm quyền lớn", "ở gần người đứng đầu, được trao quyền"),
        "có chức quyền, được trọng": (
            "có quyền thế, danh và lợi đều được", "có quyền thế trong ngoài, ngay thẳng trong sạch", "có quyền thế", "có danh vị", "chức vị bậc cao nhất", "có quyền thế ở chỗ đông đúc",
            "thường có danh vị", "chức vị cao", "chức văn hay võ, quyền thế không nhỏ", "quyền thế rõ ràng, vẻ vang", "nổi bật, có quyền thế", "quyền thế không nhỏ", "nổi bật, có danh vị",
            "công danh hiển đạt", "hiển đạt", "công danh vang dội", "hơn người, chức vị rất cao", "tiếng tăm vang tới nơi xa"),
        "công danh trắc trở, lên xuống": (
            "dễ mất chức, lui về; đứng được ở việc văn phòng, thừa hành", "ít duyên với công danh", "tự cao, dễ đổ vỡ bất ngờ, khó hiển đạt", "có tiến có lùi",
            "tuy đẹp mà không trọn vẹn đầu cuối", "càng không đẹp, dễ mất chức, thôi việc", "khi thành khi bại", "có lúc bị giáng chức, đổi đi xa", "danh tiếng lúc lên lúc xuống",
            "có lúc bị giáng chức", "bình thường, chỉ có hư danh", "về già công danh vừa ý, tuổi trẻ khi thành khi bại"),
        "phải tự gây dựng, đi lên bằng sức mình": ("trước nhỏ sau lớn",),
    },
    "dien_trach": {
        "có nhà đất, được thừa hưởng hoặc tự mua": (
            "nhà đất nhiều, tự tay gây dựng", "có cơ nghiệp sẵn", "có nhà vườn ruộng đất", "có mua sắm, về già giàu", "tự gây dựng, nhà đất thịnh", "nhiều nhà đất", "nhà đất thịnh",
            "được của cha ông; lúc đầu thịnh, về sau vừa phải", "được cơ nghiệp lớn của cha ông", "giữ được cơ nghiệp sẵn có", "rất đẹp, nhà đất nhiều", "trước ít sau nhiều, tự gây dựng mà rất thịnh",
            "tự gây dựng", "nhà vườn nhiều, vừa giữ của cha ông vừa tự gây dựng", "giữ được của cha ông mà thịnh", "tay trắng tự gây dựng", "có nhiều nhà đất", "có của cha ông",
            "phát nhanh, mua sắm được nhiều", "có duyên với nhà đất", "rồi cũng có nhà đất", "nhà vườn mở rộng", "có duyên với nhà đất, giữ được của cha ông", "nhà vườn nhiều, tự gây dựng",
            "nối được cơ nghiệp cha ông mà thịnh", "tự có, tự mua sắm được", "trước không sau có", "muộn mới mua sắm"),
        "nhà cửa hay đổi, khó giữ": (
            "có mua có mất", "không giữ được của cha ông", "không giữ được của cha ông, trước lớn sau nhỏ", "không giữ của cha ông, không có nhà đất",
            "hao tán nhà cửa, có cũng không bền", "có lúc thêm có lúc bớt", "làm hao của cha ông", "có của cha ông mà không bền", "ít đi, khi được khi mất",
            "không giữ được của cha ông, cả đời ít nhà đất", "có của cha ông rồi cũng đi, từ giữa đời về sau tự có", "của cha ông tản mác", "không giữ được của cha ông, ít nhà đất",
            "không giữ được của cha ông, vất vả qua ngày", "ít duyên với nhà đất, vì nhà đất mà sinh chuyện"),
    },
    "phuc_duc": {
        "sống thảnh thơi, biết hưởng": (
            "phúc dày, sống yên vui", "trước vất vả, sau thảnh thơi", "được hưởng phúc", "vui vẻ", "yên ổn hưởng phúc", "về già yên ổn, khỏe mạnh", "về già hưởng phúc", "thảnh thơi",
            "vui vẻ, có phúc có thọ", "thảnh thơi vui vẻ", "yên vui, không lo", "yên tĩnh hưởng phúc", "hưởng phúc, vui vẻ", "yên tĩnh, không lo", "về già vui vẻ", "thảnh thơi hưởng phúc, sống lâu",
            "yên vui", "về già yên ổn", "cả đời ít lo nghĩ", "có người quý bên cạnh, hưởng phúc, vui vẻ", "trước vất vả sau thảnh thơi, cuối đời mới vừa lòng như ý"),
        "hay lo, khó yên lòng": (
            "nhọc lòng nhọc sức, không yên", "nhọc sức, thiếu yên ổn", "bôn ba, không được yên tĩnh", "nhọc lòng nhọc sức", "chạy đông chạy tây, không được yên", "thiếu yên ổn",
            "lo nhiều vui ít", "không chịu ngồi yên, nhọc lòng nhọc sức", "thân yên mà lòng bận", "lòng bận rộn", "có lo có vui, không được yên tĩnh", "nhọc lòng, không yên", "nhọc sức, không yên",
            "lòng bận rộn, không yên", "cả đời nhiều lo nghĩ", "lòng không được yên", "lo toan, không được yên tĩnh", "thân tâm đều không được yên tĩnh", "nhọc lòng, thiếu yên ổn",
            "thân tâm không được yên tĩnh", "nhọc lòng, thiếu sức", "thân tâm không yên"),
        "phúc nhà dày, được che chở": ("phúc dày, sống yên vui", "cả đời gặp điều lành", "phúc và lộc đều đẹp", "cả đời lộc dày, sống yên tĩnh", "phúc và thọ đủ cả"),
    },
    "phu_mau": {
        "gần gũi, được cha mẹ lo cho": ("cha mẹ yên ổn, không sớm chia lìa", "cha mẹ cũng yên ổn", "cha mẹ yên ổn", "cha mẹ song toàn", "được cha mẹ che chở"),
        "khó gần hoặc xa cha mẹ sớm": (
            "có xung khắc với cha mẹ", "ở nhờ họ khác, có cha mẹ nuôi, hoặc làm con nuôi, ở rể", "khắc với cha", "có cha mẹ nuôi", "thiếu hòa thuận với cha mẹ", "cha mẹ không đủ cả hai",
            "khó cho cha mẹ, hay rời nhà, có cha mẹ nuôi", "đơn chiếc, xung khắc với cha mẹ", "khắc với mẹ; không thì làm con nuôi, rời nhà", "sớm rời nhà, có cha mẹ nuôi, làm con nuôi hoặc ở rể",
            "có xung khắc với cha mẹ, rời nhà làm con nuôi", "ít hòa thuận với cha mẹ", "cũng có xung khắc với cha mẹ", "rời nhà, nương họ khác mà ở yên",
            "đơn chiếc, xung khắc; rời nhà, đổi tên, nhờ người nuôi thì tránh được", "nhiều lần rời của cha ông, nương họ khác mà ở yên",
            "ở rể, làm con nuôi hoặc có cha mẹ nuôi", "đơn chiếc, xung khắc; nương họ khác mà sống",
            "xung khắc, đơn chiếc; nương họ khác, có cha mẹ nuôi, làm con nuôi hoặc ở rể"),
        "cha mẹ khá giả, có tiếng": ("cha mẹ được người trọng",),
    },
}


@lru_cache(maxsize=1)
def _bang() -> dict[tuple[str, str], list[dict]]:
    ra: dict[tuple[str, str], list[dict]] = {}
    for d in json.loads(TEP.read_text(encoding="utf-8"))["y"]:
        ra.setdefault((d["cung"], d["sao"]), []).append({**d, "dk": doc_dieu_kien(d["khi"]), "dong": _y_cua().get((d["cung"], d["viet"]), ())})
    return ra


@lru_cache(maxsize=1)
def _y_cua() -> dict[tuple[str, str], list[str]]:
    ra: dict[tuple[str, str], list[str]] = {}
    for cung, bang in DONG.items():
        for y, cac in bang.items():
            for v in cac:
                ra.setdefault((cung, v), []).append(y)
    return ra


def _bang_rieng(d: dict, la: La, i: int) -> str:
    """" theo cách tính của sách này" khi bảng đang hiện trên lá xếp sao ấy vào nhóm khác. Sao nhỏ không hiện độ sáng nên không cần nói."""
    from engine.tu_vi.nguyet_do import _do_sang
    xet = [(s, m) for _, m, ds in d["dk"] if m in ("sang", "toi") for s in ds] or ([(d["sao"], d["cho"])] if d.get("cho") else [])
    xet = [(s, m) for s, m in xet if s in _CHINH]
    return " theo cách tính của sách này" if any(_do_sang(s, i) != m for s, m in xet) else ""


def _ke(ds) -> str:
    return ", ".join(vi_star(s) for s in ds)


def _mo_dau(d: dict, o: set[str], vung: set[str], rieng: str = "") -> str:
    """Nói rõ câu này do thế nào trên lá mà có: "đi cùng Cự Môn", "ở chỗ sáng", "gặp Đà La". `rieng`: lời thêm khi sách này
    gọi sáng, tối khác với bảng đang hiện trên lá."""
    ra = []
    for _, muc, ds in d["dk"]:
        if muc == "co":
            ra.append(f"đi cùng {_ke(ds)}")
        elif muc in ("sang", "toi"):
            ra.append(("ở chỗ sáng" if muc == "sang" else "ở chỗ tối") + rieng)
        elif muc == "chi":
            ra.append(f"ở chỗ {'sáng' if d['cho'] == 'sang' else 'tối'}{rieng}" if d.get("cho") else f"ở cung {' hay '.join(vi_chi(c) for c in ds)}")
        elif muc in ("mot", "hoi", "hoimot", "it2"):
            co = [s for s in ds if s in (o if muc == "mot" else vung)]
            ra.append(("gặp " if set(co) & _DU else "có ") + _ke(co))
        elif muc == "khong" and not set(ds) <= _CHINH:       # thiếu một sao chính chỉ để tách hai thế, không phải điều đáng nói
            ra.append("không bị Tuần, Triệt" if set(ds) <= {"tuan", "triet"} else "không có sao dữ đi cùng" if set(ds) & _DU else "không có sao tốt đi cùng")
        elif muc in ("don", "vcd"):
            ra.append("đứng một mình")
        elif muc == "hoa":
            ra.append("mang Hóa " + ", ".join(TEN_HOA[x.split("@")[1]] for x in ds))
        elif muc == "gioi":
            ra.append("với phụ nữ" if "F" in ds else "với đàn ông")
    return ", ".join(ra)


def y_cung(la: La, cung: str, muon: bool = False) -> list[tuple[str, dict]]:
    """[(sao, ý)] các sao đứng ở `cung`. `muon` = cung không có sao chính, đọc sao chính của cung đối diện."""
    return doc_bang(la, cung, muon, _bang(), CORPUS, "quyển 3, trang in {}", thay=cung in THAY_CAU_CHUNG) if cung in DONG else []


# Lời nặng để riêng, mỗi loại một lời dẫn trên màn hình: chê thân phận, bệnh nặng và sống chết, chuyện chăn gối, tự hại.
NANG = ("", "loi_che", "benh_nang", "chuyen_rieng", "tu_hai")


def doc_bang(la: La, cung: str, muon: bool, bang: dict, corpus: str, cho_trong: str, thay: bool = False, chu_goc: str = "Chữ Hán", rut_gon: bool = False, sang: str = "toan_thu") -> list[tuple[str, dict]]:
    """Dùng chung cho các sách soạn theo lối "cung, sao, điều kiện, lời" (Toàn Thư quyển 3, Tân Biên). `sang`: bảng độ sáng của sách."""
    i = la.cung.get(cung)
    if i is None:
        return []
    goc = la.cho[i]
    doc = goc
    if muon:
        if goc & _CHINH:
            return []
        la.cho[i] = goc | (la.cho[(i + 6) % 12] & _CHINH)
        doc = la.cho[i] & _CHINH
    cu, la.sach_sang = la.sach_sang, sang
    try:
        o, vung, ra = la.cho[i], set().union(*(la.cho[(i + k) % 12] for k in (0, 4, 8, 6))), []
        for sao in sorted(doc):
            dung = [d for d in bang.get((cung, sao), []) if la.dung(d["dk"], i) is not None]
            if thay and any(m == "co" and set(ds) & _CHINH for d in dung for _, m, ds in d["dk"]):
                dung = [d for d in dung if any(m in ("co", "mot") for _, m, _ds in d["dk"])]
            for nang in NANG:
                ds = list({(d["viet"], _mo_dau(d, o, vung, _bang_rieng(d, la, i))): d for d in dung if d.get("nang", "") == nang}.values())
                if not ds:
                    continue
                loi, chu, dong = [], [], []
                for d in ds:
                    mo = _mo_dau(d, o, vung, _bang_rieng(d, la, i))
                    v = f"anh em {d['viet']}" if cung == "huynh_de" and _SO_NGUOI.match(d["viet"]) else d["viet"]
                    c = f"{mo}: {v}" if mo else v
                    loi.append(c[:1].upper() + c[1:] + ("" if c[-1] in ".!?”" else "."))
                    if d.get("han"):
                        chu.append(d["han"] + (f" ({d['ghi']})" if d.get("ghi") else ""))
                    dong += [(y, loi[-1]) for y in d["dong"]]
                nam = next((v for d in ds if d.get("han") and any(m == "can" for _, m, _ds in d["dk"]) and (v := vi_nam(d["han"], sao, la, i))), "")
                ra.append((sao, {**({"vi_nam": nam} if nam else {}), "atom_id": -ds[0]["ma"], "book_corpus_id": corpus, "page_start": ds[0]["trang"], "cho_trong": cho_trong.format(ds[0]["trang"]),
                                 "source_quote": " ".join(loi), "nguyen_van": " ".join(loi) + (f" ({chu_goc}: {'; '.join(dict.fromkeys(chu))})" if chu else ""), "viet_thuan": "", "la_loi_sach": not rut_gon,
                                 "vi_rieng": nang, "y_dong": dong, "khop_la": "rieng" if any(d["dk"] for d in ds) else "chung", **({"ghim": "rut_gon"} if rut_gon else {})}))
        return ra
    finally:
        la.cho[i], la.sach_sang = goc, cu

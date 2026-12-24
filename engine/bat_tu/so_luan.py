"""Sổ lời sách cho bài luận Tứ Trụ.

Mỗi dòng là nguyên văn «Dự đoán theo Tứ trụ» (Thiệu Vĩ Hoa, bản dịch Nguyễn Văn Mậu) kèm số trang.
Bài luận chỉ ghép lời ở đây với phép tính của máy; không tự đặt thêm lời khen chê.
Chữ bản in có chỗ lạ (ví dụ «tiêu nhân», «sinh thần») được giữ nguyên và ghi ở `CHO_SACH_LECH`.
"""
from __future__ import annotations

SACH = "Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ»"

LOI_BAN_HOP = ("Khi bàn về bán hợp cục hoặc bán hội cục của các địa chi trong nguyên cục hoặc đại vận, lưu niên thì đều lấy "
               "ngũ hành là hỉ hay kị của dụng thần để xác định tốt hay xấu.")
TRANG_BAN_HOP = 135
LOI_MUC_DICH = ("Biết mệnh là để hiểu rõ và cải thiện hoàn cảnh của mình trong sự biến đổi của vũ trụ, để tìm được sự yên ổn "
                "trong thế giới biến đổi này.")
TRANG_MUC_DICH = 17
LOI_BO_SUNG = ("Những mặt thiếu khuyết trong Tứ trụ có thể được bổ sung tương ứng để hướng tới cái tốt, "
               "tránh được cái xấu.")
TRANG_BO_SUNG = 24
# Một cuốn sách nói ba lối. Tr. 284–285 nêu thuyết chung «thiên can quản năm năm đầu, địa chi quản năm năm sau» rồi bác lại bằng
# kiểm nghiệm của tác giả; tr. 281 chép lối 70 phần, 30 phần từ sách khác; tr. 382 lại viết thẳng lối chia đôi. Trang theo
# tr. 284–285 vì chỉ chỗ ấy có lý lẽ và kiểm nghiệm, và phải nói ra hai chỗ kia.
LOI_DAI_VAN = "Thiên can, địa chi của đại vận tác dụng trong mười năm"
TRANG_DAI_VAN = 284
GIAI_DAI_VAN = ("nên can và chi của vận đều xem cho cả mười năm. Cũng cuốn sách ấy, tr. 281 cho can nặng 70% ở năm năm đầu, chi "
                "nặng 70% ở năm năm sau; tr. 382 chia hẳn mỗi chữ năm năm. Trang theo tr. 284 vì ở đó tác giả nói đã kiểm nghiệm "
                "nhiều lần (tr. 285)")
# Vận trùng dụng thần, hỉ thần hay kỵ thần mà bị một chữ trong lá xung, khắc hoặc hợp (tr. 282, mục 3 và 4).
LOI_VAN_TOT_BI_CHAN = ("Đại vận hoặc lưu niên là hỉ thần hay dụng thần, nhưng bị một chữ nào đó trong mệnh cục xung khắc hay hợp "
                       "chặt hỉ thần, dụng thần của đại vận, lưu niên thì tốt nhưng không thực, cho nên trở thành bình thường.")
LOI_VAN_XAU_BI_CHAN = ("Đại vận hoặc lưu niên là kị thần nhưng có một chữ nào đó xung, khắc mất hoặc hợp chặt kị thần ấy thì xấu "
                       "vừa, tức là trở thành bình thường.")
TRANG_VAN_BI_CHAN = 282
# Can với chi bên trong một đại vận (tr. 123), bốn trường hợp của một câu.
LOI_CAN_CHI_VAN = {
    "can_khac_chi": "Nếu can trên khắc chi dưới thì khí của can trên bị tổn hao",
    "can_sinh_chi": "can trên sinh chi dưới thì khí của can trên bị xì hơi",
    "chi_khac_can": "chi dưới khắc can trên sẽ áp chế khí của can trên",
    "chi_giup_can": "chi dưới sinh cho can trên, hoặc cùng loại với can trên là sinh phù cho khí can trên",
}
TRANG_CAN_CHI_VAN = 123
LOI_MUOI_HAI_CUNG = ("Thứ tự của chúng là: trường sinh, mộc dục, quan đái, lâm quan, đế vượng, suy, bệnh, tử, mộ, "
                     "tuyệt, thai, dưỡng. Mười hai giai đoạn đó biểu thị trạng thái của ngũ hành thể hiện trong "
                     "mười hai chi.")
TRANG_MUOI_HAI_CUNG = 34
LOI_THIEN_CAN_LO = ("Các thiên can thấu ra mười thần, trong dự đoán còn được hiểu là thiên tính lộ ra giống như các "
                    "tính chất của ngũ hành, đại biểu cho tính tình của con người.")
TRANG_THIEN_CAN_LO = 85
LOI_TO_HOP_TRONG_SANG = ("thực (thương) sinh tài, tài sinh quan (sát), quan (sát) sinh ấn, thực thần chế sát, "
                         "thương quan hợp sát, thương quan (thực thần) mang ấn..., đó thường là một trong những "
                         "yếu tố của mệnh phú quý.")
DIEU_KIEN_TO_HOP_TRONG_SANG = ("dưới điều kiện tiên quyết là sự mạnh nhược, vượng suy của Tứ trụ không bị phá vỡ")
TRANG_TO_HOP_TRONG_SANG = 52

# ─── Ngũ hành (tr. 25–27, màu ở tr. 557) ─────────────────────────────────────
NGU_HANH: dict[str, dict] = {
    "mộc": {
        "chu": "Mộc chủ về nhân, tính thẳng, tình ôn hòa.", "trang_chu": 25,
        "phuong": "Đông",
        "nghe": ("Thuộc mộc. Hợp với phương Đông. Có thể làm nghề mộc, nghề giấy, nghề trồng cây, trồng hoa, "
                 "chăm sóc cây non hay các phẩm vật tế lễ, hương liệu hoặc các nghề kinh doanh về các mặt hàng đó."),
        "nghe_ds": ["nghề mộc", "nghề giấy", "trồng cây, trồng hoa", "chăm sóc cây non", "phẩm vật tế lễ", "hương liệu"],
        "mau": "xanh", "loi_mau": "khí mộc thuộc màu xanh",
        "tang": "Mộc: Tương ứng với gan và mật, gân cốt và tứ chi.",
    },
    "hỏa": {
        "chu": "Hỏa chủ về lễ, tính nóng nhưng tình cảm lễ độ.", "trang_chu": 25,
        "phuong": "Nam",
        "nghe": ("Thuộc hỏa. Hợp với phương Nam. Có thể làm các nghề chiếu sáng, quang học, nhiệt độ cao, các dung "
                 "dịch nóng, các chất dễ cháy, các loại dầu, rượu, thực phẩm, thức ăn nóng, nghề cắt tóc hay các đồ "
                 "hóa trang, đồ trang sức, công tác văn nghệ, văn học, văn phòng phẩm, văn hóa, văn nhân, nhà sáng "
                 "tác, biên soạn, nghề giáo viên, thư kí, xuất bản, công vụ và công việc kinh doanh về những mặt đó."),
        "nghe_ds": ["chiếu sáng, quang học", "nhiệt độ cao", "dầu, rượu", "thực phẩm, thức ăn nóng", "cắt tóc",
                    "đồ hóa trang, trang sức", "văn nghệ, văn học", "văn phòng phẩm", "sáng tác, biên soạn",
                    "giáo viên", "thư kí", "xuất bản", "công vụ"],
        "mau": "đỏ", "loi_mau": "khí hoả thuộc màu đỏ",
        "tang": "Hỏa: Tương ứng với các tạng phủ tim và ruột non.",
    },
    "thổ": {
        "chu": "Thổ chủ về tín, tính tình đôn hậu.", "trang_chu": 25,
        "phuong": "vùng giữa",
        "nghe": ("Thuộc thổ. Hợp với vùng giữa, hay ở ngay vùng đó. Có thể làm các nghề về thổ sản, đất đai, ở nông "
                 "thôn, chăn nuôi các loại gia cầm, làm về vải vóc, trang phục, thêu dệt, về đá, về than, về vùng "
                 "núi, về xi măng, kiến trúc, mua bán nhà ở, áo đi mưa, ô dù; đắp đập, sản xuất các loại bình lọ, "
                 "thùng chứa nước, làm người trung gian, môi giới, nghề luật sư, nghề quản lí, buôn bán, thiết kế, "
                 "cố vấn, nghề an táng xây mộ, quản lí nghĩa trang, tăng ni và những công việc, kinh doanh liên "
                 "quan đến các mặt đó."),
        "nghe_ds": ["thổ sản, đất đai", "chăn nuôi gia cầm", "vải vóc, trang phục, thêu dệt", "đá, than, xi măng",
                    "kiến trúc", "mua bán nhà ở", "trung gian, môi giới", "luật sư", "quản lí", "buôn bán",
                    "thiết kế", "cố vấn"],
        "mau": "vàng", "loi_mau": "khí thổ thuộc vàng",
        "tang": "Thổ: Tương ứng với lá lách và dạ dày.",
    },
    "kim": {
        "chu": "Kim chủ về nghĩa, tính tình cương trực, mãnh liệt.", "trang_chu": 25,
        "phuong": "Tây",
        "nghe": ("Thuộc kim. Hợp với phương Tây. Có thể theo đuổi các nghề hoặc kinh doanh có liên quan với vật "
                 "liệu kim loại, tính cách cứng rắn, quyết đoán, biết võ thuật, giám định, là quan thanh liêm, tổng "
                 "quản; làm các nghề về ô tô, giao thông, kim hoàn, công trình, trồng cây; khai thác mỏ, khai thác "
                 "gỗ, nghề về cơ khí."),
        "nghe_ds": ["vật liệu kim loại", "võ thuật", "giám định", "ô tô, giao thông", "kim hoàn", "công trình",
                    "khai thác mỏ", "khai thác gỗ", "cơ khí"],
        "mau": "trắng", "loi_mau": "khí kim thuộc trắng",
        "tang": "Kim: Tương ứng với phổi và ruột già.",
    },
    "thủy": {
        "chu": "Thủy chủ về trí, thông minh hiền lành.", "trang_chu": 26,
        "phuong": "Bắc",
        "nghe": ("Thuộc thủy. Hợp với phương Bắc. Có thể theo các nghề hàng hải, buôn bán những dung dịch không "
                 "cháy, nước đá, các loại cá, thủy sản, thủy lợi, những đồ ướp lạnh, đánh lưới, chỗ nước chảy, cảng "
                 "vịnh, bể bơi, ao hồ, bể tắm."),
        "nghe_ds": ["hàng hải", "nước đá, đồ ướp lạnh", "cá, thủy sản", "thủy lợi", "cảng vịnh", "bể bơi, ao hồ"],
        "mau": "đen", "loi_mau": "khí thuỷ thuộc đen",
        "tang": "Thủy: Tương ứng với thận và bàng quang.",
    },
}
TRANG_NGHE = 26
TRANG_TANG = 27
TRANG_MAU = 557

# ─── Mười thần: việc đại biểu và tâm tính (tr. 87–88) ────────────────────────
MUOI_THAN: dict[str, dict] = {
    "Chính Quan": {
        "ten_sach": "chính quan", "trang": 87,
        "dai_bieu": "Đại biểu cho chức quan, chức vụ, thi cử, bầu cử, học vị, danh dự, địa vị.",
        "tam_tinh": ("chính trực, có tinh thần trách nhiệm, đoan trang, nghiêm túc, làm việc có thứ tự đầu đuôi. "
                     "Nhưng dễ bảo thủ cứng nhắc, thậm chí là người không kiên nghị."),
    },
    "Thất Sát": {
        "ten_sach": "thiên quan (thất sát)", "trang": 87,
        "dai_bieu": "Đại biểu chức vụ về quân cảnh hoặc nghề tư pháp, thi cử, bầu cử.",
        "tam_tinh": ("hào hiệp, năng động, có chí tiến thủ, uy nghiêm, nhanh nhẹn. Nhưng dễ bị kích động, thậm chí "
                     "trở thành người ngang ngược, trụy lạc."),
    },
    "Chính Ấn": {
        "ten_sach": "chính ấn", "trang": 87,
        "dai_bieu": ("Đại biểu cho chức vụ, quyền lợi, học hành nghề nghiệp, học thuật, sự nghiệp, danh dự, địa vị, "
                     "phúc thọ. Còn đại biểu cho tình mẹ."),
        "tam_tinh": ("thông minh, nhân từ, không tham danh lợi, chịu đựng, nhưng ít tính tiến thủ, thậm chí chậm "
                     "chập, trì trệ."),
    },
    "Thiên Ấn": {
        "ten_sach": "thiên ấn", "trang": 87,
        "dai_bieu": ("Đại biểu cho quyền quy trong nghề nghiệp, như nghệ thuật, diễn xuất, y học, luật sư, tôn "
                     "giáo, kĩ thuật, nghề tự do, những thành tích trong dịch vụ."),
        "tam_tinh": ("tinh thông tay nghề, phản ứng nhanh nhạy, nhiều tài nghệ, nhưng dễ cô độc, thiếu tính người, "
                     "thậm chí ích kỉ, ghẻ lạnh."),
    },
    "Tỷ Kiên": {
        "ten_sach": "ngang vai", "trang": 88,
        "dai_bieu": "Đại biểu cho tay chân cấp dưới, bạn bè, đồng nghiệp, cùng phe phái, tranh lợi đoạt tài",
        "tam_tinh": ("chắc chắn, cương nghị, mạo hiểm, dũng cảm, có chí tiến thủ, nhưng dễ cô độc, ít hòa nhập, "
                     "thậm chí cô lập đơn côi."),
    },
    "Kiếp Tài": {
        "ten_sach": "kiếp tài", "trang": 88,
        "dai_bieu": "Đại biểu cho tay chân cấp dưới, bạn bè, v.v...",
        "tam_tinh": ("nhiệt thành, thẳng thắn, ý chí kiên nhẫn, phấn đấu bất khuất, nhưng dễ thiên về mù quáng, "
                     "thiếu lí trí, thậm chí manh động, liều lĩnh."),
    },
    "Thực Thần": {
        "ten_sach": "thực thần", "trang": 88,
        "dai_bieu": "Đại biểu cho phúc thọ, người béo, về hưu, có lộc.",
        "tam_tinh": ("ôn hòa, rộng rãi với mọi người, hiền lành, thân mật, nhưng dễ bề ngoài không thật bụng, "
                     "thậm chí nhút nhát, giả tạo."),
    },
    "Thương Quan": {
        "ten_sach": "thương quan", "trang": 88,
        "dai_bieu": ("Không lợi cho người nhà, cho chồng, bị mất chức, bỏ học, thôi học, mất quyền, mất ngôi, "
                     "không trúng tuyển, không thi đỗ."),
        "tam_tinh": ("thông minh, hoạt bát, tài hoa dồi dào, hiếu thắng, nhưng dễ tuỳ tiện, thiếu sự kiềm chế ràng "
                     "buộc, thậm chí tự do vô chính phủ."),
    },
    "Chính Tài": {
        "ten_sach": "chính tài", "trang": 88,
        "dai_bieu": "Đại biểu cho tài lộc, sản nghiệp, tài vận, tiền lương, tình cảm với vợ.",
        "tam_tinh": ("cần cù, tiết kiệm, chắc chắn, thật thà, nhưng dễ thiên về cẩu thả, thiếu tính tiến thủ, "
                     "thậm chí trở thành nhu nhược, không có tài năng."),
    },
    "Thiên Tài": {
        "ten_sach": "thiên tài", "trang": 88,
        "dai_bieu": "Đại biểu của riêng, trúng thưởng, phát tài nhanh, đánh bạc, tình cảm với cha.",
        "tam_tinh": ("khảng khái, trọng tình, thông minh, nhạy bén, lạc quan, phóng khoáng, nhưng dễ thiên về ba "
                     "hoa, bề ngoài, thiếu sự kiềm chế, thậm chí là người phù phiếm."),
    },
}

# Công năng (tr. 83–85): sách bàn theo sáu nhóm.
CONG_NANG: dict[str, dict] = {
    "Chính Quan": {"trang": 83, "loi": ("Năng lực phù trợ hay áp chế của chính quan là bảo vệ tài, sinh ấn, áp chế "
                                        "thân, khắc chế kiếp.")},
    "Thất Sát": {"trang": 83, "loi": ("Năng lực phù trợ hay áp chế của thất sát: làm tổn hao tài, sinh ấn, công phá "
                                      "thân, khắc chế kiếp.")},
    "tai": {"trang": 84, "loi": ("Năng lực phù trợ hay áp chế của tài tinh: sinh quan sát, làm xì hơi thực thương, "
                                 "áp chế kiêu thần, làm hại chính ấn.")},
    "an": {"trang": 84, "loi": ("Năng lực phù trợ hay áp chế của chính, thiên ấn: sinh thần, làm xì hơi quan sát, "
                                "chống lại thực, thương.")},
    "thuc_thuong": {"trang": 85, "loi": ("Năng lực phù trợ hay áp chế của thương quan, thực thần: làm xì hơi thân, "
                                         "sinh tài, đối địch với thất sát, làm tổn thương quan.")},
    "ti_kiep": {"trang": 85, "loi": ("Năng lực phù hợp hay áp chế của tỉ, kiếp: giúp thân, phù trợ quan sát, hóa xì "
                                     "hơi, đoạt cướp tài.")},
}
NHOM_CONG_NANG = {"Chính Quan": "Chính Quan", "Thất Sát": "Thất Sát", "Chính Tài": "tai", "Thiên Tài": "tai",
                  "Chính Ấn": "an", "Thiên Ấn": "an", "Thực Thần": "thuc_thuong", "Thương Quan": "thuc_thuong",
                  "Tỷ Kiên": "ti_kiep", "Kiếp Tài": "ti_kiep"}

# «Phá thì lập» (tr. 86): A khắc B thì tâm tính của thần ở khoá hiện ra. "tài" = chính tài hoặc thiên tài.
LOI_PHA_THI_LAP = 'Mối quan hệ tâm tính của mười thần là "phá thì lập"'
TRANG_PHA_THI_LAP = 86
PHA_THI_LAP: dict[str, dict] = {
    "Chính Quan": {"a": ("Chính Ấn",), "b": ("Thương Quan",),
                   "loi": "ấn khắc thương, thương không khắc được quan, tâm tính chính quan xuất hiện."},
    "Thất Sát": {"a": ("Thiên Ấn",), "b": ("Thực Thần",),
                 "loi": "Kiêu đoạt thực, thực không chế ngự được sát, tâm tính thất sát xuất hiện."},
    "Chính Ấn": {"a": ("Kiếp Tài",), "b": ("Chính Tài", "Thiên Tài"),
                 "loi": "Kiếp tranh tài, tài không làm tổn thất được ấn, tâm tính chính ấn xuất hiện."},
    "Thiên Ấn": {"a": ("Tỷ Kiên",), "b": ("Chính Tài", "Thiên Tài"),
                 "loi": "Tỉ đoạt tài, tài không khắc được kiêu, tâm tính kiêu thần xuất hiện."},
    "Kiếp Tài": {"a": ("Thương Quan",), "b": ("Chính Quan",),
                 "loi": "Thương khắc quan, quan không chế ngự được kiếp, tâm tính kiếp tài xuất hiện."},
    "Tỷ Kiên": {"a": ("Thực Thần",), "b": ("Thất Sát",),
                "loi": "Thực áp chế sát, sát không chế ngự được ngang vai, tâm tính ngang vai xuất hiện."},
    "Thương Quan": {"a": ("Chính Tài", "Thiên Tài"), "b": ("Chính Ấn",),
                    "loi": "Tài tổn ấn, ấn không khắc được thương, tâm tính thương quan xuất hiện."},
    "Thực Thần": {"a": ("Chính Tài", "Thiên Tài"), "b": ("Thiên Ấn",),
                  "loi": "Tài áp chế kiêu, kiêu không đoạt thực, tâm tính thực thần xuất hiện."},
    "Chính Tài": {"a": ("Chính Quan",), "b": ("Kiếp Tài",),
                  "loi": "Quan khắc kiếp, kiếp không phá được tài, tâm tính chính tài xuất hiện."},
    "Thiên Tài": {"a": ("Thất Sát",), "b": ("Tỷ Kiên",),
                  "loi": "Sát áp chế ngang vai, ngang vai không kiếp được tài, tâm tính thiên tài xuất hiện."},
}

# ─── Tổ hợp mười thần sách có nhắc ───────────────────────────────────────────
TAI = ("Chính Tài", "Thiên Tài")
AN = ("Chính Ấn", "Thiên Ấn")
THUC_THUONG = ("Thực Thần", "Thương Quan")
QUAN_SAT = ("Chính Quan", "Thất Sát")

# Sáu tổ hợp «trong sáng» của tr. 52: sách nói về mười thần LỘ RA trên thiên can.
TO_HOP_TRONG_SANG = (
    {"ma": "thuc_thuong_sinh_tai", "name": "Thực thương sinh tài", "x": THUC_THUONG, "y": TAI},
    {"ma": "tai_sinh_quan_sat", "name": "Tài sinh quan sát", "x": TAI, "y": QUAN_SAT},
    {"ma": "quan_sat_sinh_an", "name": "Quan sát sinh ấn", "x": QUAN_SAT, "y": AN},
    {"ma": "thuc_than_che_sat", "name": "Thực thần chế sát", "x": ("Thực Thần",), "y": ("Thất Sát",)},
    {"ma": "thuong_quan_hop_sat", "name": "Thương quan hợp sát", "x": ("Thương Quan",), "y": ("Thất Sát",),
     "can_hop": True},
    {"ma": "thuc_thuong_mang_an", "name": "Thương quan (thực thần) mang ấn", "x": THUC_THUONG, "y": AN},
)

# Tổ hợp sách bàn riêng ở tiết «Sự vượng, suy của mười thần» (tr. 89–95). Máy chỉ báo khi cả hai thần
# lộ trên can năm, tháng, giờ: sách coi can tàng trong chi là «ẩn chứ không lộ ra» (tr. 85).
TO_HOP_SACH_BAN = (
    {"ma": "sat_an_tuong_sinh", "name": "Sát ấn tương sinh", "loai": "khen", "x": ("Thất Sát",), "y": AN,
     "trang": 91,
     "loi": ("Nếu trong Tứ trụ thân và sát tương đương nhau, sát ấn tương sinh là chủ về công danh hiển đạt, sự "
             "nghiệp phát triển, văn võ song toàn quyền uy nổi tiếng."),
     "dieu_kien_sach": "thân và sát tương đương nhau", "so_do": ("phe_minh", "quan_sat")},
    {"ma": "sat_co_che", "name": "Thất sát có thực thương chế", "loai": "khen", "x": ("Thất Sát",), "y": THUC_THUONG,
     "trang": 90,
     "loi": ("Người có thực thần, thương quan chế ngự chủ về túc trí đa mưu, có quyền uy."),
     "loi_them": ("Tứ trụ có thất sát thì chỉ khi thân, sát tương đương nhau lại có chế mới là tốt."),
     "dieu_kien_sach": "thân, sát tương đương nhau", "so_do": ("phe_minh", "quan_sat")},
    {"ma": "thuong_quan_gap_quan", "name": "Thương quan gặp quan", "loai": "dan", "x": ("Thương Quan",),
     "y": ("Chính Quan",), "trang": 89,
     "loi": "Chính quan sợ nhất là gặp thương quan, là họa bất ngờ trăm đường ập đến.",
     "loi_them": "Nhưng cũng có trường hợp chính quan nhiều mừng gặp được thương quan"},
    {"ma": "quan_sat_hon_tap", "name": "Quan sát hỗn tạp", "loai": "dan", "x": ("Chính Quan",), "y": ("Thất Sát",),
     "trang": "90–91",
     "loi": ("Đã có thiên quan thì không nên có chính quan, nếu không sẽ trở thành quan sát hỗn tạp"),
     "loi_them": ("tốt nhất là thực thần, thương quan hoặc được chế ngự, hoặc hợp mất một quan, hoặc gặp một sát để "
                  "giảm bớt điều xấu.")},
    {"ma": "kieu_than_doat_thuc", "name": "Kiêu thần đoạt thực", "loai": "dan", "x": ("Thiên Ấn",),
     "y": ("Thực Thần",), "trang": 92,
     "loi": ("Mệnh có thiên ấn có thể phù trợ cho thân nhược, nhưng gặp thực thần là mệnh lao dịch vất vả."),
     "loi_them": "Duy chỉ có thiên tài mới có thể giải được các tai ách đó."},
    {"ma": "chinh_tai_kiep_tai", "name": "Chính tài và kiếp tài cùng xuất hiện", "loai": "dan", "x": ("Chính Tài",),
     "y": ("Kiếp Tài",), "trang": 95,
     "loi": ("Chính tài và kiếp tài cùng xuất hiện là trong cuộc đời dễ gặp phải tiêu nhân nên tài bị tổn thất.")},
)
# Không cần hai thần gặp nhau: xét theo số độ của phép chấm điểm.
LOI_TAI_NHIEU_THAN_NHUOC = ("Người tài nhiều thì sợ thân nhược. Người thân mạnh có thể thắng được tài, nhưng thân "
                            "mạnh lại sợ không có tài. Chỉ có thân và tài cân bằng mệnh mới tốt.")
TRANG_TAI_NHIEU_THAN_NHUOC = 95

CHO_SACH_LECH = [
    {"trang": 84, "sach": "«Năng lực phù trợ hay áp chế của chính, thiên ấn: sinh thần…»",
     "may_doc": "Giữ nguyên chữ in. Câu trước đó của sách viết ấn «là cái sinh tôi (nhật can)», nên hiểu là «sinh thân»."},
    {"trang": 95, "sach": "«…dễ gặp phải tiêu nhân nên tài bị tổn thất.»",
     "may_doc": "Giữ nguyên chữ in «tiêu nhân»; hiểu là «tiểu nhân»."},
    {"trang": 87, "sach": "«Đại biểu cho quyền quy trong nghề nghiệp…» (mục thiên ấn)",
     "may_doc": "Giữ nguyên chữ in «quyền quy»."},
    {"trang": 26, "sach": "Mục hành thủy còn viết tiếp «Người đó thường hay phiêu bạt bôn ba… nghề chiêm bốc».",
     "may_doc": "Bài luận chỉ dẫn câu đầu kê các nghề gắn với nước; phần sau lẫn tính người với nghề nên không tách thành danh sách."},
]


def tach_tam_tinh(ten_than: str) -> tuple[str, str]:
    """Tách câu tâm tính của sách thành hai nửa quanh chữ «nhưng» (không thêm bớt chữ)."""
    cau = MUOI_THAN[ten_than]["tam_tinh"]
    for moc in (". Nhưng ", ", nhưng "):
        if moc in cau:
            dau, cuoi = cau.split(moc, 1)
            return dau.strip(), cuoi.strip()
    return cau, ""

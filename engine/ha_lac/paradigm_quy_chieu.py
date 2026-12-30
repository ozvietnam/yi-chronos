"""Paradigm Quy Chiếu — Cross-link quẻ Hà Lạc với case study sử / đời sống.

Paradigm Xuân Cang + PBC (vòng 6, p101-120):
> Mỗi quẻ + hào KHÔNG đứng một mình. Phải đối chiếu với trường hợp cụ thể
> trong sử Tàu, sử Việt, đời sống thường ngày — đó là cách "đọc đồng dạng"
> đúng nghĩa.

Module này gom các case study tìm thấy trong các sách dịch học VN
(Phan Bội Châu phụ chú + Nguyễn Hiến Lê tổng hợp) để LLM có dataset
cụ thể khi diễn giải. KHÔNG predict — chỉ tham chiếu.

Reference: Bát Tự Hà Lạc & Quỹ đạo đời người (Xuân Cang) p.100-120 (vòng 6).
"""

from __future__ import annotations


# Mỗi entry: (que, hao) → list of case studies
# Mỗi case study có: actor, situation, paradigm_lesson, source
PARADIGM_CASES: dict[tuple[str, int], list[dict]] = {
    # ===== Quẻ Tụng =====
    ("Tụng", 0): [
        {
            "actor": "Tục ngữ Việt",
            "situation": "Cái sảy nảy cái ung",
            "paradigm_lesson": (
                "PBC phụ chú quẻ Tụng: Mọi việc tan nát trong thiên hạ — gia đình tan, "
                "vợ chồng la tan, bạn bè xa nhau, chiến tranh các nước, viết 1 hàng chữ một lời nói "
                "— đều vì KHÔNG biết mưu sự lúc ban đầu. Quân tử coi quẻ Tụng → phòng họa từ gốc, "
                "tính toán cẩn thận từ đầu, mối kiện đã không gây ra thì tai họa tự tiêu diệt."
            ),
            "source": "Xuân Cang p.101 (PBC phụ chú quẻ Tụng)",
        },
    ],
    ("Tụng", 2): [
        {
            "actor": "Nguyễn Hoàng / Trịnh Kiểm / Nguyễn Bỉnh Khiêm",
            "situation": (
                "Nguyễn Hoàng (hào 2) muốn kình với Trịnh Kiểm (hào 5), hỏi ý Trạng Trình. "
                "Được câu 'Hoành sơn nhất đái, vạn đại dung thân' → trốn vào Nam, lập Đàng Trong, "
                "nhà Nguyễn truyền đời."
            ),
            "paradigm_lesson": (
                "Hào 2 quẻ Tụng = dưới kiện trên = trứng chọi đá. Không nên — rút lui về thì "
                "không bị tội lỗi. Dưới mà kiện trên khác nào tự mình vơ lấy họa."
            ),
            "source": "Xuân Cang p.102 (PBC phụ chú)",
        },
    ],

    # ===== Quẻ Sư =====
    ("Sư", 0): [
        {
            "actor": "Tổ chức quân đội cổ Việt + Tàu",
            "situation": (
                "Khôn trên Khảm dưới = Đất trên Nước. Khảm hiểm trong Khôn thuận = "
                "'giấu cái hiểm trong cái thuận, gửi việc binh trong việc nông'. "
                "Thời bình làm ruộng, thời loạn làm lính."
            ),
            "paradigm_lesson": (
                "Hào 2 quẻ Sư là TƯỚNG (dương duy nhất). Hào 5 là VUA/CHÍNH ỦY giao toàn quyền. "
                "Xuất quân vì chính nghĩa, để trừ bạo an dân → dân theo (Khôn thuận), "
                "điều khiển được ba quân."
            ),
            "source": "Xuân Cang p.105-106",
        },
    ],
    ("Sư", 6): [
        {
            "actor": "Bành / Kình / Trần Khánh Dư",
            "situation": (
                "Bành, Kình là tiểu nhân nhưng vua Hán dùng đánh được Sở. "
                "Trần Khánh Dư là người bình thường, Trần Hưng Đạo dùng đánh quân Nguyên."
            ),
            "paradigm_lesson": (
                "Hào 6 Sư (khải hoàn): Kẻ tiểu nhân vẫn lập được chiến công. "
                "Nay chỉ nên khen thưởng TIỀN BẠC, CHỚ trao địa vị trọng yếu trong nước. "
                "Cách biến thông của nhà binh — nhưng việc trị nước thì KHÔNG thể vậy."
            ),
            "source": "Xuân Cang p.109 (PBC chỉ rõ thêm)",
        },
    ],

    # ===== Quẻ Tỷ =====
    ("Tỷ", 2): [
        {
            "actor": "Y Doãn / vua Thang + Khổng Minh / Lưu Bị",
            "situation": (
                "Y Doãn chờ vua Thang ba lần dâng lễ. Khổng Minh chờ Lưu Bị ba lần đến lều cỏ "
                "mới chịu ra giúp."
            ),
            "paradigm_lesson": (
                "Hào 2 quẻ Tỷ: 'Đừng đánh mất giá trị mình' — Người có thế lực phải khuất phục "
                "trước người tài đức. Người tài đức không tự khinh rẻ cầu cạnh thế lực. "
                "Nếu hai bên đảo ngược: bên thế lực mắc tội THẤT NHÂN (mất người), "
                "bên tài đức mắc tội THẤT GIÁ (mất giá trị). "
                "→ Tôn trọng nhân cách = duy trì nhân cách của cả một thế giới."
            ),
            "source": "Xuân Cang p.111 (PBC phụ chú)",
        },
    ],

    # ===== Quẻ Tiểu Súc =====
    ("Tiểu Súc", 0): [
        {
            "actor": "Khổng Tử / Mạnh Tử",
            "situation": (
                "Hai vị không gặp thời cho việc làm chính trị — quay đầu viết sách, "
                "lập ngôn, làm kinh muôn đời sau bất hủ."
            ),
            "paradigm_lesson": (
                "Thời Tiểu Súc (chứa nhỏ, ngăn cản nhỏ): chưa thể giương đôi cánh lớn. "
                "Người quân tử KHÔNG bỏ cuộc — TRAU DỒI VĂN ĐỨC, SOẠN SÁCH, LẬP NGÔN. "
                "Người đời sau coi đó là việc lớn, nhưng thánh nhân chỉ xem bằng 'Tiểu Súc' thôi. "
                "→ Bài học tích lũy âm thầm khi chưa tới thời."
            ),
            "source": "Xuân Cang p.114 (Phụ chú Lời Tượng quẻ Tiểu Súc)",
        },
    ],
    ("Tiểu Súc", 6): [
        {
            "actor": "Võ Hậu (đời Đường) / Từ Hi thái hậu (đời Thanh)",
            "situation": (
                "Hào 4 âm — thông minh có tài, mới đầu nhu thuận, được vua sủng ái, che chở. "
                "Lấy lòng người dưới, gây phe đảng, lần lần 'thống lĩnh quần dương', "
                "cả triều đình phải phục tùng. Thịnh cực sắp suy → bọn đại thần khí tiết, "
                "mưu trí mới lật được."
            ),
            "paradigm_lesson": (
                "Hào 6 Tiểu Súc: Trăng sắp đến rằm (âm cực thịnh). Khi 1 hào âm thống lĩnh "
                "5 hào dương đạt cực điểm → phải có người khí tiết mới đảo ngược. "
                "→ Phòng âm thịnh từ sớm — KHÔNG để đến cực rồi mới đối phó."
            ),
            "source": "Xuân Cang p.118 (NHL bàn thêm)",
        },
    ],

    # ===== Quẻ Lý =====
    ("Lý", 1): [
        {
            "actor": "Nhan Diên / Khổng Minh thời chưa ra giúp đời",
            "situation": (
                "Thầy Nhan Diên ở ngõ hẹp. Thầy Khổng Minh đi cày ở Nam Dương. "
                "Hai người rất lẻ loi mà chưa có nơi dùng, vẫn yên vui nuôi chí mình ở nơi vắng vẻ."
            ),
            "paradigm_lesson": (
                "Hào 1 Lý: 'Ở bản chất trong trắng mà với đời thì không có lỗi.' "
                "Mới ra đời, giữ bản chất trong trắng, chưa nhiễm thói đời. "
                "Tùy địa vị mình mà làm đúng nghĩa vụ → không có lỗi."
            ),
            "source": "Xuân Cang p.119 (PBC phụ chú)",
        },
    ],

    # ===== Quẻ Thái =====
    ("Thái", 3): [
        {
            "actor": "Tinh thần Gian Trinh (Phan Bội Châu bình)",
            "situation": (
                "Hào 3 Thái: bất trung, quá cương, ở nội quái, giữa quẻ Thái — đã thịnh cực, "
                "sắp suy, sắp lâm gian nan. Chu Công răn: cứ tin điều chính thì được phúc."
            ),
            "paradigm_lesson": (
                "'Đem thân gánh vác việc đời, phải lấy NHÂN SỰ ĐƯƠNG NHIÊN chống "
                "THIÊN VẬN TỰ NHIÊN.' Tinh thần tạo hoá. Anh hùng tạo thời thế. "
                "Muốn KHÔNG nghiêng → tính trước khi còn bằng. Muốn KHÔNG trở lại → "
                "ngăn trước khi còn đi. 'Gian Trinh' = lấy sức người giằng giữ vận trời."
            ),
            "source": "Xuân Cang p.125 (PBC phụ chú Thái hào 3)",
        },
    ],
    ("Thái", 5): [
        {
            "actor": "Vua Đế Ất (đời Thương) gả em gái",
            "situation": (
                "Hào 5 Thái âm đắc trung, ở chí tôn mà khiêm nhu, ứng hợp hào 2 dương dưới. "
                "Như em gái vua Đế Ất chịu làm vợ một người hiền bình dân."
            ),
            "paradigm_lesson": (
                "Khuất kỷ hạ hiền (quên mình xuống với người hiền) = được phúc rất tốt. "
                "Trên cao mà khiêm nhu xuống thấp → giao thoa hạnh phúc."
            ),
            "source": "Xuân Cang p.126 (PBC)",
        },
    ],
    ("Thái", 6): [
        {
            "actor": "PBC cảm khái (warning lớn về thành-bại)",
            "situation": (
                "Hào 6 cuối Thái — như cái thành sụp xuống, đừng tranh nữa. "
                "'Hành động chính đáng vẫn thất bại và xấu hổ.'"
            ),
            "paradigm_lesson": (
                "'Thái vừa đến cuối cùng tức khắc ra Bĩ. Lầm nên tốn VÔ SỐ CÔNG PHU "
                "mà làm hư chỉ trong CHỐC LÁT; vun đắp biết bao nền tảng mà đánh đổ "
                "chỉ trong nháy mắt. Thành sao khó, bại sao dễ rơi? Phúc sao chậm, "
                "họa sao chóng rơi?' "
                "→ Bảo vệ thành quả tích lũy với hết tâm — đỉnh cao là nơi nguy hiểm nhất."
            ),
            "source": "Xuân Cang p.127 (PBC cảm khái)",
        },
    ],

    # ===== Quẻ Bĩ =====
    ("Bĩ", 0): [
        {
            "actor": "PBC bình tổng quan Thái-Bĩ",
            "situation": (
                "Quân tử-tiểu nhân vẫn thường có ở vũ trụ — chỉ tranh nhau cát cơ quan "
                "tiêu trưởng. Âm tiêu dương trưởng = Thái. Dương tiêu âm trưởng = Bĩ."
            ),
            "paradigm_lesson": (
                "Tiêu/trưởng KHÔNG bỗng chốc — nó TUẦN HOÀN TÍCH LŨY DẦN. "
                "Một giọt nước không ngăn → thành sông hồ. Một cây không đốn → thành rừng. "
                "PHÒNG BỊ phần trưởng của tiểu nhân, BỔ CỨU phần tiêu của quân tử. "
                "'Đường đời làm gì Bĩ mà chẳng Thái' — LẤY CHÍ NGƯỜI XOAY TRỞ MỆNH TRỜI "
                "(lấy nhân sự mà vãn hồi thiên đạo). ← Quan điểm không đoán định cố định."
            ),
            "source": "Xuân Cang p.128-129 (PBC tổng quan)",
        },
    ],
    ("Bĩ", 4): [
        {
            "actor": "Phan Bội Châu bàn chuyển dịch Thái – Bĩ",
            "situation": (
                "Hào 4 Bĩ qua nửa Bĩ — thánh nhân mừng cho Thái sắp đến, "
                "tỏ ý mừng: 'có mệnh trời, không lỗi'."
            ),
            "paradigm_lesson": (
                "Hào 3 Thái = răn quân tử (gian trinh, sợ Bĩ tới). "
                "Hào 4 Bĩ = mừng cho Thái sắp đến. "
                "Từ Thái → Bĩ DỄ → phải lo sẵn. Từ Bĩ → Thái KHÓ → chưa dám vội mừng. "
                "Gặp thời Thái CHỚ COI THƯỜNG (Gian Trinh). "
                "Gặp thời Bĩ LỢI RÌNH CƠ HỘI (có mệnh)."
            ),
            "source": "Xuân Cang p.131 (PBC phụ chú Bĩ hào 4)",
        },
    ],
    ("Bĩ", 5): [
        {
            "actor": "Khổng Tử bình hào 5 Bĩ — tinh thần phòng xa",
            "situation": (
                "Hào 5 Bĩ — đức dương cương trung chính, ngôi chí tôn, Bĩ sắp hết. "
                "Lời hào: 'hãy buộc vào cụm dâu' = làm cho vững chắc thêm."
            ),
            "paradigm_lesson": (
                "Khổng Tử: 'Người quân tử khi YÊN ỔN không quên có thể NGUY; "
                "khi VỮNG không quên có thể MẤT; khi TRỊ không quên có thể LOẠN. "
                "Nhờ vậy thân an, nước nhà giữ vững được.' "
                "→ Tinh thần phòng xa từ đỉnh cao — không lơ là ngay cả khi khó khăn sắp qua."
            ),
            "source": "Xuân Cang p.132",
        },
    ],

    # ===== Quẻ Đồng Nhân =====
    ("Đồng Nhân", 2): [
        {
            "actor": "Phan Bội Châu bàn Đại đồng và Tiểu đồng",
            "situation": (
                "Hào 2 Đồng Nhân: đắc trung đắc chính, nhưng chỉ ứng hợp riêng hào 5 "
                "→ chỉ cùng người trong họ, trong tông phái → xấu hổ."
            ),
            "paradigm_lesson": (
                "Văn Vương phát minh nghĩa Đại đồng (cùng người rộng lớn, tốt). "
                "Riêng hào 2 = Tiểu đồng (cùng người trong tông phái, thẹn). "
                "Nghĩa quẻ + nghĩa hào ĐẮP ĐỔI CHO NHAU — học Dịch phải nhận kỹ CẢ HAI BÊN. "
                "→ Hẹp hòi bè phái KHÔNG bằng đại đồng rộng lớn."
            ),
            "source": "Xuân Cang p.135 (PBC phụ chú)",
        },
    ],

    # ===== Quẻ Khiêm =====
    ("Khiêm", 3): [
        {
            "actor": "Vua Hạ Vũ (Trung Quốc) + George Washington (Hoa Thịnh Đốn, Mỹ)",
            "situation": (
                "Hào 3 Khiêm — hào DƯƠNG DUY NHẤT, có địa vị (trên cùng quẻ nội) + tài năng. "
                "Nhưng KHIÊM TỐN (ở trong quẻ Khiêm), không khoe công."
            ),
            "paradigm_lesson": (
                "LAO KHIÊM (có công lao + nhún nhường): mọi người phục, giữ được địa vị + "
                "đức độ tới cùng. 'Có đức không khoe, làm ơn không cầu báo.' "
                "Đối chiếu chéo ba môn: lối viết ẩn danh trong Tử Vi đồng điệu với Lao Khiêm trong Kinh Dịch và Hà Lạc — "
                "mạch đức độ xuyên suốt 3 môn."
            ),
            "source": "Xuân Cang p.144 (PBC phụ chú)",
        },
    ],

    # ===== Quẻ Dự =====
    ("Dự", 5): [
        {
            "actor": "Sử VN — vua Lê / chúa Trịnh thời Lê Trung Hưng",
            "situation": (
                "Hào 5 Dự âm — ngôi chí tôn nhưng nhu nhược, có hào 4 dương chuyên quyền. "
                "Vua chỉ giữ HƯ VỊ, như người 'bị bệnh dai dẳng không chết'."
            ),
            "paradigm_lesson": (
                "Sau Lê Trung Hưng hơn 200 năm: vua Lê nhu nhược, chúa Trịnh chuyên quyền. "
                "Vua Lê là hoàng đế NGỒI KHÔNG. Đến ngày Trịnh vong → Lê mất. "
                "→ Lời cảnh báo: ở vị trí cao mà nhu nhược, buông quyền thì dễ đánh mất thế chủ động."
            ),
            "source": "Xuân Cang p.149 (PBC phụ chú)",
        },
    ],

    # ===== Quẻ Tùy =====
    ("Tùy", 4): [
        {
            "actor": "Hưng Đạo Vương Trần Quốc Tuấn (sử VN cực đắt)",
            "situation": (
                "Hào 4 Tùy: cận thần được nguyên thủ tin cậy, thiên hạ theo mình. "
                "Quân Mông Cổ 3 lần đánh nước ta — vua thiên đô, Thái thượng hoàng chạy vào Thanh Hóa. "
                "Quyền quân quốc dồn vào tay Đại vương. Nhân tâm nghĩ ngài có thể chuyên quyền cướp nước."
            ),
            "paradigm_lesson": (
                "Ngài VẪN MỘT LÒNG TRUNG với nước. Đánh xong Mông Cổ → rước vua + Thái thượng hoàng về. "
                "Nước đã nguy nhờ ngài mà yên, vua đã bỏ ngôi nhờ ngài mà phục. "
                "Công cao hơn bốn bể, uy chấn trong đời — ngài thủy chung giữ phận nhân thần. "
                "Vương phụ khuyên lấy nước, ngài không nghe. Vua phong tước, ngài chung thân CHẲNG CHO "
                "AI MỘT ĐẠO BẰNG. → Đủ 3 đức: TÍN + NHÂN + TRÍ = Tùy đắc chính."
            ),
            "source": "Xuân Cang p.153-154 (PBC phụ chú)",
        },
    ],
    ("Tùy", 6): [
        {
            "actor": "Điền Hoành (500 nghĩa sĩ) + Lý Tú Thành (3 vạn dân Kim Lăng)",
            "situation": (
                "Hào 6 Tùy 'HANH' (thịnh — khác Càn KHÁNG, Thái LOẠN, Dự MINH). "
                "500 nghĩa sĩ chịu chết theo Điền Hoành, KHÔNG về Hán. "
                "3 vạn nghĩa dân thành Kim Lăng chết với Lý Tú Thành, KHÔNG hàng Mãn Thanh."
            ),
            "paradigm_lesson": (
                "'Khi chưa Tùy phải hết sức cẩn thận lựa chọn. Khi đã Tùy rồi, tự thủy chí chung.' "
                "Tùy về TÂM LÝ (chí hướng), KHÔNG phải Tùy vì hoàn cảnh. "
                "→ Tùy đến cùng cực mới là phải đạo. Khổng Tử: 'Cái nghĩa Tùy Thời lớn vậy thay!'"
            ),
            "source": "Xuân Cang p.155 (PBC phụ chú)",
        },
        {
            "actor": "Vương Mãng (Hán) + Vương An Thạch (Tống)",
            "situation": (
                "Vương Mãng làm cách mạng xã hội rất công bằng, tốt — nhưng QUÁ SỚM → thất bại. "
                "Vương An Thạch (đời Tống) cũng cải cách — thất bại vì KHÔNG HỢP THỜI."
            ),
            "paradigm_lesson": (
                "Khổng Tử: 'Cái nghĩa TÙY THỜI lớn vậy thay!' "
                "→ Đúng đường nhưng sai THỜI = thất bại. Phải đợi thời chín."
            ),
            "source": "Xuân Cang p.151 (NHL giảng)",
        },
    ],

    # ===== Quẻ Cổ =====
    ("Cổ", 0): [
        {
            "actor": "Phan Bội Châu bàn tinh thần «Trì Cổ» (sửa sang nền cũ)",
            "situation": (
                "Thời Cổ = thời ĐỔ NÁT, RẤT XẤU. Mà Lời Kinh lại cho 2 chữ NGUYÊN HANH "
                "(lớn + thông) — tại sao?"
            ),
            "paradigm_lesson": (
                "'Người đời không lo việc đại loạn — lo KHÔNG NGƯỜI dẹp loạn. "
                "Không lo cảnh hiểm — lo KHÔNG CÓ TÀI vượt hiểm. "
                "Người trì cổ có GAN LỚN + TÀI CAO + TẤM LÒNG + TRÍ LO LIỆU → "
                "thời LOẠN chính là đường mở ra cuộc SỬA ĐỔI. Cảnh HIỂM chính là lối đưa đến HÒA BÌNH.' "
                "Lời Tượng: 'Việc đáng làm chẳng việc gì lớn hơn CỔ VŨ KHÍ DÂN + "
                "NUÔI DƯỠNG ĐỨC DÂN + THỨC TỈNH TRÍ DÂN.'"
            ),
            "source": "Xuân Cang p.156-157 (PBC phụ chú)",
        },
    ],

    # ===== Quẻ Lâm =====
    ("Lâm", 2): [
        {
            "actor": "Đông Hán Từ Tử / Trần Phồn / Quách Thái / Lý Ung vs Thập Thường Thị",
            "situation": (
                "Hào 1 + Hào 2 Lâm phải HÀM (cùng tới) thì mới tốt. "
                "Đông Hán: 4 quân tử có thể chế ngự tiểu nhân — nhưng không kết với nhau → "
                "Thập Thường Thị đắc chí, hóa phe đảng gây thiệt lớn."
            ),
            "paradigm_lesson": (
                "'Tâm đồng + lực bất đồng = chẳng phải HÀM. Lực đồng + tâm bất đồng = "
                "cũng chẳng phải HÀM. HÀM thì CÁT, không HÀM thì HUNG.' "
                "→ Quân tử chia phe = tiểu nhân thắng. PHẢI cùng TÂM + cùng LỰC."
            ),
            "source": "Xuân Cang p.162 (PBC phụ chú)",
        },
    ],

    # ===== Quẻ Đại Hữu =====
    ("Đại Hữu", 2): [
        {
            "actor": "Y Doãn (Trung Quốc) + Camillo Cavour (Italia)",
            "situation": (
                "Hào 2 Đại Hữu = hào TỐT NHẤT quẻ — xe lớn chở nặng, đi đâu cũng tới. "
                "Lời hào chỉ ghi VÔ CỮU (không lỗi), không cho chữ tốt-lành — "
                "thánh nhân không dạy người quá đắc ý."
            ),
            "paradigm_lesson": (
                "Y Doãn thề với vua Thang: 'Ta quyết khiến vua làm được như Nghiêu-Thuấn, "
                "khiến dân được như dân Nghiêu-Thuấn.' "
                "Camillo Cavour làm tướng Italia thống nhất nước: 'Nước Italia là vợ của tôi' "
                "— trọn đời không lấy vợ. "
                "→ Tài cao hơn hết, gánh nặng hơn hết = vừa trọn nghĩa vụ thôi. "
                "Không đắc ý dù sở hữu lớn."
            ),
            "source": "Xuân Cang p.139-140 (PBC phụ chú)",
        },
    ],
}


# Ghi chú tham chiếu từ các sách cổ (giữ nguyên khóa tra cứu, văn phong trung lập cho người đọc)
IRON_RULE_CROSS_LINK: dict[str, str] = {
    "Mông_2_3_lần_bói": (
        "Nguyên tắc «bất nghi bất bốc, một việc hỏi một lần» có gốc trực tiếp từ "
        "Trình Di chú quẻ Mông: 'Hỏi tức là bói. Hỏi lại hai ba lần là phiền nhiễu... "
        "cả người hỏi lẫn người trả lời đều rối.' Thiệu Khang Tiết kế thừa nguyên tắc này."
    ),
    "Tiểu_Súc_lập_ngôn": (
        "Thời Tiểu Súc khuyên người học chú trọng bồi đắp tri thức và lập ngôn. "
        "Theo tinh thần Khổng Tử – Mạnh Tử: khi chưa đủ điều kiện mở rộng lớn, "
        "hãy trau dồi văn đức và tích lũy nội lực âm thầm thay vì nóng vội."
    ),
    "Tỷ_không_thất_giá": (
        "Quẻ Tỷ hào 2 nhắc người có năng lực giữ vững lòng tự trọng: "
        "không hạ thấp giá trị bản thân để cầu cạnh bên ngoài; "
        "hãy giữ đạo chính để sự gắn kết đến từ tôn trọng lẫn nhau."
    ),
    "Thái_Bĩ_chong_predict_tinh": (
        "Quẻ Thái (giao thoa) và quẻ Bĩ (cách tuyệt) cho thấy thế sự luôn chuyển hóa, "
        "không đứng yên. Tinh thần từ *Kinh Dịch*, *Hà Lạc* và Phan Bội Châu đều nhấn mạnh "
        "«lấy chí người xoay trở mệnh trời» — đọc đồng dạng để hiểu thời, không đoán định cứng."
    ),
    "Thai_dinh_cao_de_do_vo": (
        "Phan Bội Châu bình hào 6 quẻ Thái: 'Tốn vô số công phu mà làm hư chỉ trong chốc lát; "
        "vun đắp biết bao nền tảng mà đánh đổ chỉ trong nháy mắt.' "
        "Bài học phòng ngừa là luôn giữ kỷ luật và rà soát kỹ ngay khi mọi thứ đang thuận lợi."
    ),
    "Bi_Khong_Tu_defensive": (
        "Khổng Tử bình hào 5 quẻ Bĩ: 'Yên không quên nguy, vững không quên mất, trị không "
        "quên loạn.' Lúc ổn định chính là lúc cần chuẩn bị dự phòng và giữ tỉnh táo nhất."
    ),
    "Dai_Huu_Vo_Cuu_khong_dac_y": (
        "Hào 2 Đại Hữu là hào tốt nhưng lời hào chỉ ghi «vô cữu» (không lỗi). "
        "Người cổ khuyên không quá tự mãn khi đạt thành quả, mà giữ tâm điềm tĩnh và tiếp tục làm việc chắc tay."
    ),
    "Khiem_Lao_Khiem_Mo_xuyen_3_mon": (
        "Hào 3 quẻ Khiêm (Lao Khiêm) nhấn mạnh đức có công mà vẫn nhún nhường, không khoe khoang. "
        "Đây là trục đạo đức gặp lại xuyên suốt cả Kinh Dịch, Tử Vi và Hà Lạc."
    ),
    "Tuy_Hung_Dao_Vuong_paradigm": (
        "Hào 4 quẻ Tùy thường được liên hệ với Trần Hưng Đạo: nắm quyền lớn mà vẫn giữ trọn lòng trung tín. "
        "Trục ứng xử cốt lõi là Tín, Nhân, Trí và giữ đúng giới hạn trách nhiệm."
    ),
    "Tuy_Khong_Tu_Tuy_Thoi": (
        "Khổng Tử khen: 'Tùy thời lớn vậy thay!' Việc đúng nhưng làm sai thời điểm vẫn khó thành. "
        "Kết hợp tinh thần Tiểu Súc (tích lũy chờ thời) và Tùy Thời (chọn đúng lúc) giúp đi đường dài vững hơn."
    ),
    "Co_Tri_Co_Lexicon_paradigm": (
        "Phan Bội Châu bình quẻ Cổ: thời đổ nát vẫn có «nguyên hanh» nếu có gan lớn, tài cao và tấm lòng sửa đổi. "
        "Lời Tượng dạy bồi đắp nền tảng cũ bằng cách cổ vũ tinh thần, nuôi dưỡng đức và thức tỉnh trí."
    ),
    "Lam_Ham_Lam_quan_tu_khong_chia_phe": (
        "Hào 2 quẻ Lâm nhấn mạnh sự đồng lòng: «hàm» (giao cảm, phối hợp) thì cát, chia rẽ thì bất lợi. "
        "Khi giải việc lớn, các bên cần đồng tâm hợp lực thay vì chia phe."
    ),
    "Bi_van_chat_Khong_Tu_paradigm": (
        "Khổng Tử bình quẻ Bí: 'Chất phác hơn văn thì thô; văn hoa hơn chất thì rỗng. "
        "Lấy chất làm nền, văn làm phương tiện, điều hòa cả hai mới bền.' "
        "Cân bằng giữa nội dung thực chất và hình thức rõ ràng là chìa khóa."
    ),
    "FOUNDER_Tiet_TT_hao1_HOC_RONG": (
        "Hào 1 quẻ Tiết: 'Chẳng ra khỏi cổng sân, không lỗi.' "
        "Ở buổi đầu thời Tiết, người vững vàng biết thận trọng, tích lũy kiến thức sâu rộng trước khi hành động lớn."
    ),
    "FOUNDER_TapKham_HT_phu_suy": (
        "Quẻ Tập Khảm tượng trưng cho hai lần hiểm trở: giữ tâm trí ngay thẳng, bền gan vượt qua giai đoạn khó "
        "và chú trọng nâng đỡ phần yếu thay vì chạy theo hào nhoáng nhất thời."
    ),
    "FOUNDER_Tiet_sau_Hoan_paradigm": (
        "Phan Bội Châu bình quẻ Tiết sau quẻ Hoán: sau biến động hay tan rã, cần thiết lập khuôn khổ tiết chế hợp lý "
        "để khôi phục trật tự từng bước một cách bền vững."
    ),
    "Bac_cho_thoi_paradigm": (
        "Quẻ Bác (5 âm 1 dương) khuyên người quân tử biết giữ mình kín đáo, kiên nhẫn chờ thời. "
        "Hào 6 nói «thạc quả bất thực» (quả lớn không ăn hết) — gốc thiện và hạt giống tốt luôn được giữ lại cho chu kỳ sau."
    ),
    "Phuc_duc_NHAN_hat_cay": (
        "Quẻ Phục — trong 384 hào, lời Tượng nhấn mạnh đức «nhân» như hạt giống âm thầm nảy mầm giữa mùa đông. "
        "Phan Bội Châu nhắc: lúc khó khăn nhất cũng là lúc mầm chuyển biến tích cực bắt đầu hình thành."
    ),
    "Vo_Vong_biet_chu_THOI": (
        "Quẻ Vô Vọng — Hồ Văn Phong viết: 'Người khéo học Dịch quý nhất là biết chữ thời.' "
        "Làm việc đúng nghĩa lý với tâm ngay thẳng, không nóng vội tính toán hơn thua trước mắt."
    ),
    "Kinh_Dich_Ket_bang_VI_TE_HY_VONG": (
        "Phan Bội Châu bình quẻ 64 Vị Tế: Kinh Dịch kết thúc bằng «chưa thành» để mở ra hy vọng vô cùng — "
        "xuân chưa đến vẫn chờ hoa nở, việc chưa xong vẫn còn đường tiến. "
        "Khổng Tử dạy: 'Cùng mà ngừng mới loạn, không phải vì lúc cùng mà loạn.'"
    ),
    "Doai_dao_vui_QUEN": (
        "Phan Bội Châu bình quẻ Đoài: niềm vui bền lâu đến từ việc chung tay vượt nhọc nhằn vì lợi ích lâu dài, "
        "biết nhìn xa hơn sự vất vả trước mắt."
    ),
    "Hoan_thuyen_NHAN_TAI": (
        "Phan Bội Châu bình quẻ Hoán: 'Lợi qua sông lớn' là biết dùng thuyền — mà con thuyền đó chính là nhân tài. "
        "Vượt giai đoạn phân tán cần nương tựa vào sự phối hợp của những người có năng lực và tâm huyết."
    ),
    "Trung_Phu_trung_tin_phai_CHINH": (
        "Phan Bội Châu bình quẻ Trung Phu: trung tín phải đi cùng lẽ chính. "
        "Tin nhau vì tư lợi thì dễ lầm đường; giữ tín cùng nhân, trí và chính đạo mới bền vững."
    ),
    "Ky_Te_tam_than_giao": (
        "Lời bàn y học về quẻ Ký Tế xem thân người như trời đất thu nhỏ: tâm – thận giao hòa giúp cơ thể cân bằng. "
        "Giữ nhịp tu dưỡng đều đặn, không bỏ dở giữa chừng, chính là gốc của sự ổn định."
    ),
    "Phe_Hap_Tai_Vi_PBC": (
        "Phan Bội Châu bình quẻ Phệ Hạp: có vị mà thiếu tài thì khó lập công; có tài mà chưa đúng vị thì phải chuẩn bị chờ thời. "
        "Giữ năng lực tương xứng với vị trí và tôn trọng giới hạn trách nhiệm là nguyên tắc căn bản."
    ),
}


def lookup_cases_for(que: str, hao: int) -> list[dict]:
    """Trả về list case studies cho 1 (quẻ, hào). hao=0 = case cho quẻ tổng quát."""
    return PARADIGM_CASES.get((que, hao), [])


def lookup_iron_rule_link(key: str) -> str | None:
    """Trả về cross-link giữa paradigm cổ với Iron Rule của project."""
    return IRON_RULE_CROSS_LINK.get(key)


def get_all_quae_with_cases() -> list[str]:
    """List tất cả quẻ có case study."""
    return sorted({q for q, _ in PARADIGM_CASES.keys()})

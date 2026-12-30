"""Luận giải chuyên sâu cho Kỳ Môn Độn Giáp — chi tiết từng yếu tố và tổ hợp.

Chứa:
- MON_DEEP: 8 môn × tâm pháp / tổ hợp với thần / người hợp dùng / cấm kỵ
- TINH_DEEP: 9 tinh × tâm pháp / tổ hợp với môn / mùa / khí
- THAN_DEEP: 8 thần × tâm pháp / ứng xử / chiến thuật
- COMBO_LUAN_GIAI: các tổ hợp Môn × Tinh × Thần tiêu biểu
- interpret_cell_deep(cell): luận sâu 1 cung trong bàn (cung + môn + tinh + thần)

Nguồn: Đàm Liên Chương I phần IV–V (đọc đồng dạng, không dự đoán cứng).
"""

from typing import Optional


# ─── 8 MÔN — luận sâu từng môn ───
MON_DEEP = {
    "Khai": {
        "tam_phap_ung_xu": (
            "Khi gặp Khai môn: đi thẳng, không quanh co. 'Tứ thông bát đạt' nghĩa là "
            "tự nhiên thông suốt, bạn không cần gượng ép. Nếu vẫn thấy cản trở "
            "thì đó không hẳn là Khai môn thuận, có thể gặp thế 'môn bách' (cung khắc môn)."
        ),
        "combo_voi_than": {
            "Trị Phù": "Khai + Trị Phù = đại cát kép — chủ đường mở lối, đi đến đâu xấu xóa đến đó",
            "Cửu Thiên": "Khai + Cửu Thiên = vươn cao, mở rộng, hợp với bước tiến lớn",
            "Cửu Địa": "Khai + Cửu Địa = mở để ẩn náu, lập căn cứ — hợp thiết lập lâu dài",
            "Lục Hợp": "Khai + Lục Hợp = mở giao tế, môi giới, hợp tác",
            "Thái Âm": "Khai + Thái Âm = mở việc kín đáo, không phô trương",
            "Câu Trần": "Khai + Câu Trần = mở nhưng cẩn thận kẻ đánh bất ngờ",
            "Chu Tước": "Khai + Chu Tước = mở dễ bị lộ tin tức, đề phòng dò la",
            "Đằng Xà": "Khai + Đằng Xà = mở nhưng có ảo giác, dễ bị lừa kỳ quặc",
        },
        "nguoi_co_quy_dung": "Người điều hành, người sáng lập, lãnh đạo mở rộng kinh doanh.",
        "cam_ky": "Tang lễ. Không khai mở vào việc tang.",
        "cau_chu_co_dien": "「開門宜行 — 開門應期不遲疑」 (Khai môn nên đi, ứng kỳ không do dự)",
        "ngu_hanh_chi_tiet": (
            "Khai môn = Kim thần. Cát ở cung Khôn 2 + Cấn 8 (Thổ sinh Kim = Nghĩa). "
            "Hung ở cung Chấn 3 + Tốn 4 (Mộc bị Kim khắc = Kim khắc cung = Bức). "
            "Trung tính ở cung Khảm 1 (Kim sinh Thủy = Hòa — môn xuất khí cho cung)."
        ),
    },
    "Hưu": {
        "tam_phap_ung_xu": (
            "Khi gặp Hưu môn: sum họp, không tranh đấu. 'Hưu' là nghỉ ngơi nhưng "
            "không phải bất động — là 'nghỉ để hợp'. Tốt cho gặp gỡ, đàm phán, "
            "hôn nhân, xây dựng quan hệ."
        ),
        "combo_voi_than": {
            "Lục Hợp": "Hưu + Lục Hợp = hôn nhân cát kép. Cũng tốt môi giới thương mại.",
            "Trị Phù": "Hưu + Trị Phù = sum họp với người trên, gặp quý nhân",
            "Thái Âm": "Hưu + Thái Âm = nghỉ ngơi kín, dưỡng sức, hồi phục",
            "Cửu Thiên": "Hưu + Cửu Thiên = nghỉ để chuẩn bị bứt phá",
            "Cửu Địa": "Hưu + Cửu Địa = nghỉ ẩn náu, củng cố nền tảng",
            "Đằng Xà": "Hưu + Đằng Xà = nghỉ nhưng dễ bất an, cẩn thận lừa dối",
            "Chu Tước": "Hưu + Chu Tước = sum họp dễ gặp tin xấu, thị phi",
            "Câu Trần": "Hưu + Câu Trần = sum họp dây dưa, khó dứt",
        },
        "nguoi_co_quy_dung": "Nhà ngoại giao, người mai mối, cố vấn gia đình, nhân sự.",
        "cam_ky": "Khởi binh. Không dùng Hưu khi cần hành động gấp.",
        "cau_chu_co_dien": "「休門宜求和 — 不宜爭戰」 (Hưu môn nên cầu hòa, không nên tranh)",
        "ngu_hanh_chi_tiet": (
            "Hưu môn = Thủy thần. Cát ở cung Chấn 3 + Tốn 4 (Thủy sinh Mộc = Hòa). "
            "Hung ở cung Ly 9 (Thủy bị Hỏa khắc = Hung, Đàm Liên tr. 39). "
            "Cát ở Khảm 1 (đồng Thủy = Vượng)."
        ),
    },
    "Sinh": {
        "tam_phap_ung_xu": (
            "Khi gặp Sinh môn: khởi đầu, gieo hạt. 'Sinh' là sinh sôi. Tốt cho "
            "việc cần tăng trưởng: trồng cây, mở cửa hàng, kết hôn, "
            "tuyển người, khởi nghiệp."
        ),
        "combo_voi_than": {
            "Cửu Thiên": "Sinh + Cửu Thiên = khởi nghiệp đại cát — gieo to gặt to",
            "Trị Phù": "Sinh + Trị Phù = khởi sự có quý nhân bảo trợ",
            "Lục Hợp": "Sinh + Lục Hợp = khởi việc hợp tác, liên doanh",
            "Cửu Địa": "Sinh + Cửu Địa = khởi ngầm, xây nền lâu dài",
            "Thái Âm": "Sinh + Thái Âm = khởi việc kín, chưa công bố",
            "Câu Trần": "Sinh + Câu Trần = khởi sự bị ràng buộc, hợp đồng dây dưa",
            "Chu Tước": "Sinh + Chu Tước = khởi sự lộ tin trước thời điểm",
            "Đằng Xà": "Sinh + Đằng Xà = khởi sự dễ ảo tưởng, thiếu thực tế",
        },
        "nguoi_co_quy_dung": "Người khởi nghiệp, người làm nông, sản xuất, xây dựng, người mong con.",
        "cam_ky": "Tang lễ. Sinh đối ngược với Tử.",
        "cau_chu_co_dien": "「生門大利 — 求財有得」 (Sinh môn đại lợi, cầu tài có được)",
        "ngu_hanh_chi_tiet": (
            "Sinh môn = Thổ thần. Cát ở cung Ly 9 (Hỏa sinh Thổ = Nghĩa). "
            "Hung ở cung Khảm 1 (Thủy bị Thổ khắc — môn khắc cung, Đàm Liên tr. 39). "
            "Hòa ở cung Càn 6 + Đoài 7 (Thổ sinh Kim)."
        ),
    },
    "Thương": {
        "tam_phap_ung_xu": (
            "Khi gặp Thương môn: tạm dừng xuất hành. Điểm nghịch lý là môn này lại hợp cho đối kháng "
            "trực diện: đòi nợ, kiện tụng, truy bắt kẻ trốn, tranh biện. 'Thương' là tổn "
            "thương — xét thế chủ động giải quyết xung đột chứ không thụ động chịu thiệt."
        ),
        "combo_voi_than": {
            "Cửu Thiên": "Thương + Cửu Thiên = tranh đấu chính nghĩa, lập danh qua thử thách",
            "Câu Trần": "Thương + Câu Trần = hung kép — kiện tụng dây dưa, dễ va chạm",
            "Chu Tước": "Thương + Chu Tước = tổn thương kèm thị phi, lời tiếng xấu",
            "Trị Phù": "Thương + Trị Phù = giữ kỷ cương, xử lý công minh",
            "Lục Hợp": "Thương + Lục Hợp = hòa giải sau xung đột",
            "Cửu Địa": "Thương + Cửu Địa = tổn thương ngầm, không phô ra ngoài",
            "Thái Âm": "Thương + Thái Âm = tổn thương kín, ẩn ức",
            "Đằng Xà": "Thương + Đằng Xà = tổn thương kỳ lạ, lo âu kéo dài",
        },
        "nguoi_co_quy_dung": "Công an, luật sư, thẩm phán, người thu hồi công nợ, người tranh biện.",
        "cam_ky": "Đi xa, kết hôn, xây dựng mới.",
        "cau_chu_co_dien": "「傷門宜捕逃 — 不宜遠行」 (Thương môn nên bắt người bỏ trốn, không nên đi xa)",
        "ngu_hanh_chi_tiet": (
            "Thương môn = Mộc thần. Đại hung ở cung Khôn 2 + Cấn 8 (Mộc khắc Thổ "
            "= Bức, Đàm Liên tr. 39). Cát ở Ly 9 (Mộc sinh Hỏa = Hòa). "
            "Vượng ở Chấn 3 + Tốn 4 (đồng Mộc)."
        ),
    },
    "Đỗ": {
        "tam_phap_ung_xu": (
            "Khi gặp Đỗ môn: đóng kín, bảo mật. 'Đỗ' là chặn lại. Tốt cho ẩn náu, "
            "thiền định, học sâu, bảo vệ thông tin, củng cố nội lực. Đàm Liên chép: 'gặp "
            "quý nhân phù trợ' khi ở Đỗ môn."
        ),
        "combo_voi_than": {
            "Cửu Địa": "Đỗ + Cửu Địa = ẩn náu đại cát (cách cục Địa Giả)",
            "Thái Âm": "Đỗ + Thái Âm = bảo mật kép, giữ kín kế hoạch",
            "Trị Phù": "Đỗ + Trị Phù = đóng cửa thành chờ thời",
            "Cửu Thiên": "Đỗ + Cửu Thiên = ẩn mình để chuẩn bị bứt phá",
            "Lục Hợp": "Đỗ + Lục Hợp = giao tế kín, bí mật",
            "Câu Trần": "Đỗ + Câu Trần = bị bao vây, khó thoát",
            "Chu Tước": "Đỗ + Chu Tước = tin xấu lan kín, đề phòng rò rỉ",
            "Đằng Xà": "Đỗ + Đằng Xà = ẩn kín nhưng dễ bất an",
        },
        "nguoi_co_quy_dung": "Người làm tình báo, cố vấn chiến lược, chuyên gia bảo mật, tu sĩ, người nghiên cứu kín.",
        "cam_ky": "Phô trương, công bố lớn.",
        "cau_chu_co_dien": "「杜門宜隱跡 — 不宜公開」 (Đỗ môn nên ẩn dấu vết, không nên công khai)",
        "ngu_hanh_chi_tiet": (
            "Đỗ môn = Mộc thần. Đại hung ở Khôn 2 + Cấn 8 (Mộc khắc Thổ). "
            "Cát ở Ly 9 (Mộc sinh Hỏa). Vượng ở Chấn + Tốn."
        ),
    },
    "Cảnh": {
        "tam_phap_ung_xu": (
            "Khi gặp Cảnh môn: tỏa sáng ngắn hạn. 'Cảnh' là sáng, dễ thấy. Tốt cho "
            "thi đấu, thuyết trình, biểu diễn ngắn. Đàm Liên gọi là 'bình "
            "môn' — không cát không hung mạnh, phấn chấn nhưng khó bền lâu."
        ),
        "combo_voi_than": {
            "Cửu Thiên": "Cảnh + Cửu Thiên = Đại Giả — dâng kế sách, gặp quý nhân, kết giao ước",
            "Lục Hợp": "Cảnh + Lục Hợp = ký kết hợp đồng, lễ ký kết",
            "Trị Phù": "Cảnh + Trị Phù = phát lệnh chính thức, ban hành",
            "Thái Âm": "Cảnh + Thái Âm = trình bày kín, buổi riêng tư",
            "Cửu Địa": "Cảnh + Cửu Địa = phô diễn nhưng có độ bền vừa phải",
            "Câu Trần": "Cảnh + Câu Trần = dễ vướng tranh chấp, kiện tụng",
            "Chu Tước": "Cảnh + Chu Tước = phô diễn dễ gặp thị phi, lời ra tiếng vào",
            "Đằng Xà": "Cảnh + Đằng Xà = hình ảnh hào nhoáng nhưng thiếu thực chất",
        },
        "nguoi_co_quy_dung": "Vận động viên, nghệ sĩ biểu diễn, diễn giả, thí sinh, người làm truyền thông.",
        "cam_ky": "Cố thủ lâu dài (Cảnh không bền).",
        "cau_chu_co_dien": "「景門宜競技 — 短期勝利」 (Cảnh môn nên thi đấu, thắng ngắn hạn)",
        "ngu_hanh_chi_tiet": (
            "Cảnh môn = Hỏa thần. Tương đối xấu ở Càn 6 + Đoài 7 (Hỏa khắc Kim "
            "= Bức, Đàm Liên tr. 39). Cát ở Khôn 2 + Cấn 8 (Hỏa sinh Thổ = Nghĩa)."
        ),
    },
    "Tử": {
        "tam_phap_ung_xu": (
            "Khi gặp Tử môn: khép lại, không khởi mới. 'Tử' nghĩa là khép lại, kết thúc. Đại "
            "hung cho mọi việc khởi sự nhưng lại hợp cho việc tang lễ và tu sửa phần mộ. Đây là môn "
            "duy nhất có cách dùng ngược chiều thông thường: bất lợi cho việc mở mới nhưng hợp việc an táng."
        ),
        "combo_voi_than": {
            "Cửu Địa": "Tử + Cửu Địa = Quy Giả — tu sửa mộ phần, kết thúc êm đẹp",
            "Thái Âm": "Tử + Thái Âm = an táng kín, lễ tang riêng tư",
            "Trị Phù": "Tử + Trị Phù = chủ lễ trang nghiêm, chính thức",
            "Lục Hợp": "Tử + Lục Hợp = họp gia đình làm lễ, đoàn tụ điếu viếng",
            "Cửu Thiên": "Tử + Cửu Thiên = lễ tưởng niệm lớn, nghi thức trọng thể",
            "Câu Trần": "Tử + Câu Trần = tranh chấp di chúc, thủ tục dây dưa",
            "Chu Tước": "Tử + Chu Tước = dễ phát sinh thị phi, ồn ào",
            "Đằng Xà": "Tử + Đằng Xà = tâm lý bất an, giấc ngủ không yên",
        },
        "nguoi_co_quy_dung": "Người làm dịch vụ tang lễ, luật sư di chúc, nhà khảo cổ nghiên cứu quá khứ.",
        "cam_ky": "Tuyệt đối tránh khởi sự mới và xuất hành cho việc lớn.",
        "cau_chu_co_dien": "「死門宜葬埋 — 不宜出行」 (Tử môn nên an táng, không nên xuất hành)",
        "ngu_hanh_chi_tiet": (
            "Tử môn = Thổ thần. Xấu nhất ở Khảm 1 (Thổ khắc Thủy, Đàm Liên tr. 39). "
            "Cát ở Càn 6 + Đoài 7 (Thổ sinh Kim = Nghĩa). Vượng ở Khôn 2 + Cấn 8."
        ),
    },
    "Kinh": {
        "tam_phap_ung_xu": (
            "Khi gặp Kinh môn: đề phòng bất ngờ, cẩn trọng. 'Kinh' là giật mình, lo sợ. Hung cho "
            "xuất hành nhưng lại hợp cho việc truy tìm: tìm đồ thất lạc, lần dấu vết, bắt người trốn. "
            "Đàm Liên chép: 'mọi việc xảy ra kỳ lạ bất ngờ'."
        ),
        "combo_voi_than": {
            "Cửu Thiên": "Kinh + Cửu Thiên = Nhân Giả — bắt bớ, ràng buộc",
            "Câu Trần": "Kinh + Câu Trần = lo sợ kèm thế bị bao vây, đại hung",
            "Chu Tước": "Kinh + Chu Tước = tin xấu đột ngột, ồn ào bất ngờ",
            "Trị Phù": "Kinh + Trị Phù = tình huống khẩn cấp, cần cứu ứng kịp thời",
            "Lục Hợp": "Kinh + Lục Hợp = bất ngờ nhưng có đường giải hòa",
            "Thái Âm": "Kinh + Thái Âm = lo lắng âm thầm bên trong, dễ đa nghi",
            "Cửu Địa": "Kinh + Cửu Địa = bất ngờ nhưng ẩn tránh được",
            "Đằng Xà": "Kinh + Đằng Xà = hoảng loạn, ác mộng kéo dài",
        },
        "nguoi_co_quy_dung": "Thám tử, người lần dấu vết, tìm đồ thất lạc, lực lượng cứu hộ khẩn cấp.",
        "cam_ky": "Đi xa, làm việc ở xa.",
        "cau_chu_co_dien": "「驚門宜捕亡 — 出行不利」 (Kinh môn nên truy đuổi người trốn, xuất hành bất lợi)",
        "ngu_hanh_chi_tiet": (
            "Kinh môn = Kim thần. Hung cao ở Chấn 3 + Tốn 4 (Mộc khắc Kim = Bức, "
            "Đàm Liên tr. 40). Cát ở Khôn 2 + Cấn 8 (Thổ sinh Kim = Nghĩa). "
            "Vượng ở Càn 6 + Đoài 7."
        ),
    },
}


# ─── 9 TINH — luận sâu từng sao ───
TINH_DEEP = {
    "Thiên Bồng": {
        "tam_phap": (
            "Sao Thủy Tặc. Khi gặp Thiên Bồng: cảnh giác trộm cắp, cám dỗ và "
            "mưu kế ngầm. Ngoại lệ cổ điển: nếu có Sinh môn đi cùng Bính Kỳ hoặc Đinh Kỳ vào mùa Xuân/Hè "
            "thì vẫn có thể làm việc lớn. Hiểu nôm na là biết lọc kỹ rủi ro trước khi dùng."
        ),
        "combo_voi_mon": {
            "Sinh": "Thiên Bồng + Sinh môn = ngoại lệ có điều kiện (cần Bính/Đinh Kỳ và mùa xuân/hè)",
            "Tử": "Thiên Bồng + Tử = đại hung kép, rủi ro chồng rủi ro",
            "Khai": "Thiên Bồng + Khai = mở đường nhưng dễ thất thoát, cần đề phòng",
            "Hưu": "Thiên Bồng + Hưu = nghỉ kín, tránh được rủi ro hao tổn",
            "Cảnh": "Thiên Bồng + Cảnh = phô trương dễ bị dòm ngó, mất mát",
            "Đỗ": "Thiên Bồng + Đỗ = đóng kín đề phòng thất thoát — khá ổn",
            "Kinh": "Thiên Bồng + Kinh = lo sợ mất mát, dễ đa nghi",
            "Thương": "Thiên Bồng + Thương = dễ hao tổn kèm va chạm, đại hung",
        },
        "tinh_chuyen_mon": (
            "Sao gốc: đầu Bắc Đẩu (Thủy). Đứng đầu nhóm hung tinh trong Cửu Tinh. Tuy "
            "nhiên trong Huyền Không Phi Tinh, Nhất Bạch lại là cát tinh ở vận 1 — còn tùy bối cảnh."
        ),
        "mua_chi_tiet": "Xuân (Mộc) + Hạ (Hỏa) thuận hơn (Thủy nuôi Mộc, cân bằng Hỏa); Thu (Kim) + Đông (Thủy) bất lợi (Thủy quá vượng)",
    },
    "Thiên Nhậm": {
        "tam_phap": (
            "Sao tiểu cát. Khi gặp Thiên Nhậm: giữ gìn và đảm nhận trách nhiệm. Tốt cho "
            "việc lâu dài, tích lũy, kết hôn, cầu danh, tu sửa phần mộ. 'Nhậm' nghĩa là "
            "đảm đương, vững chãi và đáng tin."
        ),
        "combo_voi_mon": {
            "Sinh": "Thiên Nhậm + Sinh = khởi đầu bền vững, đại cát kép",
            "Hưu": "Thiên Nhậm + Hưu = sum họp gia đình, hôn nhân chắc chắn",
            "Khai": "Thiên Nhậm + Khai = mở việc lâu dài, xây nền tảng hạ tầng",
            "Cảnh": "Thiên Nhậm + Cảnh = trình bày có sức bền",
            "Thương": "Thiên Nhậm + Thương = có va chạm nhưng vẫn gánh vác được",
            "Đỗ": "Thiên Nhậm + Đỗ = đóng kín để củng cố, bảo trì",
            "Tử": "Thiên Nhậm + Tử = chu toàn việc tang lễ, phần mộ dài hạn",
            "Kinh": "Thiên Nhậm + Kinh = có bất ngờ nhưng vẫn trụ vững",
        },
        "tinh_chuyen_mon": "Sao Thổ. Tượng trưng cho sự bền bỉ và gánh vác. Trong Huyền Không ứng Bát Bạch (cát).",
        "mua_chi_tiet": "Phù hợp mọi mùa (Thổ ổn định).",
    },
    "Thiên Xung": {
        "tam_phap": (
            "Sao võ sĩ tiểu cát. 'Xung' là xông phá, thúc giục. Hợp với việc quyết liệt, "
            "hành động dứt khoát, tranh đấu chính nghĩa. Không nên kết hôn, xây dựng hay "
            "làm ăn thường nhật (Đàm Liên tr. 42: 'đều gặp bất lợi')."
        ),
        "combo_voi_mon": {
            "Thương": "Thiên Xung + Thương = đối diện trực tiếp, xông pha",
            "Kinh": "Thiên Xung + Kinh = tác động bất ngờ, đột ngột",
            "Khai": "Thiên Xung + Khai = mở đường bằng sức bứt phá mạnh",
            "Sinh": "Thiên Xung + Sinh = khởi sự bằng tinh thần quyết liệt",
            "Hưu": "Thiên Xung + Hưu = tạm nghỉ giữa chặng, lấy lại sức",
            "Đỗ": "Thiên Xung + Đỗ = ẩn mình chờ thời ra đòn",
            "Cảnh": "Thiên Xung + Cảnh = thi đấu thể thao, đua tài",
            "Tử": "Thiên Xung + Tử = dễ hao tổn khi tranh chấp, hung",
        },
        "tinh_chuyen_mon": "Sao Mộc. Tượng trưng cho sự xung kích mạnh mẽ.",
        "mua_chi_tiet": "Xuân (đồng Mộc) vượng; Thu (Kim khắc Mộc) suy.",
    },
    "Thiên Phụ": {
        "tam_phap": (
            "Sao đại cát — che chở vạn vật. Tốt cho xuất hành, tu sửa "
            "mồ mả, thăng tiến công việc, di dời, kết hôn, đón khách. "
            "Đàm Liên chép: 'vạn sự cát tường'."
        ),
        "combo_voi_mon": {
            "Khai": "Thiên Phụ + Khai = đại cát kép — xuất hành, mở rộng toàn diện",
            "Sinh": "Thiên Phụ + Sinh = khởi nghiệp có người nâng đỡ",
            "Hưu": "Thiên Phụ + Hưu = sum họp và được trợ giúp, hôn nhân cát",
            "Cảnh": "Thiên Phụ + Cảnh = thể hiện tốt và được ghi nhận",
            "Tử": "Thiên Phụ + Tử = tu sửa phần mộ, giữ nếp tổ tiên",
            "Thương": "Thiên Phụ + Thương = được trợ lực vượt qua tranh chấp",
            "Đỗ": "Thiên Phụ + Đỗ = có người dẫn dắt kín đáo",
            "Kinh": "Thiên Phụ + Kinh = được hỗ trợ giữa khủng hoảng",
        },
        "tinh_chuyen_mon": "Sao Mộc đại cát. Trong Huyền Không ứng Tứ Lục (cát).",
        "mua_chi_tiet": "Xuân và Đông tốt; Thu (Kim khắc Mộc) suy nhẹ.",
    },
    "Thiên Cầm": {
        "tam_phap": (
            "Sao đại cát — trung tâm. Đi cùng Trị Phù (trọng tâm bàn cờ). "
            "Tốt cho đi xa, làm ăn buôn bán, gặp quý nhân, tu sửa mồ mả. "
            "Đàm Liên chép: 'mang về nhiều lợi lộc'."
        ),
        "combo_voi_mon": {
            "Khai": "Thiên Cầm + Khai = đi xa mở rộng, thuận lợi",
            "Sinh": "Thiên Cầm + Sinh = lập trung tâm, đặt trụ sở chính",
            "Hưu": "Thiên Cầm + Hưu = sum họp gia đình quanh người trụ cột",
            "Cảnh": "Thiên Cầm + Cảnh = họp lớn, công bố ở trung tâm",
            "Thương": "Thiên Cầm + Thương = phần cốt lõi dễ chịu tác động, hung",
            "Đỗ": "Thiên Cầm + Đỗ = trung tâm đóng kín, giữ an toàn",
            "Tử": "Thiên Cầm + Tử = trung tâm bị kìm hãm, hung lớn",
            "Kinh": "Thiên Cầm + Kinh = biến động ngay ở khâu trọng tâm",
        },
        "tinh_chuyen_mon": "Sao Thổ trung cung. Tính vững vàng, ít dịch chuyển. Trong Huyền Không ứng Ngũ Hoàng.",
        "mua_chi_tiet": "Mọi mùa ổn định (trung cung).",
    },
    "Thiên Tâm": {
        "tam_phap": (
            "Sao đại cát — y dược. Đàm Liên chép: 'gặp được tiên nhân cho thuốc quý'. "
            "Tốt cho chăm sóc sức khỏe, chữa trị, nghiên cứu sâu. "
            "'Tâm' là trái tim, điểm sáng tinh thần."
        ),
        "combo_voi_mon": {
            "Hưu": "Thiên Tâm + Hưu = Hưu Trá — nghỉ ngơi, điều trị hồi phục",
            "Sinh": "Thiên Tâm + Sinh = khởi sự lĩnh vực sức khỏe, mở phòng khám",
            "Khai": "Thiên Tâm + Khai = mở rộng hoạt động chăm sóc sức khỏe",
            "Đỗ": "Thiên Tâm + Đỗ = tìm hiểu y học cổ truyền, dưỡng sinh kín",
            "Cảnh": "Thiên Tâm + Cảnh = giới thiệu dịch vụ y tế, chăm sóc sức khỏe",
            "Thương": "Thiên Tâm + Thương = trị liệu can thiệp để hồi phục",
            "Tử": "Thiên Tâm + Tử = chăm sóc cuối đời, xoa dịu tinh thần",
            "Kinh": "Thiên Tâm + Kinh = xử lý y tế khẩn cấp",
        },
        "tinh_chuyen_mon": "Sao Kim. Gắn với y dược và tinh thần. Trong Huyền Không ứng Lục Bạch (cát).",
        "mua_chi_tiet": "Đông/Thu (Kim vượng hoặc Thủy sinh Kim) thuận; Xuân/Hạ suy hơn.",
    },
    "Thiên Trụ": {
        "tam_phap": (
            "Sao tiểu hung. Đàm Liên dặn rõ: không nên xuất hành hay làm "
            "kinh doanh lớn, dễ gặp trở ngại liên tiếp. "
            "'Trụ' là cột, giữ nguyên vị trí — nhưng cố thủ trong thế bất lợi."
        ),
        "combo_voi_mon": {
            "Đỗ": "Thiên Trụ + Đỗ = cố thủ kín đáo, giữ thế phòng vệ",
            "Hưu": "Thiên Trụ + Hưu = nghỉ tại chỗ, chưa nên di chuyển",
            "Khai": "Thiên Trụ + Khai = mở việc nhưng hay gặp cản trở",
            "Sinh": "Thiên Trụ + Sinh = khởi sự dễ bị chững lại",
            "Cảnh": "Thiên Trụ + Cảnh = thể hiện ra ngoài dễ bị nghẽn",
            "Thương": "Thiên Trụ + Thương = vừa bị cản vừa va chạm → hung",
            "Tử": "Thiên Trụ + Tử = bế tắc kéo dài",
            "Kinh": "Thiên Trụ + Kinh = lo sợ đến mức khó quyết đoán",
        },
        "tinh_chuyen_mon": "Sao Kim hung. Trong Huyền Không ứng Thất Xích.",
        "mua_chi_tiet": "Mọi mùa đều suy nhẹ (sao hung).",
    },
    "Thiên Anh": {
        "tam_phap": (
            "Sao tiểu hung. Đàm Liên chép: không nên kết hôn, đi xa, di dời; cầu danh, "
            "cầu tài dễ hụt kết quả. 'Anh' là rực rỡ — "
            "nhưng rực rỡ bề ngoài, dễ hư danh và nóng vội."
        ),
        "combo_voi_mon": {
            "Cảnh": "Thiên Anh + Cảnh = phô trương rực rỡ nhưng thiếu bền vững",
            "Khai": "Thiên Anh + Khai = mở đường nhưng dễ rơi vào hư danh",
            "Sinh": "Thiên Anh + Sinh = khởi sự nặng hình thức",
            "Hưu": "Thiên Anh + Hưu = nghỉ mà vẫn bận tâm tiếng tăm, dễ mệt",
            "Tử": "Thiên Anh + Tử = đại hung — mất uy tín, dễ vướng ồn ào lớn",
            "Đỗ": "Thiên Anh + Đỗ = muốn ẩn nhưng vẫn khó kín đáo",
            "Thương": "Thiên Anh + Thương = nổi tiếng kèm tranh cãi gay gắt",
            "Kinh": "Thiên Anh + Kinh = tai tiếng bất ngờ",
        },
        "tinh_chuyen_mon": "Sao Hỏa hung. Trong Huyền Không ứng Cửu Tử (khác nhau tùy vận).",
        "mua_chi_tiet": "Hạ (đồng Hỏa) vượng nhưng dễ nóng nảy; Thu/Đông suy.",
    },
    "Thiên Nhuế": {
        "tam_phap": (
            "Sao đại hung — bệnh tinh. Đàm Liên dặn: không nên xuất hành. "
            "Điểm nghịch lý là vẫn thuận để kết giao bạn bè, thầy cô nhưng không hợp "
            "kết hôn, di dời, kiện tụng hay xây dựng."
        ),
        "combo_voi_mon": {
            "Đỗ": "Thiên Nhuế + Đỗ = bệnh ẩn khó phát hiện sớm",
            "Hưu": "Thiên Nhuế + Hưu = nghỉ ngơi vì sức khỏe giảm",
            "Tử": "Thiên Nhuế + Tử = cần đặc biệt chú ý sức khỏe và việc tang",
            "Khai": "Thiên Nhuế + Khai = mở rộng nhưng sức lực không theo kịp",
            "Sinh": "Thiên Nhuế + Sinh = cần lưu tâm thể trạng người nhà",
            "Cảnh": "Thiên Nhuế + Cảnh = đi khám, theo dõi sức khỏe",
            "Thương": "Thiên Nhuế + Thương = sức khỏe suy kèm va chạm",
            "Kinh": "Thiên Nhuế + Kinh = tình huống sức khỏe cần cấp cứu",
        },
        "tinh_chuyen_mon": "Sao Thổ hung — chủ về sức khỏe. Trong Huyền Không ứng Nhị Hắc.",
        "mua_chi_tiet": "Đông/Thu đỡ hơn; Hạ/Xuân cần giữ gìn kỹ hơn.",
    },
}


# ─── 8 THẦN — luận sâu từng thần ───
THAN_DEEP = {
    "Trị Phù": {
        "tam_phap_ung_xu": (
            "Khi gặp Trị Phù: phát huy điểm tựa chính. Trị Phù là thần đứng đầu — đi đến đâu "
            "khí xấu dịu đến đó. 'Có việc gấp xuất phát từ đây' nghĩa là trục cứu ứng. "
            "Hành động: giữ tâm tĩnh và nhìn về hướng Trị Phù khi gặp chuyện khó."
        ),
        "chien_thuat": "Ứng cứu kịp thời, giữ kỷ cương, dựa vào người đứng đầu đáng tin",
        "cam_ky": "Không có (Trị Phù chủ về cát lành)",
        "modern_application": (
            "Ứng dụng đời sống: 'Trị Phù' tượng trưng cho điểm tựa bảo hộ. Khi gặp tình huống gấp, "
            "bình tâm giữ vững trục quyết định sẽ giúp đầu óc sáng rõ hơn. Trong công việc, đó là "
            "nguyên tắc trao quyền rõ ràng để chuyện khẩn được báo thẳng lên người chịu trách nhiệm."
        ),
    },
    "Đằng Xà": {
        "tam_phap_ung_xu": (
            "Khi gặp Đằng Xà: đề phòng chuyện kỳ quặc, bất an, lời hứa ảo. 'Đằng Xà' là rắn "
            "bay — biến hóa khó lường. Hành động: không vội tin lời ngọt hay hứa hẹn quá đẹp."
        ),
        "chien_thuat": "Phòng tin đồn, lừa đảo, kỳ vọng thiếu cơ sở",
        "cam_ky": "Tin người lạ quá nhanh, quyết định khi thông tin còn mơ hồ",
        "modern_application": (
            "Ứng dụng đời sống: 'Đằng Xà' nhắc cảnh giác với lời dụ dỗ và lừa đảo. Đề phòng tin nhắn giả, "
            "cam kết miệng thiếu bằng chứng. Trong làm ăn, không dựa vào lời hứa suông cho đến khi "
            "văn bản được ký kết rõ ràng — bám sự thật thay vì cảm xúc."
        ),
    },
    "Thái Âm": {
        "tam_phap_ung_xu": (
            "Khi gặp Thái Âm: giữ kín, điềm tĩnh, bảo hộ âm thầm. 'Thái Âm' là mặt trăng che chở "
            "kín đáo. Đàm Liên chép: 'đóng cửa thành cho quân lính nghỉ ngơi'. Hành động: "
            "không phô trương, chuẩn bị kỹ phía sau và dưỡng sức."
        ),
        "chien_thuat": "Ẩn mình, chuẩn bị kỹ, dưỡng sức, luôn có phương án dự phòng",
        "cam_ky": "Phô diễn, công bố quá sớm",
        "modern_application": (
            "Ứng dụng đời sống: 'Thái Âm' gợi ý giai đoạn âm thầm rèn giũa — hoàn thiện sản phẩm "
            "và nội lực trước khi công bố rộng rãi. Hợp với nghỉ dưỡng, học sâu và kiên nhẫn dài hơi."
        ),
    },
    "Lục Hợp": {
        "tam_phap_ung_xu": (
            "Khi gặp Lục Hợp: hòa hợp, mai mối, kết nối. 'Lục Hợp' là thần bảo vệ ôn hòa. "
            "Đàm Liên chép: 'giới thiệu người môi giới hôn nhân, thương mại, kết hôn, "
            "kết giao bạn bè'. Hành động: kết nối, gặp gỡ, hòa giải."
        ),
        "chien_thuat": "Hòa giải, hôn nhân, hợp tác liên doanh, bắt tay đồng hành",
        "cam_ky": "Xung đột trực diện, tranh cãi gay gắt",
        "modern_application": (
            "Ứng dụng đời sống: 'Lục Hợp' là biểu tượng của sự kết nối. Hướng có Lục Hợp thuận cho "
            "việc gặp gỡ đối tác làm ăn, kết giao bạn bè, bàn chuyện hôn nhân hay ký kết hợp đồng "
            "cùng nhà đầu tư, người đồng hành."
        ),
    },
    "Câu Trần": {
        "tam_phap_ung_xu": (
            "Khi gặp Câu Trần: đề phòng đòn bất ngờ. 'Câu Trần' là thần chủ cản trở. "
            "Đàm Liên dặn: 'đề phòng kẻ địch đánh bất ngờ'. Hành động: "
            "nâng cao cảnh giác, không chủ quan."
        ),
        "chien_thuat": "Phòng thủ, rà soát kỹ, đánh giá sớm rủi ro",
        "cam_ky": "Lơ là cảnh giác, tin tưởng mù quáng",
        "modern_application": (
            "Ứng dụng đời sống: 'Câu Trần' nhắc để mắt tới rủi ro cạnh tranh và cản trở bất ngờ. "
            "Trong công việc, nên định kỳ rà soát đối thủ, kiểm tra an toàn quy trình và giữ thế chủ động."
        ),
    },
    "Chu Tước": {
        "tam_phap_ung_xu": (
            "Khi gặp Chu Tước: đề phòng thất thoát thông tin. 'Chu Tước' là thần tranh đoạt, "
            "miệng tiếng. Đàm Liên dặn: 'đề phòng mật thám, trộm cắp, mất mát'. Hành động: "
            "bảo mật thông tin, giữ lời kín kẽ với người mới quen."
        ),
        "chien_thuat": "Bảo mật thông tin, bảo vệ dữ liệu, thỏa thuận giữ kín, trao đổi an toàn",
        "cam_ky": "Khoe bí mật, công khai chuyện nội bộ",
        "modern_application": (
            "Ứng dụng đời sống: 'Chu Tước' cảnh báo nguy cơ rò rỉ dữ liệu và mất bí mật nghề nghiệp. "
            "Khi trao đổi với đối tác tiềm năng, nên ký thỏa thuận bảo mật rõ ràng và giữ kín "
            "tài liệu nhạy cảm."
        ),
    },
    "Cửu Địa": {
        "tam_phap_ung_xu": (
            "Khi gặp Cửu Địa: tĩnh tâm, xây nền vững. 'Cửu Địa' là mẹ vạn vật, "
            "kiên cố, tính tĩnh. Đàm Liên chép: 'phòng thủ binh tướng'. Hành động: "
            "củng cố gốc rễ, giữ chắc thành quả, làm việc chiều sâu."
        ),
        "chien_thuat": "Xây nền móng, củng cố nội lực, tập trung chiều sâu",
        "cam_ky": "Mở rộng mạo hiểm, làm qua loa bề mặt",
        "modern_application": (
            "Ứng dụng đời sống: 'Cửu Địa' tượng trưng cho việc đào sâu lợi thế bền vững "
            "(tri thức, thương hiệu, mối quan hệ lõi). Ưu tiên làm chắc từng nền tảng hơn là "
            "vội vàng phô trương ra ngoài."
        ),
    },
    "Cửu Thiên": {
        "tam_phap_ung_xu": (
            "Khi gặp Cửu Thiên: vươn cao, tiến bước. 'Cửu Thiên' là cha vạn vật, "
            "hùng dũng, tính động. Đàm Liên chép: 'sắp xếp binh lính chiến đấu'. "
            "Hành động: bứt phá, đi xa, khởi động kế hoạch lớn."
        ),
        "chien_thuat": "Mở rộng, ra mắt, tăng quy mô, tiến công có kế hoạch",
        "cam_ky": "Cố thủ quá lâu, lùi bước khi thời đã thuận",
        "modern_application": (
            "Ứng dụng đời sống: 'Cửu Thiên' tượng trưng cho nhịp tăng trưởng và mở rộng. "
            "Thích hợp khi đã có nền móng vững và muốn đưa dự án tiến ra thị trường lớn hơn."
        ),
    },
}


# ─── CÁC TỔ HỢP LUẬN GIẢI — Môn × Tinh × Thần ───
COMBO_LUAN_GIAI = {
    # ════════ TỔ HỢP CÁT ════════
    "Khai_TrieuPhu_CuuThien": {
        "name": "Khai môn + Thiên Phụ + Cửu Thiên",
        "loai": "đại cát kép",
        "luan": "Mở đường + phù trợ + vươn cao. Tổ hợp rất thuận của Kỳ Môn cho bước mở rộng. "
                "Ứng dụng hiện đại: thuận lợi khi ra mắt quy mô lớn với sự đồng hành của người dẫn dắt và đội ngũ vững.",
        "khi_dung": "Ra mắt lớn, mở rộng thị trường, tiến bước dài",
    },
    "Sinh_ThienTam_LucHop": {
        "name": "Sinh môn + Thiên Tâm + Lục Hợp",
        "loai": "đại cát",
        "luan": "Khởi đầu + y dược + hòa hợp. Biến thể Hưu Trá — 'uống thuốc trị "
                "bệnh' (Đàm Liên tr. 45). Hợp lập cơ sở chăm sóc sức khỏe, y học hiện đại hay tư vấn sức khỏe từ xa.",
        "khi_dung": "Khởi nghiệp y tế, chăm sóc sức khỏe, trị liệu",
    },
    "Hưu_ThienNham_LucHop": {
        "name": "Hưu môn + Thiên Nhậm + Lục Hợp",
        "loai": "đại cát",
        "luan": "Sum họp + lâu dài + hòa hợp. Tổ hợp hôn nhân đại cát: hội đủ sum họp (Hưu), "
                "bền vững (Nhậm) và kết nối hòa thuận (Lục Hợp).",
        "khi_dung": "Kết hôn, lễ kỷ niệm, họp mặt gia đình quan trọng",
    },
    "Khai_ThienCam_TriPhu": {
        "name": "Khai môn + Thiên Cầm + Trị Phù",
        "loai": "đại cát kép",
        "luan": "Mở đường + trung tâm + chủ tể. Gần giống thế 'Thanh Long Hồi Thủ' — "
                "bình an, vững vàng. Trị Phù giữ trọng tâm là cấu trúc rất sáng.",
        "khi_dung": "Lập trụ sở chính, lễ khai trương lớn",
    },
    "Canh_ThienPhu_CuuThien": {
        "name": "Cảnh môn + Thiên Phụ + Cửu Thiên",
        "loai": "đại cát",
        "luan": "Tỏa sáng + phù trợ + vươn cao. Thế 'Đại Giả' cổ điển — "
                "'gặp quý nhân, dâng kế sách, phát lệnh, kết giao ước'. Hợp trình bày, ký kết, phát biểu quan trọng.",
        "khi_dung": "Thuyết trình gọi vốn, phát biểu chính, ký hợp đồng quan trọng",
    },
    "Do_ThienNham_CuuDia": {
        "name": "Đỗ môn + Thiên Nhậm + Cửu Địa",
        "loai": "cát",
        "luan": "Đóng kín + lâu dài + ẩn náu. Thế 'Địa Giả' cổ điển — 'ẩn mình "
                "lánh nạn, thăm dò, điều tra'. Hợp giai đoạn nghiên cứu sâu, phát triển sản phẩm âm thầm.",
        "khi_dung": "Nghiên cứu chuyên sâu, chuẩn bị dự án kín đáo",
    },
    "Khai_Bính_Ất": {
        "name": "Khai môn + Thiên Bàn Bính + Địa Bàn Ất",
        "loai": "đại cát hiếm",
        "luan": "Khai môn kèm hai Tam Kỳ kề nhau (Bính trên Thiên + Ất dưới Địa). "
                "Cấu trúc 'ánh sáng đôi mở cửa', khá hiếm gặp. Hợp lúc bạn muốn bước ra tỏa sáng rõ nét.",
        "khi_dung": "Ra mắt thương hiệu cá nhân, công bố dự án mới",
    },

    # ════════ TỔ HỢP HUNG ════════
    "Tu_ThienAnh_DangXa": {
        "name": "Tử môn + Thiên Anh + Đằng Xà",
        "loai": "đại hung kép",
        "luan": "Khép lại + hư danh + ảo tưởng. Tổ hợp bất lợi mạnh cho việc lập nghiệp: "
                "dễ gặp dự án thiếu thực chất, hứa hẹn ảo. Nên tránh khởi sự.",
        "khi_dung": "(Nên tránh lập nghiệp, kết hôn hoặc di dời)",
    },
    "Thuong_ThienBong_CauTran": {
        "name": "Thương môn + Thiên Bồng + Câu Trần",
        "loai": "đại hung",
        "luan": "Tổn thương + thất thoát + cản trở bất ngờ. Dễ gặp va chạm kèm tranh chấp kéo dài. "
                "Nên ưu tiên phòng thủ, kiểm soát rủi ro và khoan mở rộng.",
        "khi_dung": "(Ưu tiên phòng thủ, chưa nên mở rộng)",
    },
    "Kinh_ThienNhue_ChuTuoc": {
        "name": "Kinh môn + Thiên Nhuế + Chu Tước",
        "loai": "đại hung",
        "luan": "Giật mình + bệnh + rò rỉ thông tin. Ba yếu tố cùng gây áp lực: sức khỏe giảm, "
                "khủng hoảng truyền thông và lộ dữ liệu. Cần ưu tiên xử lý khẩn cấp và nhờ hỗ trợ.",
        "khi_dung": "(Chế độ phòng ngừa khẩn cấp — gọi hỗ trợ kịp thời)",
    },
    "Tu_ThienBong_DangXa": {
        "name": "Tử môn + Thiên Bồng + Đằng Xà",
        "loai": "đại hung",
        "luan": "Khép lại + thất thoát + ảo tưởng. Tổ hợp rất bất lợi cho đầu tư hoặc "
                "hợp tác mới với người chưa đủ tin cậy.",
        "khi_dung": "(Tránh đầu tư hoặc hợp tác mới vội vàng)",
    },

    # ════════ TỔ HỢP NGHỊCH LÝ (cát–hung đan xen) ════════
    "Sinh_ThienBong": {
        "name": "Sinh môn + Thiên Bồng (nghịch lý)",
        "loai": "có điều kiện",
        "luan": "Sinh đại cát đi kèm Bồng đại hung. Đàm Liên chép: 'nếu gặp "
                "Sinh môn + Bính Kỳ/Đinh Kỳ vào mùa Xuân/Hè thì vẫn có thể làm việc lớn'. "
                "Cửa sinh có rủi ro nên cần người đồng hành minh bạch.",
        "khi_dung": "Khởi sự khi có đối tác minh bạch (Bính/Đinh) vào mùa xuân/hè",
    },
    "Khai_KimKhac": {
        "name": "Khai môn ở cung Chấn/Tốn (Kim khắc)",
        "loai": "suy có điều kiện",
        "luan": "Khai môn (Kim) ở cung Chấn/Tốn (Mộc) → thế 'môn bách'. "
                "Đàm Liên chép: 'không hề may mắn chút nào'. Dù là Khai môn vẫn bị giảm lực.",
        "khi_dung": "(Tránh khởi sự lớn ở Đông/Đông Nam khi gặp Khai + Mộc)",
    },
    "ThienAnh_TheoCung": {
        "name": "Thiên Anh ở cung Hỏa (Ly) hay Kim (Càn/Đoài)",
        "loai": "có điều kiện",
        "luan": "Thiên Anh thuộc Hỏa. Ở cung Ly (Hỏa) đồng vượng nhưng dễ hư danh phình to. "
                "Ở cung Càn/Đoài (Kim) Hỏa khắc Kim nên dễ tự hao tổn. Dù ở đâu vẫn cần giữ tỉnh táo.",
        "khi_dung": "(Tránh chạy theo hư danh ở cung có Thiên Anh)",
    },
}


def interpret_cell_deep(
    cung_vn: str,
    mon_vn: Optional[str] = None,
    tinh_vn: Optional[str] = None,
    than_vn: Optional[str] = None,
    thien_can: Optional[str] = None,
    dia_can: Optional[str] = None,
) -> dict:
    """Luận sâu 1 cung trong bàn Kỳ Môn Độn Giáp — kết hợp môn + tinh + thần."""
    result = {
        "cung": cung_vn,
        "elements": [],
        "mon_deep": None,
        "tinh_deep": None,
        "than_deep": None,
        "triple_combo": [],
        "overall_assessment": "",
    }

    if mon_vn and mon_vn in MON_DEEP:
        mon_d = MON_DEEP[mon_vn].copy()
        if than_vn and than_vn in mon_d.get("combo_voi_than", {}):
            mon_d["combo_with_current_than"] = {
                "than": than_vn,
                "luan": mon_d["combo_voi_than"][than_vn],
            }
        result["mon_deep"] = mon_d
        result["elements"].append(("Môn", mon_vn))

    if tinh_vn and tinh_vn in TINH_DEEP:
        tinh_d = TINH_DEEP[tinh_vn].copy()
        if mon_vn and mon_vn in tinh_d.get("combo_voi_mon", {}):
            tinh_d["combo_with_current_mon"] = {
                "mon": mon_vn,
                "luan": tinh_d["combo_voi_mon"][mon_vn],
            }
        result["tinh_deep"] = tinh_d
        result["elements"].append(("Tinh", tinh_vn))

    if than_vn and than_vn in THAN_DEEP:
        result["than_deep"] = THAN_DEEP[than_vn].copy()
        result["elements"].append(("Thần", than_vn))

    if mon_vn and tinh_vn and than_vn:
        for combo_id, combo in COMBO_LUAN_GIAI.items():
            name = combo["name"]
            if (mon_vn in name and tinh_vn.replace("Thiên ", "") in name
                and than_vn in name):
                result["triple_combo"].append({"id": combo_id, **combo})

    parts = []
    if result["mon_deep"]:
        parts.append(f"Môn {mon_vn}: {result['mon_deep'].get('tam_phap_ung_xu', '')[:80]}")
    if result["tinh_deep"]:
        parts.append(f"Tinh {tinh_vn}: {result['tinh_deep'].get('tam_phap', '')[:80]}")
    if result["than_deep"]:
        parts.append(f"Thần {than_vn}: {result['than_deep'].get('tam_phap_ung_xu', '')[:80]}")
    if result["triple_combo"]:
        parts.append(f"⚡ Phát hiện tổ hợp ba yếu tố: {result['triple_combo'][0]['name']}")
    result["overall_assessment"] = " | ".join(parts)

    return result


def list_combo_patterns() -> list[dict]:
    """Liệt kê toàn bộ tổ hợp mẫu để tra cứu trên giao diện."""
    return [{"id": k, **v} for k, v in COMBO_LUAN_GIAI.items()]

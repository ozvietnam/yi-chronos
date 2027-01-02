"""Bài luận tổng hợp của trang Tứ Trụ: ghép phép tính của máy với câu sách khớp lá.

Mỗi khoá trong kết quả đều có chỗ dùng (trang, bản PDF hoặc phần hỏi đáp). Lời luận nằm ở `luan_theo_sach.py`,
`so_luan.py`, `so_doi_song.py`, mỗi câu kèm trang sách. Ngày 24/12/2026 bỏ mười tám khối cũ (thông quan, tứ trụ khô, chấn
đoài, khảm ly, nhị khí…) vì không nơi nào đọc và lời của chúng do máy tự đặt.
"""

from __future__ import annotations

import re

# ─── Các mục hiện trên trang: ghép từ phép tính và lời sách (xem luan_theo_sach.py, so_luan.py) ──────────────

from .constants import BRANCH_ELEMENT, ELEMENT_CONTROLS, ELEMENT_GENERATES, STEM_ELEMENT
from .do_vuong import TEN_NHOM
from .luan_theo_sach import (
    PARADIGM_GUARD,
    bo_huong_recommendations as _bo_huong_recommendations,
    compose_closing as _compose_closing_theo_sach,
    compose_overview as _compose_overview,
    detect_favorable_combinations as _detect_favorable_combinations,
    detect_warnings as _detect_warnings,
    luan_cach_cuc as _luan_cach_cuc,
    luan_cuong_do as _luan_cuong_do,
    luan_dai_van_current as _luan_dai_van_current,
    luan_dung_than as _luan_dung_than,
    luan_extreme_pattern as _luan_extreme_pattern,
    luan_ngu_hanh as _luan_ngu_hanh,
    luan_than_sat as _luan_than_sat,
    luan_thap_than_pattern as _luan_thap_than_pattern,
    luan_truong_sinh as _luan_truong_sinh,
)

_TEN_TRU = {"year": "năm", "month": "tháng", "day": "ngày", "hour": "giờ"}
_CAC_TRU = ("year", "month", "day", "hour")
_THU_TU_HANH = ("mộc", "hỏa", "thổ", "kim", "thủy")

_CAN_HINH_TUONG: dict[str, str] = {
    "Giáp": "dáng cây lớn vươn thẳng, trọng trục xương sống và chí hướng dài hơi",
    "Ất": "nét dây leo uyển chuyển, thích nghi mềm mà sức bền âm ỉ",
    "Bính": "ánh dương tỏa rộng, thiên về nhiệt lượng, minh bạch và sức lan tỏa",
    "Đinh": "ngọn lửa đèn tụ ấm, tinh tế, soi sâu vào từng chi tiết",
    "Mậu": "khối núi đất dày, giữ ổn định, chịu lực và neo giữ trật tự",
    "Kỷ": "mảnh đất vườn màu mỡ, nuôi dưỡng, bao dung và khéo sắp xếp",
    "Canh": "chất kim cứng rèn lửa, dứt khoát, rành mạch và chuộng chuẩn mực",
    "Tân": "món kim loại mài tinh, sắc sảo, nhạy cảm với thẩm mỹ và độ tinh",
    "Nhâm": "dòng sông rộng chảy xiết, linh hoạt, thoáng đạt và dễ mở biên",
    "Quý": "làn sương mưa thấm nhẹ, kín đáo, sâu lắng và giỏi quan sát",
}

_CAN_POLARITY: dict[str, str] = {
    "Giáp": "dương", "Bính": "dương", "Mậu": "dương", "Canh": "dương", "Nhâm": "dương",
    "Ất": "âm", "Đinh": "âm", "Kỷ": "âm", "Tân": "âm", "Quý": "âm",
}

_CHI_KHI_HAU: dict[str, tuple[str, str]] = {
    "Dần": ("đầu xuân", "mộc mới nhú giữa dư hàn, cần ấm mà không gắt"),
    "Mão": ("giữa xuân", "khí mộc thuần vượng, tiết trời dịu và cân bằng"),
    "Thìn": ("cuối xuân", "thổ ẩm chứa thủy mộc, nhịp giao mùa chuyển nóng dần"),
    "Tỵ": ("đầu hạ", "dương khí bắt đầu tăng mạnh, hơi khô ấm mở rộng"),
    "Ngọ": ("giữa hạ", "hỏa khí cực thịnh, ánh nóng sáng và tốc độ nhanh"),
    "Mùi": ("cuối hạ", "thổ táo còn dư nhiệt, cần thoáng khí và điều hòa ẩm"),
    "Thân": ("đầu thu", "kim khí mới nổi, nhiệt hạ dịu dần sang sắc ráo"),
    "Dậu": ("giữa thu", "kim thuần thanh tĩnh, tiết trời se và gọn gàng"),
    "Tuất": ("cuối thu", "thổ khô giữ tàn hỏa, chuẩn bị khép lại mùa gặt"),
    "Hợi": ("đầu đông", "thủy khí mở rộng, trời trở mát lạnh và hướng nội"),
    "Tý": ("giữa đông", "thủy khí cực hàn, tĩnh lặng, tích trữ sâu"),
    "Sửu": ("cuối đông", "thổ lạnh ngậm thủy kim, chờ hơi ấm chuyển xuân"),
}

_HANH_GOI_MO: dict[str, tuple[str, str, str]] = {
    "mộc": ("Đông", "xanh", "ươm trồng, phát triển dài hạn và nhịp học hỏi mới"),
    "hỏa": ("Nam", "đỏ", "truyền nhiệt, sáng tạo, trình bày và kết nối công khai"),
    "thổ": ("trung tâm", "vàng", "tích lũy bền, quy trình nền, hậu cần và giữ chữ tín"),
    "kim": ("Tây", "trắng", "kỷ luật, sàng lọc, kỹ thuật chính xác và chuẩn hóa"),
    "thủy": ("Bắc", "đen", "lưu thông, nghiên cứu sâu, linh hoạt và xử lý biến số"),
}

_HANH_DAC_DIEM: dict[str, str] = {
    "mộc": "tăng trưởng, lòng nhân và tính mở",
    "hỏa": "sự ấm áp, tinh thần biểu đạt và lễ độ",
    "thổ": "độ đầm chắc, năng lực nâng đỡ và chữ tín",
    "kim": "ranh giới rõ, quyết đoán và tinh thần nghĩa khí",
    "thủy": "độ mềm dẻo, chiều sâu tư duy và trí linh hoạt",
}

_TRUONG_SINH_Y_NGHIA: dict[str, str] = {
    "Trường Sinh": "khởi lực mới",
    "Mộc Dục": "chuyển sắc nhạy cảm",
    "Quan Đái": "định hình vai trò",
    "Lâm Quan": "đứng vững chủ động",
    "Đế Vượng": "cực thịnh tỏa lực",
    "Suy": "lắng nhịp giữ sức",
    "Bệnh": "dễ phân tán nội lực",
    "Tử": "thu liễm trầm tĩnh",
    "Mộ": "cất giữ tích tụ",
    "Tuyệt": "rỗng chỗ chờ đổi",
    "Thai": "manh nha ý tưởng",
    "Dưỡng": "bồi đắp âm thầm",
}

_THAN_LOAI_NGAN: dict[str, str] = {
    "Tỷ Kiên": "nội lực đồng hành",
    "Kiếp Tài": "sức bứt phá cạnh tranh",
    "Thực Thần": "dòng sáng tạo ôn hòa",
    "Thương Quan": "phản biện và biến hóa",
    "Chính Tài": "nguồn lực bền vững",
    "Thiên Tài": "cơ hội linh hoạt ngoài khuôn",
    "Chính Quan": "khuôn khổ và trách nhiệm",
    "Thất Sát": "áp lực rèn bản lĩnh",
    "Chính Ấn": "điểm tựa học thuật",
    "Thiên Ấn": "trực giác và góc nhìn khác biệt",
}

_NHOM_VIET: dict[str, str] = {
    "ti_kiep": "tỉ kiếp",
    "an": "ấn",
    "thuc_thuong": "thực thương",
    "tai": "tài",
    "quan_sat": "quan sát",
}

_SEASON_GROUP: dict[str, str] = {
    "Dần": "xuan", "Mão": "xuan",
    "Thìn": "cuoi_xuan",
    "Tỵ": "ha", "Ngọ": "ha",
    "Mùi": "cuoi_ha",
    "Thân": "thu", "Dậu": "thu",
    "Tuất": "cuoi_thu",
    "Hợi": "dong", "Tý": "dong",
    "Sửu": "cuoi_dong",
}

# Khung giọng văn theo 8 tiết mùa (tách rạch ròi 4 mùa chính & 4 tháng giao mùa).
_GUARD_BY_SEASON: dict[str, str] = {
    "xuan": "Trục {bon_tru} ({dm_stem} {dm_el}, tiết {season}) chỉ soi thế mở đầu mùa xuân quanh cặp {dung}–{ky}; không dùng để đoán trước biến cố, không thay cho thầy thuốc.",
    "cuoi_xuan": "Nền {bon_tru} ({dm_stem} {dm_el}, {season}) đặt góc nhìn giao xuân sang hạ cạnh biên {dung}–{ky}; không dùng để đoán trước đường đời, không thay cho thầy thuốc.",
    "ha": "Mặt cắt {bon_tru} ({dm_stem} {dm_el}, tiết {season}) đọc nhiệt độ giữa mùa nóng và điểm dịu {dung}–{ky}; giữ vai trò tự phản tư, không dùng để đoán trước và không thay cho thầy thuốc.",
    "cuoi_ha": "Khung {bon_tru} ({dm_stem} {dm_el}, {season}) cân lại dư nhiệt cuối hạ cùng trục {dung}–{ky}; dùng để chiêm nghiệm, không dùng để đoán trước, không thay cho thầy thuốc.",
    "thu": "Hồ sơ {bon_tru} ({dm_stem} {dm_el}, tiết {season}) ghi lại độ ráo thanh của mùa thu cạnh biên {dung}–{ky}; không dùng để đoán trước đường đời, không thay cho thầy thuốc.",
    "cuoi_thu": "Bản đồ {bon_tru} ({dm_stem} {dm_el}, {season}) thu gọn khí cuối thu trước lúc sang đông quanh {dung}–{ky}; không dùng để đoán trước tương lai, không thay cho thầy thuốc.",
    "dong": "Sơ đồ {bon_tru} ({dm_stem} {dm_el}, tiết {season}) mô tả nhịp tích trữ mùa lạnh quanh hướng {dung}–{ky}; tuyệt đối không dùng để đoán trước và không thay cho thầy thuốc.",
    "cuoi_dong": "Mạch {bon_tru} ({dm_stem} {dm_el}, {season}) giữ thế ủ ấm cuối đông chờ chuyển xuân theo trục {dung}–{ky}; không dùng để đoán trước sự việc, không thay cho thầy thuốc.",
}

_OVERVIEW_LEAD_BY_SEASON: dict[str, str] = {
    "xuan": "Sinh tiết xuân ({climate}): **{dm_stem}** ({dm_el} {dm_pol}, {dm_img}) làm bản mệnh (can ngày) tại chi tháng {month_branch}.",
    "cuoi_xuan": "Giao xuân sang hạ ({climate}): **{dm_stem}** ({dm_el} {dm_pol}, {dm_img}) đứng làm bản mệnh (can ngày) trên tháng {month_branch}.",
    "ha": "Giữa nắng hạ ({climate}): bản mệnh (can ngày) **{dm_stem}** ({dm_el} {dm_pol}, {dm_img}) đặt trên lệnh tháng {month_branch}.",
    "cuoi_ha": "Cuối hạ dư nhiệt ({climate}): bản mệnh (can ngày) **{dm_stem}** ({dm_el} {dm_pol}, {dm_img}) gắn với chi tháng {month_branch}.",
    "thu": "Trong khí thu se ({climate}): **{dm_stem}** ({dm_el} {dm_pol}, {dm_img}) giữ vai bản mệnh (can ngày) ở tháng {month_branch}.",
    "cuoi_thu": "Lúc thu khép mùa ({climate}): **{dm_stem}** ({dm_el} {dm_pol}, {dm_img}) đóng vai bản mệnh (can ngày) nơi chi tháng {month_branch}.",
    "dong": "Nền đông lạnh tĩnh ({climate}): **{dm_stem}** ({dm_el} {dm_pol}, {dm_img}) là bản mệnh (can ngày) đóng lệnh tháng {month_branch}.",
    "cuoi_dong": "Đông tàn chờ sáng ({climate}): bản mệnh (can ngày) **{dm_stem}** ({dm_el} {dm_pol}, {dm_img}) neo tại chi tháng {month_branch}.",
}

_OVERVIEW_TAIL_BY_BAND: dict[str, str] = {
    "nghiêng mỏng rõ": "nên trục trọng tâm bàn về hành nào nên bổ trợ (dụng thần) là **{dung}**, cùng các thần lộ {lo_phan} và chặng 10 năm nào (đại vận) {dv_note}.",
    "hơi nghiêng nhược": "vì vậy bài soi kỹ hành nào nên bổ trợ (dụng thần) **{dung}**, nét bề mặt {lo_phan}, và nhịp chặng 10 năm nào (đại vận) {dv_note}.",
    "sát ranh giữa": "do đó cần đọc đôi hành nào nên bổ trợ (dụng thần) **{dung}**, điểm lộ {lo_phan}, kèm chặng 10 năm nào (đại vận) {dv_note}.",
    "có lực vượng vừa": "theo hướng tiết chế và khơi thông quanh hành nào nên bổ trợ (dụng thần) **{dung}**, nét lộ {lo_phan}, cùng chặng 10 năm nào (đại vận) {dv_note}.",
    "tụ lực vượng dày": "ưu tiên mở dòng cân đối nhờ hành nào nên bổ trợ (dụng thần) **{dung}**, khí lộ {lo_phan}, và chặng 10 năm nào (đại vận) {dv_note}.",
}

_CD_NOTE_BY_BAND: dict[str, str] = {
    "nghiêng mỏng rõ": "Tỷ lệ nâng đỡ đang thấp hẳn nên dễ cần điểm tựa bên ngoài.",
    "hơi nghiêng nhược": "Phe cùng hành chưa qua ngưỡng cân, ưu tiên bồi gốc dần.",
    "sát ranh giữa": "Lực đứng gần ngưỡng 40%, khi đọc cần đối chiếu cả hai giả định.",
    "có lực vượng vừa": "Khí gốc đủ khỏe để gánh áp lực và mở luồng điều tiết.",
    "tụ lực vượng dày": "Nội lực dồn đậm về phe mình, hợp chuyển hóa thay vì dồn thêm.",
}

_NH_TAIL_BY_SEASON: dict[str, str] = {
    "xuan": "Trục cân khí bám dụng thần **{dung}** để dẫn mạch xuân thoáng, tránh vá đại hành ít điểm.",
    "cuoi_xuan": "Thổ ẩm cuối xuân ưu tiên khơi luồng qua dụng thần **{dung}**, thay vì bù vội cột thấp.",
    "ha": "Giữ độ dịu quanh dụng thần **{dung}** cho khí hạ hài hòa, không cộng dồn cột thấp.",
    "cuoi_ha": "Cuối hạ ráo nóng, lấy dụng thần **{dung}** điều tiết nhịp thay cho cộng cơ học.",
    "thu": "Gạn đục khơi trong theo dụng thần **{dung}** hợp sắc thu, không bù máy móc hành mỏng.",
    "cuoi_thu": "Cuối thu đất khô, dựa vào dụng thần **{dung}** để mở cân đối thay vì lấp hành thưa.",
    "dong": "Lấy dụng thần **{dung}** điều nhiệt mùa lạnh, thay vì dồn cơ học vào ô yếu nhất.",
    "cuoi_dong": "Cuối đông ngậm lạnh, đặt trọng tâm ở dụng thần **{dung}** hơn là vá đều năm cột.",
    "tu_mo": "Ở tháng giao mùa thổ dày, ưu tiên dụng thần **{dung}** mở thông hơn là lấp đều năm cột.",
}

_TS_TAIL_BY_POL: dict[str, str] = {
    "dương": "Vòng này chỉ mô tả sắc thái vị trí; nhận định vượng nhược vẫn giữ theo tỷ lệ {_ty_le}% phe cùng hành.",
    "âm": "Sắc độ từng chi mang nghĩa tham chiếu cục bộ; độ mạnh chung bám mốc {_ty_le}% phe sinh đỡ.",
}

_DV_METHOD_BY_SEASON: dict[str, str] = {
    "xuan": "Cách đọc trọn thập niên theo câu gốc: «Thiên can, địa chi của đại vận tác dụng trong mười năm» (tr. 284; xem thêm luận cứ kiểm nghiệm tr. 285, đối chiếu tỷ lệ 70–30 tr. 281 và chia đôi tr. 382).",
    "cuoi_xuan": "Nhịp thập niên theo lối nguyên cục: «Thiên can, địa chi của đại vận tác dụng trong mười năm» (tr. 284, thực chứng tr. 285; khác chia 70–30 tr. 281 hay đôi nửa tr. 382).",
    "ha": "Trọng số toàn chu kỳ tuân theo: «Thiên can, địa chi của đại vận tác dụng trong mười năm» (tr. 284, giải thích tr. 285; khác quy ước 70–30 tr. 281 hoặc mỗi nửa 5 năm tr. 382).",
    "cuoi_ha": "Đánh giá suốt chặng dài căn cứ: «Thiên can, địa chi của đại vận tác dụng trong mười năm» (tr. 284–285; lưu ý hai lối khác tại tr. 281 và tr. 382).",
    "thu": "Nền xét vận dùng nguyên tắc: «Thiên can, địa chi của đại vận tác dụng trong mười năm» (tr. 284–285; không tách 70–30 kiểu tr. 281 hay 5–5 kiểu tr. 382).",
    "cuoi_thu": "Phép xem vận xuyên suốt dựa câu: «Thiên can, địa chi của đại vận tác dụng trong mười năm» (tr. 284, nhắc lại kinh nghiệm tr. 285; so chiếu tr. 281 và tr. 382).",
    "dong": "Phép đọc nhất quán lấy chuẩn: «Thiên can, địa chi của đại vận tác dụng trong mười năm» (tr. 284; tác giả viện thực chứng tr. 285, đặt cạnh cách 70–30 tr. 281 và chia đôi tr. 382).",
    "cuoi_dong": "Trọn vòng 10 năm áp dụng đúng: «Thiên can, địa chi của đại vận tác dụng trong mười năm» (tr. 284; dẫn kiểm chứng tr. 285, phân biệt tỷ lệ tr. 281 cùng tr. 382).",
    "tu_mo": "Chuỗi mười năm cùng vận hành theo: «Thiên can, địa chi của đại vận tác dụng trong mười năm» (tr. 284; ghi nhận kinh nghiệm tr. 285, khác cách chia tr. 281 và tr. 382).",
}

_THAN_SAT_TAIL_BY_SEASON: dict[str, str] = {
    "xuan": "Các sao này tô thêm nét phụ quanh {dm_stem} tiết xuân, trọng tâm giữ dụng thần **{dung}** (tr. 294).",
    "cuoi_xuan": "Nhóm sao điểm xuyết cho {dm_stem} cuối xuân; mạch chính vẫn neo **{dung}** (tr. 294).",
    "ha": "Đặt ở tầng tham chiếu phụ cạnh {dm_stem} mùa hạ; quyết sách điều hòa vẫn theo **{dung}** (tr. 294).",
    "cuoi_ha": "Góp góc nhìn biên cho {dm_stem} cuối hạ, không thay vai trò của **{dung}** (tr. 294).",
    "thu": "Xem như ghi chú bổ sung bên {dm_stem} trời thu, không lấn phép chọn **{dung}** (tr. 294).",
    "cuoi_thu": "Bổ trợ ngữ cảnh quanh {dm_stem} cuối thu; định hướng chung giữ **{dung}** (tr. 294).",
    "dong": "Phản ánh sắc thái biên cho {dm_stem} mùa đông, ưu tiên số một vẫn neo **{dung}** (tr. 294).",
    "cuoi_dong": "Ghi thêm chi tiết nền cạnh {dm_stem} cuối đông, ưu tiên vẫn là **{dung}** (tr. 294).",
    "tu_mo": "Đóng vai nét phụ trên nền giao mùa của {dm_stem}; giữ trục chính ở **{dung}** (tr. 294).",
}

_BO_HUONG_LEAD_BY_SEASON: dict[str, str] = {
    "xuan": "Gặp tiết {season} tháng {month_branch} ({climate}) quanh {dm_stem}, nguyên lý bù khuyết tr. 24 mở nhịp phát triển.",
    "cuoi_xuan": "Ở cuối xuân tháng {month_branch} ({climate}), phép cân khí tr. 24 giúp {dm_stem} chuyển nhịp mượt mà.",
    "ha": "Giữa mùa nóng tháng {month_branch} ({dm_stem}, {climate}), nguyên tắc tr. 24 hướng về làm dịu và tụ lực.",
    "cuoi_ha": "Cuối hạ tháng {month_branch} ({climate}), tinh thần điều tiết tr. 24 nhắc {dm_stem} thoáng khí giữ bền.",
    "thu": "Với độ ráo tháng {month_branch} ({climate}) trên {dm_stem}, tr. 24 đề cao sự chọn lọc tinh gọn.",
    "cuoi_thu": "Khép thu tháng {month_branch} ({climate}), hướng cân đối tr. 24 đưa {dm_stem} về trật tự rõ ràng.",
    "dong": "Trước hơi lạnh tháng {month_branch} ({climate}) của {dm_stem}, gợi ý tr. 24 ưu tiên sưởi ấm lưu thông.",
    "cuoi_dong": "Cuối đông tháng {month_branch} ({climate}), nguyên tắc tr. 24 chuẩn bị lực ấm cho {dm_stem} đón xuân.",
    "tu_mo": "Trong nhịp chuyển {climate} tại {dm_stem}, phép cân bằng tr. 24 đặt trọng tâm vào điều phối.",
}

_CLOSING_BY_SEASON: dict[str, str] = {
    "xuan": "Khép mạch **{bon_tru}**: {dm_stem} {dm_el} sinh tiết xuân ({cach_name}) nuôi thế cân bằng qua **{dung}** ({hd_p}, {hd_g}), có **{hy}** tiếp phụ.{vang_tail}{dv_tail} Kỷ luật hằng ngày giữ vai quyết định.",
    "cuoi_xuan": "Tóm kết **{bon_tru}**: {dm_stem} {dm_el} cuối xuân ({cach_name}) xoay trục điều phối bằng **{dung}** ({hd_p}, {hd_g}) kèm **{hy}** trợ lực.{vang_tail}{dv_tail} Nhịp làm việc chủ động tạo độ mở bền.",
    "ha": "Tóm kết **{bon_tru}**: {dm_stem} {dm_el} giữa mùa hạ ({cach_name}) giữ độ bền nhờ **{dung}** ({hd_p}, {hd_g}) cùng **{hy}** nâng đỡ.{vang_tail}{dv_tail} Cách chọn môi trường sống là quyền tự chủ.",
    "cuoi_ha": "Chốt mạch **{bon_tru}**: {dm_stem} {dm_el} cuối hạ ({cach_name}) giải tỏa dư nhiệt theo **{dung}** ({hd_p}, {hd_g}), được **{hy}** bồi phụ.{vang_tail}{dv_tail} Thói quen sinh hoạt tự quyết định kết quả.",
    "thu": "Chốt lại **{bon_tru}**: {dm_stem} {dm_el} trời thu ({cach_name}) tinh chỉnh nhịp điệu bằng **{dung}** ({hd_p}, {hd_g}) kèm **{hy}** trợ lực.{vang_tail}{dv_tail} Quyết định nghề và thói quen mới tạo khác biệt.",
    "cuoi_thu": "Gom lại **{bon_tru}**: {dm_stem} {dm_el} cuối thu ({cach_name}) thu gọn trọng tâm nhờ **{dung}** ({hd_p}, {hd_g}) cùng **{hy}** dẫn sức.{vang_tail}{dv_tail} Sự kiên trì cá nhân định rõ hướng bước.",
    "dong": "Gói gọn **{bon_tru}**: {dm_stem} {dm_el} mùa đông ({cach_name}) khơi thông sức sống từ **{dung}** ({hd_p}, {hd_g}) với **{hy}** dẫn mạch.{vang_tail}{dv_tail} Từng bước hành động thực tế định hình hướng đi.",
    "cuoi_dong": "Khép lại **{bon_tru}**: {dm_stem} {dm_el} cuối đông ({cach_name}) ủ nội lực quanh **{dung}** ({hd_p}, {hd_g}) với **{hy}** nâng lưng.{vang_tail}{dv_tail} Kiên nhẫn tích lũy mở đường bền vững.",
    "tu_mo": "Hoàn tất **{bon_tru}**: {dm_stem} {dm_el} tháng giao mùa ({cach_name}) ổn định trọng tâm theo **{dung}** ({hd_p}, {hd_g}), nối mạch bởi **{hy}**.{vang_tail}{dv_tail} Sự chủ động luôn lớn hơn mọi con số.",
}

_TC_CHUA_CHEP_BY_SEASON: dict[str, str] = {
    "xuan": "Lược khỏi mục tính cách cho {dm_stem} mùa xuân ({strength_low}): bảng thiếu mốc đo (tr. 578–581), câu gắn cứng {dung} (tr. 581) và các câu chê nặng lời.",
    "cuoi_xuan": "Gác lại cho {dm_stem} cuối xuân ({strength_low}): phần không ghi định lượng (tr. 578–581), dòng khóa theo {dung} (tr. 581) và lời chê nặng lời.",
    "ha": "Phần chưa đưa vào với {dm_stem} mùa hạ ({strength_low}): thang phân mức không ghi số (tr. 578–581), mục lấy {dung} làm nhãn cố định (tr. 581) lẫn câu chê nặng lời.",
    "cuoi_ha": "Đặt ngoài biên với {dm_stem} cuối hạ ({strength_low}): bảng thiếu con số chuẩn (tr. 578–581), câu cố định {dung} (tr. 581) và nhận xét chê nặng lời.",
    "thu": "Tạm để ngoài với {dm_stem} mùa thu ({strength_low}): nhóm bảng thiếu thước đo (tr. 578–581), câu neo tên {dung} (tr. 581) cùng nhận xét chê nặng lời.",
    "cuoi_thu": "Chưa chép cho {dm_stem} cuối thu ({strength_low}): mục phân cấp không có ngưỡng (tr. 578–581), câu chỉ tên {dung} (tr. 581) và đoạn chê nặng lời.",
    "dong": "Không chép thêm cho {dm_stem} mùa đông ({strength_low}): bảng mô tả thiếu định lượng (tr. 578–581), dòng phụ thuộc {dung} (tr. 581) và câu chê nặng lời.",
    "cuoi_dong": "Giữ tinh gọn với {dm_stem} cuối đông ({strength_low}): loại bỏ bảng thiếu mốc (tr. 578–581), câu ràng buộc {dung} (tr. 581) lẫn chê nặng lời.",
    "tu_mo": "Giữ gọn ngoài danh sách cho {dm_stem} giao mùa ({strength_low}): bỏ bảng thiếu chuẩn số (tr. 578–581), câu khóa {dung} (tr. 581) và lời chê nặng lời.",
}

_MT_CACH_XET_BY_HY: dict[str, str] = {
    "mộc": "Trên {bon_tru}, tra thần ở thiên can hay khí chính (bản khí) chi trụ (tr. 90); tách bạch yếu tố thuận lợi (hỉ) và yếu tố nên tiết chế (kị) — nghiêng {dung}/{hy}, giảm {ky}.",
    "hỏa": "Với bốn cột {bon_tru}, nhận diện thần qua can lộ hoặc khí chính (bản khí) địa chi (tr. 90), phân rõ yếu tố thuận lợi (hỉ) và yếu tố nên tiết chế (kị) quanh trục {dung}–{ky}.",
    "thổ": "Lấy {bon_tru} làm gốc, đối chiếu can trên hoặc khí chính (bản khí) chi dưới (tr. 90) nhằm phân yếu tố thuận lợi (hỉ) và yếu tố nên tiết chế (kị) theo cặp {hy}/{dung}–{ky}.",
    "kim": "Rà từng trụ {bon_tru} theo thiên can hoặc khí chính (bản khí) bản chi (tr. 90), phân định rõ yếu tố thuận lợi (hỉ) và yếu tố nên tiết chế (kị), giữ {dung}/{hy} trước {ky}.",
    "thủy": "Đi qua {bon_tru} bằng can trụ hoặc khí chính (bản khí) chi trụ (tr. 90), ghi tách yếu tố thuận lợi (hỉ) và yếu tố nên tiết chế (kị) đối với {dung}/{hy} và {ky}.",
}

_MT_CHUA_CHEP_BY_HY: dict[str, str] = {
    "mộc": "Để ngoài bảng: thương quan (sách không có mục này), {tq_note}câu cực đoan xưa hay lời chê quá gắt.",
    "hỏa": "Chưa liệt kê: thương quan (sách không có mục này), {tq_note}nhận định thiên lệch theo bối cảnh cũ.",
    "thổ": "Không nạp: thương quan (sách không có mục này), {tq_note}các dòng phê phán nặng nề hoặc tuyệt đối hóa.",
    "kim": "Lược bớt: thương quan (sách không có mục này), {tq_note}mọi lời phán quá gắt về người thân hay tài sản.",
    "thủy": "Giữ gọn ngoài danh sách: thương quan (sách không có mục này), {tq_note}lời bình cực đoan và thiếu thực chứng.",
}

_QUY_TAC_TRANG_RE = re.compile(r"\((?:[^()]*?\btr\.\s*(\d+(?:\s*[-–]\s*\d+)?))[^()]*\)\s*$")
_DUONG_DAN_THIEU_RE = re.compile(r"Thiệu Vĩ Hoa,\s*«Dự đoán theo Tứ trụ»,\s*")
_SO_DO_PREFIX_RE = re.compile(r"Theo cách ước lượng độ \(tr\. 331–355\),\s*")
_TR_RANGE_ANY_RE = re.compile(r"\btr\.\s*(\d+(?:\s*[-–]\s*\d+)?)")
_PHAN_TRAM_RE = re.compile(r"(\d+(?:\.\d+)?)")


def _so_vn(x: float) -> str:
    return f"{x:.1f}".rstrip("0").rstrip(".").replace(".", ",")


def _quan_he_hai_hanh(a: str, b: str) -> str:
    if not a or not b:
        return "liên hệ qua lại"
    if a == b:
        return f"đồng hành {a}"
    if ELEMENT_GENERATES.get(a) == b:
        return f"{a} sinh {b}"
    if ELEMENT_GENERATES.get(b) == a:
        return f"{a} được {b} sinh"
    if ELEMENT_CONTROLS.get(a) == b:
        return f"{a} khắc {b}"
    if ELEMENT_CONTROLS.get(b) == a:
        return f"{a} chịu {b} khắc"
    return f"{a} và {b} giao nhau"


def _mo_ta_dai_van_vai(vai: str) -> str:
    if vai == "dung":
        return "đón đúng hành cần bồi"
    if vai == "hy":
        return "được hành phụ trợ nâng lưng"
    if vai == "ky":
        return "chạm vùng hành cần tiết chế"
    return "nằm ở nhịp trung tính cân đối"


def _rut_dac_trung(state: dict, current_age: int | None) -> dict:
    p = state["tu_tru"]["pillars"]
    dm = state["tu_tru"]["day_master"]
    dg = state["ngu_hanh"]["day_master_assessment"]
    dv = dg["do_vuong"]
    dt = state.get("dung_than") or {}
    cc = state.get("cach_cuc") or {}
    bon_tru = " / ".join(f"{p[t]['stem']} {p[t]['branch']}" for t in _CAC_TRU)
    theo_hanh = {h: float(dv["theo_hanh"][h]["tong"]) for h in _THU_TU_HANH}
    xep_hanh = sorted(_THU_TU_HANH, key=lambda h: (-theo_hanh[h], _THU_TU_HANH.index(h)))
    tong_do = sum(theo_hanh.values()) or 1.0
    do_nhom = dg["do_theo_nhom"]
    nhom_nhieu = max(do_nhom, key=lambda k: do_nhom[k])
    nhom_it = min(do_nhom, key=lambda k: do_nhom[k])
    hanh_vang = [h for h in _THU_TU_HANH if theo_hanh[h] == 0]
    month_branch = p["month"]["branch"]
    season, climate = _CHI_KHI_HAU.get(month_branch, ("bốn mùa", "khí tiết giao hòa"))
    dm_stem = dm["stem"]
    dm_el = dm["element"]
    dung = dt.get("dung_than_element", "")
    hy = dt.get("hy_than_element", "")
    ky = dt.get("ky_than_element", "")
    ty_le = float(dg["ty_le_phe_minh"])
    if ty_le < 25:
        band = "nghiêng mỏng rõ"
    elif ty_le < 40:
        band = "hơi nghiêng nhược"
    elif ty_le < 52:
        band = "sát ranh giữa"
    elif ty_le < 68:
        band = "có lực vượng vừa"
    else:
        band = "tụ lực vượng dày"
    can_lo = [
        (t, p[t]["stem"], p[t].get("stem_thap_than", ""))
        for t in ("year", "month", "hour")
        if p[t].get("stem_thap_than")
    ]
    cycles = state.get("dai_van", {}).get("cycles") or []
    cur_dv = None
    if current_age is not None and cycles:
        cur_dv = next((c for c in cycles if c.get("start_age", 0) <= current_age <= c.get("end_age", 999)), None)
    return {
        "pillars": p,
        "bon_tru": bon_tru,
        "dm_stem": dm_stem,
        "dm_el": dm_el,
        "dm_pol": _CAN_POLARITY.get(dm_stem, ""),
        "dm_img": _CAN_HINH_TUONG.get(dm_stem, ""),
        "month_branch": month_branch,
        "day_branch": p["day"]["branch"],
        "year_pair": f"{p['year']['stem']} {p['year']['branch']}",
        "month_pair": f"{p['month']['stem']} {p['month']['branch']}",
        "day_pair": f"{p['day']['stem']} {p['day']['branch']}",
        "hour_pair": f"{p['hour']['stem']} {p['hour']['branch']}",
        "season": season,
        "season_group": _SEASON_GROUP.get(month_branch, "tu_mo"),
        "climate": climate,
        "strength_tag": dg["strength_tag"],
        "strength_label": dg["strength_label"],
        "ty_le": ty_le,
        "band": band,
        "support_score": float(dg["support_score"]),
        "drain_score": float(dg["drain_score"]),
        "tong_do": float(dv["tong"]),
        "lenh_hanh": dv["lenh"]["hanh"],
        "lenh_ly_do": dv["lenh"]["ly_do"],
        "do_nhom": do_nhom,
        "hanh_nhom": dg["hanh_theo_nhom"],
        "nhom_nhieu": nhom_nhieu,
        "nhom_it": nhom_it,
        "theo_hanh": theo_hanh,
        "xep_hanh": xep_hanh,
        "tong_hanh": tong_do,
        "hanh_nhieu": xep_hanh[0],
        "hanh_nhi": xep_hanh[1],
        "hanh_it": xep_hanh[-1],
        "hanh_vang": hanh_vang,
        "cach_name": _CJK_PAREN_RE.sub("", cc.get("cach_name", "")).strip(),
        "cach_thau": cc.get("thau"),
        "cach_trang_dg": cc.get("trang_danh_gia"),
        "has_extreme": bool(state.get("extreme_pattern")),
        "dung": dung,
        "hy": hy,
        "ky": ky,
        "dung_role": dt.get("dung_than_role_vi", ""),
        "hy_role": dt.get("hy_than_role_vi", ""),
        "ky_role": dt.get("ky_than_role_vi", ""),
        "can_lo": can_lo,
        "cur_dv": cur_dv,
        "cycles": cycles,
        "current_age": current_age,
        "starting_age": state.get("dai_van", {}).get("starting_age"),
        "direction_label": state.get("dai_van", {}).get("direction_label", ""),
        "gender": state.get("gender", ""),
        "than_sat": state.get("than_sat_theo_sao") or [],
        "dt_raw": dt,
        "extreme_raw": state.get("extreme_pattern"),
    }


def _tinh_cach_theo_sach(state: dict) -> dict:
    """Câu của chương 22 «Tính cách» (tr. 573–582) có điều kiện khớp với lá, kèm lời tác giả dặn ở cuối chương."""
    from . import so_doi_song as SD
    from .di_biet_sach import LOI_DAN_TINH_TINH as KHAC
    goi = SD.goi_muc(state, "tinh_cach", None, "chương 22 «Tính cách»")
    return {
        **goi,
        "loi_mo": {"cau": SD.LOI_MO_TINH_CACH, "trang": SD.TRANG_LOI_MO_TINH_CACH},
        "loi_dan": {"cau": SD.LOI_DAN_TINH_CACH, "trang": SD.TRANG_LOI_DAN_TINH_CACH},
        "chua_chep": (
            f"Giữ đọc chừng mực (tr. 578–581; {KHAC[0]}, tr. {KHAC[2]}): "
            "chưa đưa vào các câu chê nặng lời, câu gắn cứng tên hành bổ trợ hay bảng thiếu mốc đo."),
    }


def _muoi_than_tung_tru(state: dict) -> dict:
    """Bảng «thần nào ở trụ nào» của phần nhập môn (tr. 89–96), chỉ những dòng có ở lá này."""
    from . import so_doi_song as SD
    dan = SD.LOI_DAN_MUOI_THAN_TRU
    return {**SD.goi_muc(state, "muoi_than_tru", None, f"mục «{dan['muc'][0]}» (phần nhập môn)"),
            "cach_xet": (
                f"Xét nét khí qua thiên can hoặc khí chính (bản khí) địa chi từng trụ (tr. {dan['cho'][1]}), "
                f"phân tách yếu tố thuận lợi (hỉ) và yếu tố nên tiết chế (kị) (tr. {dan['dan'][1]})."
            ),
            "chua_chep": (
                "Chưa đưa vào: thương quan (sách không có mục này), các nhận định cực đoan hay chê nặng lời."
            )}


def _compose_closing(state: dict) -> str:
    return _compose_closing_theo_sach(state)


# ─── Public API ─────────────────────────────────────────────────────────────


METHOD_ID = "bat_tu_luan_giai_v1"
from .luan_theo_sach import SOURCE_REF  # noqa: E402


_CJK_PAREN_RE = re.compile(r"\s*\([\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\s]+\)")
_GUILLEMET_SPLIT_RE = re.compile(r"(«[^«»]*»)")

_INTERNAL_PHRASES: tuple[tuple[str, str], ...] = (
    ("mà máy xét được", "đối chiếu được"),
    ("máy xét", "đối chiếu"),
    ("Theo phép chấm điểm", "Theo cách ước lượng độ"),
    ("theo phép chấm điểm", "theo cách ước lượng độ"),
    ("từ phép chấm điểm", "từ cách ước lượng độ"),
    ("phép chấm điểm", "cách ước lượng độ"),
    ("Cách chấm từng can, từng chi:", "Cách ước lượng độ từng can, từng chi:"),
)


def _replace_outside_guillemets(text: str, pairs: tuple[tuple[str, str], ...]) -> str:
    """Chỉ sửa chữ ngoài ngoặc «...» để bảo toàn nguyên văn trích dẫn cổ thư."""
    parts = _GUILLEMET_SPLIT_RE.split(text)
    for i in range(0, len(parts), 2):
        seg = parts[i]
        for old, new in pairs:
            if old in seg:
                seg = seg.replace(old, new)
        parts[i] = seg
    return "".join(parts)


def _clean_internal_text(obj):
    if isinstance(obj, str):
        return _replace_outside_guillemets(obj, _INTERNAL_PHRASES)
    if isinstance(obj, list):
        return [_clean_internal_text(v) for v in obj]
    if isinstance(obj, dict):
        return {k: _clean_internal_text(v) for k, v in obj.items()}
    return obj


def _strip_cjk_paren(obj: dict, keys: tuple[str, ...]) -> None:
    for key in keys:
        val = obj.get(key)
        if isinstance(val, str):
            obj[key] = _CJK_PAREN_RE.sub("", val)


def _polish_t1_result(result: dict) -> dict:
    """Làm gọn lời đọc Tầng 1 đời thường mà giữ nguyên cấu trúc khoá, trích dẫn «...» và source_ref."""
    source_ref = result["source_ref"]
    polished = _clean_internal_text(result)
    polished["source_ref"] = source_ref

    cc = polished.get("cach_cuc_luan")
    if isinstance(cc, dict):
        _strip_cjk_paren(cc, ("name", "narrative", "essence"))

    if isinstance(polished.get("overview"), str):
        polished["overview"] = _replace_outside_guillemets(
            polished["overview"],
            (
                ("là nhật chủ, tức chính người có lá số.",
                 "là bản mệnh (can ngày, còn gọi là nhật chủ — đại diện cho chính người có lá số)."),
                ("vượng hay nhược, thuộc cách nào, lấy hành nào làm dụng thần, mười thần nào lộ ra, đang ở đại vận nào.",
                 "khí chất mạnh hay yếu (vượng hay nhược), thuộc bố cục nào (cách cục), hành nào nên bổ trợ "
                 "(dụng thần), những nét tính cách nào lộ rõ trên bề mặt (mười thần), và đang đi qua chặng 10 năm nào (đại vận)."),
            ),
        )

    cd = polished.get("cuong_do_nhat_chu")
    if isinstance(cd, dict) and isinstance(cd.get("narrative"), str) and cd["narrative"].startswith("Nhật chủ **"):
        cd["narrative"] = "Bản mệnh (can ngày / nhật chủ) **" + cd["narrative"][len("Nhật chủ **"):]

    dt = polished.get("dung_than_luan")
    if isinstance(dt, dict) and isinstance(dt.get("narrative"), str):
        dt["narrative"] = _replace_outside_guillemets(
            dt["narrative"],
            (
                ("**Dụng thần: ", "**Dụng thần (hành nên bổ trợ): "),
                ("**Hỉ thần: ", "**Hỉ thần (hành hỗ trợ): "),
                ("**Kỵ thần: ", "**Kỵ thần (hành nên tiết chế): "),
            ),
        )

    dv = polished.get("dai_van_current")
    if isinstance(dv, dict) and isinstance(dv.get("narrative"), str):
        dv["narrative"] = _replace_outside_guillemets(
            dv["narrative"],
            (
                ("đang ở đại vận **", "đang ở chặng 10 năm (đại vận) **"),
                ("chưa xác định lá đang ở đại vận nào.", "chưa xác định lá đang ở chặng 10 năm (đại vận) nào."),
            ),
        )

    bh = polished.get("bo_huong")
    if isinstance(bh, dict) and isinstance(bh.get("narrative"), str):
        bh["narrative"] = _replace_outside_guillemets(
            bh["narrative"],
            (
                ("Dụng thần của lá là **", "Hành nên bổ trợ (dụng thần) của lá là **"),
                ("hỉ thần là **", "hành hỗ trợ (hỉ thần) là **"),
                ("Kỵ thần là **", "Hành nên tiết chế (kỵ thần) là **"),
            ),
        )

    return polished


def _rut_trang(text: str) -> str:
    m = _TR_RANGE_ANY_RE.search(text or "")
    return f"tr. {m.group(1)}" if m else ""


def _trim_so_sach_ref(text: str) -> str:
    """Rút gọn tham chiếu dài lặp lại nhưng giữ nguyên số trang và nghĩa."""
    s = _DUONG_DAN_THIEU_RE.sub("", text)
    s = _SO_DO_PREFIX_RE.sub("", s)
    return s.strip()


def _personalize_guard(ctx: dict) -> str:
    tmpl = _GUARD_BY_SEASON.get(ctx["season_group"], _GUARD_BY_SEASON["cuoi_xuan"])
    return tmpl.format(**ctx)


def _personalize_overview(ctx: dict) -> str:
    lo_phan = (
        ", ".join(f"{can} ({than})" for _tr, can, than in ctx["can_lo"])
        if ctx["can_lo"]
        else "ẩn dưới địa chi"
    )
    dv_note = (
        f"qua **{ctx['cur_dv']['stem']} {ctx['cur_dv']['branch']}** ({ctx['cur_dv']['start_age']}–{ctx['cur_dv']['end_age']} tuổi)"
        if ctx["cur_dv"]
        else f"khởi từ {ctx['starting_age']} tuổi ({ctx['direction_label'] or 'tính sẵn'})"
    )
    lead = _OVERVIEW_LEAD_BY_SEASON.get(ctx["season_group"], _OVERVIEW_LEAD_BY_SEASON["cuoi_xuan"]).format(**ctx)
    tail = _OVERVIEW_TAIL_BY_BAND.get(ctx["band"], _OVERVIEW_TAIL_BY_BAND["sát ranh giữa"]).format(
        dung=ctx["dung"], lo_phan=lo_phan, dv_note=dv_note,
    )
    return (
        f"**{ctx['bon_tru']}** ({ctx['year_pair']} · {ctx['month_pair']} · {ctx['day_pair']} · {ctx['hour_pair']}). "
        f"{lead} Lá ở mức **{ctx['strength_label'].lower()}** ({_so_vn(ctx['ty_le'])}%), "
        f"khung **{ctx['cach_name']}**, {tail}"
    )


def _personalize_cuong_do(cd: dict, ctx: dict) -> None:
    do = ctx["do_nhom"]
    hn = ctx["hanh_nhom"]
    ordered_nhom = sorted(("ti_kiep", "an", "thuc_thuong", "tai", "quan_sat"), key=lambda k: (-do[k], k))
    rows = [f"  • {TEN_NHOM[n].capitalize()} ({hn[n]}): {_so_vn(do[n])} độ" for n in ordered_nhom]
    n_max = ctx["nhom_nhieu"]
    n_min = ctx["nhom_it"]
    rel_lenh = _quan_he_hai_hanh(ctx["dm_el"], ctx["lenh_hanh"])
    dm_line = (
        f"Bản mệnh (can ngày / nhật chủ) **{ctx['dm_stem']}** ({ctx['dm_el']} {ctx['dm_pol']}): "
        f"**{cd['label']}** — {_so_vn(ctx['support_score'])}/{_so_vn(ctx['tong_do'])} độ "
        f"({_so_vn(ctx['ty_le'])}%, mốc 40% tr. 352)."
    )
    season_line = (
        f"Tháng {ctx['month_branch']} do {ctx['lenh_hanh']} cầm lệnh ({rel_lenh}); "
        f"mạnh nhất **{_NHOM_VIET[n_max]}** ({_so_vn(do[n_max])} độ), "
        f"mỏng nhất **{_NHOM_VIET[n_min]}** ({_so_vn(do[n_min])} độ), "
        f"biên lệch {_so_vn(cd['diff'])} độ."
    )
    band_note = _CD_NOTE_BY_BAND.get(ctx["band"], "")
    cd["narrative"] = (
        f"{dm_line} {season_line}\n\n"
        + "\n".join(rows)
        + f"\n\n{band_note} (tr. 331–355)."
    )


def _personalize_ngu_hanh(nh: dict, ctx: dict) -> None:
    theo = ctx["theo_hanh"]
    xep = ctx["xep_hanh"]
    tong = ctx["tong_hanh"]
    dong = [f"  • {h.capitalize()}: {_so_vn(theo[h])} độ ({theo[h] / tong * 100:.0f}%)" for h in xep]
    top, second, low = xep[0], xep[1], xep[-1]
    rel_top_low = _quan_he_hai_hanh(top, low)
    rel_top_dm = _quan_he_hai_hanh(top, ctx["dm_el"])
    vang = ctx["hanh_vang"]
    vang_line = (
        f"Hành khuyết (0 độ) tại {ctx['day_pair']}: **{', '.join(vang)}**."
        if vang
        else f"Đủ năm hành; thấp nhất **{low}** ({_so_vn(theo[low])} độ), cách {top} {_so_vn(theo[top] - theo[low])} độ."
    )
    tail = _NH_TAIL_BY_SEASON.get(ctx["season_group"], _NH_TAIL_BY_SEASON["tu_mo"]).format(dung=ctx["dung"])
    nh["narrative"] = (
        f"Phân bổ {ctx['bon_tru']} (tổng {_so_vn(tong)} độ, tr. 331–355):\n"
        + "\n".join(dong)
        + f"\n\nNổi nhất **{top}** ({_HANH_DAC_DIEM[top]}), kế đến **{second}** ({_so_vn(theo[second])} độ); "
        f"{top}–{ctx['dm_el']}: {rel_top_dm}; {top}–{low}: {rel_top_low}. "
        f"{vang_line} {tail}"
    )


def _personalize_cach_cuc(cc: dict, ctx: dict) -> None:
    if not cc.get("present"):
        return
    name = _CJK_PAREN_RE.sub("", cc.get("name", "")).strip()
    cc["name"] = name
    essence = _trim_so_sach_ref(_CJK_PAREN_RE.sub("", cc.get("essence", "")))
    cc["essence"] = essence
    ten_than = "vượng" if ctx["strength_tag"] == "strong" else "nhược"
    thau_note = (
        f"lộ trên can {ctx['cach_thau']}"
        if ctx["cach_thau"]
        else f"rút từ tàng khí chi {ctx['month_branch']}"
    )
    parts = [f"Khung **{name}** ({ctx['day_pair']}, {thau_note}): {essence}"]
    if ctx["has_extreme"] and ctx["extreme_raw"]:
        parts.append(
            f"Lá hội thêm **{ctx['extreme_raw']['name'].lower()}** nên xét ngoại cách trước "
            f"phổ thông cách (tr. 356); {name} để đối chiếu."
        )
    else:
        lines = []
        if cc.get("favorable"):
            lines.append(f"  • Nhánh thuận ({ten_than}): {cc['favorable']}")
        if cc.get("ky"):
            lines.append(f"  • Nhánh tiết chế ({ten_than}): {cc['ky']}")
        if lines:
            tr_dg = f"tr. {ctx['cach_trang_dg']}" if ctx.get("cach_trang_dg") else "bảng cách cục"
            parts.append(f"Chiếu {name} với {ctx['dm_stem']} {ten_than} ({tr_dg}):\n" + "\n".join(lines))
    cc["narrative"] = "\n\n".join(parts)


def _personalize_dung_than(dt_sec: dict, ctx: dict) -> None:
    dt = ctx["dt_raw"]
    dung, hy, ky = ctx["dung"], ctx["hy"], ctx["ky"]
    n_max = ctx["nhom_nhieu"]
    do_max = _so_vn(ctx["do_nhom"][n_max])
    reason = _trim_so_sach_ref(dt.get("dung_than_reason", ""))
    reason = reason.replace("nhóm nhiều nhất là", "tụ dày tại")
    parts = [
        f"{ctx['dm_stem']} tháng {ctx['month_branch']} ({ctx['cach_name']}, {_NHOM_VIET[n_max]} {do_max} độ): {reason}"
    ]
    parts.append(
        f"**Dụng thần (hành nên bổ trợ): {dung}** — {ctx['dung_role']} ({_quan_he_hai_hanh(dung, ctx['dm_el'])}). "
        f"**Hỉ thần (hành hỗ trợ): {hy}** — {ctx['hy_role']} ({_quan_he_hai_hanh(hy, dung)}). "
        f"**Kỵ thần (hành nên tiết chế): {ky}** — {ctx['ky_role']} ({_quan_he_hai_hanh(ky, dung)}, tr. 382)."
    )
    van_bits = []
    if dt.get("van_tot"):
        van_bits.append("thuận " + ", ".join(f"{x.get('ten_nhom', '')} ({x['element']})".strip() for x in dt["van_tot"]))
    if dt.get("van_xau"):
        van_bits.append("tiết chế " + ", ".join(f"{x.get('ten_nhom', '')} ({x['element']})".strip() for x in dt["van_xau"]))
    if van_bits:
        tr_v = f" (tr. {dt['van_trang']})" if dt.get("van_trang") else ""
        parts.append(f"Hướng vận {ctx['day_pair']}: " + "; ".join(van_bits) + f"{tr_v}.")
    hai = dt.get("cach_doc_thu_hai")
    if hai:
        same_note = (
            f"cùng neo **{dung}**"
            if hai.get("trung_dung_than")
            else f"xoay sang **{hai['dung_than_element']}** (bài tiếp theo giữ {dung})"
        )
        parts.append(
            f"**Cách đọc thứ hai.** {hai.get('vi_sao', '').rstrip('.')}: "
            f"đổi trục {hai['dung_than_element']}/{hai['hy_than_element']}/{hai['ky_than_element']} — {same_note}."
        )
    dh = dt.get("dieu_hau")
    if dh:
        dh_note = _trim_so_sach_ref(dh.get("loi_o_la", ""))
        parts.append(
            f"Điều hầu {dh['can_ngay']}–{dh['chi_thang']} (tr. {dh['trang']}): "
            f"{dh.get('loi_sach', '').rstrip('.')} — {dh_note}".rstrip()
        )
    dt_sec["narrative"] = "\n\n".join(parts)


def _personalize_thap_than(tt: dict, ctx: dict) -> None:
    exposed = tt.get("dominant") or []
    if exposed:
        tt["loi_dan"] = (
            f"Can lộ {ctx['year_pair'].split()[0]}/{ctx['month_pair'].split()[0]}/{ctx['hour_pair'].split()[0]} "
            f"hiện nét {', '.join(exposed)} quanh {ctx['dm_stem']} (tr. 85)."
        )
    else:
        tt["loi_dan"] = f"Bốn trụ {ctx['bon_tru']} ít lộ thần ngoài {ctx['dm_stem']} (tr. 85)."
    for prof in tt.get("profiles") or []:
        name = prof["name"]
        pos = ", ".join(prof.get("positions") or [])
        wt = _so_vn(float(prof.get("weight", 0)))
        meaning = _THAN_LOAI_NGAN.get(name, prof.get("ten_sach", name))
        prof["meaning_short"] = f"{meaning} ({pos})"
        prof["narrative"] = (
            f"**{name}** ở {pos} ({wt} độ) mang sắc thái {meaning} cho {ctx['dm_stem']} {ctx['dm_el']}."
        )


def _personalize_combinations(items: list[dict], ctx: dict, is_warning: bool) -> None:
    if not isinstance(items, list):
        return
    tag = "lưu ý" if is_warning else "thuận"
    for item in items:
        loi = item.get("loi_sach", "")
        tr = item.get("trang")
        pos = item.get("positions") or {}
        px = ", ".join(pos.get("x") or [])
        py = ", ".join(pos.get("y") or [])
        where = f"{px} gặp {py}" if (px and py) else f"nền {ctx['day_pair']}"
        if loi and tr:
            item["narrative"] = (
                f"Tổ hợp {tag} trên {ctx['dm_stem']} ({where}): «{loi}» (tr. {tr})."
            )


def _personalize_truong_sinh(ts: dict, ctx: dict) -> None:
    phases = ts.get("phases") or {}
    order_rank = {
        "Đế Vượng": 5, "Lâm Quan": 4, "Quan Đái": 3, "Trường Sinh": 3,
        "Dưỡng": 2, "Mộc Dục": 2, "Thai": 1, "Suy": 1, "Mộ": 0, "Bệnh": -1, "Tử": -2, "Tuyệt": -3,
    }
    items = [(t, ctx["pillars"][t]["branch"], phases.get(t, "")) for t in _CAC_TRU if phases.get(t)]
    if not items:
        return
    peak = max(items, key=lambda x: order_rank.get(x[2], 0))
    low = min(items, key=lambda x: order_rank.get(x[2], 0))
    detail = "; ".join(f"{_TEN_TRU[t]} {br}: {ph.lower()} ({_TRUONG_SINH_Y_NGHIA.get(ph, 'chuyển nhịp')})" for t, br, ph in items)
    chieu = "thuận" if ctx["dm_pol"] == "dương" else "nghịch"
    tail = _TS_TAIL_BY_POL.get(ctx["dm_pol"], _TS_TAIL_BY_POL["dương"]).format(_ty_le=_so_vn(ctx["ty_le"]))
    ts["narrative"] = (
        f"12 cung của {ctx['dm_stem']} ({chieu}, tr. 34–36): {detail}. "
        f"Đỉnh ở trụ {_TEN_TRU[peak[0]]} {peak[1]} ({peak[2].lower()}), "
        f"trũng ở trụ {_TEN_TRU[low[0]]} {low[1]} ({low[2].lower()}). {tail}"
    )


def _personalize_than_sat(ts_sec: dict, ctx: dict) -> None:
    sao = ctx["than_sat"]
    if not ts_sec.get("present") or not sao:
        ts_sec["narrative"] = (
            f"Lá {ctx['bon_tru']} chưa gặp thần sát trong danh mục cổ (tr. 294–326) cho {ctx['dm_stem']}."
        )
        return
    dau = sao[:5]
    n_lanh = sum(1 for s in sao if s.get("polarity") == "lành")
    n_du = sum(1 for s in sao if s.get("polarity") == "dữ")
    n_khac = len(sao) - n_lanh - n_du
    tru_count: dict[str, int] = {}
    for s in sao:
        for v in s.get("vi_tri") or []:
            ten = v.get("ten_tru", "")
            if ten:
                tru_count[ten] = tru_count.get(ten, 0) + 1
    top_tru = max(tru_count, key=lambda k: tru_count[k]) if tru_count else "ngày"
    con = len(sao) - len(dau)
    names = ", ".join(s["name"] for s in dau)
    du_note = f", {n_du} sao dè chừng (tr. 312)" if n_du else ""
    khac_note = f", {n_khac} trung tính" if n_khac else ""
    extra = f" (+{con} sao)" if con > 0 else ""
    tail = _THAN_SAT_TAIL_BY_SEASON.get(ctx["season_group"], _THAN_SAT_TAIL_BY_SEASON["tu_mo"]).format(**ctx)
    ts_sec["narrative"] = (
        f"**{len(sao)} thần sát** quanh {ctx['bon_tru']} ({n_lanh} lành{du_note}{khac_note}), "
        f"dày nhất ở trụ **{top_tru}**: {names}{extra}. {tail}"
    )
    for h in ts_sec.get("highlights") or []:
        desc = h.get("description") or ""
        tr = _rut_trang(desc)
        body = _QUY_TAC_TRANG_RE.sub("", desc).strip()
        h["description"] = f"{body} ({tr})" if tr else body


def _personalize_dai_van(dv_sec: dict, ctx: dict) -> None:
    cur = dv_sec.get("current_cycle")
    dt = ctx["dt_raw"]
    if not cur:
        if ctx["current_age"] is None:
            first = ctx["cycles"][0] if ctx["cycles"] else None
            first_str = f", mở từ **{first['stem']} {first['branch']}**" if first else ""
            dv_sec["narrative"] = (
                f"Chưa truyền tuổi nên chưa xác định {ctx['bon_tru']} ở chặng 10 năm (đại vận) nào; "
                f"{ctx['dm_stem']} {ctx['dm_pol']} khởi tuổi {ctx['starting_age']} ({ctx['direction_label']}){first_str}."
            )
        return
    stem, branch = cur.get("stem", ""), cur.get("branch", "")
    hc = STEM_ELEMENT.get(stem, "")
    hd = BRANCH_ELEMENT.get(branch, "")
    dung, hy, ky = ctx["dung"], ctx["hy"], ctx["ky"]
    nhom_h = {h: n for n, h in ctx["hanh_nhom"].items()}
    vai_c = "dung" if hc == dung else "hy" if hc == hy else "ky" if hc == ky else "trung"
    vai_d = "dung" if hd == dung else "hy" if hd == hy else "ky" if hd == ky else "trung"
    age = ctx["current_age"]
    if age < 25:
        nhip_tuoi = "giai đoạn tích nền và mở rộng trải nghiệm"
    elif age < 40:
        nhip_tuoi = "nhịp dựng trục nghề và trách nhiệm chính"
    elif age < 55:
        nhip_tuoi = "thời kỳ tinh lọc chiều sâu, giữ bền hệ thống"
    else:
        nhip_tuoi = "lúc chọn chất lượng và truyền lại kinh nghiệm"
    can_chi_rel = _quan_he_hai_hanh(hc, hd)
    inter_raw = dv_sec.get("interactions_with_4_pillars") or []
    if inter_raw:
        inter_str = " ".join(_trim_so_sach_ref(x) for x in inter_raw)
    else:
        inter_str = f"{branch} đứng êm với bốn chi gốc của {ctx['bon_tru']}."
    method_line = _DV_METHOD_BY_SEASON.get(ctx["season_group"], _DV_METHOD_BY_SEASON["tu_mo"])
    parts = [
        f"Tuổi **{age}** đang ở chặng 10 năm (đại vận) **{stem} {branch}** "
        f"({cur.get('start_age')}–{cur.get('end_age')} tuổi, {nhip_tuoi}). {method_line}",
        f"  • **{stem}** ({hc}, {_NHOM_VIET.get(nhom_h.get(hc, ''), '')}): {_mo_ta_dai_van_vai(vai_c)}.\n"
        f"  • **{branch}** ({hd}, {_NHOM_VIET.get(nhom_h.get(hd, ''), '')}): {_mo_ta_dai_van_vai(vai_d)}.",
        f"Nội tại {stem}–{branch}: {can_chi_rel} (tr. 123). Đối chiếu gốc: {inter_str}",
    ]
    if dt.get("van_loi_sach"):
        parts.append(f"Ghi chú nhóm này (tr. {dt.get('van_trang')}): {dt['van_loi_sach']}.")
    dv_sec["narrative"] = "\n\n".join(parts)


def _personalize_bo_huong(bh: dict, ctx: dict) -> None:
    dung, hy, ky = ctx["dung"], ctx["hy"], ctx["ky"]
    hd_p, hd_m, hd_g = _HANH_GOI_MO.get(dung, ("", "", ""))
    hh_p, hh_m, _hh_g = _HANH_GOI_MO.get(hy, ("", "", ""))
    hk_p, hk_m, _hk_g = _HANH_GOI_MO.get(ky, ("", "", ""))
    lead = _BO_HUONG_LEAD_BY_SEASON.get(ctx["season_group"], _BO_HUONG_LEAD_BY_SEASON["tu_mo"]).format(**ctx)
    bh["narrative"] = (
        f"{lead} "
        f"Hành nên bổ trợ (dụng thần) của lá là **{dung}** ({hd_p}, sắc {hd_m}, {hd_g}); "
        f"hành hỗ trợ (hỉ thần) là **{hy}** ({hh_p}, sắc {hh_m}). "
        f"Hành nên tiết chế (kỵ thần) là **{ky}** ({hk_p}, sắc {hk_m}) — để điều tiết linh hoạt."
    )


def _personalize_loi_sach_section(sec: dict, ctx: dict, label: str) -> None:
    def _clean_item(item: dict, *, compact_narr: bool = False) -> dict:
        tr = item.get("trang")
        vi_sao = _trim_so_sach_ref(item.get("vi_sao", ""))
        vi_sao = vi_sao.replace("theo cách ước lượng độ", f"với {ctx['dm_stem']}")
        item["vi_sao"] = vi_sao
        item["nguon"] = f"tr. {tr}" if tr else ""
        item["name"] = f"{label} ({item['ma']})" if item.get("ma") else item.get("name", label)
        cau = item.get("cau", "")
        if compact_narr:
            # loi_sach_rong không được bao_menh_pdf/LoiSachList render narrative — tránh đếm trùng 4-gram.
            item["narrative"] = f"{ctx['day_pair']} · mục {item.get('ma', '')} (tr. {tr})."
        else:
            item["narrative"] = f"«{cau}» — {vi_sao}" if cau else vi_sao
        return item

    if isinstance(sec.get("loi_sach"), list):
        sec["loi_sach"] = [_clean_item(dict(it), compact_narr=False) for it in sec["loi_sach"]]
    if isinstance(sec.get("loi_sach_rong"), list):
        sec["loi_sach_rong"] = [_clean_item(dict(it), compact_narr=True) for it in sec["loi_sach_rong"]]
    hai = sec.get("cach_doc_thu_hai")
    if isinstance(hai, dict):
        if isinstance(hai.get("them"), list):
            hai["them"] = [_clean_item(dict(it), compact_narr=False) for it in hai["them"]]
        n_bo = len(hai.get("bo") or [])
        n_them = len(hai.get("them") or [])
        hai["narrative"] = (
            f"Cách phụ ({hai.get('ten', '')}) trên {ctx['day_pair']}: bớt {n_bo}, thêm {n_them}."
        )
    td = sec.get("tom_dem")
    if isinstance(td, dict):
        so_doc = td.get("so_nhom_doc_lap", 0)
        so_trung = td.get("so_cau_trung_dieu_kien", 0)
        extra_trung = f" ({so_doc} gốc riêng, {so_trung} trùng gốc)" if so_trung else ""
        td["narrative"] = (
            f"{ctx['day_pair']} ({ctx['dm_stem']} {ctx['dm_el']}): "
            f"{td.get('so_khen', 0)} khen · {td.get('so_dan', 0)} dặn · {td.get('so_ta', 0)} tả "
            f"/ {td.get('so_cau_trong_so', 0)} câu {label}{extra_trung}."
        )


def _personalize_tinh_cach_muoi_than(result: dict, ctx: dict) -> None:
    tc = result.get("tinh_cach")
    if isinstance(tc, dict):
        _personalize_loi_sach_section(tc, ctx, "mục tính cách")
        tc["chua_chep"] = _TC_CHUA_CHEP_BY_SEASON.get(ctx["season_group"], _TC_CHUA_CHEP_BY_SEASON["tu_mo"]).format(
            dm_stem=ctx["dm_stem"],
            strength_low=ctx["strength_label"].lower(),
            dung=ctx["dung"],
        )
    mt = result.get("muoi_than_tru")
    if isinstance(mt, dict):
        _personalize_loi_sach_section(mt, ctx, "mười thần theo trụ")
        has_tq = any(than == "Thương Quan" for _t, _c, than in ctx["can_lo"])
        tq_note = "đã lộ can lá này, " if has_tq else ""
        mt["cach_xet"] = _MT_CACH_XET_BY_HY.get(ctx["hy"], _MT_CACH_XET_BY_HY["thổ"]).format(**ctx)
        mt["chua_chep"] = _MT_CHUA_CHEP_BY_HY.get(ctx["hy"], _MT_CHUA_CHEP_BY_HY["thổ"]).format(tq_note=tq_note)


def _personalize_closing(ctx: dict) -> str:
    hd_p, _hd_m, hd_g = _HANH_GOI_MO.get(ctx["dung"], ("", "", ""))
    dv_tail = (
        f" Chặng **{ctx['cur_dv']['stem']} {ctx['cur_dv']['branch']}** "
        f"({ctx['cur_dv']['start_age']}–{ctx['cur_dv']['end_age']} tuổi) hợp đo nhịp theo trục {ctx['dung']}–{ctx['ky']}."
        if ctx["cur_dv"]
        else f" Khởi vận tuổi {ctx['starting_age']} ({ctx['direction_label']})."
    )
    vang_tail = (
        f" Khuyết {', '.join(ctx['hanh_vang'])} gợi ý bồi dần qua sinh hoạt."
        if ctx["hanh_vang"]
        else f" Dày nhất **{ctx['hanh_nhieu']}**, mảnh nhất **{ctx['hanh_it']}**."
    )
    tmpl = _CLOSING_BY_SEASON.get(ctx["season_group"], _CLOSING_BY_SEASON["tu_mo"])
    return tmpl.format(**ctx, hd_p=hd_p, hd_g=hd_g, vang_tail=vang_tail, dv_tail=dv_tail)


def _personalize_result(result: dict, state: dict, current_age: int | None) -> dict:
    ctx = _rut_dac_trung(state, current_age)
    result["paradigm_guard"] = _personalize_guard(ctx)
    result["overview"] = _personalize_overview(ctx)
    if isinstance(result.get("cuong_do_nhat_chu"), dict):
        _personalize_cuong_do(result["cuong_do_nhat_chu"], ctx)
    if isinstance(result.get("ngu_hanh_balance"), dict):
        _personalize_ngu_hanh(result["ngu_hanh_balance"], ctx)
    if isinstance(result.get("cach_cuc_luan"), dict):
        _personalize_cach_cuc(result["cach_cuc_luan"], ctx)
    if isinstance(result.get("dung_than_luan"), dict):
        _personalize_dung_than(result["dung_than_luan"], ctx)
    if isinstance(result.get("thap_than_pattern"), dict):
        _personalize_thap_than(result["thap_than_pattern"], ctx)
    if isinstance(result.get("favorable_combinations"), list):
        _personalize_combinations(result["favorable_combinations"], ctx, is_warning=False)
    if isinstance(result.get("warnings"), list):
        _personalize_combinations(result["warnings"], ctx, is_warning=True)
    if isinstance(result.get("truong_sinh_luan"), dict):
        _personalize_truong_sinh(result["truong_sinh_luan"], ctx)
    if isinstance(result.get("than_sat_highlights"), dict):
        _personalize_than_sat(result["than_sat_highlights"], ctx)
    if isinstance(result.get("dai_van_current"), dict):
        _personalize_dai_van(result["dai_van_current"], ctx)
    if isinstance(result.get("bo_huong"), dict):
        _personalize_bo_huong(result["bo_huong"], ctx)
    _personalize_tinh_cach_muoi_than(result, ctx)
    result["closing"] = _personalize_closing(ctx)
    return result


def compose_luan_giai(bat_tu_state: dict, current_age: int | None = None) -> dict:
    """Synthesize a comprehensive Bát Tự interpretation in paradigm tone.

    Args:
        bat_tu_state: Output of `cast_bat_tu(...)` — contains pillars, day_master,
            ngu_hanh, cach_cuc, dung_than, truong_sinh, than_sat, dai_van, etc.
        current_age: Optional. If provided, will identify current Đại Vận cycle.

    Returns:
        Dict with structured narrative sections, ready for JSON API response.
    """
    if "tu_tru" not in bat_tu_state:
        raise ValueError("bat_tu_state must contain 'tu_tru' key (from cast_bat_tu)")

    result = {
        "method_id": METHOD_ID,
        "source_ref": SOURCE_REF,
        "paradigm_guard": PARADIGM_GUARD,
        "overview": _compose_overview(bat_tu_state),
        "cuong_do_nhat_chu": _luan_cuong_do(bat_tu_state),
        "ngu_hanh_balance": _luan_ngu_hanh(bat_tu_state),
        "cach_cuc_luan": _luan_cach_cuc(bat_tu_state),
        "extreme_pattern_luan": _luan_extreme_pattern(bat_tu_state),
        "dung_than_luan": _luan_dung_than(bat_tu_state),
        "thap_than_pattern": _luan_thap_than_pattern(bat_tu_state),
        "favorable_combinations": _detect_favorable_combinations(bat_tu_state),
        "warnings": _detect_warnings(bat_tu_state),
        "truong_sinh_luan": _luan_truong_sinh(bat_tu_state),
        "than_sat_highlights": _luan_than_sat(bat_tu_state),
        "dai_van_current": _luan_dai_van_current(bat_tu_state, current_age),
        "bo_huong": _bo_huong_recommendations(bat_tu_state),
        "tinh_cach": _tinh_cach_theo_sach(bat_tu_state),
        "muoi_than_tru": _muoi_than_tung_tru(bat_tu_state),
        "closing": _compose_closing(bat_tu_state),
    }
    polished = _polish_t1_result(result)
    return _personalize_result(polished, bat_tu_state, current_age)

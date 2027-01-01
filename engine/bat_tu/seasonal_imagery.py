"""Hình tượng Tự nhiên & Mạch Điều tiết Đời thường cho 10 Nhật Chủ × 12 Mùa (`decisions/0053`).

Thuần tất định (0-LLM), không đoán vận hay xếp hạng hơn–kém (`ADR-0037`).
Mọi liên hệ khí hậu/điều hầu bám nguồn phạm vi công cộng (*Cùng Thông Bảo Giám*, *Trích Thiên Tủy*)
và chỉ xuất hiện ở Tầng 3 (`classical_ref_tier3`).
"""
from __future__ import annotations

import unicodedata
from typing import Any

from .constants import HEAVENLY_STEMS, STEM_ELEMENT

# Bảng tên hình ảnh tự nhiên đời thường cho 10 thiên can (Nhật Chủ)
STEM_NATURE_META: dict[str, dict[str, str]] = {
    "Giáp": {"image": "Cây đại thụ", "trait": "ưa đứng vững, vươn thẳng và bám rễ sâu"},
    "Ất": {"image": "Cỏ hoa dây leo", "trait": "mềm dẻo thích nghi, bền nhịp nương theo sáng"},
    "Bính": {"image": "Nắng mặt trời", "trait": "tỏa sáng rộng, sưởi ấm và lan năng lượng nhanh"},
    "Đinh": {"image": "Ngọn đèn ấm", "trait": "gom sáng tập trung, tinh tế và soi rõ chi tiết"},
    "Mậu": {"image": "Núi đá đất đồi", "trait": "vững chãi, giữ nền ổn định và chậm đổi"},
    "Kỷ": {"image": "Đất ẩm vườn nhà", "trait": "dịu lành, nuôi mầm từng chút và kín đáo"},
    "Canh": {"image": "Quặng kim thô", "trait": "rành mạch, dứt khoát và chuộng việc rõ nét"},
    "Tân": {"image": "Trang sức tinh luyện", "trait": "chăm chút chuẩn mực, nhạy cảm với đường nét"},
    "Nhâm": {"image": "Sông lớn ra biển", "trait": "ưa không gian rộng, kết nối và chuyển dòng liên tục"},
    "Quý": {"image": "Mưa sương khe suối", "trait": "thấm chậm, lắng sâu và bồi dưỡng lặng lẽ"},
}

# Khí hậu thực tế theo 12 chi tháng (tiết lệnh mùa)
MONTH_CLIMATE_META: dict[str, dict[str, str]] = {
    "Dần": {"season_group": "xuân", "label": "đầu xuân ấm dần", "climate_tag": "hòa"},
    "Mão": {"season_group": "xuân", "label": "giữa xuân tươi rộ", "climate_tag": "hòa"},
    "Thìn": {"season_group": "xuân", "label": "cuối xuân ẩm chuyển", "climate_tag": "thấp"},
    "Tỵ": {"season_group": "hạ", "label": "đầu hè rực nắng", "climate_tag": "nhiệt"},
    "Ngọ": {"season_group": "hạ", "label": "giữa hè nắng gắt", "climate_tag": "nhiệt"},
    "Mùi": {"season_group": "hạ", "label": "cuối hè oi khô", "climate_tag": "táo"},
    "Thân": {"season_group": "thu", "label": "đầu thu gió mát", "climate_tag": "hòa"},
    "Dậu": {"season_group": "thu", "label": "giữa thu sắc lạnh", "climate_tag": "táo"},
    "Tuất": {"season_group": "thu", "label": "cuối thu hanh ráo", "climate_tag": "táo"},
    "Hợi": {"season_group": "đông", "label": "đầu đông rét ẩm", "climate_tag": "hàn"},
    "Tý": {"season_group": "đông", "label": "giữa đông giá lạnh", "climate_tag": "hàn"},
    "Sửu": {"season_group": "đông", "label": "cuối đông sương băng", "climate_tag": "hàn"},
}

# Câu quy chiếu đời thường cho từng hành điều tiết (không dùng Hán–Việt ở Tầng 1)
ELEMENT_CUE_PLAIN: dict[str, str] = {
    "mộc": "khoảng thoáng phát triển và nhịp sáng tạo mới",
    "hỏa": "hơi ấm khích lệ, sự rõ ràng và động lực tiến tới",
    "thổ": "điểm tựa ổn định, nề nếp và ranh giới rõ ràng",
    "kim": "sự tinh gọn, kỷ luật cắt bỏ phần rườm rà",
    "thủy": "mạch nghỉ ngơi mát lành, khả năng lắng nghe và linh hoạt",
}

# Cặp (gợi ý điều tiết tự nhiên, hành hỗ trợ, mô tả cảnh) viết riêng cho trọn 120 tổ hợp
# Thứ tự tháng: Dần, Mão, Thìn, Tỵ, Ngọ, Mùi, Thân, Dậu, Tuất, Hợi, Tý, Sửu
_MONTH_ORDER = ("Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi", "Tý", "Sửu")

_REGULATION_MATRIX: dict[str, tuple[tuple[str, tuple[str, ...], str], ...]] = {
    "Giáp": (
        ("hơi nắng ấm đầu mùa đánh thức nhựa cây", ("hỏa", "thủy"), "Cây mới bén xuân vẫn còn sương lạnh nên cần nắng nhẹ để bật chồi."),
        ("nhát tỉa gọn gàng và ánh sáng đều để tán không chen rối", ("kim", "hỏa"), "Giữa xuân cây vươn rất khỏe, dễ rối cành nếu thiếu định hướng."),
        ("mạch đất ráo vừa và gió thoáng để rễ bám chắc", ("kim", "hỏa"), "Cuối xuân ẩm nặng, tán lá rộng nhưng cần nền đất thoáng để không úng."),
        ("dòng nước mát tưới gốc cùng bóng râm trưa", ("thủy", "kim"), "Đầu hè nóng tăng nhanh, nhựa cây hao nhiều nên cần tiếp ẩm đều."),
        ("suối ngầm sâu giữ mát cho rễ suốt ngày nắng đỉnh", ("thủy", "kim"), "Giữa hè nắng gắt, thân cây dễ khô nếu thiếu nguồn nước bền."),
        ("cơn mưa rào dịu oi và gió nhẹ giải hơi hầm", ("thủy", "kim"), "Cuối hè đất nóng ẩm bí, cần nước mới để tán xanh không héo cạnh."),
        ("tia nắng ấm giữ nhịp sống và lớp đất mềm bảo vệ gốc", ("hỏa", "thủy"), "Đầu thu gió sắc, vỏ cây săn lại và dễ chịu áp lực cắt tỉa."),
        ("nguồn ấm nhẹ và nước sạch để cây giữ lõi trước gió bấc", ("hỏa", "thủy"), "Giữa thu lạnh khô, cây khó vươn nhanh nhưng dễ rèn cốt chắc."),
        ("nước tưới sâu và ánh sáng dịu giúp cây khỏi khô rễ", ("thủy", "hỏa"), "Cuối thu đất ráo, cần giữ ẩm để lõi gỗ không giòn."),
        ("tia nắng sớm sưởi ấm gốc và khoảng nghỉ yên", ("hỏa", "thổ"), "Đầu đông rét ẩm, cây thu nhựa về gốc để giữ sức bền."),
        ("nắng ban mai xuyên sương tan lạnh cho thân gỗ", ("hỏa", "thổ"), "Giữa đông giá rét, sự ấm áp tinh thần giúp nhịp sống không chùng."),
        ("ánh sáng ấm cùng đất tơi chuẩn bị đón xuân về", ("hỏa", "mộc"), "Cuối đông lạnh ẩm kéo dài, cần hơi ấm dịu để giữ mầm sống."),
    ),
    "Ất": (
        ("nắng ấm vừa đủ để mầm mềm vươn đúng hướng", ("hỏa", "thủy"), "Cỏ non đầu xuân còn gặp gió lạnh, cần hơi ấm khích lệ bước đầu."),
        ("dòng sương dịu và điểm tựa nhỏ để giàn cây gọn gàng", ("thủy", "hỏa"), "Giữa xuân xanh mượt, dễ lan nhiều phía nên cần nhịp chọn lọc."),
        ("nền đất thoáng ấm giúp hoa không đọng ẩm", ("hỏa", "thủy"), "Cuối xuân trời nhiều hơi nước, cần nắng nhẹ để bung sắc."),
        ("giọt sương sớm và gió mát giữ lá mềm khỏi cháy nắng", ("thủy", "mộc"), "Đầu hè nóng sớm, thân cỏ mỏng cần nghỉ ngắn giữa trưa."),
        ("mạch nước mát đều tay để giữ độ tươi bền suốt hè", ("thủy", "kim"), "Giữa hè nắng gay gắt, hoa cỏ dễ mất sức nếu cứ chạy nhanh."),
        ("cơn mưa chiều dịu oi và khoảng râm ổn định", ("thủy", "mộc"), "Cuối hè đất nóng khô mặt, cần nguồn ẩm nhỏ mà đều."),
        ("nắng dịu và điểm bám vững để dây không gãy trước gió thu", ("hỏa", "thủy"), "Đầu thu khí mát nhưng sắc, thân mềm cần người đồng hành tin cậy."),
        ("hơi ấm nhẹ và nguồn nước trong giữ lá không úa sớm", ("hỏa", "thủy"), "Giữa thu se lạnh, cần tránh môi trường quá cứng nhắc kéo dài."),
        ("giọt ẩm nhỏ và đất mềm để giữ sức qua gió hanh", ("thủy", "hỏa"), "Cuối thu khô ráo, cần giữ thói quen nạp lại mỗi ngày."),
        ("nắng vàng đầu ngày làm ấm giàn leo giữa trời rét", ("hỏa", "mộc"), "Đầu đông sương nhiều, hơi ấm giản dị giúp dây giữ nhựa."),
        ("ánh đèn ấm và góc trú yên trước giá buốt đêm đông", ("hỏa", "mộc"), "Giữa đông buốt giá, nhịp sống chậm lại sẽ bảo toàn sức bền."),
        ("hơi ấm đất xuân sớm và sự kiên nhẫn chờ nở", ("hỏa", "mộc"), "Cuối đông ẩm lạnh, chỉ cần giữ nền ấm là mầm sẵn bật."),
    ),
    "Bính": (
        ("hồ nước trong phản chiếu nắng để ánh sáng dịu mắt", ("thủy", "mộc"), "Đầu xuân nắng đang lên, còn dễ gặp gió lạnh xen kẽ."),
        ("mặt nước rộng và không gian thoáng để nắng lan đều", ("thủy", "kim"), "Giữa xuân tươi sáng, năng lượng dồi dào dễ nhiệt tình quá tay."),
        ("mạch nước mát lọc bớt hơi mù dày đặc", ("thủy", "mộc"), "Cuối xuân trời ẩm đục, ánh nắng cần điểm nhấn để đỡ tản mát."),
        ("dòng sông mát rộng để cân lại sức nóng đang dâng", ("thủy", "kim"), "Đầu hè nắng mạnh, nhịp nhanh dễ khiến mọi thứ chóng nóng."),
        ("biển nước dịu mát và khoảng dừng đúng lúc giữa trưa", ("thủy", "kim"), "Giữa hè nắng đỉnh điểm, tiết chế nhịp giúp ánh sáng bền hơn chói."),
        ("cơn gió hồ mát và bóng cây dịu cơn oi chiều", ("thủy", "kim"), "Cuối hè không khí hầm đặc, cần hạ nhiệt để đầu óc sáng rõ."),
        ("nền phẳng gọn và nguồn nước nhỏ để giữ ánh dịu thu", ("thủy", "mộc"), "Đầu thu nắng bớt gắt, thích hợp thu gọn việc đã mở."),
        ("mạch ấm từ nhiên liệu gỗ khô giữ tia nắng thu bền", ("mộc", "thủy"), "Giữa thu trời mát nhanh, cần nhịp đều để khỏi tụt hứng."),
        ("giọt ẩm tinh tế và khoảng nghỉ ngắn khỏi gió khô", ("thủy", "mộc"), "Cuối thu hanh ráo, ánh chiều đẹp nhưng mau tắt."),
        ("đất vững che gió và mầm củi giữ sức ấm giữa trời tối", ("mộc", "thổ"), "Đầu đông lạnh ẩm, ánh nắng bị mây che nên cần nuôi nội lực."),
        ("nguồn nhiên liệu bền và nếp sinh hoạt ấm áp", ("mộc", "thổ"), "Giữa đông ngày ngắn đêm dài, cần giữ lửa nhỏ đều thay vì bùng vội."),
        ("dòng ánh sáng ấm và khoảng lặng tích sức đón mùa mới", ("mộc", "thổ"), "Cuối đông sương lạnh dày, ánh nắng còn mỏng nhưng đang mạnh dần."),
    ),
    "Đinh": (
        ("bó củi khô đều lửa và không gian kín gió", ("mộc", "kim"), "Đầu xuân sương còn lạnh, ánh đèn cần người tiếp nhiên liệu đều."),
        ("thanh gỗ gọn để ngọn lửa cháy sáng mà không bùng khói", ("mộc", "kim"), "Giữa xuân gió đổi chiều, dễ phân tâm bởi nhiều hứng thú mới."),
        ("mặt bàn gọn sạch và tia gió vừa đủ giữ tim đèn rõ", ("mộc", "kim"), "Cuối xuân ẩm nặng, dễ làm dịu mất độ tập trung."),
        ("gió mát nhẹ và khoảng trống an toàn quanh bấc đèn", ("thủy", "kim"), "Đầu hè nóng dần, lửa dễ sáng gắt nếu cứ tăng nhịp liên tục."),
        ("mặt nước yên cạnh hiên để hạ nóng và giữ ánh trong", ("thủy", "kim"), "Giữa hè nóng đỉnh, nghỉ đúng lúc giúp tinh thần đỡ quá tải."),
        ("làn gió chiều mát dịu cơn hầm bí quanh gian đèn", ("thủy", "kim"), "Cuối hè oi ẩm, cần lọc bớt áp lực lặt vặt."),
        ("mầm củi khô sạch và khung sắt gọn để đèn giữ chuẩn", ("mộc", "kim"), "Đầu thu dịu mát, ánh đèn sáng sâu và rất hợp rà soát."),
        ("nhiên liệu gỗ nhẹ đều tay giữ ấm trước sương lạnh", ("mộc", "hỏa"), "Giữa thu khí lạnh xuống nhanh, dễ thấy cô độc nếu thiếu sẻ chia."),
        ("chút ẩm nhẹ và góc ấm chắn gió hanh", ("mộc", "thủy"), "Cuối thu trời khô ráo, nên giữ nhiệt vừa phải tránh căng."),
        ("tấm bình phong gỗ khô giữ ngọn lửa giữa cơn mưa", ("mộc", "hỏa"), "Đầu đông lạnh ẩm, ánh đèn nhỏ rất cần môi trường bảo vệ."),
        ("than ấm cháy bền trong đêm dài giá buốt", ("mộc", "hỏa"), "Giữa đông rét đậm, sự kiên nhẫn và nguồn ấm thân quen là chỗ dựa."),
        ("nhành củi mới phơi khô chuẩn bị bừng sáng sang xuân", ("mộc", "hỏa"), "Cuối đông ẩm buốt, giữ đều ngọn lửa nhỏ là đã đủ vững."),
    ),
    "Mậu": (
        ("tia nắng ấm sưởi sườn đồi và dòng suối nhỏ thoát ẩm", ("hỏa", "thủy"), "Đầu xuân đất đồi còn lạnh, cần ấm nhẹ để hết cứng."),
        ("nắng dịu hong khô sườn núi cùng hàng cây giữ đất", ("hỏa", "thủy"), "Giữa xuân rễ cây ăn sâu, cần rõ ranh giới để không quá sức."),
        ("mạch cây xanh và khe thoát nước giữ sườn đất vững", ("mộc", "thủy"), "Cuối xuân đất nặng nước, cần lưu thông để khỏi trì trệ."),
        ("con suối mát chảy quanh chân núi hạ bớt độ rát", ("thủy", "mộc"), "Đầu hè đá đất nóng lên nhanh, dễ khô cứng khi dồn việc."),
        ("dòng nước sâu và rặng cây râm mát giữ núi dịu hơi", ("thủy", "mộc"), "Giữa hè nắng chói, cần nhịp nghỉ đều thay vì gồng mãi."),
        ("mưa rào chiều thấm mát sườn đồi khô oi", ("thủy", "mộc"), "Cuối hè nóng hầm, nước mát giúp bề mặt bớt nứt nẻ."),
        ("hơi nắng ấm vừa đủ cùng khe nước nhẹ giữ đất tươi", ("hỏa", "thủy"), "Đầu thu mát dần, núi đá dịu lại và dễ làm việc dài hơi."),
        ("dòng nước trong kết hợp ánh ấm nhẹ để đất không rời", ("hỏa", "thủy"), "Giữa thu khô lạnh, cần giữ kết nối mềm thay vì thu mình."),
        ("mạch nước tưới nhẹ và cây xanh giúp sườn thu đỡ cằn", ("thủy", "mộc"), "Cuối thu hanh khô, sức bền vẫn lớn nhưng cần làm mềm nhịp."),
        ("nắng ấm sưởi mặt đá xua tan khí buốt", ("hỏa", "mộc"), "Đầu đông lạnh ẩm, có động lực rõ ràng sẽ đỡ trì hoãn."),
        ("ánh nắng mùa đông kéo dài để tan sương giá quanh núi", ("hỏa", "mộc"), "Giữa đông rét sâu, đất đá đóng cứng cần hơi ấm từ cộng đồng."),
        ("tia ấm sớm và rãnh thoáng nước mở lối đón nắng", ("hỏa", "mộc"), "Cuối đông ẩm lạnh, nền rất vững chỉ chờ thêm nhiệt khởi động."),
    ),
    "Kỷ": (
        ("nắng sớm hong nhẹ và rãnh nước gọn nuôi mầm vườn", ("hỏa", "thủy"), "Đầu xuân đất vườn còn lạnh ẩm, cần ấm dần để dễ bén."),
        ("tia nắng đều và hàng rào gọn cho luống cây thẳng", ("hỏa", "kim"), "Giữa xuân cỏ mọc nhanh, giữ gọn đầu việc sẽ nhẹ hơn."),
        ("ánh nắng trong và dòng thoát nước nhẹ tránh úng đọng", ("hỏa", "kim"), "Cuối xuân ẩm nặng, đất mềm dễ giữ quá nhiều việc chưa gọn."),
        ("giọt nước tưới sáng chiều giữ mặt luống không khô cháy", ("thủy", "mộc"), "Đầu hè nóng tăng, đất vườn mau khô nên cần nhịp chăm đều."),
        ("mạch nước mát sâu giữ ẩm suốt buổi trưa hè gắt", ("thủy", "mộc"), "Giữa hè nắng gay gắt, ưu tiên bồi lại năng lượng hơn ép tiến độ."),
        ("cơn mưa dịu mát hạ hơi oi bức trên mặt đất khô", ("thủy", "mộc"), "Cuối hè nóng ẩm, thêm khoảng thở giúp tâm trí sáng hơn."),
        ("ánh nắng dịu hong ấm đất và chút ẩm giữ tơi xốp", ("hỏa", "thủy"), "Đầu thu khí mát xuống, rất hợp gặt gọn thành quả."),
        ("nắng nhẹ mùa thu giúp luống đất ấm trước gió lạnh", ("hỏa", "thủy"), "Giữa thu se lạnh, cần bồi lại sự hứng khởi bằng việc vừa tay."),
        ("nước tưới vừa đủ cho đất khỏi hanh rời cuối mùa", ("thủy", "hỏa"), "Cuối thu gió khô, cần chăm chút sức khỏe nền."),
        ("tia nắng ấm giữ độ tơi cho mảnh vườn qua mưa rét", ("hỏa", "mộc"), "Đầu đông lạnh ẩm, hơi ấm thân tình giúp lòng yên ổn."),
        ("hơi ấm đều như nắng trưa đông hong khô lớp sương dày", ("hỏa", "mộc"), "Giữa đông giá rét, giữ nhịp sinh hoạt ấm là điều quý nhất."),
        ("ánh nắng đầu năm hong ấm mặt luống chờ gieo", ("hỏa", "mộc"), "Cuối đông ẩm buốt, đất vẫn giàu dưỡng chất chờ thời điểm mở."),
    ),
    "Canh": (
        ("lửa rèn vừa tay và dòng nước nguội đúng nhịp định hình", ("hỏa", "thủy"), "Đầu xuân khí ấm dần, kim loại thô dễ sắc nhưng cần khuôn rõ."),
        ("nhiệt rèn gọn gàng để tạo lưỡi bén mà không quá tay", ("hỏa", "kim"), "Giữa xuân cây cỏ rậm, sức cắt mạnh dễ làm tổn phần mềm."),
        ("đất thoáng cùng lửa nhẹ giúp kim loại giữ độ sáng", ("hỏa", "mộc"), "Cuối xuân ẩm nặng, dễ bám gỉ nếu không làm mới thói quen."),
        ("mạch nước mát giữ thép nguội đều giữa ngày nắng cao", ("thủy", "thổ"), "Đầu hè nóng mạnh, dễ căng cứng nếu đẩy tốc độ suốt ngày."),
        ("dòng nước lạnh vừa đủ làm dịu sức nung giữa trưa hè", ("thủy", "thổ"), "Giữa hè nhiệt đỉnh, kim loại dễ mềm mỏi khi thiếu khoảng nghỉ."),
        ("cơn mưa mát rửa sạch bụi nóng và giúp thép lấy độ dẻo", ("thủy", "kim"), "Cuối hè oi khô, tiết chế phản ứng nhanh sẽ giữ thế cân bằng."),
        ("ngọn lửa rèn tinh gọn giúp khối thép thô ra dáng chuẩn", ("hỏa", "mộc"), "Đầu thu khí kim rất rõ, dễ dứt khoát nhưng cần ấm áp đồng hành."),
        ("hơi lửa ấm và nước cân giúp lưỡi sắc khỏi giòn gãy", ("hỏa", "thủy"), "Giữa thu lạnh sắc, rèn thêm sự mềm dẻo sẽ đi xa hơn."),
        ("dòng nước mát lau dịu cơn gió khô ráo", ("thủy", "mộc"), "Cuối thu đất khô, dễ tự khắt khe quá mức."),
        ("lửa ấm sưởi đều và đất khô giúp kim không nhiễm lạnh ẩm", ("hỏa", "thổ"), "Đầu đông giá ẩm, nghỉ đủ và có mục tiêu rõ giúp bật lại."),
        ("ánh lửa bền làm tan sương giá phủ trên mặt thép lạnh", ("hỏa", "thổ"), "Giữa đông rét sâu, đừng nén cảm xúc quá lâu."),
        ("hơi ấm lò rèn dịu dần đón luồng khí thoáng mới", ("hỏa", "mộc"), "Cuối đông lạnh ẩm, chuẩn bị kế hoạch gọn chờ sang xuân."),
    ),
    "Tân": (
        ("mặt nước trong rửa sạch bụi xuân để ánh ngọc sáng rõ", ("thủy", "hỏa"), "Đầu xuân còn se lạnh, cần nhẹ nhàng để không mất độ tinh."),
        ("dòng nước mát soi sáng đường nét tinh xảo giữa mùa xuân", ("thủy", "hỏa"), "Giữa xuân rộn ràng, giữ tiêu chuẩn rõ mà không cứng nhắc."),
        ("nước sạch lắng phèn giữ viên ngọc sáng qua tháng ẩm", ("thủy", "mộc"), "Cuối xuân dễ bị đục hơi ẩm, làm gọn đầu việc giúp nhẹ lòng."),
        ("mạch nước mát giữ độ bóng mượt khi nắng hè rát dần", ("thủy", "thổ"), "Đầu hè nóng tăng, dễ khó chịu khi bị thúc ép gấp."),
        ("suối lạnh tinh khiết hạ nhiệt giữ bề mặt khỏi rạn nứt", ("thủy", "thổ"), "Giữa hè nắng đỉnh, ưu tiên môi trường mát và yên tĩnh."),
        ("làn nước sạch xua đi hơi oi hầm giữ vẻ tinh gọn", ("thủy", "kim"), "Cuối hè nóng bí, chắt lọc điều cốt lõi sẽ nhẹ đầu."),
        ("mặt nước trong soi sắc thu tạo độ sáng sắc mà dịu", ("thủy", "hỏa"), "Đầu thu khí mát trong, rất hợp hoàn thiện công việc tỉ mỉ."),
        ("dòng nước nhẹ và chút nắng ấm giữ ngọc khỏi lạnh khô", ("thủy", "hỏa"), "Giữa thu sắc lạnh, mềm mỏng với chính mình sẽ bền hơn."),
        ("nguồn ẩm nhỏ làm sáng lại mặt đá giữa gió hanh", ("thủy", "mộc"), "Cuối thu hanh ráo, cần giảm bớt tự phê bình quá gắt."),
        ("tia nắng ấm dịu và nước sạch giữ độ trong giữa mùa lạnh", ("hỏa", "thủy"), "Đầu đông rét ẩm, không khí ấm lòng giúp sáng ý hơn."),
        ("ánh nắng ban mai sưởi ấm viên ngọc giữa băng giá", ("hỏa", "thủy"), "Giữa đông giá lạnh, trò chuyện cởi mở giúp bớt thu kín."),
        ("hơi ấm nhẹ xua sương ẩm trên mặt kim loại cuối mùa đông", ("hỏa", "mộc"), "Cuối đông ẩm lạnh, nghỉ ngơi đều là bước đệm tốt."),
    ),
    "Nhâm": (
        ("bờ đất vững dẫn dòng và nắng ấm đầu mùa xua lạnh", ("hỏa", "thổ"), "Đầu xuân băng tan, sông chảy mạnh cần định hướng rõ kênh."),
        ("tia nắng ấm soi mặt nước và hàng cây hai bên bờ", ("hỏa", "mộc"), "Giữa xuân nước êm rộng, dễ ôm đồm nhiều nhánh cùng lúc."),
        ("đập thoáng giữ dòng sạch và ánh nắng đều hong sương", ("mộc", "hỏa"), "Cuối xuân trời ẩm nặng, lọc bớt việc phụ để dòng chảy nhanh."),
        ("mạch ngầm mát sâu và rặng cây râm chống bốc hơi nắng hè", ("thủy", "kim"), "Đầu hè nóng tăng, mặt sông rộng nhưng dễ hao sức âm thầm."),
        ("mạch ngầm nửa đêm tiếp sức để dòng không cạn", ("thủy", "kim"), "Giữa hè nắng đỉnh, cần khoảng nghỉ sâu để nạp lại nội lực."),
        ("cơn mưa đầu nguồn bổ sung nước mát giải nhiệt", ("thủy", "kim"), "Cuối hè hầm bí, giảm bớt cam kết dàn trải để giữ độ sâu."),
        ("kênh rạch thông thoáng cùng nắng nhẹ để nước trong xanh", ("hỏa", "mộc"), "Đầu thu nước dồi dào, rất hợp kết nối và mở đường mới."),
        ("mạch nước sạch và bờ vững giữ nhịp chảy qua thu lạnh", ("hỏa", "thổ"), "Giữa thu se lạnh, dòng mạnh nhưng nên đi có trọng tâm."),
        ("nắng dịu và bến nghỉ gọn giúp dòng chảy thêm êm ả", ("hỏa", "mộc"), "Cuối thu khô ráo, giữ sức cho chặng đông sắp tới."),
        ("tia nắng ấm xuyên mây tan giá buốt trên mặt sông đầy", ("hỏa", "thổ"), "Đầu đông rét ẩm, dễ trầm lắng nếu thiếu hơi ấm tinh thần."),
        ("ánh nắng trưa đông rọi ấm và bờ đá vững chắn gió bấc", ("hỏa", "thổ"), "Giữa đông nước lạnh sâu, cần người đồng hành sưởi ấm nhịp."),
        ("luồng gió ấm đánh tan váng băng chuẩn bị khai dòng", ("hỏa", "mộc"), "Cuối đông lạnh ẩm, nội lực dồi dào chờ ngày mở lối mới."),
    ),
    "Quý": (
        ("hơi nắng ấm nâng sương nhẹ thành cơn mưa dịu nuôi mầm", ("hỏa", "kim"), "Đầu xuân khí còn lạnh, giọt mưa nhỏ cần thêm chút phấn khởi."),
        ("mạch gió thoáng giữ hơi ẩm thành dòng suối trong", ("kim", "hỏa"), "Giữa xuân mưa phùn dày, sắp xếp gọn gàng giúp tâm trí rõ."),
        ("nắng dịu tan sương mù để nguồn nước chảy liền mạch", ("hỏa", "kim"), "Cuối xuân ẩm nặng, tránh giữ quá nhiều lo nghĩ âm ỉ."),
        ("dòng suối nguồn mát lạnh tiếp sức giữa tiết nắng sớm", ("thủy", "kim"), "Đầu hè nóng mạnh, mưa sương mong manh dễ mau cạn sức."),
        ("mạch nước đá mát sâu giữ nguồn nước khỏi cạn trưa hè", ("thủy", "kim"), "Giữa hè nắng gắt, tuyệt đối cần nhịp nghỉ ngắn đều đặn."),
        ("cơn mưa rào mát đều nối lại mạch ẩm giữa ngày oi", ("thủy", "kim"), "Cuối hè khô nóng, giảm tải việc gấp giúp lòng dịu lại."),
        ("nguồn nước trong ổn định và nắng dịu qua gió thu đầu mùa", ("hỏa", "thủy"), "Đầu thu khí mát thuận, trực giác tinh tế và dễ lắng nghe."),
        ("tia nắng ấm giữ giọt sương thu khỏi đông lạnh", ("hỏa", "thủy"), "Giữa thu se lạnh, cần môi trường thân thiện tránh khép kín."),
        ("làn ẩm nhỏ và nắng nhẹ nuôi mạch suối êm", ("thủy", "hỏa"), "Cuối thu hanh ráo, giữ thói quen uống đủ và ngủ sớm."),
        ("ánh nắng ấm làm tan hơi buốt trên mặt khe", ("hỏa", "thổ"), "Đầu đông lạnh ẩm, chia sẻ suy nghĩ giúp lòng nhẹ hơn."),
        ("tia nắng trưa ấm áp xua tan lớp băng mỏng mặt suối", ("hỏa", "thổ"), "Giữa đông rét đậm, sự hiện diện ấm áp quan trọng hơn lý lẽ."),
        ("nắng sớm khơi ấm hóa băng giá thành nước nguồn", ("hỏa", "mộc"), "Cuối đông ẩm lạnh, từng bước nhỏ đều đặn mở sang mùa mới."),
    ),
}

def _clean_choice(value: str, valid: tuple[str, ...], field: str) -> str:
    txt = unicodedata.normalize("NFC", str(value or "")).strip()
    if txt not in valid:
        raise ValueError(f"{field} không hợp lệ: {value!r}")
    return txt


def get_seasonal_imagery(
    day_stem: str,
    month_branch: str,
    *,
    include_modern: bool = True,
) -> dict[str, Any]:
    """Trả về hình tượng tự nhiên, mạch điều tiết và cặp ẩn dụ hiện đại 2027."""
    stem = _clean_choice(day_stem, HEAVENLY_STEMS, "day_stem")
    branch = _clean_choice(month_branch, _MONTH_ORDER, "month_branch")
    idx = _MONTH_ORDER.index(branch)

    stem_meta = STEM_NATURE_META[stem]
    month_meta = MONTH_CLIMATE_META[branch]
    regulation_phrase, support_els, scene_vi = _REGULATION_MATRIX[stem][idx]

    prep = "vào" if month_meta["label"].startswith(("đầu ", "giữa ", "cuối ")) else "giữa"
    title_vi = f"{stem_meta['image']} {prep} {month_meta['label']} cần {regulation_phrase}"
    cues_vi = [ELEMENT_CUE_PLAIN[el] for el in support_els if el in ELEMENT_CUE_PLAIN]
    element = STEM_ELEMENT[stem]

    result = {
        "day_stem": stem,
        "month_branch": branch,
        "day_element": element,
        "season_group": month_meta["season_group"],
        "climate_tag": month_meta["climate_tag"],
        "title_vi": title_vi,
        "nature_image_vi": stem_meta["image"],
        "nature_trait_vi": stem_meta["trait"],
        "scene_vi": scene_vi,
        "regulation_vi": f"Nhịp điều tiết gợi ý: {regulation_phrase}.",
        "supporting_elements": list(support_els),
        "supporting_cues_vi": cues_vi,
        "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
        "framing_note_vi": (
            "Đây là hình tượng khí hậu giúp hiểu nhịp cân bằng đời thường — "
            "không xếp hạng tốt–xấu hay đoán trước vận mệnh."
        ),
        "classical_ref_tier3": {
            "sources": [
                "Cùng Thông Bảo Giám (phạm vi công cộng — quy chiếu điều hầu theo mùa)",
                "Trích Thiên Tủy (phạm vi công cộng — quy chiếu khí hậu và lưu thông)",
            ],
            "note": f"Nhật chủ {stem} ({element}) sinh tháng {branch} ({month_meta['label']}).",
        },
    }
    if include_modern:
        from .modern_metaphors_2027 import attach_modern_metaphor
        return attach_modern_metaphor(result)
    return result


def list_all_seasonal_imagery() -> list[dict[str, Any]]:
    """Xuất trọn bộ 120 tổ hợp (10 Nhật Chủ × 12 chi tháng) để kiểm chứng phủ kín."""
    return [
        get_seasonal_imagery(stem, branch)
        for stem in HEAVENLY_STEMS
        for branch in _MONTH_ORDER
    ]


__all__ = [
    "ELEMENT_CUE_PLAIN",
    "MONTH_CLIMATE_META",
    "STEM_NATURE_META",
    "get_seasonal_imagery",
    "list_all_seasonal_imagery",
]

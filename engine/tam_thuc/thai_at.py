# -*- coding: utf-8 -*-
"""Thái Ất Thần Số (太乙神數) — Chu kỳ Niên Gia 72 Cục & 360 Năm (Tứ Khố Toàn Thư · PUBLIC-DOMAIN).

Cài đặt đại số chu kỳ theo 《太乙金鏡式經》 (Vương Hi Minh thời Đường, Tứ Khố Toàn Thư):
- Thượng Nguyên Tích Niên (`上元積年`): chuẩn `10.153.917 + year_ce`.
- Chu kỳ 72 Cục Dương Độn (Niên Gia dùng Dương Độn toàn bộ 72 cục; Dương/Âm Độn 2 nửa năm
  thuộc Nhật Gia / Thời Gia — ghi rõ ranh giới).
- Chu kỳ 24 năm Thái Ất (`8` cung ngoại vi bỏ Trung cung `5`, mỗi cung `3` năm: `8 × 3 = 24`).
- Chu kỳ 360 năm Kỷ Nguyên (`5 × 72 = 360` năm đồng bộ với `6 × 60` Hoa Giáp).
- Văn Xương (vòng 18 năm / 16 thần ngoại vi), Kế Thần, Thủy Kích, Chủ Toán & Khách Toán.

Ranh giới khoa học (ADR-0002): chỉ tính đại số lịch pháp chu kỳ `mod 24 / 72 / 360`
của cổ thư để khảo cứu Tam Thức; KHÔNG phán đoán vận mệnh quốc gia hay cá nhân.
"""
from __future__ import annotations

from collections import Counter
from functools import lru_cache
from typing import Any

THAI_AT_EPOCH_OFFSET = 10_153_917  # Thượng Nguyên Giáp Tý chuẩn Đường–Tống (Kim Kính Thức Kinh)

THAI_AT_SOURCE = {
    "title_vi": "Thái Ất Kim Kính Thức Kinh (太乙金鏡式經 — Tứ Khố Toàn Thư)",
    "license_spdx": "PUBLIC-DOMAIN",
    "epistemic_note": (
        "Phép đếm chu kỳ đồng hồ lịch pháp (mod 24, 72, 360) của cổ nhân dùng khảo cứu Tam Thức; "
        "tuyệt đối không phán định cát hung quốc gia hay cá nhân."
    ),
}

# 8 cung ngoại vi bỏ Trung Cung 5 theo vòng thuận Thái Ất
THAI_AT_PALACE_ORDER = (1, 2, 3, 4, 6, 7, 8, 9)
PALACE_INFO = {
    1: {"ten": "Càn (乾)", "huong": "Tây Bắc", "hanh": "Kim"},
    2: {"ten": "Ly (離)", "huong": "Chính Nam", "hanh": "Hỏa"},
    3: {"ten": "Cấn (艮)", "huong": "Đông Bắc", "hanh": "Thổ"},
    4: {"ten": "Chấn (震)", "huong": "Chính Đông", "hanh": "Mộc"},
    5: {"ten": "Trung Cung (中)", "huong": "Trung ương", "hanh": "Thổ"},
    6: {"ten": "Đoài (兌)", "huong": "Chính Tây", "hanh": "Kim"},
    7: {"ten": "Khôn (坤)", "huong": "Tây Nam", "hanh": "Thổ"},
    8: {"ten": "Khảm (坎)", "huong": "Chính Bắc", "hanh": "Thủy"},
    9: {"ten": "Tốn (巽)", "huong": "Đông Nam", "hanh": "Mộc"},
}

# 16 thần vòng ngoài Thái Ất (12 Địa Chi + 4 Tứ Duy Càn/Cấn/Tốn/Khôn)
RING_16 = (
    "Tý", "Sửu", "Cấn", "Dần", "Mão", "Thìn", "Tốn", "Tỵ",
    "Ngọ", "Mùi", "Khôn", "Thân", "Dậu", "Tuất", "Càn", "Hợi",
)
# Ánh xạ 16 thần -> cung số 1..9 (Cửu Cung)
RING_16_TO_PALACE = {
    "Càn": 1, "Hợi": 1, "Tuất": 1,
    "Ngọ": 2,
    "Cấn": 3, "Dần": 3, "Sửu": 3,
    "Mão": 4,
    "Dậu": 6,
    "Khôn": 7, "Mùi": 7, "Thân": 7,
    "Tý": 8,
    "Tốn": 9, "Thìn": 9, "Tỵ": 9,
}
STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
# 5 Nguyên × 72 Cục = 360 năm
NGUYEN_5_NAMES = ("Giáp Tý Nguyên", "Bính Tý Nguyên", "Mậu Tý Nguyên", "Canh Tý Nguyên", "Nhâm Tý Nguyên")
# Trọng số vòng 16 thần từ Cung Thái Ất theo chiều thuận (đếm bước sang Văn Xương / Thủy Kích)
_PALACE_TO_RING_IDX = {1: 14, 2: 8, 3: 2, 4: 4, 6: 12, 7: 10, 8: 0, 9: 6}
# Chuỗi đảo chiều dùng cho Thời Gia Âm Độn (Hạ Chí 90° -> trước Đông Chí 270°)
THAI_AT_PALACE_ORDER_AM = tuple(reversed(THAI_AT_PALACE_ORDER))
# Văn Xương đi qua 16 thần vòng ngoài (18 bước, dừng 2 bước ở Cấn & Khôn)
_WX_SEQ_DUONG = (
    "Thân", "Dậu", "Tuất", "Càn", "Hợi", "Tý", "Sửu", "Cấn", "Cấn",
    "Dần", "Mão", "Thìn", "Tốn", "Tỵ", "Ngọ", "Mùi", "Khôn", "Khôn",
)
_WX_SEQ_AM = (
    "Dần", "Cấn", "Cấn", "Sửu", "Tý", "Hợi", "Càn", "Tuất", "Dậu",
    "Thân", "Khôn", "Khôn", "Mùi", "Ngọ", "Tỵ", "Tốn", "Thìn", "Mão",
)
_GEN_HANH = {"Mộc": "Hỏa", "Hỏa": "Thổ", "Thổ": "Kim", "Kim": "Thủy", "Thủy": "Mộc"}
_CTL_HANH = {"Mộc": "Thổ", "Thổ": "Thủy", "Thủy": "Hỏa", "Hỏa": "Kim", "Kim": "Mộc"}
_HOUR_SLOT_LABELS = {
    "Tý": "23:00–01:00",
    "Sửu": "01:00–03:00",
    "Dần": "03:00–05:00",
    "Mão": "05:00–07:00",
    "Thìn": "07:00–09:00",
    "Tỵ": "09:00–11:00",
    "Ngọ": "11:00–13:00",
    "Mùi": "13:00–15:00",
    "Thân": "15:00–17:00",
    "Dậu": "17:00–19:00",
    "Tuất": "19:00–21:00",
    "Hợi": "21:00–23:00",
}

# Ánh xạ đời thường 2027 cho tầng 1 (KHÔNG chữ Hán, KHÔNG nhãn hù dọa, KHÔNG thuật ngữ cổ)
_PALACE_PLAIN_2027: dict[int, dict[str, str]] = {
    1: {
        "huong_ten": "Tây Bắc",
        "step_vibe_1": "nếp gạn lọc mới mở, tách rõ việc chính phụ",
        "step_vibe_2": "kỷ luật gọn gàng đã vào guồng ổn định",
        "step_vibe_3": "chốt sạch phần dư, khép ngăn hồ sơ",
        "viec_hop_1": "viết ranh giới ưu tiên",
        "viec_hop_2": "dọn gọn tệp tài liệu",
        "viec_hop_3": "rà lại mục đã xong",
        "nen_giam_1": "nhận thêm việc lẻ ngoài cam kết",
        "nen_giam_2": "tranh luận mãi chi tiết nhỏ",
        "nen_giam_3": "để giấy tờ dở dang qua chặng mới",
        "goi_y_2027": "Gom tin nhắn thành đợt cố định rồi chốt gọn bằng gạch đầu dòng.",
    },
    2: {
        "huong_ten": "phía Nam",
        "step_vibe_1": "ánh sáng mới lên, dễ nêu rõ mục tiêu",
        "step_vibe_2": "độ sáng trải rộng, thông tin lan rất nhanh",
        "step_vibe_3": "ánh nắng dịu dần, thu gọn điều cốt lõi",
        "viec_hop_1": "nêu thẳng trọng tâm",
        "viec_hop_2": "đối chiếu kỹ số liệu",
        "viec_hop_3": "ghi lại thống nhất ngắn",
        "nen_giam_1": "phát biểu vội lúc còn nóng",
        "nen_giam_2": "nhận lời khi thiếu dữ kiện",
        "nen_giam_3": "truyền miệng thay cho văn bản",
        "goi_y_2027": "Họp ngắn làm rõ ý rồi lưu thống nhất bằng văn bản rõ ràng.",
    },
    3: {
        "huong_ten": "Đông Bắc",
        "step_vibe_1": "nền móng khởi dựng, bước đầu chậm mà vững",
        "step_vibe_2": "trụ cột giữ chắc, làm đều từng nấc",
        "step_vibe_3": "chân đế khép kín, sẵn sàng chuyển bậc",
        "viec_hop_1": "chắc lại khâu cơ bản",
        "viec_hop_2": "vá tiếp phần dở dang",
        "viec_hop_3": "soát kỹ biên bản giao",
        "nen_giam_1": "đốt cháy giai đoạn sớm",
        "nen_giam_2": "đổi hướng giữa chừng",
        "nen_giam_3": "bỏ qua bước kiểm cuối",
        "goi_y_2027": "Giữ giờ ăn ngủ đều đặn giúp đầu óc bền bỉ giữa nhiều thay đổi.",
    },
    4: {
        "huong_ten": "phía Đông",
        "step_vibe_1": "mầm ý tưởng bật sớm, chuộng phép thử nhỏ",
        "step_vibe_2": "đà khởi động đều tay, dễ nối nhóm",
        "step_vibe_3": "quãng đầu lắng lại, chọn nhánh đáng giữ",
        "viec_hop_1": "dựng bản nháp gọn",
        "viec_hop_2": "gọi thăm hỏi cộng sự",
        "viec_hop_3": "rút bài học thử nghiệm",
        "nen_giam_1": "bung hết sức quá sớm",
        "nen_giam_2": "mở thêm nhánh ngoài sức",
        "nen_giam_3": "mở rộng thiếu phản hồi thật",
        "goi_y_2027": "Thử cỡ nhỏ vài ngày, xem phản hồi thực tế rồi mới nhân rộng.",
    },
    6: {
        "huong_ten": "phía Tây",
        "step_vibe_1": "lời nói chừng mực, mở cửa nghe góp ý",
        "step_vibe_2": "giao tiếp tinh gọn, chỉnh câu chữ khéo",
        "step_vibe_3": "thỏa thuận vào khuôn, khép chuyện êm ái",
        "viec_hop_1": "hỏi lại kỳ vọng hai bên",
        "viec_hop_2": "gọt mượt câu chữ gửi đi",
        "viec_hop_3": "chốt điều khoản rõ ràng",
        "nen_giam_1": "chậm vì soi quá kỹ",
        "nen_giam_2": "ngắt lời khi chưa nghe hết",
        "nen_giam_3": "kéo dài câu chuyện đã xong",
        "goi_y_2027": "Trò chuyện trực tiếp nhẹ nhàng để khớp kỳ vọng trước lúc ký gửi.",
    },
    7: {
        "huong_ten": "Tây Nam",
        "step_vibe_1": "hậu phương êm ấm, bắt đầu gom nguồn lực",
        "step_vibe_2": "nhịp nhà cửa đều đặn, nâng đỡ bền bỉ",
        "step_vibe_3": "chăm chút phần nền để nghỉ đúng lúc",
        "viec_hop_1": "xem lại chi tiêu nền",
        "viec_hop_2": "đỡ đần nhóm đúng phần",
        "viec_hop_3": "xếp gọn sinh hoạt tối",
        "nen_giam_1": "gánh hộ khi mình mệt",
        "nen_giam_2": "chi vụn thiếu dự phòng",
        "nen_giam_3": "giữ mỏi mệt trong lòng",
        "goi_y_2027": "Tách bạch khoản chi cố định với khoản dự phòng và xen quãng nghỉ ngắn.",
    },
    8: {
        "huong_ten": "phía Bắc",
        "step_vibe_1": "không gian lắng sâu, hợp mở sách tìm gốc",
        "step_vibe_2": "nhịp tĩnh đều đặn, gom lực yên ắng",
        "step_vibe_3": "đoạn cuối trầm lắng, sẵn sàng ra sáng",
        "viec_hop_1": "đọc sâu tài liệu chính",
        "viec_hop_2": "soạn phương án dự phòng",
        "viec_hop_3": "tối giản lịch tuần tới",
        "nen_giam_1": "chạy theo tin ồn ào",
        "nen_giam_2": "chốt việc lúc thiếu ngủ",
        "nen_giam_3": "gấp gáp khi chưa rõ gốc",
        "goi_y_2027": "Tắt bớt thông báo một quãng yên tĩnh để giải quyết khâu cần tập trung cao.",
    },
    9: {
        "huong_ten": "Đông Nam",
        "step_vibe_1": "đường dẫn mềm dẻo, mở kênh trao đổi nhẹ",
        "step_vibe_2": "phối hợp uyển chuyển, gỡ vướng từng nấc",
        "step_vibe_3": "thu mạch thông tin, giữ đầu mối gọn",
        "viec_hop_1": "chọn đúng người tư vấn",
        "viec_hop_2": "điều phối lịch mượt mà",
        "viec_hop_3": "nén lại bản hướng dẫn",
        "nen_giam_1": "do dự dù đủ thông tin",
        "nen_giam_2": "xếp lịch họp chồng chéo",
        "nen_giam_3": "lặp lại thông báo nhiều kênh",
        "goi_y_2027": "Rà lại thư mục dùng chung để nhóm làm việc trực tuyến khỏi chồng lịch.",
    },
}

# Tương tác thực của 25 cặp (hành cung nền, hành thần phụ) — diễn giải đời thường, 0 jargon
_PAIR_ELEM_ACTION: dict[tuple[str, str], str] = {
    ("Mộc", "Mộc"): "nhánh cùng chiều nên cứ nối đà thẳng",
    ("Mộc", "Hỏa"): "ý mới nuôi nhiệt, chọn khâu đáng dốc sức",
    ("Mộc", "Thổ"): "vươn rễ chắc đất, gọt bớt việc lan man",
    ("Mộc", "Kim"): "có khuôn cắt tỉa, thống nhất chuẩn trước khi làm",
    ("Mộc", "Thủy"): "nguồn nuôi dịu mát, thuận ủ ý thành bản thảo",
    ("Hỏa", "Mộc"): "củi khô tiếp sáng, rất hợp khai mạch ý tưởng",
    ("Hỏa", "Hỏa"): "độ sáng nhân đôi, dễ làm xong thật nhanh",
    ("Hỏa", "Thổ"): "lửa ấm thành gạch, hãy đóng gói ra kết quả cụ thể",
    ("Hỏa", "Kim"): "nhiệt cao rèn nét, tách rõ phần cần giữ",
    ("Hỏa", "Thủy"): "nước mát ghìm lửa, làm rõ giới hạn trước lúc hứa",
    ("Thổ", "Mộc"): "rễ bám vào nền, cần nới dần thói quen cứng",
    ("Thổ", "Hỏa"): "đất nhận hơi ấm, hợp gom việc vào nếp chắc",
    ("Thổ", "Thổ"): "lớp nền dày dặn, tiến chậm nhưng khó sai sót",
    ("Thổ", "Kim"): "đất nuôi quặng gọn, chắt lọc phần tinh nhất",
    ("Thổ", "Thủy"): "đất giữ dòng chảy, chia rõ phần để khỏi tràn",
    ("Kim", "Mộc"): "lưỡi sắc tỉa gọn, dễ loại bớt nhánh thừa",
    ("Kim", "Hỏa"): "lửa thử thép bền, tránh để bị thúc gấp",
    ("Kim", "Thổ"): "đá chắc trợ khung, thuận hoàn thiện quy trình",
    ("Kim", "Kim"): "hai nếp sắt gọn, rất dễ chốt tiêu chuẩn",
    ("Kim", "Thủy"): "kim trôi theo nước, nên chắt lọc điều cốt yếu",
    ("Thủy", "Mộc"): "nước chảy nuôi cây, ưu tiên chia sẻ chỗ cần dùng",
    ("Thủy", "Hỏa"): "nước gặp ánh nóng, gạn rõ ý trước khi nói",
    ("Thủy", "Thổ"): "bờ đất chắn dòng, hợp vạch lại lịch giới hạn",
    ("Thủy", "Kim"): "nguồn sâu được tiếp lực, thuận nghiên cứu dài",
    ("Thủy", "Thủy"): "mạch nước hợp lưu, giữ nhịp êm sẽ đi xa",
}

_PAIR_ELEM_BRIDGE: dict[tuple[str, str], str] = {
    ("Mộc", "Mộc"): "cùng nhịp phát triển, dễ đồng lòng",
    ("Mộc", "Hỏa"): "góp lời ấm áp giúp nhóm hăng hơn",
    ("Mộc", "Thổ"): "nêu rõ mốc chung để khỏi giậm chân",
    ("Mộc", "Kim"): "cần kiên nhẫn nghe góp ý thẳng",
    ("Mộc", "Thủy"): "dễ tìm người lặng lẽ tiếp sức",
    ("Hỏa", "Mộc"): "mở chuyện khéo sẽ gặp ngay đồng đội",
    ("Hỏa", "Hỏa"): "phản hồi nhanh, nhớ chừa quãng lắng",
    ("Hỏa", "Thổ"): "trình bày đơn giản để người nghe theo kịp",
    ("Hỏa", "Kim"): "thống nhất hẹn sớm kẻo trễ nhịp",
    ("Hỏa", "Thủy"): "giữ giọng mềm khi lịch bị chen ngang",
    ("Thổ", "Mộc"): "lắng nghe đề xuất đổi mới đúng lúc",
    ("Thổ", "Hỏa"): "được hỗ trợ nhiệt tình lúc cần phụ",
    ("Thổ", "Thổ"): "nếp giao tiếp ổn định, ít hiểu lầm",
    ("Thổ", "Kim"): "nên chia rõ vai trò ngay đầu buổi",
    ("Thổ", "Thủy"): "khóa lịch dự phòng để đôi bên thoải mái",
    ("Kim", "Mộc"): "đặt ranh giới nhẹ nhàng tránh căng thẳng",
    ("Kim", "Hỏa"): "nhường nửa nhịp trước lời giục gấp",
    ("Kim", "Thổ"): "dễ tìm được chỗ dựa đáng tin cậy",
    ("Kim", "Kim"): "nói thẳng gọn ý là hiểu nhau ngay",
    ("Kim", "Thủy"): "chủ động giải thích để khỏi sót thông tin",
    ("Thủy", "Mộc"): "sẵn lòng chia sẻ đầu mối đang có",
    ("Thủy", "Hỏa"): "giữ câu ngắn khi trao đổi việc gấp",
    ("Thủy", "Thổ"): "đợi rõ thông lệ mới phối hợp tiếp",
    ("Thủy", "Kim"): "dễ kết nối được người giàu kinh nghiệm",
    ("Thủy", "Thủy"): "nhịp trò chuyện dịu và rất dễ thông",
}

_PAIR_ELEM_TRIM: dict[tuple[str, str], str] = {
    ("Mộc", "Mộc"): "lặp cùng một đà dễ quên kiểm tra",
    ("Mộc", "Hỏa"): "dốc sức quá nhanh dễ hụt hơi chiều",
    ("Mộc", "Thổ"): "muốn sửa mọi thứ cùng lúc dễ rối",
    ("Mộc", "Kim"): "áp lực kỷ luật ngoài dễ làm chùn",
    ("Mộc", "Thủy"): "quá nhiều gợi ý đổ về gây loãng",
    ("Hỏa", "Mộc"): "nhiều ý hay cùng tới dễ ôm quá tải",
    ("Hỏa", "Hỏa"): "nóng vội hai chiều dễ nói quá lời",
    ("Hỏa", "Thổ"): "phân tán sức sang việc vặt không tên",
    ("Hỏa", "Kim"): "đòi hỏi quá chặt khiến khó xoay xở",
    ("Hỏa", "Thủy"): "cản trở bất ngờ dễ buộc mình vội",
    ("Thổ", "Mộc"): "thay đổi đột ngột dễ xáo trộn nền",
    ("Thổ", "Hỏa"): "nhận dồn kỳ vọng khiến lịch phình to",
    ("Thổ", "Thổ"): "giữ mãi nếp cũ dễ bị ì nhịp",
    ("Thổ", "Kim"): "tự ép hoàn hảo làm hao sức bền",
    ("Thổ", "Thủy"): "muốn kiểm soát chi tiết gây mỏi đầu",
    ("Kim", "Mộc"): "siết tiêu chuẩn chặt khiến người quanh ngại",
    ("Kim", "Hỏa"): "sức ép tiến độ làm mất độ chuẩn",
    ("Kim", "Thổ"): "nhiều khâu phụ chồng lên khó cắt gọn",
    ("Kim", "Kim"): "quá sắc cạnh dễ tạo cảm giác xa",
    ("Kim", "Thủy"): "rải đều tâm trí làm hụt mũi nhọn",
    ("Thủy", "Mộc"): "chiều theo đề nghị ngoài làm hao giờ",
    ("Thủy", "Hỏa"): "muốn giải quyết ngay dễ vấp hiểu lầm",
    ("Thủy", "Thổ"): "khung cứng bất ngờ dễ làm khựng đà",
    ("Thủy", "Kim"): "dồn nhiều nguồn tin gây quá tải nghĩ",
    ("Thủy", "Thủy"): "kéo dài suy tính dễ trôi qua cơ hội",
}

# 16 vị trí vòng ngoài chuyển sang hướng đời thường + hành động / cầu nối / ma sát (không nêu tên quẻ hay Địa Chi)
_RING_16_PLAIN: dict[str, dict[str, str]] = {
    "Tý": {
        "huong": "chính Bắc",
        "mood": "tĩnh sâu",
        "focus": "rút vào khoảng yên để ngẫm kỹ gốc việc",
        "bridge": "hẹn trả lời gọn vào khung giờ rảnh",
        "friction": "thức khuya lướt tin làm loãng tập trung",
    },
    "Sửu": {
        "huong": "Bắc chếch Đông",
        "mood": "lưu gọn",
        "focus": "cất gọn giấy tờ cũ và khóa đầu việc tồn",
        "bridge": "nối nhịp bằng mốc bàn giao dễ kiểm",
        "friction": "giữ quá lâu việc đáng khép sổ sớm",
    },
    "Cấn": {
        "huong": "Đông Bắc",
        "mood": "vững nền",
        "focus": "soát lại nền móng trước khi sang bước mới",
        "bridge": "nêu rõ nguyên tắc ngay từ đầu buổi",
        "friction": "cứng nhắc khiến lịch khó uốn nắn",
    },
    "Dần": {
        "huong": "Đông chếch Bắc",
        "mood": "khởi mầm",
        "focus": "phác thảo bản đầu tiên cho ý còn mới",
        "bridge": "rủ đúng cộng sự gánh cùng đoạn mở",
        "friction": "vội muốn thấy ngay kết quả sau một buổi",
    },
    "Mão": {
        "huong": "chính Đông",
        "mood": "mở nhịp",
        "focus": "đẩy nhanh phần sáng tạo nhỏ và trao đổi ngắn",
        "bridge": "giữ không khí thoáng cho ai cũng góp ý",
        "friction": "nhảy sang việc khác trước lúc chốt xong",
    },
    "Thìn": {
        "huong": "Đông chếch Nam",
        "mood": "tụ ý",
        "focus": "gom dữ kiện lẻ thành bản tóm tắt dùng ngay",
        "bridge": "điều hòa nhẹ hai luồng ý kiến khác nhau",
        "friction": "ôm cả việc lớn lẫn việc vặt gây loãng",
    },
    "Tốn": {
        "huong": "Đông Nam",
        "mood": "nhẹ kênh",
        "focus": "gửi tin ngắn gọn qua một kênh duy nhất",
        "bridge": "dùng lời mềm gỡ vướng trong nhóm nhỏ",
        "friction": "phân vân giữa nhiều phương án gần nhau",
    },
    "Tỵ": {
        "huong": "Nam chếch Đông",
        "mood": "soi kỹ",
        "focus": "soi lại chi tiết hở rồi chỉnh cho khớp",
        "bridge": "nhắc sớm lịch hẹn để tránh trùng giờ",
        "friction": "để ý quá nhiều nhận xét vụn vặt",
    },
    "Ngọ": {
        "huong": "chính Nam",
        "mood": "sáng thẳng",
        "focus": "đưa trọng tâm ra trao đổi thẳng và sáng",
        "bridge": "phản hồi nhanh bằng câu ngắn dễ nhớ",
        "friction": "phản ứng gắt khi gặp người chậm nhịp",
    },
    "Mùi": {
        "huong": "Nam chếch Tây",
        "mood": "chăm chút",
        "focus": "chỉnh góc làm việc và phần trình bày êm mắt",
        "bridge": "hỏi thăm ấm áp chỗ đồng đội đang kẹt",
        "friction": "nể nang gật đầu dù lịch đã kín",
    },
    "Khôn": {
        "huong": "Tây Nam",
        "mood": "đỡ nền",
        "focus": "củng cố hậu cần và kiểm lại đồ thiết yếu",
        "bridge": "chia việc vừa sức từng người trong nhóm",
        "friction": "ôm băn khoăn trong lòng không chịu nói",
    },
    "Thân": {
        "huong": "Tây chếch Nam",
        "mood": "nhanh gọn",
        "focus": "chẻ việc khó thành thao tác nhanh dứt khoát",
        "bridge": "xoay xở linh hoạt khi lịch đổi sát giờ",
        "friction": "làm song song nhiều khâu dễ sót lỗi",
    },
    "Dậu": {
        "huong": "chính Tây",
        "mood": "sắc gọn",
        "focus": "cắt phần rườm rà, chốt đúng chuẩn cần giữ",
        "bridge": "xác nhận lại cam kết bằng vài câu ngắn",
        "friction": "soi lỗi gắt khiến buổi họp căng thẳng",
    },
    "Tuất": {
        "huong": "Tây chếch Bắc",
        "mood": "khóa hẹn",
        "focus": "khóa mục tiêu đã xong và giữ giờ nghỉ",
        "bridge": "báo trước ngay nếu cần dời lịch hẹn",
        "friction": "lo xa quá mức chuyện chưa chắc đến",
    },
    "Càn": {
        "huong": "Tây Bắc",
        "mood": "dứt khoát",
        "focus": "xếp rõ ưu tiên số một rồi gạt việc phụ",
        "bridge": "chốt một người giữ nhịp tránh dẫm chân",
        "friction": "áp đặt nhịp riêng của mình lên cả nhóm",
    },
    "Hợi": {
        "huong": "Bắc chếch Tây",
        "mood": "lắng kết",
        "focus": "ghi bài học sau chặng làm rồi buông áp lực",
        "bridge": "nối thân tình nhưng chừa khoảng thở riêng",
        "friction": "kéo dài do dự trước việc cần khép sớm",
    },
}

_STEP_PLAIN_THOI = {
    1: "đầu chặng",
    2: "giữa chặng",
    3: "cuối chặng",
}

_PAIR_PACE_PLAIN: dict[tuple[str, str], str] = {
    ("ngan", "ngan"): "Trong ngoài đều gọn, hợp giải quyết nhanh từng đầu việc lẻ",
    ("ngan", "vua"): "Việc riêng chốt sớm, khâu phối hợp chia vài lượt kiểm ngắn",
    ("ngan", "dai"): "Nội bộ gọn nhanh nhưng phía ngoài kéo dài, đặt lịch nhắc rõ",
    ("vua", "ngan"): "Khâu chính chia chặng vừa, phản hồi bên ngoài đến rất nhanh",
    ("vua", "vua"): "Hai phía đi nhịp trung bình, thuận chia đoạn rồi soát dần",
    ("vua", "dai"): "Nền mình giữ đều, áp lực ngoài dai dẳng nên chừa đệm giờ",
    ("dai", "ngan"): "Đường dài cần bền, đừng đổi hướng lớn vì tin vội thoáng qua",
    ("dai", "vua"): "Mạch chính bền qua nhiều nấc, giao tiếp ngoài gọn từng đợt",
    ("dai", "dai"): "Cả hai đều kéo dài, cần lịch nghỉ xen giữa các mốc rà soát",
}

# Mở đầu đa dạng theo đúng độ lệch thực tế (Chủ - Khách) và chiều mùa (đang mở / đang lắng)
_TILT_OPEN_DUONG: dict[str, str] = {
    "chu_manh": "Tự chủ nổi trội +{gap} nấc giữa đà tăng sáng.",
    "chu_vua": "Phía mình nắm nhịp +{gap} nấc khi thế đang mở.",
    "chu_nhe": "Nghiêng nhẹ về nội lực +{gap} nấc lúc đầu đà.",
    "can_bang": "Hai phía ngang sức đúng 0 nấc trên nhịp tăng.",
    "khach_nhe": "Nhích nhẹ phía ngoài {gap} nấc giữa mùa lên.",
    "khach_vua": "Ngoại cảnh dẫn hơn {gap} nấc khi nhịp mở rộng.",
    "khach_manh": "Sức kéo ngoài trội {gap} nấc giữa lúc sáng dần.",
}
_TILT_OPEN_AM: dict[str, str] = {
    "chu_manh": "Giữa quãng lắng, nội lực vẫn trội +{gap} nấc.",
    "chu_vua": "Trong đà thu gọn, phía mình chủ động +{gap} nấc.",
    "chu_nhe": "Mùa dịu lại vẫn nghiêng nội bộ +{gap} nấc.",
    "can_bang": "Nửa năm lắng dịu giữ cân bằng 0 nấc.",
    "khach_nhe": "Nhịp lắng chạm nhẹ ngoại cảnh {gap} nấc.",
    "khach_vua": "Tín hiệu ngoài lấn {gap} nấc khi mùa dịu.",
    "khach_manh": "Ngoại cảnh đẩy mạnh {gap} nấc giữa quãng thu.",
}

_SOLAR_TERM_PLAIN: dict[str, str] = {
    "Đông chí": "Đêm dài nhất năm, ngủ sớm và giữ ấm cổ chân.",
    "Tiểu hàn": "Rét khô dần, uống nước ấm từng ngụm nhỏ.",
    "Đại hàn": "Đỉnh lạnh cuối đông, giữ nhịp ổn định tránh quá sức.",
    "Lập xuân": "Đầu xuân chuyển ẩm, dọn bàn và chốt ba ưu tiên.",
    "Vũ thủy": "Mưa phùn dễ ẩm giấy, sao lưu tệp và mở thoáng phòng.",
    "Kinh trập": "Nhịp sống dậy nhanh, khởi động vận động nhẹ buổi sáng.",
    "Xuân phân": "Ngày đêm bằng nhau, cân lại giờ làm với giờ nghỉ.",
    "Thanh minh": "Trời quang dịu, thăm người thân và khép việc cũ.",
    "Cốc vũ": "Mưa cuối xuân mềm đất, kiên nhẫn nuôi việc dài.",
    "Lập hạ": "Nắng gắt dần, đưa việc khó lên đầu buổi sáng.",
    "Tiểu mãn": "Nóng ẩm tăng, bù nước lọc và ăn trưa nhẹ bụng.",
    "Mang chủng": "Việc đầu hè dày hơn, khóa danh sách trước tối.",
    "Hạ chí": "Ngày dài nhất năm, chợp mắt ngắn giữa trưa.",
    "Tiểu thử": "Oi nóng mới lên, chọn khung mát để di chuyển.",
    "Đại thử": "Nắng đỉnh giữa hè, làm chặng ngắn rồi vươn vai.",
    "Lập thu": "Gió heo may nhẹ, rà gọn kế hoạch nửa cuối năm.",
    "Xử thử": "Nắng chiều dịu bớt, xem lại ghi chú và bớt đồ thừa.",
    "Bạch lộ": "Sáng se lạnh hơn, giữ ấm ngực và ăn sáng đủ.",
    "Thu phân": "Trời cân nhịp, thuận đối thoại phẳng hai phía.",
    "Hàn lộ": "Hanh khô rõ, dưỡng ẩm và cho mắt nghỉ định kỳ.",
    "Sương giáng": "Chênh nhiệt ngày đêm, mang áo khoác mỏng.",
    "Lập đông": "Khí thu lại rõ, bồi đắp kiến thức nền và giữ chi.",
    "Tiểu tuyết": "Áp lực cuối năm tăng, bám chặt giờ đi ngủ.",
    "Đại tuyết": "Quãng tĩnh trước tổng kết, khép gọn việc dở.",
}

_HOUR_PLAIN_2027: dict[str, str] = {
    "Tý": "Đêm sâu (23–1h): hạn chế màn hình xanh, ưu tiên ngủ.",
    "Sửu": "Khuya muộn (1–3h): tránh chốt quyết định lớn giờ này.",
    "Dần": "Rạng sáng (3–5h): giữ yên ắng đến lúc thức hẳn.",
    "Mão": "Sáng sớm (5–7h): hít thở sâu, chọn một việc trọng tâm.",
    "Thìn": "Đầu sáng (7–9h): rất đẹp cho mạch suy nghĩ liền lạc.",
    "Tỵ": "Giữa sáng (9–11h): tỉnh táo cao, hợp họp ngắn chốt ý.",
    "Ngọ": "Quãng trưa (11–13h): ăn đúng bữa và rời màn hình.",
    "Mùi": "Đầu chiều (13–15h): dễ chùng nhịp, hợp rà tài liệu.",
    "Thân": "Xế chiều (15–17h): hoàn tất phần dở và gửi phản hồi.",
    "Dậu": "Chiều muộn (17–19h): khép việc, chuyển về gia đình.",
    "Tuất": "Tối sớm (19–21h): ăn tối thư thả, đọc vài trang sách.",
    "Hợi": "Tối muộn (21–23h): hạ đèn, ghi ba dòng kết ngày.",
}

_NGUYEN_5_PLAIN = (
    "Mở nhịp vòng ba thế kỷ",
    "Nối đà chặng hai",
    "Giữa vòng năm chặng lớn",
    "Chặng tư hợp gạn lọc",
    "Chặng cuối hướng nền mới",
)

# Diễn đạt đời thường ấm áp, đúng ngữ pháp cho Niên Gia (0 chữ Hán, 0 số kỹ thuật, 0 đoán vận)
_NIEN_STEM_CLAUSE = (
    "thẳng thắn tách rõ điều cốt lõi trước khi bắt tay",
    "mềm dẻo điều chỉnh từng khâu nhỏ để giữ sự êm thuận",
    "làm sáng tỏ mục tiêu chung ngay từ những buổi đầu",
    "giữ ngọn lửa làm việc ấm đều, tránh đốt sức dồn dập",
    "xây dựng nền tảng vững chắc rồi mới tính chuyện mở rộng",
    "chăm chút chu đáo những phần việc nền tảng dễ bị bỏ quên",
    "mạnh dạn lược bỏ các đầu việc phụ để giữ sự gọn gàng",
    "kiên nhẫn trau chuốt chi tiết để thành phẩm thật chỉn chu",
    "khơi thông luồng trao đổi để thông tin đi xuyên suốt",
    "lắng lại rà soát từ gốc rễ trước khi chuyển sang bước kế",
)
_NIEN_BRANCH_CLAUSE = (
    "ưu tiên sự tĩnh tại và chiều sâu suy nghĩ",
    "đi chậm mà chắc, bền bỉ qua từng việc nhỏ",
    "chủ động khơi mở tinh thần khởi động từ sớm",
    "nuôi dưỡng các ý tưởng mới đang nảy nở nhẹ nhàng",
    "gom nhặt dữ kiện rời rạc thành bức tranh liền mạch",
    "quan sát kỹ từng mối nối trước khi chốt phương án",
    "giữ sinh khí tích cực nhưng chừa khoảng nghỉ trưa",
    "dành thêm sự quan tâm ấm áp cho hậu phương và nhóm",
    "linh hoạt xoay chuyển khi lịch trình có thay đổi",
    "cắt gọn sự rườm rà và khép việc đúng cam kết",
    "kiên định giữ đúng mốc hẹn và nguyên tắc đã bàn",
    "lắng lòng nhìn lại bài học cũ trước vòng mới",
)
_BUCKET_SHORT = {
    "ngan": "gọn nhanh",
    "vua": "vừa tầm",
    "dai": "dài hơi",
}
_DINH_PHRASE = {
    "gọn": "biên độ gọn nhẹ",
    "vừa": "biên độ vừa phải",
    "rộng": "không gian hành động thoáng rộng",
    "dài": "nhịp vận động bền dài",
}
_NIEN_TILT_STEP: dict[int, dict[str, str]] = {
    1: {
        "chu_manh": "Phần tự chủ trong tay bạn chiếm ưu thế rõ rệt ngay từ đầu chặng",
        "chu_vua": "Bạn có lợi thế chủ động khá rõ để tự sắp xếp nhịp làm việc mới",
        "chu_nhe": "Đà khởi đầu nghiêng nhẹ về phía sự chủ động của riêng bạn",
        "can_bang": "Nội lực bên trong và bối cảnh bên ngoài mở màn khá cân bằng",
        "khach_nhe": "Yếu tố bên ngoài bắt đầu tác động nhẹ vào kế hoạch mở đầu",
        "khach_vua": "Hoàn cảnh bên ngoài dẫn nhịp khá rõ nên cần thích nghi khéo từ đầu",
        "khach_manh": "Sức kéo từ bối cảnh bên ngoài rất mạnh ngay lúc bước vào chặng mới",
    },
    2: {
        "chu_manh": "Ở giữa chặng, sự chủ động từ phía bạn vẫn là trụ cột nổi bật nhất",
        "chu_vua": "Giữa vòng ba năm, bạn vẫn giữ thế tự chủ vững vàng trước biến động",
        "chu_nhe": "Nhịp giữa năm nhích nhẹ về phía kế hoạch mà bạn tự đặt ra",
        "can_bang": "Hai phía trong và ngoài giữ thế ngang sức ổn định suốt năm giữa",
        "khach_nhe": "Tín hiệu từ môi trường xung quanh nổi hơn kế hoạch cá nhân đôi chút",
        "khach_vua": "Bối cảnh bên ngoài giữ vai trò định hình khá rõ cho năm giữa chặng",
        "khach_manh": "Lực tác động bên ngoài lấn át rõ rệt nên lịch trình cần linh hoạt cao",
    },
    3: {
        "chu_manh": "Khi khép lại chặng ba năm, quyền chủ động vẫn nằm vững trong tay bạn",
        "chu_vua": "Cuối chặng, bạn vẫn nắm thế tự quyết tốt để chốt gọn các mục tiêu lớn",
        "chu_nhe": "Đoạn cuối năm nghiêng nhẹ về những điều bạn tự bền bỉ xây đắp",
        "can_bang": "Năm khép chặng giữ được sự hài hòa cân đối giữa ý định riêng và hoàn cảnh",
        "khach_nhe": "Bối cảnh chung có phần ảnh hưởng nhẹ tới cách bạn thu xếp cuối chặng",
        "khach_vua": "Nhịp bên ngoài vẫn kéo khá rõ lúc bạn bước vào giai đoạn hoàn tất",
        "khach_manh": "Cuối chặng chịu lực kéo lớn từ xung quanh, nên ưu tiên thích ứng nhẹ nhàng",
    },
}
_NIEN_KET_LEAN: dict[str, str] = {
    "chu_manh": "nội lực nổi trội hẳn",
    "chu_vua": "chủ động hơn rõ rệt",
    "chu_nhe": "nghiêng nhẹ về phía mình",
    "can_bang": "trong ngoài cân bằng",
    "khach_nhe": "hơi chịu tác động bên ngoài",
    "khach_vua": "bối cảnh ngoài dẫn nhịp rõ",
    "khach_manh": "lực kéo ngoài rất mạnh",
}
_NIEN_PALACE_STEP_TIPS: dict[int, tuple[str, str, str]] = {
    1: (
        "Đầu chặng, lập ba gạch đầu dòng ưu tiên rõ ràng.",
        "Giữa chặng, gom tin nhắn thành khung giờ cố định.",
        "Cuối chặng, khép gọn hồ sơ tồn rồi mới mở mới.",
    ),
    2: (
        "Khởi đầu sáng rõ: nêu mục tiêu trước khi bàn chi tiết.",
        "Lúc thông tin lan rộng: họp ngắn rồi lưu văn bản.",
        "Chặng thu gọn: đối chiếu lại cam kết trên một trang.",
    ),
    3: (
        "Năm dựng nền: ưu tiên lịch sinh hoạt đều từng tuần.",
        "Năm giữ trụ: vá chắc khâu đang dở thay vì đổi hướng.",
        "Năm khép đế: rà biên bản giao nhận trước bậc kế.",
    ),
    4: (
        "Thử bản nháp nhỏ vài ngày để xem phản hồi thực tế.",
        "Gọi trao đổi sớm với cộng sự cùng giữ nhịp khởi động.",
        "Chọn lại nhánh đáng giữ sau đợt thử, cắt phần lan man.",
    ),
    6: (
        "Hỏi kỹ kỳ vọng hai phía ngay từ cuộc hẹn mở đầu.",
        "Chỉnh câu chữ nhẹ nhàng cho bản gửi đi dễ hiểu.",
        "Chốt gọn điều khoản rồi khép nhẹ câu chuyện đã xong.",
    ),
    7: (
        "Tách riêng khoản cố định với khoản dự phòng từ đầu năm.",
        "Chia việc đúng phần và giữ quãng nghỉ ngắn đều đặn.",
        "Xếp gọn sinh hoạt tối để hồi sức cho chặng mới.",
    ),
    8: (
        "Chừa khoảng yên đọc sâu tài liệu gốc trước khi bàn.",
        "Giữ phương án dự phòng gọn nhẹ và ngủ đủ giờ.",
        "Tối giản lịch tuần để chuẩn bị bước ra nhịp mới.",
    ),
    9: (
        "Chọn đúng một đầu mối trao đổi giúp kênh khỏi loãng.",
        "Rà thư mục dùng chung để nhóm khỏi xếp trùng lịch.",
        "Nén bản hướng dẫn còn vài dòng cốt lõi dễ tra lại.",
    ),
}

_DINH_TOAN_BAND_TEXT = (
    (10, "gọn"),
    (20, "vừa"),
    (30, "rộng"),
    (40, "dài"),
)


def _quan_he_ngu_hanh(base_hanh: str, other_hanh: str) -> str:
    """Quan hệ tương tác Ngũ hành từ góc nhìn cung Thái Ất (thuần cấu trúc, không đoán vận)."""
    if base_hanh == other_hanh:
        return "đồng hành"
    if _GEN_HANH[other_hanh] == base_hanh:
        return "sinh nhập"
    if _GEN_HANH[base_hanh] == other_hanh:
        return "sinh xuất"
    if _CTL_HANH[other_hanh] == base_hanh:
        return "khắc nhập"
    return "khắc xuất"


def _cadence_bucket(so: int) -> str:
    if so < 10:
        return "ngan"
    if so <= 16:
        return "vua"
    return "dai"


def _tilt_band(diff: int) -> str:
    if diff == 0:
        return "can_bang"
    mag = abs(diff)
    if diff > 0:
        if mag <= 2:
            return "chu_nhe"
        if mag <= 6:
            return "chu_vua"
        return "chu_manh"
    if mag <= 2:
        return "khach_nhe"
    if mag <= 6:
        return "khach_vua"
    return "khach_manh"


def _dinh_toan_label(dinh_toan: int) -> str:
    for upper, text in _DINH_TOAN_BAND_TEXT:
        if dinh_toan <= upper:
            return text
    return "dài"


def _cap_first(text: str) -> str:
    return text[0].upper() + text[1:] if text else text


_TILT_STEP_PREFIX: dict[str, str] = {
    "chu": "tự cầm nhịp",
    "khach": "nương theo bối cảnh",
    "hoa": "giữ thế cân",
}

_VX_ELEM_STYLE: dict[str, dict[str, str]] = {
    "Mộc": {"cach": "mở từng nhánh nhỏ", "goi": "dáng vươn mới", "ne": "Bớt ôm dàn trải:"},
    "Hỏa": {"cach": "đi đợt ngắn rõ ràng", "goi": "nhịp sáng nhanh", "ne": "Hạ bớt nóng vội:"},
    "Thổ": {"cach": "xếp từng khối chắc tay", "goi": "nền đằm bền", "ne": "Tránh lì một chỗ:"},
    "Kim": {"cach": "cắt gọn theo tiêu chuẩn", "goi": "nếp sắc gọn", "ne": "Nới nhẹ sự căng:"},
    "Thủy": {"cach": "giữ quãng yên liền mạch", "goi": "dòng lắng sâu", "ne": "Chốt sớm điều trù trừ:"},
}


def _vx_tk_axis_note(vx_than: str, tk_than: str, vx_h: str, tk_h: str) -> str:
    """Quan hệ khoảng cách vòng 16 giữa hướng trọng tâm và hướng ma sát (thuần hình học)."""
    if vx_than in RING_16 and tk_than in RING_16:
        raw = abs(RING_16.index(vx_than) - RING_16.index(tk_than))
        dist = min(raw, 16 - raw)
    else:
        dist = -1
    if dist == 0:
        return f"Trùng đúng góc {vx_h}, tách riêng việc cốt lõi."
    if dist == 8:
        return f"Hai cực đối diện ({vx_h} – {tk_h}), dung hòa từng bước."
    if 1 <= dist <= 3:
        return f"Hai góc sát kề ({vx_h} – {tk_h}), lọc kỹ trước lúc làm."
    if 4 <= dist <= 6:
        return f"Góc lệch vừa ({vx_h} sang {tk_h}, cách {dist} nấc)."
    return f"Hai góc cách xa ({vx_h} – {tk_h}, {dist} nấc), dễ tách bạch."


def _dir_phrase(huong_raw: str) -> str:
    """Chuẩn hóa tên hướng đời thường để tránh lặp 'tại phía ...' hay 'ở phía ...'."""
    h = huong_raw.strip()
    if h.startswith("phía "):
        return f"hướng {h[5:]}"
    return f"hướng {h}"


def _nien_overlap_note(
    cung_ta: int,
    cung_vx: int,
    cung_kt: int,
    cung_tk: int,
    ta_dir: str,
    vx_dir: str,
    kt_dir: str,
    tk_dir: str,
    vx_than: str,
    tk_than: str,
) -> str:
    """Mô tả vị trí giao nhau giữa các vùng trọng tâm bằng tiếng Việt tự nhiên (không dùng 'nấc')."""
    if cung_vx == cung_tk:
        return f"Điểm cần tập trung và điểm dễ gây mỏi cùng rơi về {vx_dir}, nên tách bạch rõ việc chính phụ."
    if cung_tk == cung_ta:
        return f"Sức ép dễ chạm ngay nền {ta_dir}, hãy chậm lại một nhịp trước khi phản hồi."
    if cung_vx == cung_ta:
        return f"Vùng tập trung trùng với nền {ta_dir}, chỉ cần bám đúng trọng tâm là mọi việc nhẹ nhàng hơn."
    if cung_kt == cung_ta:
        return f"Khâu kết nối nằm sát nền {ta_dir}, trao đổi thẳng thắn sẽ giúp đỡ hiểu lầm."
    if cung_vx == cung_kt:
        return f"Công việc chính và khâu phối hợp thuận đường ở {vx_dir}, rất dễ chia sẻ đầu việc."
    if cung_kt == cung_tk:
        return f"Khâu trung chuyển ở {kt_dir} dễ chậm nhịp, nên nhắc hẹn từ sớm."
    if vx_than in RING_16 and tk_than in RING_16:
        raw = abs(RING_16.index(vx_than) - RING_16.index(tk_than))
        dist = min(raw, 16 - raw)
    else:
        dist = -1
    if dist == 0:
        return f"Mọi điểm chú ý hội tụ tại {vx_dir}, càng giữ mục tiêu gọn càng nhẹ đầu."
    if dist == 8:
        return f"{_cap_first(vx_dir)} và {tk_dir} nằm đối xứng nhau, giữ nhịp cân đối sẽ dễ thở hơn."
    if 1 <= dist <= 3:
        return f"Hai vùng {vx_dir} và {tk_dir} khá sát nhau, cần lọc kỹ việc đáng giữ trước khi làm."
    if 4 <= dist <= 6:
        return f"Vùng ưu tiên ở {vx_dir} tách khá rõ khỏi vùng dễ vướng tại {tk_dir}."
    return f"Hai vùng {vx_dir} và {tk_dir} cách xa nhau nên rất dễ phân tách rõ việc cần làm và việc nên bớt."


def _overlap_note(
    cung_ta: int,
    cung_vx: int,
    cung_kt: int,
    cung_tk: int,
    ta_h: str,
    vx_h: str,
    kt_h: str,
    tk_h: str,
    vx_than: str,
    tk_than: str,
) -> str:
    """Ghi chú hình học thực tế gắn đúng hướng khi các vị trí trùng hoặc tách cung."""
    if cung_vx == cung_tk:
        return f"Điểm nhấn lẫn sức ép tại {vx_h}: lọc rõ việc chính."
    if cung_tk == cung_ta:
        return f"Va chạm sát {ta_h}: chậm nửa nhịp trước lúc đáp."
    if cung_vx == cung_ta:
        return f"Trọng tâm trùng nền {ta_h}: bám gốc sẽ nhẹ."
    if cung_kt == cung_ta:
        return f"Cầu nối sát {ta_h}: trao đổi thẳng đỡ vòng."
    if cung_vx == cung_kt:
        return f"Mạch chính liền vai nối ở {vx_h}: dễ phân việc."
    if cung_kt == cung_tk:
        return f"Trung chuyển tại {kt_h} dễ vướng: nhắc hẹn sớm."
    return _vx_tk_axis_note(vx_than, tk_than, vx_h, tk_h)


def _compute_core_positions(cuc_72: int, don_mode: str = "duong") -> dict[str, Any]:
    """Tính vị trí 8 cung ngoại vi, Văn Xương, Kế Thần, Thủy Kích & Chủ/Khách toán tất định."""
    if don_mode not in ("duong", "am"):
        raise ValueError(f"don_mode không hợp lệ: {don_mode!r} (chỉ nhận 'duong' hoặc 'am')")
    is_duong = don_mode == "duong"
    palace_order = THAI_AT_PALACE_ORDER if is_duong else THAI_AT_PALACE_ORDER_AM
    wx_seq = _WX_SEQ_DUONG if is_duong else _WX_SEQ_AM

    pos_24 = (cuc_72 - 1) % 24
    thai_at_palace = palace_order[pos_24 // 3]
    buoc_trong_cung = (pos_24 % 3) + 1

    pos_18 = (cuc_72 - 1) % 18
    van_xuong_than = wx_seq[pos_18]
    if is_duong:
        ke_than = BRANCHES[(BRANCHES.index("Dần") - ((cuc_72 - 1) % 12)) % 12]
        ke_anchor = RING_16.index("Dần")
    else:
        ke_than = BRANCHES[(BRANCHES.index("Thân") + ((cuc_72 - 1) % 12)) % 12]
        ke_anchor = RING_16.index("Thân")

    ke_ring_idx = RING_16.index(ke_than)
    wx_ring_idx = RING_16.index(van_xuong_than)
    thuy_kich_idx = (ke_ring_idx + (_PALACE_TO_RING_IDX[thai_at_palace] - ke_anchor)) % 16
    thuy_kich_than = RING_16[thuy_kich_idx]

    chu_toan, chu_loai = _tinh_toan_so(thai_at_palace, wx_ring_idx)
    khach_toan, khach_loai = _tinh_toan_so(thai_at_palace, thuy_kich_idx)
    dinh_toan = (chu_toan + khach_toan) % 40 or 40
    tuong_quan = (
        "Chủ > Khách"
        if chu_toan > khach_toan
        else ("Khách > Chủ" if khach_toan > chu_toan else "Chủ = Khách (hòa)")
    )

    return {
        "cycle_24_pos": pos_24 + 1,
        "thai_at": {
            "cung": thai_at_palace,
            "nam_trong_cung": buoc_trong_cung,
            **PALACE_INFO[thai_at_palace],
        },
        "van_xuong": {"than": van_xuong_than, "cung": RING_16_TO_PALACE[van_xuong_than]},
        "ke_than": {"than": ke_than, "cung": RING_16_TO_PALACE[ke_than]},
        "thuy_kich": {"than": thuy_kich_than, "cung": RING_16_TO_PALACE[thuy_kich_than]},
        "toan_so": {
            "chu_toan": chu_toan,
            "chu_loai": chu_loai,
            "khach_toan": khach_toan,
            "khach_loai": khach_loai,
            "dinh_toan": dinh_toan,
            "tuong_quan": tuong_quan,
            "ghi_chu_phap": "chỉ số đại số rút gọn (chưa phải trọng số cổ điển Vô Thiên / Vô Địa / Vô Nhân — 無天/無地/無人)",
        },
    }


@lru_cache(maxsize=2)
def _cycle_72_base_rates(don_mode: str) -> dict[str, Any]:
    """Tỷ lệ nền tất định quét đủ 72 cục của mô hình rút gọn (đảm bảo số liệu luôn khớp mã)."""
    tq: Counter[str] = Counter()
    palaces: Counter[int] = Counter()
    for c in range(1, 73):
        core = _compute_core_positions(c, don_mode=don_mode)
        tq[core["toan_so"]["tuong_quan"]] += 1
        palaces[core["thai_at"]["cung"]] += 1
    return {
        "so_cuc_quet": 72,
        "ty_le_tuong_quan_pct": {
            key: round(100.0 * tq[key] / 72, 2)
            for key in ("Chủ > Khách", "Khách > Chủ", "Chủ = Khách (hòa)")
        },
        "dem_tuong_quan_72": {
            key: tq[key]
            for key in ("Chủ > Khách", "Khách > Chủ", "Chủ = Khách (hòa)")
        },
        "ty_le_moi_cung_ngoai_vi_pct": round(100.0 * (sum(palaces.values()) / 8) / 72, 2),
        "moi_cung_bang_nhau": all(palaces[p] == 9 for p in THAI_AT_PALACE_ORDER),
        "trung_cung_5_ty_le_pct": 0.0 if palaces[5] == 0 else round(100.0 * palaces[5] / 72, 2),
    }


def _tinh_toan_so(tai_yi_palace: int, target_ring_idx: int) -> tuple[int, str]:
    """Đếm vòng 16 thần từ vị trí Thái Ất tới Văn Xương (Chủ) hoặc Thủy Kích (Khách).

    Lưu ý: đây là **chỉ số đại số rút gọn** (`dist + tai_yi_palace`), chưa cài bộ
    trọng số cổ điển `無天 / 無地 / 無人` và phép tính Thủy Kích đầy đủ của *Kim Kính Thức Kinh*.
    """
    start = _PALACE_TO_RING_IDX[tai_yi_palace]
    dist = (target_ring_idx - start) % 16
    so = dist + tai_yi_palace if dist > 0 else 10 + tai_yi_palace
    if so < 10:
        loai = "Đơn toán (trạng thái gọn / tĩnh)"
    elif so <= 16:
        loai = "Đoản toán (nhịp trung bình)"
    else:
        loai = "Trường toán (nhịp kéo dài / biến động rộng)"
    return so, loai


def build_thai_at_3layer_reading(chart: dict[str, Any]) -> dict[str, Any]:
    """Dựng bản đọc 3 tầng (đời thường 2027 · cấu trúc tất định · cổ truyền Public Domain).

    Hoạt động trực tiếp trên cả đầu ra của `tinh_thai_at_nien_gia(...)` (kể cả bản cũ chưa có
    `reading_3_layers`) lẫn `tinh_thai_at_thoi_gia_from_datetime(...)`.
    """
    if not isinstance(chart, dict) or "thai_at" not in chart or "toan_so" not in chart:
        raise ValueError("chart phải là đầu ra hợp lệ của tinh_thai_at_nien_gia hoặc tinh_thai_at_thoi_gia_from_datetime.")

    ta = chart["thai_at"]
    vx = chart["van_xuong"]
    kt = chart["ke_than"]
    tk = chart["thuy_kich"]
    ts = chart["toan_so"]
    inputs = chart.get("inputs") or {}

    mode = "thoi_gia" if chart.get("mode") == "thoi_gia" else "nien_gia"
    don_mode = "am" if chart.get("don_mode") == "am" else "duong"
    cung_so = int(ta["cung"])
    if cung_so not in _PALACE_PLAIN_2027:
        raise ValueError(f"Cung Thái Ất ngoài 8 cung ngoại vi hợp lệ: {cung_so}")
    buoc = int(ta.get("nam_trong_cung", 1))
    chu_toan = int(ts["chu_toan"])
    khach_toan = int(ts["khach_toan"])
    dinh_toan = int(ts["dinh_toan"])
    tuong_quan = str(ts["tuong_quan"])
    hanh_ta = str(ta.get("hanh", PALACE_INFO[cung_so]["hanh"]))

    # Tầng 2: gói dữ liệu cấu trúc tất định trước để dùng chính quan hệ thật làm đầu vào cho tầng 1
    def _pack_than(node: dict[str, Any]) -> dict[str, Any]:
        c_num = int(node["cung"])
        info = PALACE_INFO[c_num]
        return {
            "than": node["than"],
            "cung": c_num,
            "ten_cung": info["ten"],
            "huong": info["huong"],
            "hanh": info["hanh"],
            "quan_he_voi_thai_at": _quan_he_ngu_hanh(hanh_ta, info["hanh"]),
        }

    vx_pack = _pack_than(vx)
    kt_pack = _pack_than(kt)
    tk_pack = _pack_than(tk)

    plain = _PALACE_PLAIN_2027[cung_so]
    chu_bucket = _cadence_bucket(chu_toan)
    khach_bucket = _cadence_bucket(khach_toan)
    diff = chu_toan - khach_toan
    band = _tilt_band(diff)
    dinh_label = _dinh_toan_label(dinh_toan)

    vx_meta = _RING_16_PLAIN.get(str(vx_pack["than"]), _RING_16_PLAIN["Tý"])
    kt_meta = _RING_16_PLAIN.get(str(kt_pack["than"]), _RING_16_PLAIN["Tý"])
    tk_meta = _RING_16_PLAIN.get(str(tk_pack["than"]), _RING_16_PLAIN["Tý"])
    vx_rel_text = _PAIR_ELEM_ACTION[(hanh_ta, vx_pack["hanh"])]
    kt_rel_text = _PAIR_ELEM_BRIDGE[(vx_pack["hanh"], kt_pack["hanh"])]
    tk_rel_text = _PAIR_ELEM_TRIM[(vx_pack["hanh"], tk_pack["hanh"])]
    vx_style = _VX_ELEM_STYLE[vx_pack["hanh"]]
    step_num = buoc if buoc in (1, 2, 3) else 2
    step_vibe = plain[f"step_vibe_{step_num}"]
    viec_hop_step = plain[f"viec_hop_{step_num}"]
    nen_giam_step = plain[f"nen_giam_{step_num}"]
    tilt_key = "chu" if diff > 0 else ("khach" if diff < 0 else "hoa")
    tilt_prefix = _TILT_STEP_PREFIX[tilt_key]
    ta_huong_cap = _cap_first(plain["huong_ten"])

    if mode == "thoi_gia":
        hour_branch = str(inputs.get("hour_branch", ""))
        hour_slot = str(inputs.get("hour_slot_label", _HOUR_SLOT_LABELS.get(hour_branch, "khung hai giờ hiện tại")))
        eff_date_vn = str(inputs.get("effective_date_vn", "")).strip()
        solar_term = str(inputs.get("solar_term_vi", "")).strip()
        moc_thoi_gian_vi = f"Khung giờ {hour_slot} ngày {eff_date_vn}" if eff_date_vn else f"Khung giờ {hour_slot}"
        step_label = _STEP_PLAIN_THOI.get(buoc, "giữa chặng")
        open_table = _TILT_OPEN_DUONG if don_mode == "duong" else _TILT_OPEN_AM
        nhan_dien_core = open_table[band].format(gap=abs(diff))
        term_note = _SOLAR_TERM_PLAIN.get(solar_term, "")
        hour_note = _HOUR_PLAIN_2027.get(hour_branch, "")
        goi_y_parts = [p for p in (term_note, hour_note) if p]
        if solar_term:
            goi_y_2027 = f"{solar_term}: {' '.join(goi_y_parts)}" if goi_y_parts else f"{solar_term}: {plain['goi_y_2027']}"
        else:
            goi_y_2027 = " ".join(goi_y_parts) or plain["goi_y_2027"]
    else:
        year_ce = int(chart["year_ce"])
        moc_thoi_gian_vi = f"Năm {year_ce}" if year_ce >= 0 else f"Năm {abs(year_ce)} trước Công nguyên"
        year_phrase = f"năm {year_ce}" if year_ce >= 0 else f"năm {abs(year_ce)} trước Công nguyên"
        stem_idx = (year_ce - 4) % 10
        branch_idx = (year_ce - 4) % 12
        can_chi_nam = str(chart.get("can_chi_nam") or f"{STEMS[stem_idx]} {BRANCHES[branch_idx]}")
        stem_clause = _NIEN_STEM_CLAUSE[stem_idx]
        branch_clause = _NIEN_BRANCH_CLAUSE[branch_idx]
        tip_step = _NIEN_PALACE_STEP_TIPS[cung_so][step_num - 1]
        nguyen_name = str(chart.get("nguyen_5", ""))
        nguyen_idx = NGUYEN_5_NAMES.index(nguyen_name) if nguyen_name in NGUYEN_5_NAMES else 0
        nguyen_note = _NGUYEN_5_PLAIN[nguyen_idx]
        chu_short = _BUCKET_SHORT[chu_bucket]
        khach_short = _BUCKET_SHORT[khach_bucket]
        dinh_phrase = _DINH_PHRASE[dinh_label]
        tilt_sent = _NIEN_TILT_STEP[step_num][band]
        ket_lean_phrase = _NIEN_KET_LEAN[band]
        ta_dir = _dir_phrase(plain["huong_ten"])
        vx_dir = _dir_phrase(vx_meta["huong"])
        kt_dir = _dir_phrase(kt_meta["huong"])
        tk_dir = _dir_phrase(tk_meta["huong"])
        kt_bridge_sent = _cap_first(kt_meta["bridge"])
        tk_friction = tk_meta["friction"]
        overlap = _nien_overlap_note(
            cung_so,
            vx_pack["cung"],
            kt_pack["cung"],
            tk_pack["cung"],
            ta_dir,
            vx_dir,
            kt_dir,
            tk_dir,
            str(vx_pack["than"]),
            str(tk_pack["than"]),
        )
        if step_num == 1:
            nhan_dien = f"Mở đầu chặng ba năm ở {ta_dir}: {step_vibe}. {tilt_sent}."
            pace_pair_sent = (
                f"cả việc riêng lẫn phối hợp bên ngoài đều hợp nhịp {chu_short}"
                if chu_short == khach_short
                else f"phần việc riêng đi nhịp {chu_short}, còn phối hợp bên ngoài ở mức {khach_short}"
            )
            nhip_hanh_dong = (
                f"Trong {year_phrase} ({can_chi_nam}), {pace_pair_sent}. "
                f"{kt_bridge_sent}. {_cap_first(kt_rel_text)}."
            )
            viec_nen_lam = (
                f"Trước hết, hãy {viec_hop_step}. Cũng nên {vx_meta['focus']}. "
                f"{_cap_first(vx_rel_text)}. {overlap}"
            )
            dieu_nen_giam = (
                f"Đừng {tk_friction}, đồng thời hạn chế {nen_giam_step}. "
                f"Cần lưu ý: {tk_rel_text}."
            )
            goi_y_2027 = (
                f"{tip_step} {nguyen_note}. Tinh thần phù hợp cho {year_phrase} là {stem_clause}."
            )
            tong_ket = (
                f"{moc_thoi_gian_vi} ({can_chi_nam}) mở nhịp tại {ta_dir} với {dinh_phrase}: "
                f"{ket_lean_phrase}, chú trọng {vx_dir} và giữ nhẹ {tk_dir}."
            )
        elif step_num == 2:
            nhan_dien = f"Năm giữa chặng ở {ta_dir} cho thấy {step_vibe}. {tilt_sent}."
            pace_pair_sent = (
                f"cả việc riêng lẫn phần đối ngoại đều hợp mức {chu_short}"
                if chu_short == khach_short
                else f"việc riêng nên {chu_short}, còn phần đối ngoại giữ ở mức {khach_short}"
            )
            nhip_hanh_dong = (
                f"Bước vào {can_chi_nam}, {pace_pair_sent}. "
                f"{kt_bridge_sent}. Về giao tiếp, {kt_rel_text}."
            )
            viec_nen_lam = (
                f"Một việc rất đáng ưu tiên là {viec_hop_step}. "
                f"Bên cạnh đó, hãy {vx_meta['focus']}. Trọng tâm là {vx_style['cach']}. {overlap}"
            )
            dieu_nen_giam = (
                f"Nên bớt {nen_giam_step}, và đừng {tk_friction}. "
                f"Điểm dễ mất sức năm nay: {tk_rel_text}."
            )
            goi_y_2027 = (
                f"{tip_step} Một thói quen tốt cho {year_phrase} là {branch_clause}."
            )
            tong_ket = (
                f"{moc_thoi_gian_vi} ({can_chi_nam}) ổn định nền tại {ta_dir}, {dinh_phrase}: "
                f"{ket_lean_phrase}, ưu tiên {vx_dir} và giảm căng ở {tk_dir}."
            )
        else:
            nhan_dien = f"Khép lại chặng ba năm quanh {ta_dir}: {step_vibe}. {tilt_sent}."
            pace_pair_sent = (
                f"từ khâu cá nhân tới phối hợp ngoài đều giữ nhịp {chu_short}"
                if chu_short == khach_short
                else f"khâu cá nhân phù hợp cách làm {chu_short}; phối hợp bên ngoài nên giữ nhịp {khach_short}"
            )
            nhip_hanh_dong = (
                f"Trong năm {can_chi_nam}, {pace_pair_sent}. "
                f"{kt_bridge_sent}; {kt_rel_text}."
            )
            viec_nen_lam = (
                f"Trước khi sang chặng mới, hãy {viec_hop_step} rồi {vx_meta['focus']}. "
                f"{_cap_first(vx_rel_text)}. {overlap}"
            )
            dieu_nen_giam = (
                f"Ở năm khép chặng, hạn chế {nen_giam_step}; đừng {tk_friction}. "
                f"Điều dễ gặp lúc cuối chặng: {tk_rel_text}."
            )
            goi_y_2027 = (
                f"{tip_step} Trước khi chuyển sang năm mới, nên {stem_clause} và {branch_clause}."
            )
            tong_ket = (
                f"{moc_thoi_gian_vi} ({can_chi_nam}) hoàn tất chặng ở {ta_dir}, {dinh_phrase}: "
                f"{ket_lean_phrase}, dồn sức về {vx_dir} và để thoáng {tk_dir}."
            )

    if mode == "thoi_gia":
        overlap = _overlap_note(
            cung_so,
            vx_pack["cung"],
            kt_pack["cung"],
            tk_pack["cung"],
            plain["huong_ten"],
            vx_meta["huong"],
            kt_meta["huong"],
            tk_meta["huong"],
            str(vx_pack["than"]),
            str(tk_pack["than"]),
        )
        nhan_dien = (
            f"{nhan_dien_core} {ta_huong_cap} ({step_label} {buoc}/3, {tilt_prefix}): {vx_meta['mood']}, {step_vibe}; "
            f"ưu tiên {vx_meta['huong']}."
        )
        nhip_hanh_dong = (
            f"Nghiêng {vx_meta['mood']} ({chu_toan}–{khach_toan}): {_PAIR_PACE_PLAIN[(chu_bucket, khach_bucket)].lower()}. "
            f"{_cap_first(kt_meta['bridge'])}, {kt_rel_text}."
        )
        viec_nen_lam = (
            f"{_cap_first(vx_meta['focus'])} ({vx_rel_text}), kèm {viec_hop_step}. {overlap}"
        )
        dieu_nen_giam = (
            f"Trong thế {vx_meta['mood']}, bớt {tk_meta['friction']}; {tk_rel_text}. "
            f"Tránh {nen_giam_step}."
        )

        if diff > 0:
            ket_lean = f"nội lực +{diff}"
        elif diff < 0:
            ket_lean = f"ngoài lấn {abs(diff)}"
        else:
            ket_lean = "cân sức"
        tong_ket = (
            f"{moc_thoi_gian_vi} — {ket_lean} ({dinh_label} {dinh_toan}/40): "
            f"tựa {plain['huong_ten']}, mở {vx_meta['huong']}, dịu {tk_meta['huong']}."
        )
    don_label_short = "Dương Độn" if don_mode == "duong" else "Âm Độn"
    hanh_khi_tom_tat = (
        f"Thái Ất cư cung {cung_so} — {ta['ten']} (hành {hanh_ta}, hướng {ta['huong']}, bước {buoc}/3, {don_label_short}). "
        f"Văn Xương tại {vx_pack['than']} (cung {vx_pack['cung']} · {vx_pack['hanh']} → {vx_pack['quan_he_voi_thai_at']}); "
        f"Kế Thần tại {kt_pack['than']} (cung {kt_pack['cung']} · {kt_pack['hanh']} → {kt_pack['quan_he_voi_thai_at']}); "
        f"Thủy Kích tại {tk_pack['than']} (cung {tk_pack['cung']} · {tk_pack['hanh']} → {tk_pack['quan_he_voi_thai_at']})."
    )

    # Tầng 3: nguồn cổ truyền Public Domain & biên độ tham chiếu tất định
    rates = _cycle_72_base_rates(don_mode)
    if mode == "thoi_gia":
        pham_vi_do = (
            f"72 cục Thời Gia ({don_label_short}: 6 ngày × 12 canh giờ, quét trực tiếp mô hình rút gọn)"
        )
        nguyen_tac = (
            "Thái Ất Thời Gia xoay 72 cục theo nhịp 12 canh giờ/ngày (6 ngày trọn 1 vòng 72 cục, "
            "60 ngày = 720 canh giờ = đúng 10 vòng), tách Dương Độn từ Đông Chí (270°) tới trước Hạ Chí (90°) "
            "và Âm Độn từ Hạ Chí (90°) tới trước Đông Chí (270°)."
        )
        ghi_chu_do_phu = (
            "Dùng chỉ số canh giờ theo vòng 60 Hoa Giáp ngày × 12 Địa Chi giờ để bảo đảm liên tục qua mốc 23:00 "
            "và tôn trọng quy tắc lùi giờ Việt Nam 1943–1975; chưa tái dựng hằng số Tích Thời gốc Đường–Tống "
            "hay bộ trọng số cổ điển Vô Thiên / Vô Địa / Vô Nhân."
        )
    else:
        pham_vi_do = (
            "360 năm Niên Gia = 5 × 72 cục (Dương Độn; 1864–2223 đối chiếu khớp tuyệt đối với 72 cục cơ sở)"
        )
        nguyen_tac = (
            "Thái Ất Niên Gia dùng Thượng Nguyên Tích Niên chia vòng 72 cục Dương Độn và 360 năm (5 Nguyên × 72 cục "
            "đồng bộ trọn 6 vòng 60 Hoa Giáp), đi qua 8 cung ngoại vi (bỏ Trung Cung 5, mỗi cung 3 năm/vòng 24 năm)."
        )
        ghi_chu_do_phu = (
            "Chủ Toán, Khách Toán và Thủy Kích trong engine là chỉ số đại số rút gọn để minh họa cấu trúc, "
            "chưa cài bộ trọng số cổ điển Vô Thiên / Vô Địa / Vô Nhân của Kim Kính Thức Kinh."
        )

    return {
        "schema_version": "thai_at_3layer_v1",
        "mode": mode,
        "layer_1_doi_thuong": {
            "nhan_dien_nhanh": nhan_dien,
            "nhip_hanh_dong": nhip_hanh_dong,
            "viec_nen_lam": viec_nen_lam,
            "dieu_nen_giam": dieu_nen_giam,
            "moc_thoi_gian_vi": moc_thoi_gian_vi,
            "goi_y_2027": goi_y_2027,
            "tong_ket": tong_ket,
        },
        "layer_2_cau_truc": {
            "che_do": "Thời Gia (theo khung 2 giờ)" if mode == "thoi_gia" else "Niên Gia (theo năm Công lịch)",
            "cuc_72": int(chart["cuc_72"]),
            "don_loai": str(chart.get("don_loai", don_label_short)),
            "cung_thai_at": {
                "so_cung": cung_so,
                "ten": ta["ten"],
                "huong": ta["huong"],
                "hanh": hanh_ta,
                "buoc_trong_cung": buoc,
            },
            "cac_than_chinh": {
                "van_xuong": vx_pack,
                "ke_than": kt_pack,
                "thuy_kich": tk_pack,
            },
            "chu_khach": {
                "chu_toan": chu_toan,
                "chu_loai": str(ts["chu_loai"]),
                "khach_toan": khach_toan,
                "khach_loai": str(ts["khach_loai"]),
                "dinh_toan": dinh_toan,
                "tuong_quan": tuong_quan,
                "hieu_so_chu_tru_khach": chu_toan - khach_toan,
            },
            "hanh_khi_tom_tat": hanh_khi_tom_tat,
            "ghi_chu_phap": str(ts.get("ghi_chu_phap", "")),
        },
        "layer_3_co_truyen": {
            "nguon_co_truyen": THAI_AT_SOURCE["title_vi"],
            "license_spdx": THAI_AT_SOURCE["license_spdx"],
            "nguyen_tac_chu_ky": nguyen_tac,
            "bien_do_tham_chieu": {
                "pham_vi_do": pham_vi_do,
                "ty_le_tuong_quan_pct": rates["ty_le_tuong_quan_pct"],
                "ty_le_moi_cung_ngoai_vi_pct": rates["ty_le_moi_cung_ngoai_vi_pct"],
                "trung_cung_5_ty_le_pct": rates["trung_cung_5_ty_le_pct"],
            },
            "ghi_chu_do_phu_mo_hinh": ghi_chu_do_phu,
            "ranh_gioi_nhan_thuc": (
                "Phép đếm chu kỳ lịch pháp chỉ là công cụ khảo cứu và gợi ý tự quan sát nhịp sinh hoạt; "
                "không dự báo sự kiện tương lai, không định đoạt thắng thua hay số phận cá nhân/quốc gia."
            ),
        },
    }


def tinh_thai_at_nien_gia(year_ce: int) -> dict[str, Any]:
    """Tính Thái Ất Niên Gia tất định cho 1 năm Công lịch (`year_ce`, chuẩn Thượng Nguyên Tích Niên)."""
    if not (-5000 <= int(year_ce) <= 5000):
        raise ValueError(f"year_ce ngoài phạm vi hợp lý: {year_ce}")
    y = int(year_ce)
    tich_nien = THAI_AT_EPOCH_OFFSET + y
    cuc_72 = ((tich_nien - 1) % 72) + 1
    ky_nguyen_360 = ((tich_nien - 1) % 360) + 1
    nguyen_idx = (ky_nguyen_360 - 1) // 72

    core = _compute_core_positions(cuc_72, don_mode="duong")

    # Can Chi năm theo quy ước chuẩn (year - 4)
    can_nam = STEMS[(y - 4) % 10]
    chi_nam = BRANCHES[(y - 4) % 12]

    res: dict[str, Any] = {
        "year_ce": y,
        "can_chi_nam": f"{can_nam} {chi_nam}",
        "tich_nien": tich_nien,
        "don_loai": "Dương Độn (Niên Gia dùng toàn 72 cục Dương Độn; Dương/Âm 2 nửa năm dành cho Nhật/Thời Gia)",
        "ky_nguyen_360_pos": ky_nguyen_360,
        "nguyen_5": NGUYEN_5_NAMES[nguyen_idx],
        "cuc_72": cuc_72,
        **core,
        "source": THAI_AT_SOURCE,
    }
    res["reading_3_layers"] = build_thai_at_3layer_reading(res)
    return res


def tinh_thai_at_thoi_gia_from_datetime(
    datetime_local: str,
    timezone: str = "Asia/Ho_Chi_Minh",
) -> dict[str, Any]:
    """Tính Thái Ất Thời Gia (khung 2 giờ) tất định qua `core.chronos` (tôn trọng ISO `Z` & ADR-0040).

    Ghi chú phương pháp: ánh xạ 72 cục theo `(day_cycle_60 * 12 + hour_branch_idx) % 72 + 1`
    đồng bộ tuyệt đối với 60 Hoa Giáp ngày × 12 canh giờ = 720 canh giờ = 10 vòng 72 cục,
    phân chia Dương Độn (Đông Chí 270° -> trước Hạ Chí 90°) và Âm Độn (Hạ Chí 90° -> trước Đông Chí 270°).
    """
    if not isinstance(datetime_local, str) or not datetime_local.strip():
        raise ValueError("datetime_local phải là chuỗi thời điểm ISO hợp lệ.")
    from core.chronos import calculate_chronos_state, gio_lap_la

    st = calculate_chronos_state(datetime_local, timezone)
    eff_dt = gio_lap_la(datetime_local, timezone)
    h_parts = st.ganzhi.hour.replace("-", " ").split()
    d_parts = st.ganzhi.day.replace("-", " ").split()
    hour_stem = next(t for t in h_parts if t in STEMS)
    hour_branch = next(t for t in h_parts if t in BRANCHES)
    day_stem = next(t for t in d_parts if t in STEMS)
    day_branch = next(t for t in d_parts if t in BRANCHES)

    day_cycle_60 = int(st.cycle_60_idx) % 60
    hour_branch_idx = BRANCHES.index(hour_branch)
    cuc_72 = ((day_cycle_60 * 12 + hour_branch_idx) % 72) + 1
    solar_lon = float(st.solar_term.solar_longitude)
    don_mode = "duong" if (solar_lon >= 270.0 or solar_lon < 90.0) else "am"
    don_loai = (
        "Dương Độn (Thời Gia: Đông Chí 270° tới trước Hạ Chí 90°, đi thuận 8 cung ngoại vi)"
        if don_mode == "duong"
        else "Âm Độn (Thời Gia: Hạ Chí 90° tới trước Đông Chí 270°, đi nghịch 8 cung ngoại vi)"
    )

    core = _compute_core_positions(cuc_72, don_mode=don_mode)
    res: dict[str, Any] = {
        "mode": "thoi_gia",
        "don_mode": don_mode,
        "don_loai": don_loai,
        "cuc_72": cuc_72,
        "inputs": {
            "datetime_local": datetime_local,
            "timezone": timezone,
            "effective_utc": st.timestamp_utc,
            "effective_date_vn": eff_dt.strftime("%d/%m/%Y"),
            "solar_term_vi": st.solar_term.name_vi,
            "solar_longitude_deg": round(solar_lon, 2),
            "day_ganzhi": f"{day_stem} {day_branch}",
            "hour_ganzhi": f"{hour_stem} {hour_branch}",
            "hour_branch": hour_branch,
            "hour_slot_label": _HOUR_SLOT_LABELS[hour_branch],
            "day_cycle_60": day_cycle_60,
        },
        **core,
        "source": THAI_AT_SOURCE,
    }
    res["reading_3_layers"] = build_thai_at_3layer_reading(res)
    return res


def audit_thai_at_360_cycle(start_year: int = 1864) -> dict[str, Any]:
    """Kiểm chứng đại số trọn 1 Kỷ Nguyên 360 năm (`5 × 72 = 360`, đồng bộ `6 × 60` Hoa Giáp).

    Lưu ý mốc khởi: năm `1864` (Giáp Tý) thuộc `cuc_72 = 37` (`Mậu Tý Nguyên`); mốc khởi
    `cuc_72 = 1` (`Giáp Tý Nguyên`) gần nhất là năm `2044` (Giáp Tý).
    """
    cucs = set()
    palaces: Counter[int] = Counter()
    nguyens: Counter[str] = Counter()
    hoa_giaps = set()
    chu_vals = []
    khach_vals = []
    period_72_ok = True
    period_24_ok = True
    period_360_ok = True

    for off in range(360):
        y = start_year + off
        r = tinh_thai_at_nien_gia(y)
        cucs.add(r["cuc_72"])
        palaces[r["thai_at"]["cung"]] += 1
        nguyens[r["nguyen_5"]] += 1
        hoa_giaps.add(r["can_chi_nam"])
        chu_vals.append(r["toan_so"]["chu_toan"])
        khach_vals.append(r["toan_so"]["khach_toan"])
        if off < 288 and tinh_thai_at_nien_gia(y + 72)["cuc_72"] != r["cuc_72"]:
            period_72_ok = False
        if off < 336 and tinh_thai_at_nien_gia(y + 24)["thai_at"]["cung"] != r["thai_at"]["cung"]:
            period_24_ok = False
        r_next = tinh_thai_at_nien_gia(y + 360)
        if r_next["cuc_72"] != r["cuc_72"] or r_next["can_chi_nam"] != r["can_chi_nam"]:
            period_360_ok = False

    return {
        "start_year": start_year,
        "end_year": start_year + 359,
        "total_years": 360,
        "distinct_cuc_72": len(cucs),
        "distinct_hoa_giap_60": len(hoa_giaps),
        "palace_counts_excluding_5": {str(p): palaces[p] for p in THAI_AT_PALACE_ORDER},
        "center_palace_5_never_visited": palaces[5] == 0,
        "balanced_45_years_per_palace": all(palaces[p] == 45 for p in THAI_AT_PALACE_ORDER),
        "nguyen_5_counts": dict(nguyens),
        "period_72_exact": period_72_ok,
        "period_24_exact": period_24_ok,
        "period_360_sync_with_60_hoa_giap": period_360_ok,
        "chu_toan_min_max": [min(chu_vals), max(chu_vals)],
        "khach_toan_min_max": [min(khach_vals), max(khach_vals)],
    }

"""Hình tượng Đời sống Hiện đại 2027 cho 10 Nhật Chủ × 12 Mùa (`decisions/0054`).

Đi cặp với hình tượng tự nhiên trong `seasonal_imagery.py` (`ADR-0053`), giúp người đọc
phổ thông cảm nhận nhanh cơ chế vận hành và nhịp bảo trì quen thuộc (vd: trạm thủy điện
cao áp, tàu phá băng, bộ lọc gió, xưởng rèn kim khí). Thuần tất định (0-LLM), không
đoán vận hay xếp hạng hơn–kém (`ADR-0037`).
"""
from __future__ import annotations

import unicodedata
from typing import Any

from .constants import HEAVENLY_STEMS, STEM_ELEMENT

_MONTH_ORDER = ("Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi", "Tý", "Sửu")

# Mỗi phần tử: (tuong_doi_song_hien_dai, co_che_can_bang_vi)
# Thứ tự tháng: Dần, Mão, Thìn, Tỵ, Ngọ, Mùi, Thân, Dậu, Tuất, Hợi, Tý, Sửu
_MODERN_MATRIX: dict[str, tuple[tuple[str, str], ...]] = {
    "Giáp": (
        ("Cẩu tháp khởi công sáng sương", "Kiểm tra trục nâng và làm ấm động cơ trước khi tăng tải."),
        ("Khung nhà gỗ cao giữa phố xanh", "Tỉa gọn hạng mục thừa để kết cấu chính luôn thoáng nhẹ."),
        ("Cột cầu vượt qua nền đất ẩm", "Chú trọng thoát nước chân trụ để giữ độ bền lâu dài."),
        ("Trụ điện cao thế giữa nắng trưa", "Bố trí tản nhiệt đều và khoảng nghỉ tránh quá tải dây."),
        ("Cần trục cảng biển giờ cao điểm", "Hạ nhịp định kỳ và tiếp mát để máy không nóng gắt."),
        ("Mái che bãi xe dưới trời oi", "Tạo khe thông gió tự nhiên giúp kết cấu dịu hơi hầm."),
        ("Xà thép chịu lực nhà máy thu", "Bọc lớp đệm mềm ở điểm nối để giảm rung chấn sắc."),
        ("Cột neo tuyến cáp gió lạnh", "Bồi dưỡng năng lượng nền giúp phần lõi không giòn mỏi."),
        ("Trụ bê tông đường cao tốc hanh", "Duy trì lịch bảo dưỡng ẩm bề mặt tránh nứt chân chim."),
        ("Trạm bơm gỗ ấm đầu mùa rét", "Khởi động chậm rãi, giữ ấm khoang máy trước khi chạy xa."),
        ("Khung kho giữ nhiệt đêm băng", "Gia cố cách nhiệt và nhịp nghỉ đều qua đợt cao lạnh."),
        ("Cột đèn đường đón rạng đông sương", "Chuẩn bị sẵn bản vẽ gọn để bật nhịp khi sang mùa."),
    ),
    "Ất": (
        ("Giàn treo thủy canh đón nắng sớm", "Cân lượng sáng nhẹ giúp mầm non đi đúng dây dẫn."),
        ("Mạng cáp mềm trong văn phòng mở", "Gắn nhãn luồng việc để tránh đan chéo mất tập trung."),
        ("Hệ rèm xanh lọc bụi trời nồm", "Tăng lưu thông gió giúp dây dẫn không bí hơi ẩm."),
        ("Dây leo che nắng mặt tiền kính", "Tưới sương định kỳ giữ độ bền khi nhiệt ngoài tăng."),
        ("Lưới tản sáng mái hiên mùa hạ", "Nghỉ giữa ca giúp bề mặt mỏng không mau bạc sức."),
        ("Băng chuyền linh kiện nhẹ ca chiều", "Giảm tốc một nhịp lúc hầm bí để lỗi nhỏ dễ nhận."),
        ("Cáp treo vượt đồi gió mát", "Chọn điểm bám vững vàng trước khi kéo đường dài."),
        ("Dây đai đàn hồi xưởng may lạnh", "Giữ độ mềm vừa phải, tránh căng cứng liên tục."),
        ("Hệ ống mềm vườn mái gió hanh", "Tiếp ẩm đều từng đoạn nhỏ thay vì dồn một lúc."),
        ("Cáp sưởi nhẹ ban công mưa lạnh", "Duy trì nhiệt ổn định để toàn nhánh không đứt quãng."),
        ("Mạng cảm biến nhà kính qua đêm", "Gọn nhẹ và bám sát tín hiệu thật thay vì chạy đua."),
        ("Giàn ươm treo chờ lịch gieo mới", "Chăm đều nền nhỏ hôm nay để mở mượt sang xuân."),
    ),
    "Bính": (
        ("Tấm pin năng lượng sáng đầu mùa", "Làm sạch mặt kính để đón đều bức xạ ấm dần."),
        ("Đèn pha sân khấu hội chợ xuân", "Điều chỉnh góc rọi vừa tầm để ánh sáng khỏi chói gắt."),
        ("Trạm phát sóng trên đồi sương ẩm", "Lọc nhiễu thường xuyên giúp tín hiệu rõ nét hơn."),
        ("Cánh đồng điện mặt trời trưa sớm", "Đấu nối bộ lưu trữ để giải tỏa công suất dâng nhanh."),
        ("Lò quang nhiệt chạy mức đỉnh", "Chủ động ngắt nghỉ đúng ngưỡng giúp thiết bị bền lâu."),
        ("Hệ chiếu sáng quảng trường chiều oi", "Hạ độ sáng lúc cao nhiệt để giữ sự dễ chịu chung."),
        ("Bóng đèn chiếu rọi phòng trưng bày", "Thu gọn mục tiêu đang mở để tập trung vào điểm đắt."),
        ("Đèn sưởi hành lang gió se", "Bổ sung nguồn cấp đều tay tránh chập chờn nhiệt."),
        ("Tín hiệu hải đăng chiều thu khô", "Bật theo nhịp ngắn chuẩn xác thay vì đốt suốt ca."),
        ("Trạm sạc dự phòng đêm mưa rét", "Tích trữ âm thầm và giữ vỏ kín gió trước khi xuất."),
        ("Đèn dẫn đường cao tốc giữa sương", "Giữ nguồn nhỏ đều đặn giúp tầm nhìn luôn an toàn."),
        ("Bộ thu nhiệt áp mái buổi sớm", "Khởi động thong thả đón cường độ sáng tăng từng ngày."),
    ),
    "Đinh": (
        ("Đèn bàn kiến trúc sư rạng sáng", "Giữ góc làm việc kín gió để ánh soi luôn yên."),
        ("Bếp từ điều nhiệt quán nhỏ", "Chọn đúng công suất vừa đủ thay vì bật tối đa."),
        ("Tia chiếu kiểm định bảng mạch ẩm", "Giữ môi trường khô sạch để mắt đo không sai lệch."),
        ("Đèn phẫu thuật phòng mổ chuẩn xác", "Duy trì hệ làm mát nền giúp đầu óc giữ độ tỉnh."),
        ("Lò nung gốm nhỏ canh giờ trưa", "Canh mốc hạ nhiệt rõ ràng để thành phẩm không nứt."),
        ("Đèn soi xưởng in chiều oi bức", "Lọc gọn việc vụn giúp giữ sự sắc sảo cốt lõi."),
        ("Bút hàn vi mạch bàn kỹ thuật", "Nhịp tay chậm và chắc sẽ phát huy rõ nhất lúc này."),
        ("Đèn đọc sách góc cửa gió se", "Thêm khoảng chia sẻ ấm áp giúp tránh cảm giác lẻ loi."),
        ("Tia laser đo đạc cuối vụ hanh", "Giữ nhiệt ổn định để phép đo không bị lệch khô."),
        ("Lò sưởi mini chắn mưa lạnh", "Bao bọc không gian nhỏ yên tĩnh để nuôi mạch tập trung."),
        ("Đèn pin cứu hộ giữa đêm đông", "Sạc đầy pin nền và phân phối sức bền từng chặng."),
        ("Bóng sấy hạt giống chờ mở vụ", "Giữ độ ấm đều tay trước khi vào nhịp mới."),
    ),
    "Mậu": (
        ("Đập chắn lũ trước tiết xuân ấm", "Mở rãnh xả nhỏ giúp nước lưu thông hết úng đọng."),
        ("Tường kè công viên rợp cây xanh", "Vạch rõ ranh trách nhiệm để tránh gánh chồng nhiều phía."),
        ("Nền móng bến cảng vùng phù sa", "Đảm bảo thoát ẩm sâu giúp trụ nền luôn chắc chắn."),
        ("Tuyến đê bê tông phơi nắng sớm", "Thêm hành lang cây bóng râm hạ nhiệt bề mặt nóng."),
        ("Trạm nền máy chủ tải nặng trưa", "Ưu tiên hệ làm mát liên tục thay vì ép hiệu năng."),
        ("Bãi chứa hàng hóa chiều oi ẩm", "Tạo lối thông thoáng tránh tích nhiệt sâu trong kho."),
        ("Mố cầu vững giữa gió heo may", "Rà soát khớp nối định kỳ để giữ nhịp bền lâu."),
        ("Khuôn đá lát quảng trường thu lạnh", "Chèn khe mềm để giãn nở tốt qua chênh nhiệt."),
        ("Bờ kè hồ dự trữ mùa hanh", "Tích nước vừa đủ giúp toàn tuyến không rơi vào khô."),
        ("Kho lạnh bê tông kín gió rét", "Gắn đèn sưởi báo hiệu để mở việc đúng nhịp."),
        ("Vách hầm trú gió đêm băng giá", "Duy trì lịch bảo trì nội bộ và kết nối đội ngũ."),
        ("Nền nhà xưởng đón tia nắng đầu", "Kiểm kê sẵn vật tư vững chờ lịch thi công mới."),
    ),
    "Kỷ": (
        ("Vườn ươm điều ẩm buổi tinh mơ", "Hong ấm nhẹ và chia luống rõ để mầm dễ bén."),
        ("Bếp trung tâm chuẩn bị thực đơn", "Cắt gọn đầu việc trùng lặp để ca làm luôn mượt."),
        ("Bồn lọc đất sinh học trời nồm", "Mở van thoát nước phụ tránh giữ quá nhiều tồn đọng."),
        ("Hệ nhà màng giữ ẩm sáng hè", "Phun sương đều nhịp giúp cây không héo đột ngột."),
        ("Nông trại đô thị dưới nắng đứng", "Tập trung chăm gốc bền hơn chạy theo sản lượng nóng."),
        ("Kho bảo quản rau củ chiều oi", "Giữ luồng khí mát nhẹ giúp chất lượng luôn đồng đều."),
        ("Sân phơi nông sản gió thu dịu", "Sắp gọn từng mẻ nhỏ để thu hoạch trọn thành quả."),
        ("Vườn kính giữ nhiệt tiết se lạnh", "Tạo không khí ấm áp qua những đầu việc vừa sức."),
        ("Luống đất nghỉ giữa mùa hanh khô", "Bồi dưỡng độ tơi nền thay vì khai thác gấp gáp."),
        ("Bếp cơm gia đình đêm mưa lạnh", "Duy trì thói quen sinh hoạt đều tạo cảm giác an tâm."),
        ("Phòng ủ men ấm giữa băng giá", "Kiên nhẫn giữ nhiệt chuẩn để chờ thành phẩm chín sâu."),
        ("Nhà kính chuẩn bị khay gieo mới", "Làm sạch bề mặt và bổ sung dưỡng chất cho kỳ tới."),
    ),
    "Canh": (
        ("Xưởng rèn kim khí sáng đầu năm", "Giữ khuôn rèn rõ và làm nguội đúng nhịp định hình."),
        ("Máy phay cơ khí rẽ thớ gỗ", "Tiết chế lực cắt để không làm sứt phần vật liệu mềm."),
        ("Cầu trục bãi thép trời ẩm nặng", "Tra dầu bảo dưỡng định kỳ chống bám gỉ thầm lặng."),
        ("Dây chuyền thép nguội mùa nóng", "Bố trí bể hạ nhiệt đều tránh cong vênh vì quá căng."),
        ("Lò luyện kim giờ cao tải trưa", "Ngắt nhịp chuẩn xác giúp phôi thép giữ được độ dẻo."),
        ("Trạm ép vỏ kim loại chiều oi", "Làm dịu phản ứng nhanh để tránh sai số dây chuyền."),
        ("Dàn robot cắt gọt chính xác", "Giữ tinh thần đồng đội ấm để hệ thống đỡ khô cứng."),
        ("Tàu kéo sắt thép qua gió sắc", "Tăng thêm tính linh hoạt ở khớp nối để đi bền xa."),
        ("Máy tiện CNC xưởng cơ khí khô", "Bôi trơn mát thường xuyên giảm ma sát tự khắt khe."),
        ("Tàu phá băng vượt luồng lạnh ẩm", "Chia chặng rõ và giữ buồng máy ấm để bền lực."),
        ("Đường ray thép phủ sương ban đêm", "Mở nhịp trao đổi ấm áp thay vì nén lực âm thầm."),
        ("Kho phôi cơ khí trước tiết xuân", "Sắp xếp danh mục gọn gàng sẵn sàng vào ca mới."),
    ),
    "Tân": (
        ("Xưởng chế tác đồng hồ rạng sáng", "Rửa sạch bụi mịn để bánh răng ăn khớp thật êm."),
        ("Cảm biến quang học bàn thiết kế", "Giữ chuẩn tinh gọn nhưng đừng quá cứng với bản nháp."),
        ("Bộ lọc nước sạch mùa ẩm đục", "Thay lõi định kỳ giúp đầu ra luôn trong và nhẹ."),
        ("Kính hiển vi phòng mát buổi trưa", "Hạ nhiệt môi trường giúp thao tác tinh luôn chính xác."),
        ("Phòng sạch vi mạch tránh quá nóng", "Ưu tiên không gian yên tĩnh để giữ chất lượng cao."),
        ("Bộ lọc gió trung tâm chiều hầm", "Chắt lọc việc cốt lõi giúp đầu óc nhẹ gánh hẳn."),
        ("Máy đo laser mặt phẳng thu trong", "Duy trì lịch hiệu chuẩn dịu nhẹ tránh căng thẳng thừa."),
        ("Dao khắc tinh xảo xưởng mỹ nghệ", "Giữ tay mềm vừa lực để chi tiết sắc mà không gãy."),
        ("Thiết bị dò mẫu đá khô hanh", "Thêm khoảng nghỉ nhỏ giúp bớt tự phê bình quá gắt."),
        ("Bộ sấy tinh thể trời lạnh ẩm", "Không khí trò chuyện ấm áp giúp bật nhiều ý tưởng hay."),
        ("Cảm biến nhiệt kính giữa trời băng", "Mở cửa giao tiếp nhẹ nhàng thay vì tự khóa kín."),
        ("Kệ dụng cụ chuẩn bị mở ca xuân", "Lau sạch và kiểm định nhẹ từng chi tiết cần dùng."),
    ),
    "Nhâm": (
        ("Trạm thủy điện mở van đầu mùa", "Định hướng dòng chảy rõ qua kênh để khỏi tràn bờ."),
        ("Tuyến phà sông rộng tiết xuân êm", "Chọn tuyến chính trước khi mở thêm nhánh phụ mới."),
        ("Cảng sông điều tiết qua mùa nồm", "Lọc bớt tàu phụ giúp luồng chính thông suốt nhanh."),
        ("Đường ống dẫn nước chính trưa hè", "Theo dõi áp suất ngầm để chống thất thoát âm thầm."),
        ("Trạm thủy điện cao áp nắng đứng", "Bơm hồi lưu nghỉ sâu giúp hồ chứa không tụt mực."),
        ("Hồ điều hòa đón mưa đầu nguồn", "Giảm cam kết dàn trải để giữ độ sâu nguồn lực."),
        ("Tuyến vận tải biển đầu gió mát", "Tận dụng nhịp thuận để kết nối các điểm chiến lược."),
        ("Cống xả thông minh giữa trời se", "Giữ biên độ rõ ràng giúp lưu lượng ổn định lâu."),
        ("Bến trung chuyển chiều thu ráo", "Bố trí điểm dừng hợp lý giữ sức cho chặng kế tiếp."),
        ("Tuyến tàu hàng xuyên mưa lạnh", "Duy trì cabin ấm áp giúp đội vận hành vững tinh thần."),
        ("Đê chắn sóng cảng lớn đêm rét", "Đồng hành cùng người tin cậy qua nhịp lạnh kéo dài."),
        ("Cửa sông phá váng đón dòng mới", "Tích lũy đủ nội lực sẵn sàng mở lối chặng tiếp."),
    ),
    "Quý": (
        ("Hệ tưới phun sương sáng dịu", "Bổ sung ánh nắng nhẹ để giọt ẩm thấm đúng gốc."),
        ("Mạch lọc nước suối giữa rừng mưa", "Sắp xếp đường ống gọn để dòng chảy luôn trong trẻo."),
        ("Trạm khí tượng đọc sương cuối xuân", "Tách bạch dữ liệu chính tránh giữ nhiều lo nghĩ thừa."),
        ("Hệ tưới nhỏ giọt dưới nắng sớm", "Bổ sung bồn dự trữ mát để giữ nhịp ẩm đều."),
        ("Máy làm mát hơi nước trưa đứng", "Ngắt nghỉ ngắn theo chu kỳ giúp hệ bơm không cạn."),
        ("Bộ phun ẩm vườn mái chiều oi", "Giảm tải cuộc gọi gấp để chất lượng lắng nghe sâu."),
        ("Trạm lọc nước tinh khiết gió thu", "Phát huy khả năng quan sát mịn trong môi trường thoáng."),
        ("Vòi tưới tự động góc sân lạnh", "Giữ nhiệt phòng vừa đủ để tránh cảm giác khép kín."),
        ("Bình điều ẩm phòng đọc cuối thu", "Duy trì uống nước đều và ngủ đúng giờ cơ bản."),
        ("Đường ống dẫn ấm đầu mùa rét", "Chia sẻ sớm điều vướng giúp áp lực tan nhẹ nhanh."),
        ("Bộ sưởi hơi dịu giữa đêm băng", "Ưu tiên sự hiện diện ấm áp hơn tranh luận lý lẽ."),
        ("Bồn tích nước sạch chờ rạng xuân", "Từng giọt đều đặn gom thành dòng nguồn bền cho năm mới."),
    ),
}


def _clean_choice(value: str, valid: tuple[str, ...], field: str) -> str:
    txt = unicodedata.normalize("NFC", str(value or "")).strip()
    if txt not in valid:
        raise ValueError(f"{field} không hợp lệ: {value!r}")
    return txt


def get_modern_metaphor(day_stem: str, month_branch: str) -> dict[str, Any]:
    """Trả về hình tượng đời sống hiện đại 2027 cho cặp `(day_stem, month_branch)`."""
    stem = _clean_choice(day_stem, HEAVENLY_STEMS, "day_stem")
    branch = _clean_choice(month_branch, _MONTH_ORDER, "month_branch")
    idx = _MONTH_ORDER.index(branch)
    metaphor_vi, cue_vi = _MODERN_MATRIX[stem][idx]

    return {
        "day_stem": stem,
        "month_branch": branch,
        "day_element": STEM_ELEMENT[stem],
        "tuong_doi_song_hien_dai": metaphor_vi,
        "co_che_can_bang_vi": cue_vi,
        "framing_note_vi": (
            "Ẩn dụ cơ khí – đời sống giúp hình dung nhịp vận hành dễ gần — "
            "không xếp hạng tốt–xấu hay đoán trước số phận."
        ),
        "epistemic_tier": "TIER_C_HERITAGE_CONSENSUS",
    }


def attach_modern_metaphor(seasonal_item: dict[str, Any]) -> dict[str, Any]:
    """Ghép thêm `tuong_doi_song_hien_dai` vào một mục của `seasonal_imagery.py`."""
    if not isinstance(seasonal_item, dict):
        raise ValueError("seasonal_item phải là dict.")
    meta = get_modern_metaphor(
        seasonal_item.get("day_stem", ""),
        seasonal_item.get("month_branch", ""),
    )
    out = dict(seasonal_item)
    out["tuong_doi_song_hien_dai"] = meta["tuong_doi_song_hien_dai"]
    out["co_che_can_bang_vi"] = meta["co_che_can_bang_vi"]
    return out


def list_all_modern_metaphors() -> list[dict[str, Any]]:
    """Xuất trọn bộ 120 hình tượng đời sống hiện đại 2027."""
    return [
        get_modern_metaphor(stem, branch)
        for stem in HEAVENLY_STEMS
        for branch in _MONTH_ORDER
    ]


__all__ = [
    "attach_modern_metaphor",
    "get_modern_metaphor",
    "list_all_modern_metaphors",
]

"""Giải nghĩa đời thường & Cặp Hình Tượng Kép (Thiên nhiên + Đời sống 2027) cho 30/30 Nạp Âm.

Tuân thủ ADR-0052 & ADR-0054:
- Bao phủ chính xác 30/30 tên Nạp Âm trong ``engine.bat_tu.compatibility.NAP_AM_NAMES``.
- Giữ rõ tính phản biện học thuật: hệ ``Trích Thiên Tủy`` bác bỏ dùng nạp âm để đoán vận, nên mô-đun
  này chỉ cung cấp hình tượng gợi mở đời thường, không xếp hạng hơn–kém giữa các năm sinh.
- Bất biến bằng ``MappingProxyType``, 0 ẩn dụ phong kiến, 0 đoán vận, 0 LLM, không nhập vòng ``compatibility.py``.
"""

from __future__ import annotations

import unicodedata
from dataclasses import asdict, dataclass
from types import MappingProxyType
from typing import Any

NAP_AM_EPISTEMIC_NOTE = (
    "Hình tượng Nạp Âm chỉ để gợi mở nét khí chất tham khảo (hệ Trích Thiên Tủy không dùng nạp âm để đoán vận); "
    "đọc tổng thể vẫn ưu tiên mùa sinh và cán cân ngũ hành của cả bốn trụ."
)

_TONE_NORMALIZE_MAP: tuple[tuple[str, str], ...] = (
    ("hoá", "hóa"),
    ("hoà", "hòa"),
    ("hoả", "hỏa"),
    ("hoã", "hõa"),
    ("hoạ", "họa"),
    ("thuỷ", "thủy"),
    ("thuỳ", "thùy"),
    ("thuý", "thúy"),
    ("thuỹ", "thũy"),
    ("thuỵ", "thụy"),
)


@dataclass(frozen=True)
class NapAmPlainEntry:
    """Một trong 30 nhãn Nạp Âm diễn giải theo ngôn ngữ đời thường (Tầng 1)."""

    canonical_name: str
    element: str
    plain_label: str
    tuong_thien_nhien: str
    tuong_doi_song_hien_dai: str
    dieu_tiet: str


def _normalize_key(raw: str) -> str:
    s = unicodedata.normalize("NFC", raw).strip().casefold()
    for old, new in _TONE_NORMALIZE_MAP:
        s = s.replace(old, new)
    return " ".join(s.split())


_ENTRIES: tuple[NapAmPlainEntry, ...] = (
    NapAmPlainEntry("Hải Trung Kim", "kim", "Nội lực ẩn sâu chờ mở", "Khoáng kim nằm yên dưới tầng nước biển sâu", "Quỹ dự phòng kỹ thuật giữ kín trong kho nội bộ", "Chia sẻ dần năng lực ra ngoài thay vì giữ chặt một mình."),
    NapAmPlainEntry("Lư Trung Hỏa", "hỏa", "Nhiệt bền có khuôn giữ", "Lửa đỏ âm ỉ bên trong lò gốm nung đều", "Dự án tâm huyết chạy đều trong môi trường kiểm soát", "Giữ cửa thông gió ý tưởng để nhiệt không nén quá mức."),
    NapAmPlainEntry("Đại Lâm Mộc", "mộc", "Sức nâng đỡ cộng đồng", "Tán rừng già che mát cả khoảng đất rộng", "Nền tảng học tập mở nuôi dưỡng nhiều nhóm nhỏ", "Tạo khoảng trống cho thế hệ mới tự vươn nhánh riêng."),
    NapAmPlainEntry("Lộ Bàng Thổ", "thổ", "Nền dẫn kết nối đời thường", "Dải đất phẳng men theo con đường liên thôn", "Hạ tầng dịch vụ thiết yếu phục vụ đi lại hằng ngày", "Chăm bảo trì định kỳ để bề mặt không chai cứng."),
    NapAmPlainEntry("Kiếm Phong Kim", "kim", "Độ sắc chuẩn xác cao", "Mũi kim loại tôi cứng gọn gàng sau lửa rèn", "Công cụ kiểm định chi tiết đòi hỏi sai số rất thấp", "Gài nhịp nghỉ và mềm lời khi góp ý trực tiếp."),
    NapAmPlainEntry("Sơn Đầu Hỏa", "hỏa", "Sáng nhanh trên tầm cao", "Ánh lửa ráng chiều rực trên đỉnh núi thoáng", "Tín hiệu truyền thông dễ thấy từ xa ngay lúc mở màn", "Chuẩn bị phần hậu cần bên dưới để ánh sáng giữ lâu."),
    NapAmPlainEntry("Giản Hạ Thủy", "thủy", "Mạch dịu chảy qua khe sâu", "Dòng suối nhỏ len lỏi dưới tán đá mát rượi", "Nhóm làm việc gọn nhẹ giải quyết từng ca tỉ mỉ", "Khai thông đầu ra để không dồn ứ việc lặt vặt."),
    NapAmPlainEntry("Thành Đầu Thổ", "thổ", "Hàng rào giữ chuẩn an toàn", "Bờ đắp kiên cố ngăn sóng gió ngoài bìa đất", "Cơ chế phân quyền rõ ràng bảo vệ dữ liệu cốt lõi", "Định kỳ mở cổng đón phản hồi thật từ bên ngoài."),
    NapAmPlainEntry("Bạch Lạp Kim", "kim", "Chất liệu mới đang thành hình", "Dòng kim nóng chảy sáng trong chờ đúc khuôn", "Bản mẫu thử vừa rời phòng lab chuẩn bị tạo dáng", "Chọn chuẩn đo rõ trước khi chốt phiên bản chính thức."),
    NapAmPlainEntry("Dương Liễu Mộc", "mộc", "Mềm dẻo theo chiều gió", "Cành liễu mảnh nghiêng nhẹ bên mặt hồ phẳng", "Cách giao tiếp linh hoạt dễ thích nghi nhiều nhóm người", "Giữ trục giá trị cốt lõi để mềm nhưng không trôi nhịp."),
    NapAmPlainEntry("Tuyền Trung Thủy", "thủy", "Nguồn trong vắt nuôi bền", "Mạch nước ngầm mát lành phun lên giữa giếng đá", "Kho tri thức gốc sạch sẽ cấp tư liệu cho nhiều việc", "Bảo vệ đầu nguồn khỏi nhiễu thông tin và việc vội."),
    NapAmPlainEntry("Ốc Thượng Thổ", "thổ", "Lớp che chắn thiết thực", "Mái đất nung che nắng mưa cho gian nhà nhỏ", "Tầng quy trình dự phòng giúp đội ngũ yên tâm vận hành", "Rà nhẹ trọng lượng quy định để tránh đè nặng thao tác."),
    NapAmPlainEntry("Tích Lịch Hỏa", "hỏa", "Bùng nổ nhanh tạo điểm nhấn", "Tia sáng sắc lóe ngang nền trời trước cơn dông", "Quyết định đột phá mở ra bước chuyển rõ rệt", "Kèm bước kiểm chứng ngay sau pha tăng tốc đột ngột."),
    NapAmPlainEntry("Tùng Bách Mộc", "mộc", "Sức chịu lạnh bền bỉ", "Cây tùng xanh đều qua những tháng gió rét dài", "Kỹ năng chuyên môn càng qua thử thách càng chắc tay", "Cho phép đổi mới nhỏ để bền bỉ không thành bảo thủ."),
    NapAmPlainEntry("Trường Lưu Thủy", "thủy", "Dòng chảy dài không đứt", "Con sông lớn nối liền nhiều vùng đồng bằng rộng", "Chuỗi vận hành liên tục cần phối hợp nhiều chặng", "Chốt trạm kiểm tra từng đoạn để giữ đều tốc độ."),
    NapAmPlainEntry("Sa Trung Kim", "kim", "Giá trị cần đãi lọc kỹ", "Hạt kim lẫn mịn giữa lớp cát bồi ven sông", "Tài năng hoặc dữ liệu quý ẩn trong kho hồ sơ dày", "Đầu tư bộ lọc sạch và kiên nhẫn tách lớp tạp."),
    NapAmPlainEntry("Sơn Hạ Hỏa", "hỏa", "Hơi ấm gọn dưới chân đồi", "Ngọn lửa nhỏ sưởi ấm khoảng sân dưới sườn núi", "Đội nhóm gắn kết bền bỉ qua các buổi làm việc gần gũi", "Mở rộng góc nhìn dần khi nền niềm tin đã chắc."),
    NapAmPlainEntry("Bình Địa Mộc", "mộc", "Phát triển đều trên nền phẳng", "Thảm cây xanh trải đều khắp cánh đồng bằng", "Doanh nghiệp nhỏ tăng trưởng ổn định từng quý rõ ràng", "Tạo một vài điểm nhấn riêng để dễ được nhận diện."),
    NapAmPlainEntry("Bích Thượng Thổ", "thổ", "Điểm tựa đỡ cấu trúc dọc", "Lớp vữa phẳng phủ chắc mặt tường gạch mộc", "Tài liệu hướng dẫn giữ cho bộ máy mới khỏi chệch ray", "Kiểm độ ẩm thực tế định kỳ tránh bong tróc hiểu lầm."),
    NapAmPlainEntry("Kim Bạc Kim", "kim", "Sáng rõ nhờ tinh luyện sạch", "Lá kim dát mỏng mịn đều trên bề mặt gỗ mộc", "Sản phẩm hoàn thiện chỉn chu từ hình thức đến chuẩn kỹ thuật", "Chú ý độ bền thực dụng bên cạnh vẻ ngoài gọn đẹp."),
    NapAmPlainEntry("Phúc Đăng Hỏa", "hỏa", "Ngọn sáng soi đường gần", "Ánh đèn ấm đặt gọn giữa bàn đọc lúc đêm khuya", "Hướng dẫn ngắn gọn giúp người mới làm được ngay", "Bổ sung nguồn năng lượng định kỳ thay vì thức khuya dài."),
    NapAmPlainEntry("Thiên Hà Thủy", "thủy", "Nguồn cấp rộng từ trên cao", "Cơn mưa lớn phủ đều xuống cánh đồng khô nắng", "Nền tảng phân phối mở đưa kiến thức đến số đông", "Chừa hệ thống hứng giữ để nguồn tốt không trôi uổng."),
    NapAmPlainEntry("Đại Dịch Thổ", "thổ", "Bao dung và sức chứa lớn", "Vùng đồng bãi ngập nước nuôi đa dạng sinh thái", "Không gian cộng tác mở đón nhiều phong cách khác nhau", "Đặt mốc thời gian rõ để sự rộng rãi không chậm tiến độ."),
    NapAmPlainEntry("Thoa Xuyến Kim", "kim", "Tinh xảo qua bàn tay chăm chút", "Chiếc vòng kim loại nhỏ đánh bóng sắc nét từng viền", "Chi tiết thiết kế nhỏ làm tăng trải nghiệm người dùng", "Cân đối giữa độ trau chuốt và tốc độ bàn giao thật."),
    NapAmPlainEntry("Tang Đố Mộc", "mộc", "Tài nguyên hữu ích qua rèn giũa", "Cây dâu xanh ven bãi cung cấp lá nuôi tằm quanh vụ", "Tay nghề thực tiễn tạo giá trị đều qua từng công đoạn", "Đổi mới công cụ phụ để giảm công lặp lại thủ công."),
    NapAmPlainEntry("Đại Khê Thủy", "thủy", "Đà mạnh khi vượt khe sâu", "Dòng suối lớn cuộn qua vách đá dựng đứng", "Nhịp tăng tốc rõ rệt khi đội ngũ dồn vào một mục tiêu", "Dựng đập điều tiết nhẹ trước khúc cua gấp phía trước."),
    NapAmPlainEntry("Sa Trung Thổ", "thổ", "Đan xen linh hoạt giữa cứng mềm", "Lớp cát mịn pha đất thịt thoát nước nhanh sau mưa", "Mô hình làm việc kết hợp giữa kỷ luật và thử nghiệm", "Chốt ranh trách nhiệm rõ để không rơi vào vùng mờ."),
    NapAmPlainEntry("Thiên Thượng Hỏa", "hỏa", "Nguồn sáng chung không thiên vị", "Mặt trời trưa rọi đều khắp đồi núi lẫn biển rộng", "Nguyên tắc minh bạch giúp cả tập thể dễ đồng thuận", "Chừa bóng râm nghỉ ngơi cho nhịp làm việc dài hơi."),
    NapAmPlainEntry("Thạch Lựu Mộc", "mộc", "Bền gan nơi đất sỏi khô", "Cây lựu rễ chắc nở hoa đỏ bên vách đất nhiều đá", "Khả năng bám trụ giải quyết bài toán khó ít người chọn", "Tưới đều nguồn động viên nhỏ để giữ lửa đường dài."),
    NapAmPlainEntry("Đại Hải Thủy", "thủy", "Tầm nhìn rộng và dung nạp sâu", "Mặt đại dương trải dài ôm trọn nhiều dòng sông lớn", "Chiến lược dài hạn cần khả năng đọc biến động vĩ mô", "Giữ la bàn ưu tiên gọn để không lạc giữa quá nhiều luồng."),
)

NAP_AM_PLAIN_BY_NAME: MappingProxyType[str, NapAmPlainEntry] = MappingProxyType(
    {e.canonical_name: e for e in _ENTRIES}
)

_NORM_INDEX: dict[str, NapAmPlainEntry] = {
    _normalize_key(e.canonical_name): e for e in _ENTRIES
}
_VARIANT_ALIASES: dict[str, str] = {
    "Tùng Bá Mộc": "Tùng Bách Mộc",
    "Kim Bạch Kim": "Kim Bạc Kim",
    "Phú Đăng Hỏa": "Phúc Đăng Hỏa",
    "Đại Trạch Thổ": "Đại Dịch Thổ",
}
for _alias, _canonical in _VARIANT_ALIASES.items():
    _NORM_INDEX[_normalize_key(_alias)] = NAP_AM_PLAIN_BY_NAME[_canonical]


def nap_am_plain_pair(name: str | None) -> dict[str, str] | None:
    """Tra cứu giải nghĩa đời thường và cặp hình tượng kép cho một trong 30 Nạp Âm."""
    if not isinstance(name, str):
        return None
    key = _normalize_key(name)
    if not key:
        return None
    entry = _NORM_INDEX.get(key)
    if entry is None:
        return None
    out = asdict(entry)
    out["epistemic_note"] = NAP_AM_EPISTEMIC_NOTE
    return out


def attach_nap_am_plain(nap_am: dict[str, Any] | None) -> dict[str, Any] | None:
    """Gắn ``plain_vi`` vào bản sao dict Nạp Âm mà không làm biến đổi đầu vào."""
    if not isinstance(nap_am, dict):
        return None
    out = dict(nap_am)
    plain = nap_am_plain_pair(nap_am.get("name"))
    if plain is not None:
        out["plain_vi"] = plain
    return out

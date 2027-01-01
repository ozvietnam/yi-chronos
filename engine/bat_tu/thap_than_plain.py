"""Cặp Hình Tượng Kép (Thiên nhiên + Đời sống 2027) cho 10 Thập Thần & 10 Thiên Can Bát Tự.

Tuân thủ ADR-0052 & ADR-0054:
- Cung cấp nguồn dữ liệu đơn nhất phía Python (song hành với mặt tiền Vue) cho backend, PDF và liên môn.
- Bao phủ đủ 10 Thập Thần chuẩn (kèm 3 tên gọi dị bản ``Tỉ Kiên``, ``Thiên Quan``, ``Kiêu Thần``) và
  đủ 10 Thiên Can (``Giáp..Quý``) khớp ``HEAVENLY_STEMS``.
- Bất biến bằng ``MappingProxyType``, 0 ẩn dụ phong kiến, 0 đoán vận, 0 LLM.
"""

from __future__ import annotations

import unicodedata
from dataclasses import asdict, dataclass
from types import MappingProxyType


@dataclass(frozen=True)
class PlainDualEntry:
    """Một nhãn Bát Tự cốt lõi (Thập Thần hoặc Thiên Can) diễn giải đời thường."""

    canonical_name: str
    plain_label: str
    tuong_thien_nhien: str
    tuong_doi_song_hien_dai: str
    dieu_tiet: str


_THAP_THAN_ENTRIES: tuple[PlainDualEntry, ...] = (
    PlainDualEntry("Tỷ Kiên", "Tự chủ ngang hàng", "Hai thân cây cùng đứng trên một sườn đồi thoáng", "Đồng nghiệp cộng tác bình đẳng theo năng lực", "Giữ tinh thần chia sẻ để tự chủ không hóa thành cô lập."),
    PlainDualEntry("Kiếp Tài", "Đua nhịp và sẻ chia", "Hai nhánh suối cùng chia lưu lượng qua ghềnh đá", "Nhóm cạnh tranh lành mạnh thúc nhau tăng tốc", "Chốt rõ ranh giới đóng góp và ngân sách trước khi hợp tác."),
    PlainDualEntry("Thực Thần", "Đầu ra đều và bền", "Mạch nước hiền nuôi thửa ruộng xanh quanh mùa", "Xưởng sản xuất nhỏ giữ chất lượng ổn định lâu dài", "Ưu tiên nhịp tay bền vững hơn là bứt nóng rồi kiệt sức."),
    PlainDualEntry("Thương Quan", "Sáng tạo phá lối cũ", "Dòng thác rẽ lối mới qua khe đá hẹp", "Phòng thiết kế thử nghiệm mẫu ý tưởng táo bạo", "Gắn ý tưởng mới với tiêu chí kiểm chứng để dễ ứng dụng."),
    PlainDualEntry("Chính Tài", "Tích lũy chắc từng bước", "Kho thóc gọn gàng sau vụ mùa bội thu đều", "Bảng quản trị ngân sách minh bạch theo từng kỳ", "Duy trì rà soát chi tiêu và tránh cứng nhắc trước đổi mới."),
    PlainDualEntry("Thiên Tài", "Nhạy với cơ hội mở", "Làn gió rộng đẩy cánh buồm sang vùng vịnh mới", "Mạng lưới kết nối dự án linh hoạt nhiều hướng", "Chọn trọng tâm rõ để tránh dàn trải nguồn lực."),
    PlainDualEntry("Chính Quan", "Giữ chuẩn và cam kết", "Kênh dẫn nước thẳng hàng tưới đều cánh đồng", "Hệ thống điều phối quy trình rõ người rõ việc", "Chừa khoảng linh hoạt khi bối cảnh thực tế thay đổi."),
    PlainDualEntry("Thất Sát", "Bản lĩnh dưới áp lực", "Con sóng lớn dồn lực vượt mũi đá dốc", "Đội phản ứng nhanh xử lý sự cố khẩn cấp", "Cần quy trình rõ và khoảng nghỉ đều sau mỗi ca căng."),
    PlainDualEntry("Chính Ấn", "Nạp nền kiến thức sâu", "Rừng đầu nguồn giữ ẩm nuôi mạch nước bền", "Thư viện chuẩn và trạm sạc năng lượng định kỳ", "Chuyển hóa điều học được thành sản phẩm thực hành nhỏ."),
    PlainDualEntry("Thiên Ấn", "Nghiên cứu lối riêng", "Mạch nước ngầm chảy kín dưới lớp đá mát", "Nhóm nghiên cứu độc lập đào sâu một chuyên đề", "Chia sẻ sớm bản nháp để nhận góp ý thực tế."),
)

_THIEN_CAN_ENTRIES: tuple[PlainDualEntry, ...] = (
    PlainDualEntry("Giáp", "Đà vươn thẳng tiên phong", "Thân gỗ cao thẳng đón tia nắng đầu tiên", "Người mở đường đặt bộ khung chuẩn cho dự án mới", "Linh hoạt lắng nghe khi cần uốn nhẹ qua khúc cua."),
    PlainDualEntry("Ất", "Mềm dẻo lan tỏa bền", "Dây leo xanh bén rễ nhanh phủ kín bờ đá", "Cách làm uyển chuyển tìm đường vòng qua rào cản", "Giữ trục ưu tiên rõ để mềm nhưng không tán loạn."),
    PlainDualEntry("Bính", "Rạng rỡ sưởi ấm chung", "Mặt trời ban trưa rọi sáng đều cả thung lũng", "Ngọn lửa truyền cảm hứng kéo tinh thần cả nhóm", "Gài nhịp hạ nhiệt để không đốt cạn sức mình."),
    PlainDualEntry("Đinh", "Tập trung tinh tế ấm áp", "Ngọn đèn nhỏ soi rõ trang sổ giữa đêm yên", "Chuyên viên chăm kỹ từng chi tiết cuối sản phẩm", "Mở rộng góc nhìn định kỳ và giữ giấc ngủ đều."),
    PlainDualEntry("Mậu", "Vững vàng làm điểm tựa", "Dải đồi đất dày chắn gió lớn ven thung lũng", "Hạ tầng cốt lõi giữ nhịp vận hành ổn định", "Cho phép cập nhật nhỏ để nền chắc không chậm nhịp."),
    PlainDualEntry("Kỷ", "Chăm bồi và nuôi dưỡng", "Mảnh đất vườn tơi xốp ươm đều từng luống hạt", "Điều phối viên chăm sóc chi tiết hậu cần hằng ngày", "Đặt ranh giới rõ để không ôm thay phần việc người khác."),
    PlainDualEntry("Canh", "Rèn sắc và dứt khoát", "Khối khoáng kim cứng gọn sau lửa nung mạnh", "Bộ phận kiểm định chất lượng thẳng thắn, rõ chuẩn", "Giữ giọng trao đổi ôn hòa để góp ý dễ tiếp thu."),
    PlainDualEntry("Tân", "Tinh xảo và chọn lọc", "Viên đá sáng mài phẳng từng góc cạnh nhỏ", "Người biên tập tinh gọn câu chữ và thẩm mỹ", "Chấp nhận bản đạt chuẩn thực dụng thay vì cầu toàn mãi."),
    PlainDualEntry("Nhâm", "Rộng mở và lưu thông", "Dòng sông lớn cuộn chảy xuyên qua nhiều miền", "Hệ thống kết nối thông tin và phối hợp đa nhóm", "Đặt bờ kè mục tiêu để dòng chảy không tản mạn."),
    PlainDualEntry("Quý", "Thấm sâu và tinh nhạy", "Làn mưa bụi êm dịu ngấm đều xuống đất khô", "Cảm nhận tinh tế phát hiện tín hiệu nhỏ rất sớm", "Diễn đạt nhu cầu rõ ràng bằng dữ kiện cụ thể."),
)

THAP_THAN_PLAIN: MappingProxyType[str, PlainDualEntry] = MappingProxyType(
    {e.canonical_name: e for e in _THAP_THAN_ENTRIES}
)
THIEN_CAN_PLAIN: MappingProxyType[str, PlainDualEntry] = MappingProxyType(
    {e.canonical_name: e for e in _THIEN_CAN_ENTRIES}
)

_TT_INDEX: dict[str, PlainDualEntry] = {
    unicodedata.normalize("NFC", e.canonical_name).strip().casefold(): e
    for e in _THAP_THAN_ENTRIES
}
for _alias, _canon in (
    ("Tỉ Kiên", "Tỷ Kiên"),
    ("Thiên Quan", "Thất Sát"),
    ("Kiêu Thần", "Thiên Ấn"),
):
    _TT_INDEX[unicodedata.normalize("NFC", _alias).strip().casefold()] = THAP_THAN_PLAIN[_canon]

_CAN_INDEX: dict[str, PlainDualEntry] = {
    unicodedata.normalize("NFC", e.canonical_name).strip().casefold(): e
    for e in _THIEN_CAN_ENTRIES
}


def thap_than_plain_pair(name: str | None) -> dict[str, str] | None:
    """Tra cứu cặp hình tượng kép cho một Thập Thần (hỗ trợ ``Tỉ Kiên``, ``Thiên Quan``, ``Kiêu Thần``)."""
    if not isinstance(name, str):
        return None
    norm = unicodedata.normalize("NFC", name).strip().casefold()
    if not norm:
        return None
    entry = _TT_INDEX.get(norm)
    return asdict(entry) if entry is not None else None


def thien_can_plain_pair(stem: str | None) -> dict[str, str] | None:
    """Tra cứu cặp hình tượng kép cho một Thiên Can (``Giáp..Quý``)."""
    if not isinstance(stem, str):
        return None
    norm = unicodedata.normalize("NFC", stem).strip().casefold()
    if not norm:
        return None
    entry = _CAN_INDEX.get(norm)
    return asdict(entry) if entry is not None else None

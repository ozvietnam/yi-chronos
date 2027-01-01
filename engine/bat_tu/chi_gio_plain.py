"""Cặp Hình Tượng Kép & nhịp đồng hồ sinh học 24h cho 12/12 Địa Chi giờ sinh (ADR-0052, ADR-0054 & ADR-0055).

- Đồng bộ chính xác thứ tự 12 Địa Chi ``Tý..Hợi`` của ``engine.bat_tu.constants.EARTHLY_BRANCHES``.
- Lưu ý rõ ``Tý`` vắt qua nửa đêm (23:00–00:59) và nhịp giờ chỉ là tham khảo sinh hoạt thường ngày,
  không thay thế chẩn đoán hay điều trị y khoa.
- Bất biến bằng ``MappingProxyType``, 0 ẩn dụ phong kiến, 0 đoán vận, 0 LLM, không nhập vòng ``constants.py``.
"""

from __future__ import annotations

import unicodedata
from dataclasses import asdict, dataclass
from types import MappingProxyType

MEDICAL_DISCLAIMER_VI = (
    "Gợi ý nhịp đồng hồ 24h chỉ mang tính tham khảo sinh hoạt thường ngày, "
    "không thay thế chẩn đoán hay điều trị y khoa."
)


@dataclass(frozen=True)
class ChiGioPlainEntry:
    """Một trong 12 khung giờ Địa Chi (mỗi khung 2 giờ) theo ngôn ngữ đời thường."""

    branch: str
    clock_range: str
    tuong_thien_nhien: str
    tuong_doi_song_hien_dai: str
    nhip_dieu_tiet: str


_ENTRIES: tuple[ChiGioPlainEntry, ...] = (
    ChiGioPlainEntry("Tý", "23:00–00:59", "Mặt hồ đêm sâu lặng gió chờ chuyển ngày mới", "Chế độ ngủ sâu giúp bộ nhớ tự sắp xếp dữ liệu", "Hạn chế màn hình sáng sát nửa đêm để bảo toàn nhịp phục hồi sâu."),
    ChiGioPlainEntry("Sửu", "01:00–02:59", "Đất lạnh tĩnh lặng giữ ẩm âm thầm dưới trời khuya", "Ca bảo trì nền chạy êm khi toàn hệ thống nghỉ tải", "Giữ phòng ngủ yên tĩnh và tránh ăn đêm nặng để cơ thể nghỉ trọn."),
    ChiGioPlainEntry("Dần", "03:00–04:59", "Hơi sương đổi chiều nhẹ trước lúc trời rạng sáng", "Tín hiệu chuẩn bị khởi động nhẹ trước giờ làm đầu tiên", "Giữ ấm ngực cổ khi ngủ gần sáng và tránh ép thức xuyên đêm."),
    ChiGioPlainEntry("Mão", "05:00–06:59", "Chân trời ửng sáng, chim sớm cất tiếng mở ngày", "Lúc nạp năng lượng sạch và đặt lịch gọn cho buổi sáng", "Đón ánh sáng tự nhiên sớm, uống nước ấm và vươn vai nhẹ nhàng."),
    ChiGioPlainEntry("Thìn", "07:00–08:59", "Nắng sớm lên rõ xua tan lớp sương mỏng mặt đất", "Phiên làm việc đầu ngày sáng suốt, dễ nạp việc nền", "Ăn sáng đủ chất và chốt ngay một mục tiêu trọng tâm trước khi họp."),
    ChiGioPlainEntry("Tỵ", "09:00–10:59", "Nắng sáng ấm dần đánh thức cả vùng đồng thoáng", "Khung giờ vàng cho xử lý phân tích sâu và phối hợp nhanh", "Giữ mạch tập trung 60–90 phút rồi nghỉ mắt vài phút giữa chặng."),
    ChiGioPlainEntry("Ngọ", "11:00–12:59", "Mặt trời đứng bóng giữa trưa trời sáng rực", "Điểm chuyển nhịp giữa cao điểm sáng và chặng làm chiều", "Ăn trưa vừa sức và chợp mắt ngắn giúp hạ nhiệt tinh thần buổi chiều."),
    ChiGioPlainEntry("Mùi", "13:00–14:59", "Nắng xế dịu dần qua hàng cây ven bờ sông", "Nhịp sắp xếp hồ sơ, trao đổi việc vừa và rà lại tiến độ", "Uống đủ nước sạch và ưu tiên việc cần sự kiên nhẫn đều tay."),
    ChiGioPlainEntry("Thân", "15:00–16:59", "Gió chiều thổi thoáng mang theo nhịp tỉnh táo mới", "Chặng nước rút thứ hai hợp cho phản biện và chốt đầu ra", "Vận động co giãn nhẹ giữa buổi để tránh ì lưng và mờ mắt."),
    ChiGioPlainEntry("Dậu", "17:00–18:59", "Ánh chiều ngả vàng dịu trên mặt đường phố vãn", "Lúc đóng gói việc trong ngày và ghi chú bàn giao gọn", "Hạ dần việc mới, dành bữa tối nhẹ ấm bên người thân."),
    ChiGioPlainEntry("Tuất", "19:00–20:59", "Trời tối hẳn, ánh đèn nhà sáng ấm giữ sự bình yên", "Khoảng giao lưu gần gũi hoặc đọc sách nhẹ thư giãn", "Giảm tranh luận công việc căng để tâm trí chuyển êm sang chế độ nghỉ."),
    ChiGioPlainEntry("Hợi", "21:00–22:59", "Sương tối phủ đều, không gian thu lại thật tĩnh", "Cổng tắt dần các thiết bị phụ để chuẩn bị ngủ đúng giờ", "Cố định khung giờ đi ngủ đều đặn và gác thông báo không khẩn cấp."),
)

CHI_GIO_PLAIN_BY_BRANCH: MappingProxyType[str, ChiGioPlainEntry] = MappingProxyType(
    {e.branch: e for e in _ENTRIES}
)

_NORM_INDEX: dict[str, ChiGioPlainEntry] = {
    unicodedata.normalize("NFC", e.branch).strip().casefold(): e for e in _ENTRIES
}
_NORM_INDEX["tị"] = CHI_GIO_PLAIN_BY_BRANCH["Tỵ"]


def _payload(entry: ChiGioPlainEntry) -> dict[str, str]:
    out = asdict(entry)
    out["medical_disclaimer_vi"] = MEDICAL_DISCLAIMER_VI
    return out


def chi_gio_plain_pair(branch: str | None) -> dict[str, str] | None:
    """Tra cứu cặp hình tượng kép và nhịp 24h theo tên Địa Chi (hỗ trợ ``Tị``/``Tỵ`` và NFD)."""
    if not isinstance(branch, str):
        return None
    norm = unicodedata.normalize("NFC", branch).strip().casefold()
    if not norm:
        return None
    entry = _NORM_INDEX.get(norm)
    return _payload(entry) if entry is not None else None


def chi_gio_for_hour(hour: int | None) -> dict[str, str] | None:
    """Tra cứu khung giờ Địa Chi theo giờ dân sự ``0..23`` (chặn ``bool`` và giá trị ngoài miền)."""
    if isinstance(hour, bool) or not isinstance(hour, int):
        return None
    if hour < 0 or hour > 23:
        return None
    idx = ((hour + 1) // 2) % 12
    return _payload(_ENTRIES[idx])

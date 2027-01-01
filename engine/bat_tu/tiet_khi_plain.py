"""Cặp Hình Tượng Kép & nhịp sinh hoạt theo mùa cho 24/24 Tiết Khí thiên văn (ADR-0052, ADR-0054 & ADR-0055).

- Bao phủ chính xác 24/24 tên trong ``core.chronos.SOLAR_TERMS`` kèm kinh độ Mặt Trời (bội 15°).
- Đồng bộ nhịp sinh hoạt mùa theo tinh thần ``Hoàng Đế Nội Kinh`` (phạm vi công cộng) — chỉ gợi ý
  thói quen sống và làm việc đời thường, luôn kèm lưu ý **không thay thế y khoa**.
- Bất biến bằng ``MappingProxyType``, 0 ẩn dụ phong kiến, 0 đoán vận, 0 LLM.
"""

from __future__ import annotations

import unicodedata
from dataclasses import asdict, dataclass
from types import MappingProxyType

MEDICAL_DISCLAIMER_VI = (
    "Gợi ý nhịp sinh hoạt theo mùa chỉ mang tính tham khảo dưỡng sinh thường ngày, "
    "không thay thế chẩn đoán hay điều trị y khoa."
)

_TONE_NORMALIZE_MAP: tuple[tuple[str, str], ...] = (
    ("thuỷ", "thủy"),
    ("thuỳ", "thùy"),
    ("hoả", "hỏa"),
    ("hoá", "hóa"),
)


@dataclass(frozen=True)
class TietKhiPlainEntry:
    """Một tiết khí thiên văn (mỗi bước 15° kinh độ Mặt Trời) diễn giải đời thường."""

    name_vi: str
    solar_longitude_deg: int
    season: str
    tuong_thien_nhien: str
    tuong_doi_song_hien_dai: str
    nhip_sinh_hoat: str


def _normalize_key(raw: str) -> str:
    s = unicodedata.normalize("NFC", raw).strip().casefold()
    for old, new in _TONE_NORMALIZE_MAP:
        s = s.replace(old, new)
    return " ".join(s.split())


_ENTRIES: tuple[TietKhiPlainEntry, ...] = (
    TietKhiPlainEntry("Xuân phân", 0, "xuân", "Ngày đêm cân bằng dưới nắng xuân dịu nhẹ", "Bảng lịch làm việc chia đều giữa chạy việc và phục hồi", "Ưu tiên giữ giờ ngủ đều và vận động nhẹ ngoài sáng để cơ thể theo nhịp cân bằng."),
    TietKhiPlainEntry("Thanh minh", 15, "xuân", "Trời quang sạch sương, cây non thay lá xanh trong", "Đợt dọn gọn hồ sơ cũ và kiểm tra lại danh sách ưu tiên", "Dành thời gian đi bộ thoáng, giữ tinh thần nhẹ nhàng khi rà lại việc gia đình."),
    TietKhiPlainEntry("Cốc vũ", 30, "xuân", "Mưa xuân mềm tưới đều cánh đồng mới gieo hạt", "Giai đoạn cấp đủ tài nguyên cho các thử nghiệm đầu quý", "Giữ ấm chân tay lúc trời ẩm và sắp xếp gọn việc trước khi bước sang mùa nóng."),
    TietKhiPlainEntry("Lập hạ", 45, "hạ", "Nắng bắt đầu dài, tán cây vươn rậm đón gió nam", "Dự án bước vào nhịp mở rộng và tăng giao tiếp đối ngoại", "Tăng nhịp uống nước sạch, hạ bớt thức khuya và giảm đồ quá cay nóng."),
    TietKhiPlainEntry("Tiểu mãn", 60, "hạ", "Bông lúa bắt đầu chắc hạt nhưng chưa chín rộ", "Sản phẩm chạy thử đạt mốc ổn định đầu tiên cần kiểm thêm", "Chừa khoảng trống lịch giữa các buổi họp để đầu óc khỏi đầy tràn quá nhanh."),
    TietKhiPlainEntry("Mang chủng", 75, "hạ", "Mùa gặt cũ nối liền mùa gieo mới trên đồng nắng", "Chặng giao thoa vừa chốt bàn giao vừa khởi động đợt kế", "Chia nhỏ việc theo khung giờ mát buổi sáng để giữ sức giữa tiết ẩm nóng."),
    TietKhiPlainEntry("Hạ chí", 90, "hạ", "Ngày dài nhất năm, mặt trời lên cao giữa đỉnh trời", "Đỉnh tải công việc cần gài sẵn van hạ nhiệt chủ động", "Nghỉ trưa ngắn đều đặn, tránh lao lực dưới nắng gắt và dịu nhịp vào tối muộn."),
    TietKhiPlainEntry("Tiểu thử", 105, "hạ", "Hơi nóng bắt đầu tích dần trong từng buổi trưa oi", "Đường chạy dài đòi hỏi theo dõi kỹ mức tiêu hao năng lượng", "Ưu tiên bữa ăn thanh gọn, giữ thông thoáng không gian ngủ và giảm căng tranh cãi."),
    TietKhiPlainEntry("Đại thử", 120, "hạ", "Nắng đỉnh điểm xen các cơn mưa rào giải nhiệt chiều", "Áp lực mùa cao điểm dễ làm nhịp đội nhóm nóng vội", "Tạm hoãn việc chưa gấp vào giờ oi nhất và bổ sung đủ điện giải tự nhiên."),
    TietKhiPlainEntry("Lập thu", 135, "thu", "Gió sớm bắt đầu se nhẹ giữa nền trời còn ấm", "Thời điểm chuyển từ mở rộng sang rà soát chất lượng", "Tập ngủ sớm hơn một chút và dọn gọn các đầu việc dàn trải từ nửa đầu năm."),
    TietKhiPlainEntry("Xử thử", 150, "thu", "Nắng trưa dịu dần, buổi tối có làn khí mát rõ rệt", "Nhiệt độ tranh luận hạ xuống, thuận lợi để chốt thỏa thuận", "Giữ thói quen hít thở sâu buổi sáng và giảm dần thói quen ăn lạnh khuya."),
    TietKhiPlainEntry("Bạch lộ", 165, "thu", "Hạt sương trong đọng sớm trên đầu lá cỏ se lạnh", "Khoảng chênh sáng–tối nhắc kiểm lại lớp dự phòng rủi ro", "Chú ý giữ ấm cổ ngực khi sáng sớm và uống nước ấm đều trong ngày."),
    TietKhiPlainEntry("Thu phân", 180, "thu", "Ngày đêm cân bằng lần hai trong ánh nắng thu vàng", "Kỳ đánh giá giữa năm giúp cân lại kế hoạch và ngân sách", "Cân bằng rõ giữa giờ tập trung sâu và khoảng tĩnh lặng bên người thân."),
    TietKhiPlainEntry("Hàn lộ", 195, "thu", "Sương sớm lạnh sâu, lá khô rơi dày ven lối nhỏ", "Bộ máy cần tinh gọn lớp việc phụ trước mùa cao điểm cuối năm", "Giữ ấm bàn chân lúc trở lạnh và ưu tiên món ấm dễ tiêu vào buổi tối."),
    TietKhiPlainEntry("Sương giáng", 210, "thu", "Sương mát phủ mặt đất, nhịp tự nhiên thu dần về gốc", "Giai đoạn đóng gói thành quả và lưu trữ tri thức cẩn thận", "Dưỡng ẩm da và đường thở, hạn chế thức khuya kéo dài nhiều ngày liên tiếp."),
    TietKhiPlainEntry("Lập đông", 225, "đông", "Gió mùa rõ nét, cây cối cất nhựa sâu trong thân gỗ", "Chế độ bảo toàn nguồn lực và củng cố nội bộ thay vì mở ồ ạt", "Ngủ sớm hơn, đợi trời sáng hẳn mới vận động mạnh ngoài trời lạnh."),
    TietKhiPlainEntry("Tiểu tuyết", 240, "đông", "Trời âm u lành lạnh, nhịp sống chậm lại bên trong nhà", "Kỳ nghiên cứu sâu, sửa lỗi nền và viết tài liệu chuẩn", "Giữ nhịp phơi nắng sớm nhẹ khi có ánh mặt trời để tinh thần tươi tỉnh."),
    TietKhiPlainEntry("Đại tuyết", 255, "đông", "Gió lạnh dày hơn, mặt hồ tĩnh giữ nhiệt dưới tầng sâu", "Củng cố hệ thống dự phòng và hoàn thiện phần gốc chưa ai để ý", "Giữ ấm kỹ đầu và lưng, duy trì vận động co giãn nhẹ trong nhà đều đặn."),
    TietKhiPlainEntry("Đông chí", 270, "đông", "Đêm dài nhất năm, tia nắng đầu tiên bắt đầu hồi lại dần", "Điểm chạm đáy chu kỳ để lặng lẽ lập kế hoạch cho năm mới", "Nghỉ sâu hơn bình thường, ăn ấm vừa đủ và dành tối yên tĩnh nhìn lại cả năm."),
    TietKhiPlainEntry("Tiểu hàn", 285, "đông", "Hơi lạnh khô len sâu giữa những ngày cuối năm bận rộn", "Giai đoạn cần chốt sổ rõ ràng nhưng không ép quá tải tinh thần", "Chia nhỏ danh sách việc cuối năm, giữ giờ nghỉ trưa để tránh hụt hơi."),
    TietKhiPlainEntry("Đại hàn", 300, "đông", "Đợt lạnh sâu nhất trước khi hơi xuân âm thầm chuyển mình", "Khâu kiểm soát cuối kỳ trước lúc mở vòng vận hành kế tiếp", "Ưu tiên giữ ấm, ngủ đủ giấc và hoàn tất gọn những cam kết còn tồn."),
    TietKhiPlainEntry("Lập xuân", 315, "xuân", "Hơi ấm đầu mùa lay nhẹ cành cây đang ngủ đông", "Mốc khởi động chu kỳ Can-Chi năm mới với mục tiêu tinh gọn", "Đặt một thói quen nhỏ dễ duy trì mỗi sáng thay vì dồn quá nhiều mục tiêu lớn."),
    TietKhiPlainEntry("Vũ thủy", 330, "xuân", "Mưa bụi mềm ẩm giúp đất tơi chuẩn bị cho mùa mầm", "Giai đoạn nuôi ý tưởng mới và làm mềm lại các kết nối cũ", "Giữ nhà cửa thoáng khô, giữ ấm nhẹ khi ra ngoài trời mưa phùn."),
    TietKhiPlainEntry("Kinh trập", 345, "xuân", "Tiếng sấm đầu mùa đánh thức mầm sống dậy khắp đồng xanh", "Tín hiệu bắt đầu hành động thật trên bản kế hoạch đã phác", "Vận động vươn vai buổi sáng đều đặn và bắt tay ngay vào bước thử đầu tiên."),
)

TIET_KHI_PLAIN_BY_NAME: MappingProxyType[str, TietKhiPlainEntry] = MappingProxyType(
    {e.name_vi: e for e in _ENTRIES}
)

_NORM_INDEX: dict[str, TietKhiPlainEntry] = {
    _normalize_key(e.name_vi): e for e in _ENTRIES
}


def tiet_khi_plain_pair(name_vi: str | None) -> dict[str, str | int] | None:
    """Tra cứu cặp hình tượng kép và nhịp sinh hoạt mùa theo tên tiết khí."""
    if not isinstance(name_vi, str):
        return None
    key = _normalize_key(name_vi)
    if not key:
        return None
    entry = _NORM_INDEX.get(key)
    if entry is None:
        return None
    out: dict[str, str | int] = asdict(entry)
    out["medical_disclaimer_vi"] = MEDICAL_DISCLAIMER_VI
    return out


def tiet_khi_for_longitude(lon_deg: float | int | None) -> dict[str, str | int] | None:
    """Trả tiết khí tương ứng với kinh độ Mặt Trời hoàng đạo (bất kỳ góc hữu hạn nào)."""
    import math

    if isinstance(lon_deg, bool) or not isinstance(lon_deg, (int, float)):
        return None
    try:
        lon_f = float(lon_deg)
    except OverflowError:
        return None
    if not math.isfinite(lon_f):
        return None
    idx = int((lon_f % 360.0) // 15.0) % 24
    entry = _ENTRIES[idx]
    out: dict[str, str | int] = asdict(entry)
    out["medical_disclaimer_vi"] = MEDICAL_DISCLAIMER_VI
    return out

"""Cặp Hình Tượng Kép đời thường 2027 cho 5 Ngũ Hành & 10 quan hệ Tương Sinh / Tương Khắc.

Tuân thủ ADR-0052 & ADR-0054:
- Nguồn dữ liệu đơn nhất phía Python khớp ``FIVE_ELEMENTS``, ``ELEMENT_GENERATES``, ``ELEMENT_CONTROLS``.
- Làm rõ Tương Khắc không phải "xung đột xấu" mà là cơ chế **đặt ranh và tiết chế** để hệ thống cân bằng.
- Bất biến bằng ``MappingProxyType``, chuẩn hóa NFC + dấu thanh (``hoả``/``hỏa``, ``thuỷ``/``thủy``), 0 LLM.
"""

from __future__ import annotations

import unicodedata
from dataclasses import asdict, dataclass
from types import MappingProxyType

_TONE_MAP: tuple[tuple[str, str], ...] = (
    ("hoả", "hỏa"),
    ("hoá", "hóa"),
    ("thuỷ", "thủy"),
    ("thuỳ", "thùy"),
)


@dataclass(frozen=True)
class NguHanhPlainEntry:
    """Một trong 5 hành diễn giải theo ngôn ngữ đời thường (Tầng 1)."""

    element: str
    label_vi: str
    plain_role: str
    tuong_thien_nhien: str
    tuong_doi_song_hien_dai: str
    when_excess: str
    when_low: str


@dataclass(frozen=True)
class NguHanhRelationEntry:
    """Một cặp Tương Sinh (tiếp lực) hoặc Tương Khắc (đặt ranh giữ cân bằng)."""

    src: str
    dst: str
    kind: str
    plain_label: str
    modern_analogy: str


def _norm_el(raw: str | None) -> str:
    if not isinstance(raw, str):
        return ""
    s = unicodedata.normalize("NFC", raw).strip().casefold()
    for old, new in _TONE_MAP:
        s = s.replace(old, new)
    return s


_ELEMENTS: tuple[NguHanhPlainEntry, ...] = (
    NguHanhPlainEntry("kim", "Kim", "Rà soát và chốt chuẩn", "Lớp khoáng đá sắc gọn giữa sườn núi", "Bộ phận kiểm định chất lượng và tinh gọn quy trình", "Dễ siết tiêu chuẩn quá gắt, nên mềm giọng góp ý.", "Dễ thiếu ranh kết thúc, nên chốt danh sách ưu tiên gọn."),
    NguHanhPlainEntry("mộc", "Mộc", "Ươm mầm và mở rộng", "Tán rừng non đón ánh nắng đầu mùa xuân", "Giai đoạn lên ý tưởng, học mới và mở rộng hướng đi", "Dễ dàn trải nhiều hướng cùng lúc, nên cắt bớt việc phụ.", "Dễ thiếu đà khởi động, nên bắt đầu bằng một bước thử nhỏ."),
    NguHanhPlainEntry("thủy", "Thủy", "Kết nối và thích nghi", "Dòng sông mềm chảy vòng qua nhiều địa hình", "Mạng lưới luân chuyển thông tin và phản hồi linh hoạt", "Dễ trôi lan man thiếu điểm chốt, nên đặt mốc kiểm cụ thể.", "Dễ khô cứng thiếu góc nhìn thứ hai, nên hỏi thêm ý kiến."),
    NguHanhPlainEntry("hỏa", "Hỏa", "Lan tỏa và truyền nhiệt", "Ánh nắng ban mai thắp sáng cả thung lũng", "Khâu trình bày, giao tiếp và đẩy năng lượng hành động", "Dễ nóng vội và kiệt sức nhanh, nên gài sẵn nhịp hạ nhiệt.", "Dễ trầm lắng khó tạo đà, nên chia sẻ sớm kết quả nhỏ."),
    NguHanhPlainEntry("thổ", "Thổ", "Giữ nền và tích lũy", "Lớp phù sa phẳng nâng đỡ mùa màng bền bỉ", "Hạ tầng hậu cần, lưu trữ dữ liệu và thói quen ổn định", "Dễ chậm xoay khi bối cảnh đổi, nên thử cập nhật từng phần.", "Dễ thiếu điểm tựa vững, nên xây lại nhịp sinh hoạt cơ bản."),
)

_RELATIONS: tuple[NguHanhRelationEntry, ...] = (
    # 5 cặp Tương Sinh (tiếp lực)
    NguHanhRelationEntry("mộc", "hỏa", "sinh", "Nuôi ngọn sáng", "Ý tưởng rõ giúp buổi thuyết trình lan tỏa thuyết phục hơn."),
    NguHanhRelationEntry("hỏa", "thổ", "sinh", "Lắng thành nền chắc", "Nhiệt huyết hành động sau mỗi đợt chạy được đúc thành quy trình."),
    NguHanhRelationEntry("thổ", "kim", "sinh", "Chắt lọc chuẩn mực", "Kho dữ liệu ổn định giúp bước kiểm định ra quyết định chuẩn xác."),
    NguHanhRelationEntry("kim", "thủy", "sinh", "Mở dòng thông thoáng", "Khung quy tắc gọn gàng giải phóng luồng phối hợp trơn tru hơn."),
    NguHanhRelationEntry("thủy", "mộc", "sinh", "Tưới mát mầm mới", "Phản hồi linh hoạt nuôi dưỡng các sáng kiến tiếp theo mọc lên."),
    # 5 cặp Tương Khắc (đặt ranh, tiết chế)
    NguHanhRelationEntry("mộc", "thổ", "khac", "Rễ cây giữ đất khỏi nén cứng", "Sáng kiến mới giúp bộ máy ổn định không hóa thành ì trệ."),
    NguHanhRelationEntry("thổ", "thủy", "khac", "Bờ đê dẫn hướng dòng nước", "Quy tắc nền tảng giữ cho sự linh hoạt không trôi lan man."),
    NguHanhRelationEntry("thủy", "hỏa", "khac", "Nước dịu giữ nhiệt vừa tầm", "Bước rà soát điềm tĩnh giúp nhịp tăng tốc không quá tải."),
    NguHanhRelationEntry("hỏa", "kim", "khac", "Hơi ấm làm mềm nét cứng", "Cách truyền đạt ấm áp giúp tiêu chuẩn chặt dễ được tiếp thu."),
    NguHanhRelationEntry("kim", "mộc", "khac", "Tỉa nhánh giúp cây vươn khỏe", "Ưu tiên dứt khoát giúp nguồn lực sáng tạo khỏi bị phân tán."),
)

NGU_HANH_PLAIN: MappingProxyType[str, NguHanhPlainEntry] = MappingProxyType(
    {e.element: e for e in _ELEMENTS}
)
NGU_HANH_RELATIONS: MappingProxyType[tuple[str, str], NguHanhRelationEntry] = MappingProxyType(
    {(r.src, r.dst): r for r in _RELATIONS}
)


def ngu_hanh_plain_pair(element: str | None) -> dict[str, str] | None:
    """Tra cứu giải nghĩa đời thường cho một trong 5 hành (chặn đầu vào sai, chuẩn hóa NFD/dấu)."""
    key = _norm_el(element)
    entry = NGU_HANH_PLAIN.get(key)
    return asdict(entry) if entry is not None else None


def ngu_hanh_relation(src: str | None, dst: str | None) -> dict[str, str] | None:
    """Tra cứu quan hệ Tương Sinh hoặc Tương Khắc giữa hai hành theo ngôn ngữ đời thường."""
    k1, k2 = _norm_el(src), _norm_el(dst)
    entry = NGU_HANH_RELATIONS.get((k1, k2))
    return asdict(entry) if entry is not None else None

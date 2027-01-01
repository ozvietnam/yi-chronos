"""Giải nghĩa đời thường & Cặp Hình Tượng Kép (Thiên nhiên + Đời sống 2027) cho 13 cách đặc biệt Bát Tự.

Bao phủ trọn vẹn 13 tên do ``engine/bat_tu/cach_cuc.py`` phát ra:
- 5 cách chuyên vượng (``Khúc trực``, ``Viêm thượng``, ``Gia tường``, ``Tòng cách``, ``Nhuận hạ``)
- 5 cách hóa khí (``Cách hoá mộc/hỏa/thổ/kim/thủy``)
- 3 cách tòng (``Cách tòng tài``, ``Cách tòng sát``, ``Cách tòng nhi``)

Tuân thủ ADR-0052 & ADR-0054: 0 ẩn dụ phong kiến, 0 đoán vận, 0 LLM, bất biến bằng ``MappingProxyType``.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import asdict, dataclass
from types import MappingProxyType
from typing import Any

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
_TRAILING_PAREN_RE = re.compile(r"\s*\([^)]*\)\s*$")


@dataclass(frozen=True)
class SpecialPatternPlainEntry:
    """Một cách đặc biệt Bát Tự diễn giải theo ngôn ngữ đời thường (Tầng 1)."""

    canonical_name: str
    group: str
    plain_label: str
    tuong_thien_nhien: str
    tuong_doi_song_hien_dai: str
    dieu_tiet: str


def _normalize_key(raw: str) -> str:
    s = unicodedata.normalize("NFC", raw).strip().casefold()
    s = _TRAILING_PAREN_RE.sub("", s).strip()
    for old, new in _TONE_NORMALIZE_MAP:
        s = s.replace(old, new)
    return " ".join(s.split())


_ENTRIES: tuple[SpecialPatternPlainEntry, ...] = (
    # 5 cách chuyên vượng (một hành nổi trội chiếm thế chủ đạo)
    SpecialPatternPlainEntry(
        canonical_name="Cách khúc trực (mộc độc vượng)",
        group="chuyen_vuong",
        plain_label="Thế vươn lên liền mạch",
        tuong_thien_nhien="Cả rừng cây xanh nối tán đón ánh nắng sớm",
        tuong_doi_song_hien_dai="Đội ngũ cùng mở rộng sản phẩm theo một hướng duy nhất",
        dieu_tiet="Giữ đường mở để sáng tạo thoát ra thay vì gò cứng một khuôn cũ.",
    ),
    SpecialPatternPlainEntry(
        canonical_name="Cách viêm thượng (hỏa độc vượng)",
        group="chuyen_vuong",
        plain_label="Thế nhiệt lan tỏa mạnh",
        tuong_thien_nhien="Cả thung lũng rực sáng dưới nắng trưa tháng hè",
        tuong_doi_song_hien_dai="Chiến dịch truyền thông dồn lực khuấy động cộng đồng",
        dieu_tiet="Gài sẵn nhịp hạ nhiệt và giữ kênh trao đổi mềm để khỏi cháy sức.",
    ),
    SpecialPatternPlainEntry(
        canonical_name="Cách gia tường (thổ độc vượng)",
        group="chuyen_vuong",
        plain_label="Thế nền dày tích lũy chắc",
        tuong_thien_nhien="Dải phù sa rộng bồi đắp bền vững qua nhiều mùa",
        tuong_doi_song_hien_dai="Hệ thống lưu trữ và vận hành hậu cần quy mô lớn",
        dieu_tiet="Tạo luồng ra rõ ràng để nguồn lực không ứ đọng tại chỗ.",
    ),
    SpecialPatternPlainEntry(
        canonical_name="Cách tòng cách (kim độc vượng)",
        group="chuyen_vuong",
        plain_label="Thế kỷ luật sắc gọn",
        tuong_thien_nhien="Vách đá hoa cương vuông vức lấp lánh sương mai",
        tuong_doi_song_hien_dai="Dây chuyền tự động đòi hỏi độ chính xác từng bước",
        dieu_tiet="Chừa khoảng linh hoạt cho thử nghiệm mới thay vì cắt gọt quá tay.",
    ),
    SpecialPatternPlainEntry(
        canonical_name="Cách nhuận hạ (thủy độc vượng)",
        group="chuyen_vuong",
        plain_label="Thế dòng chảy linh hoạt",
        tuong_thien_nhien="Con sông lớn xuôi dòng mở rộng ra cửa biển",
        tuong_doi_song_hien_dai="Mạng lưới kết nối thông tin chạy liên tục đa kênh",
        dieu_tiet="Đặt bờ dẫn hướng rõ ràng để dòng năng lượng đi đúng trọng tâm.",
    ),
    # 5 cách hóa khí (hai cực hợp lực chuyển sang một trục mới)
    SpecialPatternPlainEntry(
        canonical_name="Cách hoá mộc",
        group="hoa_khi",
        plain_label="Chuyển nhịp sang phát triển mở rộng",
        tuong_thien_nhien="Mùa mưa đầu năm gọi mầm xanh bật lên khắp bãi cỏ",
        tuong_doi_song_hien_dai="Hai nhóm ghép nguồn lực cùng ươm một mảng sản phẩm mới",
        dieu_tiet="Bảo đảm điều kiện nền đủ vững để đà mở rộng không đứt quãng.",
    ),
    SpecialPatternPlainEntry(
        canonical_name="Cách hoá hỏa",
        group="hoa_khi",
        plain_label="Chuyển nhịp sang lan tỏa biểu đạt",
        tuong_thien_nhien="Ánh bình minh nối hơi ấm tan dần sương lạnh ban mai",
        tuong_doi_song_hien_dai="Dự án hậu trường bước lên sân khấu trình diễn công khai",
        dieu_tiet="Đi kèm lịch nghỉ đều và kiểm chứng phản hồi thật tránh nóng vội.",
    ),
    SpecialPatternPlainEntry(
        canonical_name="Cách hoá thổ",
        group="hoa_khi",
        plain_label="Chuyển nhịp sang ổn định nền móng",
        tuong_thien_nhien="Phù sa lắng đọng tạo nên bãi bồi phẳng và chắc",
        tuong_doi_song_hien_dai="Giai đoạn chuẩn hóa quy trình sau thời gian thử nhanh",
        dieu_tiet="Giữ sự thông thoáng trao đổi để nền vững không hóa thành ì trệ.",
    ),
    SpecialPatternPlainEntry(
        canonical_name="Cách hoá kim",
        group="hoa_khi",
        plain_label="Chuyển nhịp sang tinh gọn chuẩn mực",
        tuong_thien_nhien="Gió thu se lại giúp không khí trong và rõ tầm nhìn",
        tuong_doi_song_hien_dai="Kỳ rà soát cắt bỏ phần thừa để giữ bộ khung sắc nét",
        dieu_tiet="Nhớ giữ sự ấm áp trong giao tiếp khi áp dụng tiêu chuẩn chặt.",
    ),
    SpecialPatternPlainEntry(
        canonical_name="Cách hoá thủy",
        group="hoa_khi",
        plain_label="Chuyển nhịp sang thích nghi uyển chuyển",
        tuong_thien_nhien="Làn nước dịu thấm mềm qua lớp đá khô mùa hạn",
        tuong_doi_song_hien_dai="Cách làm linh hoạt đổi phương án theo tín hiệu thực tế",
        dieu_tiet="Đặt mốc chốt rõ để sự linh hoạt không biến thành thiếu dứt khoát.",
    ),
    # 3 cách tòng (nghiêng hẳn theo một dòng năng lượng chủ đạo)
    SpecialPatternPlainEntry(
        canonical_name="Cách tòng tài",
        group="tong",
        plain_label="Thuận dòng quản trị nguồn lực",
        tuong_thien_nhien="Con thuyền thuận gió theo luồng nước lớn ra khơi",
        tuong_doi_song_hien_dai="Mô hình ưu tiên tối ưu dòng chảy giá trị theo thị trường",
        dieu_tiet="Tên cổ chỉ thế thuận dòng nguồn lực, không hứa giàu nhanh; luôn giữ biên an toàn.",
    ),
    SpecialPatternPlainEntry(
        canonical_name="Cách tòng sát",
        group="tong",
        plain_label="Thuận dòng kỷ luật và áp lực cao",
        tuong_thien_nhien="Cánh buồm nương theo gió mạnh vượt eo biển dốc",
        tuong_doi_song_hien_dai="Đội ngũ vận hành chuẩn xác trong môi trường yêu cầu khắt khe",
        dieu_tiet="Tên cổ chỉ thế nương vào khuôn khổ rõ ràng, không đoán chuyện quyền uy; giữ nhịp nghỉ đều.",
    ),
    SpecialPatternPlainEntry(
        canonical_name="Cách tòng nhi",
        group="tong",
        plain_label="Thuận dòng sáng tạo đầu ra",
        tuong_thien_nhien="Mạch suối phun liên tục tưới mát cả triền đồi xanh",
        tuong_doi_song_hien_dai="Xưởng nội dung sản xuất đều tay theo nhịp cảm hứng thật",
        dieu_tiet="Gắn mỗi sản phẩm sáng tạo với bước thu hồi nguồn lực để đi đường dài.",
    ),
)

SPECIAL_PATTERN_PLAIN: MappingProxyType[str, SpecialPatternPlainEntry] = MappingProxyType(
    {e.canonical_name: e for e in _ENTRIES}
)

_NORM_INDEX: dict[str, SpecialPatternPlainEntry] = {}
for _entry in _ENTRIES:
    _NORM_INDEX[_normalize_key(_entry.canonical_name)] = _entry


def special_pattern_plain_pair(name: str | None) -> dict[str, str] | None:
    """Tra cứu giải nghĩa đời thường và cặp hình tượng kép cho một cách đặc biệt."""
    if not isinstance(name, str):
        return None
    key = _normalize_key(name)
    if not key:
        return None
    entry = _NORM_INDEX.get(key)
    return asdict(entry) if entry is not None else None


def attach_special_pattern_plain(extreme_pattern: dict[str, Any] | None) -> dict[str, Any] | None:
    """Gắn ``plain_vi`` vào bản sao ``extreme_pattern`` mà không làm biến đổi đầu vào."""
    if not isinstance(extreme_pattern, dict):
        return None
    out = dict(extreme_pattern)
    plain = special_pattern_plain_pair(extreme_pattern.get("name"))
    if plain is not None:
        out["plain_vi"] = plain
    return out

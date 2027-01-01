"""Cặp Hình Tượng Kép đời thường 2027 cho vai trò & phương pháp Dụng Thần (Đợt 319).

Thuần tất định, 0 LLM, bất biến bằng `MappingProxyType`, chỉ đọc.
Bao phủ:
- 4 vai trò: `dung` (Dụng thần), `hy` (Hỉ thần), `ky` (Kỵ thần), `nhan` (Nhàn thần).
- 5 phép cân bằng cổ điển: `phu_uc` (Phù Ức), `dieu_hau` (Điều Hầu),
  `thong_quan` (Thông Quan), `benh_duoc` (Bệnh Dược), `chuyen_vuong_tong` (Chuyên Vượng / Tòng).

Lưu ý nhận thức: `Kỵ thần` được hiểu là phần dư nên giảm bớt, không phải điềm xấu cố định;
`Bệnh Dược` là phép cân bằng điểm nghẽn cấu trúc trong sách cổ, không liên quan chẩn đoán hay thuốc y khoa.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from types import MappingProxyType

DUNG_THAN_EPISTEMIC_NOTE_VI = (
    "Khái niệm Dụng Thần dùng để đọc xu hướng cân bằng cấu trúc trên lá số — "
    "không phải bùa chú, không thay thế tư vấn y khoa hay tài chính, và không phán cứng số phận."
)

_TONE_NORM: tuple[tuple[str, str], ...] = (
    ("hỷ", "hỉ"),
    ("hoà", "hòa"),
    ("uỷ", "ủy"),
    ("thuỷ", "thủy"),
)


@dataclass(frozen=True)
class DungThanPlainEntry:
    code: str
    classical_name: str
    plain_label: str
    tuong_thien_nhien: str
    tuong_doi_song_hien_dai: str
    dieu_tiet: str


_ROLE_ENTRIES: tuple[DungThanPlainEntry, ...] = (
    DungThanPlainEntry(
        code="dung",
        classical_name="Dụng thần",
        plain_label="Hành giữ nhịp cân bằng chính",
        tuong_thien_nhien="Cánh gió mát giữa buổi trưa oi giúp khu rừng dễ thở trở lại",
        tuong_doi_song_hien_dai="Nút chỉnh nhiệt trung tâm đưa căn phòng về mức dễ chịu nhất",
        dieu_tiet="Ưu tiên môi trường, thói quen và công việc nuôi dưỡng phần còn thiếu này.",
    ),
    DungThanPlainEntry(
        code="hy",
        classical_name="Hỉ thần",
        plain_label="Hành hỗ trợ đi kèm",
        tuong_thien_nhien="Cơn mưa phùn nhẹ bồi đất ẩm cho dòng suối đang chảy êm",
        tuong_doi_song_hien_dai="Nguồn sạc phụ giúp mạch chính vận hành trơn tru không hụt hơi",
        dieu_tiet="Dùng làm chất xúc tác bền nhịp thay vì thay thế điểm cân bằng chính.",
    ),
    DungThanPlainEntry(
        code="ky",
        classical_name="Kỵ thần",
        plain_label="Hành đang dư nên tiết chế",
        tuong_thien_nhien="Lượng nước mưa tràn thêm vào con đập đã chạm vạch đầy",
        tuong_doi_song_hien_dai="Thói quen làm quá tải một khâu đang kẹt trong quy trình",
        dieu_tiet="Giảm liều và giữ khoảng nghỉ rõ — đây là tín hiệu cân lại, không phải xui xẻo cố định.",
    ),
    DungThanPlainEntry(
        code="nhan",
        classical_name="Nhàn thần",
        plain_label="Hành trung tính giữ nền",
        tuong_thien_nhien="Thảm cỏ ven bờ không kéo dòng mạnh cũng không chắn lối chảy",
        tuong_doi_song_hien_dai="Khoảng đệm yên tĩnh giúp các đầu việc chính không va nhau trực tiếp",
        dieu_tiet="Giữ ở mức nền vừa đủ, theo dõi thêm khi chuyển mùa hoặc đổi môi trường.",
    ),
)

_METHOD_ENTRIES: tuple[DungThanPlainEntry, ...] = (
    DungThanPlainEntry(
        code="phu_uc",
        classical_name="Phù Ức",
        plain_label="Bồi chỗ nhẹ, bớt chỗ tràn",
        tuong_thien_nhien="Bồi thêm bờ đất ở đoạn thấp và mở cống xả nhẹ ở đoạn đầy nước",
        tuong_doi_song_hien_dai="Cân lại tải việc giữa nhóm đang quá sức và nhóm còn dư công suất",
        dieu_tiet="Dùng làm khung cân bằng nền khi lá số chưa nghiêng hẳn về một cực.",
    ),
    DungThanPlainEntry(
        code="dieu_hau",
        classical_name="Điều Hầu",
        plain_label="Điều chỉnh nóng – lạnh theo mùa sinh",
        tuong_thien_nhien="Mùa đông cần tia nắng ấm sưởi sương; giữa hè cần bóng mát và mạch nước sâu",
        tuong_doi_song_hien_dai="Điều hòa độ ẩm và nhiệt độ phòng làm việc theo đúng thời tiết bên ngoài",
        dieu_tiet="Đọc kèm khí hậu tháng sinh để giữ nhịp sinh hoạt thoải mái quanh năm.",
    ),
    DungThanPlainEntry(
        code="thong_quan",
        classical_name="Thông Quan",
        plain_label="Mở cầu nối giữa hai lực đối đầu",
        tuong_thien_nhien="Đặt guồng nước nối hai dòng chảy đang xô ngược giúp năng lượng luân chuyển êm",
        tuong_doi_song_hien_dai="Người điều phối trung gian giúp hai phòng ban hiểu ngôn ngữ chung của nhau",
        dieu_tiet="Chuyển thế đối nghịch thành chuỗi phối hợp từng bước thay vì ép một bên thua.",
    ),
    DungThanPlainEntry(
        code="benh_duoc",
        classical_name="Bệnh Dược",
        plain_label="Gỡ đúng điểm nghẽn cấu trúc",
        tuong_thien_nhien="Nhổ đúng cành khô chắn khe suối để cả dòng chảy thông thoáng tự nhiên",
        tuong_doi_song_hien_dai="Sửa đúng nút thắt cổ chai trong dây chuyền thay vì nâng cấp dàn trải",
        dieu_tiet="Thuật ngữ cổ chỉ điểm mất cân bằng cấu trúc, không liên quan chẩn đoán hay thuốc y khoa.",
    ),
    DungThanPlainEntry(
        code="chuyen_vuong_tong",
        classical_name="Chuyên Vượng / Tòng",
        plain_label="Thuận theo mạch khí chủ đạo",
        tuong_thien_nhien="Chèo xuôi theo dòng sông lớn thay vì cố ngược nước bằng sức đơn lẻ",
        tuong_doi_song_hien_dai="Tập trung chuyên sâu vào thế mạnh nổi trội nhất thay vì dàn đều mọi mảng",
        dieu_tiet="Phối hợp linh hoạt với dòng lớn nhưng vẫn giữ giới hạn an toàn cá nhân.",
    ),
)

DUNG_THAN_ROLE_PLAIN: MappingProxyType[str, DungThanPlainEntry] = MappingProxyType(
    {e.code: e for e in _ROLE_ENTRIES}
)
DUNG_THAN_METHOD_PLAIN: MappingProxyType[str, DungThanPlainEntry] = MappingProxyType(
    {e.code: e for e in _METHOD_ENTRIES}
)


def _norm_key(raw: str) -> str:
    text = unicodedata.normalize("NFC", raw).strip().lower()
    for src, dst in _TONE_NORM:
        text = text.replace(src, dst)
    return text


_ROLE_INDEX: MappingProxyType[str, DungThanPlainEntry] = MappingProxyType(
    {
        **{e.code: e for e in _ROLE_ENTRIES},
        **{_norm_key(e.classical_name): e for e in _ROLE_ENTRIES},
        "dụng": _ROLE_ENTRIES[0],
        "hỉ": _ROLE_ENTRIES[1],
        "kỵ": _ROLE_ENTRIES[2],
        "nhàn": _ROLE_ENTRIES[3],
    }
)

_METHOD_INDEX: MappingProxyType[str, DungThanPlainEntry] = MappingProxyType(
    {
        **{e.code: e for e in _METHOD_ENTRIES},
        **{_norm_key(e.classical_name): e for e in _METHOD_ENTRIES},
        "tòng": _METHOD_ENTRIES[4],
        "chuyên vượng": _METHOD_ENTRIES[4],
    }
)


def _to_dict(entry: DungThanPlainEntry) -> dict[str, str]:
    return {
        "code": entry.code,
        "classical_name": entry.classical_name,
        "plain_label": entry.plain_label,
        "tuong_thien_nhien": entry.tuong_thien_nhien,
        "tuong_doi_song_hien_dai": entry.tuong_doi_song_hien_dai,
        "dieu_tiet": entry.dieu_tiet,
        "epistemic_note_vi": DUNG_THAN_EPISTEMIC_NOTE_VI,
    }


def dung_than_role_plain_pair(role_or_name: str | None) -> dict[str, str] | None:
    """Tra Cặp Hình Tượng Kép cho 4 vai trò (`dung`/`hy`/`ky`/`nhan` hoặc tên tiếng Việt)."""
    if not isinstance(role_or_name, str):
        return None
    key = _norm_key(role_or_name)
    entry = _ROLE_INDEX.get(key) if key else None
    return _to_dict(entry) if entry is not None else None


def dung_than_method_plain_pair(method_or_name: str | None) -> dict[str, str] | None:
    """Tra Cặp Hình Tượng Kép cho 5 phép cân bằng (`phu_uc`/`dieu_hau`/`thong_quan`/`benh_duoc`/`chuyen_vuong_tong`)."""
    if not isinstance(method_or_name, str):
        return None
    key = _norm_key(method_or_name)
    entry = _METHOD_INDEX.get(key) if key else None
    return _to_dict(entry) if entry is not None else None

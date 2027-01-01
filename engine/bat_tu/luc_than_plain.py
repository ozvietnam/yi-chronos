"""Cặp Hình Tượng Kép đời thường 2027 cho Lục Thân & 4 chặng trụ thời gian (Đợt 330).

Thuần tất định, 0 LLM, bất biến bằng `MappingProxyType`, chỉ đọc.
Bao phủ 10 khái niệm mối quan hệ trung lập giới, không phán cứng thọ yểu hay ly tán:
- 6 mối quan hệ (`quan_he`): `cha`, `me`, `anh_chi_em`, `ban_doi`, `con_cai`, `nguoi_huong_dan`.
- 4 chặng trụ thời gian (`bon_cung`): `tru_nam`, `tru_thang`, `tru_ngay`, `tru_gio`.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from types import MappingProxyType

LUC_THAN_EPISTEMIC_NOTE_VI = (
    "Sơ đồ mối quan hệ trong sách cổ phản ánh nếp gia đình xưa để tham khảo cách tương tác — "
    "không dùng để đoán thọ yểu, giới tính con cái, ly tán hay phán xét người thân."
)


@dataclass(frozen=True)
class LucThanPlainEntry:
    code: str
    group: str
    classical_name: str
    plain_label: str
    tuong_thien_nhien: str
    tuong_doi_song_hien_dai: str
    dieu_tiet: str


_ENTRIES: tuple[LucThanPlainEntry, ...] = (
    LucThanPlainEntry(
        code="cha",
        group="quan_he",
        classical_name="Cha",
        plain_label="Điểm tựa định hướng & nguồn lực",
        tuong_thien_nhien="Dãy núi xa chắn gió giúp thung lũng có mốc hướng rõ ràng",
        tuong_doi_song_hien_dai="Vai trò người dẫn đường thực tế, mở khung an toàn và nguyên tắc sống",
        dieu_tiet="Lắng nghe kinh nghiệm thực tiễn nhưng vẫn tự chọn nhịp đi riêng của bản thân.",
    ),
    LucThanPlainEntry(
        code="me",
        group="quan_he",
        classical_name="Mẹ",
        plain_label="Mạch nuôi dưỡng & tiếp sức tinh thần",
        tuong_thien_nhien="Lớp đất phù sa giữ ẩm bền giúp mầm non không khô khi đổi mùa",
        tuong_doi_song_hien_dai="Không gian chăm sóc cảm xúc và trạm sạc bình tĩnh trong gia đình",
        dieu_tiet="Giữ sự biết ơn ấm áp đi kèm ranh giới tự lập lành mạnh khi trưởng thành.",
    ),
    LucThanPlainEntry(
        code="anh_chi_em",
        group="quan_he",
        classical_name="Anh chị em",
        plain_label="Nhóm đồng trang lứa & chia sẻ",
        tuong_thien_nhien="Hàng cây mọc cạnh nhau cùng đón nắng và cùng chịu gió lớn",
        tuong_doi_song_hien_dai="Bạn đồng hành cùng thế hệ dễ hợp tác lẫn cạnh tranh tích cực",
        dieu_tiet="Rõ ràng phần việc và nguồn lực chung để tình cảm bền dài hơn.",
    ),
    LucThanPlainEntry(
        code="ban_doi",
        group="quan_he",
        classical_name="Bạn đời",
        plain_label="Người đồng hành gần nhất",
        tuong_thien_nhien="Hai nhánh rễ quấn vừa vặn giữ cho cả tán cây vững trước bão",
        tuong_doi_song_hien_dai="Đối tác đời sống cùng chia sẻ nhịp sinh hoạt, trách nhiệm và mục tiêu",
        dieu_tiet="Trò chuyện thẳng thắn bằng nhu cầu đời thường thay vì áp nhãn hợp hay xung cố định.",
    ),
    LucThanPlainEntry(
        code="con_cai",
        group="quan_he",
        classical_name="Con cái",
        plain_label="Thế hệ tiếp nối & thành quả tạo ra",
        tuong_thien_nhien="Những chồi xanh vươn mới trên nền thân cây đã dày năm tuổi",
        tuong_doi_song_hien_dai="Sản phẩm tâm huyết, dự án dài hạn hoặc người trẻ mình dìu dắt",
        dieu_tiet="Chừa không gian tự thử sai thay vì kỳ vọng quá nặng theo khuôn cũ.",
    ),
    LucThanPlainEntry(
        code="nguoi_huong_dan",
        group="quan_he",
        classical_name="Người hướng dẫn",
        plain_label="Thầy cô & điểm tựa chuyên môn",
        tuong_thien_nhien="Tấm bản đồ đá chỉ rõ mạch nước sạch dọc đường đi núi",
        tuong_doi_song_hien_dai="Người cố vấn giúp nhìn rõ điểm mù khi đứng trước ngã rẽ lớn",
        dieu_tiet="Chủ động hỏi đúng câu hỏi thực tế và tự kiểm chứng lại trước khi áp dụng.",
    ),
    LucThanPlainEntry(
        code="tru_nam",
        group="bon_cung",
        classical_name="Trụ năm",
        plain_label="Gốc rễ & nền văn hóa đầu đời",
        tuong_thien_nhien="Tầng đá nền sâu dưới lòng đất nâng đỡ cả khu rừng",
        tuong_doi_song_hien_dai="Môi trường gia đình mở rộng, thói quen gốc và ấn tượng xã hội ban đầu",
        dieu_tiet="Nhìn nhận nền tảng xuất phát như dữ kiện bối cảnh, không phải giới hạn mãi mãi.",
    ),
    LucThanPlainEntry(
        code="tru_thang",
        group="bon_cung",
        classical_name="Trụ tháng",
        plain_label="Môi trường học – làm & thời tiết sinh",
        tuong_thien_nhien="Mùa khí hậu định hình nhịp sinh trưởng chủ đạo của tán lá",
        tuong_doi_song_hien_dai="Bối cảnh nghề nghiệp, đội nhóm và giai đoạn tuổi trẻ rèn tay nghề",
        dieu_tiet="Chọn môi trường làm việc ăn nhịp với khí hậu tháng sinh để đỡ tốn sức.",
    ),
    LucThanPlainEntry(
        code="tru_ngay",
        group="bon_cung",
        classical_name="Trụ ngày",
        plain_label="Tâm điểm bản thân & mái nhà gần",
        tuong_thien_nhien="Thân chính của cây giữ trực tiếp cán cân giữa rễ và cành",
        tuong_doi_song_hien_dai="Cốt lõi tính cách hằng ngày và cách gắn kết với người thân cận nhất",
        dieu_tiet="Chăm sóc nhịp nghỉ cá nhân trước khi gánh thêm kỳ vọng của người khác.",
    ),
    LucThanPlainEntry(
        code="tru_gio",
        group="bon_cung",
        classical_name="Trụ giờ",
        plain_label="Thành quả dài hạn & chặng về sau",
        tuong_thien_nhien="Đợt quả chín cuối mùa để lại hạt giống cho vụ mới",
        tuong_doi_song_hien_dai="Ước muốn riêng tư, di sản công việc và nhịp sống nửa sau cuộc đời",
        dieu_tiet="Nuôi dần thói quen bền vững từ hôm nay thay vì đợi đến muộn mới chỉnh hướng.",
    ),
)

LUC_THAN_PLAIN: MappingProxyType[str, LucThanPlainEntry] = MappingProxyType(
    {e.code: e for e in _ENTRIES}
)


def _norm_key(raw: str) -> str:
    return " ".join(unicodedata.normalize("NFC", raw).strip().lower().split())


_INDEX: MappingProxyType[str, LucThanPlainEntry] = MappingProxyType(
    {
        **{e.code: e for e in _ENTRIES},
        **{_norm_key(e.classical_name): e for e in _ENTRIES},
        "vợ": LUC_THAN_PLAIN["ban_doi"],
        "chồng": LUC_THAN_PLAIN["ban_doi"],
        "con": LUC_THAN_PLAIN["con_cai"],
        "anh em": LUC_THAN_PLAIN["anh_chi_em"],
        "tổ tiên": LUC_THAN_PLAIN["tru_nam"],
    }
)


def luc_than_plain_pair(key_or_name: str | None) -> dict[str, str] | None:
    """Tra Cặp Hình Tượng Kép cho 10 khái niệm Lục Thân / Bốn cung; trả `None` an toàn khi sai đầu vào."""
    if not isinstance(key_or_name, str):
        return None
    norm = _norm_key(key_or_name)
    entry = _INDEX.get(norm) if norm else None
    if entry is None:
        return None
    return {
        "code": entry.code,
        "group": entry.group,
        "classical_name": entry.classical_name,
        "plain_label": entry.plain_label,
        "tuong_thien_nhien": entry.tuong_thien_nhien,
        "tuong_doi_song_hien_dai": entry.tuong_doi_song_hien_dai,
        "dieu_tiet": entry.dieu_tiet,
        "epistemic_note_vi": LUC_THAN_EPISTEMIC_NOTE_VI,
    }

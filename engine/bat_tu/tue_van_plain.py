"""Cặp Hình Tượng Kép đời thường 2027 cho chu kỳ thời gian & quan hệ Tuế–Vận (Đợt 320).

Thuần tất định, 0 LLM, bất biến bằng `MappingProxyType`, chỉ đọc.
Bao phủ 11 khái niệm người đọc hay lo lắng nhất khi xem vận hạn:
- 7 khái niệm chu kỳ: `dai_van`, `luu_nien`, `khoi_van`, `giao_van`,
  `tue_van_tinh_lam`, `phuc_ngam`, `phan_ngam`.
- 4 quan hệ Tuế–Vận (khớp `tue_van_paradigm.py`): `chien`, `xung`, `hoa`, `dong`.

Ghi chú nhận thức: tên cổ như `Tuế vận tịnh lâm`, `Phục ngâm`, `Phản ngâm`, `Chiến` chỉ mô tả
động lực chuyển nhịp mạnh hơn bình thường — không phải lời tiên tri tai họa cố định.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass
from types import MappingProxyType

TUE_VAN_EPISTEMIC_NOTE_VI = (
    "Chu kỳ Đại Vận và Lưu Niên chỉ phác họa nền nhịp theo thời gian để chủ động sắp xếp — "
    "không phán cứng tai họa, may rủi hay kết quả cố định."
)

_TONE_NORM: tuple[tuple[str, str], ...] = (
    ("hoà", "hòa"),
    ("thuỷ", "thủy"),
    ("hỷ", "hỉ"),
    ("uỷ", "ủy"),
)


@dataclass(frozen=True)
class TueVanPlainEntry:
    code: str
    group: str
    classical_name: str
    plain_label: str
    tuong_thien_nhien: str
    tuong_doi_song_hien_dai: str
    dieu_tiet: str


_ENTRIES: tuple[TueVanPlainEntry, ...] = (
    TueVanPlainEntry(
        code="dai_van",
        group="chu_ky",
        classical_name="Đại vận",
        plain_label="Chặng nền 10 năm",
        tuong_thien_nhien="Kiểu khí hậu chủ đạo bao trùm cả một thập kỷ của vùng đất",
        tuong_doi_song_hien_dai="Một chương nghề nghiệp hoặc giai đoạn sống kéo dài khoảng 10 năm",
        dieu_tiet="Xây thói quen và kỹ năng phù hợp nhịp nền dài thay vì chạy theo tin ngắn hạn.",
    ),
    TueVanPlainEntry(
        code="luu_nien",
        group="chu_ky",
        classical_name="Lưu niên",
        plain_label="Thời tiết từng năm",
        tuong_thien_nhien="Bốn mùa nắng mưa đi qua bên trên kiểu khí hậu nền",
        tuong_doi_song_hien_dai="Kế hoạch trọng tâm và các đợt cao điểm diễn ra trong một năm dương lịch",
        dieu_tiet="Luôn đặt năm lẻ vào trong bối cảnh chặng 10 năm để tránh đọc quá tay một tín hiệu.",
    ),
    TueVanPlainEntry(
        code="khoi_van",
        group="chu_ky",
        classical_name="Khởi vận",
        plain_label="Mốc mở chặng đầu tiên",
        tuong_thien_nhien="Đoạn chuyển từ vườn ươm sang lúc cây bắt đầu bám rễ vào thời tiết riêng",
        tuong_doi_song_hien_dai="Thời điểm bắt đầu nhịp sinh hoạt và vai trò độc lập đầu đời",
        dieu_tiet="Giữ nền tảng sức khỏe và thói quen học tập đều tay trong giai đoạn khởi nhịp.",
    ),
    TueVanPlainEntry(
        code="giao_van",
        group="chu_ky",
        classical_name="Giao vận",
        plain_label="Đoạn chuyển giao giữa hai chặng",
        tuong_thien_nhien="Tuần lễ giao mùa khi gió cũ đang rút và gió mới bắt đầu về",
        tuong_doi_song_hien_dai="Kỳ chuyển đổi vai trò công việc hoặc sắp xếp lại môi trường sống",
        dieu_tiet="Chừa quỹ dự phòng thời gian, giữ quyết định lớn gọn gàng trong năm chuyển tiếp.",
    ),
    TueVanPlainEntry(
        code="tue_van_tinh_lam",
        group="chu_ky",
        classical_name="Tuế vận tịnh lâm",
        plain_label="Năm lẻ trùng khít chặng 10 năm",
        tuong_thien_nhien="Hai đợt sóng cùng pha cộng hưởng làm mặt hồ dâng rõ hơn thường lệ",
        tuong_doi_song_hien_dai="Một chủ đề lặp kép cả ở chiến lược dài hạn lẫn mục tiêu ngay trong năm",
        dieu_tiet="Tên cổ nghe nặng nhưng chỉ nhấn mạnh độ tập trung gấp đôi — không phải điềm dữ cố định.",
    ),
    TueVanPlainEntry(
        code="phuc_ngam",
        group="chu_ky",
        classical_name="Phục ngâm",
        plain_label="Chủ đề lặp lại nguyên mẫu",
        tuong_thien_nhien="Tiếng vang dội lại đúng nhịp cũ trong thung lũng yên tĩnh",
        tuong_doi_song_hien_dai="Bài toán quen thuộc quay lại lần nữa để hoàn thiện bản nâng cấp",
        dieu_tiet="Kiên nhẫn rà lại cách làm cũ và chừa khoảng thở, không phải dấu hiệu bế tắc mãi mãi.",
    ),
    TueVanPlainEntry(
        code="phan_ngam",
        group="chu_ky",
        classical_name="Phản ngâm",
        plain_label="Nhịp đổi chiều ngược pha",
        tuong_thien_nhien="Cơn gió đảo hướng khiến mặt biển phải xoay lại dòng chảy",
        tuong_doi_song_hien_dai="Thời điểm đổi kế hoạch nhanh hoặc điều chỉnh hướng đi đã quen",
        dieu_tiet="Chuẩn bị phương án linh hoạt và giữ bình tĩnh khi đổi nhịp — không mặc định là xấu.",
    ),
    TueVanPlainEntry(
        code="chien",
        group="quan_he",
        classical_name="Chiến",
        plain_label="Hai dòng lực ghì nhau",
        tuong_thien_nhien="Gió mùa lạnh gặp nền khí ấm tạo vùng mây đối lưu cần thời gian tan",
        tuong_doi_song_hien_dai="Mục tiêu ngắn hạn kéo ngược ưu tiên dài hạn nên cần phân ranh rõ",
        dieu_tiet="Tách việc theo thứ tự ưu tiên từng quý thay vì ép xử lý đồng thời mọi mặt.",
    ),
    TueVanPlainEntry(
        code="xung",
        group="quan_he",
        classical_name="Xung",
        plain_label="Tín hiệu thúc đổi hướng",
        tuong_thien_nhien="Dòng triều mạnh đẩy lớp bùn lắng dậy để khơi thông lòng kênh",
        tuong_doi_song_hien_dai="Cú hích buộc làm mới lịch trình, nơi ở hoặc cách vận hành cũ",
        dieu_tiet="Chủ động sắp xếp trước phần mình kiểm soát được thay vì phản ứng vội.",
    ),
    TueVanPlainEntry(
        code="hoa",
        group="quan_he",
        classical_name="Hòa",
        plain_label="Hai dòng lực phối nhịp êm",
        tuong_thien_nhien="Hai nhánh suối hòa chung thành mặt sông phẳng dễ đi",
        tuong_doi_song_hien_dai="Mục tiêu năm ăn khớp tốt với hướng phát triển dài hạn",
        dieu_tiet="Tận dụng đà thuận để xây nền chắc thay vì buông lơi kỷ luật cơ bản.",
    ),
    TueVanPlainEntry(
        code="dong",
        group="quan_he",
        classical_name="Đồng",
        plain_label="Cùng nhịp bồi dày thế mạnh",
        tuong_thien_nhien="Cơn mưa đúng mùa tiếp thêm nước cho dòng chảy vốn đang khỏe",
        tuong_doi_song_hien_dai="Thêm nguồn lực cùng chiều để tập trung sâu vào mảng sở trường",
        dieu_tiet="Theo dõi độ cân bằng để tránh dồn toàn bộ năng lượng vào một phía duy nhất.",
    ),
)

TUE_VAN_PLAIN: MappingProxyType[str, TueVanPlainEntry] = MappingProxyType(
    {e.code: e for e in _ENTRIES}
)


def _norm_key(raw: str) -> str:
    collapsed = " ".join(unicodedata.normalize("NFC", raw).strip().lower().split())
    for src, dst in _TONE_NORM:
        collapsed = collapsed.replace(src, dst)
    return collapsed


_INDEX: MappingProxyType[str, TueVanPlainEntry] = MappingProxyType(
    {
        **{e.code: e for e in _ENTRIES},
        **{_norm_key(e.classical_name): e for e in _ENTRIES},
        "tốt/thần tương đồng": TUE_VAN_PLAIN["dong"],
        "thần tương đồng": TUE_VAN_PLAIN["dong"],
        "tương đồng": TUE_VAN_PLAIN["dong"],
    }
)


def tue_van_plain_pair(key_or_name: str | None) -> dict[str, str] | None:
    """Tra Cặp Hình Tượng Kép cho 11 khái niệm chu kỳ / Tuế–Vận; trả `None` an toàn khi sai đầu vào."""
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
        "epistemic_note_vi": TUE_VAN_EPISTEMIC_NOTE_VI,
    }

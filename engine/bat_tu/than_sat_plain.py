"""Giải nghĩa đời thường & Cặp Hình Tượng Kép (Thiên nhiên + Đời sống 2027) cho 39 nhãn Thần Sát Bát Tự.

Tuân thủ ADR-0052 (đảo ngược mặt tiền sang ngôn ngữ đời thường) và ADR-0054 (Cặp Hình Tượng Kép):
- Bao phủ chính xác 39/39 khóa trong ``engine.bat_tu.than_sat.SO_LUAT``.
- Không dùng ẩn dụ phong kiến, không hù dọa bằng tên cổ (Thập Ác Đại Bại, Cô Thần, Tai Sát, Tứ Phế…).
- Không thay thế tư vấn y khoa (đặc biệt với Thiên Y) và không đoán vận đời người.
- 0 LLM, 100% tất định, không biến đổi dữ liệu đầu vào.
"""

from __future__ import annotations

import unicodedata
from dataclasses import asdict, dataclass
from typing import Any

from .than_sat import SO_LUAT


@dataclass(frozen=True)
class ThanSatPlainEntry:
    """Một nhãn Thần Sát diễn giải theo ngôn ngữ đời thường (Tầng 1)."""

    ma: str
    ten_classical: str
    plain_label: str
    tuong_thien_nhien: str
    tuong_doi_song_hien_dai: str
    dieu_tiet: str


_ENTRIES: tuple[ThanSatPlainEntry, ...] = (
    ThanSatPlainEntry(
        ma="thien_at",
        ten_classical="Thiên Ất Quý Nhân",
        plain_label="Điểm tựa trợ lực",
        tuong_thien_nhien="Bãi cỏ phẳng giúp dòng lũ tản êm",
        tuong_doi_song_hien_dai="Người hướng dẫn xuất hiện đúng lúc cần gỡ rối",
        dieu_tiet="Chủ động nhờ góp ý sớm thay vì ôm việc một mình.",
    ),
    ThanSatPlainEntry(
        ma="thai_cuc",
        ten_classical="Thái Cực Quý Nhân",
        plain_label="Óc phân tích gốc rễ",
        tuong_thien_nhien="Mặt hồ tĩnh soi rõ bóng cây sâu",
        tuong_doi_song_hien_dai="Thói quen tìm hiểu nguyên lý trước khi làm",
        dieu_tiet="Gắn mỗi ý tưởng suy ngẫm với một bước kiểm thử thực tế.",
    ),
    ThanSatPlainEntry(
        ma="thien_duc",
        ten_classical="Thiên Đức Quý Nhân",
        plain_label="Kênh giảm xóc rộng",
        tuong_thien_nhien="Cơn gió dịu làm mát trưa nắng gắt",
        tuong_doi_song_hien_dai="Quy tắc ứng xử điềm đạm giúp hạ nhiệt mâu thuẫn",
        dieu_tiet="Giữ sự minh bạch trong thỏa thuận để niềm tin bền lâu.",
    ),
    ThanSatPlainEntry(
        ma="nguyet_duc",
        ten_classical="Nguyệt Đức Quý Nhân",
        plain_label="Nhịp hòa giải mềm",
        tuong_thien_nhien="Ánh trăng tròn soi rõ lối mòn ban đêm",
        tuong_doi_song_hien_dai="Lối giao tiếp chừng mực giúp nối nhịp đội nhóm",
        dieu_tiet="Nói thẳng nhu cầu kèm sự tôn trọng để khỏi gồng chịu.",
    ),
    ThanSatPlainEntry(
        ma="tam_ky",
        ten_classical="Tam Kỳ Quý Nhân",
        plain_label="Cộng hưởng hiếm gặp",
        tuong_thien_nhien="Ba dòng suối hòa chung thành khúc sông êm",
        tuong_doi_song_hien_dai="Ba kỹ năng khác nhau ghép khớp một dự án",
        dieu_tiet="Tập trung vào một mũi nhọn rõ thay vì ôm nhiều thứ cùng lúc.",
    ),
    ThanSatPlainEntry(
        ma="phuc_tinh",
        ten_classical="Phúc Tinh Quý Nhân",
        plain_label="Nhịp sống điều độ",
        tuong_thien_nhien="Mảnh vườn nhỏ đủ nắng mưa quanh năm",
        tuong_doi_song_hien_dai="Lịch sinh hoạt cân đối giữa làm việc và nghỉ ngơi",
        dieu_tiet="Đừng ỷ lại vào thuận lợi sẵn có mà quên rà lại mục tiêu.",
    ),
    ThanSatPlainEntry(
        ma="van_xuong",
        ten_classical="Văn Xương",
        plain_label="Khả năng hệ thống chữ nghĩa",
        tuong_thien_nhien="Rãnh nước gọn dẫn dòng qua từng thửa ruộng",
        tuong_doi_song_hien_dai="Kỹ năng biên tập tài liệu rõ ràng, dễ hiểu",
        dieu_tiet="Rèn thói quen viết ngắn và kiểm lại dữ kiện trước khi gửi.",
    ),
    ThanSatPlainEntry(
        ma="khoi_cuong",
        ten_classical="Khôi Cương",
        plain_label="Cá tính quyết đoán mạnh",
        tuong_thien_nhien="Khối đá granite đứng vững trước gió lớn",
        tuong_doi_song_hien_dai="Bộ điều phối dứt khoát khi tình huống cần chốt nhanh",
        dieu_tiet="Lắng nghe thêm một góc nhìn ngược chiều trước khi ra quyết định.",
    ),
    ThanSatPlainEntry(
        ma="quoc_an",
        ten_classical="Quốc Ấn",
        plain_label="Trọng trách và cam kết",
        tuong_thien_nhien="Cọc mốc vững đánh dấu ranh đất rõ ràng",
        tuong_doi_song_hien_dai="Vai trò giữ chuẩn quy trình và ký duyệt nội bộ",
        dieu_tiet="Rà soát phạm vi trách nhiệm rõ để không gánh thay phần người khác.",
    ),
    ThanSatPlainEntry(
        ma="hoc_duong",
        ten_classical="Học Đường",
        plain_label="Tinh thần học bền",
        tuong_thien_nhien="Rễ cây bám sâu hút ẩm qua nhiều mùa",
        tuong_doi_song_hien_dai="Nếp tự học có ghi chép và ôn lại định kỳ",
        dieu_tiet="Biến kiến thức đọc được thành bài thực hành nhỏ hằng tuần.",
    ),
    ThanSatPlainEntry(
        ma="tu_quan",
        ten_classical="Từ Quán",
        plain_label="Diễn đạt mạch lạc",
        tuong_thien_nhien="Tiếng suối trong vang đều giữa thung lũng",
        tuong_doi_song_hien_dai="Phong cách trình bày rành mạch trong buổi họp",
        dieu_tiet="Ưu tiên ví dụ đời thường thay vì chồng nhiều thuật ngữ khó.",
    ),
    ThanSatPlainEntry(
        ma="duc_quy_nhan",
        ten_classical="Đức Quý Nhân",
        plain_label="Sự đáng tin bền bỉ",
        tuong_thien_nhien="Đất phù sa lành giữ hạt nảy mầm ổn định",
        tuong_doi_song_hien_dai="Hồ sơ hợp tác rõ ràng, giữ chữ tín lâu năm",
        dieu_tiet="Đặt ranh giới hợp lý khi nhận lời hỗ trợ dài hạn.",
    ),
    ThanSatPlainEntry(
        ma="tu_quy_nhan",
        ten_classical="Tú Quý Nhân",
        plain_label="Cảm quan tinh tế",
        tuong_thien_nhien="Ánh nắng sớm lọc qua tán lá non",
        tuong_doi_song_hien_dai="Mắt thẩm mỹ sắc trong thiết kế và sắp xếp",
        dieu_tiet="Chừa ngân sách và thời gian chuẩn để tránh cầu toàn quá mức.",
    ),
    ThanSatPlainEntry(
        ma="dich_ma",
        ten_classical="Dịch Mã",
        plain_label="Nhịp dịch chuyển linh hoạt",
        tuong_thien_nhien="Cánh chim di cư đổi vùng theo mùa gió",
        tuong_doi_song_hien_dai="Lịch làm việc đa địa điểm hoặc đổi vai trò thường xuyên",
        dieu_tiet="Sắp lịch nghỉ phục hồi xen kẽ mỗi đợt di chuyển dài.",
    ),
    ThanSatPlainEntry(
        ma="hoa_cai",
        ten_classical="Hoa Cái",
        plain_label="Ưa khoảng lặng sáng tạo",
        tuong_thien_nhien="Cây tùng mọc riêng trên mỏm đồi tĩnh lặng",
        tuong_doi_song_hien_dai="Góc làm việc yên tĩnh dành cho nghiên cứu sâu",
        dieu_tiet="Định kỳ chia sẻ tiến độ để không tách khỏi tập thể quá xa.",
    ),
    ThanSatPlainEntry(
        ma="tuong_tinh",
        ten_classical="Tướng Tinh",
        plain_label="Khả năng cầm nhịp chung",
        tuong_thien_nhien="Thân cây cao nhất làm chuẩn định hướng cả rừng",
        tuong_doi_song_hien_dai="Vai trò trưởng nhóm giữ tiến độ và phân việc rõ",
        dieu_tiet="Trao quyền từng phần để tránh dồn hết áp lực lên một vai.",
    ),
    ThanSatPlainEntry(
        ma="kim_du",
        ten_classical="Kim Dư",
        plain_label="Tiện nghi và trật tự",
        tuong_thien_nhien="Lối đá lát gọn men theo bờ hồ êm",
        tuong_doi_song_hien_dai="Bộ công cụ gọn nhẹ nâng hiệu suất hằng ngày",
        dieu_tiet="Chi tiêu theo giá trị sử dụng thực thay vì mua vì hình thức.",
    ),
    ThanSatPlainEntry(
        ma="kim_than",
        ten_classical="Kim Thần",
        plain_label="Kỷ luật sắc bén",
        tuong_thien_nhien="Tảng đá sắc cạnh được mài phẳng theo mùa",
        tuong_doi_song_hien_dai="Hệ kiểm soát chất lượng kỹ tính từng chi tiết",
        dieu_tiet="Giữ lời góp ý mềm mại để người nghe dễ tiếp thu.",
    ),
    ThanSatPlainEntry(
        ma="thien_y",
        ten_classical="Thiên Y",
        plain_label="Nhạy với chăm sóc sức khỏe",
        tuong_thien_nhien="Bụi thảo mộc bên bờ suối xanh mát",
        tuong_doi_song_hien_dai="Thói quen theo dõi nhịp ngủ và thăm khám đúng hẹn",
        dieu_tiet="Nhãn cổ chỉ thiên hướng quan tâm dưỡng sinh; không thay thế y khoa.",
    ),
    ThanSatPlainEntry(
        ma="loc_than",
        ten_classical="Lộc Thần",
        plain_label="Nền tự lực vững",
        tuong_thien_nhien="Thửa ruộng màu mỡ do chính tay người canh tác",
        tuong_doi_song_hien_dai="Nguồn thu bền nhờ tay nghề chuyên môn rõ ràng",
        dieu_tiet="Duy trì kỷ luật tích lũy và bồi đắp thêm kỹ năng phụ.",
    ),
    ThanSatPlainEntry(
        ma="cung_loc",
        ten_classical="Củng Lộc",
        plain_label="Lực đẩy tích tụ kín",
        tuong_thien_nhien="Mạch nước ngầm gom dần sau vách núi kín",
        tuong_doi_song_hien_dai="Quỹ dự phòng xây dựng đều mà không phô trương",
        dieu_tiet="Rà soát định kỳ để nguồn lực tích lũy vẫn lưu thông lành mạnh.",
    ),
    ThanSatPlainEntry(
        ma="thien_xa",
        ten_classical="Thiên Xá",
        plain_label="Cơ hội làm mới sau va vấp",
        tuong_thien_nhien="Cơn mưa đầu mùa đánh tan lớp bụi khô",
        tuong_doi_song_hien_dai="Quy trình khôi phục giúp bắt đầu lại gọn gàng",
        dieu_tiet="Rút bài học rõ ràng từ sai sót trước khi khởi động lại.",
    ),
    ThanSatPlainEntry(
        ma="thien_la",
        ten_classical="Thiên La",
        plain_label="Cảm giác bó buộc bối cảnh",
        tuong_thien_nhien="Tán dây leo dày che lối mòn trong rừng rậm",
        tuong_doi_song_hien_dai="Vướng mắc thủ tục lặp lại khiến việc chậm nhịp",
        dieu_tiet="Tên cổ chỉ cảm giác rối bước; tháo từng nút nhỏ, không tự gán điềm xấu.",
    ),
    ThanSatPlainEntry(
        ma="dia_vong",
        ten_classical="Địa Võng",
        plain_label="Lưới ràng buộc thực tế",
        tuong_thien_nhien="Rễ bần đan dày dọc bãi bồi ven sông",
        tuong_doi_song_hien_dai="Nhiều đầu việc chồng chéo cần bảng phân ưu tiên",
        dieu_tiet="Tên cổ chỉ thế dễ mắc kẹt thói quen; cắt bớt việc phụ để thông đường.",
    ),
    ThanSatPlainEntry(
        ma="kinh_duong",
        ten_classical="Kình Dương",
        plain_label="Nội lực bùng nhanh",
        tuong_thien_nhien="Dòng nước xiết vượt qua hẻm núi hẹp",
        tuong_doi_song_hien_dai="Động cơ tăng tốc mạnh cần bộ phanh chuẩn xác",
        dieu_tiet="Chốt khoảng nghỉ trước khi tranh luận nóng; tên cổ không phải lời hù dọa.",
    ),
    ThanSatPlainEntry(
        ma="kiep_sat",
        ten_classical="Kiếp Sát",
        plain_label="Áp lực cạnh tranh gấp",
        tuong_thien_nhien="Đợt gió lốc đột ngột quét qua sườn đồi",
        tuong_doi_song_hien_dai="Biến động tiến độ đột xuất đòi hỏi phương án dự phòng",
        dieu_tiet="Tên cổ chỉ nhắc cảnh giác rủi ro vận hành; kiểm kỹ hợp đồng và hạn chót.",
    ),
    ThanSatPlainEntry(
        ma="tai_sat",
        ten_classical="Tai Sát",
        plain_label="Tín hiệu nhắc phòng rủi ro",
        tuong_thien_nhien="Vùng nước xoáy gần trụ cầu khi trời mưa lớn",
        tuong_doi_song_hien_dai="Danh sách kiểm tra an toàn trước khi bấm nút chạy thật",
        dieu_tiet="Tên cổ không đoán trước tai nạn; chỉ nhắc sao lưu và giảm bước liều lĩnh.",
    ),
    ThanSatPlainEntry(
        ma="cau",
        ten_classical="Cấu",
        plain_label="Dễ vướng tranh cãi nhỏ",
        tuong_thien_nhien="Hai cành cây vướng nhau khi gió lộng",
        tuong_doi_song_hien_dai="Hiểu lầm phát sinh từ tin nhắn vội chưa rõ ý",
        dieu_tiet="Tên cổ chỉ nhắc chậm lại khi trao đổi; ghi rõ chốt ý bằng văn bản ngắn.",
    ),
    ThanSatPlainEntry(
        ma="giao",
        ten_classical="Giảo",
        plain_label="Nhịp kéo căng hai chiều",
        tuong_thien_nhien="Hai dòng nước đối chiều giao nhau ở cửa vịnh",
        tuong_doi_song_hien_dai="Xung đột ưu tiên giữa hai bên cùng gấp tiến độ",
        dieu_tiet="Tên cổ chỉ thế kéo co lợi ích; hẹn nói chuyện thẳng theo dữ kiện rõ.",
    ),
    ThanSatPlainEntry(
        ma="co_than",
        ten_classical="Cô Thần",
        plain_label="Xu hướng độc lập cao",
        tuong_thien_nhien="Mỏm đá vươn cao tách khỏi dãy núi chính",
        tuong_doi_song_hien_dai="Thích tự xử lý việc sâu rồi mới mang ra bàn chung",
        dieu_tiet="Tên cổ không phán chuyện cô độc; chủ động giữ vài cuộc hẹn thân thiết đều đặn.",
    ),
    ThanSatPlainEntry(
        ma="qua_tu",
        ten_classical="Quả Tú",
        plain_label="Nhu cầu không gian riêng",
        tuong_thien_nhien="Gốc thông đứng yên trên triền đồi hướng tây",
        tuong_doi_song_hien_dai="Nạp năng lượng tốt hơn trong không gian yên tĩnh",
        dieu_tiet="Tên cổ không đoán chuyện tình cảm; tập diễn đạt sớm khi cần được lắng nghe.",
    ),
    ThanSatPlainEntry(
        ma="vong_than",
        ten_classical="Vong Thần",
        plain_label="Mạnh về tự soi nội tâm",
        tuong_thien_nhien="Làn sương mỏng lướt qua sườn núi trước bình minh",
        tuong_doi_song_hien_dai="Tâm trí dễ nghĩ sâu dẫn tới mệt nếu lặp vòng",
        dieu_tiet="Tên cổ chỉ thế dễ phân tâm suy nghĩ; đưa ý nghĩ ra giấy và chọn một việc cụ thể.",
    ),
    ThanSatPlainEntry(
        ma="nguyen_than",
        ten_classical="Nguyên Thần",
        plain_label="Lệch nhịp kỳ vọng",
        tuong_thien_nhien="Nhịp thủy triều lên xuống lệch pha theo con gió lạ",
        tuong_doi_song_hien_dai="Hai bên cùng cố gắng nhưng khác cách đo kết quả",
        dieu_tiet="Tên cổ chỉ sự vênh nhịp; đồng bộ mục tiêu chung trước khi chia việc.",
    ),
    ThanSatPlainEntry(
        ma="khong_vong",
        ten_classical="Không Vong",
        plain_label="Vùng hụt lực cần kiểm chứng",
        tuong_thien_nhien="Khoảng đất trống thoáng giữa hai rặng tre",
        tuong_doi_song_hien_dai="Kế hoạch còn giả định bỏ ngỏ cần số liệu xác minh",
        dieu_tiet="Tên cổ không mang nghĩa trắng tay; chỉ nhắc đừng dựa hết vào một nguồn duy nhất.",
    ),
    ThanSatPlainEntry(
        ma="thap_ac_dai_bai",
        ten_classical="Thập Ác Đại Bại",
        plain_label="Bài học giữ kỷ luật nguồn lực",
        tuong_thien_nhien="Triền cát dốc dễ xói lở khi mưa xuống đột ngột",
        tuong_doi_song_hien_dai="Cảnh báo quản trị dòng tiền khi tăng trưởng nhanh",
        dieu_tiet="Tên cổ gọi gắt, không đoán thất bại đời người; luôn giữ quỹ dự phòng và sổ chi rõ.",
    ),
    ThanSatPlainEntry(
        ma="dao_hoa",
        ten_classical="Đào Hoa",
        plain_label="Sức hút giao tiếp tự nhiên",
        tuong_thien_nhien="Cành hoa nở sáng góc bờ sông đầu mùa ấm",
        tuong_doi_song_hien_dai="Khả năng kết nối rộng và tạo thiện cảm nhanh",
        dieu_tiet="Đặt ranh giới rõ ràng để giữ sức cho các mối quan hệ ưu tiên.",
    ),
    ThanSatPlainEntry(
        ma="co_loan",
        ten_classical="Cô Loan",
        plain_label="Đề cao tự chủ trong gắn kết",
        tuong_thien_nhien="Đôi cánh chim bay độc lập giữ cự ly thoáng giữa trời",
        tuong_doi_song_hien_dai="Quan hệ bền hơn khi hai bên tôn trọng nhịp riêng nhau",
        dieu_tiet="Tên cổ không phán đổ vỡ; giữ thói quen lắng nghe và chia sẻ việc nhỏ mỗi ngày.",
    ),
    ThanSatPlainEntry(
        ma="am_duong_lech",
        ten_classical="Âm Dương Xô Lệch",
        plain_label="Khác biệt nhịp giữa hai phía",
        tuong_thien_nhien="Sóng triều giao lệch giờ giữa hai nhánh sông",
        tuong_doi_song_hien_dai="Hai phong cách làm việc khác tốc độ trong cùng nhà",
        dieu_tiet="Tên cổ chỉ sự khác nhịp; thống nhất quy ước trao đổi để tránh tích tụ hiểu lầm.",
    ),
    ThanSatPlainEntry(
        ma="tu_phe",
        ten_classical="Tứ Phế",
        plain_label="Thời điểm nền khí mỏng hơn",
        tuong_thien_nhien="Cây cỏ thu nhựa về rễ khi mùa chuyển giao se lạnh",
        tuong_doi_song_hien_dai="Giai đoạn ưu tiên bảo toàn sức lực hơn là bứt tốc",
        dieu_tiet="Tên cổ chỉ nhịp năng lượng giảm, không phải lời phán hỏng bỏ; đi từng bước chắc chắn.",
    ),
)

THAN_SAT_PLAIN_BY_MA: dict[str, ThanSatPlainEntry] = {e.ma: e for e in _ENTRIES}

_LOOKUP_INDEX: dict[str, ThanSatPlainEntry] = {}
for _entry in _ENTRIES:
    _LOOKUP_INDEX[unicodedata.normalize("NFC", _entry.ma).strip().casefold()] = _entry
    _LOOKUP_INDEX[unicodedata.normalize("NFC", _entry.ten_classical).strip().casefold()] = _entry


def than_sat_plain_pair(key_or_name: str | None) -> dict[str, str] | None:
    """Tra cứu giải nghĩa đời thường và cặp hình tượng kép theo mã ``ma`` hoặc tên cổ ``ten``."""
    if not isinstance(key_or_name, str):
        return None
    norm = unicodedata.normalize("NFC", key_or_name).strip().casefold()
    if not norm:
        return None
    entry = _LOOKUP_INDEX.get(norm)
    return asdict(entry) if entry is not None else None


def attach_than_sat_plain(items: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    """Gắn thêm ``plain_vi`` cho danh sách sao Thần Sát mà không làm biến đổi đầu vào."""
    if not isinstance(items, list):
        return []
    out: list[dict[str, Any]] = []
    for item in items:
        if not isinstance(item, dict):
            out.append(item)
            continue
        copy = dict(item)
        plain = than_sat_plain_pair(item.get("ma")) or than_sat_plain_pair(item.get("name"))
        if plain is not None:
            copy["plain_vi"] = plain
        out.append(copy)
    return out


assert set(THAN_SAT_PLAIN_BY_MA.keys()) == set(SO_LUAT.keys()), (
    "THAN_SAT_PLAIN_BY_MA must stay in 1:1 parity with engine.bat_tu.than_sat.SO_LUAT"
)

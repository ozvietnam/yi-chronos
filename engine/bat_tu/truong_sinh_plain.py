"""Giải nghĩa đời thường & Cặp Hình Tượng Kép (Thiên nhiên + Đời sống 2027) cho 12 giai đoạn Vòng Trường Sinh.

Tuân thủ ADR-0052 (đảo ngược mặt tiền sang ngôn ngữ đời thường) và ADR-0054 (Cặp Hình Tượng Kép):
- Không dùng ẩn dụ phong kiến trong lời giải thích.
- Không biến tên cổ (Bệnh, Tử, Mộ, Tuyệt) thành lời đoán tuổi thọ hay chẩn đoán y khoa.
- 0 LLM, 100% tất định, ánh xạ đúng 12 giai đoạn trong ``TRUONG_SINH_PHASES``.
"""

from __future__ import annotations

import unicodedata
from dataclasses import asdict, dataclass
from typing import Any

from .truong_sinh import TRUONG_SINH_PHASES


@dataclass(frozen=True)
class TruongSinhPlainEntry:
    """Một giai đoạn trong 12 nhịp năng lượng Vòng Trường Sinh (Tầng 1 đời thường)."""

    phase_classical: str
    plain_label: str
    cycle_stage: str
    tuong_thien_nhien: str
    tuong_doi_song_hien_dai: str
    meaning_vi: str
    dieu_tiet: str


TRUONG_SINH_PLAIN_BY_PHASE: dict[str, TruongSinhPlainEntry] = {
    "Trường Sinh": TruongSinhPlainEntry(
        phase_classical="Trường Sinh",
        plain_label="Khởi nhịp mới",
        cycle_stage="mở đầu",
        tuong_thien_nhien="Hạt giống vừa nứt vỏ đón nắng sớm",
        tuong_doi_song_hien_dai="Dự án mới khởi chạy còn nhiều năng lượng",
        meaning_vi="Giai đoạn mở nguồn, dễ học nhanh và làm quen môi trường mới.",
        dieu_tiet="Giữ nền móng gọn và tránh đốt sức ngay từ bước xuất phát.",
    ),
    "Mộc Dục": TruongSinhPlainEntry(
        phase_classical="Mộc Dục",
        plain_label="Thử nghiệm và rũ bỏ",
        cycle_stage="mở đầu",
        tuong_thien_nhien="Chồi non đón mưa rào để rửa lớp vỏ cũ",
        tuong_doi_song_hien_dai="Bản nháp đầu tiên đang chỉnh giao diện",
        meaning_vi="Nhịp dao động khi đổi thói quen, vừa háo hức vừa dễ phân tâm.",
        dieu_tiet="Chốt tiêu chí rõ trước khi đổi hướng liên tục.",
    ),
    "Quan Đới": TruongSinhPlainEntry(
        phase_classical="Quan Đới",
        plain_label="Thành hình và vào khuôn",
        cycle_stage="tăng trưởng",
        tuong_thien_nhien="Thân cây non đứng thẳng, tán lá bắt đầu vươn",
        tuong_doi_song_hien_dai="Nhóm vận hành đã có quy trình chuẩn đầu tiên",
        meaning_vi="Năng lượng rõ dần, tự tin hơn với vai trò và trách nhiệm cá nhân.",
        dieu_tiet="Đón nhận phản hồi sớm để tránh cứng nhắc khi mới vào guồng.",
    ),
    "Lâm Quan": TruongSinhPlainEntry(
        phase_classical="Lâm Quan",
        plain_label="Đủ lực gánh việc",
        cycle_stage="tăng trưởng",
        tuong_thien_nhien="Cây trưởng thành bén rễ chắc giữa đất thoáng",
        tuong_doi_song_hien_dai="Dây chuyền chạy ổn định ở công suất chuẩn",
        meaning_vi="Giai đoạn chủ động thực thi, làm việc có nhịp và độ bền tốt.",
        dieu_tiet="Phân bổ đều nguồn lực giữa việc chính và việc bồi dưỡng dài hạn.",
    ),
    "Đế Vượng": TruongSinhPlainEntry(
        phase_classical="Đế Vượng",
        plain_label="Đỉnh sóng năng lượng",
        cycle_stage="đỉnh điểm",
        tuong_thien_nhien="Mặt trời đứng bóng giữa ngày quang",
        tuong_doi_song_hien_dai="Hệ thống chạy hết công suất ở giờ cao điểm",
        meaning_vi="Cường độ tập trung và sức đẩy đạt mức cao trong chu kỳ 12 nhịp.",
        dieu_tiet="Gài sẵn nhịp hạ nhiệt và chia sẻ việc để không quá tải.",
    ),
    "Suy": TruongSinhPlainEntry(
        phase_classical="Suy",
        plain_label="Hạ nhịp sau đỉnh",
        cycle_stage="chuyển giao",
        tuong_thien_nhien="Nắng xế dịu dần về cuối buổi chiều",
        tuong_doi_song_hien_dai="Giai đoạn giảm tải sau một chiến dịch lớn",
        meaning_vi="Nhịp đẩy chậm lại, thuận lợi cho rà soát chất lượng và giữ bền.",
        dieu_tiet="Ưu tiên tối ưu quy trình thay vì mở thêm mặt trận mới.",
    ),
    "Bệnh": TruongSinhPlainEntry(
        phase_classical="Bệnh",
        plain_label="Cần bảo dưỡng nhịp",
        cycle_stage="nghỉ phục hồi",
        tuong_thien_nhien="Đoạn sông chảy chậm qua bãi bồi yên ả",
        tuong_doi_song_hien_dai="Đèn báo nhắc lịch bảo trì định kỳ thiết bị",
        meaning_vi="Tên cổ chỉ giai đoạn năng lượng chùng cần nghỉ ngơi; không phải chẩn đoán y khoa.",
        dieu_tiet="Ngủ đủ, giảm nhiễu thông tin và xem lại chỗ đang rò sức.",
    ),
    "Tử": TruongSinhPlainEntry(
        phase_classical="Tử",
        plain_label="Khép một vòng cũ",
        cycle_stage="lắng tĩnh",
        tuong_thien_nhien="Lá rụng yên mặt đất để giữ ẩm cho mùa sau",
        tuong_doi_song_hien_dai="Đóng sổ một phiên bản cũ để lưu trữ gọn",
        meaning_vi="Tên cổ chỉ lúc khép hẳn một kiểu vận hành cũ; hoàn toàn không nói về tuổi thọ.",
        dieu_tiet="Ghi lại bài học ngắn gọn rồi buông bớt việc đã hết hiệu lực.",
    ),
    "Mộ": TruongSinhPlainEntry(
        phase_classical="Mộ",
        plain_label="Tích lũy vào kho",
        cycle_stage="lắng tĩnh",
        tuong_thien_nhien="Mạch nước đọng sâu trong hồ chứa dưới núi",
        tuong_doi_song_hien_dai="Kho dữ liệu sao lưu an toàn chờ kỳ mới",
        meaning_vi="Năng lượng thu vào trong, hợp lưu giữ kinh nghiệm và chuẩn bị nội lực.",
        dieu_tiet="Giữ thói quen mở cửa trao đổi để không khép kín quá lâu.",
    ),
    "Tuyệt": TruongSinhPlainEntry(
        phase_classical="Tuyệt",
        plain_label="Điểm lặng chuyển pha",
        cycle_stage="chuyển pha",
        tuong_thien_nhien="Khoảng lặng giữa cuối đông và hơi ấm lập xuân",
        tuong_doi_song_hien_dai="Trạng thái tắt máy hoàn toàn trước lần khởi động sạch",
        meaning_vi="Tên cổ chỉ điểm chuyển từ vòng cũ sang khoảng trống mới; không mang nghĩa đứt đoạn đời người.",
        dieu_tiet="Dọn gọn cam kết thừa để chừa chỗ cho thử nghiệm tiếp theo.",
    ),
    "Thai": TruongSinhPlainEntry(
        phase_classical="Thai",
        plain_label="Ủ ý tưởng mới",
        cycle_stage="ươm mầm",
        tuong_thien_nhien="Mầm xanh còn ngủ yên dưới lớp đất ấm",
        tuong_doi_song_hien_dai="Bản phác thảo ý tưởng vừa được lưu trong sổ tay",
        meaning_vi="Tín hiệu hình thành rất sớm, còn nhạy cảm và cần thời gian định hình.",
        dieu_tiet="Nuôi dần bằng bước thử nhỏ thay vì ép ra kết quả ngay.",
    ),
    "Dưỡng": TruongSinhPlainEntry(
        phase_classical="Dưỡng",
        plain_label="Chăm bồi chuẩn bị",
        cycle_stage="ươm mầm",
        tuong_thien_nhien="Cây con trong nhà ươm được che nắng và tưới đều",
        tuong_doi_song_hien_dai="Hệ thống thử nghiệm chạy êm trong môi trường kiểm soát",
        meaning_vi="Nhịp nuôi dưỡng đều đặn trước khi bước lại vào vòng khởi động mới.",
        dieu_tiet="Duy trì kỷ luật nhỏ mỗi ngày để tạo đà bền vững.",
    ),
}

_PLAIN_NORM_INDEX: dict[str, TruongSinhPlainEntry] = {
    unicodedata.normalize("NFC", k).strip().casefold(): v
    for k, v in TRUONG_SINH_PLAIN_BY_PHASE.items()
}


def truong_sinh_plain_pair(phase: str | None) -> dict[str, str] | None:
    """Tra cứu giải nghĩa đời thường và cặp hình tượng kép cho một giai đoạn Trường Sinh."""
    if not isinstance(phase, str):
        return None
    norm = unicodedata.normalize("NFC", phase).strip().casefold()
    if not norm:
        return None
    entry = _PLAIN_NORM_INDEX.get(norm)
    return asdict(entry) if entry is not None else None


def attach_truong_sinh_plain(truong_sinh: dict[str, Any] | None) -> dict[str, Any] | None:
    """Gắn thêm ``plain_vi`` cho từng trụ trong dict ``truong_sinh`` mà không làm biến đổi đầu vào."""
    if not isinstance(truong_sinh, dict):
        return None
    out = dict(truong_sinh)
    pillars = truong_sinh.get("pillars")
    if isinstance(pillars, dict):
        new_pillars: dict[str, Any] = {}
        for pos, info in pillars.items():
            if isinstance(info, dict):
                item = dict(info)
                plain = truong_sinh_plain_pair(info.get("phase"))
                if plain is not None:
                    item["plain_vi"] = plain
                new_pillars[pos] = item
            else:
                new_pillars[pos] = info
        out["pillars"] = new_pillars
    return out

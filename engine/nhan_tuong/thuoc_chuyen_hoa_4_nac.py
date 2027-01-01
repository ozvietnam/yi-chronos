# -*- coding: utf-8 -*-
"""Thước Tự Soi Chuyển Hóa 4 Nấc (Hình → Khí → Thần → Tâm) — Quyết định 0053 Vòng 2.

Thuần xác định, 0-LLM, không lưu trữ hay lộ dữ liệu cá nhân, không dùng thuật ngữ Hán Việt nghề.
Giúp người đọc nhận ra ngay hôm nay mình đang làm trong hay làm mờ nét tính gốc qua 4 nấc tăng dần trọng số:
  1. Dáng vẻ bên ngoài (10%)
  2. Sắc mặt & hơi thở (20%)
  3. Ánh mắt & giọng nói (30%)
  4. Thói quen & lòng thành (40%)
"""
from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any

_ELEMENT_BOTTLENECK_META: dict[str, tuple[str, str]] = {
    "mộc": ("ham tiến nhanh nên dễ căng đầu", "đi từng bước gọn và giãn vai mỗi giờ"),
    "moc": ("ham tiến nhanh nên dễ căng đầu", "đi từng bước gọn và giãn vai mỗi giờ"),
    "wood": ("ham tiến nhanh nên dễ căng đầu", "đi từng bước gọn và giãn vai mỗi giờ"),
    "hỏa": ("giàu nhiệt huyết nên dễ bốc nóng nhanh", "thở chậm trước khi đáp và ngủ sớm hơn"),
    "hoa": ("giàu nhiệt huyết nên dễ bốc nóng nhanh", "thở chậm trước khi đáp và ngủ sớm hơn"),
    "fire": ("giàu nhiệt huyết nên dễ bốc nóng nhanh", "thở chậm trước khi đáp và ngủ sớm hơn"),
    "thổ": ("hay ôm trách nhiệm nên dễ ì nặng người", "sắp xếp việc vừa sức và đi bộ nhẹ mỗi ngày"),
    "tho": ("hay ôm trách nhiệm nên dễ ì nặng người", "sắp xếp việc vừa sức và đi bộ nhẹ mỗi ngày"),
    "earth": ("hay ôm trách nhiệm nên dễ ì nặng người", "sắp xếp việc vừa sức và đi bộ nhẹ mỗi ngày"),
    "kim": ("coi trọng chuẩn mực nên dễ tự gò mình", "buông bớt cầu toàn và thả mềm nét mặt"),
    "metal": ("coi trọng chuẩn mực nên dễ tự gò mình", "buông bớt cầu toàn và thả mềm nét mặt"),
    "thủy": ("nghĩ sâu nhiều nên dễ mệt do lo xa", "giữ ấm cơ thể, ngủ đủ và bớt lướt màn hình tối"),
    "thuy": ("nghĩ sâu nhiều nên dễ mệt do lo xa", "giữ ấm cơ thể, ngủ đủ và bớt lướt màn hình tối"),
    "water": ("nghĩ sâu nhiều nên dễ mệt do lo xa", "giữ ấm cơ thể, ngủ đủ và bớt lướt màn hình tối"),
}

_LEVEL_LABELS: dict[int, str] = {
    0: "Chưa rõ",
    1: "Đang mờ tạm",
    2: "Cân bằng",
    3: "Sáng rõ",
}

_WEIGHTS: dict[str, int] = {
    "hinh": 10,
    "khi": 20,
    "than": 30,
    "tam": 40,
}


def _norm_balance(raw_balance: str | None) -> str:
    txt = str(raw_balance or "").strip().lower().replace("_", " ")
    if txt in {"can boi duong", "boi duong"} or any(k in txt for k in ("nhược", "nhuoc", "yếu", "yeu")):
        return "can_boi_duong"
    if txt in {"can tiet giam", "tiet giam"} or any(k in txt for k in ("vượng", "vuong", "mạnh", "manh", "dư")):
        return "can_tiet_giam"
    if txt in {"can bang", "trung hòa", "trung hoa"} or any(k in txt for k in ("cân bằng", "can bang", "trung hòa", "trung hoa")):
        return "can_bang"
    return ""


_DEFAULT_IMAGERY: dict[str, str] = {
    "thien_nhien_vi": "Mặt nước sáng sớm: chỉ cần yên một chút là nhìn thấu đáy.",
    "doi_song_2027_vi": "Chiếc điện thoại dùng cả ngày: tối nghỉ sạc đủ thì sáng mở mượt.",
    "luc_thuan_vi": "Năng lượng phân bổ đều, đọc tình huống rõ và xử lý gọn.",
    "luc_qua_tai_vi": "Vừa mở nhiều việc vừa thiếu nghỉ khiến máy nóng và phản ứng chậm.",
    "cach_cam_lai_vi": "Tắt bớt một việc phụ, ngủ đúng giờ và giữ hơi thở chậm cuối câu.",
}

_ELEMENT_IMAGERY_PAIRS: dict[tuple[str, str], dict[str, str]] = {
    ("moc", "can_bang"): {
        "thien_nhien_vi": "Cây tre giữa gió mùa: gốc bám chắc mà ngọn biết nghiêng.",
        "doi_song_2027_vi": "Xe đạp điện leo dốc đúng số, giữ đều lực đạp không hụt pin.",
        "luc_thuan_vi": "Tiến đều, linh hoạt xoay hướng mà vẫn giữ vững mục tiêu.",
        "luc_qua_tai_vi": "Gồng thẳng khi gặp cản dễ mỏi cổ vai và căng đầu.",
        "cach_cam_lai_vi": "Chia nhỏ chặng đường và thả lỏng vai mỗi giờ làm việc.",
    },
    ("moc", "can_tiet_giam"): {
        "thien_nhien_vi": "Nhánh non mọc vội gặp gió lớn dễ gãy ngọn.",
        "doi_song_2027_vi": "Trình duyệt mở 40 cửa sổ cùng lúc khiến máy nóng và chậm dần.",
        "luc_thuan_vi": "Nảy ý tưởng nhanh và mở được nhiều hướng mới.",
        "luc_qua_tai_vi": "Ôm quá nhiều đầu việc cùng giờ nên dễ rối và mất kiên nhẫn.",
        "cach_cam_lai_vi": "Đóng bớt các việc chưa gấp, chỉ giữ 2 việc chính xong dứt điểm.",
    },
    ("moc", "can_boi_duong"): {
        "thien_nhien_vi": "Mầm cây trong chậu thiếu nắng mai và nước đều.",
        "doi_song_2027_vi": "Đèn bàn sạc yếu sáng dần, cần cắm nghỉ đúng giờ mới rõ lại.",
        "luc_thuan_vi": "Bền bỉ nuôi ý tưởng tốt nếu được nghỉ ngơi đúng nhịp.",
        "luc_qua_tai_vi": "Thức khuya kéo dài khiến đầu óc nhanh hụt hơi và ngại bắt đầu.",
        "cach_cam_lai_vi": "Ưu tiên giấc ngủ sớm và một buổi đi bộ sáng có ánh nắng dịu.",
    },
    ("hoa", "can_bang"): {
        "thien_nhien_vi": "Ánh nắng sáng dịu qua tán cây, ấm mà không chói.",
        "doi_song_2027_vi": "Hệ thống đèn thông minh tự chỉnh độ sáng êm mắt theo từng giờ.",
        "luc_thuan_vi": "Truyền được nhiệt huyết rõ ràng khiến người đối diện dễ mở lòng.",
        "luc_qua_tai_vi": "Nói nhanh và phản hồi gấp khi lịch họp dày đặc.",
        "cach_cam_lai_vi": "Giữ nhịp nghỉ nhỏ giữa các buổi gặp để ánh nhìn luôn ấm.",
    },
    ("hoa", "can_tiet_giam"): {
        "thien_nhien_vi": "Ngọn lửa gặp gió hanh dễ bùng cháy nhanh rồi tắt sớm.",
        "doi_song_2027_vi": "Bếp từ bật mức tối đa liên tục nên dễ quá nhiệt phải tự ngắt.",
        "luc_thuan_vi": "Quyết liệt, sáng tạo và khởi động việc rất nhanh.",
        "luc_qua_tai_vi": "Dễ nóng vội, chen ngang hoặc hụt sức giữa chừng.",
        "cach_cam_lai_vi": "Đếm chậm ba nhịp thở trước khi trả lời và hạ nhỏ âm lượng giọng.",
    },
    ("hoa", "can_boi_duong"): {
        "thien_nhien_vi": "Than hồng giữa chiều lạnh cần thêm cành khô nhỏ để giữ ấm.",
        "doi_song_2027_vi": "Pin điện thoại còn 15% nên tự bật tiết kiệm điện và cần sạc bù.",
        "luc_thuan_vi": "Giữ nhiệt lâu và sâu khi không bị thúc ép dồn dập.",
        "luc_qua_tai_vi": "Mất ngủ vài đêm khiến giọng nhỏ hơi và sắc mặt thiếu sinh khí.",
        "cach_cam_lai_vi": "Bù giấc ngủ 7–8 giờ và dành 10 phút yên tĩnh không màn hình tối.",
    },
    ("tho", "can_bang"): {
        "thien_nhien_vi": "Khoảng sân bằng phẳng: mưa xuống nước rút đều không úng.",
        "doi_song_2027_vi": "Bàn làm việc gọn gàng mỗi tối giúp sáng hôm sau bắt tay ngay.",
        "luc_thuan_vi": "Vững vàng, đáng tin và làm chỗ dựa ổn định cho tập thể.",
        "luc_qua_tai_vi": "Nhận thêm việc ngoài phần mình vì ngại từ chối.",
        "cach_cam_lai_vi": "Rà lại danh sách việc tuần và đặt ranh giới giờ nghỉ rõ ràng.",
    },
    ("tho", "can_tiet_giam"): {
        "thien_nhien_vi": "Bờ đê gánh quá nhiều phù sa nên dòng nước trôi chậm lại.",
        "doi_song_2027_vi": "Ba lô đi làm chất kín đồ không cần dùng khiến bước đi nặng nề.",
        "luc_thuan_vi": "Chịu trách nhiệm giỏi và giữ nề nếp dài hạn.",
        "luc_qua_tai_vi": "Dễ ì nặng người, khó buông việc đã xong để chuyển nhịp mới.",
        "cach_cam_lai_vi": "Cắt bớt một việc phụ hôm nay và đi bộ nhẹ 15 phút cho thông khí.",
    },
    ("tho", "can_boi_duong"): {
        "thien_nhien_vi": "Luống đất khô mặt cần thêm lớp rơm giữ ẩm từng buổi.",
        "doi_song_2027_vi": "Lịch làm việc dày đặc thiếu khoảng trống nghỉ trưa để nạp sức.",
        "luc_thuan_vi": "Chậm chắc và bền bỉ khi được ăn ngủ điều độ.",
        "luc_qua_tai_vi": "Bỏ bữa hoặc ngồi lì một chỗ làm sắc mặt kém tươi.",
        "cach_cam_lai_vi": "Ăn uống ấm đúng giờ và đứng dậy vươn vai sau mỗi 50 phút.",
    },
    ("kim", "can_bang"): {
        "thien_nhien_vi": "Mặt hồ sáng trong phẳng lặng phản chiếu rõ từng bóng cây.",
        "doi_song_2027_vi": "Đài điều phối lịch trình nhịp nhàng, ít báo động thừa.",
        "luc_thuan_vi": "Tư duy rành mạch, nói ít chữ mà đúng trọng tâm.",
        "luc_qua_tai_vi": "Khó chịu khi người khác làm lệch quy trình quen thuộc.",
        "cach_cam_lai_vi": "Giữ nét mặt mềm và thêm một câu hỏi mở trước khi góp ý.",
    },
    ("kim", "can_tiet_giam"): {
        "thien_nhien_vi": "Sợi dây đàn kéo quá căng dễ bật tiếng gắt khi gảy mạnh.",
        "doi_song_2027_vi": "Bộ lọc nhiễu chỉnh quá chặt khiến giọng nói tự nhiên nghe cứng.",
        "luc_thuan_vi": "Giữ chuẩn mực cao, chính xác và quyết đoán.",
        "luc_qua_tai_vi": "Tự gò ép bản thân quá mức làm ánh mắt lạnh và cơ hàm căng.",
        "cach_cam_lai_vi": "Chấp nhận mức làm tốt 80% cho việc nhỏ và thả mềm khóe miệng.",
    },
    ("kim", "can_boi_duong"): {
        "thien_nhien_vi": "Mũi kéo tốt nhưng lâu chưa mài nên đường cắt không còn ngọt.",
        "doi_song_2027_vi": "Công cụ quen tay cần nghỉ bảo dưỡng định kỳ để chạy êm lại.",
        "luc_thuan_vi": "Rõ ràng và sắc sảo khi có đủ thời gian tĩnh lặng.",
        "luc_qua_tai_vi": "Phân tán vì nhiều thông báo khiến lời nói mất độ chắc.",
        "cach_cam_lai_vi": "Tắt bớt thông báo không gấp và tập đọc chậm một đoạn ngắn.",
    },
    ("thuy", "can_bang"): {
        "thien_nhien_vi": "Dòng suối sâu chảy êm qua sỏi, đục mấy cũng tự lắng trong.",
        "doi_song_2027_vi": "Tàu điện chạy đúng giờ trên đường ray, tăng giảm tốc mượt mà.",
        "luc_thuan_vi": "Đọc sâu vấn đề, thích nghi tốt và giữ được độ lắng trong.",
        "luc_qua_tai_vi": "Dễ suy tư quá khuya khi gặp chuyện chưa có câu trả lời ngay.",
        "cach_cam_lai_vi": "Ghi ý đang nghĩ ra giấy trước giờ ngủ để đầu óc yên xuống.",
    },
    ("thuy", "can_tiet_giam"): {
        "thien_nhien_vi": "Dòng sông lớn chảy qua khe hẹp dễ cuộn xoáy ở hai bờ.",
        "doi_song_2027_vi": "Hộp thư công việc đổ về liên tục làm đầu óc không còn chỗ trống.",
        "luc_thuan_vi": "Quan sát tinh tế, nhìn xa và hiểu nhiều tầng ý.",
        "luc_qua_tai_vi": "Lo xa quá mức khiến mắt mỏi, sắc mặt chùng và giọng hơi nặng.",
        "cach_cam_lai_vi": "Rời màn hình trước giờ ngủ 30 phút và chọn đúng 1 việc làm sáng mai.",
    },
    ("thuy", "can_boi_duong"): {
        "thien_nhien_vi": "Suối nhỏ mùa khô cần gom nước từng mạch ngầm cho trong đều.",
        "doi_song_2027_vi": "Thiết bị bắt sóng yếu cần về gần điểm phát để tín hiệu rõ.",
        "luc_thuan_vi": "Lắng nghe sâu sắc và bền lòng khi được nghỉ đủ.",
        "luc_qua_tai_vi": "Thiếu ấm và thiếu ngủ khiến giọng mỏng, dễ hụt hơi cuối câu.",
        "cach_cam_lai_vi": "Uống nước ấm, ngủ sớm hơn và tập thở bụng chậm 4–4–6 mỗi tối.",
    },
}

_EL_ASCII_MAP: dict[str, str] = {
    "mộc": "moc", "moc": "moc", "wood": "moc",
    "hỏa": "hoa", "hoa": "hoa", "fire": "hoa",
    "thổ": "tho", "tho": "tho", "earth": "tho",
    "kim": "kim", "metal": "kim",
    "thủy": "thuy", "thuy": "thuy", "water": "thuy",
}


def _resolve_imagery(birth_element: str | None, birth_balance: str | None) -> dict[str, str]:
    el_ascii = _EL_ASCII_MAP.get(str(birth_element or "").strip().lower(), "")
    bal = _norm_balance(birth_balance) or "can_bang"
    pair = _ELEMENT_IMAGERY_PAIRS.get((el_ascii, bal))
    return dict(pair if pair is not None else _DEFAULT_IMAGERY)


def _resolve_bottleneck(birth_element: str | None, birth_balance: str | None) -> tuple[str, str]:
    el_key = str(birth_element or "").strip().lower()
    trait, remedy = _ELEMENT_BOTTLENECK_META.get(
        el_key, ("dễ lệch nhịp khi bận rộn kéo dài", "giữ giấc ngủ đều và nói chậm rõ chữ")
    )
    bal = _norm_balance(birth_balance)
    if bal == "can_boi_duong":
        return (f"Dễ cạn sức khi thiếu nghỉ ({trait}).", f"Ưu tiên bồi lại năng lượng: {remedy}.")
    if bal == "can_tiet_giam":
        return (f"Dễ quá tải vì ôm nhiều việc ({trait}).", f"Ưu tiên giảm tải từng nhịp: {remedy}.")
    if bal == "can_bang":
        return (f"Nền gốc khá đều, chỉ lưu ý lúc {trait}.", f"Duy trì đà ổn định: {remedy}.")
    return (f"Lưu ý nhỏ ở nếp sống: {trait}.", f"Gợi ý giữ nhịp sáng: {remedy}.")


def build_thuoc_chuyen_hoa_4_nac(
    profile: Mapping[str, Any] | None = None,
    *,
    birth_element: str | None = None,
    birth_balance: str | None = None,
) -> dict[str, Any]:
    """Dựng Thước Tự Soi Chuyển Hóa 4 Nấc bằng tiếng Việt đời thường, 0 PII, 0 thuật ngữ nghề."""
    p = profile if isinstance(profile, Mapping) else {}
    raw_state = str(p.get("self_reported_state") or "").strip().lower()
    lighting = str(p.get("lighting_quality") or "").strip().lower()
    gaze = str(p.get("gaze_steadiness") or "").strip().lower()
    posture = str(p.get("posture") or "").strip().lower()
    voice = str(p.get("voice_rhythm") or "").strip().lower()
    dist_cm = p.get("capture_distance_cm")
    habit_consistent = bool(p.get("hanh_vi_nhat_quan"))
    self_discipline = bool(p.get("co_ky_luat_chu_mat"))
    palm_concern = bool(p.get("palm_concern"))
    fp_concern = bool(p.get("doi_suy_dien_van_menh"))

    is_bad_light = lighting in {"nguoc_sang", "thieu_sang", "toi", "chay_sang"}
    is_close_shot = (
        isinstance(dist_cm, (int, float))
        and not isinstance(dist_cm, bool)
        and math.isfinite(dist_cm)
        and 0 < dist_cm <= 40
    )
    is_tired = raw_state in {"thieu_ngu", "met_moi", "tired", "sleep_deprived"}
    is_stressed = raw_state in {"cang_thang", "lo_au", "stressed"}
    is_calm = raw_state in {"on_dinh", "tinh_tao", "calm", "steady"}
    is_voice_strained = voice in {"hut_hoi", "gap", "nhanh", "run", "khan_tam_thoi"}

    nut_that_vi, goi_y_goc_vi = _resolve_bottleneck(birth_element, birth_balance)
    hinh_tuong = _resolve_imagery(birth_element, birth_balance)

    # Nấc 1: Dáng vẻ bên ngoài (10%)
    if is_close_shot:
        hinh_score = 1
        hinh_dau_hieu = "Ảnh chụp quá gần dễ làm lệch tỷ lệ gương mặt."
        hinh_chuyen = "Lùi máy xa khoảng một sải tay khi muốn tự soi lại."
    elif posture == "ngay_ngan":
        hinh_score = 3
        hinh_dau_hieu = "Dáng ngồi thẳng, vai mở nên tổng thể đĩnh đạc."
        hinh_chuyen = "Giữ tư thế thoải mái này thay vì gồng cứng cả ngày."
    elif palm_concern or fp_concern:
        hinh_score = 2
        hinh_dau_hieu = "Đường chỉ tay và hoa tay chỉ là hình thái tự nhiên."
        hinh_chuyen = "Gác lo âu về đường nét bẩm sinh để dồn sức cho thói quen."
    else:
        hinh_score = 0
        hinh_dau_hieu = "Chưa ghi tư thế hay khoảng cách chụp hôm nay."
        hinh_chuyen = "Thả lỏng hai vai và ngồi thẳng lưng trong 2 phút."

    # Nấc 2: Sắc mặt & hơi thở (20%)
    if is_tired:
        khi_score = 1
        khi_dau_hieu = "Sắc mặt dễ mệt tạm thời do thiếu ngủ hoặc quá sức."
        khi_chuyen = "Ngủ bù sớm hơn tối nay 30–60 phút để sắc mặt tươi lại."
    elif is_stressed:
        khi_score = 1
        khi_dau_hieu = "Nét mặt và hơi thở dễ căng nhẹ vì áp lực trong ngày."
        khi_chuyen = "Thở ra chậm dài 5 nhịp để hạ căng ở trán và vai."
    elif is_bad_light:
        khi_score = 0
        khi_dau_hieu = "Khung hình lệch sáng nên chưa nhận xét màu da hôm nay."
        khi_chuyen = "Xem lại dưới ánh sáng cửa sổ đều hai bên nếu cần."
    elif is_calm:
        khi_score = 3
        khi_dau_hieu = "Nghỉ ngơi ổn định, sắc mặt thư thái và dễ gần."
        khi_chuyen = "Giữ đều nhịp ngủ này suốt tuần để bồi sáng nét gốc."
    else:
        khi_score = 0
        khi_dau_hieu = "Chưa ghi giấc ngủ hay mức độ thư thái hôm nay."
        khi_chuyen = "Uống một ly nước ấm và nghỉ mắt ngắn giữa buổi."

    # Nấc 3: Ánh mắt & giọng nói (30%)
    if gaze == "vung" and voice == "deu_am":
        than_score = 3
        than_dau_hieu = "Ánh mắt vững đi cùng giọng nói đều, rõ chữ."
        than_chuyen = "Giữ nhịp nói chậm vừa phải này trong các cuộc trao đổi chính."
    elif gaze == "phan_tan" or is_voice_strained:
        than_score = 1
        if voice == "khan_tam_thoi":
            than_dau_hieu = "Giọng đang khàn tạm thời, nên giảm nói để cổ họng dịu."
            than_chuyen = "Uống nước ấm, nói ít lại và nghỉ ngơi trước khi tự đánh giá."
        elif gaze == "phan_tan" and is_voice_strained:
            than_dau_hieu = "Ánh mắt còn phân tán và nhịp giọng hơi gấp hoặc ngắn hơi."
            than_chuyen = "Nhìn xa 20 giây rồi hạ tốc độ nói chậm lại một nhịp."
        elif gaze == "phan_tan":
            than_dau_hieu = "Ánh mắt còn phân tán, dễ mỏi khi nhìn màn hình lâu."
            than_chuyen = "Rời màn hình 5 phút để ánh nhìn lắng và rõ trở lại."
        else:
            than_dau_hieu = "Nhịp giọng hơi gấp hoặc hụt hơi ở cuối câu."
            than_chuyen = "Hít nhẹ trước khi nói và nghỉ 1 nhịp êm cuối mỗi câu."
    elif gaze == "vung" or voice == "deu_am":
        than_score = 2
        than_dau_hieu = (
            "Ánh mắt khá vững và tập trung khi giao tiếp."
            if gaze == "vung"
            else "Giọng nói đều âm, rõ chữ và dễ nghe."
        )
        than_chuyen = "Kết hợp thêm hơi thở chậm để ánh mắt và giọng nói đồng nhịp."
    else:
        than_score = 0
        than_dau_hieu = "Chưa ghi nhận ánh mắt và giọng nói hôm nay."
        than_chuyen = "Thử đọc chậm một câu ngắn để tự nghe độ rõ và êm."

    # Nấc 4: Thói quen & lòng thành (40% — đòn bẩy mạnh nhất)
    if habit_consistent and self_discipline:
        tam_score = 3
        tam_dau_hieu = "Nếp sống đều đặn và giữ lời đang nâng đỡ bạn rõ rệt."
        tam_chuyen = goi_y_goc_vi
    elif habit_consistent or self_discipline:
        tam_score = 2
        tam_dau_hieu = "Đã có một thói quen lành mạnh, chỉ cần giữ đều thêm."
        tam_chuyen = goi_y_goc_vi
    elif is_calm and posture == "ngay_ngan" and (gaze == "vung" or voice == "deu_am"):
        tam_score = 2
        tam_dau_hieu = "Nhịp sinh hoạt hôm nay đang ổn định và đáng duy trì."
        tam_chuyen = goi_y_goc_vi
    elif is_tired or is_stressed:
        tam_score = 1
        tam_dau_hieu = "Hôm nay lịch sống dễ bị xô lệch do mệt hoặc căng thẳng."
        tam_chuyen = "Bỏ bớt 1 việc phụ trong ngày để dành sức cho nghỉ ngơi."
    else:
        tam_score = 0
        tam_dau_hieu = "Chưa có dữ liệu về thói quen đều đặn gần đây."
        tam_chuyen = goi_y_goc_vi

    steps = [
        {
            "ma_nac": "hinh",
            "ten_doi_thuong": "Dáng vẻ bên ngoài",
            "trong_so_pct": _WEIGHTS["hinh"],
            "diem_soi": hinh_score,
            "nhan_muc_vi": _LEVEL_LABELS[hinh_score],
            "dau_hieu_vi": hinh_dau_hieu,
            "chuyen_hoa_vi": hinh_chuyen,
        },
        {
            "ma_nac": "khi",
            "ten_doi_thuong": "Sắc mặt & hơi thở",
            "trong_so_pct": _WEIGHTS["khi"],
            "diem_soi": khi_score,
            "nhan_muc_vi": _LEVEL_LABELS[khi_score],
            "dau_hieu_vi": khi_dau_hieu,
            "chuyen_hoa_vi": khi_chuyen,
        },
        {
            "ma_nac": "than",
            "ten_doi_thuong": "Ánh mắt & giọng nói",
            "trong_so_pct": _WEIGHTS["than"],
            "diem_soi": than_score,
            "nhan_muc_vi": _LEVEL_LABELS[than_score],
            "dau_hieu_vi": than_dau_hieu,
            "chuyen_hoa_vi": than_chuyen,
        },
        {
            "ma_nac": "tam",
            "ten_doi_thuong": "Thói quen & lòng thành",
            "trong_so_pct": _WEIGHTS["tam"],
            "diem_soi": tam_score,
            "nhan_muc_vi": _LEVEL_LABELS[tam_score],
            "dau_hieu_vi": tam_dau_hieu,
            "chuyen_hoa_vi": tam_chuyen,
        },
    ]

    observed = [s for s in steps if s["diem_soi"] > 0]
    if observed:
        w_sum = sum(s["trong_so_pct"] for s in observed)
        weighted_score = round(
            100.0 * sum(s["diem_soi"] * s["trong_so_pct"] for s in observed) / (3.0 * w_sum)
        )
        # Tìm nấc cần chăm trước nhất: điểm thấp nhất, ưu tiên nấc trọng số cao hơn khi hòa
        focus_step = min(observed, key=lambda s: (s["diem_soi"], -s["trong_so_pct"]))
        focus_code = focus_step["ma_nac"]
        if any(s["diem_soi"] == 1 for s in observed) or weighted_score < 55:
            direction = "can_lang_lai"
            conclusion = (
                f"Ưu tiên chăm nấc {focus_step['ten_doi_thuong'].lower()} hôm nay để gánh nặng tạm thời lắng xuống."
            )
        elif len(observed) < 2:
            direction = "lam_trong"
            conclusion = (
                "Mới ghi 1 nấc nên chỉ tham khảo tạm; bổ sung thêm nếp ngủ và giọng nói cho rõ hơn."
            )
        else:
            direction = "lam_trong"
            conclusion = (
                "Các nấc đã ghi đang nâng đỡ nhau khá tốt; giữ đều thói quen nhỏ là nét tính gốc tự sáng."
            )
    else:
        weighted_score = None
        focus_code = "tam"
        direction = "chua_du_dau_hieu"
        conclusion = "Chọn một thói quen nhỏ về ngủ, thở và lời nói để bắt đầu tự soi từ nấc cao nhất."

    return {
        "tieu_de_vi": "Thước tự soi 4 nấc chuyển hóa",
        "nut_that_goc_vi": nut_that_vi,
        "hinh_tuong_de_lien_tuong": hinh_tuong,
        "diem_tong_trong_so": weighted_score,
        "so_nac_da_ghi": len(observed),
        "huong_chuyen_hoa_vi": direction,
        "nac_can_cham_nhat": focus_code,
        "ket_luan_15s_vi": conclusion,
        "nguyen_tac_trong_so_vi": "Thói quen và lòng thành luôn nặng hơn nét mặt hay dáng vẻ bẩm sinh.",
        "bon_nac": steps,
        "an_toan_khong_du_lieu_rieng": True,
    }


__all__ = ["build_thuoc_chuyen_hoa_4_nac"]

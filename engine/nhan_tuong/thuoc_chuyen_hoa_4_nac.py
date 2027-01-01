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
        else:
            direction = "lam_trong"
            conclusion = (
                "Bốn nấc đang nâng đỡ nhau khá tốt; giữ đều thói quen nhỏ là nét tính gốc tự sáng."
            )
    else:
        weighted_score = None
        focus_code = "tam"
        direction = "chua_du_dau_hieu"
        conclusion = "Chọn một thói quen nhỏ về ngủ, thở và lời nói để bắt đầu tự soi từ nấc cao nhất."

    return {
        "tieu_de_vi": "Thước tự soi 4 nấc chuyển hóa",
        "nut_that_goc_vi": nut_that_vi,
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

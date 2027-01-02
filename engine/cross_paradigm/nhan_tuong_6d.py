# -*- coding: utf-8 -*-
"""Đối chiếu Chân Dung 6 Chiều phi định danh × Tử Vi / Bát Tự / Thần Số (decisions/0069).

- Thuần tất định, 0-LLM, 0 ảnh / âm thanh / tọa độ / sinh trắc (`Luật 91/2025/QH15`).
- Khóa trần `65%` cho 4 trụ Nhãn Thần khi `input_mode == "single_image_static"`.
- Kiểm chặt kiểu số (`bool`, `NaN`, `inf`, số nguyên quá lớn gây `OverflowError` -> lỗi 422).
- Văn phong Trung Đạo / tự soi / dưỡng thần phi y tế — cấm từ miệt thị, đoán vận, phán bệnh.
"""
from __future__ import annotations

import math
import re
import unicodedata
from collections.abc import Mapping
from typing import Any, Literal, Optional

from pydantic import BaseModel, ConfigDict, field_validator, model_validator

SINGLE_IMAGE_CONFIDENCE_CAP = 65.0
MULTI_FRAME_CONFIDENCE_CAP = 100.0

CONTROL_CHAR_RE = re.compile(
    r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u200b-\u200f\u202a-\u202e\ufeff]"
)

FORBIDDEN_MEDIA_RE = re.compile(
    r"data:[a-z0-9.+-]+/|;base64,|base64|embedding|landmark|faceprint|voiceprint|minutiae|blob:",
    re.IGNORECASE,
)

FORBIDDEN_TONE_RE = re.compile(
    r"tiểu nhân|hèn hạ|tướng xấu|yểu mệnh|đoán vận|phán bệnh|chẩn đoán(?:\s+bệnh|\s+y\s+khoa|\s+ung\s+thư)?|ung thư|bệnh lý|bệnh nặng|y khoa|tử vong|khám thay bác sĩ|tiên đoán",
    re.IGNORECASE,
)

_PILLAR_META: tuple[tuple[str, str, str], ...] = (
    ("dinh_quang_pct", "dinh_quang", "Định Quang"),
    ("tang_than_pct", "tang_than", "Tàng Thần"),
    ("thanh_minh_pct", "thanh_minh", "Thanh Minh"),
    ("hoa_khi_pct", "hoa_khi", "Hòa Khí"),
)

_PILLAR_CARE_TIPS: dict[str, str] = {
    "dinh_quang": "Dành 5 phút nhìn xa mỗi 45 phút làm việc và giữ nhịp chớp mắt tự nhiên để ánh nhìn lắng sáng.",
    "tang_than": "Ngủ đủ 7–8 giờ và bớt màn hình sáng 30 phút trước giờ nghỉ để giữ nền tập trung sâu.",
    "thanh_minh": "Mở rèm đón sáng dịu buổi sáng, uống nước ấm và thở chậm 4 nhịp trước các trao đổi quan trọng.",
    "hoa_khi": "Thả lỏng cơ hàm, hạ nhẹ vai và dành một khoảng nghỉ êm giữa các phiên làm việc liền mạch.",
}

_BALANCE_GUIDANCE: dict[str, str] = {
    "can_tiet_giam": "ưu tiên làm gọn đầu việc phụ để tránh quá sức",
    "can_boi_duong": "ưu tiên ngủ đủ, bồi sức bền trước khi nhận thêm việc nặng",
    "can_bang": "giữ nhịp sinh hoạt điều độ để duy trì đà ổn định",
}

_ELEMENT_PLAIN: dict[str, str] = {
    "mộc": "nét vươn mở và thích tạo lối mới",
    "hỏa": "nét nhiệt huyết và dễ lan tỏa",
    "thổ": "nét vững vàng và chuộng nền chắc",
    "kim": "nét rành mạch và coi trọng chuẩn mực",
    "thủy": "nét linh hoạt và quan sát sâu",
}


def _validate_pct(val: Any, *, field_name: str) -> Optional[float]:
    if val is None:
        return None
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{field_name} phải là số thực trong khoảng 0..100.")
    try:
        num = float(val)
    except (OverflowError, ValueError, TypeError) as exc:
        raise ValueError(f"{field_name} vượt phạm vi số hợp lệ.") from exc
    if not math.isfinite(num) or num < 0.0 or num > 100.0:
        raise ValueError(f"{field_name} phải nằm trong khoảng 0..100.")
    return round(num, 1)


def _validate_label(val: Any, *, field_name: str, max_len: int) -> Optional[str]:
    if val is None:
        return None
    if not isinstance(val, str):
        raise ValueError(f"{field_name} phải là chuỗi ngắn phi định danh.")
    if CONTROL_CHAR_RE.search(val):
        raise ValueError(f"{field_name} chứa ký tự điều khiển hoặc ký tự ẩn không hợp lệ.")
    nfkc = re.sub(r"\s+", " ", unicodedata.normalize("NFKC", val)).strip()
    if not nfkc:
        return None
    if FORBIDDEN_MEDIA_RE.search(nfkc):
        raise ValueError(f"{field_name} chứa dấu hiệu dữ liệu ảnh, âm thanh hoặc sinh trắc bị chặn.")
    if FORBIDDEN_TONE_RE.search(nfkc):
        raise ValueError(f"{field_name} chứa từ ngữ suy đoán vận mệnh hoặc y khoa không phù hợp.")
    cleaned = re.sub(r"\s+", " ", unicodedata.normalize("NFC", val)).strip()
    if len(cleaned) > max_len:
        raise ValueError(f"{field_name} vượt giới hạn {max_len} ký tự.")
    return cleaned


class NhanThan4dPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dinh_quang_pct: Optional[float] = None
    tang_than_pct: Optional[float] = None
    thanh_minh_pct: Optional[float] = None
    hoa_khi_pct: Optional[float] = None
    input_mode: Literal["single_image_static", "multi_frame_dynamic"] = "single_image_static"

    @field_validator("dinh_quang_pct", "tang_than_pct", "thanh_minh_pct", "hoa_khi_pct", mode="before")
    @classmethod
    def _check_pct(cls, v: Any, info: Any) -> Optional[float]:
        return _validate_pct(v, field_name=info.field_name)

    @model_validator(mode="after")
    def _enforce_static_cap(self) -> "NhanThan4dPayload":
        if self.input_mode == "single_image_static":
            for attr in ("dinh_quang_pct", "tang_than_pct", "thanh_minh_pct", "hoa_khi_pct"):
                cur = getattr(self, attr)
                if cur is not None and cur > SINGLE_IMAGE_CONFIDENCE_CAP:
                    setattr(self, attr, SINGLE_IMAGE_CONFIDENCE_CAP)
        return self

    def has_any_value(self) -> bool:
        return any(
            getattr(self, attr) is not None
            for attr in ("dinh_quang_pct", "tang_than_pct", "thanh_minh_pct", "hoa_khi_pct")
        )


class KhiSacTietKhiPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    an_duong_bright_pct: Optional[float] = None
    solar_term: Optional[str] = None
    rppg_calm_pct: Optional[float] = None

    @field_validator("an_duong_bright_pct", "rppg_calm_pct", mode="before")
    @classmethod
    def _check_pct(cls, v: Any, info: Any) -> Optional[float]:
        return _validate_pct(v, field_name=info.field_name)

    @field_validator("solar_term", mode="before")
    @classmethod
    def _check_term(cls, v: Any) -> Optional[str]:
        return _validate_label(v, field_name="solar_term", max_len=48)

    def has_any_value(self) -> bool:
        return (
            self.an_duong_bright_pct is not None
            or self.solar_term is not None
            or self.rppg_calm_pct is not None
        )


class TayAm3dPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    hand_mode: Optional[str] = None
    finger_ratio_band: Optional[str] = None
    voice_tone_band: Optional[str] = None

    @field_validator("hand_mode", "finger_ratio_band", "voice_tone_band", mode="before")
    @classmethod
    def _check_label(cls, v: Any, info: Any) -> Optional[str]:
        return _validate_label(v, field_name=info.field_name, max_len=48)

    def has_any_value(self) -> bool:
        return any((self.hand_mode, self.finger_ratio_band, self.voice_tone_band))


class NhanTuong6dPayload(BaseModel):
    """Bản tóm tắt 6 chiều phi định danh gửi từ Phòng Tự Soi 3D sang Trang Hội Tụ."""

    model_config = ConfigDict(extra="forbid")

    cot_cach_3d: Optional[str] = None
    nhan_than_4d: Optional[NhanThan4dPayload] = None
    khi_sac_tiet_khi: Optional[KhiSacTietKhiPayload] = None
    tay_am_3d: Optional[TayAm3dPayload] = None
    menh_tuong_anchor: Optional[str] = None
    duong_than_focus: Optional[str] = None

    @field_validator("cot_cach_3d", "menh_tuong_anchor", "duong_than_focus", mode="before")
    @classmethod
    def _check_short_label(cls, v: Any, info: Any) -> Optional[str]:
        return _validate_label(v, field_name=info.field_name, max_len=80)

    @model_validator(mode="after")
    def _sync_static_mode_across_dims(self) -> "NhanTuong6dPayload":
        # Fail-closed: chỉ mở thang 100% và giữ rPPG khi xác nhận rõ đa khung động kèm ít nhất 1 trụ %.
        is_dynamic = (
            self.nhan_than_4d is not None
            and self.nhan_than_4d.input_mode == "multi_frame_dynamic"
            and self.nhan_than_4d.has_any_value()
        )
        if not is_dynamic and self.khi_sac_tiet_khi is not None:
            if (
                self.khi_sac_tiet_khi.an_duong_bright_pct is not None
                and self.khi_sac_tiet_khi.an_duong_bright_pct > SINGLE_IMAGE_CONFIDENCE_CAP
            ):
                self.khi_sac_tiet_khi.an_duong_bright_pct = SINGLE_IMAGE_CONFIDENCE_CAP
            self.khi_sac_tiet_khi.rppg_calm_pct = None
        return self

    def is_empty(self) -> bool:
        return (
            not self.cot_cach_3d
            and not (self.nhan_than_4d and self.nhan_than_4d.has_any_value())
            and not (self.khi_sac_tiet_khi and self.khi_sac_tiet_khi.has_any_value())
            and not (self.tay_am_3d and self.tay_am_3d.has_any_value())
            and not self.menh_tuong_anchor
            and not self.duong_than_focus
        )


def _format_pct_vi(val: float) -> str:
    return f"{int(val)}%" if float(val).is_integer() else f"{val:.1f}%"


def _build_chart_context(
    tu_vi_summary: Optional[Mapping[str, Any]],
    bat_tu_summary: Optional[Mapping[str, Any]],
    than_so_summary: Optional[Mapping[str, Any]],
) -> dict[str, str]:
    tv = tu_vi_summary if isinstance(tu_vi_summary, Mapping) else {}
    bt = bat_tu_summary if isinstance(bat_tu_summary, Mapping) else {}
    ts = than_so_summary if isinstance(than_so_summary, Mapping) else {}

    menh_branch = str(tv.get("menh_branch") or "").strip()
    raw_stars = tv.get("menh_stars")
    stars_list = [str(s).strip() for s in raw_stars if isinstance(s, str) and s.strip()] if isinstance(raw_stars, (list, tuple)) else []
    if menh_branch and stars_list:
        tu_vi_ref = f"Tử Vi cung Mệnh {menh_branch} ({', '.join(stars_list[:2])})"
    elif menh_branch:
        tu_vi_ref = f"Tử Vi cung Mệnh {menh_branch}"
    else:
        tu_vi_ref = "nền Tử Vi"

    dm_raw = str(bt.get("dm_element") or "").strip().lower()
    el_plain = _ELEMENT_PLAIN.get(dm_raw, "")
    bal_raw = str(bt.get("direction") or "").strip()
    bal_plain = _BALANCE_GUIDANCE.get(bal_raw, "giữ nhịp sinh hoạt điều độ")
    if el_plain:
        bat_tu_ref = f"Bát Tự mang {el_plain}, {bal_plain}"
    else:
        bat_tu_ref = f"Bát Tự gợi ý {bal_plain}"

    lp = ts.get("life_path")
    py = ts.get("personal_year")
    lp_valid = isinstance(lp, int) and not isinstance(lp, bool) and lp > 0
    py_valid = isinstance(py, int) and not isinstance(py, bool) and py > 0
    if lp_valid and py_valid:
        than_so_ref = f"Thần Số đường đời {lp} (năm cá nhân {py})"
    elif lp_valid:
        than_so_ref = f"Thần Số đường đời {lp}"
    else:
        than_so_ref = "nhịp Thần Số cá nhân"

    return {
        "tu_vi_ref": tu_vi_ref,
        "bat_tu_ref": bat_tu_ref,
        "than_so_ref": than_so_ref,
        "bal_plain": bal_plain,
        "el_plain": el_plain,
    }


def build_nhan_tuong_6d_synthesis(
    payload: NhanTuong6dPayload | Mapping[str, Any] | None,
    *,
    tu_vi_summary: Optional[Mapping[str, Any]] = None,
    bat_tu_summary: Optional[Mapping[str, Any]] = None,
    than_so_summary: Optional[Mapping[str, Any]] = None,
) -> Optional[dict[str, Any]]:
    """Tổng hợp tất định 6 chiều chân dung 3D ghép với Tử Vi × Bát Tự × Thần Số (0-LLM, 0 ảnh)."""
    if payload is None:
        return None
    model = (
        payload
        if isinstance(payload, NhanTuong6dPayload)
        else NhanTuong6dPayload.model_validate(payload)
    )
    if model.is_empty():
        return None

    ctx = _build_chart_context(tu_vi_summary, bat_tu_summary, than_so_summary)
    dimensions: list[dict[str, Any]] = []
    present_count = 0

    # 1. Cốt Cách 3D × Tử Vi
    if model.cot_cach_3d:
        present_count += 1
        dimensions.append({
            "id": "cot_cach_3d",
            "label_vi": "Cốt Cách 3D",
            "has_signal": True,
            "badge_vi": "Tỷ lệ tham chiếu",
            "reading_vi": model.cot_cach_3d,
            "cross_ref_vi": (
                f"Đối chiếu {ctx['tu_vi_ref']}: dáng khung tổng thể chỉ là lớp nền 10%, "
                "còn tư thế thẳng vai và nếp sống đều mới giúp nét riêng lộ sáng rõ."
            ),
        })
    else:
        dimensions.append({
            "id": "cot_cach_3d",
            "label_vi": "Cốt Cách 3D",
            "has_signal": False,
            "badge_vi": "Chưa ghi nhận",
            "reading_vi": "Chưa có nhãn tỷ lệ cốt cách 3D trong phiên này.",
            "cross_ref_vi": (
                f"Khi bổ sung, phần này sẽ soi song song với {ctx['tu_vi_ref']} theo nguyên tắc dáng vẻ chỉ là nền tham chiếu."
            ),
        })

    # 2. Nhãn Thần 4 Trụ × Bát Tự
    nt4 = model.nhan_than_4d
    pillar_items: list[dict[str, Any]] = []
    lowest_key: Optional[str] = None
    lowest_label: Optional[str] = None
    input_mode: Optional[str] = None
    cap_pct: Optional[int] = None
    if nt4 and nt4.has_any_value():
        present_count += 1
        input_mode = nt4.input_mode
        cap_pct = int(SINGLE_IMAGE_CONFIDENCE_CAP if input_mode == "single_image_static" else MULTI_FRAME_CONFIDENCE_CAP)
        measured_pairs: list[tuple[float, str, str]] = []
        for field_name, short_key, label_vi in _PILLAR_META:
            val = getattr(nt4, field_name)
            if val is not None:
                measured_pairs.append((val, short_key, label_vi))
                pillar_items.append({"key": short_key, "label_vi": label_vi, "pct": val})
        measured_pairs.sort(key=lambda t: (t[0], t[1]))
        lowest_val, lowest_key, lowest_label = measured_pairs[0]
        parts = [f"{it['label_vi']} {_format_pct_vi(it['pct'])}" for it in pillar_items]
        mode_note = (
            "ảnh tĩnh một khung nên đã khóa trần 65%"
            if input_mode == "single_image_static"
            else "chuỗi khung động nên giữ trọn thang 100%"
        )
        dimensions.append({
            "id": "nhan_than_4d",
            "label_vi": "Nhãn Thần 4 Trụ",
            "has_signal": True,
            "badge_vi": f"Khóa trần {cap_pct}%" if input_mode == "single_image_static" else "Đa khung động",
            "reading_vi": f"{' · '.join(parts)} ({mode_note}).",
            "cross_ref_vi": (
                f"Đối chiếu {ctx['bat_tu_ref']}: trụ đang nhẹ nhất là {lowest_label} ({_format_pct_vi(lowest_val)}) — "
                "làm dịu đúng trụ này sẽ giúp ánh nhìn và nhịp phản hồi cân bằng hơn."
            ),
            "pillars": pillar_items,
        })
    else:
        dimensions.append({
            "id": "nhan_than_4d",
            "label_vi": "Nhãn Thần 4 Trụ",
            "has_signal": False,
            "badge_vi": "Chưa ghi nhận",
            "reading_vi": "Chưa có số đo 4 trụ ánh mắt (Định Quang, Tàng Thần, Thanh Minh, Hòa Khí).",
            "cross_ref_vi": (
                f"Khi bổ sung, phần này sẽ ghép trực tiếp với {ctx['bat_tu_ref']} để chọn trụ cần dưỡng trước."
            ),
            "pillars": [],
        })

    # 3. Khí Sắc & Tiết Khí × Bát Tự (phi y tế)
    ks = model.khi_sac_tiet_khi
    effective_mode = nt4.input_mode if (nt4 is not None and nt4.has_any_value()) else None
    is_static_mode = effective_mode != "multi_frame_dynamic"
    mode_reason_vi = (
        "trên ảnh tĩnh một khung"
        if effective_mode == "single_image_static"
        else "khi chưa xác nhận đa khung động"
    )
    if ks and ks.has_any_value():
        present_count += 1
        ks_parts: list[str] = []
        if ks.an_duong_bright_pct is not None:
            ks_parts.append(f"độ sáng ấn đường {_format_pct_vi(ks.an_duong_bright_pct)}")
        if ks.solar_term:
            ks_parts.append(f"tiết khí {ks.solar_term}")
        if ks.rppg_calm_pct is not None:
            ks_parts.append(f"nhịp thư giãn quang học {_format_pct_vi(ks.rppg_calm_pct)} (phi y tế)")
        has_bright = ks.an_duong_bright_pct is not None
        static_rppg_note = ""
        if is_static_mode:
            if has_bright:
                static_rppg_note = f" Đã khóa trần sáng ấn đường 65% và tắt đo nhịp quang học {mode_reason_vi}."
            else:
                static_rppg_note = f" Đã tắt đo nhịp quang học {mode_reason_vi}."
        calm_hint = ""
        if ks.rppg_calm_pct is not None and ks.rppg_calm_pct < 50.0:
            calm_hint = " Nhịp thư giãn đang thấp, nên nghỉ ngắn và thở chậm trước khi làm việc nặng."
        elif ks.rppg_calm_pct is not None and ks.rppg_calm_pct >= 70.0:
            calm_hint = " Nhịp thư giãn đang khá êm, hợp giữ đà làm việc sâu vừa sức."
        dimensions.append({
            "id": "khi_sac_tiet_khi",
            "label_vi": "Khí Sắc & Tiết Khí",
            "has_signal": True,
            "badge_vi": "Phi y tế · Khóa trần 65%" if (is_static_mode and has_bright) else "Phi y tế",
            "reading_vi": f"Ghi nhận {', '.join(ks_parts)}.{static_rppg_note}{calm_hint}",
            "cross_ref_vi": (
                f"Ghép với {ctx['bat_tu_ref']}: sắc diện đổi theo ánh sáng, mùa tiết khí và giấc ngủ nên chỉ dùng làm tín hiệu nhắc nghỉ ngơi."
            ),
        })
    else:
        dimensions.append({
            "id": "khi_sac_tiet_khi",
            "label_vi": "Khí Sắc & Tiết Khí",
            "has_signal": False,
            "badge_vi": "Chưa ghi nhận",
            "reading_vi": (
                f"Đã tắt đo nhịp quang học {mode_reason_vi} (chỉ khả dụng khi quay chuỗi khung động)."
                if is_static_mode and (ks is not None or effective_mode == "single_image_static")
                else "Chưa có ghi nhận độ sáng ấn đường, tiết khí hoặc nhịp thư giãn quang học."
            ),
            "cross_ref_vi": (
                "Dùng ánh sáng cửa sổ tự nhiên khi tự soi lại để đối chiếu nhịp nghỉ theo mùa cùng lá số."
            ),
        })

    # 4. Tay & Thanh Âm 3D × Thần Số
    ta = model.tay_am_3d
    if ta and ta.has_any_value():
        present_count += 1
        ta_parts: list[str] = []
        if ta.hand_mode:
            ta_parts.append(f"dáng tay {ta.hand_mode}")
        if ta.finger_ratio_band:
            ta_parts.append(f"tỷ lệ ngón {ta.finger_ratio_band}")
        if ta.voice_tone_band:
            ta_parts.append(f"giọng nói {ta.voice_tone_band}")
        dimensions.append({
            "id": "tay_am_3d",
            "label_vi": "Tay & Thanh Âm 3D",
            "has_signal": True,
            "badge_vi": "Phi định danh",
            "reading_vi": f"Tín hiệu kênh tay và thanh âm: {', '.join(ta_parts)}.",
            "cross_ref_vi": (
                f"Đối chiếu {ctx['than_so_ref']}: cách dùng tay khi thao tác và nhịp hơi trong giọng phản ánh thói quen biểu đạt thực tế hơn là dấu hiệu cố định."
            ),
        })
    else:
        dimensions.append({
            "id": "tay_am_3d",
            "label_vi": "Tay & Thanh Âm 3D",
            "has_signal": False,
            "badge_vi": "Chưa ghi nhận",
            "reading_vi": "Chưa có nhãn bàn tay 3D hoặc dải âm thanh trong phiên này.",
            "cross_ref_vi": (
                f"Khi bổ sung, phần này sẽ đối chiếu cùng {ctx['than_so_ref']} để gợi ý cách nói rõ và đều hơi hơn."
            ),
        })

    # 5. Neo Mệnh – Tướng (Tử Vi × Bát Tự × Thần Số)
    if model.menh_tuong_anchor:
        present_count += 1
        dimensions.append({
            "id": "menh_tuong_anchor",
            "label_vi": "Neo Mệnh – Tướng",
            "has_signal": True,
            "badge_vi": "Liên môn",
            "reading_vi": model.menh_tuong_anchor,
            "cross_ref_vi": (
                f"Kết nối tam giác {ctx['tu_vi_ref']} · {ctx['bat_tu_ref']} · {ctx['than_so_ref']}: "
                "lấy thói quen thực tế làm trung tâm để dung hòa nét gốc với trạng thái hôm nay."
            ),
        })
    else:
        dimensions.append({
            "id": "menh_tuong_anchor",
            "label_vi": "Neo Mệnh – Tướng",
            "has_signal": False,
            "badge_vi": "Tự động ghép",
            "reading_vi": "Chưa gắn nhãn neo riêng từ Phòng Tự Soi 3D.",
            "cross_ref_vi": (
                f"Tạm lấy trục liên môn {ctx['tu_vi_ref']} · {ctx['bat_tu_ref']} · {ctx['than_so_ref']} làm điểm đối chiếu chung."
            ),
        })

    # 6. Trọng Tâm Dưỡng Thần 7 Ngày
    focus_label = model.duong_than_focus or (f"Bồi trụ {lowest_label}" if lowest_label else "")
    care_tip = _PILLAR_CARE_TIPS.get(
        lowest_key or "",
        "Ngủ đúng giờ, thở chậm 4–6 cuối ngày và giữ tư thế thả lỏng vai suốt 7 ngày tới.",
    )
    if focus_label:
        present_count += 1
        duong_than_7d = f"{focus_label}: {care_tip}"
        dimensions.append({
            "id": "duong_than_focus",
            "label_vi": "Dưỡng Thần 7 Ngày",
            "has_signal": True,
            "badge_vi": "Thực hành nhỏ",
            "reading_vi": focus_label,
            "cross_ref_vi": f"Hướng hành động 7 ngày (phi y tế): {care_tip}",
        })
    else:
        duong_than_7d = care_tip
        dimensions.append({
            "id": "duong_than_focus",
            "label_vi": "Dưỡng Thần 7 Ngày",
            "has_signal": False,
            "badge_vi": "Gợi ý nền",
            "reading_vi": "Chưa chọn trọng tâm dưỡng thần riêng.",
            "cross_ref_vi": f"Gợi ý nhẹ 7 ngày: {care_tip}",
        })

    lead_parts = [f"Đã ghép {present_count}/6 chiều chân dung phi định danh với {ctx['tu_vi_ref']}, {ctx['bat_tu_ref']} và {ctx['than_so_ref']}."]
    if input_mode == "single_image_static":
        lead_parts.append("Vì đầu vào là ảnh tĩnh một khung, 4 trụ Nhãn Thần được khóa trần 65% để tránh suy diễn quá mức.")
    if focus_label:
        lead_parts.append(f"Điểm nên chăm trước trong 7 ngày tới: {focus_label}.")

    return {
        "schema": "nhan-tuong-6d-v1",
        "zero_media": True,
        "zero_llm": True,
        "tieu_de_vi": "Đối Chiếu Chân Dung 6 Chiều × Lá Số",
        "dimensions_count": present_count,
        "input_mode": input_mode,
        "confidence_cap_pct": cap_pct,
        "lowest_pillar_key": lowest_key,
        "lowest_pillar_label_vi": lowest_label,
        "dimensions": dimensions,
        "duong_than_7_ngay_vi": duong_than_7d,
        "tong_hop_6d_vi": " ".join(lead_parts),
        "mien_tru_phi_y_te_vi": "Chỉ phục vụ tự soi và dưỡng thần hằng ngày; không thay thế chẩn đoán y khoa hay khẳng định vận mệnh.",
    }


__all__ = [
    "CONTROL_CHAR_RE",
    "FORBIDDEN_MEDIA_RE",
    "FORBIDDEN_TONE_RE",
    "KhiSacTietKhiPayload",
    "MULTI_FRAME_CONFIDENCE_CAP",
    "NhanThan4dPayload",
    "NhanTuong6dPayload",
    "SINGLE_IMAGE_CONFIDENCE_CAP",
    "TayAm3dPayload",
    "build_nhan_tuong_6d_synthesis",
]

"""Liên Hoa Độn Pháp × Bát Tự đối chiếu chéo (v3-roadmap #12 & #23).

- **#12 (`dai_van_cross`):** đối chiếu hành `TA` của quẻ Liên Hoa với Đại Vận hiện tại & Dụng Thần Bát Tự.
- **#23 (`branch_interactions`):** kiểm tra Xung / Hình / Hại giữa 4 địa chi Bát Tự gốc và ngày–giờ gieo quẻ
  (tái sử dụng nguồn chân lý duy nhất `engine.bat_tu.luu_nien.{LUC_XUNG, LUC_HAI, TAM_HINH_GROUPS, TUONG_HINH, TU_HINH}`).

Thuần tất định, 0 LLM, không đột biến dữ liệu đầu vào, giọng đời thường 2027 (ADR-0052/0054).
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from core.chronos import calculate_chronos_state
from core.doi_gio import norm_iso_z
from engine.bat_tu.constants import (
    BRANCH_ELEMENT,
    ELEMENT_CONTROLS,
    ELEMENT_GENERATES,
    STEM_ELEMENT,
)
from engine.bat_tu.dung_than_plain import dung_than_role_plain_pair
from engine.bat_tu.luu_nien import LUC_HAI, LUC_XUNG, TAM_HINH_GROUPS, TU_HINH, TUONG_HINH
from engine.bat_tu.ngu_hanh_plain import ngu_hanh_plain_pair, ngu_hanh_relation
from engine.bat_tu.than_sat import khong_vong_cua_ngay

from .cast import LienHoaSpread

METHOD_ID = "lien_hoa_bat_tu_cross_v1"
_POS_VI = {"year": "trụ năm", "month": "trụ tháng", "day": "trụ ngày", "hour": "trụ giờ"}


def _norm_el(raw: Any) -> str:
    s = str(raw or "").strip().lower()
    return {"hoả": "hỏa", "thuỷ": "thủy"}.get(s, s)


def _el_relation_vi(src: str, dst: str) -> tuple[str, str]:
    if not src or not dst:
        return "unknown", "Chưa đủ dữ liệu hành để đối chiếu."
    if src == dst:
        return "dong_hanh", f"Đồng hành ({src.title()}–{dst.title()}): dễ cộng hưởng cùng nhịp."
    if ELEMENT_GENERATES.get(src) == dst:
        return "sinh_ra", f"{src.title()} sinh {dst.title()}: mạch hỗ trợ thuận chiều."
    if ELEMENT_GENERATES.get(dst) == src:
        return "duoc_sinh", f"{dst.title()} sinh {src.title()}: được nguồn ngoài nâng đỡ."
    if ELEMENT_CONTROLS.get(src) == dst:
        return "khac_ra", f"{src.title()} chế {dst.title()}: cần cân nhắc sức tiêu hao khi đẩy nhanh."
    if ELEMENT_CONTROLS.get(dst) == src:
        return "bi_khac", f"{dst.title()} chế {src.title()}: có lực cản ngược, nên kiểm chứng kỹ nhịp bước."
    return "unknown", "Chưa đủ dữ liệu hành để đối chiếu."


def _el_rationale_vi(code: str, src: str, dst: str) -> str:
    if not src or not dst or code == "unknown":
        return "Chưa đủ hành Quẻ Chủ hoặc Dụng Thần để giải thích tương tác."
    s_lbl, d_lbl = src.title(), dst.title()
    return {
        "dong_hanh": f"Quẻ Chủ ({s_lbl}) đồng hành Dụng Thần ({d_lbl}) nên nhịp thực thi dễ ăn khớp.",
        "sinh_ra": f"Quẻ Chủ ({s_lbl}) sinh Dụng Thần ({d_lbl}) nên hành động chủ động giúp nuôi mạch cân bằng gốc.",
        "duoc_sinh": f"Dụng Thần ({d_lbl}) sinh Quẻ Chủ ({s_lbl}) nên mạch gốc nâng đỡ trực tiếp cho thế hiện tại.",
        "khac_ra": f"Quẻ Chủ ({s_lbl}) chế Dụng Thần ({d_lbl}) nên đẩy quá nhanh dễ hao hụt yếu tố đang cần bổ.",
        "bi_khac": f"Dụng Thần ({d_lbl}) chế Quẻ Chủ ({s_lbl}) nên có lực hãm tự nhiên để kiểm chứng lại bước đi.",
    }.get(code, "Chưa đủ hành Quẻ Chủ hoặc Dụng Thần để giải thích tương tác.")


def _day_pillar_shift_note(cast_datetime_local: str | None) -> str | None:
    if not cast_datetime_local:
        return None
    try:
        dt = datetime.fromisoformat(norm_iso_z(cast_datetime_local))
    except ValueError:
        return None
    if dt.hour in (23, 0):
        return (
            "Giờ gieo nằm trong khung giờ Tý (23:00–00:59), giáp ranh chuyển ngày — "
            "các trường phái cổ khác nhau ở mốc đổi trụ ngày (23:00 hoặc 00:00), nên đối chiếu cả hai nếu cần."
        )
    return None


def _check_branch_pair(natal_branch: str, cast_branch: str) -> list[str]:
    tags: list[str] = []
    if not natal_branch or not cast_branch:
        return tags
    pair = frozenset((natal_branch, cast_branch))
    if pair in LUC_XUNG:
        tags.append("xung")
    if pair in LUC_HAI:
        tags.append("hai")
    if natal_branch == cast_branch and natal_branch in TU_HINH:
        tags.append("tu_hinh")
    elif pair in TUONG_HINH:
        tags.append("tuong_hinh")
    elif any(len(pair) == 2 and pair <= grp for grp in TAM_HINH_GROUPS):
        tags.append("tam_hinh_cap")
    return tags


def cross_check_lien_hoa_bat_tu(
    spread: LienHoaSpread | dict[str, Any],
    bat_tu_chart: dict[str, Any],
    *,
    cast_datetime_local: str | None = None,
    timezone: str = "Asia/Ho_Chi_Minh",
) -> dict[str, Any]:
    """Đối chiếu quẻ Liên Hoa với Đại Vận / Dụng Thần và chi ngày–giờ so với Bát Tự gốc."""
    sp_dict = spread.to_dict() if hasattr(spread, "to_dict") else dict(spread)
    ta_el = _norm_el(sp_dict.get("ta_reference_element"))

    # ─── #12: Đối chiếu Đại Vận hiện tại & Dụng Thần ─────────────────────────
    dt_obj = bat_tu_chart.get("dung_than") if isinstance(bat_tu_chart.get("dung_than"), dict) else {}
    dt_el = _norm_el(dt_obj.get("dung_than_element"))
    dv_obj = bat_tu_chart.get("dai_van") if isinstance(bat_tu_chart.get("dai_van"), dict) else {}
    cur_dv = dv_obj.get("current_dai_van") if isinstance(dv_obj.get("current_dai_van"), dict) else None

    dt_code, dt_vi = _el_relation_vi(ta_el, dt_el)
    dv_stem_el = (
        _norm_el(cur_dv.get("stem_element") or STEM_ELEMENT.get(str(cur_dv.get("stem") or ""), ""))
        if cur_dv
        else ""
    )
    dv_branch_el = (
        _norm_el(cur_dv.get("branch_element") or BRANCH_ELEMENT.get(str(cur_dv.get("branch") or ""), ""))
        if cur_dv
        else ""
    )
    dv_stem_code, dv_stem_vi = _el_relation_vi(ta_el, dv_stem_el) if cur_dv else ("unknown", "")
    dv_branch_code, dv_branch_vi = _el_relation_vi(ta_el, dv_branch_el) if cur_dv else ("unknown", "")

    dai_van_cross: dict[str, Any] = {
        "ta_element": ta_el or None,
        "ta_plain": ngu_hanh_plain_pair(ta_el) if ta_el else None,
        "dung_than_element": dt_el or None,
        "dung_than_role_plain": dung_than_role_plain_pair("dung"),
        "ta_vs_dung_than": {
            "code": dt_code,
            "summary_vi": dt_vi,
            "rationale_vi": _el_rationale_vi(dt_code, ta_el, dt_el),
            "relation_plain": (
                (ngu_hanh_relation(ta_el, dt_el) or ngu_hanh_relation(dt_el, ta_el))
                if (ta_el and dt_el)
                else None
            ),
        },
        "current_dai_van": (
            {
                "stem": cur_dv.get("stem"),
                "branch": cur_dv.get("branch"),
                "stem_element": dv_stem_el or None,
                "branch_element": dv_branch_el or None,
                "start_age": cur_dv.get("start_age"),
                "end_age": cur_dv.get("end_age"),
                "ta_vs_stem": {"code": dv_stem_code, "summary_vi": dv_stem_vi},
                "ta_vs_branch": {"code": dv_branch_code, "summary_vi": dv_branch_vi},
            }
            if cur_dv
            else None
        ),
    }

    # ─── #23: Kiểm tra Xung / Hình / Hại gốc ↔ ngày–giờ gieo quẻ ────────────
    nh_obj = bat_tu_chart.get("ngu_hanh")
    dma_obj = nh_obj.get("day_master_assessment") if isinstance(nh_obj, dict) else None
    strength = dma_obj.get("strength_tag", "") if isinstance(dma_obj, dict) else ""
    day_master_weak = strength in ("weak", "very_weak")

    interactions: list[dict[str, str]] = []
    cast_pillars: dict[str, str] | None = None
    khong_vong: dict[str, Any] | None = None
    if cast_datetime_local:
        cs = calculate_chronos_state(cast_datetime_local, timezone)
        cast_day_parts = cs.ganzhi.day.split()
        cast_day_branch = cast_day_parts[-1]
        cast_hour_branch = cs.ganzhi.hour.split()[-1]
        cast_pillars = {"day_branch": cast_day_branch, "hour_branch": cast_hour_branch}
        if len(cast_day_parts) == 2:
            void_pair = khong_vong_cua_ngay(cast_day_parts[0], cast_day_parts[1])
            in_void = cast_hour_branch in void_pair
            khong_vong = {
                "void_branches": list(void_pair),
                "hour_branch": cast_hour_branch,
                "hour_in_void": in_void,
                "note_vi": (
                    f"Giờ gieo {cast_hour_branch} rơi vào Không Vong của ngày ({void_pair[0]}, {void_pair[1]}) — "
                    "nên kiểm chứng thêm dữ kiện trước khi chốt quyết định."
                    if in_void
                    else f"Không Vong của ngày ở ({void_pair[0]}, {void_pair[1]}); giờ gieo {cast_hour_branch} không vướng Không Vong."
                ),
            }

        pillars = (
            (bat_tu_chart.get("tu_tru") or {}).get("pillars", {})
            if isinstance(bat_tu_chart.get("tu_tru"), dict)
            else {}
        )
        for pos in ("year", "month", "day", "hour"):
            nb = str((pillars.get(pos) or {}).get("branch") or "")
            for c_label, cb in (("ngày gieo", cast_day_branch), ("giờ gieo", cast_hour_branch)):
                for tag in _check_branch_pair(nb, cb):
                    interactions.append(
                        {
                            "natal_position": pos,
                            "natal_position_vi": _POS_VI[pos],
                            "natal_branch": nb,
                            "cast_position": c_label,
                            "cast_branch": cb,
                            "kind": tag,
                        }
                    )

    caution_vi = ""
    if interactions and day_master_weak:
        caution_vi = (
            "Nhật chủ đang thiên nhẹ và thời điểm gieo có cặp Xung/Hình/Hại với lá gốc — "
            "nên giảm tốc, kiểm tra dữ kiện hai lần trước khi chốt việc lớn."
        )
    elif interactions:
        caution_vi = (
            "Có lực Xung/Hình/Hại giữa lá gốc và ngày–giờ gieo — lưu ý đối thoại rõ và chừa khoảng dự phòng."
        )
    elif cast_pillars is not None:
        caution_vi = "Chi ngày–giờ gieo không tạo cặp Xung/Hình/Hại trực diện với bốn trụ gốc."

    return {
        "method_id": METHOD_ID,
        "dai_van_cross": dai_van_cross,
        "branch_interactions": {
            "cast_pillars": cast_pillars,
            "khong_vong": khong_vong,
            "day_pillar_shift_note": _day_pillar_shift_note(cast_datetime_local),
            "day_master_strength": strength or None,
            "day_master_weak": day_master_weak,
            "count": len(interactions),
            "items": interactions,
            "caution_vi": caution_vi,
        },
        "framing_note_vi": (
            "Đối chiếu chéo Liên Hoa × Bát Tự để tham khảo nhịp phối hợp — không dự đoán cứng kết quả."
        ),
    }

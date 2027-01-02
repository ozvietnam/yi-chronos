"""Top-level Lục Hào casting orchestrator."""

from __future__ import annotations

from hashlib import sha256
from typing import Any

from core.chronos import calculate_chronos_state
from core.hexagram import apply_moving_lines, get_hexagram_by_binary

from .casting import (
    InteractionSignal,
    _extract_stem_branch,
    _line_from_coin_sum,
    _sha256_coin_face,
)
from .constants import (
    BRANCH_ELEMENT,
    CLASH_BRANCH,
    TIMING_FUNNEL_MATRIX_V2,
    six_beasts_for_day_stem,
    void_branches_for_day_pillar,
)
from .jingfang import build_jingfang_scaffold
from .mai_hoa_env import _mai_hoa_environment
from .relations import (
    _detect_hidden_line_candidates,
    _impact_label,
    _select_dung_than_line,
)
from .ruler_profile import _build_ruler_profile
from .than_sat import compute_than_sat
from .timing import (
    _estimate_by_maihoa_formula,
    _pace_bucket,
    calculate_timing,
)


def cast_luc_hao(
    *,
    datetime_local: str | None,
    timezone: str,
    question_text: str,
    interaction: InteractionSignal,
) -> dict[str, Any]:
    chronos = calculate_chronos_state(datetime_local, timezone)
    mai_hoa_env = _mai_hoa_environment(chronos)
    day_stem, day_branch = _extract_stem_branch(chronos.ganzhi.day)
    month_stem, month_branch = _extract_stem_branch(chronos.ganzhi.month)
    if not day_stem:
        day_stem = "Giáp"
    if not day_branch:
        day_branch = "Tý"
    if not month_branch:
        month_branch = "Tý"
    seed_material = (
        f"{chronos.timestamp_utc}|{question_text}|{interaction.hold_duration_ms}|"
        f"{interaction.move_event_count}|{interaction.path_length_px:.2f}|{interaction.release_timestamp_ms}"
    )
    seed = int.from_bytes(sha256(seed_material.encode("utf-8")).digest()[:4], "big")

    lines = []
    line_bits_bottom_up = []
    moving_lines = []
    for line_pos in range(1, 7):
        total = 0
        coin_values = []
        for coin_idx in range(3):
            coin_value = _sha256_coin_face(seed_material, line_pos, coin_idx)
            total += coin_value
            coin_values.append(coin_value)
        decoded = _line_from_coin_sum(total)
        line_bits_bottom_up.append("1" if decoded["polarity"] == "yang" else "0")
        if decoded["moving"]:
            moving_lines.append(line_pos)
        lines.append(
            {
                "line_position": line_pos,
                "coin_values": coin_values,
                "coin_sum": total,
                "symbol": decoded["symbol"],
                "symbol_han": decoded["symbol_han"],
                "polarity": decoded["polarity"],
                "moving": decoded["moving"],
            }
        )

    binary = "".join(line_bits_bottom_up[::-1])
    transformed_binary = apply_moving_lines(binary, moving_lines)
    primary_hex = get_hexagram_by_binary(binary)
    transformed_hex = get_hexagram_by_binary(transformed_binary)

    # Kinh Phòng cổ pháp (Hỏa Châu Lâm, Tăng San Bốc Dịch, Bốc Phệ Chính Tông):
    # Quẻ Chánh lấy hành Bản Cung của chính nó; Quẻ Biến giữ Nạp Giáp riêng
    # nhưng định Lục Thân theo Ngũ Hành Bản Cung của Quẻ Chánh.
    primary_jingfang = build_jingfang_scaffold(binary, king_wen_index=primary_hex.king_wen_index)
    transformed_jingfang = build_jingfang_scaffold(
        transformed_binary,
        king_wen_index=transformed_hex.king_wen_index,
        reference_palace_element=primary_jingfang.palace_element,
    )

    luc_thu_list = six_beasts_for_day_stem(day_stem)
    for idx, line in enumerate(lines):
        jf_line = primary_jingfang.najia_per_yao[line["line_position"] - 1]
        line["stem"] = jf_line["stem"]
        line["branch"] = jf_line["branch"]
        line["element"] = jf_line["element"]
        line["luc_than"] = jf_line["luc_than"]
        line["luc_thu"] = luc_thu_list[idx] if luc_thu_list else None

    the_line = primary_jingfang.shih_yao_position
    ung_line = primary_jingfang.ying_yao_position
    the_info = next(line for line in lines if line["line_position"] == the_line)
    ung_info = next(line for line in lines if line["line_position"] == ung_line)

    tuan_khong_set = void_branches_for_day_pillar(day_stem, day_branch)
    for line in lines:
        line["is_tuan_khong"] = line["branch"] in tuan_khong_set
        line["is_month_break"] = CLASH_BRANCH.get(line["branch"]) == month_branch
        line["is_day_break"] = CLASH_BRANCH.get(line["branch"]) == day_branch

    moving_impact = []
    for line in lines:
        if not line["moving"]:
            continue
        impact = _impact_label(the_info["element"], line["element"])
        if line["is_tuan_khong"] or line["is_month_break"] or line["is_day_break"]:
            impact = f"{impact} nhưng lực suy (không/phá)"
        moving_impact.append(
            {
                "line_position": line["line_position"],
                "impact": impact,
                "luc_than": line["luc_than"],
            }
        )

    caution_count = sum(
        "cảnh giác" in item["impact"] or "suy" in item["impact"] for item in moving_impact
    )
    support_count = sum(
        "thuận" in item["impact"] or "chủ động" in item["impact"] for item in moving_impact
    )
    if support_count > caution_count:
        verdict = "Có cửa thuận, nên hành động có kế hoạch."
        verdict_tag = "favorable"
    elif caution_count > support_count:
        verdict = "Thế yếu hoặc bị cản, nên giảm rủi ro trước khi tiến."
        verdict_tag = "caution"
    else:
        verdict = "Trạng thái cân bằng, nên theo dõi thêm tín hiệu mới."
        verdict_tag = "neutral"

    # Mix with Mai Hoa environmental flow for multi-layer energy judgement.
    relation_tag = mai_hoa_env["relation_tag"]
    if relation_tag in {"supportive", "controlling"} and verdict_tag == "caution":
        energy_flow = "Nội lực yếu nhưng môi trường đang trợ, nên tiến chậm mà chắc."
    elif relation_tag in {"pressure", "draining"} and verdict_tag == "favorable":
        energy_flow = "Nghiệm ngắn hạn thuận nhưng môi trường hao lực, cần giữ biên an toàn."
    elif relation_tag in {"pressure", "draining"} and verdict_tag == "caution":
        energy_flow = "Cả môi trường và chi tiết đều nghịch, ưu tiên phòng thủ."
    elif relation_tag in {"supportive", "controlling"} and verdict_tag == "favorable":
        energy_flow = "Dòng năng lượng đồng pha, khả năng thành sự cao."
    else:
        energy_flow = "Dòng năng lượng trung tính, nên chờ thêm tín hiệu xác nhận."

    dung_than_line = _select_dung_than_line(lines, question_text)
    pace_bucket = _pace_bucket(mai_hoa_env)
    mai_hoa_total = _estimate_by_maihoa_formula(mai_hoa_env)
    timing_prediction = calculate_timing(
        dung_than_chi=dung_than_line["branch"],
        current_date_chi=day_branch,
        is_moving=bool(dung_than_line["moving"]),
        is_tuan_khong=bool(dung_than_line["is_tuan_khong"]),
        is_month_break=bool(dung_than_line["is_month_break"]),
        is_day_break=bool(dung_than_line["is_day_break"]),
        pace_bucket=pace_bucket,
        mai_hoa_total=mai_hoa_total,
        current_local_datetime=chronos.local_datetime,
    )
    hidden_line_candidates = _detect_hidden_line_candidates(lines, dung_than_line)
    ruler_profile = _build_ruler_profile(
        question_text=question_text,
        moving_lines=moving_lines,
        moving_line_analysis=moving_impact,
        mai_hoa_environment=mai_hoa_env,
        timing_prediction=timing_prediction,
        verdict_tag=verdict_tag,
        primary_hex_name=primary_hex.name_vi,
        transformed_hex_name=transformed_hex.name_vi,
    )

    return {
        "question_text": question_text,
        "seed": seed,
        "primary_hexagram": {
            "name_vi": primary_hex.name_vi,
            "binary": binary,
            "king_wen_index": primary_hex.king_wen_index,
        },
        "transformed_hexagram": {
            "name_vi": transformed_hex.name_vi,
            "binary": transformed_binary,
            "king_wen_index": transformed_hex.king_wen_index,
        },
        "moving_lines": moving_lines,
        "the_line": the_line,
        "ung_line": ung_line,
        "the_info": {"line_position": the_line, "branch": the_info["branch"], "element": the_info["element"]},
        "ung_info": {"line_position": ung_line, "branch": ung_info["branch"], "element": ung_info["element"]},
        "calendar_checks": {
            "day_ganzhi": chronos.ganzhi.day,
            "month_ganzhi": chronos.ganzhi.month,
            "day_stem": day_stem,
            "day_branch": day_branch,
            "month_branch": month_branch,
            "tuan_khong_branches": list(tuan_khong_set),
        },
        "lines": lines,
        "luc_thu": list(luc_thu_list),
        # Thần sát theo can/chi ngày gieo (bảng tra cổ truyền Tăng San Bốc Dịch / Bốc Phệ Chính Tông / Hỏa Châu Lâm)
        "than_sat": compute_than_sat(day_stem, day_branch, lines),
        "moving_line_analysis": moving_impact,
        "dung_than": {
            "line_position": dung_than_line["line_position"],
            "branch": dung_than_line["branch"],
            "element": dung_than_line["element"],
            "luc_than": dung_than_line["luc_than"],
            "moving": dung_than_line["moving"],
            "is_tuan_khong": dung_than_line["is_tuan_khong"],
            "is_month_break": dung_than_line["is_month_break"],
            "is_day_break": dung_than_line["is_day_break"],
        },
        "timing_prediction": timing_prediction,
        "hidden_line_candidates": hidden_line_candidates,
        "jingfang_scaffold": primary_jingfang.to_dict(),
        "transformed_jingfang_scaffold": transformed_jingfang.to_dict(),
        "timing_funnel_matrix": list(TIMING_FUNNEL_MATRIX_V2),
        "verdict": {"tag": verdict_tag, "text": verdict},
        "mai_hoa_environment": mai_hoa_env,
        "energy_flow_summary": energy_flow,
        "ruler_profile": ruler_profile,
    }

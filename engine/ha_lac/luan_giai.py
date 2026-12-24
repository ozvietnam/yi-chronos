"""Bát Tự Hà Lạc — luận giải tổng hợp (synthesizer).

Paradigm (Iron Rule #4+6): Hà Lạc KHÔNG dự đoán "anh sẽ giàu". Hà Lạc đọc
**cấu trúc 2 quẻ + 12 hào trajectory** → giúp tri mệnh, biết mình ở giai đoạn nào
trong tổng thể 84-90 năm cuộc đời.

Nguồn: Xuân Cang, «Tám chữ Hà Lạc và quỹ đạo đời người», tr. 29–40 (sách soạn theo Học Năng, 1974).

Algorithm:
1. Tiên thiên quái → đọc nghĩa quẻ + nguyên đường (cốt mệnh)
2. Hậu thiên quái → đọc nghĩa quẻ + nguyên đường (vận dụng)
3. So sánh Tiên ↔ Hậu (sinh/khắc/trùng lặp → narrative)
4. 12 hào trajectory → highlight giai đoạn nguyên đường
5. Current stage (theo current_age) → đang ở giai đoạn nào
6. Cross-ref với Kinh Dịch (2 quẻ thuộc 64 quẻ classical)
7. Bổ Hướng cho giai đoạn hiện tại
"""

from __future__ import annotations

# Trigram → element mapping (cho so sánh Tiên-Hậu sinh/khắc)
TRIGRAM_TO_ELEMENT: dict[str, str] = {
    "Càn":  "kim",
    "Đoài": "kim",
    "Ly":   "hỏa",
    "Chấn": "mộc",
    "Tốn":  "mộc",
    "Khảm": "thủy",
    "Cấn":  "thổ",
    "Khôn": "thổ",
}

# Element relations
ELEMENT_GENERATES = {
    "mộc": "hỏa", "hỏa": "thổ", "thổ": "kim", "kim": "thủy", "thủy": "mộc",
}
ELEMENT_CONTROLS = {
    "mộc": "thổ", "thổ": "thủy", "thủy": "hỏa", "hỏa": "kim", "kim": "mộc",
}

# Tên mỗi chặng chỉ nói thứ tự của nó. Bản cũ gắn cho từng chặng một nội dung đời sống («tuổi lập thân»,
# «đỉnh cao sự nghiệp»…) giống nhau cho mọi lá và không có trong sách; đã bỏ (ADR-0037).
TIEN_PHASE_LABELS = {k: f"Đại vận thứ {k} của tiền vận" for k in range(1, 7)}
HAU_PHASE_LABELS = {k: f"Đại vận thứ {k} của hậu vận" for k in range(1, 7)}

LOI_DAI_VAN = "Mỗi hào là một đại vận. Sáu đại vận Tiên thiên là Tiền vận, sáu đại vận Hậu thiên là Hậu vận."
LOI_NGUYEN_DUONG = "Hào Nguyên đường Tiên thiên là đại vận đầu tiên của Tiền vận và của cả cuộc đời."
TRANG_DAI_VAN = 39


METHOD_ID = "bat_tu_ha_lac_luan_giai_v1"
SOURCE_REF = "Xuân Cang, «Tám chữ Hà Lạc và quỹ đạo đời người», tr. 29–40."


def _compose_overview(ha_lac_state: dict, address: str = "bạn") -> str:
    """Lead paragraph paradigm. `address` = đại từ xưng hô (mặc định trung tính 'bạn'
    cho mọi user; trang founder có thể truyền 'Anh')."""
    tien = ha_lac_state["tien_thien_quai"]
    hau = ha_lac_state["hau_thien_quai"]
    span = ha_lac_state["lifespan_span"]
    return (
        f"**Quẻ Tiên thiên** của {address} là {tien['name_vi']} (quẻ {tien['king_wen_index']}, "
        f"{tien['upper_trigram']} trên, {tien['lower_trigram']} dưới), ứng với tiền vận. "
        f"**Quẻ Hậu thiên** là {hau['name_vi']} (quẻ {hau['king_wen_index']}, "
        f"{hau['upper_trigram']} trên, {hau['lower_trigram']} dưới), ứng với hậu vận. "
        f"Mười hai hào của hai quẻ là **mười hai đại vận**, cộng {span['total_years']} năm "
        f"(hào dương 9 năm, hào âm 6 năm; Xuân Cang, «Tám chữ Hà Lạc», tr. 39)."
    )


def _luan_quai(quai: dict, role: str, phase_labels: dict[int, str]) -> dict:
    """Luận 1 quẻ (Tiên hoặc Hậu) — meaning + nguyên đường role."""
    nd_line = quai["nguyen_duong_line"]
    nd_phase = phase_labels[1]                          # nguyên đường luôn mở đầu nửa đời ấy
    return {
        "role": role,
        "name_vi": quai["name_vi"],
        "king_wen": quai["king_wen_index"],
        "upper_trigram": quai["upper_trigram"],
        "lower_trigram": quai["lower_trigram"],
        "upper_element": TRIGRAM_TO_ELEMENT[quai["upper_trigram"]],
        "lower_element": TRIGRAM_TO_ELEMENT[quai["lower_trigram"]],
        "nguyen_duong_line": nd_line,
        "nguyen_duong_phase": nd_phase,
        "narrative": (
            f"{role}: **{quai['name_vi']}** (quẻ {quai['king_wen_index']}, "
            f"{quai['upper_trigram']} trên, {quai['lower_trigram']} dưới). "
            f"Hào nguyên đường là **hào {nd_line}**, đại vận mở đầu."
        ),
    }


def _compare_tien_hau(tien: dict, hau: dict) -> dict:
    """So sánh Tiên ↔ Hậu: sinh/khắc/trùng lặp + ngũ hành thượng quái."""
    tien_upper_el = TRIGRAM_TO_ELEMENT[tien["upper_trigram"]]
    hau_upper_el = TRIGRAM_TO_ELEMENT[hau["upper_trigram"]]
    if tien["king_wen_index"] == hau["king_wen_index"]:
        return {
            "pattern": "trùng lặp",
            "narrative": (
                f"Tiên thiên = Hậu thiên = **{tien['name_vi']}** — "
                f"hai quẻ trùng nhau."
            ),
        }
    if tien_upper_el == hau_upper_el:
        pattern = "tỷ hòa"
        rel = f"Cả hai thượng quái cùng hành {tien_upper_el.title()} ."
    elif ELEMENT_GENERATES[tien_upper_el] == hau_upper_el:
        pattern = "Tiên sinh Hậu"
        rel = (
            f"Thượng quái Tiên ({tien_upper_el.title()}) → sinh Hậu ({hau_upper_el.title()}) → "
            f"theo vòng tương sinh."
        )
    elif ELEMENT_GENERATES[hau_upper_el] == tien_upper_el:
        pattern = "Hậu sinh Tiên (nghịch)"
        rel = (
            f"Thượng quái Hậu ({hau_upper_el.title()}) → sinh Tiên ({tien_upper_el.title()}) → "
            f"theo vòng tương sinh."
        )
    elif ELEMENT_CONTROLS[tien_upper_el] == hau_upper_el:
        pattern = "Tiên khắc Hậu"
        rel = (
            f"Thượng quái Tiên ({tien_upper_el.title()}) khắc Hậu ({hau_upper_el.title()}) → "
            f"theo vòng tương khắc."
        )
    elif ELEMENT_CONTROLS[hau_upper_el] == tien_upper_el:
        pattern = "Hậu khắc Tiên"
        rel = (
            f"Thượng quái Hậu ({hau_upper_el.title()}) khắc Tiên ({tien_upper_el.title()}) → "
            f"theo vòng tương khắc."
        )
    else:
        pattern = "trung tính"
        rel = (
            f"Thượng quái Tiên ({tien_upper_el.title()}) ↔ Hậu ({hau_upper_el.title()}) "
            f"không tương tác trực tiếp ngũ hành."
        )
    return {
        "pattern": pattern,
        "tien_upper_el": tien_upper_el,
        "hau_upper_el": hau_upper_el,
        "narrative": rel,
    }


from .van_nam import van_nam_dang_di as _van_nam_dang_di  # noqa: E402


def _find_current_stage(trajectory: list[dict], current_age: int) -> dict | None:
    """Tìm stage hiện tại theo tuổi."""
    if current_age is None:
        return None
    for st in trajectory:
        if st["age_start"] <= current_age <= st["age_end"]:
            return st
    return None


def _luan_trajectory(ha_lac_state: dict, current_age: int | None, address: str = "bạn") -> dict:
    """Luận giải 12 hào trajectory."""
    traj = ha_lac_state["decade_trajectory"]
    nd_tien_line = ha_lac_state["tien_thien_quai"]["nguyen_duong_line"]
    nd_hau_line = ha_lac_state["hau_thien_quai"]["nguyen_duong_line"]
    current = _find_current_stage(traj, current_age)

    # Add phase_label to each stage
    stages_enriched = []
    for st in traj:
        is_tien = st["hexagram"] == "tien"
        phase_labels = TIEN_PHASE_LABELS if is_tien else HAU_PHASE_LABELS
        stages_enriched.append({
            **st,
            "phase_label": phase_labels.get((st["stage_index"] - 1) % 6 + 1, ""),   # theo THỨ TỰ chặng, không theo số hào
            "is_current": (current is not None and st["stage_index"] == current["stage_index"]),
        })
    if current:
        cur_label_set = TIEN_PHASE_LABELS if current["hexagram"] == "tien" else HAU_PHASE_LABELS
        current_phase_label = cur_label_set.get((current["stage_index"] - 1) % 6 + 1, "")
        current_narrative = (
            f"Tuổi {current_age} (tuổi ta, năm sinh tính là một tuổi): {address} đang ở "
            f"**đại vận thứ {current['stage_index']} trong 12**, "
            f"hào {current['line_position']} của quẻ {'Tiên thiên' if current['hexagram'] == 'tien' else 'Hậu thiên'} "
            f"({'hào dương, 9 năm' if current['polarity'] == 'yang' else 'hào âm, 6 năm'}), "
            f"tuổi {current['age_start']}–{current['age_end']}"
            + (". Đây là hào nguyên đường." if current["is_nguyen_duong"] else ".")
        )
    else:
        current_narrative = (
            f"Tuổi {current_age} chưa vào quỹ đạo 12 hào (dưới 1) "
            "hoặc đã qua hết (hết mười hai chặng)."
            if current_age is not None else
            "Không biết current_age — chỉ hiển thị toàn quỹ đạo."
        )

    return {
        "stages": stages_enriched,
        "current": current,
        "current_narrative": current_narrative,
        "van_nam": _van_nam_dang_di(current, current_age),
        "nguyen_duong_tien": nd_tien_line,
        "nguyen_duong_hau": nd_hau_line,
        "summary_narrative": (
            f"Mười hai đại vận cộng {ha_lac_state['lifespan_span']['total_years']} năm. "
            f"Tiền vận khởi từ hào nguyên đường Tiên thiên (hào {nd_tien_line}); "
            f"hậu vận khởi từ hào nguyên đường Hậu thiên (hào {nd_hau_line})."
        ),
    }


def _bo_huong_for_stage(current_stage: dict | None, comparison: dict, address: str = "bạn") -> str:
    """Đại vận đang đi, kèm câu sách về đại vận (Xuân Cang, «Tám chữ Hà Lạc», tr. 39). Không khuyên, không đoán."""
    if not current_stage:
        return f"Chưa xác định được đại vận đang đi. Sách: «{LOI_DAI_VAN}» (tr. {TRANG_DAI_VAN})"
    que = "Tiên thiên" if current_stage["hexagram"] == "tien" else "Hậu thiên"
    cau = (
        f"Đang đi đại vận hào {current_stage['line_position']} của quẻ {que}, "
        f"tuổi {current_stage['age_start']}–{current_stage['age_end']}."
    )
    if current_stage.get("is_nguyen_duong") and current_stage["hexagram"] == "tien":
        return f"{cau} Đây là hào nguyên đường. Sách: «{LOI_NGUYEN_DUONG}» (tr. {TRANG_DAI_VAN})"
    return f"{cau} Sách: «{LOI_DAI_VAN}» (tr. {TRANG_DAI_VAN})"


def compose_ha_lac_luan_giai(ha_lac_state: dict, current_age: int | None = None,
                             address: str = "bạn") -> dict:
    """Synthesize Bát Tự Hà Lạc analysis with paradigm-aligned narrative.

    Args:
        ha_lac_state: Output of `cast_ha_lac(...)`.
        current_age: Optional. Used to identify current stage in trajectory.
        address: Đại từ xưng hô user (mặc định trung tính 'bạn' — đúng cho mọi giới
            & tuổi trên surface đa-user như Chân Dung / API. Trang founder có thể
            truyền 'Anh'. Bug 2026-06-26: trước đây hardcode 'Anh' → gọi bé gái 16t
            là 'Anh' trên trang Chân Dung.)

    Returns:
        Structured dict for API + UI.
    """
    if "tien_thien_quai" not in ha_lac_state:
        raise ValueError("ha_lac_state must contain 'tien_thien_quai' key")

    tien_luan = _luan_quai(
        ha_lac_state["tien_thien_quai"], "Quẻ Tiên thiên (tiền vận)", TIEN_PHASE_LABELS
    )
    hau_luan = _luan_quai(
        ha_lac_state["hau_thien_quai"], "Quẻ Hậu thiên (hậu vận)", HAU_PHASE_LABELS
    )
    comparison = _compare_tien_hau(
        ha_lac_state["tien_thien_quai"], ha_lac_state["hau_thien_quai"]
    )
    trajectory_luan = _luan_trajectory(ha_lac_state, current_age, address)
    bo_huong = _bo_huong_for_stage(trajectory_luan.get("current"), comparison, address)

    return {
        "method_id": METHOD_ID,
        "source_ref": SOURCE_REF,
        "paradigm_guard": (
            "Hà Lạc không đoán năm nào xảy ra việc gì. Mục này chỉ bày cấu trúc: hai quẻ Kinh Dịch "
            "(Tiên thiên, Hậu thiên) và mười hai đại vận, lập theo phép của sách «Tám chữ Hà Lạc» (Xuân Cang, tr. 29–40)."
        ),
        "overview": _compose_overview(ha_lac_state, address),
        "tien_thien_luan": tien_luan,
        "hau_thien_luan": hau_luan,
        "comparison": comparison,
        "trajectory_luan": trajectory_luan,
        "bo_huong_stage": bo_huong,
        "lifespan": ha_lac_state["lifespan_span"],
        "notes": ha_lac_state.get("notes", []),
        "closing": (
            f"Sách: «{LOI_DAI_VAN}» Hào dương là đại vận chín năm, hào âm là đại vận sáu năm "
            f"(Xuân Cang, «Tám chữ Hà Lạc», tr. {TRANG_DAI_VAN}). Lời từng quẻ, từng hào xem ở Kinh Dịch."
        ),
    }

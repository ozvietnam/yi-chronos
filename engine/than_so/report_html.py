"""HTML → PDF qua WeasyPrint (fallback caller dùng fpdf2 nếu thiếu deps).

Báo cáo lấy dữ liệu trực tiếp từ từng lá số / cặp lá số (chữ cái tên, tần suất
1–9, mặt phẳng, cầu nối, tổ hợp chéo giữa các trục số, đỉnh vận, thử thách,
hành trình chữ theo tuổi, phép cộng kiểm chứng) để mỗi PDF phản ánh cấu trúc
riêng của đúng hồ sơ thay vì khung câu mẫu lặp lại.
"""
from __future__ import annotations

from datetime import datetime
from html import escape
from typing import Any

from .compatibility import lookup_pair, root_digit
from .core_numbers import reduce_number
from .interpretation import describe_number
from .public_clean import (
    format_relationship_type_vi,
    sanitize_than_so_obj,
    sanitize_than_so_text,
)

_VOWELS = frozenset("AEIOU")

_DIGIT_MOTIF: dict[int, str] = {
    1: "mở lối",
    2: "nối nhịp",
    3: "biểu đạt",
    4: "dựng khung",
    5: "linh hoạt",
    6: "chăm bồi",
    7: "chiêm nghiệm",
    8: "quản trị",
    9: "khép vòng",
    11: "trực giác",
    22: "kiến tạo",
    33: "nâng đỡ",
}

_YEAR_MOTIF: dict[int, str] = {
    1: "khởi mạch mới",
    2: "nuôi liên kết",
    3: "mở tiếng nói",
    4: "củng cố nền",
    5: "đổi nhịp có phanh",
    6: "giữ trách nhiệm nhà/đội",
    7: "soi sâu nội tại",
    8: "chốt quả thực tế",
    9: "buông và hoàn tất",
}

_LETTER_HINT: dict[int, str] = {
    1: "ra đòn sớm, ưa tự quyết",
    2: "chờ tín hiệu, trọng hài hòa",
    3: "bắt chuyện nhanh, giàu liên tưởng",
    4: "kiểm quy trình, ưa chắc chắn",
    5: "đổi góc nhanh, chuộng trải nghiệm",
    6: "để ý người quanh, nặng nghĩa vụ",
    7: "soi dữ kiện, cần khoảng tĩnh",
    8: "cân hiệu quả, hướng kết quả",
    9: "nhìn bức tranh rộng, dễ bao dung",
}

_FAMILY_LABEL: dict[int, str] = {
    1: "1–4",
    4: "1–4",
    2: "2–7",
    7: "2–7",
    3: "3–6–9",
    6: "3–6–9",
    9: "3–6–9",
    5: "5–8",
    8: "5–8",
}

_CHALLENGE_FOCUS: dict[int, str] = {
    0: "mở đa góc, tránh chủ quan vì thiếu lực cản rõ",
    1: "rèn tự đứng mà không biến thành khép kín",
    2: "đặt ranh giới mềm khi nhạy với phản ứng người khác",
    3: "chốt một đầu ra cụ thể thay vì dàn nhiều ý",
    4: "giữ kỷ luật linh hoạt, đừng khóa cứng phương án",
    5: "giữ điểm neo trước khi đổi hướng",
    6: "phân rõ việc mình và việc người để đỡ ôm đồm",
    7: "nói ra suy nghĩ thay vì im lặng tự suy",
    8: "cân thước đo tiền/quyền với sự công bằng",
}

_PINNACLE_FOCUS: dict[int, str] = {
    1: "tự chủ đề xuất và đứng tên quyết định",
    2: "kiên nhẫn phối hợp và lắng nghe tiểu tiết",
    3: "đưa ý tưởng ra công chúng qua ngôn từ/tác phẩm",
    4: "thiết lập quy trình, tích lũy nền dài hơi",
    5: "mở biên giới học hỏi, thích nghi môi trường mới",
    6: "gánh vai trò chăm lo, dẫn dắt đội hoặc gia đình",
    7: "nghiên cứu sâu, tách khỏi ồn ào để lọc bản chất",
    8: "điều phối nguồn lực và chịu trách nhiệm kết quả lớn",
    9: "phụng sự rộng, đóng gọn chu kỳ cũ trước khi mở mới",
    11: "lọc trực giác bằng dữ kiện thực tế",
    22: "biến bản thiết kế rộng thành cấu trúc vận hành được",
    33: "nâng đỡ tập thể mà vẫn giữ ranh giới sức mình",
}

_MONTH_NOTE: dict[int, str] = {
    1: "khởi sự gọn",
    2: "trao đổi chậm",
    3: "chia sẻ ý",
    4: "rà sổ sách",
    5: "thử nghiệm nhỏ",
    6: "chăm người thân",
    7: "đọc và ghi chép",
    8: "chốt hạng mục",
    9: "dọn việc tồn",
}

_CORE_LABELS: tuple[tuple[str, str], ...] = (
    ("life_path", "Đường Đời"),
    ("expression", "Sứ Mệnh"),
    ("soul_urge", "Linh Hồn"),
    ("personality", "Nhân Cách"),
    ("birthday", "Ngày Sinh"),
    ("maturity", "Trưởng Thành"),
)


def _e(text: Any) -> str:
    return escape(sanitize_than_so_text(str(text or "")), quote=True)


def _clean(text: Any) -> str:
    return sanitize_than_so_text(str(text or ""))


def _motif(n: int | None) -> str:
    if n is None:
        return "—"
    return _DIGIT_MOTIF.get(int(n)) or _DIGIT_MOTIF.get(reduce_number(int(n), keep_master=False), "cân nhịp")


def _short_arch(n: int) -> str:
    d = describe_number(n)
    arch = _clean(d.get("archetype_vi") or f"Số {n}")
    return arch.split("(")[0].strip()


def _kw_str(n: int, limit: int = 3) -> str:
    kws = [str(k).strip() for k in (describe_number(n).get("keywords") or []) if str(k).strip()]
    return ", ".join(kws[:limit])


def _relation_tag(a: int, b: int) -> str:
    ra, rb = root_digit(a), root_digit(b)
    if a == b:
        return f"đồng tần {a}↔{b}"
    if ra == rb:
        return f"cùng gốc {ra} ({a}↔{b}, có biên độ số chủ)"
    fa, fb = _FAMILY_LABEL.get(ra, ""), _FAMILY_LABEL.get(rb, "")
    diff = abs(ra - rb)
    if fa and fa == fb:
        return f"cùng họ {fa}, lệch {diff} bậc"
    if diff <= 2:
        return f"sát nhịp, lệch {diff} bậc"
    if diff <= 4:
        return f"bổ trợ góc nhìn, lệch {diff} bậc"
    return f"đối cực rõ, lệch {diff} bậc"


def _safe_int(val: Any, default: int | None = None) -> int | None:
    if isinstance(val, bool) or val is None:
        return default
    try:
        return int(val)
    except (TypeError, ValueError):
        return default


def _is_vowel_item(item: dict) -> bool:
    if "is_vowel" in item:
        return bool(item.get("is_vowel"))
    return str(item.get("letter") or "").upper() in _VOWELS


def _short_date_dm(iso_date: str) -> str:
    raw = str(iso_date or "")
    parts = raw.split("-")
    if len(parts) == 3:
        day = _safe_int(parts[2])
        month = _safe_int(parts[1])
        if day is not None and month is not None:
            return f"{day:02d}/{month:02d}"
    return raw


def _split_part_letters(breakdown: list[dict]) -> tuple[list[str], list[str], list[str]]:
    all_pairs: list[str] = []
    vowels: list[str] = []
    consonants: list[str] = []
    for item in breakdown:
        ltr = str(item.get("letter") or "").upper()
        val = item.get("value")
        if not ltr:
            continue
        all_pairs.append(f"{ltr}={val}")
        if _is_vowel_item(item):
            vowels.append(f"{ltr}({val})")
        else:
            consonants.append(f"{ltr}({val})")
    return all_pairs, vowels, consonants


def _group_breakdown_by_part(name_norm: str, breakdown: list[dict]) -> list[tuple[str, list[dict]]]:
    parts = [p for p in str(name_norm or "").split() if p]
    grouped: list[tuple[str, list[dict]]] = []
    idx = 0
    for part in parts:
        chunk: list[dict] = []
        for _ in part:
            if idx < len(breakdown):
                chunk.append(breakdown[idx])
                idx += 1
        grouped.append((part, chunk))
    if idx < len(breakdown):
        grouped.append(("KHÁC", breakdown[idx:]))
    return grouped


def _bridge_reading(label_pair: str, a: int, b: int, val: int) -> str:
    if val == 0:
        return f"{label_pair} lệch 0 ({a}↔{b}): đồng nhịp — giữ thêm góc phản biện để tránh một chiều."
    return (
        f"{label_pair} từ {a} sang {b} qua cầu {val} ({_motif(val)}): "
        f"nối chất {_motif(a)} với {_motif(b)} bằng thao tác {_LETTER_HINT.get(reduce_number(val, keep_master=False), 'quan sát đều')}."
    )


def _core_role_blocks(chart: dict) -> list[dict[str, str]]:
    """Tạo 6 khối đọc gắn trực tiếp vào công thức gốc, chữ cái và tương tác chéo của lá số."""
    inp = chart.get("input") or {}
    name_raw = _clean(inp.get("name_raw") or "Hồ sơ")
    name_norm = str(inp.get("name_normalized") or "")
    core = chart.get("core") or {}
    cy = chart.get("cycles") or {}
    deep_core = (chart.get("deep_reading") or {}).get("core") or {}
    age = cy.get("age")
    breakdown = core.get("breakdown") or []

    lp = _safe_int((core.get("life_path") or {}).get("value"), 0) or 0
    ex = _safe_int((core.get("expression") or {}).get("value"), 0) or 0
    su = _safe_int((core.get("soul_urge") or {}).get("value"), 0) or 0
    pe = _safe_int((core.get("personality") or {}).get("value"), 0) or 0
    bd = _safe_int((core.get("birthday") or {}).get("value"), 0) or 0
    ma = _safe_int((core.get("maturity") or {}).get("value"), 0) or 0

    lp_comp = (core.get("life_path") or {}).get("components") or {}
    lp_raw = (core.get("life_path") or {}).get("raw")
    ex_parts = (core.get("expression") or {}).get("parts") or []
    ex_part_txt = " + ".join(f"{p.get('part')}({p.get('reduced')})" for p in ex_parts) or name_norm
    _, vowel_tokens, cons_tokens = _split_part_letters(breakdown)

    bdate_parts = str(inp.get("birth_date") or "").split("-")
    day_parsed = _safe_int(bdate_parts[2]) if len(bdate_parts) == 3 else None
    day_raw = day_parsed if day_parsed is not None else bd

    def _kd_suffix(key: str) -> str:
        kd = (core.get(key) or {}).get("karmic_debt")
        if not kd:
            return ""
        k_node = (deep_core.get(key) or {}).get("karmic") or {}
        plain = _clean(k_node.get("plain_vi") or "")
        return f" Kèm bài học {kd}: {plain}" if plain else f" Kèm dấu bài học {kd}."

    def _desc(val: int) -> dict:
        return describe_number(val)

    def _gap_line(val: int, contrast_txt: str) -> str:
        sh = _clean(_desc(val).get("shadow") or "").rstrip(".")
        return f"{sh} ({contrast_txt})." if sh else contrast_txt

    def _imp_line(val: int, key: str, anchor: str) -> str:
        k_node = (deep_core.get(key) or {}).get("karmic") or {}
        if k_node.get("practice_vi"):
            return f"{_clean(k_node['practice_vi'])} (neo: {anchor})."
        pr = _clean(_desc(val).get("practice_vi") or "")
        if pr:
            pr = pr.removeprefix("Tuần này:").strip()
            return f"{anchor} (trong tuần): {pr}"
        return f"{anchor}: rèn trục {_motif(val)} trong 7 ngày."

    # 1. Đường Đời
    lp_d = _desc(lp)
    blocks: list[dict[str, str]] = [
        {
            "title": f"Đường Đời {lp} — {_clean(lp_d.get('archetype_vi'))}",
            "read": (
                f"Ngày {lp_comp.get('day')} + tháng {lp_comp.get('month')} + năm {lp_comp.get('year')} "
                f"= {lp_raw} → {lp} ({_kw_str(lp)}). "
                f"Ở {name_raw}, trục dài hạn ({_motif(lp)}) gặp Sứ Mệnh {ex} ({_motif(ex)}): "
                f"{_relation_tag(lp, ex)}. {_clean(lp_d.get('strengths'))}{_kd_suffix('life_path')}"
            ),
            "gap": _gap_line(lp, f"so với Sứ Mệnh {ex}, coi chừng nghiêng hẳn về {_motif(lp)} mà bỏ {_motif(ex)}"),
            "improve": _imp_line(lp, "life_path", f"Trục {lp}×{ex}"),
        },
        # 2. Sứ Mệnh
        {
            "title": f"Sứ Mệnh {ex} — {_clean(_desc(ex).get('archetype_vi'))}",
            "read": (
                f"Cộng {len(ex_parts)} phần tên ({ex_part_txt}) cho ra {ex} ({_kw_str(ex)}). "
                f"Biểu đạt ngoài mang chất {_motif(ex)}, đứng cạnh Đường Đời {lp} ({_short_arch(lp)}) "
                f"ở thế {_relation_tag(ex, lp)}. {_clean(_desc(ex).get('strengths'))}{_kd_suffix('expression')}"
            ),
            "gap": _gap_line(ex, f"cách xuất hiện ({ex}) có thể lấn nhịp đích đến dài ({lp})"),
            "improve": _imp_line(ex, "expression", f"Tên {name_norm}→{ex}"),
        },
        # 3. Linh Hồn
        {
            "title": f"Linh Hồn {su} — {_clean(_desc(su).get('archetype_vi'))}",
            "read": (
                f"Từ {len(vowel_tokens)} nguyên âm [{', '.join(vowel_tokens[:10]) or '—'}] ra {su} ({_kw_str(su)}). "
                f"Động cơ kín ({_motif(su)}) đối chiếu lớp vỏ Nhân Cách {pe} ({_motif(pe)}): "
                f"{_relation_tag(su, pe)}.{_kd_suffix('soul_urge')}"
            ),
            "gap": _gap_line(su, f"nhu cầu {su} bên trong dễ lệch khỏi vẻ ngoài {pe}"),
            "improve": _imp_line(su, "soul_urge", f"Nội lực {su}↔{pe}"),
        },
        # 4. Nhân Cách
        {
            "title": f"Nhân Cách {pe} — {_clean(_desc(pe).get('archetype_vi'))}",
            "read": (
                f"Từ {len(cons_tokens)} phụ âm [{', '.join(cons_tokens[:12]) or '—'}] ra {pe} ({_kw_str(pe)}). "
                f"Người mới gặp thấy khí {_short_arch(pe)} trước khi chạm tới Linh Hồn {su} ({_short_arch(su)}); "
                f"chênh {abs(root_digit(pe) - root_digit(su))} bậc gốc.{_kd_suffix('personality')}"
            ),
            "gap": _gap_line(pe, f"phòng thủ bằng vỏ {pe} khiến nhu cầu {su} khó được nghe"),
            "improve": _imp_line(pe, "personality", f"Giao diện {pe}"),
        },
    ]

    # 5. Ngày Sinh (giữ song song Cheiro 1926 nếu có, không rò tác giả hiện đại)
    bd_deep = deep_core.get("birthday") or {}
    cheiro_b = bd_deep.get("cheiro_birth") or {}
    if cheiro_b:
        ch_part = (
            f"Góc Cheiro (1926) gắn hành tinh {cheiro_b.get('planet_vi')}: "
            f"{_clean(cheiro_b.get('archetype_vi'))}. "
        )
    else:
        ch_part = ""
    bd_read = (
        f"Ngày {day_raw} rút về {bd} ({_kw_str(bd)}). {ch_part}"
        f"Đặt cạnh Sứ Mệnh {ex}: {_relation_tag(bd, ex)}.{_kd_suffix('birthday')}"
    )
    blocks.append(
        {
            "title": f"Ngày Sinh {bd} (ngày {day_raw}) — {_short_arch(bd)}",
            "read": bd_read,
            "gap": _gap_line(bd, f"dễ bỏ quên tài lẻ ngày {day_raw} ({bd}) khi mải chạy theo {lp}"),
            "improve": _imp_line(bd, "birthday", f"Ngày {day_raw}→{bd}"),
        }
    )

    # 6. Trưởng Thành
    ma_raw = (core.get("maturity") or {}).get("raw")
    age_note = ""
    if isinstance(age, int):
        if age < 35:
            age_note = f"Ở tuổi {age}, còn khoảng {35 - age} năm nữa mới vào ngưỡng rõ (35+)."
        else:
            age_note = f"Ở tuổi {age}, trục hội tụ này đang mở dần từ cột mốc ~35 tuổi."
    blocks.append(
        {
            "title": f"Trưởng Thành {ma} — {_clean(_desc(ma).get('archetype_vi'))}",
            "read": (
                f"Hội tụ Đường Đời {lp} + Sứ Mệnh {ex} = {ma_raw} → {ma} ({_kw_str(ma)}). "
                f"{age_note} Khí đích hướng về {_motif(ma)} ({_clean(_desc(ma).get('strengths'))})."
                f"{_kd_suffix('maturity')}"
            ),
            "gap": _gap_line(ma, f"vội ép mình mang màu {ma} khi nền {lp} và {ex} chưa khớp"),
            "improve": _imp_line(ma, "maturity", f"Đích {lp}+{ex}={ma}"),
        }
    )
    return blocks


def build_chart_sections(chart: dict) -> dict[str, Any]:
    """Chuẩn bị toàn bộ khối dữ liệu cá nhân hóa cho cả HTML/WeasyPrint và fpdf2."""
    chart = sanitize_than_so_obj(chart)
    inp = chart.get("input") or {}
    core = chart.get("core") or {}
    ext = chart.get("extended") or {}
    cy = chart.get("cycles") or {}
    deep = chart.get("deep_reading") or {}
    audit = chart.get("method_audit") or {}
    layers = deep.get("layers") or {}

    name_raw = _clean(inp.get("name_raw") or "")
    name_norm = str(inp.get("name_normalized") or "")
    birth_date = str(inp.get("birth_date") or "")
    age = cy.get("age")
    target_year = (cy.get("personal_year") or {}).get("target_year") or datetime.now().year

    lp = _safe_int((core.get("life_path") or {}).get("value"), 0) or 0
    ex = _safe_int((core.get("expression") or {}).get("value"), 0) or 0
    su = _safe_int((core.get("soul_urge") or {}).get("value"), 0) or 0
    pe = _safe_int((core.get("personality") or {}).get("value"), 0) or 0
    bd = _safe_int((core.get("birthday") or {}).get("value"), 0) or 0
    ma = _safe_int((core.get("maturity") or {}).get("value"), 0) or 0

    masters = [
        lbl for key, lbl in _CORE_LABELS if (_safe_int((core.get(key) or {}).get("value"), 0) or 0) in (11, 22, 33)
    ]
    kds = [
        f"{lbl} ({(core.get(key) or {}).get('karmic_debt')})"
        for key, lbl in _CORE_LABELS
        if (core.get(key) or {}).get("karmic_debt")
    ]
    sig_line = (
        f"{name_raw} · Đường Đời {lp} ({_motif(lp)}) · Sứ Mệnh {ex} ({_motif(ex)}) · "
        f"Linh Hồn {su} · Nhân Cách {pe} · Ngày Sinh {bd} · Trưởng Thành {ma}"
    )
    if masters:
        sig_line += f" · Số Chủ tại {', '.join(masters)}"
    if kds:
        sig_line += f" · Bài học kèm tại {', '.join(kds)}"

    # Core table rows with exact arithmetic origin
    core_rows: list[tuple[str, str, str, str]] = []
    lp_comp = (core.get("life_path") or {}).get("components") or {}
    ex_parts = (core.get("expression") or {}).get("parts") or []
    def _fmt_formula(lhs: str, raw: Any, val: int) -> str:
        if raw is None:
            return str(val)
        return f"{lhs}={raw}" if str(raw) == str(val) else f"{lhs}={raw}→{val}"

    su_raw = (core.get("soul_urge") or {}).get("raw")
    pe_raw = (core.get("personality") or {}).get("raw")
    bday_tail = birth_date.split("-")[-1] if birth_date else ""
    bday_raw_int = _safe_int(bday_tail)
    if bday_raw_int is not None:
        bd_formula = str(bday_raw_int) if bday_raw_int == bd else f"{bday_raw_int}→{bd}"
    elif bday_tail:
        bd_formula = f"{bday_tail}→{bd}"
    else:
        bd_formula = str(bd)

    formulas = {
        "life_path": _fmt_formula(
            f"{lp_comp.get('day')}+{lp_comp.get('month')}+{lp_comp.get('year')}",
            (core.get("life_path") or {}).get("raw"),
            lp,
        ),
        "expression": _fmt_formula(
            "+".join(str(p.get("reduced")) for p in ex_parts),
            (core.get("expression") or {}).get("raw"),
            ex,
        )
        if ex_parts
        else str(ex),
        "soul_urge": (
            str(su) if su_raw is None or str(su_raw) == str(su) else f"{su_raw}→{su}"
        ),
        "personality": (
            str(pe) if pe_raw is None or str(pe_raw) == str(pe) else f"{pe_raw}→{pe}"
        ),
        "birthday": bd_formula,
        "maturity": _fmt_formula(f"{lp}+{ex}", (core.get("maturity") or {}).get("raw"), ma),
    }
    for key, label in _CORE_LABELS:
        node = core.get(key) or {}
        kd = f" (kèm {node['karmic_debt']})" if node.get("karmic_debt") else ""
        arch = ((chart.get("reading") or {}).get("core") or {}).get(key, {}).get("archetype_vi", "")
        core_rows.append((label, f"{node.get('value')}{kd}", formulas.get(key, ""), _clean(arch)))

    # Name breakdown by part
    breakdown = core.get("breakdown") or []
    grouped = _group_breakdown_by_part(name_norm, breakdown)
    name_part_lines: list[str] = []
    for part, chunk in grouped:
        raw_sum = sum(_safe_int(c.get("value"), 0) or 0 for c in chunk)
        red = reduce_number(raw_sum, keep_master=True) if raw_sum else 0
        pairs = " ".join(
            f"{c.get('letter')}({c.get('value')}{'*' if _is_vowel_item(c) else ''})"
            for c in chunk
        )
        name_part_lines.append(f"{part}: {pairs} = {raw_sum}→{red}")

    cs = ext.get("cornerstone") or {}
    cp = ext.get("capstone") or {}
    fv = ext.get("first_vowel") or {}
    letter_markers = (
        f"Chữ mở tên {cs.get('letter', '—')}={cs.get('value', '—')} "
        f"({_LETTER_HINT.get(_safe_int(cs.get('value'), 0) or 0, 'tùy nhịp')}) · "
        f"Chữ khép tên {cp.get('letter', '—')}={cp.get('value', '—')} "
        f"({_LETTER_HINT.get(_safe_int(cp.get('value'), 0) or 0, 'khép gọn')}) · "
        f"Nguyên âm đầu {fv.get('letter', '—')}={fv.get('value', '—')} "
        f"({_motif(_safe_int(fv.get('value')))})."
    )

    # Frequency 1..9 & planes
    inc = ext.get("inclusion_table") or {}
    freq = inc.get("frequency") or {}
    missing = inc.get("missing") or []
    dominant = inc.get("dominant") or []
    above = inc.get("above_average") or []
    freq_cells: list[tuple[str, str, str]] = []
    for d in range(1, 10):
        cnt = int(freq.get(str(d), freq.get(d, 0)) or 0)
        if cnt == 0:
            tag = "thiếu"
        elif d in dominant:
            tag = "trội"
        elif d in above:
            tag = "trên TB"
        else:
            tag = "có ít"
        freq_cells.append((f"{d} ({_motif(d)})", str(cnt), tag))

    avg_val = inc.get("average")
    avg_txt = f"{float(avg_val):.2f}".replace(".", ",") if isinstance(avg_val, (int, float)) else str(avg_val or "—")
    inc_note = (
        f"Tên {inc.get('letter_count', len(breakdown))} chữ cái (TB {avg_txt}). "
        + (f"Số trội: {', '.join(f'{x} ({_motif(x)})' for x in dominant)}. " if dominant else "Không có số trội tách biệt. ")
        + (f"Số thiếu: {', '.join(f'{x} ({_motif(x)})' for x in missing)}." if missing else "Đủ 1–9 không thiếu.")
    )

    planes = (ext.get("planes_of_expression") or {}).get("planes") or {}
    plane_items = [
        (pl.get("name_vi", k), int(pl.get("raw") or 0), int(pl.get("value") or 0))
        for k, pl in planes.items()
    ]
    plane_items_sorted = sorted(plane_items, key=lambda x: -x[1])
    plane_line = " · ".join(f"{nm}: {rw}→{vl}" for nm, rw, vl in plane_items)
    if plane_items_sorted:
        hi = plane_items_sorted[0]
        lo = plane_items_sorted[-1]
        plane_line += f" (nghiêng {hi[0]} {hi[1]}, nhẹ nhất {lo[0]} {lo[1]})."

    # Bridges
    br = ext.get("bridges") or {}
    bridge_lines = []
    for bk, blabel in (
        ("life_path_expression", "Cầu ĐĐ↔SM"),
        ("soul_personality", "Cầu LH↔NC"),
        ("life_path_birthday", "Cầu ĐĐ↔NS"),
    ):
        bv = br.get(bk) or {}
        if bv:
            bridge_lines.append(_bridge_reading(blabel, int(bv.get("from") or 0), int(bv.get("to") or 0), int(bv.get("value") or 0)))

    # Layers (Name-Birth, Cheiro 1926, Balliett tone)
    harmony = layers.get("name_birth_harmony") or {}
    nb_line = ""
    if harmony:
        band_vi = {
            "aligned": "cùng pha",
            "series_affinity": "cùng họ bổ trợ",
            "offset": "khác pha (chỉ quan sát, không đổi tên cầu may)",
        }.get(harmony.get("band", ""), harmony.get("band", ""))
        nb_line = (
            f"Ngày sinh {harmony.get('birth_day_root')} ↔ Sứ Mệnh {harmony.get('expression_root')}: {band_vi}."
        )
        if harmony.get("birth_day_root") in (4, 8) or harmony.get("expression_root") in (4, 8):
            nb_line += " Có mặt 4/8: để ý tránh tự dồn kỷ luật quá dày."

    cheiro_l = layers.get("cheiro_birth_layers") or {}
    cheiro_line = ""
    if cheiro_l:
        dy = cheiro_l.get("day") or {}
        mo = cheiro_l.get("month") or {}
        yr = cheiro_l.get("year") or {}
        ch_d = dy.get("cheiro") or {}
        pl_txt = f" ({ch_d.get('planet_vi')}: {_clean(ch_d.get('archetype_vi'))})" if ch_d else ""
        cheiro_line = (
            f"Ba lớp tách rời (Cheiro 1926): Ngày {dy.get('raw')}→{dy.get('value')}{pl_txt} · "
            f"Tháng {mo.get('raw')}→{mo.get('value')} · Năm {yr.get('raw')}→{yr.get('value')}."
        )

    bt = layers.get("balliett_tone") or {}
    bt_line = ""
    if bt:
        bd_info = bt.get("birth_digit") or {}
        bd_tone = bd_info.get("tone") or {}
        ex_tone = bt.get("expression_tone") or {}
        bd_cols = ", ".join((bd_tone.get("colors") or bd_tone.get("colors_expresses") or [])[:3])
        ex_cols = ", ".join((ex_tone.get("colors") or ex_tone.get("colors_expresses") or [])[:3])
        song = bt.get("life_song") or {}
        sp_days = (bt.get("spiritual_birthday") or {}).get("days_in_month") or []
        bt_parts = [f"Khí sắc ngày sinh {bd_info.get('birth_digit')}" + (f" ({bd_cols})" if bd_cols else "")]
        if ex_cols:
            bt_parts.append(f"Sứ Mệnh {ex} ({ex_cols})")
        if song.get("keynote"):
            bt_parts.append(f"nốt {_clean(song.get('keynote'))}")
        if sp_days:
            bt_parts.append(f"ngày đồng nhịp trong tháng: {', '.join(str(x) for x in sp_days)}")
        bt_line = " · ".join(bt_parts) + "."

    # Cycles & Pinnacles/Challenges
    py_val = (cy.get("personal_year") or {}).get("value")
    pm_val = (cy.get("personal_month") or {}).get("value")
    pd_val = (cy.get("personal_day") or {}).get("value")
    ess_val = (cy.get("essence") or {}).get("value")
    py_int = _safe_int(py_val)
    pm_int = _safe_int(pm_val)
    pd_int = _safe_int(pd_val)
    ess_int = _safe_int(ess_val)

    pinnacles = cy.get("pinnacles") or []
    challenges = cy.get("challenges") or []
    active_pin = None
    active_ch = None
    pin_lines: list[str] = []
    for idx, p in enumerate(pinnacles):
        p_int = _safe_int(p.get("value"))
        p_val = p_int if p_int is not None else 0
        p_red = reduce_number(p_val, keep_master=True) if p_int is not None else 0
        a_start = _safe_int(p.get("age_start"), 0)
        a_end = _safe_int(p.get("age_end"), 999)
        is_now = isinstance(age, int) and a_start is not None and a_end is not None and a_start <= age <= a_end
        if is_now:
            active_pin = p
            active_ch = challenges[idx] if idx < len(challenges) else None
        status = f" ← tuổi {age} đang đi qua" if is_now else ""
        focus = (
            _PINNACLE_FOCUS.get(p_red)
            or _PINNACLE_FOCUS.get(reduce_number(p_val, keep_master=False), "quan sát")
            if p_int is not None
            else "quan sát"
        )
        p_disp = str(p_int) if p_int is not None else "—"
        pin_lines.append(f"Đỉnh {p.get('index')} = {p_disp} (tuổi {p.get('age_range')}): {focus}{status}.")

    ch_lines: list[str] = []
    for c in challenges:
        c_int = _safe_int(c.get("value"))
        c_val = c_int if c_int is not None else 0
        tag = " (chính xuyên đời)" if c.get("main") else ""
        c_disp = str(c_int) if c_int is not None else "—"
        ch_lines.append(f"Thử thách {c.get('index')}{tag} = {c_disp}: {_CHALLENGE_FOCUS.get(c_val, 'luyện cân nhịp')}.")

    now_line = (
        f"Năm {target_year} (tuổi {age}): Năm CN {py_val if py_val is not None else '—'} ({_YEAR_MOTIF.get(py_int or 0, '—')}) · "
        f"Tháng CN {pm_val if pm_val is not None else '—'} ({_MONTH_NOTE.get(pm_int or 0, '—')}) · "
        f"Ngày CN {pd_val if pd_val is not None else '—'} ({_motif(pd_int)}) · "
        f"Nhịp chữ năm tuổi {age}: {ess_val if ess_val is not None else '—'} ({_motif(ess_int)})."
    )
    if active_pin:
        ap_int = _safe_int(active_pin.get("value"))
        ap_disp = str(ap_int) if ap_int is not None else "—"
        now_line += f" Đang ở Đỉnh {active_pin.get('index')} ({ap_disp})"
        if active_ch:
            now_line += f" × Thử thách {active_ch.get('index')} ({active_ch.get('value') if active_ch.get('value') is not None else '—'})"
        if ap_int is not None and py_int is not None:
            now_line += f" — giao nhịp với Năm CN {py_int} ({_relation_tag(ap_int, py_int)})."
        else:
            now_line += "."

    # Transit timeline (9 upcoming ages)
    transit_rows: list[tuple[str, str, str, str, str]] = []
    for row in (cy.get("transit_timeline") or [])[:9]:
        ph = row.get("physical") or {}
        mn = row.get("mental") or {}
        sp = row.get("spiritual") or {}
        es = row.get("essence")
        transit_rows.append(
            (
                str(row.get("age")),
                f"{ph.get('letter', '—')}({ph.get('value', '—')})",
                f"{mn.get('letter', '—')}({mn.get('value', '—')})",
                f"{sp.get('letter', '—')}({sp.get('value', '—')})",
                f"{es} · {_motif(_safe_int(es))}",
            )
        )

    # 9 personal years compact
    year_items = [
        f"{r.get('year')}: {r.get('personal_year')} ({_YEAR_MOTIF.get(_safe_int(r.get('personal_year'), 0) or 0, '')})"
        for r in (cy.get("personal_year_calendar") or [])[:9]
    ]

    # 21 personal days compact (dd/mm without repeating full YYYY-MM prefix)
    day_items = [
        f"{_short_date_dm(r.get('date'))} → {r.get('personal_day')} ({_MONTH_NOTE.get(_safe_int(r.get('personal_day'), 0) or 0, '')})"
        for r in (cy.get("personal_day_window") or [])[:21]
    ]

    # Audit lines purely tied to this profile's arithmetic
    da = audit.get("decoz_method_a") or {}
    sc_d = audit.get("shortcut_digit_string") or {}
    sc_u = audit.get("shortcut_unit_sum") or {}
    da_comp = da.get("components") or {}
    lp_audit = (
        f"Đường Đời tách thành phần: ngày {da_comp.get('day')} + tháng {da_comp.get('month')} + năm {da_comp.get('year')} "
        f"= {da.get('raw')} → {da.get('value')} "
        f"(cộng dồn chữ số {sc_d.get('raw')}→{sc_d.get('value')}; cộng cụm {sc_u.get('raw')}→{sc_u.get('value')})."
    )
    if audit.get("diverged") or audit.get("karmic_hidden_by_shortcut"):
        lp_audit += " Lưu ý: cách cộng tắt làm lệch số hoặc ẩn dấu bài học kèm."

    expr_audit = audit.get("expression") or {}
    ex_parts_audit = (expr_audit.get("decoz_per_part") or {}).get("parts") or []
    ex_audit_line = ""
    if expr_audit:
        part_detail = " + ".join(
            f"{p.get('part')}({p.get('raw')}→{p.get('reduced')}" + (f", kèm {p['karmic_debt']}" if p.get("karmic_debt") else "") + ")"
            for p in ex_parts_audit
        )
        ex_audit_line = (
            f"Sứ Mệnh từng phần: {part_detail} = {(expr_audit.get('decoz_per_part') or {}).get('value')} "
            f"(cộng phẳng: {(expr_audit.get('flat_full_name_shortcut') or {}).get('value')})."
        )
        if expr_audit.get("diverged") or expr_audit.get("master_hidden_by_flat"):
            ex_audit_line += " Cộng phẳng bị lệch hoặc che số chủ — giữ kết quả từng phần."

    return {
        "name_raw": name_raw,
        "name_norm": name_norm,
        "birth_date": birth_date,
        "target_year": target_year,
        "age": age,
        "sig_line": sig_line,
        "disclaimer": _clean(deep.get("disclaimer") or ""),
        "core_rows": core_rows,
        "core_blocks": _core_role_blocks(chart),
        "name_part_lines": name_part_lines,
        "letter_markers": letter_markers,
        "ext_summary": (
            f"Thái Độ {(ext.get('attitude') or {}).get('value')} ({_motif((ext.get('attitude') or {}).get('value'))}) · "
            f"Cân Bằng {(ext.get('balance') or {}).get('value')} ({_motif((ext.get('balance') or {}).get('value'))}) · "
            f"Lý Trí {(ext.get('rational_thought') or {}).get('value')} ({_motif((ext.get('rational_thought') or {}).get('value'))}) · "
            f"Tiềm Thức {(ext.get('subconscious_self') or {}).get('value')} ({_motif((ext.get('subconscious_self') or {}).get('value'))})"
        ),
        "freq_cells": freq_cells,
        "inc_note": inc_note,
        "plane_line": plane_line,
        "bridge_lines": bridge_lines,
        "layers_lines": [x for x in (nb_line, cheiro_line, bt_line) if x],
        "now_line": now_line,
        "pin_lines": pin_lines,
        "ch_lines": ch_lines,
        "transit_rows": transit_rows,
        "year_items": year_items,
        "day_items": day_items,
        "lp_audit": lp_audit,
        "ex_audit_line": ex_audit_line,
    }


def _css() -> str:
    return """
    @page { size: A4; margin: 16mm 14mm 18mm; }
    body { font-family: DejaVu Sans, "Noto Sans", sans-serif; font-size: 9.8pt;
           color: #1f1a14; line-height: 1.42; }
    h1 { font-size: 16.5pt; text-align: center; margin: 0 0 3pt; color: #2c4a3e; }
    h2 { font-size: 12pt; color: #2c4a3e; border-bottom: 1px solid #c9c0b0;
         margin: 12pt 0 5pt; padding-bottom: 2pt; }
    h3 { font-size: 10.2pt; margin: 8pt 0 2pt; color: #3d3428; }
    .sub { text-align: center; color: #555; margin: 0 0 2pt; font-size: 9.2pt; }
    .note { background: #f0ebe2; border-left: 3px solid #2c4a3e;
            padding: 5pt 8pt; font-size: 8.9pt; margin: 7pt 0; }
    .disc { font-size: 7.8pt; color: #666; margin: 3pt 0 8pt; }
    table { width: 100%; border-collapse: collapse; margin: 5pt 0 8pt; font-size: 8.9pt; }
    th, td { border: 1px solid #d5ccc0; padding: 3.5pt 5pt; text-align: left; vertical-align: top; }
    th { background: #f5f1e8; }
    .grid3 { display: table; width: 100%; border-collapse: collapse; margin: 4pt 0 8pt; font-size: 8.5pt; }
    .grid3 td { width: 33.3%; border: 1px solid #dfd7cb; padding: 3pt 5pt; }
    .card { border: 1px solid #ddd4c6; border-left: 3px solid #5c7a6c;
            background: #faf8f4; padding: 5pt 7pt; margin: 5pt 0; page-break-inside: avoid; }
    .card p { margin: 2pt 0; font-size: 8.9pt; }
    .score { font-size: 20pt; font-weight: 700; color: #2c4a3e; text-align: center; margin-top: 4pt; }
    .band { text-align: center; color: #5c4030; margin-bottom: 6pt; font-weight: 600; }
    .footer { font-size: 7.8pt; color: #888; margin-top: 12pt; text-align: center; }
    ul { margin: 2pt 0 6pt 14pt; padding: 0; }
    li { margin: 1.5pt 0; font-size: 8.9pt; }
    """


def _table_grid_html(items: list[str], cols: int = 3) -> str:
    rows_html: list[str] = []
    for i in range(0, len(items), cols):
        chunk = items[i : i + cols]
        while len(chunk) < cols:
            chunk.append("")
        rows_html.append("<tr>" + "".join(f"<td>{_e(x)}</td>" for x in chunk) + "</tr>")
    return f"<table class='grid3'><tbody>{''.join(rows_html)}</tbody></table>"


def chart_to_html(chart: dict) -> str:
    s = build_chart_sections(chart)

    core_rows_html = "".join(
        f"<tr><td>{_e(lbl)}</td><td><strong>{_e(val)}</strong></td>"
        f"<td>{_e(fm)}</td><td>{_e(arch)}</td></tr>"
        for lbl, val, fm, arch in s["core_rows"]
    )
    freq_rows_html = "".join(
        f"<tr><td>{_e(lbl)}</td><td>{_e(cnt)}</td><td>{_e(tag)}</td></tr>"
        for lbl, cnt, tag in s["freq_cells"]
    )
    blocks_html = "".join(
        f"<div class='card'><h3>{_e(b['title'])}</h3>"
        f"<p><strong>Đọc:</strong> {_e(b['read'])}</p>"
        f"<p><strong>Chỗ lệch:</strong> {_e(b['gap'])}</p>"
        f"<p><strong>Việc nhỏ:</strong> {_e(b['improve'])}</p></div>"
        for b in s["core_blocks"]
    )
    name_parts_html = "".join(f"<li>{_e(ln)}</li>" for ln in s["name_part_lines"])
    bridges_html = "".join(f"<li>{_e(ln)}</li>" for ln in s["bridge_lines"])
    layers_html = "".join(f"<li>{_e(ln)}</li>" for ln in s["layers_lines"])
    pins_html = "".join(f"<li>{_e(ln)}</li>" for ln in s["pin_lines"])
    ch_html = "".join(f"<li>{_e(ln)}</li>" for ln in s["ch_lines"])
    transit_html = "".join(
        f"<tr><td>{_e(ag)}</td><td>{_e(ph)}</td><td>{_e(mn)}</td><td>{_e(sp)}</td><td>{_e(es)}</td></tr>"
        for ag, ph, mn, sp, es in s["transit_rows"]
    )

    ex_audit_block = f"<p>{_e(s['ex_audit_line'])}</p>" if s["ex_audit_line"] else ""

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{_css()}</style></head><body>
    <h1>Lá số Thần Số Học — {_e(s['name_raw'])}</h1>
    <p class="sub">Sinh {_e(s['birth_date'])} · Chuẩn hoá {_e(s['name_norm'])} · Mốc năm {_e(s['target_year'])}</p>
    <div class="note">{_e(s['sig_line'])}</div>
    <p class="disc">{_e(s['disclaimer'])}</p>

    <h2>I. Bảng số gốc &amp; công thức</h2>
    <table><thead><tr><th>Chỉ số</th><th>Giá trị</th><th>Phép rút</th><th>Nguyên mẫu</th></tr></thead>
    <tbody>{core_rows_html}</tbody></table>

    <h2>II. Tên khai sinh, tần suất &amp; cầu nối</h2>
    <ul>{name_parts_html}</ul>
    <p class="disc">Dấu * là nguyên âm tính cho Linh Hồn; chữ còn lại là phụ âm tính cho Nhân Cách.</p>
    <p>{_e(s['letter_markers'])}</p>
    <p>{_e(s['ext_summary'])}</p>
    <table><thead><tr><th>Tần số (1–9)</th><th>Số lần</th><th>Mức</th></tr></thead>
    <tbody>{freq_rows_html}</tbody></table>
    <p>{_e(s['inc_note'])}</p>
    <p>{_e(s['plane_line'])}</p>
    <ul>{bridges_html}</ul>

    <h2>III. Đối chiếu 6 trục cốt lõi</h2>
    {blocks_html}

    <h2>IV. Lớp đọc phụ trợ</h2>
    <ul>{layers_html}</ul>

    <h2>V. Nhịp năm {_e(s['target_year'])}, đỉnh vận &amp; thử thách</h2>
    <p>{_e(s['now_line'])}</p>
    <h3>Bốn đỉnh vận</h3><ul>{pins_html}</ul>
    <h3>Bốn thử thách</h3><ul>{ch_html}</ul>
    <h3>Hành trình chữ cái 9 tuổi tới</h3>
    <table><thead><tr><th>Tuổi</th><th>Thân</th><th>Trí</th><th>Tâm</th><th>Nhịp năm</th></tr></thead>
    <tbody>{transit_html}</tbody></table>
    <h3>Chuỗi 9 năm tới</h3>
    {_table_grid_html(s['year_items'], 3)}
    <h3>Nhịp 21 ngày tới</h3>
    {_table_grid_html(s['day_items'], 3)}

    <h2>VI. Đối soát phép tính</h2>
    <p>{_e(s['lp_audit'])}</p>
    {ex_audit_block}
    <p class="footer">{_e(s['name_raw'])} · {_e(s['birth_date'])} · xuất {_e(datetime.now().strftime('%Y-%m-%d'))}</p>
    </body></html>"""


def build_compat_sections(report: dict) -> dict[str, Any]:
    """Chuẩn bị toàn bộ khối đối chiếu riêng cho cặp A × B (HTML và fpdf2)."""
    report = sanitize_than_so_obj(report)
    a = report.get("person_a") or {}
    b = report.get("person_b") or {}
    na = _clean(a.get("name") or "Người A")
    nb = _clean(b.get("name") or "Người B")
    bda = str(a.get("birth_date") or "")
    bdb = str(b.get("birth_date") or "")
    rel_vi = format_relationship_type_vi(report.get("relationship_type"))
    overall = report.get("overall") or {}
    aspects = report.get("aspects") or []
    a_core = a.get("core") or {}
    b_core = b.get("core") or {}
    a_arch = a.get("archetypes") or {}
    b_arch = b.get("archetypes") or {}

    compare_rows: list[tuple[str, str, str, str, str]] = []
    aspect_cards: list[dict[str, str]] = []
    for asp in aspects:
        key = asp.get("key") or ""
        va = int(asp.get("a") or 0)
        vb = int(asp.get("b") or 0)
        aa = _clean((a_arch.get(key) or {}).get("archetype_vi") or _short_arch(va))
        ab = _clean((b_arch.get(key) or {}).get("archetype_vi") or _short_arch(vb))
        rel_tag = _relation_tag(va, vb)
        compare_rows.append(
            (
                _clean(asp.get("name_vi") or key),
                f"{va} — {aa.split('(')[0].strip()}",
                f"{vb} — {ab.split('(')[0].strip()}",
                str(abs(root_digit(va) - root_digit(vb))),
                _clean(asp.get("label_vi") or ""),
            )
        )
        kw_a = _kw_str(va, 2)
        kw_b = _kw_str(vb, 2)
        aspect_cards.append(
            {
                "title": f"{_clean(asp.get('name_vi'))}: {na} ({va}) × {nb} ({vb}) — {_clean(asp.get('label_vi'))}",
                "read": (
                    f"{na} [{_motif(va)}: {kw_a}] gặp {nb} [{_motif(vb)}: {kw_b}] ({rel_tag}). "
                    f"{_clean(asp.get('read'))}"
                ),
                "gap": _clean(asp.get("gap")),
                "improve": _clean(asp.get("improve")),
            }
        )

    # Cross-axis interactions between A and B (including Birthday & Maturity derived from birth_date/core)
    def _cv(core_d: dict, k: str) -> int:
        return int((core_d.get(k) or {}).get("value") or 0)

    def _bday_val(iso_d: str) -> int | None:
        parts = str(iso_d or "").split("-")
        if len(parts) == 3 and parts[2].isdigit():
            return reduce_number(int(parts[2]), keep_master=True)
        return None

    cross_defs = (
        ("Linh Hồn → Nhân Cách", na, "Linh Hồn", _cv(a_core, "soul_urge"), nb, "Nhân Cách", _cv(b_core, "personality")),
        ("Linh Hồn → Nhân Cách", nb, "Linh Hồn", _cv(b_core, "soul_urge"), na, "Nhân Cách", _cv(a_core, "personality")),
        ("Đường Đời → Sứ Mệnh", na, "Đường Đời", _cv(a_core, "life_path"), nb, "Sứ Mệnh", _cv(b_core, "expression")),
        ("Đường Đời → Sứ Mệnh", nb, "Đường Đời", _cv(b_core, "life_path"), na, "Sứ Mệnh", _cv(a_core, "expression")),
    )
    cross_cards: list[dict[str, str]] = []
    for idx_c, (axis_lbl, n1, left_role, v1, n2, right_role, v2) in enumerate(cross_defs):
        pair = lookup_pair(v1, v2)
        if idx_c < 2:
            lead = f"Nhu cầu trong của {n1} ({v1}, {_motif(v1)}) soi qua lớp biểu hiện {n2} ({v2}, {_motif(v2)})"
        else:
            lead = f"Trục dài {n1} ({v1}, {_motif(v1)}) phối cùng cách hành động {n2} ({v2}, {_motif(v2)})"
        cross_cards.append(
            {
                "title": f"{axis_lbl}: {n1} ({left_role} {v1}) × {n2} ({right_role} {v2}) — {_clean(pair.get('label_vi'))}",
                "read": f"{lead} [{_relation_tag(v1, v2)}]: {_clean(pair.get('dynamic_vi'))}",
                "improve": _clean(pair.get("improve_vi")),
            }
        )

    bd_a_v = _bday_val(bda)
    bd_b_v = _bday_val(bdb)
    if bd_a_v is not None and bd_b_v is not None:
        bd_pair = lookup_pair(bd_a_v, bd_b_v)
        cross_cards.append(
            {
                "title": f"Ngày Sinh: {na} (ngày {bda.split('-')[-1]}→{bd_a_v}) × {nb} (ngày {bdb.split('-')[-1]}→{bd_b_v}) — {_clean(bd_pair.get('label_vi'))}",
                "read": (
                    f"Phản xạ tự nhiên {na} ({_short_arch(bd_a_v)}) và {nb} ({_short_arch(bd_b_v)}) "
                    f"[{_relation_tag(bd_a_v, bd_b_v)}]: {_clean(bd_pair.get('dynamic_vi'))}"
                ),
                "improve": _clean(bd_pair.get("improve_vi")),
            }
        )

    mat_a = reduce_number(_cv(a_core, "life_path") + _cv(a_core, "expression"), keep_master=True)
    mat_b = reduce_number(_cv(b_core, "life_path") + _cv(b_core, "expression"), keep_master=True)
    if mat_a and mat_b:
        mat_pair = lookup_pair(mat_a, mat_b)
        cross_cards.append(
            {
                "title": f"Trưởng Thành: {na} ({mat_a}) × {nb} ({mat_b}) — {_clean(mat_pair.get('label_vi'))}",
                "read": (
                    f"Về hậu vận (35+), {na} nghiêng {_motif(mat_a)} còn {nb} nghiêng {_motif(mat_b)} "
                    f"[{_relation_tag(mat_a, mat_b)}]: {_clean(mat_pair.get('dynamic_vi'))}"
                ),
                "improve": _clean(mat_pair.get("improve_vi")),
            }
        )

    # Composite Life Path
    comp = report.get("composite_life_path") or {}
    c_val = int(comp.get("value") or 0)
    c_arch = comp.get("archetype") or describe_number(c_val)
    comp_title = f"Số ghép {c_val} — {_clean(c_arch.get('archetype_vi'))}"
    comp_read = _clean(comp.get("read"))
    comp_shadow = _clean(c_arch.get("shadow") or "").rstrip(".")
    comp_practice = _clean(c_arch.get("practice_vi") or "").removeprefix("Tuần này:").strip()
    comp_gap = f"Khi {na} và {nb} đi cùng trục {c_val}, để ý bóng: {comp_shadow}." if comp_shadow else ""

    # Personal Year cross-play
    py = report.get("personal_year") or {}
    pya = py.get("a")
    pyb = py.get("b")
    yr = py.get("target_year") or datetime.now().year
    py_lines: list[str] = []
    if pya is not None and pyb is not None:
        lp_a = _cv(a_core, "life_path")
        lp_b = _cv(b_core, "life_path")
        ya_lpb = lookup_pair(int(pya), lp_b)
        yb_lpa = lookup_pair(int(pyb), lp_a)
        py_lines.append(
            f"{na} đang ở năm {pya} ({_YEAR_MOTIF.get(int(pya), '—')}); "
            f"{nb} ở năm {pyb} ({_YEAR_MOTIF.get(int(pyb), '—')}) — "
            f"{_relation_tag(int(pya), int(pyb))}."
        )
        py_lines.append(
            f"Nhịp năm {yr} của {na} ({pya}) chạm Đường Đời {nb} ({lp_b}): "
            f"{_clean(ya_lpb.get('label_vi'))} — {_clean(ya_lpb.get('dynamic_vi'))}"
        )
        py_lines.append(
            f"Nhịp năm {yr} của {nb} ({pyb}) chạm Đường Đời {na} ({lp_a}): "
            f"{_clean(yb_lpa.get('label_vi'))} — {_clean(yb_lpa.get('dynamic_vi'))}"
        )

    # Tailored weekly check-ins anchored to their exact strongest/weakest layers
    best_asp = sorted(aspects, key=lambda x: (-int(x.get("points") or 0), -float(x.get("weight") or 0)))[0] if aspects else None
    low_asp = sorted(aspects, key=lambda x: (int(x.get("points") or 0), -float(x.get("weight") or 0)))[0] if aspects else None
    checkins: list[str] = []
    if best_asp:
        checkins.append(
            f"Tận dụng {best_asp['name_vi']} ({na} {best_asp['a']} × {nb} {best_asp['b']}): "
            f"gắn chung 1 việc phát huy chất {_motif(best_asp['a'])} cùng {_motif(best_asp['b'])}."
        )
    if low_asp:
        checkins.append(
            f"Gỡ vướng ở {low_asp['name_vi']} ({na} {low_asp['a']} × {nb} {low_asp['b']}): "
            f"{_clean(low_asp.get('improve'))}"
        )
    if c_val:
        checkins.append(
            f"Rà mục tiêu ghép {c_val} ({rel_vi}, {na} × {nb}): "
            f"{comp_practice or f'dành 10 phút rà nhịp chung kiểu {_motif(c_val)}.'}"
        )

    return {
        "na": na,
        "nb": nb,
        "bda": bda,
        "bdb": bdb,
        "rel_vi": rel_vi,
        "paradigm_note": _clean(report.get("paradigm_note")),
        "disclaimer": _clean(report.get("disclaimer")),
        "percent": overall.get("percent"),
        "label_vi": _clean(overall.get("label_vi")),
        "overall_read": _clean(overall.get("read")),
        "base_rate_note": _clean(overall.get("base_rate_note")),
        "overall_gap": _clean(overall.get("gap")),
        "overall_improve": _clean(overall.get("improve")),
        "compare_rows": compare_rows,
        "aspect_cards": aspect_cards,
        "cross_cards": cross_cards,
        "comp_title": comp_title,
        "comp_read": comp_read,
        "comp_gap": comp_gap,
        "comp_practice": comp_practice,
        "yr": yr,
        "py_read": _clean(py.get("read") or ""),
        "py_lines": py_lines,
        "py_improve": _clean(py.get("improve") or ""),
        "checkins": checkins,
    }


def compatibility_to_html(report: dict) -> str:
    s = build_compat_sections(report)

    cmp_rows_html = "".join(
        f"<tr><td>{_e(lbl)}</td><td>{_e(va)}</td><td>{_e(vb)}</td><td>{_e(df)}</td><td>{_e(st)}</td></tr>"
        for lbl, va, vb, df, st in s["compare_rows"]
    )
    asp_html = "".join(
        f"<div class='card'><h3>{_e(c['title'])}</h3>"
        f"<p><strong>Đọc:</strong> {_e(c['read'])}</p>"
        f"<p><strong>Chỗ lệch:</strong> {_e(c['gap'])}</p>"
        f"<p><strong>Việc nhỏ:</strong> {_e(c['improve'])}</p></div>"
        for c in s["aspect_cards"]
    )
    cross_html = "".join(
        f"<div class='card'><h3>{_e(c['title'])}</h3>"
        f"<p>{_e(c['read'])}</p>"
        f"<p><strong>Việc nhỏ:</strong> {_e(c['improve'])}</p></div>"
        for c in s["cross_cards"]
    )
    py_items_html = "".join(f"<li>{_e(ln)}</li>" for ln in s["py_lines"])
    checkin_html = "".join(f"<li>{_e(ln)}</li>" for ln in s["checkins"])
    comp_gap_html = f"<p><strong>Chỗ lệch:</strong> {_e(s['comp_gap'])}</p>" if s["comp_gap"] else ""
    comp_pr_html = f"<p><strong>Việc nhỏ:</strong> {_e(s['comp_practice'])}</p>" if s["comp_practice"] else ""

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{_css()}</style></head><body>
    <h1>Tương hợp: {_e(s['na'])} × {_e(s['nb'])}</h1>
    <p class="sub">{_e(s['bda'])} · {_e(s['bdb'])} · loại: {_e(s['rel_vi'])}</p>
    <div class="note">{_e(s['paradigm_note'])}</div>
    <p class="disc">{_e(s['disclaimer'])}</p>
    <div class="score">{_e(s['percent'])}/100</div>
    <div class="band">{_e(s['label_vi'])}</div>
    <p>{_e(s['overall_read'])}</p>
    {f"<p class='disc'>{_e(s['base_rate_note'])}</p>" if s['base_rate_note'] else ""}
    <p><strong>Chỗ lệch:</strong> {_e(s['overall_gap'])}</p>
    <p><strong>Việc nhỏ:</strong> {_e(s['overall_improve'])}</p>

    <h2>I. Đối chiếu song song {_e(s['na'])} và {_e(s['nb'])}</h2>
    <table><thead><tr><th>Lớp</th><th>{_e(s['na'])}</th><th>{_e(s['nb'])}</th><th>Lệch</th><th>Nhịp</th></tr></thead>
    <tbody>{cmp_rows_html}</tbody></table>

    <h2>II. Đọc chi tiết bốn lớp chính</h2>
    {asp_html}

    <h2>III. Tương tác chéo giữa hai hồ sơ</h2>
    {cross_html}

    <h2>IV. {_e(s['comp_title'])}</h2>
    <p>{_e(s['comp_read'])}</p>
    {comp_gap_html}
    {comp_pr_html}

    <h2>V. Nhịp năm {_e(s['yr'])}</h2>
    <p>{_e(s['py_read'])}</p>
    <ul>{py_items_html}</ul>
    <p><strong>Việc nhỏ:</strong> {_e(s['py_improve'])}</p>

    <h2>VI. Gợi ý rà nhịp hàng tuần ({_e(s['rel_vi'])})</h2>
    <ul>{checkin_html}</ul>

    <p class="footer">{_e(s['na'])} × {_e(s['nb'])} · {_e(datetime.now().strftime('%Y-%m-%d'))}</p>
    </body></html>"""


def render_html_pdf(html: str) -> bytes:
    from weasyprint import HTML

    return HTML(string=html).write_pdf()

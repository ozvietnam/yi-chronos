"""Soạn luận giải — paradigm ĐỌC ĐỒNG DẠNG, KHÔNG predict.

Lấy ý nghĩa từ number_meanings.json + karmic_debt.json.
Lớp plain_* = tiếng người thường đọc được (không jargon Decoz/Cheiro).
"""
from __future__ import annotations

from .constants import karmic_meanings, number_meanings


CORE_PLAIN_ROLE = {
    "life_path": (
        "Số Đường Đời",
        "việc chính dài hạn của đời này — bạn vận hành tốt nhất khi sống đúng khí này",
    ),
    "expression": (
        "Số Sứ Mệnh",
        "cách bạn hiện diện ra đời qua tên khai sinh — người khác thường thấy mặt này trước",
    ),
    "soul_urge": (
        "Số Linh Hồn",
        "điều bạn thật sự muốn ở bên trong (qua nguyên âm trong tên)",
    ),
    "personality": (
        "Số Nhân Cách",
        "lớp vỏ bên ngoài — ấn tượng đầu khi người ta gặp bạn",
    ),
    "birthday": (
        "Số Ngày Sinh",
        "khí ngày sinh riêng — gần gũi, cụ thể hơn Đường Đời",
    ),
    "maturity": (
        "Số Trưởng Thành",
        "hướng hợp lưu Đường Đời + Sứ Mệnh, lộ rõ hơn sau tuổi ~35",
    ),
}


def _meaning(value: int) -> dict | None:
    return number_meanings().get(str(value))


def describe_number(value: int) -> dict:
    m = _meaning(value)
    if not m:
        return {
            "value": value,
            "archetype_vi": f"Số {value}",
            "plain_vi": "",
            "practice_vi": "",
            "note": "Chưa có dữ liệu.",
        }
    return {
        "value": value,
        "archetype_vi": m.get("archetype_vi", ""),
        "keywords": m.get("keywords", []),
        "strengths": m.get("strengths", ""),
        "shadow": m.get("shadow", ""),
        "plain_vi": m.get("plain_vi", ""),
        "practice_vi": m.get("practice_vi", ""),
        "master_note_vi": m.get("master_note_vi", ""),
        "dong_dang": m.get("dong_dang", ""),
        "is_master": m.get("is_master", False),
    }


def interpret_core(core: dict) -> dict:
    """Trả ý nghĩa cốt lõi: đầy đủ cho Đường Đời & Sứ Mệnh; gọn cho 4 số phụ tránh lặp văn mẫu."""
    out: dict[str, dict] = {}
    for key in ("life_path", "expression", "soul_urge", "personality", "birthday", "maturity"):
        node = core[key]
        if key in ("life_path", "expression"):
            desc = describe_number(node["value"])
        else:
            m = _meaning(node["value"])
            if not m:
                desc = {
                    "value": node["value"],
                    "archetype_vi": f"Số {node['value']}",
                    "plain_vi": "",
                    "is_master": False,
                }
            else:
                desc = {
                    "value": node["value"],
                    "archetype_vi": m.get("archetype_vi", ""),
                    "keywords": m.get("keywords", [])[:3],
                    "plain_vi": m.get("plain_vi", ""),
                    "master_note_vi": m.get("master_note_vi", ""),
                    "is_master": bool(m.get("is_master", False)),
                }
        out[key] = {
            "name_vi": node["name_vi"],
            **desc,
        }
    return out


def _karmic_where(core: dict, key: str, kd: int) -> str:
    """Giải thích bài học kèm xuất hiện từ đâu — tiếng thường."""
    node = core.get(key) or {}
    raw = node.get("raw")
    if raw == kd:
        return f"Tổng trước khi rút gọn = {kd} → rút về {node.get('value')}."
    parts = node.get("parts") or []
    for pt in parts:
        if pt.get("karmic_debt") == kd:
            return (
                f"Phần tên «{pt.get('part')}» cộng chữ cái = {kd} "
                f"(rút về {pt.get('reduced')}) — gắn vào {node.get('name_vi', key)}."
            )
    steps = node.get("steps") or []
    if kd in steps:
        return f"Trong các bước rút gọn {steps} có số {kd}."
    return f"Xuất hiện trên {node.get('name_vi', key)}."


def collect_karmic(core: dict) -> list[dict]:
    debts: list[dict] = []
    seen: set[int] = set()
    km = karmic_meanings()
    for key in ("life_path", "expression", "soul_urge", "personality", "birthday", "maturity"):
        if key not in core:
            continue
        kd = core[key].get("karmic_debt")
        if not kd or kd in seen:
            continue
        seen.add(kd)
        info = km.get(str(kd), {})
        base_plain = info.get("plain_vi") or info.get("this_life", "")
        core_val = core[key].get("value")
        reduces = info.get("reduces_to")
        where = _karmic_where(core, key, kd)
        # Nợ từ phần tên / bước trung gian ≠ số cốt lõi đã rút → nói rõ ngữ cảnh
        if (
            base_plain
            and reduces is not None
            and core_val is not None
            and int(core_val) != int(reduces)
            and core[key].get("raw") != kd
        ):
            plain = f"Trên {core[key]['name_vi']} = {core_val}: {where} {base_plain}"
        else:
            plain = base_plain
        debts.append(
            {
                "number": kd,
                "source": core[key]["name_vi"],
                "source_key": key,
                "reduces_to": reduces,
                "core_value": core_val,
                "where_vi": where,
                "label_vi": "Bài học kèm",
                "theme_vi": info.get("theme_vi", ""),
                "plain_vi": plain,
                "practice_vi": info.get("practice_vi", ""),
                "avoid_vi": info.get("avoid_vi", ""),
                "this_life": "" if plain else info.get("this_life", ""),
                "dong_dang": "",
            }
        )
    return debts


def _num_root(value: int) -> int:
    """Rút số chủ về gốc đơn (11→2, 22→4, 33→6) để đối chiếu số học thuần."""
    n = abs(int(value))
    while n > 9:
        n = sum(int(ch) for ch in str(n))
    return n


def _pair_delta_vi(a: int, b: int) -> str:
    """Quan hệ số học thực tế giữa hai con số trong cùng lá số."""
    if a == b:
        return f"trùng {a}"
    ra, rb = _num_root(a), _num_root(b)
    if ra == rb:
        return f"cùng gốc {ra}"
    return f"lệch {abs(ra - rb)} bậc"


def compose_plain_summary(core: dict, cycles: dict | None = None) -> dict:
    """Tóm tắt tiếng người thường — gọn, bám thẳng các số thật của chính lá số."""
    debts = collect_karmic(core)
    debt_by_key = {d["source_key"]: d for d in debts}
    lp_val = (core.get("life_path") or {}).get("value")
    ex_val = (core.get("expression") or {}).get("value")
    su_val = (core.get("soul_urge") or {}).get("value")
    pe_val = (core.get("personality") or {}).get("value")
    bd_val = (core.get("birthday") or {}).get("value")
    ma_val = (core.get("maturity") or {}).get("value")
    py = (cycles or {}).get("personal_year") or {}
    py_val = py.get("value")
    py_year = py.get("target_year")

    role_hints: dict[str, str] = {
        "life_path": f"Trục {lp_val} → {ma_val}" if ma_val is not None else f"Trục {lp_val}",
        "expression": (
            f"Tên {ex_val} · {_pair_delta_vi(ex_val, lp_val)} trục {lp_val}"
            if ex_val is not None and lp_val is not None
            else "Tên khai sinh"
        ),
        "soul_urge": (
            f"Nội tâm {su_val} · {_pair_delta_vi(su_val, pe_val)} ngoài {pe_val}"
            if su_val is not None and pe_val is not None
            else "Nội tâm tên"
        ),
        "personality": (
            f"Ngoài {pe_val} · {_pair_delta_vi(pe_val, lp_val)} trục {lp_val}"
            if pe_val is not None and lp_val is not None
            else "Ấn tượng đầu"
        ),
        "birthday": (
            f"Ngày {bd_val} · {_pair_delta_vi(bd_val, lp_val)} trục {lp_val}"
            if bd_val is not None and lp_val is not None
            else "Ngày sinh"
        ),
    }

    core_cards: list[dict] = []
    bullets: list[str] = []
    for key in ("life_path", "expression", "soul_urge", "personality", "birthday"):
        node = core.get(key) or {}
        value = node.get("value")
        if value is None:
            continue
        role_name, _ = CORE_PLAIN_ROLE[key]
        desc = describe_number(value)
        arch = desc.get("archetype_vi") or f"Số {value}"
        kws = [str(w) for w in (desc.get("keywords") or [])[:2]]
        plain = (desc.get("plain_vi") or "").strip()
        practice = (desc.get("practice_vi") or "").strip()
        master_note = (desc.get("master_note_vi") or "").strip()
        is_lp = key == "life_path"
        card_plain = plain if is_lp else (f"{value}: {', '.join(kws)}." if kws else "")
        core_cards.append(
            {
                "role": key,
                "role_label": role_name,
                "role_hint": role_hints[key],
                "value": value,
                "archetype_vi": arch,
                "plain_vi": card_plain,
                "practice_vi": practice if is_lp else "",
                "master_note_vi": master_note if (is_lp or master_note) else "",
                "is_master": bool(desc.get("is_master")),
                "shadow_vi": (desc.get("shadow") or "") if is_lp else "",
            }
        )
        if is_lp and plain:
            comp = node.get("components") or {}
            comp_str = ""
            if comp.get("month") is not None and comp.get("day") is not None and comp.get("year") is not None:
                comp_str = f" [{comp['month']}+{comp['day']}+{comp['year']}]"
            bullets.append(f"{role_name} = {value}{comp_str} ({arch}): {plain}")
        elif is_lp:
            strengths = (desc.get("strengths") or "").rstrip(".")
            shadow = (desc.get("shadow") or "").rstrip(".")
            bullets.append(
                f"{role_name} = {value} ({arch}): {role_hints[key]}. "
                f"Thuận: {strengths}. Lệch: {shadow}."
            )
        elif key == "expression" and lp_val is not None:
            parts = node.get("parts") or []
            p_raw = f" · {len(parts)} phần tên" if parts else ""
            raw_v = f" (tổng {node['raw']})" if node.get("raw") is not None else ""
            bullets.append(f"Sứ Mệnh {value}{raw_v} ({arch}){p_raw} — {_pair_delta_vi(value, lp_val)} trục {lp_val}.")
        elif key == "soul_urge" and pe_val is not None:
            raw_v = f" (tổng {node['raw']})" if node.get("raw") is not None else ""
            bullets.append(f"Linh Hồn {value}{raw_v} ({arch}) / Nhân Cách {pe_val}.")
        elif key == "birthday" and lp_val is not None:
            b_raw = f" (ngày {node['raw']})" if node.get("raw") is not None else ""
            bullets.append(f"Ngày Sinh {value}{b_raw} ({arch}) — {_pair_delta_vi(value, lp_val)} trục {lp_val}.")
        else:
            raw_v = f" (tổng {node['raw']})" if node.get("raw") is not None else ""
            bullets.append(f"{role_name} {value}{raw_v} ({arch}).")
        if master_note:
            bullets.append(f"→ Số chủ {value}: {master_note}")
        if key in debt_by_key:
            d = debt_by_key[key]
            bullets.append(f"→ Bài học kèm {d['number']} trên {role_name}: {d['where_vi']}")

    if py_val is not None:
        py_desc = describe_number(py_val)
        py_arch = py_desc.get("archetype_vi", "")
        lp_pair = f", {_pair_delta_vi(py_val, lp_val)} trục {lp_val}" if lp_val is not None else ""
        bullets.append(f"Năm {py_year}: {py_val} ({py_arch}){lp_pair}.")
    if ma_val is not None and lp_val is not None:
        ma_arch = describe_number(ma_val).get("archetype_vi", "")
        bullets.append(f"Trưởng Thành {ma_val} ({ma_arch}) từ {lp_val}+{ex_val if ex_val is not None else '?'}.")

    practice = None
    if debts:
        pick = next((d for d in debts if d.get("source_key") == "life_path"), debts[0])
        practice = pick.get("practice_vi") or None

    if not practice and lp_val is not None:
        practice = (describe_number(lp_val).get("practice_vi") or "").strip() or None

    if not practice:
        practice = f"Chọn 1 việc nhỏ đúng số {lp_val if lp_val is not None else '?'} và hoàn tất."

    intro = f"Đường đời {lp_val}" if lp_val is not None else "Bản đồ số"
    if py_val is not None:
        intro += f" · năm {py_year} số {py_val}"
    intro += " — cấu trúc, không tiên tri."

    howto_parts = [f"Đường Đời {lp_val}" if lp_val is not None else "Đường Đời"]
    if ex_val is not None:
        howto_parts.append(f"Sứ Mệnh {ex_val}")
    if bd_val is not None:
        howto_parts.append(f"Ngày {bd_val}")
    if py_val is not None:
        howto_parts.append(f"Năm {py_year}: {py_val}")
    how_to_use = "Trục " + howto_parts[0] + ("; đối chiếu " + ", ".join(howto_parts[1:]) if len(howto_parts) > 1 else "") + "."

    debt_nums = ", ".join(str(d["number"]) for d in debts)
    return {
        "title_vi": "Tóm tắt dễ hiểu",
        "intro_vi": intro,
        "bullets": bullets,
        "core_cards": core_cards,
        "one_practice_vi": practice,
        "how_to_use_vi": how_to_use,
        "karmic_intro_vi": (
            f"Bài học kèm {debt_nums}: không phải án, chỉ là thói quen rèn thêm."
            if debts
            else None
        ),
    }


PARADIGM_NOTE = "Đọc cấu trúc qua số — không bói cát/hung hay tiên tri."


def describe_compact(value: int) -> dict:
    """Bản rút gọn cho các mục phụ (karmic_lessons, hidden_passion, bridges) để tránh lặp văn mẫu."""
    m = _meaning(value)
    if not m:
        return {"value": value, "archetype_vi": f"Số {value}", "keywords": [], "is_master": False}
    return {
        "value": value,
        "archetype_vi": m.get("archetype_vi", ""),
        "keywords": m.get("keywords", [])[:3],
        "is_master": bool(m.get("is_master", False)),
    }


SYSTEM_LABEL_VI = {
    "pythagorean": "Hệ Pythagorean (công thức Decoz; tư liệu nền Balliett ~1908 hết hạn bản quyền)",
    "chaldean": "Hệ Chaldean cho số tên (Cheiro 1926 PD); Đường Đời & Chu kỳ giữ Pythagorean",
}


def compose_reading(
    core: dict,
    cycles: dict | None = None,
    extended: dict | None = None,
    *,
    system: str = "pythagorean",
) -> dict:
    reading: dict = {
        "system": system if system in SYSTEM_LABEL_VI else "pythagorean",
        "system_label_vi": SYSTEM_LABEL_VI.get(system, SYSTEM_LABEL_VI["pythagorean"]),
        "paradigm_note": PARADIGM_NOTE,
        "core": interpret_core(core),
        "karmic_debts": collect_karmic(core),
        "plain_summary": compose_plain_summary(core, cycles),
    }
    if extended:
        att = extended.get("attitude")
        if att:
            reading["attitude"] = describe_compact(att["value"])
        lessons = extended.get("karmic_lessons") or {}
        if lessons.get("values"):
            reading["karmic_lessons"] = [
                {"number": n, **describe_compact(n)} for n in lessons["values"]
            ]
        passion = extended.get("hidden_passion") or {}
        if passion.get("values"):
            reading["hidden_passion"] = [
                {"number": n, **describe_compact(n)} for n in passion["values"]
            ]
        bridges = extended.get("bridges") or {}
        reading["bridges"] = {
            k: {"value": v["value"], "name_vi": v["name_vi"], **describe_compact(v["value"])}
            for k, v in bridges.items()
        }
    if cycles:
        py = cycles.get("personal_year")
        pm = cycles.get("personal_month") or {}
        if py:
            pm_part = f", tháng {pm['value']}" if pm.get("value") is not None else ""
            reading["cycles_hint"] = f"Năm {py['target_year']} số {py['value']}{pm_part} — quan sát nhịp, không đoán được-mất."
            reading["personal_year"] = {
                "target_year": py["target_year"],
                **describe_compact(py["value"]),
            }
        else:
            reading["cycles_hint"] = "Chu kỳ cá nhân chỉ gợi nhịp giai đoạn, không đoán được-mất."
    return reading

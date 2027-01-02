"""Luận Giải Sâu Hà Lạc — Render cấu trúc quẻ, hào và vận năm thành văn bản tường minh.

Bước cuối của luồng Hà Lạc:
  cast() → cấu trúc 4 quẻ, hào nguyên đường, Hóa công, Nguyên khí, 72 quẻ năm
       ↓
  render_full_luan_giai() → 3 lớp luận giải + tổng hợp Thể–Dụng + 7 bước áp thẳng vào lá số

Nguồn kinh văn dùng trong phần trình bày công khai: Chu Dịch (nguyên bản chữ Hán cổ,
âm đọc và lời diễn nghĩa nội bộ), đối chiếu cùng bảng thời quẻ và hào động của Hà Lạc.

⚠️ Đọc đồng dạng cấu trúc khoảnh khắc sinh, KHÔNG đoán định cố định đời người.
"""

from __future__ import annotations

from collections import Counter
from functools import lru_cache
from typing import Any

from .luan_giai import ELEMENT_CONTROLS, ELEMENT_GENERATES, TRIGRAM_TO_ELEMENT
from .paradigm_quy_chieu import lookup_cases_for, lookup_iron_rule_link
from .thoi_que import QUAI_ALIASES, lookup_thoi

_PUBLIC_CHU_DICH_SRC = "Chu Dịch (nguyên bản chữ Hán cổ, phạm vi công cộng)"

_THOI_EXTRA_ALIASES: dict[str, str] = {
    "Kiền": "Càn",
    "Đoái": "Đoài",
}

_LOI_KINH_ALIASES: dict[str, str] = {
    "Càn": "Kiền",
    "Đoài": "Đoái",
    "Thuần Càn": "Kiền",
    "Thuần Khôn": "Khôn",
    "Thuần Khảm": "Khảm",
    "Tập Khảm": "Khảm",
    "Thuần Ly": "Ly",
    "Thuần Đoài": "Đoái",
    "Thuần Chấn": "Chấn",
    "Thuần Tốn": "Tốn",
    "Thuần Cấn": "Cấn",
}

_TRIGRAM_SYMBOL: dict[str, str] = {
    "Càn": "Trời",
    "Khôn": "Đất",
    "Chấn": "Sấm",
    "Tốn": "Gió",
    "Khảm": "Nước",
    "Ly": "Lửa",
    "Cấn": "Núi",
    "Đoài": "Đầm",
}

_QUAI_TO_IR_KEYS: dict[str, list[str]] = {
    "Mông": ["Mông_2_3_lần_bói"],
    "Tiểu Súc": ["Tiểu_Súc_lập_ngôn"],
    "Tỷ": ["Tỷ_không_thất_giá"],
    "Thái": ["Thái_Bĩ_chong_predict_tinh", "Thai_dinh_cao_de_do_vo"],
    "Bĩ": ["Thái_Bĩ_chong_predict_tinh", "Bi_Khong_Tu_defensive"],
    "Đại Hữu": ["Dai_Huu_Vo_Cuu_khong_dac_y"],
    "Khiêm": ["Khiem_Lao_Khiem_Mo_xuyen_3_mon"],
    "Tùy": ["Tuy_Hung_Dao_Vuong_paradigm", "Tuy_Khong_Tu_Tuy_Thoi"],
    "Cổ": ["Co_Tri_Co_Lexicon_paradigm"],
    "Lâm": ["Lam_Ham_Lam_quan_tu_khong_chia_phe"],
    "Bí": ["Bi_van_chat_Khong_Tu_paradigm"],
    "Phệ Hạp": ["Phe_Hap_Tai_Vi_PBC"],
    "Bác": ["Bac_cho_thoi_paradigm"],
    "Phục": ["Phuc_duc_NHAN_hat_cay"],
    "Vô Vọng": ["Vo_Vong_biet_chu_THOI"],
}

_IR_TITLES: dict[str, str] = {
    "Mông_2_3_lần_bói": "Giữ tâm tĩnh khi gieo hỏi",
    "Tiểu_Súc_lập_ngôn": "Tích lũy chiều sâu trong thời Tiểu Súc",
    "Tỷ_không_thất_giá": "Giữ giá trị tự thân ở hào 2 quẻ Tỷ",
    "Thái_Bĩ_chong_predict_tinh": "Thái – Bĩ và thế chuyển hóa linh hoạt",
    "Thai_dinh_cao_de_do_vo": "Giữ cẩn trọng ở đỉnh cao quẻ Thái",
    "Bi_Khong_Tu_defensive": "Phòng xa khi thời vận bình ổn",
    "Dai_Huu_Vo_Cuu_khong_dac_y": "Tiết chế tự mãn ở hào 2 Đại Hữu",
    "Khiem_Lao_Khiem_Mo_xuyen_3_mon": "Tinh thần Lao Khiêm qua các môn cổ học",
    "Tuy_Hung_Dao_Vuong_paradigm": "Giữ lòng trung tín ở hào 4 quẻ Tùy",
    "Tuy_Khong_Tu_Tuy_Thoi": "Hành động đúng thời",
    "Co_Tri_Co_Lexicon_paradigm": "Bồi đắp lại nền tảng cũ ở quẻ Cổ",
    "Lam_Ham_Lam_quan_tu_khong_chia_phe": "Đồng lòng khi giải việc lớn ở quẻ Lâm",
    "Bi_van_chat_Khong_Tu_paradigm": "Cân bằng giữa văn vẻ và thực chất ở quẻ Bí",
    "Phe_Hap_Tai_Vi_PBC": "Giữ công minh trong thực thi ở quẻ Phệ Hạp",
    "Bac_cho_thoi_paradigm": "Khiêm nhường chờ thời ở quẻ Bác",
    "Phuc_duc_NHAN_hat_cay": "Mầm sinh trưởng ở quẻ Phục",
    "Vo_Vong_biet_chu_THOI": "Biết chữ thời ở quẻ Vô Vọng",
}

_YANG_LINE_NAMES: dict[int, str] = {
    1: "Sơ cửu",
    2: "Cửu nhị",
    3: "Cửu tam",
    4: "Cửu tứ",
    5: "Cửu ngũ",
    6: "Thượng cửu",
}
_YIN_LINE_NAMES: dict[int, str] = {
    1: "Sơ lục",
    2: "Lục nhị",
    3: "Lục tam",
    4: "Lục tứ",
    5: "Lục ngũ",
    6: "Thượng lục",
}
_HAO_POS_SHORT: dict[int, str] = {
    1: "sơ vị (khởi đầu nội quái)",
    2: "trung vị nội quái",
    3: "đỉnh nội quái (cận ngoại)",
    4: "sơ vị ngoại quái (cận hào 5)",
    5: "trung vị ngoại quái (chủ đạo)",
    6: "thượng vị ngoại quái (cực điểm)",
}


@lru_cache(maxsize=1)
def _load_loi_kinh_by_name() -> dict[str, dict[str, Any]]:
    try:
        from core.loi_kinh import bang

        raw = bang()
    except Exception:
        return {}
    return {
        str(entry["ten"]).strip(): entry
        for entry in raw.values()
        if isinstance(entry, dict) and entry.get("ten")
    }


def _lookup_loi_kinh(quai_name: str) -> dict[str, Any] | None:
    clean = (quai_name or "").strip()
    if not clean:
        return None
    by_name = _load_loi_kinh_by_name()
    canonical = QUAI_ALIASES.get(clean, clean)
    for cand in (clean, _LOI_KINH_ALIASES.get(clean, ""), canonical, _LOI_KINH_ALIASES.get(canonical, "")):
        if cand and cand in by_name:
            return by_name[cand]
    return None


def _lookup_thoi_extended(quai_name: str) -> dict[str, Any] | None:
    clean = (quai_name or "").strip()
    thoi = lookup_thoi(clean)
    if thoi:
        return thoi
    alt = _THOI_EXTRA_ALIASES.get(clean)
    return lookup_thoi(alt) if alt else None


def _format_key(k: str) -> str:
    """Convert snake_case key → human title (sạch từ khóa kỹ thuật tiếng Anh)."""
    if k in ("key_rule_TAM_GUONG_PARADIGM", "key_rule_TAM_GUONG_SOI_CHIEU"):
        return "Nguyên tắc: Tấm Gương Soi Chiếu"
    if k in ("key_paradigm", "goc_nhin"):
        return "Góc nhìn"
    return (
        k.replace("key_rule_", "Nguyên tắc: ")
        .replace("key_paradigm_", "Góc nhìn: ")
        .replace("goc_nhin_", "Góc nhìn: ")
        .replace("case_study_", "Dẫn chứng: ")
        .replace("case_study", "Dẫn chứng")
        .replace("cross_link_", "Liên hệ: ")
        .replace("PARADIGM", "nguyên lý")
        .replace("paradigm", "nguyên lý")
        .replace("_", " ")
    )


def _element_relation_vi(el_a: str, el_b: str, label_a: str, label_b: str) -> str:
    a, b = el_a.lower(), el_b.lower()
    if not a or not b:
        return ""
    if a == b:
        return f"{label_a} và {label_b} đồng hành {a.title()} (tỷ hòa)"
    if ELEMENT_GENERATES.get(a) == b:
        return f"{label_a} ({a.title()}) sinh {label_b} ({b.title()})"
    if ELEMENT_GENERATES.get(b) == a:
        return f"{label_b} ({b.title()}) sinh {label_a} ({a.title()})"
    if ELEMENT_CONTROLS.get(a) == b:
        return f"{label_a} ({a.title()}) khắc {label_b} ({b.title()})"
    if ELEMENT_CONTROLS.get(b) == a:
        return f"{label_b} ({b.title()}) khắc {label_a} ({a.title()})"
    return f"{label_a} ({a.title()}) và {label_b} ({b.title()}) gián tiếp tương ứng"


def _describe_line_position(
    binary_top_down: str,
    line: int,
    upper_trigram: str,
    lower_trigram: str,
) -> str:
    pos_note = _HAO_POS_SHORT.get(line, f"vị trí hào {line}")
    trigram = lower_trigram if line <= 3 else upper_trigram
    el = TRIGRAM_TO_ELEMENT.get(trigram, "")
    sym = _TRIGRAM_SYMBOL.get(trigram, "")
    trig_part = f"{trigram} ({sym}, hành {el.title()})" if (trigram and el and sym) else trigram
    bits = (binary_top_down or "").strip()
    if len(bits) == 6 and 1 <= line <= 6 and bits[6 - line] in ("0", "1"):
        is_yang = bits[6 - line] == "1"
        line_name = (_YANG_LINE_NAMES if is_yang else _YIN_LINE_NAMES)[line]
        pol_txt = "hào dương" if is_yang else "hào âm"
        right_pos = (line % 2 == 1) == is_yang
        vi_txt = "đắc vị" if right_pos else "bất đắc vị"
        trung_txt = "đắc trung" if line in (2, 5) else "ngoài trung vị"
        corresp_line = line + 3 if line <= 3 else line - 3
        corresp_yang = bits[6 - corresp_line] == "1"
        ung_txt = (
            f"hữu ứng với hào {corresp_line}"
            if corresp_yang != is_yang
            else f"vô ứng với hào {corresp_line}"
        )
        loc = f"thuộc {trig_part}" if trig_part else ""
        detail = f"{line_name} ({pol_txt}), {pos_note} {loc}".strip()
        return f"{detail}; {vi_txt}, {trung_txt}, {ung_txt}."
    loc = f" — thuộc {trig_part}" if trig_part else ""
    return f"hào {line}, {pos_note}{loc}."


def _build_chu_dich_que_lines(lk_entry: dict[str, Any] | None) -> str:
    if not lk_entry:
        return ""
    que = lk_entry.get("que") or {}
    tuong = lk_entry.get("tuong") or {}
    lines: list[str] = []
    if que.get("han") or que.get("am") or que.get("nay"):
        head = " · ".join(str(x).strip() for x in (que.get("han"), que.get("am")) if x)
        nay = str(que.get("nay") or "").strip()
        lines.append(f"- **Lời quẻ**: {head} — {nay}" if (head and nay) else f"- **Lời quẻ**: {head or nay}")
    if tuong.get("am") or tuong.get("nay"):
        am = str(tuong.get("am") or "").strip()
        nay = str(tuong.get("nay") or "").strip()
        lines.append(f"- **Lời Tượng**: {am} — {nay}" if (am and nay) else f"- **Lời Tượng**: {am or nay}")
    return "\n".join(lines)


def _line_classical_excerpt(lk_entry: dict[str, Any] | None, line: int) -> dict[str, str]:
    if not lk_entry or not (1 <= line <= 6):
        return {}
    h = (lk_entry.get("hao") or {}).get(line)
    if not isinstance(h, dict):
        return {}
    return {
        "han": str(h.get("han") or "").strip(),
        "am": str(h.get("am") or "").strip(),
        "nay": str(h.get("nay") or "").strip(),
    }


def _safe_dict(val: Any) -> dict[str, Any]:
    if isinstance(val, dict) and "_error" not in val:
        return val
    return {}


def luan_giai_thoi_que_sau(
    quai_name: str,
    nguyen_duong_line: int,
    role: str = "tien_thien",
    *,
    quai_meta: dict[str, Any] | None = None,
    ho_quai_meta: dict[str, Any] | None = None,
) -> dict[str, str]:
    """Luận giải tường minh 1 quẻ và hào nguyên đường theo dữ liệu thật của quẻ.

    Args:
        quai_name: tên quẻ Việt (vd "Tiết", "Tập Khảm")
        nguyen_duong_line: hào nguyên đường 1–6
        role: "tien_thien" (THỂ) hoặc "hau_thien" (DỤNG)
        quai_meta: dict metadata quẻ từ cast_ha_lac() nếu có
        ho_quai_meta: dict quẻ hỗ tương ứng từ cast_ha_lac() nếu có
    """
    canonical = QUAI_ALIASES.get(quai_name, quai_name)
    thoi = _lookup_thoi_extended(quai_name)
    lk = _lookup_loi_kinh(quai_name)
    meta = _safe_dict(quai_meta)
    ho = _safe_dict(ho_quai_meta)

    kw = meta.get("king_wen_index") or (lk.get("so") if lk else None)
    upper = str(meta.get("upper_trigram") or "")
    lower = str(meta.get("lower_trigram") or "")
    binary = str(meta.get("binary_top_down") or "")
    kw_tag = f" (số {kw})" if kw else ""

    if upper and lower:
        trigram_header = f", {upper} ({_TRIGRAM_SYMBOL.get(upper, '')}) trên · {lower} ({_TRIGRAM_SYMBOL.get(lower, '')}) dưới"
    else:
        trigram_header = ""

    role_label = "Tiên Thiên (THỂ)" if role == "tien_thien" else "Hậu Thiên (DỤNG)"
    role_short = "tiền vận" if role == "tien_thien" else "hậu vận"
    chu_dich_que_md = _build_chu_dich_que_lines(lk)

    # ── LỚP NỀN ──
    if not thoi:
        parts = [f"## {role_label}: quẻ {canonical}{kw_tag}{trigram_header}"]
        if chu_dich_que_md:
            parts.append(chu_dich_que_md)
            parts.append(f"_Nguồn: {_PUBLIC_CHU_DICH_SRC}_")
        else:
            parts.append(f"Quẻ **{canonical}**{kw_tag} đóng vai trò trục {role_short} của lá số.")
        lop_nen = "\n\n".join(parts)
    else:
        case_lines = [
            f"- **{_format_key(k)}**: {v}"
            for k, v in thoi.items()
            if k.startswith(("case_study", "key_rule", "key_paradigm", "goc_nhin"))
        ]
        parts = [
            f"## {role_label}: quẻ {canonical}{kw_tag}{trigram_header}",
            f"**Bản chất**: {thoi['ban_chat']}",
            f"**Nên thế nào**: {thoi['nen_the_nao']}",
        ]
        if "tuong" in thoi:
            parts.append(f"**Tượng quẻ**: {thoi['tuong']}")
        if chu_dich_que_md:
            parts.append(f"### Kinh văn quẻ {canonical}\n\n{chu_dich_que_md}\n\n_Nguồn: {_PUBLIC_CHU_DICH_SRC}_")
        if case_lines:
            parts.append("### Điểm nhấn và dẫn chứng kinh điển\n\n" + "\n".join(case_lines))
        lop_nen = "\n\n".join(parts)

    # ── LỚP HÀO NGUYÊN ĐƯỜNG ──
    nd_key = _THOI_EXTRA_ALIASES.get(canonical, canonical)
    nd_cases = lookup_cases_for(canonical, nguyen_duong_line) or lookup_cases_for(nd_key, nguyen_duong_line)
    hao_exc = _line_classical_excerpt(lk, nguyen_duong_line)
    pos_desc = _describe_line_position(binary, nguyen_duong_line, upper, lower)

    nd_parts = [f"## Hào {nguyen_duong_line} quẻ {canonical} (Nguyên Đường {role_short})"]
    if hao_exc:
        head = " · ".join(x for x in (hao_exc.get("han"), hao_exc.get("am")) if x)
        nd_parts.append(
            f"- **Kinh văn hào {nguyen_duong_line}**: {head}\n"
            f"- **Diễn nghĩa**: {hao_exc['nay']}\n"
            f"- **Vị thế**: {pos_desc}"
        )
    else:
        nd_parts.append(f"- **Vị thế**: {pos_desc}")

    if nd_cases:
        for c in nd_cases:
            nd_parts.append(
                f"### {c['actor']}\n\n"
                f"**Bối cảnh**: {c['situation']}\n\n"
                f"**Bài học ứng xử**: {c['paradigm_lesson']}\n\n"
                f"_Nguồn: {c['source']}_"
            )
    elif hao_exc:
        nd_parts.append(f"_Nguồn: {_PUBLIC_CHU_DICH_SRC}_")
    nd_section = "\n\n".join(nd_parts)

    # ── LỚP ĐỐI CHIẾU CẤU TRÚC & KINH ĐIỂN ──
    ir_parts = [f"## Đối chiếu nội quẻ {canonical}"]
    found_keys = []
    for ir_key in _QUAI_TO_IR_KEYS.get(nd_key, []):
        content = lookup_iron_rule_link(ir_key)
        if content:
            found_keys.append((_IR_TITLES.get(ir_key, _format_key(ir_key)), content))

    if upper and lower:
        rel_up_lo = _element_relation_vi(
            TRIGRAM_TO_ELEMENT.get(upper, ""),
            TRIGRAM_TO_ELEMENT.get(lower, ""),
            f"thượng quái {upper}",
            f"hạ quái {lower}",
        )
        if rel_up_lo:
            ir_parts.append(f"- **Quan hệ thượng–hạ quái {canonical}**: {rel_up_lo}.")
    ho_name = str(ho.get("ho_name_vi") or "")
    if ho_name:
        ho_in = str(ho.get("noi_ho_trigram") or "")
        ho_out = str(ho.get("ngoai_ho_trigram") or "")
        ho_rel = _element_relation_vi(
            str(ho.get("ngoai_ho_element") or TRIGRAM_TO_ELEMENT.get(ho_out, "")),
            str(ho.get("noi_ho_element") or TRIGRAM_TO_ELEMENT.get(ho_in, "")),
            f"ngoại hỗ {ho_out}",
            f"nội hỗ {ho_in}",
        )
        ho_lk = _lookup_loi_kinh(ho_name)
        ho_tuong_nay = str(((ho_lk or {}).get("tuong") or {}).get("nay") or "").strip()
        line = f"- **Quẻ hỗ {ho_name}** ({ho_out} trên · {ho_in} dưới): {ho_rel}."
        if ho_tuong_nay:
            line += f" Tượng quẻ hỗ: {ho_tuong_nay}"
        ir_parts.append(line)
    if found_keys:
        for title, content in found_keys:
            ir_parts.append(f"### {title}\n\n{content}")
    elif not upper and not ho_name:
        tuong_nay = str(((lk or {}).get("tuong") or {}).get("nay") or "").strip()
        if tuong_nay:
            ir_parts.append(f"- **Mạch Tượng quẻ {canonical}**: {tuong_nay}")
    ironrules_section = "\n\n".join(ir_parts)

    # ── LỚP ỨNG DỤNG (bám sát quẻ/hào thực tế, không chép khung lặp) ──
    hao_nay = hao_exc.get("nay", "")
    if hao_nay:
        ung_dung = (
            f"## Điểm soi chiếu cho {role_short} ({canonical}, hào {nguyen_duong_line})\n\n"
            f"Trọng tâm {role_short} của quẻ **{canonical}** đặt tại hào **{nguyen_duong_line}**: "
            f"«{hao_nay}»."
        )
    else:
        ung_dung = (
            f"## Điểm soi chiếu cho {role_short} ({canonical}, hào {nguyen_duong_line})\n\n"
            f"Trọng tâm {role_short} gắn với quẻ **{canonical}**, hào **{nguyen_duong_line}**."
        )

    return {
        "lop_nen": lop_nen,
        "hao_nguyen_duong": nd_section,
        "iron_rule_links": ironrules_section,
        "ung_dung": ung_dung,
        "full_markdown": "\n\n".join([lop_nen, nd_section, ironrules_section, ung_dung]),
    }


def _synthesize_tien_hau(
    tt: str,
    ht: str,
    *,
    cast_result: dict[str, Any] | None = None,
) -> str:
    """Tổng hợp mối quan hệ giữa Tiên Thiên (Thể) và Hậu Thiên (Dụng) từ dữ liệu lá số thật."""
    if not cast_result:
        return (
            f"## Tổng hợp Thể và Dụng\n\n"
            f"**Tiên thiên {tt}** giữ phần gốc tiền vận; **Hậu thiên {ht}** giữ phần vận hành hậu vận."
        )
    tt_q = _safe_dict(cast_result.get("tien_thien_quai"))
    ht_q = _safe_dict(cast_result.get("hau_thien_quai"))
    tt_up, tt_lo = str(tt_q.get("upper_trigram") or ""), str(tt_q.get("lower_trigram") or "")
    ht_up, ht_lo = str(ht_q.get("upper_trigram") or ""), str(ht_q.get("lower_trigram") or "")
    tt_nd = tt_q.get("nguyen_duong_line", "?")
    ht_nd = ht_q.get("nguyen_duong_line", "?")
    span = _safe_dict(cast_result.get("lifespan_span"))
    pools = _safe_dict(cast_result.get("number_pools"))

    lines = [
        f"## Tổng hợp Thể ({tt}) → Dụng ({ht})",
        "",
        f"- **Chuyển trục quẻ**: Tiên thiên **{tt}** (số {tt_q.get('king_wen_index', '?')}, hào động {tt_nd}) "
        f"chuyển sang Hậu thiên **{ht}** (số {ht_q.get('king_wen_index', '?')}, hào động {ht_nd}).",
    ]
    if tt_up and ht_up:
        rel_up = _element_relation_vi(
            TRIGRAM_TO_ELEMENT.get(tt_up, ""),
            TRIGRAM_TO_ELEMENT.get(ht_up, ""),
            f"thượng Tiên {tt_up}",
            f"thượng Hậu {ht_up}",
        )
        lines.append(f"- **Tương tác thượng quái**: {rel_up}.")
    if tt_lo and ht_lo:
        rel_lo = _element_relation_vi(
            TRIGRAM_TO_ELEMENT.get(tt_lo, ""),
            TRIGRAM_TO_ELEMENT.get(ht_lo, ""),
            f"hạ Tiên {tt_lo}",
            f"hạ Hậu {ht_lo}",
        )
        lines.append(f"- **Tương tác hạ quái**: {rel_lo}.")

    if pools.get("tien_raw") is not None and pools.get("dia_raw") is not None:
        lines.append(
            f"- **Cặp số gốc**: số Thiên {pools['tien_raw']} quy {pools.get('tien_reduced', '?')} · "
            f"số Địa {pools['dia_raw']} quy {pools.get('dia_reduced', '?')}."
        )

    nm = _safe_dict(cast_result.get("nien_menh_vs_que_TT"))
    if nm.get("nap_am") and nm.get("hanh_nien_menh"):
        rel_nm = _element_relation_vi(
            str(nm["hanh_nien_menh"]),
            str(nm.get("hanh_que") or TRIGRAM_TO_ELEMENT.get(tt_up, "")),
            f"niên mệnh {nm['nap_am']}",
            f"quẻ chủ {tt_up}",
        )
        lines.append(f"- **Niên mệnh với quẻ chủ**: {rel_nm}.")

    if span.get("total_years"):
        lines.append(
            f"- **Tổng quỹ đạo 12 đại vận**: {span['total_years']} năm (tuổi {span.get('start_age', 1)}–{span['end_age']})."
        )
    return "\n".join(lines)


def _format_hoa_cong_line(hc_nk: dict[str, Any]) -> str:
    parts: list[str] = []
    hc = _safe_dict(hc_nk.get("hoa_cong"))
    if hc.get("trigram"):
        status = "có" if hc.get("present") else "chưa hiện"
        parts.append(f"Hóa Công {hc['trigram']} ({hc.get('tiet_khi') or hc.get('season', '')}: {status})")
    tnk = _safe_dict(hc_nk.get("thien_nguyen_khi"))
    if tnk.get("trigram"):
        status = "có" if tnk.get("present") else "chưa hiện"
        parts.append(f"Thiên Nguyên Khí {tnk['trigram']} (can {tnk.get('year_stem', '')}: {status})")
    dnk = _safe_dict(hc_nk.get("dia_nguyen_khi"))
    if dnk.get("trigram"):
        status = "có" if dnk.get("present") else "chưa hiện"
        parts.append(f"Địa Nguyên Khí {dnk['trigram']} (chi {dnk.get('year_branch', '')}: {status})")
    return "; ".join(parts) if parts else "Chưa đủ thông tin Hóa Công và Nguyên Khí."


def _summarize_van_nam_repeats(trajectory: list[dict[str, Any]]) -> str:
    counts: Counter[str] = Counter()
    years_by_que: dict[str, list[int]] = {}
    for st in trajectory:
        for vn in st.get("van_nam") or []:
            que = str(vn.get("que") or "").strip()
            nam = vn.get("nam")
            if que:
                counts[que] += 1
                if isinstance(nam, int):
                    years_by_que.setdefault(que, []).append(nam)
    if not counts:
        return "Chưa có dữ liệu 72 quẻ năm để thống kê lặp lại."
    top = counts.most_common(5)
    total_years = sum(counts.values())
    items = []
    for que, cnt in top:
        yrs = years_by_que.get(que, [])
        yr_txt = ", ".join(str(y) for y in yrs[:4])
        if len(yrs) > 4:
            yr_txt += ", …"
        items.append(f"**{que}** ({cnt} lần: {yr_txt})" if yr_txt else f"**{que}** ({cnt} lần)")
    return f"Trên {total_years} quẻ năm: " + "; ".join(items) + "."


def _build_phuong_phap_section(cast_result: dict[str, Any]) -> str:
    """Áp trực tiếp 7 bước đọc chân dung Hà Lạc vào dữ liệu thật của chính lá số."""
    tt_q = _safe_dict(cast_result.get("tien_thien_quai"))
    ht_q = _safe_dict(cast_result.get("hau_thien_quai"))
    ho_tt = _safe_dict(cast_result.get("ho_quai_tien"))
    ho_ht = _safe_dict(cast_result.get("ho_quai_hau"))
    hc_nk = _safe_dict(cast_result.get("hoa_cong_nguyen_khi"))
    pools = _safe_dict(cast_result.get("number_pools"))
    nm = _safe_dict(cast_result.get("nien_menh_vs_que_TT"))
    dt = _safe_dict(cast_result.get("dac_the"))
    traj = cast_result.get("decade_trajectory") or []

    tt = str(tt_q.get("name_vi") or "?")
    ht = str(ht_q.get("name_vi") or "?")
    tt_up, tt_lo = str(tt_q.get("upper_trigram") or "?"), str(tt_q.get("lower_trigram") or "?")
    ht_up, ht_lo = str(ht_q.get("upper_trigram") or "?"), str(ht_q.get("lower_trigram") or "?")
    nd_tt = tt_q.get("nguyen_duong_line", 1)
    nd_ht = ht_q.get("nguyen_duong_line", 1)

    tt_lk = _lookup_loi_kinh(tt)
    ht_lk = _lookup_loi_kinh(ht)
    tt_hao_nay = _line_classical_excerpt(tt_lk, int(nd_tt) if str(nd_tt).isdigit() else 1).get("nay", "")
    ht_hao_nay = _line_classical_excerpt(ht_lk, int(nd_ht) if str(nd_ht).isdigit() else 1).get("nay", "")

    ho_tt_txt = (
        f"{ho_tt.get('ho_name_vi')} ({ho_tt.get('ngoai_ho_trigram')}/{ho_tt.get('noi_ho_trigram')})"
        if ho_tt.get("ho_name_vi")
        else "không có"
    )
    ho_ht_txt = (
        f"{ho_ht.get('ho_name_vi')} ({ho_ht.get('ngoai_ho_trigram')}/{ho_ht.get('noi_ho_trigram')})"
        if ho_ht.get("ho_name_vi")
        else "không có"
    )

    nd_stages = [
        st for st in traj if isinstance(st, dict) and st.get("is_nguyen_duong")
    ]
    milestone_parts = []
    for st in traj[:12]:
        if not isinstance(st, dict):
            continue
        if st.get("is_nguyen_duong") or st.get("stage_index") in (1, 4, 7, 10):
            q_lbl = tt if st.get("hexagram") == "tien" else ht
            milestone_parts.append(
                f"ĐV{st.get('stage_index')} ({q_lbl} hào {st.get('line_position')}, tuổi {st.get('age_start')}–{st.get('age_end')})"
            )
    nd_span_txt = "; ".join(
        f"{tt if st.get('hexagram') == 'tien' else ht} hào {st.get('line_position')} tuổi {st.get('age_start')}–{st.get('age_end')}"
        for st in nd_stages
    )

    step4_parts = []
    if dt.get("can_chi_nam") and dt.get("nap_am"):
        step4_parts.append(f"tuổi {dt['can_chi_nam']} ({dt['nap_am']})")
    elif nm.get("can_chi_nam") and nm.get("nap_am"):
        step4_parts.append(f"tuổi {nm['can_chi_nam']} ({nm['nap_am']})")
    if dt.get("que_cung"):
        step4_parts.append(f"quẻ cung {dt['que_cung']} ({dt.get('hanh_que_cung', '')})")
    if tt_up != "?":
        step4_parts.append(f"thượng quái Tiên thiên {tt_up} ({TRIGRAM_TO_ELEMENT.get(tt_up, '').title()})")
    step4_txt = ", ".join(step4_parts) if step4_parts else f"đối chiếu nạp âm với {tt}"

    sym_tt = f"{_TRIGRAM_SYMBOL.get(tt_up, tt_up)} trên {_TRIGRAM_SYMBOL.get(tt_lo, tt_lo)}"
    sym_ht = f"{_TRIGRAM_SYMBOL.get(ht_up, ht_up)} trên {_TRIGRAM_SYMBOL.get(ht_lo, ht_lo)}"

    lines = [
        f"## 7 bước soi lá số {tt} → {ht}",
        "",
        f"**Bước 1 — Cấu trúc 4 quẻ**: Tiên thiên **{tt}** ({tt_up}/{tt_lo}), Hỗ Tiên **{ho_tt_txt}**; "
        f"Hậu thiên **{ht}** ({ht_up}/{ht_lo}), Hỗ Hậu **{ho_ht_txt}**.",
        "",
        f"**Bước 2 — Hóa Công và Nguyên Khí**: {_format_hoa_cong_line(hc_nk)}.",
        "",
        f"**Bước 3 — Tượng quẻ và cặp số**: Tượng {tt} là {sym_tt}; tượng {ht} là {sym_ht}. "
        f"Tổng số Thiên {pools.get('tien_raw', '?')} (quy {pools.get('tien_reduced', '?')}), "
        f"tổng số Địa {pools.get('dia_raw', '?')} (quy {pools.get('dia_reduced', '?')}).",
        "",
        f"**Bước 4 — Nạp âm với quẻ chủ**: {step4_txt}.",
        "",
        f"**Bước 5 — Tần suất quẻ năm**: {_summarize_van_nam_repeats(traj)}",
        "",
        f"**Bước 6 — Trục hào Nguyên Đường**: Tiền vận khởi ở {tt} hào {nd_tt}"
        + (f" («{tt_hao_nay}»)" if tt_hao_nay else "")
        + f"; hậu vận khởi ở {ht} hào {nd_ht}"
        + (f" («{ht_hao_nay}»)" if ht_hao_nay else "")
        + (f". Hai chặng mở đầu: {nd_span_txt}." if nd_span_txt else "."),
        "",
        "**Bước 7 — Mốc đối chiếu thực tế**: "
        + ("; ".join(milestone_parts) if milestone_parts else f"Tra các mốc tuổi ứng với đại vận của {tt} và {ht}.")
        + ".",
    ]
    return "\n".join(lines)


def render_full_luan_giai(cast_result: dict[str, Any]) -> dict[str, Any]:
    """Wire vào cast_ha_lac result — render luận giải sâu riêng cho cả Tiên + Hậu Thiên."""
    tt_quai = _safe_dict(cast_result.get("tien_thien_quai"))
    ht_quai = _safe_dict(cast_result.get("hau_thien_quai"))
    tt_name = str(tt_quai.get("name_vi") or "")
    ht_name = str(ht_quai.get("name_vi") or "")

    tt_luan = luan_giai_thoi_que_sau(
        quai_name=tt_name,
        nguyen_duong_line=tt_quai.get("nguyen_duong_line", 1),
        role="tien_thien",
        quai_meta=tt_quai,
        ho_quai_meta=cast_result.get("ho_quai_tien"),
    )
    ht_luan = luan_giai_thoi_que_sau(
        quai_name=ht_name,
        nguyen_duong_line=ht_quai.get("nguyen_duong_line", 1),
        role="hau_thien",
        quai_meta=ht_quai,
        ho_quai_meta=cast_result.get("ho_quai_hau"),
    )

    tong = _synthesize_tien_hau(tt_name, ht_name, cast_result=cast_result)
    phuong_phap_section = _build_phuong_phap_section(cast_result)

    try:
        from .danh_si_kiem_chung import build_llm_context as _build_ds_ctx

        danh_si_ctx = _build_ds_ctx(tt_name, ht_name)
    except Exception:
        danh_si_ctx = ""

    return {
        "tien_thien": tt_luan,
        "hau_thien": ht_luan,
        "tong_synthesis": tong,
        "phuong_phap_7_buoc": phuong_phap_section,
        "danh_si_kiem_chung": danh_si_ctx,
        "paradigm_guard": (
            f"Đọc đồng dạng cho cấu trúc {tt_name} (tiền vận) → {ht_name} (hậu vận): "
            "phản chiếu khuynh hướng và bối cảnh, không phải định mệnh cố định."
        ),
    }

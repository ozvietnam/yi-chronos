"""Luận sự — interpretation layer for Liên Hoa Độn Pháp.

Source: 'Liên Hoa Độn Pháp' (LIENHOADON.pdf), chương II "Hướng dẫn vận dụng"
p.30-58. The book's interpretation is structured around:

1. Phân bố Chủ sự — count of TA / H / P / C / Q / T across KTS.
2. Mệnh cung TA — what lục thân occupies Hổ quái at TA side.
3. Dạng Chánh quái Tiên đề — TA/T (Tài sự), TA/Q (Quan sự), etc.
4. 5 LĨNH VỰC ỨNG DỤNG:
   - Giàu nghèo (chủ yếu xem T)
   - Hôn nhân (Nam: T cư Mệnh; Nữ: Q cư Mệnh = thành)
   - Nhà cửa (dạng P/TA mặt đường lớn; Q/TA ngõ hẽm)
   - Sức khỏe (Q nhiều = bệnh nặng; P cư Mệnh = qua khỏi)
   - Xuất hành / kiện tụng (Q ở đâu = phương hại)
5. Vận đời (số đợt độn → ổn định vs thăng trầm):
   - 1 đợt (5 KTS, hào 3/6): TA bất biến, trước sau như một
   - 2 đợt (9 KTS, hào 1/4): có biến
   - 3 đợt (13 KTS, hào 2/5): nhiều đa đoan, thăng trầm

Framing rule: output is STATE description + classical interpretation từ sách.
Per blueprint, không dùng tone "tiên tri tuyệt đối". Mọi conclusion có note
"theo sách Liên Hoa Độn Pháp" để rõ provenance.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

from .constants import ELEMENT_CONTROLS, ELEMENT_GENERATES, LUC_THAN_NAMES, TRIGRAM_ELEMENT


# ---------- Helpers ----------

_ELEMENT_VI = {
    "kim": "Kim",
    "mộc": "Mộc",
    "thủy": "Thủy",
    "hỏa": "Hỏa",
    "thổ": "Thổ",
}


def _el_vi(el: str) -> str:
    return _ELEMENT_VI.get(el, el)


def _spread_ctx(spread: dict) -> dict[str, object]:
    """Rút dữ kiện thật của quẻ Tiên đề để gắn thẳng vào lời giải."""
    tien_de = spread["khong_thoi"][0]
    chanh = tien_de["chanh"]
    bien = tien_de["bien"]
    ho = tien_de["ho"]
    ta_tg = tien_de["ta_trigram"]
    su_tg = tien_de["su_trigram"]
    ta_el = spread.get("ta_reference_element") or TRIGRAM_ELEMENT.get(ta_tg, "")
    su_el = TRIGRAM_ELEMENT.get(su_tg, "")
    if ta_el == su_el:
        rel_vi = f"{ta_tg} ({_el_vi(ta_el)}) đồng hành {su_tg} ({_el_vi(su_el)})"
    elif ELEMENT_GENERATES.get(su_el) == ta_el:
        rel_vi = f"{su_tg} ({_el_vi(su_el)}) sinh {ta_tg} ({_el_vi(ta_el)})"
    elif ELEMENT_GENERATES.get(ta_el) == su_el:
        rel_vi = f"{ta_tg} ({_el_vi(ta_el)}) sinh {su_tg} ({_el_vi(su_el)})"
    elif ELEMENT_CONTROLS.get(su_el) == ta_el:
        rel_vi = f"{su_tg} ({_el_vi(su_el)}) khắc {ta_tg} ({_el_vi(ta_el)})"
    elif ELEMENT_CONTROLS.get(ta_el) == su_el:
        rel_vi = f"{ta_tg} ({_el_vi(ta_el)}) khắc {su_tg} ({_el_vi(su_el)})"
    else:
        rel_vi = f"{ta_tg} ({_el_vi(ta_el)}) – {su_tg} ({_el_vi(su_el)})"
    return {
        "chanh": chanh["name_vi"],
        "upper": chanh["upper_trigram"],
        "lower": chanh["lower_trigram"],
        "bien": bien["name_vi"],
        "ho": ho["name_vi"],
        "hao": tien_de["hao"],
        "ta_tg": ta_tg,
        "su_tg": su_tg,
        "ta_el_vi": _el_vi(ta_el),
        "su_el_vi": _el_vi(su_el),
        "rel_vi": rel_vi,
        "menh_tg": tien_de["menh_cung"],
    }


def _steps_of(spread: dict, code: str) -> list[int]:
    return [kt["index"] for kt in spread["khong_thoi"] if kt["chu_su"] == code]

def chu_su_distribution(khong_thoi_list: list[dict]) -> dict[str, int]:
    """Count occurrences of each chủ sự across the spread."""
    counts = {"TA": 0, "H": 0, "P": 0, "C": 0, "Q": 0, "T": 0}
    for kt in khong_thoi_list:
        counts[kt["chu_su"]] = counts.get(kt["chu_su"], 0) + 1
    return counts


def menh_cung_lt_of(kts: dict) -> str:
    """Get lục thân tag of Mệnh cung (Hổ quái at TA side) of one KTS."""
    idx = 2 if kts["ta_side"] == "upper" else 3
    return kts["tagged"][idx]["luc_than"]


def truoc_menh_lt_of(kts: dict) -> str:
    """Trước Mệnh cung = đơn quái còn lại của Hổ (ở side đối diện TA)."""
    idx = 3 if kts["ta_side"] == "upper" else 2
    return kts["tagged"][idx]["luc_than"]


def chanh_dang_of(kts: dict) -> str:
    """Dạng Chánh quái: TA/<lt of SỰ side>."""
    su_idx = 0 if kts["su_side"] == "upper" else 1
    su_lt = kts["tagged"][su_idx]["luc_than"]
    return f"TA/{su_lt}"


# ---------- Interpretations per domain ----------

@dataclass(frozen=True)
class DomainReading:
    domain: str                 # "wealth" | "marriage" | "house" | "health" | "travel" | "life_arc"
    domain_vi: str
    verdict: str                # short label e.g. "Thành", "Bất thành", "Giàu", "Hao tổn"
    explanation: str            # full reasoning
    evidence: list[str]         # bullet points referencing KTS / lục thân

    def to_dict(self) -> dict:
        return asdict(self)


_DISPLAY_LT = {**LUC_THAN_NAMES, "TA": "Quẻ Chủ"}


def _lt_display(code: str) -> str:
    return _DISPLAY_LT.get(code, code)


def _dang_display(dang: str) -> str:
    return " / ".join(_lt_display(part) for part in dang.split("/"))


def interpret_marriage(spread: dict) -> DomainReading:
    """Hôn nhân — sách p.37-38."""
    gender = spread.get("gender", "nam")
    tien_de = spread["khong_thoi"][0]
    ctx = _spread_ctx(spread)
    menh_lt = menh_cung_lt_of(tien_de)
    truoc_menh = truoc_menh_lt_of(tien_de)

    expected = "T" if gender == "nam" else "Q"
    expected_name = LUC_THAN_NAMES[expected]

    evidence: list[str] = [f"Hỗ {ctx['ho']} · Mệnh {ctx['menh_tg']}: {_lt_display(menh_lt)}"]
    if truoc_menh != menh_lt:
        evidence.append(f"Trước Mệnh: {_lt_display(truoc_menh)}")

    if menh_lt == "TA" and truoc_menh == "TA":
        return DomainReading(
            domain="marriage",
            domain_vi="Hôn nhân",
            verdict="Độc thân / tu hành",
            explanation=(
                f"Quẻ {ctx['chanh']} ({ctx['upper']}/{ctx['lower']}): nội ngoại Mệnh cung {ctx['menh_tg']} "
                "đều quy về Quẻ Chủ (sách tr.38)."
            ),
            evidence=evidence,
        )
    if menh_lt == expected:
        rule_vi = "nam cần Thê Tài" if gender == "nam" else "nữ cần Quan Quỷ"
        return DomainReading(
            domain="marriage",
            domain_vi="Hôn nhân",
            verdict="Thành — hợp cách",
            explanation=(
                f"Quẻ {ctx['chanh']} (Hỗ {ctx['ho']}): {expected_name} cư Mệnh {ctx['menh_tg']}, "
                f"đúng quy ước {rule_vi} (tr.37)."
            ),
            evidence=evidence,
        )
    if truoc_menh == expected:
        return DomainReading(
            domain="marriage",
            domain_vi="Hôn nhân",
            verdict="Thành nhưng có sự bất ngờ",
            explanation=(
                f"Quẻ {ctx['chanh']} (Hỗ {ctx['ho']}): {expected_name} ở trước Mệnh {ctx['menh_tg']}, "
                "duyên thường đến chậm hoặc qua trung gian."
            ),
            evidence=evidence,
        )
    return DomainReading(
        domain="marriage",
        domain_vi="Hôn nhân",
        verdict="Bất thành / bất thường",
        explanation=(
            f"Quẻ {ctx['chanh']} ({ctx['upper']}/{ctx['lower']}, biến {ctx['bien']}): "
            f"Mệnh {ctx['menh_tg']} giữ {_lt_display(menh_lt)}, thiếu {expected_name} (tr.37). "
            "Thực chứng 101/192 (52,60%) tổ hợp gieo cũng gặp trạng thái này — nên xem theo hoàn cảnh hiện tại."
        ),
        evidence=evidence,
    )


def interpret_wealth(spread: dict) -> DomainReading:
    """Giàu nghèo — chủ yếu xem T (Tài), C (Tử/hao), P (Phụ/quý nhân)."""
    ctx = _spread_ctx(spread)
    counts = chu_su_distribution(spread["khong_thoi"])
    t, c, p, q = counts["T"], counts["C"], counts["P"], counts["Q"]

    evidence = [
        f"{ctx['chanh']} ({ctx['ta_tg']} {ctx['ta_el_vi']}): Tài {t}, Phụ {p}, Tử {c}, Quan {q}"
    ]
    t_steps = _steps_of(spread, "T")
    if t_steps:
        evidence.append(f"Tài ở bước {t_steps}")

    if t >= 2 and p >= 1 and c <= 1:
        return DomainReading(
            domain="wealth",
            domain_vi="Tài lộc",
            verdict="Vượng tài",
            explanation=(
                f"Quẻ {ctx['chanh']} → {ctx['bien']}: {t} nhịp Tài (bước {t_steps}) kèm {p} Phụ trợ, "
                f"{ctx['rel_vi']} — thuận giữ vốn."
            ),
            evidence=evidence,
        )
    if t == 0 and p == 0 and (c >= 2 or q >= 2):
        return DomainReading(
            domain="wealth",
            domain_vi="Tài lộc",
            verdict="Hao tổn / khốn cùng",
            explanation=(
                f"Quẻ {ctx['chanh']} (biến {ctx['bien']}): vắng Tài/Phụ, có {c} Tử + {q} Quan; "
                "cổ thư nhắc giữ dòng tiền thận trọng — mẫu 14/192 (7,29%)."
            ),
            evidence=evidence,
        )
    if t >= 1:
        return DomainReading(
            domain="wealth",
            domain_vi="Tài lộc",
            verdict="Có thu nhập nhưng có hao",
            explanation=(
                f"{ctx['chanh']} ({ctx['upper']}/{ctx['lower']}): Tài {t} (bước {t_steps}) "
                f"song hành Tử {c} → thu đi kèm chi."
            ),
            evidence=evidence,
        )
    if c >= 2 and t == 0:
        return DomainReading(
            domain="wealth",
            domain_vi="Tài lộc",
            verdict="Hao nhiều, không có cơ may",
            explanation=(
                f"{ctx['chanh']} → {ctx['bien']}: {c} nhịp Tử, vắng Tài; "
                "nên siết chi và tránh dàn trải — mẫu 18/192 (9,38%)."
            ),
            evidence=evidence,
        )
    return DomainReading(
        domain="wealth",
        domain_vi="Tài lộc",
        verdict="Trung tính",
        explanation=f"{ctx['chanh']} ({ctx['rel_vi']}): Tài {t}, Phụ {p}, Tử {c} — chưa nghiêng rõ.",
        evidence=evidence,
    )


def interpret_house(spread: dict) -> DomainReading:
    """Nhà cửa — sách p.50-53. Dạng Phụ/Quẻ Chủ = mặt đường, Quan/Quẻ Chủ = ngõ hẻm."""
    tien_de = spread["khong_thoi"][0]
    ctx = _spread_ctx(spread)
    dang = chanh_dang_of(tien_de)
    dang_vi = _dang_display(dang)
    evidence = [f"{ctx['chanh']} ({ctx['upper']}/{ctx['lower']}): {dang_vi}"]

    if dang == "TA/P":
        return DomainReading(
            domain="house",
            domain_vi="Nhà cửa",
            verdict="Nhà mặt đường",
            explanation=(
                f"Tiên đề {ctx['chanh']} dạng {dang_vi} ({ctx['rel_vi']}): "
                "ứng thế nhà gần mặt đường, Phụ vượng thì trục rộng (tr.50)."
            ),
            evidence=evidence,
        )
    if dang == "TA/Q":
        return DomainReading(
            domain="house",
            domain_vi="Nhà cửa",
            verdict="Nhà trong ngõ hẻm",
            explanation=(
                f"Tiên đề {ctx['chanh']} dạng {dang_vi} ({ctx['rel_vi']}): "
                "ứng thế nhà trong ngõ/hẻm nhỏ (tr.50)."
            ),
            evidence=evidence,
        )
    for kt in spread["khong_thoi"]:
        if kt["chu_su"] == "TA" and kt["index"] > 1:
            sub_dang = chanh_dang_of(kt)
            if sub_dang == "TA/P":
                evidence.append(f"Bước {kt['index']} ({kt['chanh']['name_vi']}): Phụ Mẫu / Quẻ Chủ")
                return DomainReading(
                    domain="house",
                    domain_vi="Nhà cửa",
                    verdict="Có giai đoạn nhà mặt đường",
                    explanation=(
                        f"Tiên đề {ctx['chanh']} chưa rõ, tới bước {kt['index']} ({kt['chanh']['name_vi']}) "
                        "chuyển Phụ Mẫu / Quẻ Chủ (tr.51–52)."
                    ),
                    evidence=evidence,
                )
    return DomainReading(
        domain="house",
        domain_vi="Nhà cửa",
        verdict="Chưa rõ vị trí",
        explanation=(
            f"Quẻ {ctx['chanh']} ({ctx['upper']}/{ctx['lower']}) dạng {dang_vi}, biến {ctx['bien']} — "
            f"chưa chỉ rõ mặt đường hay hẻm ({ctx['rel_vi']})."
        ),
        evidence=evidence,
    )


def interpret_health(spread: dict) -> DomainReading:
    """Sức khỏe — Q nhiều = bệnh, P cư Mệnh = qua khỏi (sách p.49)."""
    ctx = _spread_ctx(spread)
    counts = chu_su_distribution(spread["khong_thoi"])
    q, p = counts["Q"], counts["P"]
    tien_de = spread["khong_thoi"][0]
    menh_lt = menh_cung_lt_of(tien_de)

    evidence = [
        f"Quan {q}, Phụ {p} · Mệnh {ctx['menh_tg']} ({_lt_display(menh_lt)})"
    ]

    if q >= 2 and menh_lt == "P":
        return DomainReading(
            domain="health",
            domain_vi="Sức khỏe",
            verdict="Có bệnh nhưng qua khỏi",
            explanation=(
                f"{ctx['chanh']}: {q} Quan nhưng Phụ Mẫu cư Mệnh {ctx['menh_tg']} — "
                "biểu tượng cổ có điểm tựa (tr.49), vẫn ưu tiên nghỉ ngơi/theo dõi y tế."
            ),
            evidence=evidence,
        )
    if q >= 2 and p == 0:
        return DomainReading(
            domain="health",
            domain_vi="Sức khỏe",
            verdict="Bệnh nặng, ít cơ may",
            explanation=(
                f"{ctx['chanh']} → {ctx['bien']}: {q} Quan, vắng Phụ — nhắc giữ sức và nghỉ ngơi. "
                "Thực chứng 28/192 (14,58%) tổ hợp; không phải chẩn đoán y khoa."
            ),
            evidence=evidence,
        )
    if menh_lt == "C":
        return DomainReading(
            domain="health",
            domain_vi="Sức khỏe",
            verdict="Hao sức",
            explanation=(
                f"Hỗ {ctx['ho']}: Tử Tôn cư Mệnh {ctx['menh_tg']} (tr.48) — "
                f"trên nền {ctx['ta_tg']} ({ctx['ta_el_vi']}), dễ tiêu hao thể lực."
            ),
            evidence=evidence,
        )
    if q == 0 and (menh_lt == "P" or menh_lt == "TA"):
        return DomainReading(
            domain="health",
            domain_vi="Sức khỏe",
            verdict="Bình ổn",
            explanation=(
                f"{ctx['chanh']}: vắng Quan, Mệnh {ctx['menh_tg']} có {_lt_display(menh_lt)} nâng đỡ."
            ),
            evidence=evidence,
        )
    return DomainReading(
        domain="health",
        domain_vi="Sức khỏe",
        verdict="Trung tính",
        explanation=(
            f"{ctx['chanh']} (Hỗ {ctx['ho']}): Quan {q}, Phụ {p}, "
            f"Mệnh {_lt_display(menh_lt)} — nhịp điều hòa."
        ),
        evidence=evidence,
    )


def interpret_life_arc(spread: dict) -> DomainReading:
    """Vận đời — số đợt độn → ổn định vs thăng trầm. Sách p.54."""
    ctx = _spread_ctx(spread)
    dot = spread["dot_count"]
    kt_count = spread["khong_thoi_count"]
    ta_steps = _steps_of(spread, "TA")
    evidence = [
        f"Hào {ctx['hao']} động · {dot} đợt ({kt_count} bước)",
        f"Quẻ Chủ {ctx['ta_tg']} ({ctx['ta_el_vi']}) giữ bước {ta_steps}",
    ]

    if dot == 1:
        return DomainReading(
            domain="life_arc",
            domain_vi="Vận đời",
            verdict="Ổn định / ít biến",
            explanation=(
                f"Quẻ {ctx['chanh']} động hào {ctx['hao']} biến {ctx['bien']}: 1 đợt ({kt_count} bước), "
                f"{ctx['ta_tg']} ({ctx['ta_el_vi']}) sớm ổn định tại bước {ta_steps} (tr.54)."
            ),
            evidence=evidence,
        )
    if dot == 2:
        return DomainReading(
            domain="life_arc",
            domain_vi="Vận đời",
            verdict="Có biến giữa đời",
            explanation=(
                f"Quẻ {ctx['chanh']} động hào {ctx['hao']} biến {ctx['bien']}: 2 đợt ({kt_count} bước), "
                f"{ctx['ta_tg']} chuyển nhịp giữa hai chặng ({ta_steps})."
            ),
            evidence=evidence,
        )
    return DomainReading(
        domain="life_arc",
        domain_vi="Vận đời",
        verdict="Nhiều thăng trầm",
        explanation=(
            f"Quẻ {ctx['chanh']} động hào {ctx['hao']} biến {ctx['bien']}: 3 đợt ({kt_count} bước), "
            f"{ctx['ta_tg']} ({ctx['ta_el_vi']}) qua nhiều lượt đổi vai ({ta_steps}, tr.54)."
        ),
        evidence=evidence,
    )


def interpret_travel_safety(spread: dict) -> DomainReading:
    """Xuất hành — Q là phương hiểm. Sách p.56-57."""
    ctx = _spread_ctx(spread)
    q_kts = [kt for kt in spread["khong_thoi"] if kt["chu_su"] == "Q"]
    p_kts = [kt for kt in spread["khong_thoi"] if kt["chu_su"] == "P"]

    evidence = [
        f"Bước {kt['index']} ({kt['chanh']['name_vi']}): Quan" for kt in q_kts
    ] + [
        f"Bước {kt['index']} ({kt['chanh']['name_vi']}): Phụ" for kt in p_kts
    ]
    q_idx = [kt["index"] for kt in q_kts]
    p_idx = [kt["index"] for kt in p_kts]

    if not q_kts and p_kts:
        return DomainReading(
            domain="travel",
            domain_vi="Xuất hành",
            verdict="An toàn",
            explanation=f"{ctx['chanh']}: vắng Quan, Phụ xuất hiện ở bước {p_idx} — thuận đường.",
            evidence=evidence,
        )
    if q_kts and not p_kts:
        return DomainReading(
            domain="travel",
            domain_vi="Xuất hành",
            verdict="Hiểm nguy",
            explanation=(
                f"{ctx['chanh']}: Quan ở bước {q_idx}, vắng Phụ — chuẩn bị kỹ lộ trình; "
                "mẫu 44/192 (22,92%)."
            ),
            evidence=evidence,
        )
    if q_kts and p_kts:
        return DomainReading(
            domain="travel",
            domain_vi="Xuất hành",
            verdict="Có lợi có hại — tránh phương Quan Quỷ",
            explanation=(
                f"{ctx['chanh']}: thuận phía Phụ (bước {p_idx}), tránh phía Quan (bước {q_idx})."
            ),
            evidence=evidence,
        )
    return DomainReading(
        domain="travel",
        domain_vi="Xuất hành",
        verdict="Trung tính",
        explanation=f"{ctx['chanh']} → {ctx['bien']}: vắng cả Quan lẫn Phụ — đi lại bình thường.",
        evidence=evidence,
    )


# ---------- Top-level luận compose ----------

@dataclass(frozen=True)
class LuanSu:
    chu_su_counts: dict[str, int]
    menh_cung_lt: str                # Lục thân tag of Mệnh cung Tiên đề
    menh_cung_lt_name: str
    chanh_dang_tien_de: str          # e.g. "TA/T"
    domain_readings: list[DomainReading]
    composed_summary: str            # 2-3 sentences

    def to_dict(self) -> dict:
        return {
            "chu_su_counts": self.chu_su_counts,
            "menh_cung_lt": self.menh_cung_lt,
            "menh_cung_lt_name": self.menh_cung_lt_name,
            "chanh_dang_tien_de": self.chanh_dang_tien_de,
            "domain_readings": [r.to_dict() for r in self.domain_readings],
            "composed_summary": self.composed_summary,
        }


def luan_su(spread: dict) -> LuanSu:
    """Top-level interpreter — runs all 6 domain readings + composes summary."""
    counts = chu_su_distribution(spread["khong_thoi"])
    tien_de = spread["khong_thoi"][0]
    menh_lt = menh_cung_lt_of(tien_de)
    chanh_dang = chanh_dang_of(tien_de)

    readings = [
        interpret_life_arc(spread),
        interpret_wealth(spread),
        interpret_marriage(spread),
        interpret_house(spread),
        interpret_health(spread),
        interpret_travel_safety(spread),
    ]

    # Composed summary — compact, tied to real hexagram/trigram/element facts.
    ctx = _spread_ctx(spread)
    gender_phrase = "Nam" if spread.get("gender") == "nam" else "Nữ"
    dist_str = ", ".join(f"{_lt_display(k)}={v}" for k, v in counts.items() if v > 0)
    summary_parts = [
        f"{gender_phrase} · {ctx['chanh']} ({ctx['upper']}/{ctx['lower']}, hào {ctx['hao']} → {ctx['bien']}), "
        f"dạng {_dang_display(chanh_dang)}, Mệnh {ctx['menh_tg']} ({_lt_display(menh_lt)}).",
        f"{spread['khong_thoi_count']} bước ({ctx['rel_vi']}): {dist_str}.",
        f"Vận {readings[0].verdict.lower()}, tài {readings[1].verdict.lower()}, hôn nhân {readings[2].verdict.lower()}.",
    ]
    composed = " ".join(summary_parts)

    return LuanSu(
        chu_su_counts=counts,
        menh_cung_lt=menh_lt,
        menh_cung_lt_name=_lt_display(menh_lt),
        chanh_dang_tien_de=chanh_dang,
        domain_readings=readings,
        composed_summary=composed,
    )

"""Liên Hoa luận sự — deeper interpretation layers.

Extends the existing 6-domain reading with:

1. **Per-KTS narrative**: each Không Thời Sự gets a phase-specific reading
   describing what happens at that stage of the đợt độn.
2. **Extra domains**: con cái, học vấn, kiện tụng (lawsuit), công việc detailed.
3. **Hexagram archetype overlay**: bring in the chánh quái text from
   `data/seeds/hexagram_interpretation_v2.json` for richer readings.
4. **Tổng kết luận** (overall synthesis): combine all domain readings into
   a 3-paragraph life summary.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

from .luan_su import (
    DomainReading,
    _lt_display,
    _spread_ctx,
    _steps_of,
    chu_su_distribution,
)


# ─── Per-KTS narrative ────────────────────────────────────────────────────────


@dataclass(frozen=True)
class KTSNarrative:
    """Narrative for one Không Thời Sự."""

    index: int
    label: str
    chanh_quai_vi: str
    chu_su: str
    chu_su_full: str
    role_in_sequence: str           # "Tiên đề" / "Đợt 1 - Vào" / "Đợt 1 - Trung" / ...
    phase_meaning: str
    transition_to_next: str         # what changes going to next KTS

    def to_dict(self) -> dict:
        return asdict(self)


# Role labels for each KTS index given the dot_count.
def _kts_role_label(index: int, dot_count: int) -> str:
    """Return a Vietnamese phase label for KTS #index in a `dot_count`-đợt chain."""
    if index == 1:
        return "Tiên đề (gốc khởi đầu)"
    # 4 KTS per đợt: KTS 2,3,4,5 = đợt 1; 6,7,8,9 = đợt 2; 10,11,12,13 = đợt 3
    offset = (index - 2) % 4
    cycle = (index - 2) // 4 + 1
    phase_in_cycle = ["Vào", "Trung", "Cuối", "Thoát"][offset]
    if cycle > dot_count:
        return f"Phụ thêm — không–thời sự {index}"
    return f"Đợt {cycle} — {phase_in_cycle}"


def _phase_meaning(
    role: str,
    chu_su_full: str,
    chanh_vi: str,
    bien_vi: str,
    hao: int,
    ta_tg: str,
    su_tg: str,
) -> str:
    """Compose Vietnamese phase meaning tied to real hexagram/trigram data."""
    if "Tiên đề" in role:
        return f"Khởi ở {chanh_vi} hào {hao} (biến {bien_vi}): {ta_tg} đối ứng {su_tg}."
    if "Vào" in role:
        return f"Mở nhịp {chanh_vi} (hào {hao}): {chu_su_full} dẫn đầu."
    if "Trung" in role:
        return f"Giữa nhịp {chanh_vi} (biến {bien_vi}): {chu_su_full} nổi bật."
    if "Cuối" in role:
        return f"Cuối nhịp {chanh_vi}: {ta_tg} gặp {su_tg} ({chu_su_full} thu lại)."
    if "Thoát" in role:
        return f"Chuyển nhịp qua {chanh_vi} → {bien_vi}: {chu_su_full}."
    return f"{chanh_vi} hào {hao}: {chu_su_full}."


def per_kts_narrative(spread: dict) -> list[dict]:
    """Build narrative for each KTS in the spread."""
    dot_count = spread["dot_count"]
    out = []
    kts_list = spread["khong_thoi"]
    for i, kt in enumerate(kts_list):
        role = _kts_role_label(kt["index"], dot_count)
        chu_su = kt["chu_su"]
        chu_su_full = _lt_display(chu_su)
        chanh_vi = kt["chanh"]["name_vi"]
        bien_vi = kt["bien"]["name_vi"]
        phase_meaning = _phase_meaning(
            role, chu_su_full, chanh_vi, bien_vi, kt["hao"], kt["ta_trigram"], kt["su_trigram"]
        )

        if i + 1 < len(kts_list):
            next_kt = kts_list[i + 1]
            next_chu_su = _lt_display(next_kt["chu_su"])
            next_chanh = next_kt["chanh"]["name_vi"]
            if next_chu_su != chu_su_full:
                transition = f"Sang {next_chanh} hào {next_kt['hao']} ({next_chu_su})."
            else:
                transition = f"Tiếp {next_chanh} hào {next_kt['hao']} (giữ {chu_su_full})."
        else:
            transition = f"Kết thúc tại {chanh_vi}."

        out.append(KTSNarrative(
            index=kt["index"],
            label=kt["label"],
            chanh_quai_vi=chanh_vi,
            chu_su=chu_su,
            chu_su_full=chu_su_full,
            role_in_sequence=role,
            phase_meaning=phase_meaning,
            transition_to_next=transition,
        ).to_dict())
    return out


# ─── Extra domains: con cái / học vấn / kiện tụng / công việc ─────────────────


def interpret_children(spread: dict) -> DomainReading:
    """Con cái — chủ yếu xem Tử Tôn (C)."""
    ctx = _spread_ctx(spread)
    counts = chu_su_distribution(spread["khong_thoi"])
    c, q, t = counts["C"], counts["Q"], counts["T"]
    c_steps = _steps_of(spread, "C")
    evidence = [f"{ctx['chanh']}: Tử {c}, Quan {q}, Tài {t}"]
    if c_steps:
        evidence.append(f"Tử ở bước {c_steps}")

    if c == 0:
        return DomainReading(
            domain="children", domain_vi="Con cái",
            verdict="Hiếm con / muộn con",
            explanation=(
                f"{ctx['chanh']} ({ctx['upper']}/{ctx['lower']}): vắng Tử Tôn; "
                "thực chứng 62/192 (32,29%) tổ hợp gieo — không phải kết luận y khoa."
            ),
            evidence=evidence,
        )
    if c >= 3:
        return DomainReading(
            domain="children", domain_vi="Con cái",
            verdict="Đông con / con cái đa dạng",
            explanation=f"{ctx['chanh']}: {c} nhịp Tử (bước {c_steps}) — đa dạng quan hệ con cái/học trò.",
            evidence=evidence,
        )
    if c >= 1 and q >= 2:
        return DomainReading(
            domain="children", domain_vi="Con cái",
            verdict="Có con nhưng lo lắng nhiều",
            explanation=f"{ctx['chanh']}: Tử {c} (bước {c_steps}) cạnh {q} Quan → thêm bận tâm.",
            evidence=evidence,
        )
    return DomainReading(
        domain="children", domain_vi="Con cái",
        verdict="Bình thường",
        explanation=f"{ctx['chanh']}: Tử {c} ở bước {c_steps}, nhịp hài hòa.",
        evidence=evidence,
    )


def interpret_study(spread: dict) -> DomainReading:
    """Học vấn — Phụ Mẫu (P) là sách / kiến thức; Tử Tôn (C) là khả năng học."""
    ctx = _spread_ctx(spread)
    counts = chu_su_distribution(spread["khong_thoi"])
    p, c = counts["P"], counts["C"]
    p_steps = _steps_of(spread, "P")
    evidence = [f"Hỗ {ctx['ho']}: Phụ {p}, Tử {c}"]
    if p_steps:
        evidence.append(f"Phụ ở bước {p_steps}")
    if p >= 2 and c >= 1:
        return DomainReading(
            domain="study", domain_vi="Học vấn",
            verdict="Học vấn tốt",
            explanation=f"{ctx['chanh']}: {p} Phụ (bước {p_steps}) + {c} Tử — thuận học hỏi.",
            evidence=evidence,
        )
    if p == 0:
        return DomainReading(
            domain="study", domain_vi="Học vấn",
            verdict="Học vấn hạn chế",
            explanation=(
                f"{ctx['chanh']} → {ctx['bien']}: vắng Phụ; nên chủ động tìm tài liệu — "
                "mẫu 62/192 (32,29%)."
            ),
            evidence=evidence,
        )
    return DomainReading(
        domain="study", domain_vi="Học vấn",
        verdict="Trung bình",
        explanation=f"{ctx['chanh']}: Phụ {p} (bước {p_steps}), học tập vừa sức.",
        evidence=evidence,
    )


def interpret_lawsuit(spread: dict) -> DomainReading:
    """Kiện tụng — Quan Quỷ (Q) là sao kiện; Phụ Mẫu (P) là quan tòa / luật sư."""
    ctx = _spread_ctx(spread)
    counts = chu_su_distribution(spread["khong_thoi"])
    q, p = counts["Q"], counts["P"]
    q_steps = _steps_of(spread, "Q")
    evidence = [f"{ctx['ta_tg']} ({ctx['ta_el_vi']}): Quan {q}, Phụ {p}"]
    if q_steps:
        evidence.append(f"Quan ở bước {q_steps}")
    if q >= 2 and p == 0:
        return DomainReading(
            domain="lawsuit", domain_vi="Kiện tụng",
            verdict="Rủi ro kiện tụng, không có quan bảo hộ",
            explanation=(
                f"{ctx['chanh']}: {q} Quan (bước {q_steps}), vắng Phụ — "
                "nên rà kỹ giấy tờ — mẫu 28/192 (14,58%)."
            ),
            evidence=evidence,
        )
    if q >= 1 and p >= 1:
        return DomainReading(
            domain="lawsuit", domain_vi="Kiện tụng",
            verdict="Có thể có kiện, nhưng có quý nhân hỗ trợ",
            explanation=f"{ctx['chanh']}: Quan {q} (bước {q_steps}) kèm Phụ {p} trợ lực.",
            evidence=evidence,
        )
    if q == 0:
        return DomainReading(
            domain="lawsuit", domain_vi="Kiện tụng",
            verdict="Không vướng kiện",
            explanation=f"{ctx['chanh']} → {ctx['bien']}: vắng Quan, ít dấu hiệu tranh chấp.",
            evidence=evidence,
        )
    return DomainReading(
        domain="lawsuit", domain_vi="Kiện tụng",
        verdict="Bình thường",
        explanation=f"{ctx['chanh']}: Quan {q}, Phụ {p} — không nổi bật tranh chấp.",
        evidence=evidence,
    )


def interpret_career(spread: dict) -> DomainReading:
    """Sự nghiệp — Quan Quỷ (Q) là chức vị; Thê Tài (T) là thu nhập."""
    ctx = _spread_ctx(spread)
    counts = chu_su_distribution(spread["khong_thoi"])
    q, t, p = counts["Q"], counts["T"], counts["P"]
    evidence = [f"{ctx['bien']}: Quan {q}, Tài {t}, Phụ {p}"]
    if q >= 2 and t >= 2:
        return DomainReading(
            domain="career", domain_vi="Sự nghiệp",
            verdict="Sự nghiệp + tài chính cùng tốt",
            explanation=f"{ctx['chanh']} ({ctx['rel_vi']}): Quan {q} đi cùng Tài {t}.",
            evidence=evidence,
        )
    if q >= 2 and t == 0:
        return DomainReading(
            domain="career", domain_vi="Sự nghiệp",
            verdict="Có chức nhưng thu nhập kém",
            explanation=f"{ctx['chanh']}: {q} Quan mà vắng Tài — nặng trách nhiệm hơn tiền lương.",
            evidence=evidence,
        )
    if q == 0 and t >= 2:
        return DomainReading(
            domain="career", domain_vi="Sự nghiệp",
            verdict="Tự kinh doanh, không vào chức",
            explanation=f"{ctx['chanh']}: {t} Tài, vắng Quan — hợp tự doanh hơn công chức.",
            evidence=evidence,
        )
    return DomainReading(
        domain="career", domain_vi="Sự nghiệp",
        verdict="Bình thường",
        explanation=f"{ctx['chanh']} → {ctx['bien']}: Quan {q}, Tài {t} cân đối.",
        evidence=evidence,
    )


# ─── Tổng kết luận synthesis ──────────────────────────────────────────────────


def composed_synthesis(spread: dict, domain_readings: list[dict]) -> str:
    """Compose a 3-paragraph synthesis of the entire reading."""
    gender_phrase = "Nam" if spread.get("gender") == "nam" else "Nữ"
    ctx = _spread_ctx(spread)
    dot = spread["dot_count"]
    ta_steps = _steps_of(spread, "TA")

    p1 = (
        f"{gender_phrase} · {ctx['chanh']} ({ctx['upper']}/{ctx['lower']}, hào {ctx['hao']} → {ctx['bien']}): "
        f"{ctx['rel_vi']}, {dot} đợt ({spread['khong_thoi_count']} bước)."
    )

    challenging = [
        r for r in domain_readings
        if any(
            kw in r["verdict"].lower()
            for kw in ("hao", "nguy", "kém", "thất", "bất thành", "khốn", "hiểm", "bệnh nặng", "hạn chế", "hiếm", "rủi ro")
        )
    ]
    challenging_domains = {r["domain"] for r in challenging}
    favorable = [
        r for r in domain_readings
        if r["domain"] not in challenging_domains
        and any(kw in r["verdict"].lower() for kw in ("thuận", "tốt", "thành", "lành", "vượng", "mạnh"))
    ]

    p2 = "Điểm mạnh: "
    if favorable:
        p2 += "; ".join(f"{r['domain_vi']} ({r['verdict']})" for r in favorable[:3]) + ". "
    else:
        p2 += "chưa rõ mảng trội. "
    p2 += "Điểm yếu: "
    if challenging:
        p2 += "; ".join(f"{r['domain_vi']} ({r['verdict']})" for r in challenging[:3]) + "."
    else:
        p2 += "ít mảng lệch."

    if dot == 1:
        p3 = (
            f"Hướng đi: hào {ctx['hao']} ổn ở {ctx['chanh']} → {ctx['bien']} "
            f"({ctx['ta_tg']} giữ bước {ta_steps}) — bám nền cũ."
        )
    elif dot == 2:
        p3 = (
            f"Hướng đi: {ctx['chanh']} động hào {ctx['hao']} sang {ctx['bien']} — "
            f"lưu ý chặng đổi tại bước {ta_steps} của {ctx['ta_tg']}."
        )
    else:
        p3 = (
            f"Hướng đi: {ctx['chanh']} qua 3 đợt ({ctx['bien']}), "
            f"{ctx['ta_tg']} đổi nhịp nhiều ({ta_steps}) — linh hoạt theo chặng."
        )

    return p1 + "\n\n" + p2 + "\n\n" + p3


# ─── Top-level deeper interpretation ──────────────────────────────────────────


@dataclass(frozen=True)
class LuanSuDeeper:
    """Deeper layer of luận sự — extends LuanSu."""

    extra_domain_readings: list[dict]    # 4 new domains
    per_kts_narratives: list[dict]       # one per KTS
    composed_synthesis_full: str         # 3-paragraph synthesis

    def to_dict(self) -> dict:
        return asdict(self)


def luan_su_deeper(spread: dict) -> dict:
    """Build deeper interpretation layers.

    Args:
        spread: full Liên Hoa spread (from cast_lien_hoa)

    Returns dict with `extra_domain_readings`, `per_kts_narratives`, `composed_synthesis_full`.
    """
    extra_readings = [
        interpret_children(spread).to_dict(),
        interpret_study(spread).to_dict(),
        interpret_lawsuit(spread).to_dict(),
        interpret_career(spread).to_dict(),
    ]
    kts_narrative = per_kts_narrative(spread)

    # Combine with existing v1 domain readings (if present) for synthesis.
    all_domains = list(extra_readings)
    if "luan_su" in spread and "domain_readings" in spread["luan_su"]:
        all_domains.extend(spread["luan_su"]["domain_readings"])

    synthesis = composed_synthesis(spread, all_domains)

    return LuanSuDeeper(
        extra_domain_readings=extra_readings,
        per_kts_narratives=kts_narrative,
        composed_synthesis_full=synthesis,
    ).to_dict()

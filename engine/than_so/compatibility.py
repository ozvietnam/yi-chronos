"""Tương hợp Pythagoras (Decoz-style multi-aspect) — đọc đồng dạng, KHÔNG predict.

So sánh Life Path / Expression / Soul Urge / Personality + Năm cá nhân hiện tại.
Ma trận: data/than_so/master/compatibility_matrix.json
"""
from __future__ import annotations

import json
from collections import Counter
from functools import lru_cache

from .cast import cast_than_so
from .core_numbers import reduce_number
from .interpretation import describe_number
from .paths import than_so_master_dir

DATA = than_so_master_dir() / "compatibility_matrix.json"

ASPECT_KEYS = (
    ("life_path", "Số Đường Đời"),
    ("expression", "Số Sứ Mệnh"),
    ("soul_urge", "Số Linh Hồn"),
    ("personality", "Số Nhân Cách"),
)

SCORE_POINTS = {"high": 3, "medium": 2, "low": 1}
SCORE_LABEL_VI = {"high": "Thuận khí", "medium": "Cần quan sát", "low": "Ma sát hữu ích"}

PARADIGM = (
    "Tương hợp thần số = tấm gương cấu trúc đôi — "
    "KHÔNG phải phán ‘hợp thì cưới / khắc thì chia’. "
    "Câu hỏi đúng: hai cấu trúc này mời quan sát / điều chỉnh điều gì?"
)

DISCLAIMER = (
    "Báo cáo này MƯỢN khung số Pythagoras để soi tương tác — "
    "không thay tư vấn tâm lý / y tế / pháp lý."
)


@lru_cache(maxsize=1)
def _matrix() -> dict:
    return json.loads(DATA.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _exact_base_rate_summary() -> dict:
    """Tính tích chập chính xác toàn bộ 81^4 tổ hợp đều từ ma trận trọng số hiện hành."""
    mtx = _matrix()
    weights = mtx.get("aspect_weights") or {}
    ws = [float(weights.get(k, 0.25)) for k, _ in ASPECT_KEYS]
    wsum = sum(ws) or 1.0
    pts_cnt = Counter(lookup_pair(a, b)["points"] for a in range(1, 10) for b in range(1, 10))
    dist: dict[float, int] = {0.0: 1}
    for w in ws:
        nxt: Counter[float] = Counter()
        for s, c in dist.items():
            for p, pc in pts_cnt.items():
                nxt[round(s + p * w, 8)] += c * pc
        dist = nxt
    total = sum(dist.values()) or 1
    high = medium = low = 0
    mean_pct = 0.0
    min_pct, max_pct = 100, 0
    for s, c in dist.items():
        pct = round((s / wsum / 3.0) * 100)
        min_pct = min(min_pct, pct)
        max_pct = max(max_pct, pct)
        mean_pct += pct * c
        if pct >= 75:
            high += c
        elif pct >= 55:
            medium += c
        else:
            low += c
    return {
        "total_combinations": total,
        "min_pct": min_pct,
        "max_pct": max_pct,
        "mean_pct": mean_pct / total,
        "high_pct": high / total * 100.0,
        "medium_pct": medium / total * 100.0,
        "low_pct": low / total * 100.0,
    }


def _fmt_vn_dec(val: float) -> str:
    return f"{val:.1f}".replace(".", ",")


def root_digit(value: int) -> int:
    """Master → gốc để tra bảng (11→2, 22→4, 33→6)."""
    roots = {int(k): v for k, v in (_matrix().get("master_roots") or {}).items()}
    if value in roots:
        return int(roots[value])
    if value in (11, 22, 33):
        return reduce_number(value, keep_master=False)
    return int(value) if 1 <= int(value) <= 9 else reduce_number(int(value), keep_master=False)


def pair_key(a: int, b: int) -> str:
    ra, rb = root_digit(a), root_digit(b)
    lo, hi = sorted((ra, rb))
    return f"{lo}-{hi}"


def lookup_pair(a: int, b: int) -> dict:
    mtx = _matrix()
    key = pair_key(a, b)
    row = (mtx.get("pairs") or {}).get(key)
    if not row:
        return {
            "pair": key,
            "score": "medium",
            "points": 2,
            "label_vi": SCORE_LABEL_VI["medium"],
            "dynamic_vi": f"Cặp {a}–{b}: chưa có mô tả chi tiết — quan sát khác biệt nhịp sống.",
            "gap_vi": "Hai người đang giả định mình cùng một nhịp?",
            "improve_vi": "Nói rõ nhu cầu nhịp / không gian trước khi giải quyết việc.",
            "values": [a, b],
            "roots": [root_digit(a), root_digit(b)],
        }
    score = row["score"]
    out = {
        "pair": key,
        "score": score,
        "points": SCORE_POINTS.get(score, 2),
        "label_vi": SCORE_LABEL_VI.get(score, score),
        "dynamic_vi": row.get("dynamic_vi", ""),
        "gap_vi": row.get("gap_vi", ""),
        "improve_vi": row.get("improve_vi", ""),
        "values": [a, b],
        "roots": [root_digit(a), root_digit(b)],
    }
    if row.get("cheiro_vi"):
        out["cheiro_vi"] = row["cheiro_vi"]
    return out


def _person_slice(chart: dict, label: str) -> dict:
    core = chart["core"]
    cy = chart.get("cycles") or {}
    return {
        "label": label,
        "name": chart["input"]["name_raw"],
        "birth_date": chart["input"]["birth_date"],
        "core": {k: {"value": core[k]["value"], "name_vi": core[k]["name_vi"]} for k, _ in ASPECT_KEYS},
        "personal_year": (cy.get("personal_year") or {}).get("value"),
        "personal_year_target": (cy.get("personal_year") or {}).get("target_year"),
        "archetypes": {k: describe_number(core[k]["value"]) for k, _ in ASPECT_KEYS},
    }


def analyze_compatibility(
    name_a: str,
    birth_date_a: str,
    name_b: str,
    birth_date_b: str,
    *,
    name_order_a: str = "vn",
    name_order_b: str = "vn",
    relationship_type: str = "partner",
    target_year: int | None = None,
) -> dict:
    """So sánh hai lá số Pythagoras — multi-aspect + năm cá nhân."""
    chart_a = cast_than_so(
        name_a,
        birth_date_a,
        name_order=name_order_a,
        include_chaldean=False,
        include_dong_phuong=False,
        target_year=target_year,
    )
    chart_b = cast_than_so(
        name_b,
        birth_date_b,
        name_order=name_order_b,
        include_chaldean=False,
        include_dong_phuong=False,
        target_year=target_year,
    )

    weights = (_matrix().get("aspect_weights") or {})
    aspects: list[dict] = []
    weighted = 0.0
    weight_sum = 0.0

    for key, name_vi in ASPECT_KEYS:
        va = chart_a["core"][key]["value"]
        vb = chart_b["core"][key]["value"]
        pair = lookup_pair(va, vb)
        w = float(weights.get(key, 0.25))
        weighted += pair["points"] * w
        weight_sum += w
        read = pair["dynamic_vi"]
        if pair.get("cheiro_vi"):
            read = f"{read} Cheiro: {pair['cheiro_vi']}"
        aspect_row = {
            "key": key,
            "name_vi": name_vi,
            "a": va,
            "b": vb,
            "weight": w,
            "read": read,
            "gap": pair["gap_vi"],
            "improve": pair["improve_vi"],
            **{k: pair[k] for k in ("pair", "score", "points", "label_vi", "roots")},
        }
        if pair.get("cheiro_vi"):
            aspect_row["cheiro_vi"] = pair["cheiro_vi"]
        aspects.append(aspect_row)

    max_points = 3.0
    overall_01 = (weighted / weight_sum / max_points) if weight_sum else 0.5
    overall_pct = round(overall_01 * 100)
    if overall_pct >= 75:
        band = "high"
    elif overall_pct >= 55:
        band = "medium"
    else:
        band = "low"

    lp_a = chart_a["core"]["life_path"]["value"]
    lp_b = chart_b["core"]["life_path"]["value"]
    composite_raw = root_digit(lp_a) + root_digit(lp_b)
    composite = reduce_number(composite_raw, keep_master=True)

    py_a = (chart_a.get("cycles") or {}).get("personal_year") or {}
    py_b = (chart_b.get("cycles") or {}).get("personal_year") or {}
    year_pair = None
    if py_a.get("value") is not None and py_b.get("value") is not None:
        year_pair = lookup_pair(py_a["value"], py_b["value"])

    rel_hint = {
        "spouse": "Trong quan hệ đôi lâu dài: ưu tiên cải thiện Đường Đời và Linh Hồn trước.",
        "partner": "Trong quan hệ đối tác: ưu tiên Sứ Mệnh (cách làm việc/biểu đạt) và Đường Đời.",
        "family": "Trong gia đình: ưu tiên Nhân Cách (cách hiện diện) và Linh Hồn (nhu cầu sâu).",
        "colleague": "Trong công việc: ưu tiên Sứ Mệnh và Nhân Cách; Đường Đời là nền dài hạn.",
        "friend": "Trong bạn bè: ưu tiên Nhân Cách và Linh Hồn; giữ khoảng tự do.",
    }.get(relationship_type, "Quan sát cả bốn lớp số; đừng chỉ nhìn một con số.")

    br = _exact_base_rate_summary()
    base_rate_note = (
        f"Góc nhìn tham chiếu (trên toàn bộ phân bố lý thuyết của bảng trọng số hiện hành): "
        f"thang điểm trải từ {br['min_pct']} đến {br['max_pct']} "
        f"(trung bình {_fmt_vn_dec(br['mean_pct'])}/100; "
        f"{_fmt_vn_dec(br['high_pct'])}% Thuận khí · "
        f"{_fmt_vn_dec(br['medium_pct'])}% Cần quan sát · "
        f"{_fmt_vn_dec(br['low_pct'])}% Ma sát hữu ích), "
        "nên mức ~70–72 điểm là trung bình lý thuyết chứ không phải 'hợp hiếm'."
    )

    sorted_by_pts = sorted(aspects, key=lambda x: (-x["points"], -x["weight"]))
    strongest = sorted_by_pts[0]
    friction = sorted(aspects, key=lambda x: (x["points"], -x["weight"]))[0]
    high_cnt = sum(1 for x in aspects if x["score"] == "high")
    med_cnt = sum(1 for x in aspects if x["score"] == "medium")
    low_cnt = sum(1 for x in aspects if x["score"] == "low")
    diff_mid = overall_pct - br["mean_pct"]
    diff_txt = f"+{_fmt_vn_dec(diff_mid)}" if diff_mid >= 0 else _fmt_vn_dec(diff_mid)

    name_a_short = chart_a["input"]["name_raw"]
    name_b_short = chart_b["input"]["name_raw"]
    comp_arch = describe_number(composite)
    comp_arch_vi = comp_arch.get("archetype_vi") or f"Số {composite}"
    comp_kws = ", ".join((comp_arch.get("keywords") or [])[:3])
    yr_target = py_a.get("target_year") or py_b.get("target_year")

    overall_read = (
        f"{name_a_short} và {name_b_short} đạt {overall_pct}/100 ({SCORE_LABEL_VI[band]}, "
        f"lệch {diff_txt} điểm so với trung bình lý thuyết {_fmt_vn_dec(br['mean_pct'])}): "
        f"{high_cnt} lớp thuận khí · {med_cnt} lớp cần quan sát · {low_cnt} lớp ma sát hữu ích. "
        f"Nổi bật nhất ở {strongest['name_vi']} ({strongest['a']}×{strongest['b']}, {strongest['label_vi']}); "
        f"chỗ cần để tâm nhất là {friction['name_vi']} ({friction['a']}×{friction['b']}, {friction['label_vi']})."
    )
    overall_gap = (
        f"Giữa {name_a_short} và {name_b_short}, lệch nhịp rõ nhất nằm ở {friction['name_vi']} "
        f"({friction['a']}×{friction['b']}): {friction['gap']}"
    )
    overall_improve = (
        f"{rel_hint} Thực hành neo đôi ({name_a_short} × {name_b_short}): {friction['improve']}"
    )
    composite_read = (
        f"{name_a_short} (Đường Đời {lp_a}, gốc {root_digit(lp_a)}) ghép "
        f"{name_b_short} (Đường Đời {lp_b}, gốc {root_digit(lp_b)}) thành {composite} — {comp_arch_vi}"
        + (f" ({comp_kws})" if comp_kws else "")
        + f". {comp_arch.get('strengths') or 'Trục đôi để hai bên cùng soi nhịp.'}"
    )

    return {
        "schema_version": "v2-compat",
        "method_id": "pythagorean_compatibility_decoz_style",
        "paradigm_note": PARADIGM,
        "disclaimer": DISCLAIMER,
        "relationship_type": relationship_type,
        "relationship_hint": rel_hint,
        "person_a": _person_slice(chart_a, "A"),
        "person_b": _person_slice(chart_b, "B"),
        "aspects": aspects,
        "overall": {
            "percent": overall_pct,
            "band": band,
            "label_vi": SCORE_LABEL_VI[band],
            "weighted_points": round(weighted, 3),
            "read": overall_read,
            "base_rate_note": base_rate_note,
            "gap": overall_gap,
            "improve": overall_improve,
        },
        "composite_life_path": {
            "value": composite,
            "raw": composite_raw,
            "from": [lp_a, lp_b],
            "archetype": comp_arch,
            "read": composite_read,
        },
        "personal_year": {
            "a": py_a.get("value"),
            "b": py_b.get("value"),
            "target_year": yr_target,
            "pair": year_pair,
            "read": (
                None
                if not year_pair
                else (
                    f"Năm {yr_target}: {name_a_short} ở năm cá nhân {py_a.get('value')} × "
                    f"{name_b_short} ở năm cá nhân {py_b.get('value')} ({year_pair['label_vi']}) — "
                    f"{year_pair['dynamic_vi']}"
                )
            ),
            "improve": None if not year_pair else year_pair.get("improve_vi"),
        },
    }

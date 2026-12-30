# -*- coding: utf-8 -*-
"""Vòng tổng hợp phản hồi ẩn danh `SPRT` & `Wilson 95%` (Đợt 10 — `0-LLM`, `Zero-PII`).

Kỷ luật bảo vệ dữ liệu cá nhân (`ADR-0002`, Luật 91/2025/QH15):
- Chỉ nhận bảng đếm gộp ẩn danh `(outcome, zi_convention, count)`.
- CẤM & từ chối fail-closed nếu bất kỳ dòng nào chứa khóa định danh (`user_id`, `person_key`,
  `note`, `email`, `phone`, `birth_date`, `name`, `ip`, `full_name`).
- Tách riêng trạng thái `dang_theo_doi` khỏi tập đã ngã ngũ (`dung`, `gan_dung`, `khong_dung`).
- Khi `N_resolved < 30`: gắn nhãn `chua_du_mau`, KHÔNG xuất phần trăm gây ngộ nhận.
- Khi kiểm định `6` miền độc lập: dùng hiệu chỉnh `Bonferroni` (`alpha = 0.05 / 6 = 0.008333`)
  trong biên dừng tuần tự Wald `SPRT` (`p0 = 0.50` vs `p1 = 0.65`, `beta = 0.10`).
"""
from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from typing import Any

Z_95: float = 1.959963984540054
DEFAULT_MIN_N: int = 30
DEFAULT_BONFERRONI_DOMAINS: int = 6
ALPHA_FAMILY: float = 0.05

FORBIDDEN_PII_KEYS: frozenset[str] = frozenset(
    {
        "user_id",
        "person_key",
        "note",
        "notes",
        "email",
        "phone",
        "birth_date",
        "birthdate",
        "name",
        "full_name",
        "ip",
        "ip_address",
        "address",
    }
)
ALLOWED_KEYS: frozenset[str] = frozenset({"outcome", "zi_convention", "count"})
VALID_OUTCOMES: frozenset[str] = frozenset({"dung", "gan_dung", "khong_dung", "dang_theo_doi"})
VALID_ZI_CONVENTIONS: frozenset[str] = frozenset({"auto", "early", "late", "khong_ro"})


def wilson_95_interval(hits: int, n: int, *, min_n: int = DEFAULT_MIN_N) -> dict[str, Any]:
    """Tính khoảng tin cậy `Wilson 95%`; khóa chặt không công bố % khi `n < min_n`."""
    if n < 0 or hits < 0 or hits > n:
        raise ValueError(f"Số đếm không hợp lệ: hits={hits}, n={n}")
    if n < min_n:
        return {
            "status": "chua_du_mau",
            "hits": hits,
            "n": n,
            "min_n": min_n,
            "rate": None,
            "low_95": None,
            "high_95": None,
            "label_vi": f"Chưa đủ mẫu ({n}/{min_n}) — không công bố tỷ lệ %.",
        }
    p_hat = hits / n
    z2 = Z_95 * Z_95
    denom = 1.0 + z2 / n
    center = (p_hat + z2 / (2.0 * n)) / denom
    half = (Z_95 * math.sqrt((p_hat * (1.0 - p_hat) + z2 / (4.0 * n)) / n)) / denom
    low = max(0.0, center - half)
    high = min(1.0, center + half)
    return {
        "status": "du_mau",
        "hits": hits,
        "n": n,
        "min_n": min_n,
        "rate": round(p_hat, 6),
        "low_95": round(low, 6),
        "high_95": round(high, 6),
        "label_vi": f"{round(100.0 * p_hat, 2)}% (Wilson 95%: {round(100.0 * low, 2)}%–{round(100.0 * high, 2)}%, N={n})",
    }


def wald_sprt_decision(
    hits: int,
    n: int,
    *,
    p0: float = 0.50,
    p1: float = 0.65,
    n_domains: int = DEFAULT_BONFERRONI_DOMAINS,
    beta: float = 0.10,
    min_n: int = DEFAULT_MIN_N,
) -> dict[str, Any]:
    """Kiểm định tuần tự Wald `SPRT` kèm hiệu chỉnh `Bonferroni` cho `n_domains` miền."""
    if n < 0 or hits < 0 or hits > n:
        raise ValueError(f"Số đếm SPRT không hợp lệ: hits={hits}, n={n}")
    if not (0.0 < p0 < p1 < 1.0):
        raise ValueError("Cần 0 < p0 < p1 < 1")
    if n_domains < 1 or not (0.0 < beta < 0.5):
        raise ValueError("Tham số Bonferroni/beta không hợp lệ")

    alpha_adj = ALPHA_FAMILY / n_domains
    upper_a = math.log((1.0 - beta) / alpha_adj)
    lower_b = math.log(beta / (1.0 - alpha_adj))
    llr = hits * math.log(p1 / p0) + (n - hits) * math.log((1.0 - p1) / (1.0 - p0))

    if n < min_n:
        decision = "chua_du_mau"
    elif llr >= upper_a:
        decision = "ung_ho_h1_vuot_nen"
    elif llr <= lower_b:
        decision = "ung_ho_h0_khong_vuot_nen"
    else:
        decision = "tiep_tuc_thu_thap"

    return {
        "hits": hits,
        "n": n,
        "p0": p0,
        "p1": p1,
        "n_domains": n_domains,
        "alpha_bonferroni": round(alpha_adj, 6),
        "beta": beta,
        "llr": round(llr, 6),
        "upper_bound": round(upper_a, 6),
        "lower_bound": round(lower_b, 6),
        "decision": decision,
    }


def rollup_anonymous_feedback(
    rows: Iterable[Mapping[str, Any]],
    *,
    strict_hit_only: bool = True,
    min_n: int = DEFAULT_MIN_N,
    n_domains: int = DEFAULT_BONFERRONI_DOMAINS,
) -> dict[str, Any]:
    """Gộp kết quả từ truy vấn ẩn danh `SELECT outcome, zi_convention, COUNT(*)`.

    Fail-closed ngay nếu phát hiện khóa PII hoặc giá trị `outcome` ngoài danh mục hợp lệ.
    """
    by_zi: dict[str, dict[str, int]] = {}
    totals: dict[str, int] = {k: 0 for k in VALID_OUTCOMES}

    for idx, row in enumerate(rows):
        if not isinstance(row, Mapping):
            raise ValueError(f"Dòng {idx} phải là mapping")
        keys_low = {str(k).strip().lower() for k in row.keys()}
        pii_hits = keys_low & FORBIDDEN_PII_KEYS
        if pii_hits:
            raise ValueError(f"TỪ CHỐI PII tại dòng {idx}: phát hiện khóa cấm {sorted(pii_hits)}")
        extra = keys_low - ALLOWED_KEYS
        if extra:
            raise ValueError(f"Khóa lạ ngoài hợp đồng ẩn danh tại dòng {idx}: {sorted(extra)}")
        outcome = str(row.get("outcome") or "").strip().lower()
        if outcome not in VALID_OUTCOMES:
            raise ValueError(f"outcome không hợp lệ tại dòng {idx}: {outcome!r}")
        zi = str(row.get("zi_convention") or "khong_ro").strip().lower() or "khong_ro"
        if zi not in VALID_ZI_CONVENTIONS:
            raise ValueError(f"zi_convention ngoài danh mục an toàn tại dòng {idx}: {zi!r}")
        count = row.get("count")
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise ValueError(f"count phải là số nguyên >= 0 tại dòng {idx}: {count!r}")
        totals[outcome] += count
        bucket = by_zi.setdefault(zi, {k: 0 for k in VALID_OUTCOMES})
        bucket[outcome] += count

    def _summarize(cnts: dict[str, int]) -> dict[str, Any]:
        resolved = cnts["dung"] + cnts["gan_dung"] + cnts["khong_dung"]
        hits = cnts["dung"] if strict_hit_only else (cnts["dung"] + cnts["gan_dung"])
        return {
            "counts": dict(cnts),
            "n_resolved": resolved,
            "n_pending_dang_theo_doi": cnts["dang_theo_doi"],
            "strict_hit_only": strict_hit_only,
            "wilson_95": wilson_95_interval(hits, resolved, min_n=min_n),
            "sprt": wald_sprt_decision(hits, resolved, n_domains=n_domains, min_n=min_n),
        }

    return {
        "zero_pii_verified": True,
        "overall": _summarize(totals),
        "by_zi_convention": {zi: _summarize(cnts) for zi, cnts in sorted(by_zi.items())},
        "epistemic_note_vi": (
            "Số liệu ẩn danh gộp mức nhóm (không chứa định danh cá nhân). "
            "Tách riêng `dang_theo_doi` và khóa không công bố % khi N_resolved < 30."
        ),
    }

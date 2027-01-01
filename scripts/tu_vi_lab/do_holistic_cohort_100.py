"""Đo kiểm chứng đa biến chống Đoạn kiến trên tập 100 danh nhân lịch sử Liên Viện (`0-LLM`, Zero-PII)."""
from __future__ import annotations

import json
import statistics
from pathlib import Path

from engine.tu_vi.holistic_verifier import verify_holistic_tu_vi_from_birth

ROOT = Path(__file__).resolve().parents[2]
COHORT_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "cohort-lich-su-100-lien-vien.json"


def run_cohort_measurement() -> dict:
    coh = json.loads(COHORT_PATH.read_text(encoding="utf-8"))
    rows = list(coh["historical_cohort_40"]) + list(coh["additional_cohort_60"])
    with_hour = [r for r in rows if r[3]]
    missing_hour = [r for r in rows if not r[3]]

    modes: dict[str, int] = {}
    by_domain: dict[str, list[tuple[float, dict[str, int]]]] = {"van_nghe": [], "quan_chinh_khoa": []}
    counter_n = tuan_triet_n = vcd_n = solar_shift_n = boundary_risk_n = 0

    for _cid, _name, bdate, bhour, gender, domain, _death_y, _peak_y, _adv_y in with_hour:
        out = verify_holistic_tu_vi_from_birth(birth_datetime_local=f"{bdate}T{bhour}", gender=gender)
        tt = out["thanh_troc"]
        modes[tt["mode"]] = modes.get(tt["mode"], 0) + 1
        if tt["has_counterbalance"]:
            counter_n += 1
        if tt["has_tuan_triet_menh"]:
            tuan_triet_n += 1
        if tt["vo_chinh_dieu_menh"]:
            vcd_n += 1
        if out["gio_mat_troi_that"]["shifted_hour_branch"]:
            solar_shift_n += 1
        if out["gio_mat_troi_that"]["boundary_risk"]:
            boundary_risk_n += 1
        axes = {ax["key"]: ax["share_pct"] for ax in out["pho_khi_chat"]["axes"]}
        by_domain[domain].append((tt["thanh_ratio"], axes))

    n = len(with_hour)
    domain_summary = {}
    for dom, items in by_domain.items():
        ratios = [x[0] for x in items]
        domain_summary[dom] = {
            "n": len(ratios),
            "mean_thanh_ratio": round(statistics.mean(ratios), 4),
            "sd_thanh_ratio": round(statistics.stdev(ratios), 4) if len(ratios) > 1 else 0.0,
            "axes_mean_pct": {
                k: round(statistics.mean(x[1][k] for x in items), 2)
                for k in ("tu_chu", "muu_luoc", "hanh_dong", "thuc_te", "ket_noi")
            },
        }

    return {
        "cohort_total": len(rows),
        "measured_with_recorded_hour": n,
        "excluded_missing_hour": len(missing_hour),
        "longitude_assumption": "default_none_for_cast_105.85E_display (cohort JSON lacks birthplace longitude; birth_longitude=None keeps civil clock after gio_chuan for cast, 105.85E is illustrative for gio_mat_troi_that display)",
        "modes": modes,
        "counterbalance_count": counter_n,
        "counterbalance_pct": round(counter_n / n * 100, 1) if n else 0.0,
        "tuan_triet_menh_count": tuan_triet_n,
        "vo_chinh_dieu_menh_count": vcd_n,
        "solar_shifted_hour_branch_count": solar_shift_n,
        "solar_boundary_risk_count": boundary_risk_n,
        "by_domain": domain_summary,
    }


if __name__ == "__main__":
    print(json.dumps(run_cohort_measurement(), ensure_ascii=False, indent=2))

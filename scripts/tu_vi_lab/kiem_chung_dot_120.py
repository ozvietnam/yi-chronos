"""Kiểm chứng Đợt 120 — Chuyên khảo 56: Giải phẫu đường cong vận hạn (life_arc / _arc_point)
qua 3 tầng thời gian (Đại Vận 2 tầng, Lưu Niên 3 tầng, Lưu Nguyệt 4 tầng) & lỗi trùng tháng anchor_day=15.

Chạy tái lập:
  PYTHONPATH=. .venv/bin/python3 scripts/tu_vi_lab/kiem_chung_dot_120.py
"""

from __future__ import annotations

import json
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi.an_sao import cast_la_so  # noqa: E402
from engine.tu_vi.van_han import (  # noqa: E402
    _arc_point,
    _solar_month_to_lunar,
    _wire_layers,
    build_block,
)

OUT_JSON = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-120.json"

STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]


def _duong_hanh_cf(cung_huong: int, song_loc: int, xa: bool, khi: float, diem_quay_alt: bool) -> str:
    if diem_quay_alt and khi > 0.15:
        return "DÙNG"
    if diem_quay_alt:
        return "CẨN"
    if cung_huong > 0 or (cung_huong == 0 and (song_loc or xa)):
        return "DÙNG"
    return "TĨNH"


def _summarize(points: list[dict], raw_blocks: list[dict]) -> dict:
    n = len(points)
    dh = Counter(p["duong_hanh"] for p in points)
    khis = [p["khi"] for p in points]
    dq = sum(1 for p in points if p["diem_quay"])
    ch = sum(1 for p in points if p["cong_huong"])
    xa = sum(1 for p in points if p["xa"])
    sl = sum(1 for p in points if p["dong_luc"]["song_loc"])
    sk = sum(1 for p in points if p["dong_luc"]["song_ky"])
    tp_any = sum(1 for p in points if p["dong_luc"]["trung_phung"] > 0)

    # Phân rã nguyên nhân diem_quay & counterfactuals
    dq_only_other_ky = 0
    dq_loc_ky = 0
    cf_loc_ky_or_song_ky = Counter()
    cf_song_ky_only = Counter()
    for p, blk in zip(points, raw_blocks, strict=True):
        tp = (blk.get("phi_hoa") or {}).get("trung_phung") or []
        has_sk = p["dong_luc"]["song_ky"] > 0
        has_lk = any(
            {"Lộc", "Kỵ"}.issubset({x["hoa"] for x in t.get("tang_hoa", [])})
            for t in tp
        )
        if p["diem_quay"]:
            if has_lk:
                dq_loc_ky += 1
            if not has_sk and not has_lk:
                dq_only_other_ky += 1
        cf_loc_ky_or_song_ky[_duong_hanh_cf(p["huong"], p["dong_luc"]["song_loc"], p["xa"], p["khi"], has_sk or has_lk)] += 1
        cf_song_ky_only[_duong_hanh_cf(p["huong"], p["dong_luc"]["song_loc"], p["xa"], p["khi"], has_sk)] += 1

    def _dist(c: Counter) -> dict:
        return {k: {"count": c[k], "pct": round(100 * c[k] / n, 2)} for k in ("DÙNG", "CẨN", "TĨNH")}

    return {
        "n_points": n,
        "duong_hanh": _dist(dh),
        "trung_phung_any": {"count": tp_any, "pct": round(100 * tp_any / n, 2)},
        "diem_quay": {"count": dq, "pct": round(100 * dq / n, 2)},
        "diem_quay_has_loc_ky": {"count": dq_loc_ky, "pct": round(100 * dq_loc_ky / n, 2)},
        "diem_quay_only_quyen_or_khoa_ky": {"count": dq_only_other_ky, "pct": round(100 * dq_only_other_ky / n, 2)},
        "cong_huong": {"count": ch, "pct": round(100 * ch / n, 2)},
        "xa_tu_hoa_loc": {"count": xa, "pct": round(100 * xa / n, 2)},
        "song_loc": {"count": sl, "pct": round(100 * sl / n, 2)},
        "song_ky": {"count": sk, "pct": round(100 * sk / n, 2)},
        "khi": {
            "mean": round(statistics.mean(khis), 4),
            "median": round(statistics.median(khis), 4),
            "min": round(min(khis), 3),
            "max": round(max(khis), 3),
        },
        "counterfactual_loc_ky_or_song_ky": _dist(cf_loc_ky_or_song_ky),
        "counterfactual_song_ky_only": _dist(cf_song_ky_only),
    }


def _check_anchor_15(start_year: int = 1950, end_year: int = 2049) -> dict:
    # Lấy dải rộng ±2 tháng để không tính nhầm tháng 11/12 lọt sang tháng 1 năm dương kế tiếp.
    all_rows = [
        (y, m, _solar_month_to_lunar(y, m, anchor_day=15))
        for y in range(start_year - 1, end_year + 2)
        for m in range(1, 13)
    ]
    by_year_keys: dict[int, list[tuple[int, int, bool]]] = {}
    for _, _, (ly, lm, is_leap, _, _) in all_rows:
        by_year_keys.setdefault(ly, []).append((ly, lm, bool(is_leap)))

    dups = []
    skipped_true = []
    leap_hit_years = []
    for y in range(start_year, end_year + 1):
        # Kiểm trùng trong cùng năm dương y (giao diện life_arc đi theo tháng dương 1..12)
        yr_rows = [_solar_month_to_lunar(y, m, anchor_day=15) for m in range(1, 13)]
        seen = Counter((r[0], r[1], bool(r[2])) for r in yr_rows)
        dup_k = [k for k, v in seen.items() if v > 1]
        if dup_k:
            dups.append({"year": y, "dup": [[k[0], k[1], k[2]] for k in dup_k]})
        if any(r[2] for r in yr_rows):
            leap_hit_years.append(y)
        # Kiểm tháng âm thường (1..12) bị nhảy cóc hẳn khỏi mọi mốc ngày 15 dương của năm âm y
        non_leap_months = {lm for _, lm, is_leap in by_year_keys.get(y, []) if not is_leap}
        missing = [m for m in range(1, 13) if m not in non_leap_months]
        if missing:
            skipped_true.append({"lunar_year": y, "missing_lunar_months": missing})
    return {
        "range": f"{start_year}–{end_year}",
        "n_years": end_year - start_year + 1,
        "dup_count": len(dups),
        "dup_years": dups,
        "skipped_lunar_year_count": len(skipped_true),
        "skipped_lunar_years": skipped_true,
        "years_hitting_leap_month": len(leap_hit_years),
    }


def main() -> None:
    t0 = time.perf_counter()

    # 1. Đại Vận (2 tầng): 60 Hoa Giáp × 4 tháng × 4 giờ × 5 đại vận hợp lệ (1..5; ci=0 trả available=False) = 4.800 điểm
    dv_pts: list[dict] = []
    dv_blks: list[dict] = []
    # 2. Lưu Niên (3 tầng): 60 Hoa Giáp × 4 tháng × 4 giờ × 10 năm (2020..2029) = 9.600 điểm
    ln_pts: list[dict] = []
    ln_blks: list[dict] = []
    # 3. Lưu Nguyệt (4 tầng): 60 Hoa Giáp × 4 tháng × 1 giờ (Ngọ) × 12 tháng (2026) = 2.880 điểm
    nm_pts: list[dict] = []
    nm_blks: list[dict] = []

    for hg in range(60):
        st = STEMS[hg % 10]
        yb = BRANCHES[hg % 12]
        byear = 1950 + hg  # năm sinh giả lập đều để rải tuổi (can-chi năm truyền tường minh vào cast_la_so)
        birth = f"{byear}-06-15"
        for m in (1, 4, 7, 10):
            for h in ("Tý", "Mão", "Ngọ", "Dậu"):
                ls = cast_la_so(lunar_month=m, lunar_day=15, hour_branch=h, year_stem=st, year_branch=yb, gender="nam")
                ls["birth_year"] = byear
                for ci in range(6):
                    blk = build_block(ls, "dai_van", cycle_index=ci)
                    if blk.get("available"):
                        _wire_layers(ls, birth, blk, "dai_van", {"cycle_index": ci}, with_rules=False)
                        dv_pts.append(_arc_point(blk, "dai_van", f"dv{ci}"))
                        dv_blks.append(blk)
                for yr in range(2020, 2030):
                    blk = build_block(ls, "luu_nien", year=yr)
                    _wire_layers(ls, birth, blk, "luu_nien", {"year": yr}, with_rules=False)
                    ln_pts.append(_arc_point(blk, "luu_nien", str(yr)))
                    ln_blks.append(blk)
                if h == "Ngọ":
                    for mo in range(1, 13):
                        blk = build_block(ls, "luu_nguyet", year=2026, month=mo)
                        _wire_layers(ls, birth, blk, "luu_nguyet", {"year": 2026, "month": mo}, with_rules=False)
                        nm_pts.append(_arc_point(blk, "luu_nguyet", f"2026-{mo:02d}"))
                        nm_blks.append(blk)

    out = {
        "meta": {
            "script": "scripts/tu_vi_lab/kiem_chung_dot_120.py",
            "cohort": "60 Hoa Giáp (birth_year 1950–2009) × 4 tháng (1,4,7,10) × 4 giờ (Tý,Mão,Ngọ,Dậu), nam",
            "runtime_sec": round(time.perf_counter() - t0, 2),
        },
        "layers": {
            "dai_van_2_tang": _summarize(dv_pts, dv_blks),
            "luu_nien_3_tang": _summarize(ln_pts, ln_blks),
            "luu_nguyet_4_tang": _summarize(nm_pts, nm_blks),
        },
        "anchor_15_calendar_1950_2049": _check_anchor_15(1950, 2049),
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DONE in {out['meta']['runtime_sec']} s -> {OUT_JSON}")
    for lk, v in out["layers"].items():
        dh = v["duong_hanh"]
        cf = v["counterfactual_song_ky_only"]
        print(
            f"[{lk:18s}] n={v['n_points']:4d} | tp={v['trung_phung_any']['pct']:5.2f}% | "
            f"diem_quay={v['diem_quay']['pct']:5.2f}% (SK={v['song_ky']['pct']:5.2f}%, LK={v['diem_quay_has_loc_ky']['pct']:5.2f}%, onlyQK={v['diem_quay_only_quyen_or_khoa_ky']['pct']:5.2f}%) | "
            f"DH={dh['DÙNG']['pct']}/{dh['CẨN']['pct']}/{dh['TĨNH']['pct']} | "
            f"CF_SK={cf['DÙNG']['pct']}/{cf['CẨN']['pct']}/{cf['TĨNH']['pct']} | "
            f"khi={v['khi']['mean']:+.4f} [{v['khi']['min']}, {v['khi']['max']}]"
        )
    a15 = out["anchor_15_calendar_1950_2049"]
    print(f"ANCHOR-15 (1950–2049): dup={a15['dup_count']}/100, skipped_true={a15['skipped_lunar_year_count']}/100, leap_hit={a15['years_hitting_leap_month']}/100")


if __name__ == "__main__":
    main()

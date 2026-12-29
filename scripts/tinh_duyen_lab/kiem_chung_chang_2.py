"""Kiểm chứng thực chứng Chặng 2: Tình Duyên · Liên Môn · `gieo_duyen._pair_score`.

Đo:
1. `10.000` cặp `gieo_duyen._pair_score`: kiểm đối xứng `_pair_score(a, b) == _pair_score(b, a)`
   (bao gồm trộn `trung_cung_mode` `"classical"` / `"balanced"` và ma trận `5×5` Nạp Âm).
2. `cham_cap.py` & `hon_nhan_song_phai.py`: đo tỷ lệ nền (`Base Rate`) 5 cấp thử thách
   `L1..L5` trên `600` lá (`300` nam + `300` nữ) cùng `10.000` cặp ghép đôi, đo tỷ lệ
   hạ cấp đối chiếu chéo `doi_chieu_cheo`, độ phủ & `Barnum` của 12 khía cạnh song phái (`200` lá).
   Truyền `--out <path>` nếu muốn xuất số liệu SAU vá mà không ghi đè bản chụp trước vá.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import time
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(_ROOT))

from engine.bat_tu.cast import cast_bat_tu
from engine.bat_tu.gieo_duyen import _nap_am_points, _pair_score, compat_key
from engine.cross_paradigm.hon_nhan_song_phai import luan_hon_nhan_song_phai
from engine.tinh_duyen.cham_cap import cham_cap_do
from engine.tinh_duyen.quy_trinh import build_quy_trinh_day_du
from engine.tu_vi.from_birth import cast_la_so_from_birth

SEED = 20270202
OUT_PATH = _ROOT / "docs" / "nghien-cuu-tinh-duyen-lien-mon" / "so-lieu-chang-2.json"


def main() -> None:
    parser = argparse.ArgumentParser(description="Kiểm chứng thực chứng Chặng 2")
    parser.add_argument("--out", type=Path, default=OUT_PATH, help="Đường dẫn tệp JSON đầu ra")
    args = parser.parse_args()
    out_path = args.out
    t0 = time.perf_counter()
    rng = random.Random(SEED)

    # 1. Kiểm đối xứng _pair_score trên 10.000 cặp (bao gồm trộn trung_cung_mode & 5x5 nạp âm)
    elems = ("mộc", "hỏa", "thổ", "kim", "thủy")
    na_asym = []
    for e1 in elems:
        for e2 in elems:
            p1, _ = _nap_am_points(e1, e2)
            p2, _ = _nap_am_points(e2, e1)
            if p1 != p2:
                na_asym.append({"a": e1, "b": e2, "ab": p1, "ba": p2})

    stems = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
    asym_pairs = 0
    asym_examples = []
    pair_grades = Counter()
    for i in range(10_000):
        y1 = rng.randint(1960, 2005)
        y2 = rng.randint(1960, 2005)
        g1 = rng.choice(("nam", "nữ"))
        g2 = rng.choice(("nam", "nữ"))
        m1 = rng.choice(("classical", "balanced"))
        m2 = rng.choice(("classical", "balanced"))
        dm1 = rng.choice(stems)
        dm2 = rng.choice(stems)
        a = compat_key(y1, day_master=dm1, gender=g1, trung_cung_mode=m1)
        b = compat_key(y2, day_master=dm2, gender=g2, trung_cung_mode=m2)
        sa, _ = _pair_score(a, b)
        sb, _ = _pair_score(b, a)
        if sa != sb:
            asym_pairs += 1
            if len(asym_examples) < 5:
                asym_examples.append({"a": a, "b": b, "ab": sa, "ba": sb})
        bucket = "pos" if sa > 0 else ("zero" if sa == 0 else "neg")
        pair_grades[bucket] += 1

    # 2. Đo Base Rate cham_cap.py (L1..L5) & hon_nhan_song_phai.py (12 khía cạnh) trên 600 lá (300 nam + 300 nữ)
    # Kèm ghép chéo 10.000 cặp nam-nữ từ 600 lá đó.
    n_charts = 600
    start_d = date(1960, 1, 5)
    cap_counts_nu = Counter()
    cap_counts_nam = Counter()
    reconcile_fired = 0
    ranh_gioi_fired = 0
    aspect_concord: dict[str, Counter] = {}
    aspect_fallback = Counter()
    aspect_partial_fallback = Counter()
    l3_drivers_nu = Counter()
    l3_drivers_nam = Counter()
    ranh_gioi_reasons = Counter()
    bt_caps = []
    ls_caps = []
    for i in range(n_charts):
        d = start_d + timedelta(days=i * 27)
        hr = (i * 2 + 1) % 24
        gender = "nữ" if i % 2 == 0 else "nam"
        iso = f"{d.isoformat()}T{hr:02d}:30:00"
        bt = cast_bat_tu(birth_datetime_local=iso, timezone="Asia/Ho_Chi_Minh", gender=gender)
        ls = cast_la_so_from_birth(birth_datetime_local=iso, gender=gender, timezone="Asia/Ho_Chi_Minh")
        qt = build_quy_trinh_day_du(ls, bt, gender=gender)
        cc = cham_cap_do(qt, ls, bt, gender=gender)
        (cap_counts_nu if gender == "nữ" else cap_counts_nam)[cc["cap_do"]] += 1
        if cc.get("doi_chieu_cheo"):
            reconcile_fired += 1
        if cc.get("ranh_gioi"):
            ranh_gioi_fired += 1
            ranh_gioi_reasons[f"L{cc['cap_do']}"] += 1
        if cc["cap_do"] == 3:
            f = cc["_factors"]
            drv = l3_drivers_nu if gender == "nữ" else l3_drivers_nam
            if f["sao_cuong_bien_ham"]:
                drv["sao_cuong_bien_ham"] += 1
            if f["tq_vuong"] and f["co_che_hoa"]:
                drv["tq_vuong_co_che_hoa"] += 1
            if len(f["co_than_qua_tu"]) >= 2:
                drv["co_than_va_qua_tu_ca_hai"] += 1
            if cc.get("doi_chieu_cheo"):
                drv["ha_tu_L4_doi_chieu_cheo"] += 1
        if gender == "nữ":
            ls_caps.append(cc["cap_do"])
        else:
            bt_caps.append(cc["cap_do"])

        # hon_nhan_song_phai (đo 200 lá đại diện cho nhanh)
        if i < 200:
            sp = luan_hon_nhan_song_phai(bat_tu_state=bt, la_so=ls)
            for asp in sp.get("khia_canh", []):
                aid = str(asp.get("id"))
                aspect_concord.setdefault(aid, Counter())[str(asp.get("concord"))] += 1
                lr = str(asp.get("lead_reading") or "")
                cr = str(asp.get("cross_reading") or "")
                if "không kích hoạt tín hiệu riêng" in lr and ("không kích hoạt tín hiệu riêng" in cr or not cr):
                    aspect_fallback[aid] += 1
                elif "không kích hoạt tín hiệu riêng" in lr or "không kích hoạt tín hiệu riêng" in cr:
                    aspect_partial_fallback[aid] += 1

    # 10.000 cặp nam-nữ ghép từ Base Rate 300 nữ × 300 nam
    pair_max_cap = Counter()
    for _ in range(10_000):
        c1 = rng.choice(ls_caps)
        c2 = rng.choice(bt_caps)
        pair_max_cap[max(c1, c2)] += 1

    def _rates(cnt: Counter, tot: int) -> dict:
        return {f"L{k}": {"count": cnt[k], "rate": round(cnt[k] / max(1, tot), 4)} for k in range(1, 6)}

    elapsed = round(time.perf_counter() - t0, 2)
    payload = {
        "seed": SEED,
        "elapsed_seconds": elapsed,
        "gieo_duyen_10000_pairs": {
            "n_pairs": 10_000,
            "nap_am_asymmetric_pairs": na_asym,
            "asymmetric_pair_score_count": asym_pairs,
            "asymmetric_examples": asym_examples,
            "score_sign_counts": dict(pair_grades),
        },
        "cham_cap_base_rate": {
            "n_charts": n_charts,
            "nu_300": _rates(cap_counts_nu, 300),
            "nam_300": _rates(cap_counts_nam, 300),
            "combined_L4_L5_rate_nu": round((cap_counts_nu[4] + cap_counts_nu[5]) / 300, 4),
            "combined_L4_L5_rate_nam": round((cap_counts_nam[4] + cap_counts_nam[5]) / 300, 4),
            "doi_chieu_cheo_lowered_count": reconcile_fired,
            "ranh_gioi_rate": round(ranh_gioi_fired / n_charts, 4),
            "ranh_gioi_by_cap": dict(sorted(ranh_gioi_reasons.items())),
            "l3_drivers_nu": dict(l3_drivers_nu),
            "l3_drivers_nam": dict(l3_drivers_nam),
            "couple_10000_max_cap_rates": _rates(pair_max_cap, 10_000),
        },
        "hon_nhan_song_phai_200": {
            "n_charts": 200,
            "aspects": {
                aid: {
                    "concord": dict(cnt),
                    "fallback_count": aspect_fallback[aid],
                    "fallback_rate": round(aspect_fallback[aid] / 200, 4),
                    "partial_fallback_count": aspect_partial_fallback[aid],
                    "partial_fallback_rate": round(aspect_partial_fallback[aid] / 200, 4),
                }
                for aid, cnt in sorted(aspect_concord.items(), key=lambda kv: int(kv[0]))
            },
        },
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DONE in {elapsed}s -> {out_path}")
    print("asym_pairs:", asym_pairs, "nap_am_asym:", len(na_asym))
    print("nu L1..L5:", {k: cap_counts_nu[k] for k in range(1, 6)}, "L4+L5:", payload["cham_cap_base_rate"]["combined_L4_L5_rate_nu"])
    print("nam L1..L5:", {k: cap_counts_nam[k] for k in range(1, 6)}, "L4+L5:", payload["cham_cap_base_rate"]["combined_L4_L5_rate_nam"])
    print("reconcile lowered:", reconcile_fired, "couple max L4+L5:", round((pair_max_cap[4] + pair_max_cap[5]) / 10000, 4))


if __name__ == "__main__":
    main()

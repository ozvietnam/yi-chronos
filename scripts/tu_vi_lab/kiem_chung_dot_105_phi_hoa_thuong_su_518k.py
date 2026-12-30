"""Chuyên khảo 49 (Đợt 105): Giải phẫu đại số phi_hoa() (Tự Hóa + Trùng Phùng × 5 phái)
và cảnh báo Thiên Thương / Thiên Sứ hội sát (_thuong_su_canh_bao) trên trọn 518.400 lá số.
"""

from __future__ import annotations

import json
import time
from collections import Counter
from pathlib import Path

from engine.tu_vi.an_sao import (
    cast_la_so,
    cuc_so,
    cung_menh_index,
    da_la,
    dia_khong_kiep,
    hoa_linh_tinh,
    huu_bat,
    kinh_duong,
    place_14_chinh_tinh,
    ta_phu,
    thien_khoi_viet,
    tu_vi_position,
    van_khuc,
    van_xuong,
)
from engine.tu_vi.sao_q3 import BRANCHES, STEMS
from engine.tu_vi.tu_hoa_phai import PHAI, bang_tu_hoa
from engine.tu_vi.van_han import _SAT_TINH_SET, _thuong_su_canh_bao, phi_hoa

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-105-phi-hoa-thuong-su-518k.json"
SCHOOLS = list(PHAI.keys())

# Ngũ Hổ Độn: Can năm -> Can tháng Dần (chỉ số 0..9 trong STEMS)
_DAN_CAN = {
    "Giáp": 2, "Kỷ": 2,
    "Ất": 4, "Canh": 4,
    "Bính": 6, "Tân": 6,
    "Đinh": 8, "Nhâm": 8,
    "Mậu": 0, "Quý": 0,
}


def _palace_can_by_branch(year_stem: str) -> list[str]:
    """Trả mảng 12 phần tử: địa chi index (0=Tý..11=Hợi) -> thiên can cung theo Ngũ Hổ Độn."""
    start = _DAN_CAN[year_stem]
    out = [""] * 12
    for offset in range(12):
        bi = (2 + offset) % 12
        out[bi] = STEMS[(start + offset) % 10]
    return out


def _bach_ho_idx(year_branch_idx: int) -> int:
    # Vòng Thái Tuế khởi từ địa chi năm sinh; Bạch Hổ đứng vị trí thứ 8 (Tuế+8)
    return (year_branch_idx + 8) % 12


def _analyze_trung_phung_layer_combos() -> dict:
    """Chứng minh chính xác mọi tổ hợp 2 tầng (100 cặp) và 3 tầng (1.000 bộ ba) × 5 phái."""
    out_2 = {}
    out_3 = {}
    for phai in SCHOOLS:
        bang = bang_tu_hoa(phai)
        # Precompute star -> hoa per stem
        c2 = Counter()
        for c_a in STEMS:
            for c_b in STEMS:
                hits: dict[str, list[str]] = {}
                for c in (c_a, c_b):
                    for hoa, star in bang[c].items():
                        hits.setdefault(star, []).append(hoa)
                has_any = has_sl = has_lk = has_sk = False
                for hs in hits.values():
                    if len(hs) < 2:
                        continue
                    has_any = True
                    if all(h == "Lộc" for h in hs):
                        has_sl = True
                    elif "Lộc" in hs and "Kỵ" in hs:
                        has_lk = True
                    elif hs.count("Kỵ") >= 2:
                        has_sk = True
                if has_any:
                    c2["any_trung_phung"] += 1
                if has_sl:
                    c2["song_loc"] += 1
                if has_lk:
                    c2["loc_ky_xung"] += 1
                if has_sk:
                    c2["song_ky"] += 1
        out_2[phai] = {
            k: {"count": c2[k], "pct": round(c2[k], 4)}
            for k in ("any_trung_phung", "song_loc", "loc_ky_xung", "song_ky")
        }

        c3 = Counter()
        for c_a in STEMS:
            for c_b in STEMS:
                for c_c in STEMS:
                    hits = {}
                    for c in (c_a, c_b, c_c):
                        for hoa, star in bang[c].items():
                            hits.setdefault(star, []).append(hoa)
                    has_any = has_sl = has_lk = has_sk = False
                    for hs in hits.values():
                        if len(hs) < 2:
                            continue
                        has_any = True
                        if all(h == "Lộc" for h in hs):
                            has_sl = True
                        elif "Lộc" in hs and "Kỵ" in hs:
                            has_lk = True
                        elif hs.count("Kỵ") >= 2:
                            has_sk = True
                    if has_any:
                        c3["any_trung_phung"] += 1
                    if has_sl:
                        c3["song_loc"] += 1
                    if has_lk:
                        c3["loc_ky_xung"] += 1
                    if has_sk:
                        c3["song_ky"] += 1
        out_3[phai] = {
            k: {"count": c3[k], "pct": round(c3[k] / 10, 4)}
            for k in ("any_trung_phung", "song_loc", "loc_ky_xung", "song_ky")
        }
    return {"two_layers_100_pairs": out_2, "three_layers_1000_triples": out_3}


def _cross_check_live() -> dict:
    """Đối chiếu công thức nhanh với cast_la_so(), phi_hoa() và _thuong_su_canh_bao() trên 60 lá."""
    mismatches = 0
    for i in range(60):
        m = (i % 12) + 1
        d = (i % 30) + 1
        h1 = (i % 12) + 1
        st = STEMS[i % 10]
        br_idx = (i % 10) % 2 + 2 * ((i // 10) % 6)
        br = BRANCHES[br_idx]
        g = "nam" if i % 2 == 0 else "nữ"
        ls = cast_la_so(lunar_month=m, lunar_day=d, hour_branch=BRANCHES[h1 - 1], year_stem=st, year_branch=br, gender=g)
        pcan = _palace_can_by_branch(st)
        for p in ls["palaces"]:
            if p["can"] != pcan[p["branch_index"]]:
                mismatches += 1
        if ls["thai_tue_belt"]["Bạch Hổ"] != _bach_ho_idx(br_idx):
            mismatches += 1
        # Check _thuong_su_canh_bao on Nô Bộc & Tật Ách
        mi = cung_menh_index(m, h1)
        nb, ta = (mi + 5) % 12, (mi + 7) % 12
        sat_locs = {
            kinh_duong(st), da_la(st),
            *hoa_linh_tinh(br, h1),
            *dia_khong_kiep(h1),
            _bach_ho_idx(br_idx),
        }
        if bool(_thuong_su_canh_bao(ls, nb)) != (nb in sat_locs):
            mismatches += 1
        if bool(_thuong_su_canh_bao(ls, ta)) != (ta in sat_locs):
            mismatches += 1
        # Check Tự Hóa count against phi_hoa(with_rules=False)
        phai = SCHOOLS[i % len(SCHOOLS)]
        ls["tu_hoa_phai"] = phai
        bang = bang_tu_hoa(phai)
        sb = {**ls["chinh_tinh"], **ls["phu_tinh"]}
        fast_cnt = sum(1 for bi in range(12) for star in bang[pcan[bi]].values() if sb.get(star) == bi)
        live_cnt = len(phi_hoa(ls, [], with_rules=False)["tu_hoa"])
        if fast_cnt != live_cnt:
            mismatches += 1
    return {"checked_charts": 60, "mismatches": mismatches}


def _sweep_tu_hoa_518k() -> dict:
    """Quét trọn 518.400 lá số (43.200 cấu hình × 12) cho Tự Hóa × 5 phái."""
    chinh_by_tv = [place_14_chinh_tinh(tv) for tv in range(12)]
    pcan_by_stem = {st: _palace_can_by_branch(st) for st in STEMS}
    out = {}
    for phai in SCHOOLS:
        bang = bang_tu_hoa(phai)
        # Precompute {stem: [(bi, star, hoa), ...]} -> invert to {star: [(bi, hoa)]}
        by_stem_star: dict[str, dict[str, list[str]]] = {}
        for st in STEMS:
            pcan = pcan_by_stem[st]
            # Lập chỉ mục sao -> danh sách (branch_index, hoa) theo can cung của năm sinh
            tmp: dict[str, list[tuple[int, str]]] = {}
            for bi in range(12):
                for hoa, star in bang[pcan[bi]].items():
                    tmp.setdefault(star, []).append((bi, hoa))
            by_stem_star[st] = tmp  # type: ignore[assignment]

        total = ge1 = total_hits = 0
        cnt_hist: Counter[int] = Counter()
        hoa_dist: Counter[str] = Counter()
        for m in range(1, 13):
            tp, hb = ta_phu(m), huu_bat(m)
            for h1 in range(1, 13):
                mi = cung_menh_index(m, h1)
                vx, vk = van_xuong(h1), van_khuc(h1)
                for st in STEMS:
                    cuc_val = cuc_so(st, BRANCHES[mi])
                    tk, tv_star = thien_khoi_viet(st)
                    phu = {
                        "Tả Phù": tp, "Hữu Bật": hb,
                        "Văn Xương": vx, "Văn Khúc": vk,
                        "Thiên Khôi": tk, "Thiên Việt": tv_star,
                    }
                    star_map_req = by_stem_star[st]
                    for d in range(1, 31):
                        chinh = chinh_by_tv[tu_vi_position(cuc_val, d)]
                        n_charts = 12
                        total += n_charts
                        hits = 0
                        for star, pairs in star_map_req.items():
                            pos = chinh.get(star)
                            if pos is None:
                                pos = phu.get(star)
                            if pos is None:
                                continue
                            for bi, hoa in pairs:  # type: ignore[misc]
                                if bi == pos:
                                    hits += 1
                                    hoa_dist[hoa] += n_charts
                        cnt_hist[hits] += n_charts
                        total_hits += hits * n_charts
                        if hits >= 1:
                            ge1 += n_charts

        out[phai] = {
            "total_charts": total,
            "at_least_1_tu_hoa": ge1,
            "at_least_1_pct": round(ge1 / total * 100, 4),
            "zero_tu_hoa": cnt_hist[0],
            "zero_pct": round(cnt_hist[0] / total * 100, 4),
            "mean_per_chart": round(total_hits / total, 4),
            "max_in_chart": max(cnt_hist),
            "by_hoa": {h: hoa_dist[h] for h in ("Lộc", "Quyền", "Khoa", "Kỵ")},
            "count_hist": {str(k): cnt_hist[k] for k in sorted(cnt_hist)},
        }
    return out


def _sweep_thuong_su_518k() -> dict:
    """Quét trọn 518.400 lá số (8.640 cấu hình × 60) cho Thiên Thương / Thiên Sứ hội sát."""
    total = no_boc_hit = tat_ach_hit = any_hit = both_hit = 0
    for m in range(1, 13):
        for h1 in range(1, 13):
            mi = cung_menh_index(m, h1)
            nb, ta = (mi + 5) % 12, (mi + 7) % 12
            kk = dia_khong_kiep(h1)
            for hg in range(60):
                st = STEMS[hg % 10]
                br_idx = hg % 12
                br = BRANCHES[br_idx]
                sat_locs = {
                    kinh_duong(st), da_la(st),
                    *hoa_linh_tinh(br, h1),
                    *kk,
                    _bach_ho_idx(br_idx),
                }
                nb_h = nb in sat_locs
                ta_h = ta in sat_locs
                n_charts = 60  # 30 ngày × 2 giới
                total += n_charts
                if nb_h:
                    no_boc_hit += n_charts
                if ta_h:
                    tat_ach_hit += n_charts
                if nb_h or ta_h:
                    any_hit += n_charts
                if nb_h and ta_h:
                    both_hit += n_charts
    return {
        "total_charts": total,
        "sat_tinh_set_size": len(_SAT_TINH_SET),
        "no_boc_thien_thuong": {"count": no_boc_hit, "pct": round(no_boc_hit / total * 100, 4)},
        "tat_ach_thien_su": {"count": tat_ach_hit, "pct": round(tat_ach_hit / total * 100, 4)},
        "any_of_two": {"count": any_hit, "pct": round(any_hit / total * 100, 4)},
        "both_palaces": {"count": both_hit, "pct": round(both_hit / total * 100, 4)},
    }


def run_sweep() -> dict:
    t0 = time.perf_counter()
    cross = _cross_check_live()
    combos = _analyze_trung_phung_layer_combos()
    tu_hoa = _sweep_tu_hoa_518k()
    thuong_su = _sweep_thuong_su_518k()
    elapsed = round(time.perf_counter() - t0, 2)
    return {
        "elapsed_sec": elapsed,
        "cross_check_live": cross,
        "trung_phung_layer_combos": combos,
        "tu_hoa_518k_by_school": tu_hoa,
        "thuong_su_518k": thuong_su,
    }


def main() -> None:
    res = run_sweep()
    OUT_JSON.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {OUT_JSON} in {res['elapsed_sec']}s | cross_mismatches={res['cross_check_live']['mismatches']}")
    print("2-layer mac_dinh:", res["trung_phung_layer_combos"]["two_layers_100_pairs"]["mac_dinh"])
    print("3-layer mac_dinh:", res["trung_phung_layer_combos"]["three_layers_1000_triples"]["mac_dinh"])
    for p in SCHOOLS:
        th = res["tu_hoa_518k_by_school"][p]
        print(f"Tu Hoa {p}: >=1={th['at_least_1_pct']}% mean={th['mean_per_chart']} max={th['max_in_chart']}")
    print("Thuong/Su 518k:", res["thuong_su_518k"])


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Đợt 66 — Quét vét cạn `518.400` lá số cho toàn bộ `1.807` luật *Toàn Thư* Q1 (`289` + `4` `khong_the_co`), Q2 (`464`), Q3 (`1.054`).

Đo chính xác:
1. Tần suất thật trên đủ `518.400` lá hợp lệ (`60` can chi năm × `12` tháng × `30` ngày × `12` giờ × `2` giới).
2. Độ nhạy theo `3` bảng Tứ Hóa (`mac_dinh`, `trung_chau`, `toan_thu_gian_the`) — vì `hoa_loc/quyen/khoa/ky` & `ky:tot/xau` đổi theo phái.
3. Độ nhạy theo `4` bảng độ sáng (`toan_thu` mặc định của `doc_bang`, `mac_dinh`, `trung_chau`, `tan_bien`) cho các luật `sang`/`toi`.
4. Chứng minh đại số + kiểm vét cạn `0 / 518.400` cho `4` mục `khong_the_co` ở `toan_thu_q1.json`.
5. Bước nhảy số trang & luật trùng `(cung/loai, sao, khi)`.
6. Đối chứng trực tiếp `300` lá ngẫu nhiên cố định hạt giống với `La.dung()` thật (`0` lệch).

Không dùng mô hình ngôn ngữ, không đường dẫn cá nhân, không dữ liệu đời tư.
"""
from __future__ import annotations

import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi import an_sao as an
from engine.tu_vi.hoa_ky import CHO_SANG
from engine.tu_vi.khop_la import _CHINH, IDX_TO_CHI
from engine.tu_vi.la_so_input_builder import CAN_VI_TO_CANON, build_la_so_input
from engine.tu_vi.mieu_vuong_ham import nhom_sang
from engine.tu_vi.nguyet_do import La, doc_dieu_kien
from engine.tu_vi.sao_q3 import build_sao_q3
from engine.tu_vi.tu_hoa_phai import bang_tu_hoa
from engine.tu_vi.viet_names import vi_chi, vi_star

OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-66-toan-thu-q123-518k.json"
STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
PAL_12 = [
    "menh", "huynh_de", "phu_the", "tu_tuc", "tai_bach", "tat_ach",
    "thien_di", "no_boc", "quan_loc", "dien_trach", "phuc_duc", "phu_mau",
]
ALL_STARS = [
    "bach_ho", "cu_mon", "da_la", "dia_khong", "dia_kiep", "hoa_khoa", "hoa_ky", "hoa_loc",
    "hoa_quyen", "hoa_tinh", "hong_loan", "huu_bat", "kinh_duong", "liem_trinh", "linh_tinh",
    "loc_ton", "pha_quan", "ta_phu", "tang_mon", "thai_am", "thai_duong", "thai_tue",
    "tham_lang", "that_sat", "thien_co", "thien_dong", "thien_hinh", "thien_hu", "thien_khoc",
    "thien_khoi", "thien_luong", "thien_ma", "thien_phu", "thien_rieu", "thien_tuong",
    "thien_viet", "triet", "tu_vi", "tuan", "van_khuc", "van_xuong", "vu_khuc",
]
STAR_BIT = {s: 1 << i for i, s in enumerate(ALL_STARS)}
CHINH_MASK = sum(STAR_BIT[s] for s in _CHINH if s in STAR_BIT)
VI2CODE = {vi_star(s): s for s in ALL_STARS}
VI2CODE["Tả Phù"] = "ta_phu"
HOA_TO_STAR = {
    "loc": "hoa_loc", "quyen": "hoa_quyen", "khoa": "hoa_khoa", "ky": "hoa_ky",
    "hoa_loc": "hoa_loc", "hoa_quyen": "hoa_quyen", "hoa_khoa": "hoa_khoa", "hoa_ky": "hoa_ky",
    "Lộc": "hoa_loc", "Quyền": "hoa_quyen", "Khoa": "hoa_khoa", "Kỵ": "hoa_ky",
}
CHO_SANG_IDX: dict[str, int] = {}
for _s_vi, _chis in CHO_SANG.items():
    _code = VI2CODE[_s_vi]
    _mask = 0
    for _c in _chis:
        _mask |= 1 << BRANCHES.index(_c)
    CHO_SANG_IDX[_code] = _mask

CHI_TO_IDX = {c: i for i, c in enumerate(IDX_TO_CHI)}
CHI_NAME_TO_CANON = {vi_chi(c): c for c in IDX_TO_CHI}
PHAI_LIST = ("mac_dinh", "trung_chau", "toan_thu_gian_the")
SANG_LIST = ("toan_thu", "", "trung_chau", "tan_bien")
YEAR_MINOR_STARS = ("bach_ho", "hong_loan", "tang_mon", "thai_tue", "thien_hu", "thien_khoc")
MONTH_MINOR_STARS = ("thien_hinh", "thien_rieu")


def _mask_of(ds: list[str]) -> int:
    m = 0
    for s in ds:
        m |= STAR_BIT[s]
    return m


def _compile_dk(dk: list) -> list[tuple]:
    out = []
    for noi, muc, ds in dk:
        if muc in ("co", "mot", "khong", "hoi", "hoimot", "khonghoi", "it2"):
            out.append((noi, muc, _mask_of(ds)))
        elif muc in ("sang", "toi"):
            if ds == ["*"]:
                out.append((noi, f"{muc}_any", tuple(_CHINH)))
            else:
                out.append((noi, muc, tuple(ds)))
        elif muc in ("chi", "chinam"):
            out.append((noi, muc, frozenset(ds)))
        elif muc in ("can", "gioi"):
            out.append((noi, muc, frozenset(ds)))
        elif muc == "ky":
            out.append((noi, muc, "tot" in ds))
        elif muc in ("vcd", "don", "than"):
            out.append((noi, muc, None))
        else:
            raise ValueError(f"Unsupported op {muc}")
    return out


def _eval_compiled(
    cdk: list[tuple],
    pos_mask: list[int],
    ci: int,
    menh_i: int,
    than_i: int,
    can_canon: str,
    chi_nam_canon: str,
    gender: str,
    sang_mask: dict[str, int],
    toi_mask: dict[str, int],
    hoa_ky_star: str,
    hoa_ky_ci: int,
) -> bool:
    for noi, muc, arg in cdk:
        g = menh_i if noi == "menh" else ci
        m = pos_mask[g]
        if muc == "co":
            if (m & arg) != arg:
                return False
        elif muc == "mot":
            if (m & arg) == 0:
                return False
        elif muc == "khong":
            if (m & arg) != 0:
                return False
        elif muc == "hoi":
            vung = m | pos_mask[(g + 4) % 12] | pos_mask[(g + 8) % 12] | pos_mask[(g + 6) % 12]
            if (vung & arg) != arg:
                return False
        elif muc == "hoimot":
            vung = m | pos_mask[(g + 4) % 12] | pos_mask[(g + 8) % 12] | pos_mask[(g + 6) % 12]
            if (vung & arg) == 0:
                return False
        elif muc == "khonghoi":
            vung = m | pos_mask[(g + 4) % 12] | pos_mask[(g + 8) % 12] | pos_mask[(g + 6) % 12]
            if (vung & arg) != 0:
                return False
        elif muc == "it2":
            vung = m | pos_mask[(g + 4) % 12] | pos_mask[(g + 8) % 12] | pos_mask[(g + 6) % 12]
            if (vung & arg).bit_count() < 2:
                return False
        elif muc == "sang_any":
            gbit = 1 << g
            if not any((m & STAR_BIT[s]) and (sang_mask[s] & gbit) for s in arg):
                return False
        elif muc == "toi_any":
            gbit = 1 << g
            if not any((m & STAR_BIT[s]) and (toi_mask[s] & gbit) for s in arg):
                return False
        elif muc == "sang":
            gbit = 1 << g
            for s in arg:
                if not (m & STAR_BIT[s]) or not (sang_mask[s] & gbit):
                    return False
        elif muc == "toi":
            gbit = 1 << g
            for s in arg:
                if not (m & STAR_BIT[s]) or not (toi_mask[s] & gbit):
                    return False
        elif muc == "chi":
            if IDX_TO_CHI[g] not in arg:
                return False
        elif muc == "chinam":
            if chi_nam_canon not in arg:
                return False
        elif muc == "can":
            if can_canon not in arg:
                return False
        elif muc == "gioi":
            if gender not in arg:
                return False
        elif muc == "ky":
            is_tot = bool(CHO_SANG_IDX.get(hoa_ky_star, 0) & (1 << g))
            if is_tot != arg:
                return False
        elif muc == "vcd":
            if (m & CHINH_MASK) != 0:
                return False
        elif muc == "don":
            if (m & CHINH_MASK).bit_count() != 1:
                return False
        elif muc == "than":
            if than_i != g:
                return False
        else:
            raise ValueError(muc)
    return True


def _build_sang_bitmasks(sach: str) -> tuple[dict[str, int], dict[str, int]]:
    sm: dict[str, int] = {}
    tm: dict[str, int] = {}
    for s in _CHINH:
        sv = vi_star(s)
        s_bits = 0
        t_bits = 0
        for ci in range(12):
            lv = nhom_sang(sv, vi_chi(IDX_TO_CHI[ci]), sach)
            if lv == "sang":
                s_bits |= 1 << ci
            elif lv == "toi":
                t_bits |= 1 << ci
        sm[s] = s_bits
        tm[s] = t_bits
    return sm, tm


def _check_page_jumps(rows: list[dict]) -> list[dict]:
    return [
        {"from_ma": a["ma"], "from_trang": a["trang"], "to_ma": b["ma"], "to_trang": b["trang"]}
        for a, b in zip(rows, rows[1:])
        if b["trang"] < a["trang"]
    ]


def _check_dups(rows: list[dict], key_field: str) -> list[dict]:
    seen: dict[tuple[str, str, str], list[int]] = {}
    for r in rows:
        k = (r[key_field], r["sao"], r["khi"])
        seen.setdefault(k, []).append(r["ma"])
    return [
        {key_field: k[0], "sao": k[1], "khi": k[2], "mas": v}
        for k, v in seen.items()
        if len(v) > 1
    ]


def _prove_q1_khong_the_co() -> dict:
    """Chứng minh đại số trên toàn bộ 12 vị trí an Tử Vi (và quét cặp đối chiếu)."""
    pairs = [
        ("thien_phu", "thai_duong", "parity_odd"),
        ("cu_mon", "tu_vi", "parity_odd"),
        ("thien_luong", "cu_mon", "fixed_dist_2"),
        ("pha_quan", "thien_luong", "parity_odd"),
    ]
    results = []
    for a, b, rule in pairs:
        dists = sorted({(pos[a] - pos[b]) % 12 for pos in [{VI2CODE[s]: ci for s, ci in an.place_14_chinh_tinh(tv).items()} for tv in range(12)]})
        if rule == "parity_odd":
            holds = all(d % 2 == 1 for d in dists)
            can_hoi = any(d in (0, 4, 8, 6) for d in dists)
        else:
            holds = dists == [2] or dists == [10]
            can_hoi = any(d in (0, 4, 8, 6) for d in dists)
        results.append({
            "pair": [a, b],
            "claim": rule,
            "distances_mod12": dists,
            "claim_holds_all_12_tu_vi": holds,
            "ever_in_same_or_tam_phuong_tu_chinh": can_hoi,
        })
    return {"checked": len(results), "all_verified": all(r["claim_holds_all_12_tu_vi"] and not r["ever_in_same_or_tam_phuong_tu_chinh"] for r in results), "items": results}


def _prove_new_findings() -> dict:
    """Chứng minh đại số các phát hiện mới: 10081/10082/10102 (0/518.400), #272 (100%), và lỗi #60260 `toi:*`."""
    diffs_dk_vx = sorted({(an.dia_khong_kiep(h)[0] - an.van_xuong(h)) % 12 for h in range(1, 13)})
    sums_dkp_vx = sorted({(an.dia_khong_kiep(h)[1] + an.van_xuong(h)) % 12 for h in range(1, 13)})
    sums_dk_vk = sorted({(an.dia_khong_kiep(h)[0] + an.van_khuc(h)) % 12 for h in range(1, 13)})
    diffs_vk_dkp = sorted({(an.van_khuc(h) - an.dia_khong_kiep(h)[1]) % 12 for h in range(1, 13)})
    vx_dk_hits = [h for h in range(1, 13) if an.van_xuong(h) in an.dia_khong_kiep(h)]
    vk_dk_hits = [h for h in range(1, 13) if an.van_khuc(h) in an.dia_khong_kiep(h)]

    hl_same = [
        (yb, h) for yb in BRANCHES for h in range(1, 13)
        if an.hoa_linh_tinh(yb, h)[0] == an.hoa_linh_tinh(yb, h)[1]
    ]

    tv_272_miss = []
    for tv in range(12):
        pos = an.place_14_chinh_tinh(tv)
        tvi = pos["Tử Vi"]
        vung = {(tvi + k) % 12 for k in (0, 4, 8, 6)}
        if not any(pos[s] in vung for s in ("Thất Sát", "Phá Quân", "Tham Lang")):
            tv_272_miss.append(tv)

    # Exact #60260 toi:* (live buggy == 1) vs toimot:* (>= 1) across 518,400 charts
    sang_toi_cnt = {}
    pairs_2_toi = []
    for tv in range(12):
        pos = an.place_14_chinh_tinh(tv)
        cnt_toi = [0] * 12
        by_ci: dict[int, list[str]] = {}
        for sv, ci in pos.items():
            if nhom_sang(sv, vi_chi(IDX_TO_CHI[ci]), "toan_thu") == "toi":
                cnt_toi[ci] += 1
                by_ci.setdefault(ci, []).append(sv)
        sang_toi_cnt[tv] = cnt_toi
        for ci, stars in by_ci.items():
            if len(stars) >= 2:
                pairs_2_toi.append({"tv_chi": vi_chi(IDX_TO_CHI[tv]), "palace_chi": vi_chi(IDX_TO_CHI[ci]), "stars": sorted(stars)})

    tk_by_bi = []
    for bi, yb in enumerate(BRANCHES):
        st = STEMS[bi % 10]
        ls0 = an.cast_la_so(lunar_month=1, lunar_day=1, hour_branch="Tý", year_stem=st, year_branch=yb, gender="nam")
        tk_by_bi.append(build_la_so_input(ls0, "nam", 1984, 42)["sao_nho"]["thien_khoc"] % 12)
    c_eq1 = c_ge2 = c_ge1 = 0
    for cc in range(60):
        st = STEMS[cc % 10]
        tk_i = tk_by_bi[cc % 12]
        for m in range(1, 13):
            for h in range(1, 13):
                menh_i = an.cung_menh_index(m, h)
                if menh_i != tk_i:
                    continue
                cuc = an.cuc_so(st, BRANCHES[menh_i])
                for d in range(1, 31):
                    n_t = sang_toi_cnt[an.tu_vi_position(cuc, d)][menh_i]
                    if n_t == 1:
                        c_eq1 += 2
                    elif n_t >= 2:
                        c_ge2 += 2
                    if n_t >= 1:
                        c_ge1 += 2

    return {
        "q3_10081_10082_invariants": {
            "dk_minus_vx_mod12": diffs_dk_vx,
            "dkp_plus_vx_mod12": sums_dkp_vx,
            "dk_plus_vk_mod12": sums_dk_vk,
            "vk_minus_dkp_mod12": diffs_vk_dkp,
            "vx_meets_dk_or_dkp_hours": vx_dk_hits,
            "vk_meets_dk_or_dkp_hours": vk_dk_hits,
        },
        "q3_10102_hoa_linh_same_palace": {"matching_pairs_of_144": len(hl_same), "pairs": hl_same},
        "q2_han_272_tautology": {"tv_anchors_missing_sat_pha_tham": tv_272_miss},
        "q1_60260_toi_wildcard_bug": {
            "palaces_with_2plus_dark_stars": pairs_2_toi,
            "live_buggy_eq1_charts": c_eq1,
            "silently_dropped_ge2_charts": c_ge2,
            "intended_ge1_charts": c_ge1,
            "dropped_pct_of_intended": round(c_ge2 * 100.0 / c_ge1, 2),
        },
    }


def main() -> int:
    t0 = time.time()
    q_raw = {}
    for qname in ("q1", "q2", "q3"):
        q_raw[qname] = json.loads((ROOT / f"data/tu_vi/toan_thu_{qname}.json").read_text(encoding="utf-8"))

    # Parse rules
    rules: list[dict] = []
    for qname in ("q1", "q2", "q3"):
        for r in q_raw[qname]["y"]:
            dk = doc_dieu_kien(r["khi"])
            cdk = _compile_dk(dk)
            uses_hoa = any(
                mu in ("co", "mot", "khong", "hoi", "hoimot", "khonghoi", "it2")
                and any(s in ("hoa_loc", "hoa_quyen", "hoa_khoa", "hoa_ky") for s in ds)
                for _, mu, ds in dk
            ) or any(mu == "ky" for _, mu, _ in dk) or r["sao"] in ("hoa_loc", "hoa_quyen", "hoa_khoa", "hoa_ky")
            uses_sang = any(mu in ("sang", "toi") for _, mu, _ in dk)
            has_gioi = any(mu == "gioi" for _, mu, _ in dk)
            rules.append({
                "q": qname,
                "ma": r["ma"],
                "cung": r["cung"] if qname != "q2" else r["loai"],
                "loai": r.get("loai", ""),
                "sao": r["sao"],
                "sao_bit": STAR_BIT[r["sao"]],
                "khi": r["khi"],
                "trang": r["trang"],
                "dk": dk,
                "cdk": cdk,
                "uses_hoa": uses_hoa,
                "uses_sang": uses_sang,
                "has_gioi": has_gioi,
            })

    q1_idx = [i for i, r in enumerate(rules) if r["q"] == "q1"]
    q2m_idx = [i for i, r in enumerate(rules) if r["q"] == "q2" and r["loai"] == "menh"]
    q2h_idx = [i for i, r in enumerate(rules) if r["q"] == "q2" and r["loai"] == "han"]
    q3_idx = [i for i, r in enumerate(rules) if r["q"] == "q3"]

    # Brightness bitmasks
    sang_maps = {sk: _build_sang_bitmasks(sk) for sk in SANG_LIST}

    # Tu Hoa per school: stem_idx -> list[(hoa_star_code, target_star_code)]
    stem_hoa = {}
    stem_ky_target = {}
    for phai in PHAI_LIST:
        tbl = bang_tu_hoa(phai)
        stem_hoa[phai] = [
            [(HOA_TO_STAR[h], VI2CODE[s_vi]) for h, s_vi in tbl[st].items()]
            for st in STEMS
        ]
        stem_ky_target[phai] = [
            next(t for h, t in stem_hoa[phai][si] if h == "hoa_ky")
            for si in range(10)
        ]

    # Precompute 14 main stars
    tv_14_pos = [{VI2CODE[s]: ci for s, ci in an.place_14_chinh_tinh(tv).items()} for tv in range(12)]
    tv_14_masks = []
    for tv in range(12):
        ms = [0] * 12
        for s, ci in tv_14_pos[tv].items():
            ms[ci] |= STAR_BIT[s]
        tv_14_masks.append(ms)

    # Precompute cc_static including year-branch minor stars directly from build_la_so_input
    cc_static = []
    for cc in range(60):
        st, yb = STEMS[cc % 10], BRANCHES[cc % 12]
        ls0 = an.cast_la_so(lunar_month=1, lunar_day=1, hour_branch="Tý", year_stem=st, year_branch=yb, gender="nam")
        inp0 = build_la_so_input(ls0, "nam", birth_year=1984, age_mu=42)
        sn0 = inp0["sao_nho"]
        lt_i = an.loc_ton(st)
        q3s = build_sao_q3(
            year_stem=st, year_branch=yb, gender="nam",
            lunar_month=1, lunar_day=1, loc_ton_idx=lt_i,
            van_xuong_idx=0, van_khuc_idx=0, menh_idx=0,
        )
        ki, vi = an.thien_khoi_viet(st)
        m = [0] * 12
        m[lt_i] |= STAR_BIT["loc_ton"]
        m[an.kinh_duong(st)] |= STAR_BIT["kinh_duong"]
        m[an.da_la(st)] |= STAR_BIT["da_la"]
        m[ki] |= STAR_BIT["thien_khoi"]
        m[vi] |= STAR_BIT["thien_viet"]
        m[q3s["thien_ma"]] |= STAR_BIT["thien_ma"]
        for ci in q3s["tuan"]:
            m[ci % 12] |= STAR_BIT["tuan"]
        for ci in q3s["triet"]:
            m[ci % 12] |= STAR_BIT["triet"]
        for ms_name in YEAR_MINOR_STARS:
            m[sn0[ms_name] % 12] |= STAR_BIT[ms_name]
        cc_static.append(m)

    # Precompute month minor stars (thien_hinh, thien_rieu)
    month_minor = {}
    for m_num in range(1, 13):
        ls_m = an.cast_la_so(lunar_month=m_num, lunar_day=1, hour_branch="Tý", year_stem="Giáp", year_branch="Tý", gender="nam")
        sn_m = build_la_so_input(ls_m, "nam", birth_year=1984, age_mu=42)["sao_nho"]
        month_minor[m_num] = [(ms_name, sn_m[ms_name] % 12) for ms_name in MONTH_MINOR_STARS]

    bh_aux = {}
    for bi, yb in enumerate(BRANCHES):
        for hi in range(12):
            h_num = hi + 1
            ht, lt = an.hoa_linh_tinh(yb, h_num)
            dk_i, dkp_i = an.dia_khong_kiep(h_num)
            bh_aux[(bi, hi)] = {
                "hoa_tinh": ht, "linh_tinh": lt,
                "dia_khong": dk_i, "dia_kiep": dkp_i,
                "van_xuong": an.van_xuong(h_num), "van_khuc": an.van_khuc(h_num),
            }

    # Index non-han rules by palace
    cung_offset = {c: PAL_12.index(c) for c in PAL_12}
    rules_by_cung: dict[str, list[int]] = {}
    for idx in q1_idx + q2m_idx + q3_idx:
        rules_by_cung.setdefault(rules[idx]["cung"], []).append(idx)

    # Also group by sao for super-fast dispatch inside each palace
    rules_by_cung_sao: dict[str, list[tuple[int, list[int]]]] = {}
    for c_name, idxs in rules_by_cung.items():
        by_sao: dict[int, list[int]] = {}
        for idx in idxs:
            by_sao.setdefault(rules[idx]["sao_bit"], []).append(idx)
        rules_by_cung_sao[c_name] = list(by_sao.items())

    q2h_by_sao: dict[int, list[int]] = {}
    for idx in q2h_idx:
        q2h_by_sao.setdefault(rules[idx]["sao_bit"], []).append(idx)
    q2h_groups = list(q2h_by_sao.items())

    # 1. Cross-check 300 random deterministic charts against real La.dung() for ALL 1,807 rules!
    rng = random.Random(20261231)
    mismatches = 0
    checks = 0
    sm_tt, tm_tt = sang_maps["toan_thu"]
    for _ in range(300):
        cc = rng.randrange(60)
        si, bi = cc % 10, cc % 12
        st, yb = STEMS[si], BRANCHES[bi]
        m_num = rng.randint(1, 12)
        d_num = rng.randint(1, 30)
        hi = rng.randrange(12)
        gender_vi = rng.choice(["nam", "nữ"])
        g_code = "M" if gender_vi == "nam" else "F"
        phai = rng.choice(PHAI_LIST)
        ls = an.cast_la_so(lunar_month=m_num, lunar_day=d_num, hour_branch=BRANCHES[hi], year_stem=st, year_branch=yb, gender=gender_vi)
        ls["tu_hoa"] = bang_tu_hoa(phai)[st]
        inp = build_la_so_input(ls, gender_vi, birth_year=1990, age_mu=36)
        la = La(inp)
        la.sach_sang = "toan_thu"

        menh_i = an.cung_menh_index(m_num, hi + 1)
        than_i = (2 + m_num - 1 + hi) % 12
        assert la.cung["menh"] == menh_i
        assert la.than == than_i
        cuc = an.cuc_so(st, BRANCHES[menh_i])
        tv_i = an.tu_vi_position(cuc, d_num)
        t14 = tv_14_pos[tv_i]
        tp_i, hb_i = an.ta_phu(m_num), an.huu_bat(m_num)
        ba = bh_aux[(bi, hi)]
        pm = [cc_static[cc][ci] | tv_14_masks[tv_i][ci] for ci in range(12)]
        pm[tp_i] |= STAR_BIT["ta_phu"]
        pm[hb_i] |= STAR_BIT["huu_bat"]
        for sn, ci_s in ba.items():
            pm[ci_s] |= STAR_BIT[sn]
        for mn_name, mn_ci in month_minor[m_num]:
            pm[mn_ci] |= STAR_BIT[mn_name]
        for h_star, t_star in stem_hoa[phai][si]:
            t_ci = t14[t_star] if t_star in t14 else (tp_i if t_star == "ta_phu" else hb_i if t_star == "huu_bat" else ba[t_star])
            pm[t_ci] |= STAR_BIT[h_star]
        ky_star = stem_ky_target[phai][si]
        ky_ci = t14[ky_star] if ky_star in t14 else (tp_i if ky_star == "ta_phu" else hb_i if ky_star == "huu_bat" else ba[ky_star])
        can_canon = CAN_VI_TO_CANON[st]
        chi_nam_canon = IDX_TO_CHI[bi]
        # Verify exact bitmask equivalence on ALL 42 stars x 12 palaces!
        for ci_x in range(12):
            real_42 = _mask_of([s for s in la.cho[ci_x] if s in STAR_BIT])
            assert pm[ci_x] == real_42, f"mask mismatch cc={cc} m={m_num} d={d_num} h={hi} ci={ci_x}: {pm[ci_x] ^ real_42}"
        # Spot-check ALL 1,807 rules on this chart
        for r in rules:
            if r["q"] == "q2" and r["loai"] == "han":
                ci_r = rng.randrange(12)
            else:
                ci_r = la.cung[r["cung"]]
            real_ok = (r["sao"] in la.cho[ci_r]) and (la.dung(r["dk"], ci_r) is not None)
            fast_ok = bool(pm[ci_r] & r["sao_bit"]) and _eval_compiled(
                r["cdk"], pm, ci_r, menh_i, than_i, can_canon, chi_nam_canon, g_code, sm_tt, tm_tt, ky_star, ky_ci
            )
            checks += 1
            if real_ok != fast_ok:
                mismatches += 1
                if mismatches <= 5:
                    print(f"MISMATCH {r['q']} #{r['ma']} {r['khi']} real={real_ok} fast={fast_ok}")
    assert mismatches == 0, f"Cross-check failed: {mismatches}/{checks}"

    # 2. Full exhaustive 518,400 sweep under baseline: phai="mac_dinh", sang="toan_thu"
    #    Plus exact delta sweeps for:
    #    - Tu Hoa schools ("trung_chau", "toan_thu_gian_the") on ALL rules where uses_hoa=True
    #    - Brightness schools ("", "trung_chau", "tan_bien") on ALL rules where uses_sang=True
    n_rules = len(rules)
    cnt_base = [0] * n_rules          # mac_dinh + toan_thu (for han: at cung Mệnh)
    cnt_han_any = {p: [0] * n_rules for p in PHAI_LIST}  # for q2 han: >= 1 of 12 palaces
    cnt_hoa_school = {p: [0] * n_rules for p in PHAI_LIST}
    cnt_sang_school = {sk: [0] * n_rules for sk in SANG_LIST}

    # Build fast lists for sensitivity checks
    hoa_cung_groups: dict[str, list[tuple[int, list[int]]]] = {}
    for idx in q1_idx + q2m_idx + q3_idx:
        if rules[idx]["uses_hoa"]:
            hoa_cung_groups.setdefault(rules[idx]["cung"], []).append((idx, []))
    hoa_cung_sao: dict[str, list[tuple[int, list[int]]]] = {}
    for c_name, pairs_c in hoa_cung_groups.items():
        by_sao: dict[int, list[int]] = {}
        for idx, _ in pairs_c:
            by_sao.setdefault(rules[idx]["sao_bit"], []).append(idx)
        hoa_cung_sao[c_name] = list(by_sao.items())

    sang_cung_sao: dict[str, list[tuple[int, list[int]]]] = {}
    for idx in q1_idx + q2m_idx + q3_idx:
        if rules[idx]["uses_sang"]:
            sang_cung_sao.setdefault(rules[idx]["cung"], []).append((idx, []))
    sang_cung_sao_map: dict[str, list[tuple[int, list[int]]]] = {}
    for c_name, pairs_c in sang_cung_sao.items():
        by_sao: dict[int, list[int]] = {}
        for idx, _ in pairs_c:
            by_sao.setdefault(rules[idx]["sao_bit"], []).append(idx)
        sang_cung_sao_map[c_name] = list(by_sao.items())

    q2h_hoa_groups = [
        (sb, [i for i in idxs if rules[i]["uses_hoa"]])
        for sb, idxs in q2h_groups
        if any(rules[i]["uses_hoa"] for i in idxs)
    ]

    # Also build fast lookup for non-hoa rules (only evaluated once per base chart!)
    non_hoa_cung_sao: dict[str, list[tuple[int, list[int]]]] = {}
    for c_name, grp in rules_by_cung_sao.items():
        lst = []
        for sb, idxs in grp:
            nh = [i for i in idxs if not rules[i]["uses_hoa"]]
            if nh:
                lst.append((sb, nh))
        if lst:
            non_hoa_cung_sao[c_name] = lst

    q2h_non_hoa_groups = [
        (sb, [i for i in idxs if not rules[i]["uses_hoa"]])
        for sb, idxs in q2h_groups
        if any(not rules[i]["uses_hoa"] for i in idxs)
    ]

    # Pre-split sang non-hoa vs hoa rules
    sang_non_hoa_cung_sao = {
        c: [(sb, [i for i in idxs if not rules[i]["uses_hoa"]]) for sb, idxs in grp if any(not rules[i]["uses_hoa"] for i in idxs)]
        for c, grp in sang_cung_sao_map.items()
    }
    sang_non_hoa_cung_sao = {c: v for c, v in sang_non_hoa_cung_sao.items() if v}

    total_charts = 0
    for cc in range(60):
        si, bi = cc % 10, cc % 12
        st = STEMS[si]
        can_canon = CAN_VI_TO_CANON[st]
        chi_nam_canon = IDX_TO_CHI[bi]
        static_m = cc_static[cc]
        hoa_lists = [(p, stem_hoa[p][si], stem_ky_target[p][si]) for p in PHAI_LIST]

        for m_num in range(1, 13):
            tp_i = an.ta_phu(m_num)
            hb_i = an.huu_bat(m_num)
            mm_list = month_minor[m_num]
            for hi in range(12):
                menh_i = an.cung_menh_index(m_num, hi + 1)
                than_i = (2 + m_num - 1 + hi) % 12
                cuc = an.cuc_so(st, BRANCHES[menh_i])
                ba = bh_aux[(bi, hi)]
                base_m = static_m[:]
                base_m[tp_i] |= STAR_BIT["ta_phu"]
                base_m[hb_i] |= STAR_BIT["huu_bat"]
                for sn, ci_s in ba.items():
                    base_m[ci_s] |= STAR_BIT[sn]
                for mn_name, mn_ci in mm_list:
                    base_m[mn_ci] |= STAR_BIT[mn_name]
                cung_to_ci = {c: (menh_i - cung_offset[c]) % 12 for c in PAL_12}

                for d_num in range(1, 31):
                    tv_i = an.tu_vi_position(cuc, d_num)
                    t14 = tv_14_pos[tv_i]
                    pos_base = [base_m[ci] | tv_14_masks[tv_i][ci] for ci in range(12)]
                    total_charts += 2

                    # Baseline school (mac_dinh) for ALL non-hoa rules (identical across Tu Hoa schools!)
                    pm_md = pos_base[:]
                    for h_star, t_star in stem_hoa["mac_dinh"][si]:
                        t_ci = t14[t_star] if t_star in t14 else (tp_i if t_star == "ta_phu" else hb_i if t_star == "huu_bat" else ba[t_star])
                        pm_md[t_ci] |= STAR_BIT[h_star]
                    ky_s_md = stem_ky_target["mac_dinh"][si]
                    ky_ci_md = t14[ky_s_md] if ky_s_md in t14 else (tp_i if ky_s_md == "ta_phu" else hb_i if ky_s_md == "huu_bat" else ba[ky_s_md])

                    # Non-hoa rules across Q1/Q2m/Q3 (sang="toan_thu")
                    for c_name, grp in non_hoa_cung_sao.items():
                        ci = cung_to_ci[c_name]
                        p_bit = pm_md[ci]
                        for sb, idxs in grp:
                            if not (p_bit & sb):
                                continue
                            for idx in idxs:
                                r = rules[idx]
                                if not r["cdk"]:
                                    cnt_base[idx] += 2
                                elif r["has_gioi"]:
                                    if _eval_compiled(r["cdk"], pm_md, ci, menh_i, than_i, can_canon, chi_nam_canon, "M", sm_tt, tm_tt, ky_s_md, ky_ci_md):
                                        cnt_base[idx] += 1
                                    if _eval_compiled(r["cdk"], pm_md, ci, menh_i, than_i, can_canon, chi_nam_canon, "F", sm_tt, tm_tt, ky_s_md, ky_ci_md):
                                        cnt_base[idx] += 1
                                elif _eval_compiled(r["cdk"], pm_md, ci, menh_i, than_i, can_canon, chi_nam_canon, "M", sm_tt, tm_tt, ky_s_md, ky_ci_md):
                                    cnt_base[idx] += 2

                    # Non-hoa Q2 han rules (at menh + any of 12 palaces)
                    for sb, idxs in q2h_non_hoa_groups:
                        p_ci = next((cx for cx in range(12) if pm_md[cx] & sb), -1)
                        if p_ci < 0:
                            continue
                        for idx in idxs:
                            r = rules[idx]
                            if not r["cdk"]:
                                cnt_han_any["mac_dinh"][idx] += 2
                                if p_ci == menh_i:
                                    cnt_base[idx] += 2
                            elif r["has_gioi"]:
                                for g_code in ("M", "F"):
                                    if _eval_compiled(r["cdk"], pm_md, p_ci, menh_i, than_i, can_canon, chi_nam_canon, g_code, sm_tt, tm_tt, ky_s_md, ky_ci_md):
                                        cnt_han_any["mac_dinh"][idx] += 1
                                        if p_ci == menh_i:
                                            cnt_base[idx] += 1
                            else:
                                if _eval_compiled(r["cdk"], pm_md, p_ci, menh_i, than_i, can_canon, chi_nam_canon, "M", sm_tt, tm_tt, ky_s_md, ky_ci_md):
                                    cnt_han_any["mac_dinh"][idx] += 2
                                    if p_ci == menh_i:
                                        cnt_base[idx] += 2

                    # Brightness sensitivity (sang != "toan_thu") for non-hoa sang rules
                    for sk in ("", "trung_chau", "tan_bien"):
                        sm_k, tm_k = sang_maps[sk]
                        arr_k = cnt_sang_school[sk]
                        for c_name, grp in sang_non_hoa_cung_sao.items():
                            ci = cung_to_ci[c_name]
                            p_bit = pm_md[ci]
                            for sb, idxs in grp:
                                if not (p_bit & sb):
                                    continue
                                for idx in idxs:
                                    r = rules[idx]
                                    if r["has_gioi"]:
                                        if _eval_compiled(r["cdk"], pm_md, ci, menh_i, than_i, can_canon, chi_nam_canon, "M", sm_k, tm_k, ky_s_md, ky_ci_md):
                                            arr_k[idx] += 1
                                        if _eval_compiled(r["cdk"], pm_md, ci, menh_i, than_i, can_canon, chi_nam_canon, "F", sm_k, tm_k, ky_s_md, ky_ci_md):
                                            arr_k[idx] += 1
                                    elif _eval_compiled(r["cdk"], pm_md, ci, menh_i, than_i, can_canon, chi_nam_canon, "M", sm_k, tm_k, ky_s_md, ky_ci_md):
                                        arr_k[idx] += 2

                    # Tu Hoa-dependent rules across all 3 schools
                    for phai, h_list, ky_s in hoa_lists:
                        if phai == "mac_dinh":
                            pm = pm_md
                            ky_ci = ky_ci_md
                        else:
                            pm = pos_base[:]
                            for h_star, t_star in h_list:
                                t_ci = t14[t_star] if t_star in t14 else (tp_i if t_star == "ta_phu" else hb_i if t_star == "huu_bat" else ba[t_star])
                                pm[t_ci] |= STAR_BIT[h_star]
                            ky_ci = t14[ky_s] if ky_s in t14 else (tp_i if ky_s == "ta_phu" else hb_i if ky_s == "huu_bat" else ba[ky_s])
                        arr_p = cnt_hoa_school[phai]
                        for c_name, grp in hoa_cung_sao.items():
                            ci = cung_to_ci[c_name]
                            p_bit = pm[ci]
                            for sb, idxs in grp:
                                if not (p_bit & sb):
                                    continue
                                for idx in idxs:
                                    r = rules[idx]
                                    if r["has_gioi"]:
                                        if _eval_compiled(r["cdk"], pm, ci, menh_i, than_i, can_canon, chi_nam_canon, "M", sm_tt, tm_tt, ky_s, ky_ci):
                                            arr_p[idx] += 1
                                        if _eval_compiled(r["cdk"], pm, ci, menh_i, than_i, can_canon, chi_nam_canon, "F", sm_tt, tm_tt, ky_s, ky_ci):
                                            arr_p[idx] += 1
                                    elif _eval_compiled(r["cdk"], pm, ci, menh_i, than_i, can_canon, chi_nam_canon, "M", sm_tt, tm_tt, ky_s, ky_ci):
                                        arr_p[idx] += 2
                        for sb, idxs in q2h_hoa_groups:
                            p_ci = next((cx for cx in range(12) if pm[cx] & sb), -1)
                            if p_ci < 0:
                                continue
                            for idx in idxs:
                                r = rules[idx]
                                if r["has_gioi"]:
                                    for g_code in ("M", "F"):
                                        if _eval_compiled(r["cdk"], pm, p_ci, menh_i, than_i, can_canon, chi_nam_canon, g_code, sm_tt, tm_tt, ky_s, ky_ci):
                                            cnt_han_any[phai][idx] += 1
                                            if p_ci == menh_i:
                                                arr_p[idx] += 1
                                else:
                                    if _eval_compiled(r["cdk"], pm, p_ci, menh_i, than_i, can_canon, chi_nam_canon, "M", sm_tt, tm_tt, ky_s, ky_ci):
                                        cnt_han_any[phai][idx] += 2
                                        if p_ci == menh_i:
                                            arr_p[idx] += 2

    # Merge baseline arrays cleanly
    for idx, r in enumerate(rules):
        if r["uses_hoa"]:
            cnt_base[idx] = cnt_hoa_school["mac_dinh"][idx]
        else:
            cnt_hoa_school["mac_dinh"][idx] = cnt_base[idx]
            cnt_hoa_school["trung_chau"][idx] = cnt_base[idx]
            cnt_hoa_school["toan_thu_gian_the"][idx] = cnt_base[idx]
            if r["q"] == "q2" and r["loai"] == "han":
                cnt_han_any["trung_chau"][idx] = cnt_han_any["mac_dinh"][idx]
                cnt_han_any["toan_thu_gian_the"][idx] = cnt_han_any["mac_dinh"][idx]
        cnt_sang_school["toan_thu"][idx] = cnt_base[idx]
        if not r["uses_sang"] or r["uses_hoa"]:
            for sk in ("", "trung_chau", "tan_bien"):
                cnt_sang_school[sk][idx] = cnt_base[idx]

    # Summaries per book
    summary = {}
    for qname, idxs in (("q1", q1_idx), ("q2_menh", q2m_idx), ("q2_han", q2h_idx), ("q3", q3_idx)):
        is_han = qname == "q2_han"
        arr = cnt_han_any["mac_dinh"] if is_han else cnt_base
        dead = [rules[i]["ma"] for i in idxs if arr[i] == 0]
        rarest = sorted(
            (
                {
                    "ma": rules[i]["ma"],
                    "cung": rules[i]["cung"],
                    "sao": rules[i]["sao"],
                    "khi": rules[i]["khi"],
                    "trang": rules[i]["trang"],
                    "so_la": arr[i],
                    "pct": round(arr[i] * 100.0 / total_charts, 4),
                }
                for i in idxs if arr[i] > 0
            ),
            key=lambda x: (x["so_la"], x["ma"]),
        )
        widest = sorted(rarest, key=lambda x: (-x["so_la"], x["ma"]))
        summary[qname] = {
            "total_rules": len(idxs),
            "dead_count": len(dead),
            "dead_mas": dead,
            "rarest_10": rarest[:10],
            "widest_10": widest[:10],
            "zero_when_empty_khi": sum(1 for i in idxs if not rules[i]["khi"]),
            "uses_hoa_count": sum(1 for i in idxs if rules[i]["uses_hoa"]),
            "uses_sang_count": sum(1 for i in idxs if rules[i]["uses_sang"]),
        }

    # Tu Hoa school diffs (strictly on rules where counts differ from mac_dinh)
    hoa_diffs = []
    for i, r in enumerate(rules):
        if not r["uses_hoa"]:
            continue
        if r["q"] == "q2" and r["loai"] == "han":
            c_md, c_tc, c_tt = cnt_han_any["mac_dinh"][i], cnt_han_any["trung_chau"][i], cnt_han_any["toan_thu_gian_the"][i]
            mode = "han_any_12_palaces"
        else:
            c_md, c_tc, c_tt = cnt_hoa_school["mac_dinh"][i], cnt_hoa_school["trung_chau"][i], cnt_hoa_school["toan_thu_gian_the"][i]
            mode = "cung_fixed"
        if len({c_md, c_tc, c_tt}) > 1:
            hoa_diffs.append({
                "q": r["q"], "ma": r["ma"], "cung": r["cung"], "sao": r["sao"], "khi": r["khi"], "trang": r["trang"],
                "mode": mode,
                "mac_dinh": c_md, "trung_chau": c_tc, "toan_thu_gian_the": c_tt,
                "delta_tc_vs_md": c_tc - c_md, "delta_tt_vs_md": c_tt - c_md,
            })

    # Brightness school diffs (toan_thu vs "", trung_chau, tan_bien)
    sang_diffs = []
    for i, r in enumerate(rules):
        if not r["uses_sang"] or r["uses_hoa"]:
            continue
        vals = {sk: cnt_sang_school[sk][i] for sk in SANG_LIST}
        if len(set(vals.values())) > 1:
            sang_diffs.append({
                "q": r["q"], "ma": r["ma"], "cung": r["cung"], "sao": r["sao"], "khi": r["khi"], "trang": r["trang"],
                "counts": vals,
                "delta_md_vs_tt": vals[""] - vals["toan_thu"],
                "delta_tc_vs_tt": vals["trung_chau"] - vals["toan_thu"],
                "delta_tb_vs_tt": vals["tan_bien"] - vals["toan_thu"],
            })
    sang_diffs.sort(key=lambda x: (-abs(x["delta_md_vs_tt"]) - abs(x["delta_tc_vs_tt"]), x["q"], x["ma"]))

    # Also check hoa + sang overlap count
    hoa_and_sang = [rules[i]["ma"] for i, r in enumerate(rules) if r["uses_hoa"] and r["uses_sang"]]

    # Hygiene checks
    hygiene = {
        "q1_page_jumps": _check_page_jumps(q_raw["q1"]["y"]),
        "q2_page_jumps": _check_page_jumps(q_raw["q2"]["y"]),
        "q3_page_jumps": _check_page_jumps(q_raw["q3"]["y"]),
        "q1_dups": _check_dups(q_raw["q1"]["y"], "cung"),
        "q2_dups": _check_dups(q_raw["q2"]["y"], "loai"),
        "q3_dups": _check_dups(q_raw["q3"]["y"], "cung"),
    }

    report = {
        "dot": 66,
        "total_charts": total_charts,
        "total_rules": n_rules,
        "cross_check": {"random_charts": 300, "rule_checks": checks, "mismatches": mismatches},
        "q1_khong_the_co_proof": _prove_q1_khong_the_co(),
        "new_findings": _prove_new_findings(),
        "summary": summary,
        "tu_hoa_school_diffs_count": len(hoa_diffs),
        "tu_hoa_school_diffs": hoa_diffs,
        "tu_hoa_all_uses_hoa_rules": [
            {
                "q": rules[i]["q"], "ma": rules[i]["ma"], "cung": rules[i]["cung"], "sao": rules[i]["sao"], "khi": rules[i]["khi"],
                "mac_dinh": cnt_han_any["mac_dinh"][i] if rules[i]["loai"] == "han" else cnt_hoa_school["mac_dinh"][i],
                "trung_chau": cnt_han_any["trung_chau"][i] if rules[i]["loai"] == "han" else cnt_hoa_school["trung_chau"][i],
                "toan_thu_gian_the": cnt_han_any["toan_thu_gian_the"][i] if rules[i]["loai"] == "han" else cnt_hoa_school["toan_thu_gian_the"][i],
            }
            for i in range(n_rules) if rules[i]["uses_hoa"]
        ],
        "sang_school_diffs_count": len(sang_diffs),
        "sang_school_diffs_top20": sang_diffs[:20],
        "hoa_and_sang_overlap": hoa_and_sang,
        "hygiene": hygiene,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DONE in {report['elapsed_sec']}s | charts={total_charts} | rules={n_rules} | xcheck={mismatches}/{checks}")
    print(f"q1_ktc_all_verified={report['q1_khong_the_co_proof']['all_verified']}")
    for qk, qv in summary.items():
        print(f"  {qk}: n={qv['total_rules']} dead={qv['dead_count']} {qv['dead_mas']} uses_hoa={qv['uses_hoa_count']} uses_sang={qv['uses_sang_count']}")
    print(f"tu_hoa_diffs={len(hoa_diffs)} | sang_diffs={len(sang_diffs)} | hoa_and_sang={len(hoa_and_sang)}")
    print(f"hygiene jumps: q1={len(hygiene['q1_page_jumps'])} q2={len(hygiene['q2_page_jumps'])} q3={len(hygiene['q3_page_jumps'])} | dups: q1={len(hygiene['q1_dups'])} q2={len(hygiene['q2_dups'])} q3={len(hygiene['q3_dups'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

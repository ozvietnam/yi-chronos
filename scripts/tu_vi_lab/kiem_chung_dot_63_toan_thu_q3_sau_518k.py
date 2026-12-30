#!/usr/bin/env python3
"""Đợt 63 — Quét vét cạn `518.400` lá số cho `60` luật `the` (`50001..50060`) & kiểm toàn vẹn `100` luật `nam` trong `data/tu_vi/toan_thu_q3_sau.json`.

Tái lập 100%, không dùng mô hình ngôn ngữ, không đường dẫn cá nhân.
"""
from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi import an_sao as an
from engine.tu_vi import toan_thu_q3_sau as q3s_mod
from engine.tu_vi.khop_la import _CHINH, IDX_TO_CHI
from engine.tu_vi.la_so_input_builder import CAN_VI_TO_CANON, build_la_so_input
from engine.tu_vi.mieu_vuong_ham import nhom_sang
from engine.tu_vi.nguyet_do import La, doc_dieu_kien
from engine.tu_vi.sao_q3 import build_sao_q3
from engine.tu_vi.tu_hoa_phai import bang_tu_hoa
from engine.tu_vi.viet_names import vi_chi, vi_star

OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-63-toan-thu-q3-sau-518k.json"
STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
PAL_12 = [
    "menh", "huynh_de", "phu_the", "tu_tuc", "tai_bach", "tat_ach",
    "thien_di", "no_boc", "quan_loc", "dien_trach", "phuc_duc", "phu_mau",
]
ALL_STARS = [
    "cu_mon", "da_la", "dia_khong", "dia_kiep", "hoa_khoa", "hoa_ky", "hoa_loc", "hoa_quyen",
    "hoa_tinh", "huu_bat", "kinh_duong", "liem_trinh", "linh_tinh", "loc_ton", "pha_quan",
    "ta_phu", "thai_am", "thai_duong", "tham_lang", "that_sat", "thien_co", "thien_dong",
    "thien_khoi", "thien_luong", "thien_ma", "thien_phu", "thien_tuong", "thien_viet",
    "triet", "tu_vi", "tuan", "van_khuc", "van_xuong", "vu_khuc",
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


def _eval_dk(dk: list, pos_mask: list[int], ci: int, can_canon: str, gender: str, sang_map: dict) -> bool:
    for noi, muc, ds in dk:
        assert noi == ""
        m = pos_mask[ci]
        if muc == "chi":
            if IDX_TO_CHI[ci] not in ds:
                return False
        elif muc == "can":
            if can_canon not in ds:
                return False
        elif muc == "gioi":
            if gender not in ds:
                return False
        elif muc == "vcd":
            if (m & CHINH_MASK) != 0:
                return False
        elif muc == "co":
            need = 0
            for s in ds:
                need |= STAR_BIT[s]
            if (m & need) != need:
                return False
        elif muc == "mot":
            need = 0
            for s in ds:
                need |= STAR_BIT[s]
            if (m & need) == 0:
                return False
        elif muc == "khong":
            need = 0
            for s in ds:
                need |= STAR_BIT[s]
            if (m & need) != 0:
                return False
        elif muc in ("hoi", "hoimot", "khonghoi"):
            vung = m | pos_mask[(ci + 4) % 12] | pos_mask[(ci + 8) % 12] | pos_mask[(ci + 6) % 12]
            need = 0
            for s in ds:
                need |= STAR_BIT[s]
            if muc == "hoi" and (vung & need) != need:
                return False
            if muc == "hoimot" and (vung & need) == 0:
                return False
            if muc == "khonghoi" and (vung & need) != 0:
                return False
        elif muc == "sang":
            for s in ds:
                if not (m & STAR_BIT[s]) or sang_map[(s, ci)] != 1:
                    return False
        elif muc == "toi":
            for s in ds:
                if not (m & STAR_BIT[s]) or sang_map[(s, ci)] != -1:
                    return False
        else:
            raise ValueError(f"Unsupported op {muc}")
    return True


def main() -> int:
    t0 = time.time()
    raw = json.loads((ROOT / "data/tu_vi/toan_thu_q3_sau.json").read_text(encoding="utf-8"))
    the_rules = raw["the"]
    nam_rules = raw["nam"]

    # Check page monotonicity & duplicates
    the_jumps = [
        {"from_ma": a["ma"], "from_trang": a["trang"], "to_ma": b["ma"], "to_trang": b["trang"]}
        for a, b in zip(the_rules, the_rules[1:])
        if b["trang"] < a["trang"]
    ]
    nam_jumps = [
        {"from_ma": a["ma"], "from_trang": a["trang"], "to_ma": b["ma"], "to_trang": b["trang"]}
        for a, b in zip(nam_rules, nam_rules[1:])
        if b["trang"] < a["trang"]
    ]
    parsed_the = [{**r, "dk": doc_dieu_kien(r["khi"])} for r in the_rules]

    # Brightness map using "toan_thu" matching toan_thu_q3.doc_bang default `sang="toan_thu"`
    sang_map: dict[tuple[str, int], int] = {}
    for s in _CHINH:
        s_vi = vi_star(s)
        for ci in range(12):
            lv = nhom_sang(s_vi, vi_chi(IDX_TO_CHI[ci]), "toan_thu")
            sang_map[(s, ci)] = 1 if lv == "sang" else (-1 if lv == "toi" else 0)

    # Tu Hoa per school: stem_idx -> list[(hoa_star_code, target_star_code)]
    stem_hoa = {}
    for phai in ("mac_dinh", "trung_chau"):
        tbl = bang_tu_hoa(phai)
        stem_hoa[phai] = [
            [(HOA_TO_STAR[h], VI2CODE[s_vi]) for h, s_vi in tbl[st].items()]
            for st in STEMS
        ]

    # Precompute 14 major star positions & masks per Tu Vi index
    tv_14_pos = [{VI2CODE[s]: ci for s, ci in an.place_14_chinh_tinh(tv).items()} for tv in range(12)]
    tv_14_masks = []
    for tv in range(12):
        ms = [0] * 12
        for s, ci in tv_14_pos[tv].items():
            ms[ci] |= STAR_BIT[s]
        tv_14_masks.append(ms)

    # Precompute stem + year_branch static stars (loc_ton, kinh, da, khoi, viet, thien_ma, tuan, triet)
    cc_static = []
    for cc in range(60):
        st, yb = STEMS[cc % 10], BRANCHES[cc % 12]
        lt_i = an.loc_ton(st)
        q3 = build_sao_q3(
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
        m[q3["thien_ma"]] |= STAR_BIT["thien_ma"]
        for ci in q3["tuan"]:
            m[ci % 12] |= STAR_BIT["tuan"]
        for ci in q3["triet"]:
            m[ci % 12] |= STAR_BIT["triet"]
        cc_static.append(m)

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

    # Index `the` rules by cung
    rules_by_cung: dict[str, list[int]] = {}
    for idx, r in enumerate(parsed_the):
        rules_by_cung.setdefault(r["cung"], []).append(idx)
    active_cungs = list(rules_by_cung.keys())
    cung_offset = {c: PAL_12.index(c) for c in active_cungs}

    # Verify PAL_12 mapping matches an.arrange_palaces
    pal_vi = {
        "Mệnh": "menh", "Huynh Đệ": "huynh_de", "Phu Thê": "phu_the", "Tử Tức": "tu_tuc",
        "Tài Bạch": "tai_bach", "Tật Ách": "tat_ach", "Thiên Di": "thien_di",
        "Nô Bộc": "no_boc", "Quan Lộc": "quan_loc", "Điền Trạch": "dien_trach",
        "Phúc Đức": "phuc_duc", "Phụ Mẫu": "phu_mau",
    }
    for m_test in (0, 5):
        for p in an.arrange_palaces(m_test):
            assert PAL_12[(m_test - p["branch_index"]) % 12] == pal_vi[p["name"]]

    counts = {p: [0] * len(parsed_the) for p in ("mac_dinh", "trung_chau")}
    total_charts = 0

    for cc in range(60):
        si, bi = cc % 10, cc % 12
        st = STEMS[si]
        can_canon = CAN_VI_TO_CANON[st]
        static_m = cc_static[cc]
        hoa_md = stem_hoa["mac_dinh"][si]
        hoa_tc = stem_hoa["trung_chau"][si]

        for m_num in range(1, 13):
            tp_i = an.ta_phu(m_num)
            hb_i = an.huu_bat(m_num)
            for hi in range(12):
                menh_i = an.cung_menh_index(m_num, hi + 1)
                cuc = an.cuc_so(st, BRANCHES[menh_i])
                ba = bh_aux[(bi, hi)]
                base_m = static_m[:]
                base_m[tp_i] |= STAR_BIT["ta_phu"]
                base_m[hb_i] |= STAR_BIT["huu_bat"]
                for sn, ci in ba.items():
                    base_m[ci] |= STAR_BIT[sn]
                cung_to_ci = {c: (menh_i - cung_offset[c]) % 12 for c in active_cungs}
                for d_num in range(1, 31):
                    tv_i = an.tu_vi_position(cuc, d_num)
                    t14 = tv_14_pos[tv_i]
                    pos_base = [base_m[ci] | tv_14_masks[tv_i][ci] for ci in range(12)]
                    total_charts += 2
                    for phai, hoa_list in (("mac_dinh", hoa_md), ("trung_chau", hoa_tc)):
                        pm = pos_base[:]
                        for h_star, t_star in hoa_list:
                            t_ci = t14[t_star] if t_star in t14 else (tp_i if t_star == "ta_phu" else hb_i if t_star == "huu_bat" else ba[t_star])
                            pm[t_ci] |= STAR_BIT[h_star]
                        cnt = counts[phai]
                        for c_name, r_idxs in rules_by_cung.items():
                            ci = cung_to_ci[c_name]
                            p_bit = pm[ci]
                            for r_idx in r_idxs:
                                r = parsed_the[r_idx]
                                if not (p_bit & STAR_BIT[r["sao"]]):
                                    continue
                                if not r["dk"]:
                                    cnt[r_idx] += 2
                                else:
                                    if any(mu == "gioi" for _, mu, _ in r["dk"]):
                                        if _eval_dk(r["dk"], pm, ci, can_canon, "M", sang_map):
                                            cnt[r_idx] += 1
                                        if _eval_dk(r["dk"], pm, ci, can_canon, "F", sang_map):
                                            cnt[r_idx] += 1
                                    elif _eval_dk(r["dk"], pm, ci, can_canon, "M", sang_map):
                                        cnt[r_idx] += 2

    assert total_charts == 518_400

    # Cross-check 200 deterministic charts against real cast_la_so + toan_thu_q3_sau.y_the (by exact atom_id!)
    mismatches = 0
    for k in range(200):
        cc = (k * 7) % 60
        m_num = (k % 12) + 1
        d_num = ((k * 13) % 30) + 1
        hi = (k * 5) % 12
        g_vn = "nam" if (k % 2 == 0) else "nữ"
        g_en = "M" if g_vn == "nam" else "F"
        st, yb = STEMS[cc % 10], BRANCHES[cc % 12]
        can_canon = CAN_VI_TO_CANON[st]
        raw_ls = an.cast_la_so(
            lunar_month=m_num, lunar_day=d_num, hour_branch=BRANCHES[hi],
            year_stem=st, year_branch=yb, gender=g_vn,
        )
        la_inp = build_la_so_input(raw_ls, g_vn, birth_year=1984 + cc, age_mu=30)
        la = La(la_inp)
        la.sach_sang = "toan_thu"
        real_ids = set()
        for r in parsed_the:
            ci_r = la.cung.get(r["cung"])
            if ci_r is not None and r["sao"] in la.cho[ci_r] and la.dung(r["dk"], ci_r) is not None:
                real_ids.add(r["ma"])
        la.sach_sang = ""

        menh_i = an.cung_menh_index(m_num, hi + 1)
        cuc = an.cuc_so(st, BRANCHES[menh_i])
        tv_i = an.tu_vi_position(cuc, d_num)
        t14 = tv_14_pos[tv_i]
        tp_i, hb_i = an.ta_phu(m_num), an.huu_bat(m_num)
        ba = bh_aux[(cc % 12, hi)]
        pm = [cc_static[cc][ci] | tv_14_masks[tv_i][ci] for ci in range(12)]
        pm[tp_i] |= STAR_BIT["ta_phu"]
        pm[hb_i] |= STAR_BIT["huu_bat"]
        for sn, ci in ba.items():
            pm[ci] |= STAR_BIT[sn]
        for h_star, t_star in stem_hoa["mac_dinh"][cc % 10]:
            t_ci = t14[t_star] if t_star in t14 else (tp_i if t_star == "ta_phu" else hb_i if t_star == "huu_bat" else ba[t_star])
            pm[t_ci] |= STAR_BIT[h_star]
        fast_ids = set()
        for r in parsed_the:
            ci = (menh_i - cung_offset[r["cung"]]) % 12
            if (pm[ci] & STAR_BIT[r["sao"]]) and _eval_dk(r["dk"], pm, ci, can_canon, g_en, sang_map):
                fast_ids.add(r["ma"])
        if real_ids != fast_ids:
            mismatches += 1
    assert mismatches == 0, f"Cross-check mismatches: {mismatches}"

    per_rule = []
    for idx, r in enumerate(parsed_the):
        per_rule.append({
            "ma": r["ma"], "cung": r["cung"], "sao": r["sao"], "khi": r["khi"],
            "trang": r["trang"], "nang": r.get("nang"), "han": r["han"],
            "hits_mac_dinh": counts["mac_dinh"][idx],
            "hits_trung_chau": counts["trung_chau"][idx],
        })

    zero_md = [x["ma"] for x in per_rule if x["hits_mac_dinh"] == 0]
    zero_tc = [x["ma"] for x in per_rule if x["hits_trung_chau"] == 0]
    school_diffs = [x for x in per_rule if x["hits_mac_dinh"] != x["hits_trung_chau"]]

    # Validate nam rules basic integrity
    nam_bad_chi = [r["ma"] for r in nam_rules if r["chi"] not in IDX_TO_CHI]
    nam_empty_sao = [r["ma"] for r in nam_rules if not r.get("sao")]
    nam_empty_loi = [r["ma"] for r in nam_rules if not r.get("loi")]

    report = {
        "dot": 63,
        "total_charts_scanned": total_charts,
        "crosscheck_charts": 200,
        "crosscheck_mismatches": mismatches,
        "elapsed_sec": round(time.time() - t0, 2),
        "the_count": len(the_rules),
        "the_page_jumps": the_jumps,
        "zero_hits_mac_dinh": zero_md,
        "zero_hits_trung_chau": zero_tc,
        "school_diff_count": len(school_diffs),
        "school_diffs": school_diffs,
        "empty_khi_rules": [x["ma"] for x in per_rule if not x["khi"]],
        "nang_loi_che_count": sum(1 for x in per_rule if x["nang"] == "loi_che"),
        "nam_count": len(nam_rules),
        "nam_page_jumps": nam_jumps,
        "nam_bad_chi": nam_bad_chi,
        "nam_empty_sao": nam_empty_sao,
        "nam_empty_loi": nam_empty_loi,
        "per_rule": per_rule,
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"the: {len(the_rules)} | jumps={the_jumps} | zero_md={zero_md} | zero_tc={zero_tc} | school_diffs={len(school_diffs)} | elapsed={report['elapsed_sec']}s")
    print(f"nam: {len(nam_rules)} | jumps={nam_jumps} | bad_chi={nam_bad_chi} | empty_sao={nam_empty_sao} | empty_loi={nam_empty_loi}")
    r_min = sorted(per_rule, key=lambda x: x["hits_mac_dinh"])[:6]
    print("6 lowest mac_dinh:")
    for x in r_min:
        print(f"  {x['ma']} p{x['trang']} {x['cung']} {x['sao']} khi={x['khi']!r} md={x['hits_mac_dinh']} tc={x['hits_trung_chau']}")
    print("school diffs:")
    for x in school_diffs:
        print(f"  {x['ma']} {x['cung']} {x['sao']} khi={x['khi']!r} md={x['hits_mac_dinh']} tc={x['hits_trung_chau']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

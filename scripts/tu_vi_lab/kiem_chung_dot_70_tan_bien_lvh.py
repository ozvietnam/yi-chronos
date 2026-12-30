#!/usr/bin/env python3
"""Đợt 70 — Quét vét cạn `518.400` lá số cho `767` luật `tan_bien_cung.json` (chỉ đọc) & kiểm toán cấu trúc `54` luật `luat_van_han.json`.

Đo chính xác:
1. Tần suất thật trên đủ `518.400` lá hợp lệ (`60` can chi × `12` tháng × `30` ngày × `12` giờ × `2` giới).
   - Xác nhận đúng `26` luật `tuan_khong`/`triet_khong` trả `0 / 518.400` (Đèn Đỏ giữ nguyên chờ CEO).
   - Kiểm tra xem còn bất kỳ luật chết nào NGOÀI `26` luật trên không!
2. Định lượng lỗi rỗng đối số duy nhất toàn kho: `#20489` (`tat_ach`, `thai_am`, `khi: "toi"` thiếu `:thai_am` -> `len([]) == len([]) -> True`, bắn cả khi `Thái Âm` sáng!).
3. Kiểm toán tĩnh `luat_van_han.json` (`54` luật + `22` mục `bo`, phân bố cung/tầng/macro `$PHUTA/$CAT/$SAT/$VSAT`).
4. Đối chứng chéo `300` lá ngẫu nhiên cố định hạt giống `20261231` với `La.dung()` thật (`0` sai lệch).

KHÔNG chỉnh sửa `data/tu_vi/tan_bien_cung.json`, không dùng mô hình ngôn ngữ, không dữ liệu đời tư.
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
from engine.tu_vi import luat_van
from engine.tu_vi.khop_la import _CHINH, IDX_TO_CHI
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.mieu_vuong_ham import nhom_sang
from engine.tu_vi.nguyet_do import La, doc_dieu_kien
from engine.tu_vi.tu_hoa_phai import bang_tu_hoa
from engine.tu_vi.viet_names import vi_chi, vi_star

OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-70-tan-bien-lvh-518k.json"
STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
PAL_12 = [
    "menh", "huynh_de", "phu_the", "tu_tuc", "tai_bach", "tat_ach",
    "thien_di", "no_boc", "quan_loc", "dien_trach", "phuc_duc", "phu_mau",
]
PHAI_LIST = ("mac_dinh", "trung_chau", "toan_thu_gian_the")
HOA_TO_STAR = {
    "loc": "hoa_loc", "quyen": "hoa_quyen", "khoa": "hoa_khoa", "ky": "hoa_ky",
    "hoa_loc": "hoa_loc", "hoa_quyen": "hoa_quyen", "hoa_khoa": "hoa_khoa", "hoa_ky": "hoa_ky",
    "Lộc": "hoa_loc", "Quyền": "hoa_quyen", "Khoa": "hoa_khoa", "Kỵ": "hoa_ky",
}
HOA_STARS = {"hoa_loc", "hoa_quyen", "hoa_khoa", "hoa_ky"}
CC_STARS = (
    "co_than", "da_la", "dao_hoa", "hong_loan", "kinh_duong", "loc_ton", "qua_tu",
    "thai_tue", "thien_hu", "thien_khoc", "thien_khoi", "thien_ma", "thien_viet",
)
CC_GENDER_STARS = ("dai_hao", "tieu_hao", "tuong_quan")


def _extract_pos(inp: dict) -> dict[str, list[int]]:
    out: dict[str, list[int]] = {}
    for b in ("chinh_tinh_per_palace", "phu_tinh_per_palace", "vong_sao_per_palace"):
        for k, ds in (inp.get(b) or {}).items():
            if k not in IDX_TO_CHI:
                continue
            ci = IDX_TO_CHI.index(k)
            for s in ds or []:
                out.setdefault(s, []).append(ci)
    for s, ci in (inp.get("sao_nho") or {}).items():
        out.setdefault(s, []).append(ci % 12)
    if "ham_tri" in out:
        out.setdefault("dao_hoa", []).extend(out["ham_tri"])
    return {k: sorted(set(v)) for k, v in out.items()}


def _audit_luat_van_han() -> dict:
    raw = json.loads((ROOT / "data/tu_vi/luat_van_han.json").read_text(encoding="utf-8"))
    y_rows = raw["y"]
    bo_rows = raw["bo"]
    cung_cnt = Counter(c for r in y_rows for c in (r["cung"] if isinstance(r["cung"], list) else [r["cung"]]))
    tang_cnt = Counter(t for r in y_rows for t in r["tang"])
    macro_cnt = Counter()
    bad_dk = []
    for r in y_rows:
        for mk in luat_van.NHOM:
            if mk in r["khi"]:
                macro_cnt[mk] += 1
        try:
            luat_van._dk(r["khi"])
        except Exception as exc:
            bad_dk.append({"ma": r["ma"], "err": str(exc)})
    jumps = [
        {"from_ma": a["ma"], "from_trang": a["trang"], "to_ma": b["ma"], "to_trang": b["trang"]}
        for a, b in zip(y_rows, y_rows[1:])
        if b["trang"] < a["trang"]
    ]
    return {
        "total_rules": len(y_rows),
        "total_bo": len(bo_rows),
        "cung_counts": dict(sorted(cung_cnt.items())),
        "tang_counts": dict(sorted(tang_cnt.items())),
        "macro_usage": dict(sorted(macro_cnt.items())),
        "invalid_dk": bad_dk,
        "page_jumps_count": len(jumps),
        "page_jumps": jumps,
    }


def _scan_all_empty_arg_bugs() -> list[dict]:
    req_ops = {
        "co", "mot", "khong", "hoi", "hoimot", "khonghoi", "it2",
        "sang", "sangmot", "toi", "toimot", "hoisang", "chi", "can", "chinam", "gioi", "ky", "hoa", "tai",
    }
    bugs = []
    for f in sorted((ROOT / "data/tu_vi").glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        rows = d.get("y", d.get("the", []))
        if not isinstance(rows, list):
            continue
        for r in rows:
            if not isinstance(r, dict) or not isinstance(r.get("khi"), str):
                continue
            for br in r["khi"].split(";"):
                try:
                    dk = doc_dieu_kien(br)
                except ValueError:
                    continue
                for _, mu, ds in dk:
                    if mu in req_ops and not ds:
                        bugs.append({
                            "file": f.name,
                            "ma": r.get("ma", r.get("id")),
                            "cung": r.get("cung"),
                            "sao": r.get("sao"),
                            "khi": r["khi"],
                        })
    return bugs


def main() -> int:
    t0 = time.time()
    tb_rows = json.loads((ROOT / "data/tu_vi/tan_bien_cung.json").read_text(encoding="utf-8"))["y"]

    stars = set(_CHINH) | HOA_STARS | set(CC_STARS) | set(CC_GENDER_STARS) | {
        "dia_khong", "dia_kiep", "hoa_tinh", "linh_tinh", "huu_bat", "ta_phu",
        "van_khuc", "van_xuong", "tuan_khong", "triet_khong",
    }
    for r in tb_rows:
        stars.add(r["sao"])
        for _, mu, ds in doc_dieu_kien(r["khi"]):
            if mu in ("co", "mot", "khong", "hoi", "hoimot", "khonghoi", "it2", "sang", "sangmot", "toi", "toimot", "hoisang"):
                stars.update(ds)
    all_stars = sorted(stars)
    star_bit = {s: 1 << i for i, s in enumerate(all_stars)}
    chinh_mask = sum(star_bit[s] for s in _CHINH)
    vi2code = {vi_star(s): s for s in all_stars if s not in ("tuan_khong", "triet_khong")}
    vi2code["Tả Phù"] = "ta_phu"

    # Precompute brightness bitmasks for "tan_bien" (matching tan_bien.py)
    tb_toi_mask = {}
    for s in _CHINH:
        sv = vi_star(s)
        tb = 0
        for ci in range(12):
            if nhom_sang(sv, vi_chi(IDX_TO_CHI[ci]), "tan_bien") == "toi":
                tb |= 1 << ci
        tb_toi_mask[s] = tb

    # Precompute 14 main stars & static minor star tables
    tv_14_pos = [{vi2code[s]: ci for s, ci in an.place_14_chinh_tinh(tv).items()} for tv in range(12)]
    tv_14_masks = []
    for tv in range(12):
        ms = [0] * 12
        for s, ci in tv_14_pos[tv].items():
            ms[ci] |= star_bit[s]
        tv_14_masks.append(ms)

    cc_g_static: dict[tuple[int, str], list[int]] = {}
    for cc in range(60):
        st, yb = STEMS[cc % 10], BRANCHES[cc % 12]
        for g_vi, g_code in (("nam", "M"), ("nữ", "F")):
            pos = _extract_pos(build_la_so_input(an.cast_la_so(lunar_month=1, lunar_day=1, hour_branch="Tý", year_stem=st, year_branch=yb, gender=g_vi), g_vi, 1984, 42))
            ms = [0] * 12
            for s in CC_STARS + CC_GENDER_STARS:
                for ci in pos.get(s, ()):
                    ms[ci] |= star_bit[s]
            cc_g_static[(cc, g_code)] = ms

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

    stem_hoa = {
        p: [[(HOA_TO_STAR[h], vi2code[sv]) for h, sv in bang_tu_hoa(p)[st].items()] for st in STEMS]
        for p in PHAI_LIST
    }

    rules = []
    for idx, r in enumerate(tb_rows):
        dk = doc_dieu_kien(r["khi"])
        uses_hoa = (r["sao"] in HOA_STARS) or any(
            mu == "co" and any(s in HOA_STARS for s in ds) for _, mu, ds in dk
        )
        rules.append({
            "idx": idx, "ma": r["ma"], "cung": r["cung"], "sao": r["sao"],
            "sao_bit": star_bit[r["sao"]], "khi": r["khi"], "trang": r["trang"], "dk": dk,
            "uses_hoa": uses_hoa, "has_gioi": any(mu == "gioi" for _, mu, _ in dk),
            "is_tuan_triet": r["sao"] in ("tuan_khong", "triet_khong"),
        })

    # 1. Cross-check 300 deterministic charts against live La.dung()
    rng = random.Random(20261231)
    checks = mismatches = 0
    for _ in range(300):
        cc = rng.randrange(60)
        si, bi = cc % 10, cc % 12
        st, yb = STEMS[si], BRANCHES[bi]
        m_num, d_num, hi = rng.randint(1, 12), rng.randint(1, 30), rng.randrange(12)
        g_vi = rng.choice(["nam", "nữ"])
        g_code = "M" if g_vi == "nam" else "F"
        phai = rng.choice(PHAI_LIST)
        ls = an.cast_la_so(lunar_month=m_num, lunar_day=d_num, hour_branch=BRANCHES[hi], year_stem=st, year_branch=yb, gender=g_vi)
        ls["tu_hoa"] = bang_tu_hoa(phai)[st]
        la = La(build_la_so_input(ls, g_vi, 1990, 36))
        la.sach_sang = "tan_bien"

        menh_i = an.cung_menh_index(m_num, hi + 1)
        cuc = an.cuc_so(st, BRANCHES[menh_i])
        tv_i = an.tu_vi_position(cuc, d_num)
        t14 = tv_14_pos[tv_i]
        tp_i, hb_i = an.ta_phu(m_num), an.huu_bat(m_num)
        ba = bh_aux[(bi, hi)]
        pm = [cc_g_static[(cc, g_code)][ci] | tv_14_masks[tv_i][ci] for ci in range(12)]
        pm[tp_i] |= star_bit["ta_phu"]
        pm[hb_i] |= star_bit["huu_bat"]
        for sn, ci_s in ba.items():
            pm[ci_s] |= star_bit[sn]
        for h_star, t_star in stem_hoa[phai][si]:
            t_ci = t14[t_star] if t_star in t14 else (tp_i if t_star == "ta_phu" else hb_i if t_star == "huu_bat" else ba[t_star])
            pm[t_ci] |= star_bit[h_star]
        for r in rules:
            ci_r = la.cung[r["cung"]]
            real_ok = (r["sao"] in la.cho[ci_r]) and (la.dung(r["dk"], ci_r) is not None)
            fast_ok = bool(pm[ci_r] & r["sao_bit"])
            if fast_ok:
                for _, mu, ds in r["dk"]:
                    if mu == "chi" and IDX_TO_CHI[ci_r] not in ds:
                        fast_ok = False
                    elif mu == "don" and (pm[ci_r] & chinh_mask).bit_count() != 1:
                        fast_ok = False
                    elif mu == "co" and not all(pm[ci_r] & star_bit[s] for s in ds):
                        fast_ok = False
                    elif mu == "gioi" and g_code not in ds:
                        fast_ok = False
                    elif mu == "toi" and ds:
                        fast_ok = False
            checks += 1
            if real_ok != fast_ok:
                mismatches += 1
                print(f"MISMATCH #{r['ma']} {r['khi']} real={real_ok} fast={fast_ok}")
    assert mismatches == 0, f"Cross-check failed: {mismatches}/{checks}"

    # 2. Exhaustive 518,400 sweep (plus #20489 intended toi:thai_am count!)
    cung_offset = {c: PAL_12.index(c) for c in PAL_12}
    rules_by_cung: dict[str, list[dict]] = {}
    for r in rules:
        # Compile fast check tuples
        compiled = []
        for _, mu, ds in r["dk"]:
            if mu == "chi":
                compiled.append(("chi", frozenset(ds)))
            elif mu == "don":
                compiled.append(("don", None))
            elif mu == "co":
                m = 0
                for s in ds:
                    m |= star_bit[s]
                compiled.append(("co", m))
            elif mu == "gioi":
                compiled.append(("gioi", frozenset(ds)))
            elif mu == "toi":
                compiled.append(("toi_empty", None))
            else:
                raise ValueError(mu)
        r["cdk"] = compiled
        rules_by_cung.setdefault(r["cung"], []).append(r)

    cnt = {p: [0] * len(rules) for p in PHAI_LIST}
    bug20489_tat_ach_thai_am_all = 0
    bug20489_tat_ach_thai_am_toi = 0
    bug20489_tat_ach_thai_am_not_toi = 0
    tat_ach_off = cung_offset["tat_ach"]
    ta_bit = star_bit["thai_am"]
    ta_toi_mask = tb_toi_mask["thai_am"]
    total_charts = 0

    for cc in range(60):
        si, bi = cc % 10, cc % 12
        st = STEMS[si]
        for m_num in range(1, 13):
            tp_i, hb_i = an.ta_phu(m_num), an.huu_bat(m_num)
            for hi in range(12):
                menh_i = an.cung_menh_index(m_num, hi + 1)
                cuc = an.cuc_so(st, BRANCHES[menh_i])
                ba = bh_aux[(bi, hi)]
                cung_to_ci = {c: (menh_i - cung_offset[c]) % 12 for c in rules_by_cung}
                ta_ci = (menh_i - tat_ach_off) % 12
                for d_num in range(1, 31):
                    tv_i = an.tu_vi_position(cuc, d_num)
                    t14 = tv_14_pos[tv_i]
                    tv_m = tv_14_masks[tv_i]
                    # Track #20489 exact counts (thai_am in tat_ach, independent of gender)
                    if tv_m[ta_ci] & ta_bit:
                        bug20489_tat_ach_thai_am_all += 2
                        if ta_toi_mask & (1 << ta_ci):
                            bug20489_tat_ach_thai_am_toi += 2
                        else:
                            bug20489_tat_ach_thai_am_not_toi += 2

                    for g_code in ("M", "F"):
                        total_charts += 1
                        pb = [cc_g_static[(cc, g_code)][ci] | tv_m[ci] for ci in range(12)]
                        pb[tp_i] |= star_bit["ta_phu"]
                        pb[hb_i] |= star_bit["huu_bat"]
                        for sn, ci_s in ba.items():
                            pb[ci_s] |= star_bit[sn]

                        # Baseline mac_dinh
                        pm_md = pb[:]
                        for h_star, t_star in stem_hoa["mac_dinh"][si]:
                            t_ci = t14[t_star] if t_star in t14 else (tp_i if t_star == "ta_phu" else hb_i if t_star == "huu_bat" else ba[t_star])
                            pm_md[t_ci] |= star_bit[h_star]
                        for c_name, rlist in rules_by_cung.items():
                            ci = cung_to_ci[c_name]
                            p_bit = pm_md[ci]
                            is_don = (p_bit & chinh_mask).bit_count() == 1
                            chi_c = IDX_TO_CHI[ci]
                            for r in rlist:
                                if not (p_bit & r["sao_bit"]):
                                    continue
                                ok = True
                                for op, arg in r["cdk"]:
                                    if op == "chi" and chi_c not in arg:
                                        ok = False; break
                                    if op == "don" and not is_don:
                                        ok = False; break
                                    if op == "co" and (p_bit & arg) != arg:
                                        ok = False; break
                                    if op == "gioi" and g_code not in arg:
                                        ok = False; break
                                if ok:
                                    cnt["mac_dinh"][r["idx"]] += 1

                        # Hoa rules under other 2 schools
                        for phai in ("trung_chau", "toan_thu_gian_the"):
                            pm = pb[:]
                            for h_star, t_star in stem_hoa[phai][si]:
                                t_ci = t14[t_star] if t_star in t14 else (tp_i if t_star == "ta_phu" else hb_i if t_star == "huu_bat" else ba[t_star])
                                pm[t_ci] |= star_bit[h_star]
                            for r in rules:
                                if not r["uses_hoa"]:
                                    continue
                                ci = cung_to_ci[r["cung"]]
                                p_bit = pm[ci]
                                if not (p_bit & r["sao_bit"]):
                                    continue
                                ok = True
                                for op, arg in r["cdk"]:
                                    if op == "co" and (p_bit & arg) != arg:
                                        ok = False; break
                                    if op == "chi" and IDX_TO_CHI[ci] not in arg:
                                        ok = False; break
                                    if op == "don" and (p_bit & chinh_mask).bit_count() != 1:
                                        ok = False; break
                                if ok:
                                    cnt[phai][r["idx"]] += 1

    for r in rules:
        if not r["uses_hoa"]:
            cnt["trung_chau"][r["idx"]] = cnt["mac_dinh"][r["idx"]]
            cnt["toan_thu_gian_the"][r["idx"]] = cnt["mac_dinh"][r["idx"]]

    dead_tt = [r["ma"] for r in rules if cnt["mac_dinh"][r["idx"]] == 0 and r["is_tuan_triet"]]
    dead_other = [r["ma"] for r in rules if cnt["mac_dinh"][r["idx"]] == 0 and not r["is_tuan_triet"]]
    hoa_diffs = [
        {
            "ma": r["ma"], "cung": r["cung"], "sao": r["sao"], "khi": r["khi"],
            "mac_dinh": cnt["mac_dinh"][r["idx"]], "trung_chau": cnt["trung_chau"][r["idx"]],
            "toan_thu_gian_the": cnt["toan_thu_gian_the"][r["idx"]],
        }
        for r in rules
        if len({cnt[p][r["idx"]] for p in PHAI_LIST}) > 1
    ]
    live = sorted(
        (
            {"ma": r["ma"], "cung": r["cung"], "sao": r["sao"], "khi": r["khi"], "trang": r["trang"], "so_la": cnt["mac_dinh"][r["idx"]]}
            for r in rules if cnt["mac_dinh"][r["idx"]] > 0
        ),
        key=lambda x: (x["so_la"], x["ma"]),
    )
    jumps = [
        {"from_ma": a["ma"], "from_trang": a["trang"], "to_ma": b["ma"], "to_trang": b["trang"]}
        for a, b in zip(tb_rows, tb_rows[1:])
        if b["trang"] < a["trang"]
    ]
    report = {
        "dot": 70,
        "total_charts": total_charts,
        "cross_check": {"random_charts": 300, "rule_checks": checks, "mismatches": mismatches},
        "tan_bien_cung": {
            "total_rules": len(rules),
            "dead_tuan_triet_count": len(dead_tt),
            "dead_tuan_triet_mas": dead_tt,
            "dead_non_tuan_triet_count": len(dead_other),
            "dead_non_tuan_triet_mas": dead_other,
            "uses_hoa_count": sum(1 for r in rules if r["uses_hoa"]),
            "tu_hoa_diffs_count": len(hoa_diffs),
            "tu_hoa_diffs": hoa_diffs,
            "rarest_10": live[:10],
            "widest_10": sorted(live, key=lambda x: (-x["so_la"], x["ma"]))[:10],
            "page_jumps_count": len(jumps),
            "page_jumps": jumps,
        },
        "bug_20489_empty_toi": {
            "all_repo_empty_arg_bugs": _scan_all_empty_arg_bugs(),
            "live_buggy_all_thai_am_tat_ach": bug20489_tat_ach_thai_am_all,
            "intended_toi_thai_am_tat_ach": bug20489_tat_ach_thai_am_toi,
            "false_positive_bright_or_neutral_charts": bug20489_tat_ach_thai_am_not_toi,
            "false_positive_pct": round(bug20489_tat_ach_thai_am_not_toi * 100.0 / bug20489_tat_ach_thai_am_all, 2),
        },
        "luat_van_han": _audit_luat_van_han(),
        "elapsed_sec": round(time.time() - t0, 2),
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DONE in {report['elapsed_sec']}s | charts={total_charts} | xcheck={mismatches}/{checks}")
    print(f"  tan_bien: n={len(rules)} dead_tt={len(dead_tt)} dead_other={len(dead_other)} {dead_other} hoa_diffs={len(hoa_diffs)}/{report['tan_bien_cung']['uses_hoa_count']}")
    print(f"  bug_20489: all={bug20489_tat_ach_thai_am_all} toi={bug20489_tat_ach_thai_am_toi} false_pos={bug20489_tat_ach_thai_am_not_toi} ({report['bug_20489_empty_toi']['false_positive_pct']}%)")
    print(f"  luat_van_han: y={report['luat_van_han']['total_rules']} bo={report['luat_van_han']['total_bo']} invalid_dk={len(report['luat_van_han']['invalid_dk'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

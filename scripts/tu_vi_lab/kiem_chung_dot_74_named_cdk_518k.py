#!/usr/bin/env python3
"""Đợt 74 — Quét vét cạn `518.400` lá số cho `20` cách cục đặt tên (`cach_cuc_named.json` + `THEO_KHOP_LA`) & `6` cách cục *Chiếu Đởm Kinh*.

Đo chính xác (bản sửa sau kiểm toán Đợt 74):
1. Toàn bộ `6` cách cục *Chiếu Đởm Kinh* qua đủ `17.280` bộ `(can chi × tháng × giờ × giới)` × `30` ngày = `518.400` lá (gọi trực tiếp `cast_chieu_dom_kinh` + `evaluate_cdk_cach_cuc`), kèm thống kê nhánh khớp của `menh_toa_phu_mon`.
2. Toàn bộ `20` cách cục ngoài `THEO_SACH` (`17` đã đếm theo sách ở PR `#347`) và ngoài `3` mục `null`, trên đủ `518.400` lá × đủ **`5` bảng Tứ Hóa** trong `tu_hoa_phai.PHAI` (`mac_dinh`, `toan_thu_gian_the`, `toan_thu_ban_dich`, `trung_chau`, `thien_luong`).
   - Với `2` cách thuộc `THEO_KHOP_LA` (`tai_am_giap_an`, `hinh_ky_giap_an`), báo **đúng số chạy thật** theo `khop_la.giap_an()` VÀ đo song song số của `match_rule` (`giap_2_ben`) bị bỏ qua trong JSON để ghi nhận độ lệch thật (`both`, `live_only`, `rule_only`).
3. Đối chứng chéo `300` lá ngẫu nhiên cố định hạt giống `20261231` thẳng với `match_named_cach_cucs(inp, sach=[])` (`0` sai lệch).

Không dùng mô hình ngôn ngữ, không đường dẫn cá nhân, không dữ liệu đời tư.
"""
from __future__ import annotations

import json
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi import an_sao as an
from engine.tu_vi.cach_cuc_named import (
    THEO_KHOP_LA,
    THEO_SACH,
    load_named_cach_cucs,
    match_named_cach_cucs,
)
from engine.tu_vi.cdk_cach_cuc_matcher import evaluate_cdk_cach_cuc
from engine.tu_vi.chieu_dom_kinh_an_sao import cast_chieu_dom_kinh
from engine.tu_vi.cross_school import _mieu_ham_level
from engine.tu_vi.khop_la import _CHINH, IDX_TO_CHI
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.tu_hoa_phai import PHAI, bang_tu_hoa
from engine.tu_vi.viet_names import vi_star

OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-74-named-cdk-518k.json"
STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
PHAI_LIST = tuple(PHAI.keys())
HOA_TO_CODE = {
    "loc": "hoa_loc", "quyen": "hoa_quyen", "khoa": "hoa_khoa", "ky": "hoa_ky",
    "hoa_loc": "hoa_loc", "hoa_quyen": "hoa_quyen", "hoa_khoa": "hoa_khoa", "hoa_ky": "hoa_ky",
    "Lộc": "hoa_loc", "Quyền": "hoa_quyen", "Khoa": "hoa_khoa", "Kỵ": "hoa_ky",
}
HOA_STARS = {"hoa_loc", "hoa_quyen", "hoa_khoa", "hoa_ky"}


def _stars_in_cond(cond: dict, out: set[str]) -> None:
    t = cond["type"]
    if t in (
        "star_at_chi", "same_palace_any", "menh_or_than_has", "star_tu_chinh_has_all",
        "star_giap_lacks_all", "menh_has", "star_level", "star_tu_chinh_has_any",
        "star_tu_chinh_lacks_all", "giap_2_ben",
    ):
        out.add(cond["star"])
    for k in ("stars", "any_of", "all_of", "ben_a", "ben_b"):
        for s in cond.get(k) or ():
            if s != "__hoa_ky__":
                out.add(s)
    for sub in cond.get("of") or ():
        _stars_in_cond(sub, out)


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
    for s in ("tuan", "triet"):
        for k in inp.get(f"{s}_chi") or []:
            out.setdefault(s, []).append(IDX_TO_CHI.index(k))
    return {k: sorted(set(v)) for k, v in out.items()}


def _sweep_cdk() -> dict:
    """Quét vét cạn 100% 6 cách cục Chiếu Đởm Kinh qua đủ 17.280 bộ × 30 ngày = 518.400 lá."""
    raw = json.loads((ROOT / "data/tu_vi/chieu_dom_kinh_cach_cuc.json").read_text(encoding="utf-8"))
    ids = [c["id"] for c in raw["cach_cuc"]]
    counts = {cid: 0 for cid in ids}
    names = {c["id"]: c.get("name_vi", c["id"]) for c in raw["cach_cuc"]}
    phu_mon_combos: list[dict] = []
    seen_pm: set[tuple[str, int, str, str]] = set()
    total_unique = 0
    for cc in range(60):
        st, yb = STEMS[cc % 10], BRANCHES[cc % 12]
        for m_num in range(1, 13):
            for hb in BRANCHES:
                for g_vi in ("nam", "nữ"):
                    total_unique += 1
                    chart = cast_chieu_dom_kinh(year_stem=st, year_branch=yb, lunar_month=m_num, hour_branch=hb, gender=g_vi)
                    res = evaluate_cdk_cach_cuc(chart, hb)
                    for item in res["matched"]:
                        cid = item["id"]
                        counts[cid] += 30
                        if cid == "menh_toa_phu_mon":
                            which = "Hư" if chart["stars"].get("Hư") == "Mão" else "Không"
                            key = (yb, m_num, hb, which)
                            if key not in seen_pm:
                                seen_pm.add(key)
                                phu_mon_combos.append({
                                    "year_branch": yb,
                                    "lunar_month": m_num,
                                    "hour_branch": hb,
                                    "star_matched": which,
                                })
    total_charts = total_unique * 30
    return {
        "unique_cdk_charts": total_unique,
        "total_charts": total_charts,
        "menh_toa_phu_mon_combos": sorted(phu_mon_combos, key=lambda x: (x["year_branch"], x["lunar_month"], x["hour_branch"])),
        "patterns": [
            {
                "id": cid, "name_vi": names[cid],
                "so_la": counts[cid],
                "pct": round(counts[cid] * 100.0 / total_charts, 4),
            }
            for cid in ids
        ],
    }


def main() -> int:
    t0 = time.time()
    cdk_report = _sweep_cdk()

    all_named = load_named_cach_cucs()
    direct_rules = [x for x in all_named if x["slug"] not in THEO_SACH and x.get("match_rule") is not None]
    null_slugs = [x["slug"] for x in all_named if x["slug"] not in THEO_SACH and x.get("match_rule") is None]
    khop_la_slugs = [x["slug"] for x in direct_rules if x["slug"] in THEO_KHOP_LA]
    assert sorted(khop_la_slugs) == sorted(THEO_KHOP_LA.keys()), f"Unexpected THEO_KHOP_LA: {khop_la_slugs}"

    # Verify invariant: Hoa Loc is 100% identical across all 5 Tu Hoa schools
    loc_by_school = {
        p: {st: bang_tu_hoa(p)[st]["Lộc"] for st in STEMS}
        for p in PHAI_LIST
    }
    loc_identical_all_5 = len({tuple(sorted(v.items())) for v in loc_by_school.values()}) == 1

    # Collect required stars (including stars used by khop_la.giap_an)
    star_set = (
        set(_CHINH)
        | HOA_STARS
        | {"ta_phu", "huu_bat", "van_xuong", "van_khuc", "tuan", "triet", "kinh_duong", "da_la", "hoa_tinh", "linh_tinh"}
    )
    for r in direct_rules:
        for cond in r["match_rule"]:
            _stars_in_cond(cond, star_set)
    all_stars = sorted(star_set)
    star_bit = {s: 1 << i for i, s in enumerate(all_stars)}
    chinh_mask = sum(star_bit[s] for s in _CHINH)
    vi2code = {vi_star(s): s for s in all_stars if s not in ("tuan", "triet")}
    vi2code["Tả Phù"] = "ta_phu"

    # Precompute star_level bitmasks (default mieu_vuong_ham.level_at via _mieu_ham_level)
    level_cache: dict[tuple[str, int], str | None] = {}
    for s in all_stars:
        if s in _CHINH:
            for ci in range(12):
                level_cache[(s, ci)] = _mieu_ham_level(s, IDX_TO_CHI[ci])

    cc_stars = (
        "bach_ho", "dieu_khach", "hoa_cai", "kinh_duong", "da_la", "loc_ton", "long_tri",
        "luu_ha", "pha_toai", "phuong_cac", "thien_khoc", "thien_khong", "thien_ma", "triet", "tuan",
    )
    month_stars = ("thien_hinh",)
    missing_from_known = (
        set(all_stars)
        - set(_CHINH)
        - HOA_STARS
        - {"ta_phu", "huu_bat", "van_xuong", "van_khuc", "dia_khong", "dia_kiep", "hoa_tinh", "linh_tinh", "tam_thai", "bat_toa", "ts_tuyet"}
        - set(cc_stars)
        - set(month_stars)
    )
    assert not missing_from_known, f"Unhandled stars: {sorted(missing_from_known)}"

    tv_14_pos = [{vi2code[s]: ci for s, ci in an.place_14_chinh_tinh(tv).items()} for tv in range(12)]
    tv_14_masks = []
    for tv in range(12):
        ms = [0] * 12
        for s, ci in tv_14_pos[tv].items():
            ms[ci] |= star_bit[s]
        tv_14_masks.append(ms)

    cc_static = []
    for cc in range(60):
        st, yb = STEMS[cc % 10], BRANCHES[cc % 12]
        pos = _extract_pos(build_la_so_input(an.cast_la_so(lunar_month=1, lunar_day=1, hour_branch="Tý", year_stem=st, year_branch=yb, gender="nam"), "nam", 1984, 42))
        ms = [0] * 12
        for s in cc_stars:
            if s in star_bit:
                for ci in pos.get(s, ()):
                    ms[ci] |= star_bit[s]
        cc_static.append(ms)

    month_static = {}
    for m_num in range(1, 13):
        pos = _extract_pos(build_la_so_input(an.cast_la_so(lunar_month=m_num, lunar_day=1, hour_branch="Tý", year_stem="Giáp", year_branch="Tý", gender="nam"), "nam", 1984, 42))
        ms = [0] * 12
        for s in month_stars:
            if s in star_bit:
                for ci in pos.get(s, ()):
                    ms[ci] |= star_bit[s]
        month_static[m_num] = ms

    hl_static = {(bi, hi): an.hoa_linh_tinh(BRANCHES[bi], hi + 1) for bi in range(12) for hi in range(12)}
    dm_static = {(m_num, d_num): ((an.ta_phu(m_num) + d_num - 1) % 12, (an.huu_bat(m_num) - d_num + 1) % 12) for m_num in range(1, 13) for d_num in range(1, 31)}
    has_tam_thai = "tam_thai" in star_bit
    has_ts_tuyet = "ts_tuyet" in star_bit
    ts_tuyet_static: dict[tuple[int, bool], int] = {}
    if has_ts_tuyet:
        for cc in range(60):
            st, yb = STEMS[cc % 10], BRANCHES[cc % 12]
            for g_vi in ("nam", "nữ"):
                is_thuan = (STEMS.index(st) % 2 == 0) == (g_vi == "nam")
                for m_num in (1, 2, 3, 4, 5, 6):
                    cuc = an.cuc_so(st, BRANCHES[an.cung_menh_index(m_num, 1)])
                    if (cuc, is_thuan) in ts_tuyet_static:
                        continue
                    pos = _extract_pos(build_la_so_input(an.cast_la_so(lunar_month=m_num, lunar_day=1, hour_branch="Tý", year_stem=st, year_branch=yb, gender=g_vi), g_vi, 1984, 42))
                    ts_tuyet_static[(cuc, is_thuan)] = pos["ts_tuyet"][0]
            if len(ts_tuyet_static) == 10:
                break

    stem_hoa = {
        p: [[(HOA_TO_CODE[h], vi2code[sv]) for h, sv in bang_tu_hoa(p)[st].items()] for st in STEMS]
        for p in PHAI_LIST
    }

    sb_tuong = star_bit["thien_tuong"]
    sb_kinh = star_bit["kinh_duong"]
    sb_da = star_bit["da_la"]
    sb_hoa = star_bit["hoa_tinh"]
    sb_linh = star_bit["linh_tinh"]

    # Matches engine/tu_vi/khop_la.py:giap_an verbatim
    def eval_giap_an(pm: list[int], an_i: int, hoa_chi: dict[str, int]) -> tuple[bool, bool]:
        lf = (an_i - 1) % 12
        rt = (an_i + 1) % 12
        m_lf, m_rt = pm[lf], pm[rt]
        loc_ci = hoa_chi["hoa_loc"]
        ky_ci = hoa_chi["hoa_ky"]
        tai_am = (loc_ci == lf) or (loc_ci == rt)
        kep_kd = bool((m_lf & sb_kinh and m_rt & sb_da) or (m_rt & sb_kinh and m_lf & sb_da))
        kep_hl = bool((m_lf & sb_hoa and m_rt & sb_linh) or (m_rt & sb_hoa and m_lf & sb_linh))
        hinh_ky = (ky_ci == lf) or (ky_ci == rt) or kep_kd or kep_hl
        return tai_am, hinh_ky

    # Matches cach_cuc_named._eval_condition verbatim
    def eval_cond(cond: dict, pm: list[int], menh_i: int, than_i: int, hoa_chi: dict[str, int]) -> bool:
        t = cond["type"]
        if t == "star_at_chi":
            sb = star_bit[cond["star"]]
            return any(pm[IDX_TO_CHI.index(c)] & sb for c in cond["chi_in"])
        if t == "same_palace":
            need = 0
            for s in cond["stars"]:
                need |= star_bit[s]
            return any((m & need) == need for m in pm)
        if t == "same_palace_any":
            base = star_bit[cond["star"]]
            any_m = 0
            for s in cond["any_of"]:
                any_m |= star_bit[s]
            return any((m & base) and (m & any_m) for m in pm)
        if t == "same_or_opposite":
            sa, sb = star_bit[cond["stars"][0]], star_bit[cond["stars"][1]]
            return any((pm[i] & sa) and ((pm[i] | pm[(i + 6) % 12]) & sb) for i in range(12))
        if t == "any":
            return any(eval_cond(sub, pm, menh_i, than_i, hoa_chi) for sub in cond["of"])
        if t == "menh_or_than_has":
            sb = star_bit[cond["star"]]
            return bool((pm[menh_i] | pm[than_i]) & sb)
        if t == "menh_than_co_hoa":
            return any(hoa_chi[h] in (menh_i, than_i) for h in cond["hoa_in"])
        if t == "star_tu_chinh_has_all":
            sb = star_bit[cond["star"]]
            i = next((x for x in range(12) if pm[x] & sb), -1)
            if i < 0:
                return False
            vung = pm[i] | pm[(i + 4) % 12] | pm[(i + 8) % 12] | pm[(i + 6) % 12]
            return all(vung & star_bit[s] for s in cond["all_of"])
        if t == "star_giap_lacks_all":
            sb = star_bit[cond["star"]]
            i = next((x for x in range(12) if pm[x] & sb), -1)
            if i < 0:
                return False
            ke = pm[(i - 1) % 12] | pm[(i + 1) % 12]
            return not any(ke & star_bit[s] for s in cond["all_of"])
        if t == "star_tu_chinh_has_any":
            sb = star_bit[cond["star"]]
            any_m = 0
            for s in cond["any_of"]:
                any_m |= star_bit[s]
            for i in range(12):
                if pm[i] & sb:
                    if (pm[i] | pm[(i + 4) % 12] | pm[(i + 8) % 12] | pm[(i + 6) % 12]) & any_m:
                        return True
            return False
        if t == "star_tu_chinh_lacks_all":
            sb = star_bit[cond["star"]]
            i = next((x for x in range(12) if pm[x] & sb), -1)
            if i < 0:
                return False
            vung = pm[i] | pm[(i + 4) % 12] | pm[(i + 8) % 12] | pm[(i + 6) % 12]
            return not any(vung & star_bit[s] for s in cond["all_of"])
        if t == "menh_has":
            return bool(pm[menh_i] & star_bit[cond["star"]])
        if t == "menh_chi_in":
            return IDX_TO_CHI[menh_i] in cond["chi_in"]
        if t == "tuan_triet_at_menh":
            return bool(pm[menh_i] & (star_bit["tuan"] | star_bit["triet"]))
        if t == "menh_vo_chinh_dieu":
            return (pm[menh_i] & chinh_mask) == 0
        if t == "stars_in_menh_tu_chinh":
            vung = pm[menh_i] | pm[(menh_i + 4) % 12] | pm[(menh_i + 8) % 12] | pm[(menh_i + 6) % 12]
            return all(vung & star_bit[s] for s in cond["stars"])
        if t == "star_level":
            sb = star_bit[cond["star"]]
            i = next((x for x in range(12) if pm[x] & sb), -1)
            if i < 0:
                return False
            return level_cache[(cond["star"], i)] in cond["level_in"]
        if t == "giap_2_ben":
            sb = star_bit[cond["star"]]
            ky_ci = hoa_chi["hoa_ky"]

            def side_ok(ci_s: int, grp: list[str]) -> bool:
                for g in grp:
                    if g == "__hoa_ky__":
                        if ci_s == ky_ci:
                            return True
                    elif pm[ci_s] & star_bit[g]:
                        return True
                return False

            for i in range(12):
                if pm[i] & sb:
                    lf, rt = (i - 1) % 12, (i + 1) % 12
                    if (side_ok(lf, cond["ben_a"]) and side_ok(rt, cond["ben_b"])) or (side_ok(rt, cond["ben_a"]) and side_ok(lf, cond["ben_b"])):
                        return True
            return False
        if t == "tam_hoa_lien_chau":
            chis = sorted({hoa_chi["hoa_loc"], hoa_chi["hoa_quyen"], hoa_chi["hoa_khoa"]})
            if len(chis) != 3:
                return False
            return min(chis[2] - chis[0], 12 - chis[2] + chis[1], 12 - chis[1] + chis[0]) == 2
        raise ValueError(f"Unsupported cond type: {t}")

    def eval_live_slug(slug: str, rule: list[dict], pm: list[int], menh_i: int, than_i: int, hoa_chi: dict[str, int], an_i: int) -> bool:
        if slug == "tai_am_giap_an":
            return eval_giap_an(pm, an_i, hoa_chi)[0]
        if slug == "hinh_ky_giap_an":
            return eval_giap_an(pm, an_i, hoa_chi)[1]
        return all(eval_cond(c, pm, menh_i, than_i, hoa_chi) for c in rule)

    # 1. Cross-check 300 random deterministic charts straight against live match_named_cach_cucs(inp, sach=[])!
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
        inp = build_la_so_input(ls, g_vi, 1990, 36)
        real_slugs = {x["slug"] for x in match_named_cach_cucs(inp, sach=[])}

        menh_i = IDX_TO_CHI.index(inp["menh_palace"])
        than_i = (2 + m_num - 1 + hi) % 12
        cuc = an.cuc_so(st, BRANCHES[menh_i])
        is_thuan = (si % 2 == 0) == (g_code == "M")
        tv_i = an.tu_vi_position(cuc, d_num)
        t14 = tv_14_pos[tv_i]
        tp_i, hb_i = an.ta_phu(m_num), an.huu_bat(m_num)
        vx_i, vk_i = an.van_xuong(hi + 1), an.van_khuc(hi + 1)
        dk_i, dkp_i = an.dia_khong_kiep(hi + 1)
        ht_i, lt_i = hl_static[(bi, hi)]
        aux = {"ta_phu": tp_i, "huu_bat": hb_i, "van_xuong": vx_i, "van_khuc": vk_i}
        pm = [cc_static[cc][ci] | month_static[m_num][ci] | tv_14_masks[tv_i][ci] for ci in range(12)]
        pm[tp_i] |= star_bit["ta_phu"]
        pm[hb_i] |= star_bit["huu_bat"]
        pm[vx_i] |= star_bit["van_xuong"]
        pm[vk_i] |= star_bit["van_khuc"]
        pm[dk_i] |= star_bit["dia_khong"]
        pm[dkp_i] |= star_bit["dia_kiep"]
        pm[ht_i] |= star_bit["hoa_tinh"]
        pm[lt_i] |= star_bit["linh_tinh"]
        if has_tam_thai:
            tt_i, bt_i = dm_static[(m_num, d_num)]
            pm[tt_i] |= star_bit["tam_thai"]
            pm[bt_i] |= star_bit["bat_toa"]
        if has_ts_tuyet:
            pm[ts_tuyet_static[(cuc, is_thuan)]] |= star_bit["ts_tuyet"]
        hoa_chi = {}
        for h_star, t_star in stem_hoa[phai][si]:
            t_ci = t14[t_star] if t_star in t14 else aux[t_star]
            pm[t_ci] |= star_bit[h_star]
            hoa_chi[h_star] = t_ci
        an_i = t14["thien_tuong"]
        assert pm[an_i] & sb_tuong
        for r in direct_rules:
            real_ok = r["slug"] in real_slugs
            fast_ok = eval_live_slug(r["slug"], r["match_rule"], pm, menh_i, than_i, hoa_chi, an_i)
            checks += 1
            if real_ok != fast_ok:
                mismatches += 1
                print(f"MISMATCH {r['slug']} real={real_ok} fast={fast_ok}")
    assert mismatches == 0, f"Cross-check failed: {mismatches}/{checks}"

    # 2. Exhaustive 518,400 sweep for all 20 patterns (live truth) x all 5 Tu Hoa schools
    #    + parallel bypassed match_rule vs live khop_la.giap_an divergence for THEO_KHOP_LA
    cnt_live = {p: [0] * len(direct_rules) for p in PHAI_LIST}
    rule_by_slug = {r["slug"]: r["match_rule"] for r in direct_rules}
    bypass_cmp = {
        s: {p: {"live": 0, "bypassed_rule": 0, "both": 0, "live_only": 0, "rule_only": 0} for p in PHAI_LIST}
        for s in THEO_KHOP_LA
    }
    total_charts = 0
    for cc in range(60):
        si, bi = cc % 10, cc % 12
        st = STEMS[si]
        is_yang = (si % 2 == 0)
        cm = cc_static[cc]
        for m_num in range(1, 13):
            tp_i, hb_i = an.ta_phu(m_num), an.huu_bat(m_num)
            mm = month_static[m_num]
            for hi in range(12):
                menh_i = an.cung_menh_index(m_num, hi + 1)
                than_i = (2 + m_num - 1 + hi) % 12
                cuc = an.cuc_so(st, BRANCHES[menh_i])
                ht_i, lt_i = hl_static[(bi, hi)]
                vx_i, vk_i = an.van_xuong(hi + 1), an.van_khuc(hi + 1)
                dk_i, dkp_i = an.dia_khong_kiep(hi + 1)
                aux = {"ta_phu": tp_i, "huu_bat": hb_i, "van_xuong": vx_i, "van_khuc": vk_i}
                base = [cm[ci] | mm[ci] for ci in range(12)]
                base[tp_i] |= star_bit["ta_phu"]
                base[hb_i] |= star_bit["huu_bat"]
                base[vx_i] |= star_bit["van_xuong"]
                base[vk_i] |= star_bit["van_khuc"]
                base[dk_i] |= star_bit["dia_khong"]
                base[dkp_i] |= star_bit["dia_kiep"]
                base[ht_i] |= star_bit["hoa_tinh"]
                base[lt_i] |= star_bit["linh_tinh"]
                for d_num in range(1, 31):
                    tv_i = an.tu_vi_position(cuc, d_num)
                    t14 = tv_14_pos[tv_i]
                    an_i = t14["thien_tuong"]
                    tm = tv_14_masks[tv_i]
                    pb_day = [base[ci] | tm[ci] for ci in range(12)]
                    if has_tam_thai:
                        tt_i, bt_i = dm_static[(m_num, d_num)]
                        pb_day[tt_i] |= star_bit["tam_thai"]
                        pb_day[bt_i] |= star_bit["bat_toa"]
                    for g_code in ("M", "F"):
                        total_charts += 1
                        is_thuan = (is_yang == (g_code == "M"))
                        pb = pb_day[:]
                        if has_ts_tuyet:
                            pb[ts_tuyet_static[(cuc, is_thuan)]] |= star_bit["ts_tuyet"]
                        for phai in PHAI_LIST:
                            pm = pb[:]
                            hoa_chi = {}
                            for h_star, t_star in stem_hoa[phai][si]:
                                t_ci = t14[t_star] if t_star in t14 else aux[t_star]
                                pm[t_ci] |= star_bit[h_star]
                                hoa_chi[h_star] = t_ci
                            live_ta, live_hk = eval_giap_an(pm, an_i, hoa_chi)
                            arr = cnt_live[phai]
                            for ri, r in enumerate(direct_rules):
                                sl = r["slug"]
                                if sl == "tai_am_giap_an":
                                    if live_ta:
                                        arr[ri] += 1
                                    rk = all(eval_cond(c, pm, menh_i, than_i, hoa_chi) for c in rule_by_slug[sl])
                                    st_b = bypass_cmp[sl][phai]
                                    if live_ta:
                                        st_b["live"] += 1
                                    if rk:
                                        st_b["bypassed_rule"] += 1
                                    if live_ta and rk:
                                        st_b["both"] += 1
                                    elif live_ta:
                                        st_b["live_only"] += 1
                                    elif rk:
                                        st_b["rule_only"] += 1
                                elif sl == "hinh_ky_giap_an":
                                    if live_hk:
                                        arr[ri] += 1
                                    rk = all(eval_cond(c, pm, menh_i, than_i, hoa_chi) for c in rule_by_slug[sl])
                                    st_b = bypass_cmp[sl][phai]
                                    if live_hk:
                                        st_b["live"] += 1
                                    if rk:
                                        st_b["bypassed_rule"] += 1
                                    if live_hk and rk:
                                        st_b["both"] += 1
                                    elif live_hk:
                                        st_b["live_only"] += 1
                                    elif rk:
                                        st_b["rule_only"] += 1
                                else:
                                    if all(eval_cond(c, pm, menh_i, than_i, hoa_chi) for c in r["match_rule"]):
                                        arr[ri] += 1

    named_items = []
    for ri, r in enumerate(direct_rules):
        vals = {p: cnt_live[p][ri] for p in PHAI_LIST}
        named_items.append({
            "slug": r["slug"],
            "ten": r["ten"],
            "loai": r["loai"],
            "engine_source": "THEO_KHOP_LA" if r["slug"] in THEO_KHOP_LA else "match_rule",
            "counts": vals,
            "pct_mac_dinh": round(vals["mac_dinh"] * 100.0 / total_charts, 4),
            "tu_hoa_varies": len(set(vals.values())) > 1,
        })
    named_items.sort(key=lambda x: (x["counts"]["mac_dinh"], x["slug"]))

    report = {
        "dot": 74,
        "total_charts": total_charts,
        "schools_swept": list(PHAI_LIST),
        "hoa_loc_identical_all_5_schools": loc_identical_all_5,
        "cross_check": {
            "target": "match_named_cach_cucs(inp, sach=[])",
            "random_charts": 300,
            "rule_checks": checks,
            "mismatches": mismatches,
        },
        "named_cach_cuc": {
            "total_in_file": len(all_named),
            "theo_sach_count": len(THEO_SACH),
            "theo_khop_la_slugs": sorted(THEO_KHOP_LA.keys()),
            "null_rules": null_slugs,
            "direct_swept_count": len(direct_rules),
            "dead_mac_dinh": [x["slug"] for x in named_items if x["counts"]["mac_dinh"] == 0],
            "tu_hoa_varies_count": sum(1 for x in named_items if x["tu_hoa_varies"]),
            "patterns": named_items,
            "theo_khop_la_vs_bypassed_match_rule": bypass_cmp,
        },
        "cdk_cach_cuc": cdk_report,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DONE in {report['elapsed_sec']}s | charts={total_charts} | schools={len(PHAI_LIST)} | xcheck={mismatches}/{checks}")
    print("  hoa_loc_identical_all_5:", loc_identical_all_5)
    print("  named dead_md:", report["named_cach_cuc"]["dead_mac_dinh"], "varies:", report["named_cach_cuc"]["tu_hoa_varies_count"])
    for x in named_items:
        c = x["counts"]
        print(
            f"    {x['slug']:24s} [{x['engine_source']:12s}]: "
            f"md={c['mac_dinh']:6d} ({x['pct_mac_dinh']:7.4f}%) "
            f"ttg={c['toan_thu_gian_the']:6d} ttb={c['toan_thu_ban_dich']:6d} "
            f"tc={c['trung_chau']:6d} tl={c['thien_luong']:6d}"
        )
    print("  THEO_KHOP_LA vs bypassed match_rule (mac_dinh / toan_thu_gian_the):")
    for sl, d in bypass_cmp.items():
        for p in ("mac_dinh", "toan_thu_gian_the"):
            s = d[p]
            print(f"    {sl:18s} {p:18s}: live={s['live']} rule={s['bypassed_rule']} both={s['both']} live_only={s['live_only']} rule_only={s['rule_only']} diff={s['live_only']+s['rule_only']}")
    print("  cdk:")
    for x in cdk_report["patterns"]:
        print(f"    {x['id']:24s}: {x['so_la']:6d} ({x['pct']:7.4f}%)")
    print("  menh_toa_phu_mon_combos:", cdk_report["menh_toa_phu_mon_combos"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

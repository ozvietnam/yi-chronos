#!/usr/bin/env python3
"""Đợt 72 — Quét vét cạn `518.400` lá số cho toàn bộ `1.173` luật `data/tu_vi/trung_chau_q1.json` (+ `13` `khong_the_co`).

Đo chính xác (nền chuẩn runtime của `trung_chau_q1.py`: `sang="trung_chau"`):
1. Tần suất thật trên đủ `518.400` lá hợp lệ (`60` can chi năm × `12` tháng × `30` ngày × `12` giờ × `2` giới).
   - So sánh luật chết (`0 / 518.400`) trên cả `4` bảng Tứ Hóa: `trung_chau`, `mac_dinh`, `toan_thu_gian_the`, `thien_luong`.
2. Độ nhạy Tứ Hóa (`4` phái) cho TẤT CẢ luật tham chiếu `hoa:` hoặc sao `hoa_loc/quyen/khoa/ky`.
3. Độ nhạy độ sáng (`4` bảng: `trung_chau` mặc định runtime, `""`, `toan_thu`, `tan_bien`) cho TẤT CẢ luật `sang`/`toi` (giữ Tứ Hóa `trung_chau` — kiểm một nhân tố `OAT`).
4. Đối chứng chéo `300` lá ngẫu nhiên cố định hạt giống `20261231` với `La.dung()` thật (`0` sai lệch trên đủ `55` sao × `12` cung).
5. Vệ sinh: bước nhảy số trang & nhóm trùng khóa `(cung, sao, khi)`.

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
from engine.tu_vi.khop_la import _CHINH, IDX_TO_CHI
from engine.tu_vi.la_so_input_builder import CAN_VI_TO_CANON, build_la_so_input
from engine.tu_vi.mieu_vuong_ham import nhom_sang
from engine.tu_vi.nguyet_do import La, doc_dieu_kien
from engine.tu_vi.tu_hoa_phai import bang_tu_hoa
from engine.tu_vi.viet_names import vi_chi, vi_star

OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-72-trung-chau-q1-518k.json"
STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
PAL_12 = [
    "menh", "huynh_de", "phu_the", "tu_tuc", "tai_bach", "tat_ach",
    "thien_di", "no_boc", "quan_loc", "dien_trach", "phuc_duc", "phu_mau",
]
PHAI_LIST = ("trung_chau", "mac_dinh", "toan_thu_gian_the", "thien_luong")
SANG_LIST = ("trung_chau", "", "toan_thu", "tan_bien")
HOA_TO_CODE = {
    "loc": ("hoa_loc", "loc"), "quyen": ("hoa_quyen", "quyen"), "khoa": ("hoa_khoa", "khoa"), "ky": ("hoa_ky", "ky"),
    "hoa_loc": ("hoa_loc", "loc"), "hoa_quyen": ("hoa_quyen", "quyen"), "hoa_khoa": ("hoa_khoa", "khoa"), "hoa_ky": ("hoa_ky", "ky"),
    "Lộc": ("hoa_loc", "loc"), "Quyền": ("hoa_quyen", "quyen"), "Khoa": ("hoa_khoa", "khoa"), "Kỵ": ("hoa_ky", "ky"),
}
HOA_STARS = {"hoa_loc", "hoa_quyen", "hoa_khoa", "hoa_ky"}

CC_GENDER_STARS = (
    "co_than", "da_la", "dai_hao", "ham_tri", "hoa_cai", "hong_loan", "kinh_duong", "loc_ton",
    "long_tri", "phuong_cac", "thien_hu", "thien_hy", "thien_khoc", "thien_khoi", "thien_khong",
    "thien_ma", "thien_phuc", "thien_quan", "thien_viet",
)
MONTH_STARS = ("ta_phu", "huu_bat", "thien_hinh", "thien_rieu")
HOUR_STARS = ("van_xuong", "van_khuc", "dia_khong", "dia_kiep", "phong_cao", "thai_phu")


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
    return {k: sorted(set(v)) for k, v in out.items()}


def main() -> int:
    t0 = time.time()
    raw = json.loads((ROOT / "data/tu_vi/trung_chau_q1.json").read_text(encoding="utf-8"))
    y_rows = raw["y"]

    stars = set(_CHINH) | HOA_STARS | set(CC_GENDER_STARS) | set(MONTH_STARS) | set(HOUR_STARS) | {
        "an_quang", "bat_toa", "hoa_tinh", "linh_tinh", "tam_thai", "thien_quy", "thien_tho", "ts_moc_duc",
    }
    for r in y_rows:
        stars.add(r["sao"])
        for _, mu, ds in doc_dieu_kien(r["khi"]):
            if mu in ("co", "mot", "khong", "hoi", "hoimot", "khonghoi", "it2", "sang", "toi"):
                stars.update(ds)
            elif mu == "hoa":
                for x in ds:
                    stars.add(x.split("@")[0])
    all_stars = sorted(stars)
    star_bit = {s: 1 << i for i, s in enumerate(all_stars)}
    chinh_mask = sum(star_bit[s] for s in _CHINH)
    vi2code = {vi_star(s): s for s in all_stars}
    vi2code["Tả Phù"] = "ta_phu"

    def mask_of(ds: list[str]) -> int:
        m = 0
        for s in ds:
            m |= star_bit[s]
        return m

    def compile_dk(dk: list) -> list[tuple]:
        out = []
        for noi, muc, ds in dk:
            if muc in ("co", "mot", "khong", "hoi", "hoimot", "khonghoi", "it2"):
                out.append((noi, muc, mask_of(ds)))
            elif muc in ("sang", "toi"):
                out.append((noi, muc, tuple(ds)))
            elif muc == "hoa":
                out.append((noi, muc, tuple((x.split("@")[0], x.split("@")[1]) for x in ds)))
            elif muc in ("chi", "can", "gioi"):
                out.append((noi, muc, frozenset(ds)))
            elif muc == "don":
                out.append((noi, muc, None))
            else:
                raise ValueError(f"Unsupported op {muc}")
        return out

    def eval_cdk(cdk: list[tuple], pm: list[int], ci: int, than_i: int, can_c: str, gender: str, sm: dict[str, int], tm: dict[str, int], hoa_set: frozenset[tuple[str, str]]) -> bool:
        for noi, muc, arg in cdk:
            g = than_i if noi == "than" else ci
            m = pm[g]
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
                vung = m | pm[(g + 4) % 12] | pm[(g + 8) % 12] | pm[(g + 6) % 12]
                if (vung & arg) != arg:
                    return False
            elif muc == "hoimot":
                vung = m | pm[(g + 4) % 12] | pm[(g + 8) % 12] | pm[(g + 6) % 12]
                if (vung & arg) == 0:
                    return False
            elif muc == "khonghoi":
                vung = m | pm[(g + 4) % 12] | pm[(g + 8) % 12] | pm[(g + 6) % 12]
                if (vung & arg) != 0:
                    return False
            elif muc == "it2":
                vung = m | pm[(g + 4) % 12] | pm[(g + 8) % 12] | pm[(g + 6) % 12]
                if (vung & arg).bit_count() < 2:
                    return False
            elif muc == "sang":
                gbit = 1 << g
                for s in arg:
                    if not (m & star_bit[s]) or not (sm[s] & gbit):
                        return False
            elif muc == "toi":
                gbit = 1 << g
                for s in arg:
                    if not (m & star_bit[s]) or not (tm[s] & gbit):
                        return False
            elif muc == "hoa":
                for s, h in arg:
                    if not (m & star_bit[s]) or (s, h) not in hoa_set:
                        return False
            elif muc == "chi":
                if IDX_TO_CHI[g] not in arg:
                    return False
            elif muc == "can":
                if can_c not in arg:
                    return False
            elif muc == "gioi":
                if gender not in arg:
                    return False
            elif muc == "don":
                if (m & chinh_mask).bit_count() != 1:
                    return False
            else:
                raise ValueError(muc)
        return True

    rules = []
    for idx, r in enumerate(y_rows):
        dk = doc_dieu_kien(r["khi"])
        uses_hoa = (r["sao"] in HOA_STARS) or any(
            mu == "hoa" or (mu in ("co", "mot", "khong", "hoi", "hoimot", "khonghoi", "it2") and any(s in HOA_STARS for s in ds))
            for _, mu, ds in dk
        )
        uses_sang = any(mu in ("sang", "toi") for _, mu, _ in dk)
        rules.append({
            "idx": idx, "ma": r["ma"], "cung": r["cung"], "sao": r["sao"],
            "sao_bit": star_bit[r["sao"]], "khi": r["khi"], "trang": r["trang"],
            "dk": dk, "cdk": compile_dk(dk), "uses_hoa": uses_hoa, "uses_sang": uses_sang,
        })

    # Precompute brightness bitmasks
    sang_maps = {}
    for sk in SANG_LIST:
        sm: dict[str, int] = {}
        tm: dict[str, int] = {}
        for s in _CHINH:
            sv = vi_star(s)
            sb = tb = 0
            for ci in range(12):
                lv = nhom_sang(sv, vi_chi(IDX_TO_CHI[ci]), sk)
                if lv == "sang":
                    sb |= 1 << ci
                elif lv == "toi":
                    tb |= 1 << ci
            sm[s] = sb
            tm[s] = tb
        sang_maps[sk] = (sm, tm)
    sm_tc, tm_tc = sang_maps["trung_chau"]

    # Tu Hoa per school: (hoa_star_code, target_star_code) and frozenset[(target_star_code, short_hoa)]
    stem_hoa = {}
    stem_hoa_set = {}
    for p in PHAI_LIST:
        tbl = bang_tu_hoa(p)
        lst_p = []
        set_p = []
        for st in STEMS:
            pairs = []
            hset = set()
            for h_name, sv in tbl[st].items():
                h_star, h_short = HOA_TO_CODE[h_name]
                t_star = vi2code[sv]
                pairs.append((h_star, t_star))
                hset.add((t_star, h_short))
            lst_p.append(pairs)
            set_p.append(frozenset(hset))
        stem_hoa[p] = lst_p
        stem_hoa_set[p] = set_p

    # Precompute 14 main stars
    tv_14_pos = [{vi2code[s]: ci for s, ci in an.place_14_chinh_tinh(tv).items()} for tv in range(12)]
    tv_14_masks = []
    for tv in range(12):
        ms = [0] * 12
        for s, ci in tv_14_pos[tv].items():
            ms[ci] |= star_bit[s]
        tv_14_masks.append(ms)

    # Precompute static minor star tables
    cc_g_static: dict[tuple[int, str], list[int]] = {}
    for cc in range(60):
        st, yb = STEMS[cc % 10], BRANCHES[cc % 12]
        for g_vi, g_code in (("nam", "M"), ("nữ", "F")):
            pos = _extract_pos(build_la_so_input(an.cast_la_so(lunar_month=1, lunar_day=1, hour_branch="Tý", year_stem=st, year_branch=yb, gender=g_vi), g_vi, 1984, 42))
            ms = [0] * 12
            for s in CC_GENDER_STARS:
                for ci in pos.get(s, ()):
                    ms[ci] |= star_bit[s]
            cc_g_static[(cc, g_code)] = ms

    month_static = {}
    for m_num in range(1, 13):
        pos = _extract_pos(build_la_so_input(an.cast_la_so(lunar_month=m_num, lunar_day=1, hour_branch="Tý", year_stem="Giáp", year_branch="Tý", gender="nam"), "nam", 1984, 42))
        ms = [0] * 12
        for s in MONTH_STARS:
            for ci in pos.get(s, ()):
                ms[ci] |= star_bit[s]
        month_static[m_num] = ms

    hour_static = {}
    for hi in range(12):
        pos = _extract_pos(build_la_so_input(an.cast_la_so(lunar_month=1, lunar_day=1, hour_branch=BRANCHES[hi], year_stem="Giáp", year_branch="Tý", gender="nam"), "nam", 1984, 42))
        ms = [0] * 12
        for s in HOUR_STARS:
            for ci in pos.get(s, ()):
                ms[ci] |= star_bit[s]
        hour_static[hi] = ms

    hl_static = {(bi, hi): an.hoa_linh_tinh(BRANCHES[bi], hi + 1) for bi in range(12) for hi in range(12)}
    dm_static = {(m_num, d_num): ((an.ta_phu(m_num) + d_num - 1) % 12, (an.huu_bat(m_num) - d_num + 1) % 12) for m_num in range(1, 13) for d_num in range(1, 31)}
    dh_static = {(d_num, hi): ((an.van_xuong(hi + 1) + d_num - 2) % 12, (an.van_khuc(hi + 1) - d_num + 2) % 12) for hi in range(12) for d_num in range(1, 31)}

    ts_moc_duc_static: dict[tuple[int, bool], int] = {}
    for cc in range(60):
        st, yb = STEMS[cc % 10], BRANCHES[cc % 12]
        for g_vi in ("nam", "nữ"):
            is_thuan = (STEMS.index(st) % 2 == 0) == (g_vi == "nam")
            for m_num in (1, 2, 3, 4, 5, 6):
                cuc = an.cuc_so(st, BRANCHES[an.cung_menh_index(m_num, 1)])
                if (cuc, is_thuan) in ts_moc_duc_static:
                    continue
                pos = _extract_pos(build_la_so_input(an.cast_la_so(lunar_month=m_num, lunar_day=1, hour_branch="Tý", year_stem=st, year_branch=yb, gender=g_vi), g_vi, 1984, 42))
                ts_moc_duc_static[(cuc, is_thuan)] = pos["ts_moc_duc"][0]
        if len(ts_moc_duc_static) == 10:
            break
    assert len(ts_moc_duc_static) == 10

    # Derive exact thien_tho offset relative to than_i per year_branch
    thien_tho_by_bi = []
    for bi in range(12):
        st, yb = STEMS[bi % 10], BRANCHES[bi]
        pos = _extract_pos(build_la_so_input(an.cast_la_so(lunar_month=1, lunar_day=1, hour_branch="Tý", year_stem=st, year_branch=yb, gender="nam"), "nam", 1984, 42))
        thien_tho_by_bi.append((pos["thien_tho"][0] - 2) % 12)

    # 1. Cross-check 300 random deterministic charts across ALL 55 stars x 12 palaces & ALL 1,173 rules!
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
        la.sach_sang = "trung_chau"

        menh_i = an.cung_menh_index(m_num, hi + 1)
        than_i = (2 + m_num - 1 + hi) % 12
        cuc = an.cuc_so(st, BRANCHES[menh_i])
        is_thuan = (si % 2 == 0) == (g_code == "M")
        tv_i = an.tu_vi_position(cuc, d_num)
        t14 = tv_14_pos[tv_i]
        tp_i, hb_i = an.ta_phu(m_num), an.huu_bat(m_num)
        vx_i, vk_i = an.van_xuong(hi + 1), an.van_khuc(hi + 1)
        aux_pos = {"ta_phu": tp_i, "huu_bat": hb_i, "van_xuong": vx_i, "van_khuc": vk_i}
        pm = [cc_g_static[(cc, g_code)][ci] | month_static[m_num][ci] | hour_static[hi][ci] | tv_14_masks[tv_i][ci] for ci in range(12)]
        ht_i, lt_i = hl_static[(bi, hi)]
        tt_i, bt_i = dm_static[(m_num, d_num)]
        aq_i, tq_i = dh_static[(d_num, hi)]
        pm[ht_i] |= star_bit["hoa_tinh"]
        pm[lt_i] |= star_bit["linh_tinh"]
        pm[tt_i] |= star_bit["tam_thai"]
        pm[bt_i] |= star_bit["bat_toa"]
        pm[aq_i] |= star_bit["an_quang"]
        pm[tq_i] |= star_bit["thien_quy"]
        pm[ts_moc_duc_static[(cuc, is_thuan)]] |= star_bit["ts_moc_duc"]
        pm[(than_i + thien_tho_by_bi[bi]) % 12] |= star_bit["thien_tho"]
        for h_star, t_star in stem_hoa[phai][si]:
            t_ci = t14[t_star] if t_star in t14 else aux_pos[t_star]
            pm[t_ci] |= star_bit[h_star]
        for ci_x in range(12):
            real_m = mask_of([s for s in la.cho[ci_x] if s in star_bit])
            assert pm[ci_x] == real_m, f"55-star mask mismatch cc={cc} g={g_code} m={m_num} d={d_num} h={hi} ci={ci_x}: diff={pm[ci_x] ^ real_m}"
        can_c = CAN_VI_TO_CANON[st]
        hset = stem_hoa_set[phai][si]
        for r in rules:
            ci_r = la.cung[r["cung"]]
            real_ok = (r["sao"] in la.cho[ci_r]) and (la.dung(r["dk"], ci_r) is not None)
            fast_ok = bool(pm[ci_r] & r["sao_bit"]) and eval_cdk(r["cdk"], pm, ci_r, than_i, can_c, g_code, sm_tc, tm_tc, hset)
            checks += 1
            if real_ok != fast_ok:
                mismatches += 1
                print(f"MISMATCH #{r['ma']} {r['khi']} real={real_ok} fast={fast_ok}")
    assert mismatches == 0, f"Cross-check failed: {mismatches}/{checks}"

    # 2. Full exhaustive 518,400 sweep
    cung_offset = {c: PAL_12.index(c) for c in PAL_12}
    rules_by_cung_sao: dict[str, list[tuple[int, list[dict]]]] = {}
    hoa_by_cung_sao: dict[str, list[tuple[int, list[dict]]]] = {}
    sang_by_cung_sao: dict[str, list[tuple[int, list[dict]]]] = {}
    for c_name in PAL_12:
        by_s: dict[int, list[dict]] = {}
        by_sh: dict[int, list[dict]] = {}
        by_ss: dict[int, list[dict]] = {}
        for r in rules:
            if r["cung"] != c_name:
                continue
            by_s.setdefault(r["sao_bit"], []).append(r)
            if r["uses_hoa"]:
                by_sh.setdefault(r["sao_bit"], []).append(r)
            if r["uses_sang"]:
                by_ss.setdefault(r["sao_bit"], []).append(r)
        rules_by_cung_sao[c_name] = list(by_s.items())
        if by_sh:
            hoa_by_cung_sao[c_name] = list(by_sh.items())
        if by_ss:
            sang_by_cung_sao[c_name] = list(by_ss.items())

    cnt_hoa = {p: [0] * len(rules) for p in PHAI_LIST}
    cnt_sang = {sk: [0] * len(rules) for sk in SANG_LIST}
    total_charts = 0

    for cc in range(60):
        si, bi = cc % 10, cc % 12
        st = STEMS[si]
        can_c = CAN_VI_TO_CANON[st]
        is_yang = (si % 2 == 0)
        tt_off = thien_tho_by_bi[bi]
        hlist_tc = stem_hoa["trung_chau"][si]
        hset_tc = stem_hoa_set["trung_chau"][si]
        other_phai = [(p, stem_hoa[p][si], stem_hoa_set[p][si]) for p in PHAI_LIST if p != "trung_chau"]

        for m_num in range(1, 13):
            tp_i, hb_i = an.ta_phu(m_num), an.huu_bat(m_num)
            mo_m = month_static[m_num]
            for hi in range(12):
                menh_i = an.cung_menh_index(m_num, hi + 1)
                than_i = (2 + m_num - 1 + hi) % 12
                cuc = an.cuc_so(st, BRANCHES[menh_i])
                ho_m = hour_static[hi]
                ht_i, lt_i = hl_static[(bi, hi)]
                vx_i, vk_i = an.van_xuong(hi + 1), an.van_khuc(hi + 1)
                tho_i = (than_i + tt_off) % 12
                aux_pos = {"ta_phu": tp_i, "huu_bat": hb_i, "van_xuong": vx_i, "van_khuc": vk_i}
                cung_to_ci = {c: (menh_i - cung_offset[c]) % 12 for c in PAL_12}
                g_bases = {}
                for g_code in ("M", "F"):
                    is_thuan = (is_yang == (g_code == "M"))
                    cc_m = cc_g_static[(cc, g_code)]
                    gb = [cc_m[ci] | mo_m[ci] | ho_m[ci] for ci in range(12)]
                    gb[ht_i] |= star_bit["hoa_tinh"]
                    gb[lt_i] |= star_bit["linh_tinh"]
                    gb[ts_moc_duc_static[(cuc, is_thuan)]] |= star_bit["ts_moc_duc"]
                    gb[tho_i] |= star_bit["thien_tho"]
                    g_bases[g_code] = gb

                for d_num in range(1, 31):
                    tv_i = an.tu_vi_position(cuc, d_num)
                    t14 = tv_14_pos[tv_i]
                    tv_m = tv_14_masks[tv_i]
                    tt_i, bt_i = dm_static[(m_num, d_num)]
                    aq_i, tq_i = dh_static[(d_num, hi)]

                    for g_code in ("M", "F"):
                        total_charts += 1
                        gb = g_bases[g_code]
                        pb = [gb[ci] | tv_m[ci] for ci in range(12)]
                        pb[tt_i] |= star_bit["tam_thai"]
                        pb[bt_i] |= star_bit["bat_toa"]
                        pb[aq_i] |= star_bit["an_quang"]
                        pb[tq_i] |= star_bit["thien_quy"]

                        # Baseline trung_chau + sang="trung_chau"
                        pm_tc = pb[:]
                        for h_star, t_star in hlist_tc:
                            t_ci = t14[t_star] if t_star in t14 else aux_pos[t_star]
                            pm_tc[t_ci] |= star_bit[h_star]
                        arr_tc = cnt_hoa["trung_chau"]
                        for c_name, grp in rules_by_cung_sao.items():
                            ci = cung_to_ci[c_name]
                            p_bit = pm_tc[ci]
                            for sb, rlist in grp:
                                if not (p_bit & sb):
                                    continue
                                for r in rlist:
                                    if eval_cdk(r["cdk"], pm_tc, ci, than_i, can_c, g_code, sm_tc, tm_tc, hset_tc):
                                        arr_tc[r["idx"]] += 1

                        # Brightness sensitivity (ALL uses_sang rules, Tu Hoa fixed at trung_chau)
                        for sk in ("", "toan_thu", "tan_bien"):
                            sm_k, tm_k = sang_maps[sk]
                            arr_sk = cnt_sang[sk]
                            for c_name, grp in sang_by_cung_sao.items():
                                ci = cung_to_ci[c_name]
                                p_bit = pm_tc[ci]
                                for sb, rlist in grp:
                                    if not (p_bit & sb):
                                        continue
                                    for r in rlist:
                                        if eval_cdk(r["cdk"], pm_tc, ci, than_i, can_c, g_code, sm_k, tm_k, hset_tc):
                                            arr_sk[r["idx"]] += 1

                        # Tu Hoa sensitivity (other 3 schools, brightness fixed at trung_chau)
                        for p, h_list, hset_p in other_phai:
                            pm = pb[:]
                            for h_star, t_star in h_list:
                                t_ci = t14[t_star] if t_star in t14 else aux_pos[t_star]
                                pm[t_ci] |= star_bit[h_star]
                            arr_p = cnt_hoa[p]
                            for c_name, grp in hoa_by_cung_sao.items():
                                ci = cung_to_ci[c_name]
                                p_bit = pm[ci]
                                for sb, rlist in grp:
                                    if not (p_bit & sb):
                                        continue
                                    for r in rlist:
                                        if eval_cdk(r["cdk"], pm, ci, than_i, can_c, g_code, sm_tc, tm_tc, hset_p):
                                            arr_p[r["idx"]] += 1

    # Propagate invariant entries
    for r in rules:
        idx = r["idx"]
        cnt_sang["trung_chau"][idx] = cnt_hoa["trung_chau"][idx]
        if not r["uses_hoa"]:
            for p in PHAI_LIST:
                cnt_hoa[p][idx] = cnt_hoa["trung_chau"][idx]
        if not r["uses_sang"]:
            for sk in SANG_LIST:
                cnt_sang[sk][idx] = cnt_hoa["trung_chau"][idx]

    dead_by_phai = {p: [r["ma"] for r in rules if cnt_hoa[p][r["idx"]] == 0] for p in PHAI_LIST}
    hoa_diffs = [
        {
            "ma": r["ma"], "cung": r["cung"], "sao": r["sao"], "khi": r["khi"], "trang": r["trang"],
            "counts": {p: cnt_hoa[p][r["idx"]] for p in PHAI_LIST},
        }
        for r in rules
        if len({cnt_hoa[p][r["idx"]] for p in PHAI_LIST}) > 1
    ]
    sang_diffs = [
        {
            "ma": r["ma"], "cung": r["cung"], "sao": r["sao"], "khi": r["khi"], "trang": r["trang"],
            "counts": {sk: cnt_sang[sk][r["idx"]] for sk in SANG_LIST},
        }
        for r in rules
        if len({cnt_sang[sk][r["idx"]] for sk in SANG_LIST}) > 1
    ]
    zero_drop_sang = [x for x in sang_diffs if any(v == 0 for v in x["counts"].values())]
    live = sorted(
        (
            {"ma": r["ma"], "cung": r["cung"], "sao": r["sao"], "khi": r["khi"], "trang": r["trang"], "so_la": cnt_hoa["trung_chau"][r["idx"]]}
            for r in rules if cnt_hoa["trung_chau"][r["idx"]] > 0
        ),
        key=lambda x: (x["so_la"], x["ma"]),
    )
    jumps = [
        {"from_ma": a["ma"], "from_trang": a["trang"], "to_ma": b["ma"], "to_trang": b["trang"]}
        for a, b in zip(y_rows, y_rows[1:])
        if b["trang"] < a["trang"]
    ]
    seen_k: dict[tuple[str, str, str], list[int]] = {}
    for r in y_rows:
        seen_k.setdefault((r["cung"], r["sao"], r["khi"]), []).append(r["ma"])
    dups = [{"cung": k[0], "sao": k[1], "khi": k[2], "mas": v} for k, v in seen_k.items() if len(v) > 1]

    report = {
        "dot": 72,
        "total_charts": total_charts,
        "total_rules": len(rules),
        "total_stars_tracked": len(all_stars),
        "khong_the_co_count": len(raw["khong_the_co"]),
        "cross_check": {"random_charts": 300, "rule_checks": checks, "mismatches": mismatches},
        "dead_by_tu_hoa_school": dead_by_phai,
        "uses_hoa_count": sum(1 for r in rules if r["uses_hoa"]),
        "tu_hoa_diffs_count": len(hoa_diffs),
        "tu_hoa_diffs": hoa_diffs,
        "uses_sang_count": sum(1 for r in rules if r["uses_sang"]),
        "sang_diffs_count": len(sang_diffs),
        "zero_drop_sang_rules": zero_drop_sang,
        "sang_diffs_top20": sorted(sang_diffs, key=lambda x: -(max(x["counts"].values()) - min(x["counts"].values())))[:20],
        "rarest_10": live[:10],
        "widest_10": sorted(live, key=lambda x: (-x["so_la"], x["ma"]))[:10],
        "page_jumps_count": len(jumps),
        "dups_count": len(dups),
        "dups": dups,
        "oat_caveat": "Phép đo độ sáng giữ Tứ Hóa ở trung_chau; phép đo Tứ Hóa giữ độ sáng ở trung_chau.",
        "elapsed_sec": round(time.time() - t0, 2),
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DONE in {report['elapsed_sec']}s | charts={total_charts} | rules={len(rules)} | stars={len(all_stars)} | xcheck={mismatches}/{checks}")
    print(f"  dead_by_phai: {dead_by_phai}")
    print(f"  hoa_diffs={len(hoa_diffs)}/{report['uses_hoa_count']} | sang_diffs={len(sang_diffs)}/{report['uses_sang_count']} | zero_drop_sang={len(zero_drop_sang)}")
    print(f"  jumps={len(jumps)} | dups={len(dups)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

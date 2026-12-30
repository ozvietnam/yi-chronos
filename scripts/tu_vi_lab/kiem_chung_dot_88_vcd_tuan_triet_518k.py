"""Đợt 88 — Vét cạn 518.400 lá số: Vô Chính Diệu, mượn sao đối cung, Tuần/Triệt/Tam Không & độ phủ sao_q3.

Không dùng đường dẫn cá nhân; lưu kết quả tại docs/nghien-cuu-tu-vi/so-lieu-dot-88-vcd-tuan-triet-518k.json.
"""

from __future__ import annotations

import json
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from engine.tu_vi.an_sao import (  # noqa: E402
    cast_la_so,
    cuc_so,
    cung_menh_index,
    cung_than_index,
    dia_khong_kiep,
    loc_ton,
    place_14_chinh_tinh,
    thien_khong,
    tu_vi_position,
)
from engine.tu_vi.la_so_input_builder import (  # noqa: E402
    SAO_NHO_THEM,
    VONG_VI_TO_CANON,
    build_la_so_input,
)
from engine.tu_vi.sao_q3 import BRANCHES, STEMS, giai_than, nguyet_duc, thien_duc, triet, tuan  # noqa: E402

CHI_KEY = ["ty", "suu", "dan", "mao", "thin", "ti", "ngo", "mui", "than", "dau", "tuat", "hoi"]
CHI_KEY_TO_IDX = {k: i for i, k in enumerate(CHI_KEY)}
BRIGHT_LEVELS = {"miếu", "vượng", "đắc", "lợi", "mieu", "vuong", "dac", "loi"}
DIM_LEVELS = {"hãm", "bất đắc", "lạc", "ham", "bat_dac", "lac"}
# Theo do_sang_trung_chau.json:8 (trang tệp 31): "bình tốt hơn nhàn, cả hai ảnh hưởng không lớn" -> xếp chung trung tính,
# nhưng vẫn xuất thêm độ nhạy trung_chau_if_nhan_is_dim để đối chiếu khi theo cách đọc coi nhàn là yếu.
DIM_WITH_NHAN = DIM_LEVELS | {"nhàn", "nhan"}

KEY_PALACES = (
    ("menh", 0),
    ("phu_the", -2),
    ("tai_bach", -4),
    ("quan_loc", 4),
)


def _load_brightness_tables() -> dict[str, dict[tuple[str, int], str]]:
    base = ROOT / "data" / "tu_vi"
    tables: dict[str, dict[tuple[str, int], str]] = {}

    # 1. Toàn Thư Hán (hinh)
    tt = json.loads((base / "do_sang_toan_thu_zh.json").read_text(encoding="utf-8"))
    abbr = tt["chu_viet_tat"]
    chinh_set = set(tt["chinh_tinh"])
    tt_map: dict[tuple[str, int], str] = {}
    for level_key, by_chi in tt["hinh"].items():
        for chi_key, glyph_str in by_chi.items():
            bi = CHI_KEY_TO_IDX[chi_key]
            for ch in glyph_str:
                star = abbr.get(ch)
                if star in chinh_set:
                    tt_map[(star, bi)] = level_key
    tables["toan_thu_zh"] = tt_map

    # 2. Tân Biên & Trung Châu (theo_sao)
    for label, fn in (("tan_bien", "do_sang_tan_bien.json"), ("trung_chau", "do_sang_trung_chau.json")):
        d = json.loads((base / fn).read_text(encoding="utf-8"))
        mp: dict[tuple[str, int], str] = {}
        for star, levels in d["theo_sao"].items():
            for level_name, branches in levels.items():
                for br in branches:
                    mp[(star, BRANCHES.index(br))] = level_name
        tables[label] = mp
    return tables


def _precompute_tu_vi_patterns(tables: dict[str, dict[tuple[str, int], str]]) -> dict[int, dict]:
    """Với mỗi vị trí Tử Vi (0..11), tính sẵn tập cung VCD và nhãn cặp sao đối cung."""
    patterns: dict[int, dict] = {}
    for tv in range(12):
        chinh = place_14_chinh_tinh(tv)
        by_b: dict[int, list[str]] = {i: [] for i in range(12)}
        for star, bi in chinh.items():
            by_b[bi].append(star)
        vcd_set = frozenset(i for i in range(12) if not by_b[i])
        borrowed_pair: dict[int, str] = {}
        borrowed_all_bright: dict[str, dict[int, bool]] = {t: {} for t in tables}
        borrowed_any_dim: dict[str, dict[int, bool]] = {t: {} for t in tables}
        borrowed_any_dim_with_nhan: dict[int, bool] = {}
        for i in vcd_set:
            opp = (i + 6) % 12
            stars_opp = sorted(by_b[opp])
            borrowed_pair[i] = " + ".join(stars_opp)
            for tname, tmap in tables.items():
                lvls = [tmap.get((s, opp)) for s in stars_opp]
                if any(lv is None for lv in lvls):
                    raise ValueError(f"Thiếu độ sáng {tname} tại {stars_opp} @ {BRANCHES[opp]}")
                borrowed_all_bright[tname][i] = all(lv in BRIGHT_LEVELS for lv in lvls)
                borrowed_any_dim[tname][i] = any(lv in DIM_LEVELS for lv in lvls)
                if tname == "trung_chau":
                    borrowed_any_dim_with_nhan[i] = any(lv in DIM_WITH_NHAN for lv in lvls)
        patterns[tv] = {
            "vcd_set": vcd_set,
            "vcd_count": len(vcd_set),
            "borrowed_pair": borrowed_pair,
            "borrowed_all_bright": borrowed_all_bright,
            "borrowed_any_dim": borrowed_any_dim,
            "borrowed_any_dim_with_nhan": borrowed_any_dim_with_nhan,
        }
    return patterns


def run_sweep() -> dict:
    t0 = time.perf_counter()
    tables = _load_brightness_tables()
    tv_patterns = _precompute_tu_vi_patterns(tables)

    # 60 Hoa Giáp (year_stem, year_branch)
    hoa_giap = [(STEMS[n % 10], BRANCHES[n % 12]) for n in range(60)]
    genders = ("nam", "nữ")

    total_charts = 0
    vcd_count_dist: Counter[int] = Counter()
    vcd_by_tv_pos: dict[str, dict] = {}
    for tv in range(12):
        pat = tv_patterns[tv]
        vcd_by_tv_pos[BRANCHES[tv]] = {
            "count": pat["vcd_count"],
            "palaces": [BRANCHES[i] for i in sorted(pat["vcd_set"])],
        }

    key_palace_vcd: Counter[str] = Counter()
    than_vcd = 0
    menh_than_both_vcd = 0
    menh_vcd_borrowed_pairs: Counter[str] = Counter()
    menh_vcd_brightness: dict[str, Counter[str]] = {t: Counter() for t in tables}
    tc_with_nhan_brightness: Counter[str] = Counter()

    # Tuần / Triệt / Tam Không
    tuan_triet_overlap_len: Counter[int] = Counter()
    triet_by_pair: Counter[str] = Counter()
    tuan_by_pair: Counter[str] = Counter()
    tuan_triet_same_years: list[str] = []
    menh_tuan = 0
    menh_triet = 0
    menh_tuan_and_triet = 0
    menh_vcd_tuan = 0
    menh_vcd_triet = 0
    menh_vcd_tuan_and_triet = 0
    menh_vcd_dia_khong = 0
    menh_vcd_thien_khong = 0
    menh_vcd_tam_khong_tt_dk = 0  # Mệnh VCD + Tuần + Triệt + Địa Không
    menh_vcd_tam_khong_tt_tk = 0  # Mệnh VCD + Tuần + Triệt + Thiên Không
    menh_vcd_tu_khong = 0         # Mệnh VCD + Tuần + Triệt + Địa Không + Thiên Không
    menh_any_khong_tuan_triet = 0 # Mệnh có ít nhất 1 trong (Tuần, Triệt)
    menh_vcd_any_khong_tuan_triet = 0

    # Sao Q3 algebraic invariants
    loc_ton_palaces: Counter[str] = Counter()
    giai_than_eq_phuong_cac = 0
    thien_nguyet_duc_dist4 = 0

    # Precompute menh/than/dia_khong for (m, h)
    mh_data = []
    for m in range(1, 13):
        for h in range(1, 13):
            dk, _ = dia_khong_kiep(h)
            mh_data.append((m, h, cung_menh_index(m, h), cung_than_index(m, h), dk))

    for ys, yb in hoa_giap:
        t_pair = tuan(ys, yb)
        tr_pair = triet(ys)
        t_set = frozenset(t_pair)
        tr_set = frozenset(tr_pair)
        ov = len(t_set & tr_set)
        tuan_triet_overlap_len[ov] += 1
        tuan_by_pair[f"{BRANCHES[t_pair[0]]}-{BRANCHES[t_pair[1]]}"] += 1
        triet_by_pair[f"{BRANCHES[tr_pair[0]]}-{BRANCHES[tr_pair[1]]}"] += 1
        if ov == 2:
            tuan_triet_same_years.append(f"{ys} {yb} ({BRANCHES[t_pair[0]]}-{BRANCHES[t_pair[1]]})")

        tk = thien_khong(yb)
        lt = loc_ton(ys)
        loc_ton_palaces[BRANCHES[lt]] += 1
        # Phượng Các = (10 - chi năm) % 12
        bi_y = BRANCHES.index(yb)
        if giai_than(yb) == (10 - bi_y) % 12:
            giai_than_eq_phuong_cac += 1
        if (thien_duc(yb) - nguyet_duc(yb)) % 12 == 4:
            thien_nguyet_duc_dist4 += 1

        # cuc_so only depends on (year_stem, menh_idx) -> cache 12 values
        cuc_by_menh = [cuc_so(ys, BRANCHES[mi]) for mi in range(12)]
        # tu_vi_position depends on (cuc, day) -> precompute for each menh_idx
        tv_by_menh_day = [[tu_vi_position(cuc_by_menh[mi], d) for d in range(1, 31)] for mi in range(12)]

        for _, _, menh_i, than_i, dk in mh_data:
            m_tuan = menh_i in t_set
            m_triet = menh_i in tr_set
            m_both = m_tuan and m_triet
            m_any = m_tuan or m_triet
            m_dk = menh_i == dk
            m_tk = menh_i == tk
            tv_list = tv_by_menh_day[menh_i]
            # Weight = 2 genders (none of these depend on gender)
            w = len(genders)
            for tv in tv_list:
                pat = tv_patterns[tv]
                vcd_set = pat["vcd_set"]
                vcd_count_dist[pat["vcd_count"]] += w
                total_charts += w

                if m_tuan:
                    menh_tuan += w
                if m_triet:
                    menh_triet += w
                if m_both:
                    menh_tuan_and_triet += w
                if m_any:
                    menh_any_khong_tuan_triet += w

                for pk, off in KEY_PALACES:
                    if (menh_i + off) % 12 in vcd_set:
                        key_palace_vcd[pk] += w
                t_vcd = than_i in vcd_set
                if t_vcd:
                    than_vcd += w

                if menh_i in vcd_set:
                    if t_vcd:
                        menh_than_both_vcd += w
                    menh_vcd_borrowed_pairs[pat["borrowed_pair"][menh_i]] += w
                    for tname in tables:
                        if pat["borrowed_all_bright"][tname][menh_i]:
                            menh_vcd_brightness[tname]["all_bright"] += w
                        elif pat["borrowed_any_dim"][tname][menh_i]:
                            menh_vcd_brightness[tname]["any_dim"] += w
                        else:
                            menh_vcd_brightness[tname]["mixed_or_binh"] += w
                    if pat["borrowed_all_bright"]["trung_chau"][menh_i]:
                        tc_with_nhan_brightness["all_bright"] += w
                    elif pat["borrowed_any_dim_with_nhan"][menh_i]:
                        tc_with_nhan_brightness["any_dim"] += w
                    else:
                        tc_with_nhan_brightness["mixed_or_binh"] += w
                    if m_tuan:
                        menh_vcd_tuan += w
                    if m_triet:
                        menh_vcd_triet += w
                    if m_both:
                        menh_vcd_tuan_and_triet += w
                    if m_any:
                        menh_vcd_any_khong_tuan_triet += w
                    if m_dk:
                        menh_vcd_dia_khong += w
                    if m_tk:
                        menh_vcd_thien_khong += w
                    if m_both and m_dk:
                        menh_vcd_tam_khong_tt_dk += w
                    if m_both and m_tk:
                        menh_vcd_tam_khong_tt_tk += w
                    if m_both and m_dk and m_tk:
                        menh_vcd_tu_khong += w

    # Cross-check live cast_la_so() across 120 stratified charts (all 60 Hoa Giáp × 2)
    cross_mismatches = 0
    cross_total = 0
    sample_inp_unmapped_sao_le: list[str] = []
    for idx, (ys, yb) in enumerate(hoa_giap):
        for g_idx, g in enumerate(genders):
            m = (idx % 12) + 1
            d = ((idx * 3 + g_idx * 7) % 30) + 1
            hb = BRANCHES[(idx * 5 + g_idx) % 12]
            c = cast_la_so(
                lunar_month=m, lunar_day=d, hour_branch=hb,
                year_stem=ys, year_branch=yb, gender=g,
            )
            menh_i = c["menh_index"]
            occ = set(c["chinh_tinh"].values())
            live_vcd = frozenset(i for i in range(12) if i not in occ)
            fast_pat = tv_patterns[c["chinh_tinh"]["Tử Vi"]]
            if live_vcd != fast_pat["vcd_set"]:
                cross_mismatches += 1
            if set(c["tuan"]) != set(tuan(ys, yb)):
                cross_mismatches += 1
            if set(c["triet"]) != set(triet(ys)):
                cross_mismatches += 1
            if c["sao_le"]["Thiên Không"] != thien_khong(yb):
                cross_mismatches += 1
            if c["sat_tinh"]["Lộc Tồn"] != loc_ton(ys):
                cross_mismatches += 1
            if c["sao_le"]["Giải Thần"] != c["sao_q2"]["Phượng Các"]:
                cross_mismatches += 1
            if idx == 0 and g_idx == 0:
                inp = build_la_so_input(c, g)
                mapped_slugs = {
                    s for vals in (inp.get("vong_sao_per_palace") or {}).values() for s in vals
                } | set((inp.get("sao_nho") or {}).keys())
                for sname in sorted(c["sao_le"].keys()):
                    slug = VONG_VI_TO_CANON.get(sname) or SAO_NHO_THEM.get(sname)
                    if not slug or slug not in mapped_slugs:
                        sample_inp_unmapped_sao_le.append(sname)
            cross_total += 1

    # Check whether the 5 unmapped sao_le names appear in match_rule or prose only
    unmapped_rule_audit: dict[str, dict[str, int]] = {}
    for sname, slug_guess in (
        ("Thiên La", "thien_la"),
        ("Địa Võng", "dia_vong"),
        ("Đẩu Quân", "dau_quan"),
        ("Địa Giải", "dia_giai"),
        ("Văn Tinh", "van_tinh"),
    ):
        in_match_rule = 0
        in_file = 0
        for p in sorted((ROOT / "data" / "tu_vi").rglob("*.json")):
            if "oracle_cards" in str(p):
                continue
            txt = p.read_text(encoding="utf-8", errors="ignore")
            if sname in txt or slug_guess in txt:
                in_file += 1
            try:
                raw = json.loads(txt)
            except json.JSONDecodeError:
                continue
            # Recursive search for match_rule dicts
            stack = [raw]
            found_mr = False
            while stack and not found_mr:
                node = stack.pop()
                if isinstance(node, dict):
                    mr = node.get("match_rule")
                    if mr is not None:
                        mr_s = json.dumps(mr, ensure_ascii=False)
                        if slug_guess in mr_s or sname in mr_s:
                            found_mr = True
                            break
                    stack.extend(node.values())
                elif isinstance(node, list):
                    stack.extend(node)
            if found_mr:
                in_match_rule += 1
        unmapped_rule_audit[sname] = {"files_mentioning": in_file, "files_in_match_rule": in_match_rule}

    def pct(x: int, denom: int = total_charts) -> float:
        return round(100.0 * x / denom, 4)

    elapsed = round(time.perf_counter() - t0, 2)
    return {
        "total_charts": total_charts,
        "elapsed_sec": elapsed,
        "cross_check": {"charts": cross_total, "mismatches": cross_mismatches},
        "vcd_count_per_chart": {str(k): {"count": v, "pct": pct(v)} for k, v in sorted(vcd_count_dist.items())},
        "vcd_by_tu_vi_pos": vcd_by_tv_pos,
        "key_palace_vcd": {k: {"count": v, "pct": pct(v)} for k, v in key_palace_vcd.items()},
        "than_vcd": {"count": than_vcd, "pct": pct(than_vcd)},
        "menh_than_both_vcd": {"count": menh_than_both_vcd, "pct": pct(menh_than_both_vcd)},
        "menh_vcd_borrowed_pairs": [
            {"pair": pair, "count": cnt, "pct_of_all": pct(cnt), "pct_of_menh_vcd": pct(cnt, key_palace_vcd["menh"])}
            for pair, cnt in menh_vcd_borrowed_pairs.most_common()
        ],
        "menh_vcd_borrowed_brightness": {
            tname: {
                bucket: {"count": cnt.get(bucket, 0), "pct_of_menh_vcd": pct(cnt.get(bucket, 0), key_palace_vcd["menh"])}
                for bucket in ("all_bright", "any_dim", "mixed_or_binh")
            }
            for tname, cnt in menh_vcd_brightness.items()
        },
        "trung_chau_if_nhan_is_dim": {
            bucket: {
                "count": tc_with_nhan_brightness.get(bucket, 0),
                "pct_of_menh_vcd": pct(tc_with_nhan_brightness.get(bucket, 0), key_palace_vcd["menh"]),
            }
            for bucket in ("all_bright", "any_dim", "mixed_or_binh")
        },
        "tuan_triet": {
            "overlap_len_over_60_years": {str(k): v for k, v in sorted(tuan_triet_overlap_len.items())},
            "tuan_by_pair_over_60_years": dict(sorted(tuan_by_pair.items())),
            "triet_by_pair_over_60_years": dict(sorted(triet_by_pair.items())),
            "tuat_hoi_ever_triet": triet_by_pair.get("Tuất-Hợi", 0) > 0,
            "tuan_triet_same_years": tuan_triet_same_years,
            "menh_tuan": {"count": menh_tuan, "pct": pct(menh_tuan)},
            "menh_triet": {"count": menh_triet, "pct": pct(menh_triet)},
            "menh_tuan_and_triet": {"count": menh_tuan_and_triet, "pct": pct(menh_tuan_and_triet)},
            "menh_tuan_or_triet": {"count": menh_any_khong_tuan_triet, "pct": pct(menh_any_khong_tuan_triet)},
        },
        "menh_vcd_khong_combinations": {
            "menh_vcd_tuan": {"count": menh_vcd_tuan, "pct_of_all": pct(menh_vcd_tuan), "pct_of_menh_vcd": pct(menh_vcd_tuan, key_palace_vcd["menh"])},
            "menh_vcd_triet": {"count": menh_vcd_triet, "pct_of_all": pct(menh_vcd_triet), "pct_of_menh_vcd": pct(menh_vcd_triet, key_palace_vcd["menh"])},
            "menh_vcd_tuan_and_triet": {"count": menh_vcd_tuan_and_triet, "pct_of_all": pct(menh_vcd_tuan_and_triet), "pct_of_menh_vcd": pct(menh_vcd_tuan_and_triet, key_palace_vcd["menh"])},
            "menh_vcd_tuan_or_triet": {"count": menh_vcd_any_khong_tuan_triet, "pct_of_all": pct(menh_vcd_any_khong_tuan_triet), "pct_of_menh_vcd": pct(menh_vcd_any_khong_tuan_triet, key_palace_vcd["menh"])},
            "menh_vcd_dia_khong": {"count": menh_vcd_dia_khong, "pct_of_all": pct(menh_vcd_dia_khong), "pct_of_menh_vcd": pct(menh_vcd_dia_khong, key_palace_vcd["menh"])},
            "menh_vcd_thien_khong": {"count": menh_vcd_thien_khong, "pct_of_all": pct(menh_vcd_thien_khong), "pct_of_menh_vcd": pct(menh_vcd_thien_khong, key_palace_vcd["menh"])},
            "menh_vcd_tam_khong_tuan_triet_dia_khong": {"count": menh_vcd_tam_khong_tt_dk, "pct_of_all": pct(menh_vcd_tam_khong_tt_dk), "pct_of_menh_vcd": pct(menh_vcd_tam_khong_tt_dk, key_palace_vcd["menh"])},
            "menh_vcd_tam_khong_tuan_triet_thien_khong": {"count": menh_vcd_tam_khong_tt_tk, "pct_of_all": pct(menh_vcd_tam_khong_tt_tk), "pct_of_menh_vcd": pct(menh_vcd_tam_khong_tt_tk, key_palace_vcd["menh"])},
            "menh_vcd_tu_khong": {"count": menh_vcd_tu_khong, "pct_of_all": pct(menh_vcd_tu_khong), "pct_of_menh_vcd": pct(menh_vcd_tu_khong, key_palace_vcd["menh"])},
        },
        "sao_q3_invariants": {
            "loc_ton_palaces_over_60_years": dict(sorted(loc_ton_palaces.items())),
            "loc_ton_forbidden_palaces": [b for b in BRANCHES if b not in loc_ton_palaces],
            "giai_than_eq_phuong_cac_years": giai_than_eq_phuong_cac,
            "thien_duc_minus_nguyet_duc_eq_4_years": thien_nguyet_duc_dist4,
            "unmapped_sao_le_in_la_so_input_builder": sample_inp_unmapped_sao_le,
            "unmapped_sao_le_rule_audit": unmapped_rule_audit,
        },
    }


def main() -> None:
    res = run_sweep()
    out_path = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-88-vcd-tuan-triet-518k.json"
    out_path.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

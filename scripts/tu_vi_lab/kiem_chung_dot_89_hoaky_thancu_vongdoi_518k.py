"""Đợt 89 — Vét cạn 518.400 lá số: Hóa Kỵ (hoa_ky.py × 3 bảng độ sáng), Thân cư & độ phủ wiki, và bẫy tỷ lệ nền vòng đời (vong_doi.py).

Lưu kết quả tại docs/nghien-cuu-tu-vi/so-lieu-dot-89-hoaky-thancu-vongdoi-518k.json.
Dùng --wiki-db nếu muốn kiểm chứng độ phủ wiki.sqlite3 ở chế độ chỉ-đọc (?mode=ro).
"""

from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from engine.bat_tu.compatibility import NAP_AM_MAP  # noqa: E402
from engine.tu_vi.an_sao import (  # noqa: E402
    TU_HOA_TABLE,
    cuc_so,
    cung_menh_index,
    cung_than_index,
    place_14_chinh_tinh,
    tu_vi_position,
)
from engine.tu_vi.hoa_ky import CHO_SANG, o_la_goc, o_van_han  # noqa: E402
from engine.tu_vi.mieu_vuong_ham import level_at as mvh_level_at  # noqa: E402
from engine.tu_vi.sao_q3 import BRANCHES, STEMS  # noqa: E402
from engine.tu_vi.than_cu import _PALACE_KEY  # noqa: E402
from engine.tu_vi.tu_hoa_phai import PHAI, bang_tu_hoa  # noqa: E402
from engine.tu_vi.vong_doi import tin_hieu_nam_xem  # noqa: E402

CHI_KEY = ["ty", "suu", "dan", "mao", "thin", "ti", "ngo", "mui", "than", "dau", "tuat", "hoi"]
CHI_KEY_TO_IDX = {k: i for i, k in enumerate(CHI_KEY)}
THAN_CU_NAMES = {0: "Mệnh", 2: "Phúc Đức", 4: "Quan Lộc", 6: "Thiên Di", 8: "Tài Bạch", 10: "Phu Thê"}
CUC_TO_HANH = {2: "Thủy", 3: "Mộc", 4: "Kim", 5: "Thổ", 6: "Hỏa"}


def _load_3_brightness_tables() -> dict[str, dict[tuple[str, int], str]]:
    base = ROOT / "data" / "tu_vi"
    tables: dict[str, dict[tuple[str, int], str]] = {}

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

    for label, fn in (("tan_bien", "do_sang_tan_bien.json"), ("trung_chau", "do_sang_trung_chau.json")):
        d = json.loads((base / fn).read_text(encoding="utf-8"))
        mp: dict[tuple[str, int], str] = {}
        for star, levels in d["theo_sao"].items():
            for level_name, branches in levels.items():
                for br in branches:
                    mp[(star, BRANCHES.index(br))] = level_name
        tables[label] = mp
    return tables


def _classify_hoa_ky_goc(star: str, branch_idx: int, nap_am_hanh: str, table: dict[tuple[str, int], str]) -> str:
    br = BRANCHES[branch_idx]
    if br in CHO_SANG.get(star, ()):
        return "nhe_cho_sang"
    lvl = table.get((star, branch_idx))
    if star in CHO_SANG and lvl in ("hãm", "ham"):
        return "nang_ham"
    if star == "Liêm Trinh" and br == "Hợi" and nap_am_hanh == "Thủy":
        return "nhe_liem_hoi_thuy"
    return "none"


def _hoa_ky_van_mieu(star: str, branch_idx: int, table: dict[tuple[str, int], str]) -> bool:
    return table.get((star, branch_idx)) in ("miếu", "mieu")


def _audit_dinh_tan_ky_in_20_books() -> dict:
    p = ROOT / "data" / "tu_dien_co_nguon" / "tu_hoa_theo_sach.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    theo_can = d.get("theo_can") or {}
    dinh_variants = theo_can.get("Đinh") or []
    tan_variants = theo_can.get("Tân") or []
    dinh_books = sum(len(v.get("sach") or []) for v in dinh_variants)
    tan_books = sum(len(v.get("sach") or []) for v in tan_variants)
    dinh_td = sum(len(v.get("sach") or []) for v in dinh_variants if (v.get("sao") or [None]*4)[3] == "Thiên Đồng")
    tan_cm = sum(len(v.get("sach") or []) for v in tan_variants if (v.get("sao") or [None]*4)[3] == "Cự Môn")
    return {
        "dinh_books": dinh_books,
        "tan_books": tan_books,
        "dinh_thien_dong_ky": dinh_td,
        "tan_cu_mon_ky": tan_cm,
    }


def _audit_than_cu_wiki(wiki_db: Path | None) -> dict:
    if wiki_db is None or not wiki_db.exists():
        return {"checked": False}
    conn = sqlite3.connect(f"file:{wiki_db}?mode=ro", uri=True)
    counts: dict[str, int] = {}
    for palace, key in _PALACE_KEY.items():
        row = conn.execute(
            "SELECT COUNT(*) FROM atomic_questions WHERE founder_verified = 1 AND question_text LIKE ?",
            (f"%{key}%",),
        ).fetchone()
        counts[palace] = int(row[0])
    conn.close()
    return {"checked": True, "founder_verified_eq_1_by_palace": counts}


def run_sweep(wiki_db: Path | None = None) -> dict:
    t0 = time.perf_counter()
    tables = _load_3_brightness_tables()

    # Verify engine mieu_vuong_ham matches do_sang_tan_bien.json on all 14 stars × 12 branches
    mvh_vs_tb_diff = 0
    for s in {star for star, _ in tables["tan_bien"]}:
        for bi, br in enumerate(BRANCHES):
            if mvh_level_at(s, br) != tables["tan_bien"].get((s, bi)):
                mvh_vs_tb_diff += 1

    # Precompute 14 chính tinh positions for each tv in 0..11
    chinh_by_tv = [place_14_chinh_tinh(tv) for tv in range(12)]
    mh_pairs = [(m, h, cung_menh_index(m, h), cung_than_index(m, h)) for m in range(1, 13) for h in range(1, 13)]
    hoa_giap = [(STEMS[n % 10], BRANCHES[n % 12]) for n in range(60)]

    total_charts = 0
    than_cu_counts: Counter[str] = Counter()
    than_cu_vcd_counts: Counter[str] = Counter()

    # o_la_goc across 518.400 charts (default TU_HOA_TABLE) × 3 brightness tables
    goc_by_table: dict[str, Counter[str]] = {t: Counter() for t in tables}
    goc_flip_tb_vs_tt = 0
    goc_flip_tb_vs_tc = 0
    goc_flip_details_tb_vs_tt: Counter[str] = Counter()
    cuc_eq_nap_am = 0
    liem_hoi_nap_am_thuy = 0
    liem_hoi_cuc_thuy = 0
    liem_hoi_both_thuy = 0

    # o_van_han: 518.400 charts × 10 year stems (mỗi lá số gặp 10 can lưu niên)
    van_mieu_by_table: dict[str, int] = {t: 0 for t in tables}
    van_mieu_total_slots = 0
    # Across all 5 Tứ Hóa schools: check if Kỵ differs for any stem
    ky_diff_across_schools: dict[str, dict[str, str]] = {}
    for st in STEMS:
        vals = {ph: bang_tu_hoa(ph)[st]["Kỵ"] for ph in PHAI}
        if len(set(vals.values())) > 1:
            ky_diff_across_schools[st] = vals

    # Cross-check live hoa_ky.o_la_goc and o_van_han (96 chính tinh + 24 Kỷ/Tân phụ tinh trả None)
    cross_mismatches = 0
    cross_total = 0
    cross_chinh = 0
    cross_phu_none = 0

    for ys, _yb in hoa_giap:
        ky_star = TU_HOA_TABLE[ys]["Kỵ"]
        nap_am_hanh = NAP_AM_MAP[(ys, _yb)].capitalize()
        cuc_by_menh = [cuc_so(ys, BRANCHES[mi]) for mi in range(12)]
        tv_by_menh_day = [[tu_vi_position(cuc_by_menh[mi], d) for d in range(1, 31)] for mi in range(12)]

        for _, _, menh_i, than_i in mh_pairs:
            than_pal_name = THAN_CU_NAMES[(than_i - menh_i) % 12]
            cuc = cuc_by_menh[menh_i]
            if CUC_TO_HANH[cuc] == nap_am_hanh:
                cuc_eq_nap_am += 60  # 30 days × 2 genders
            tv_list = tv_by_menh_day[menh_i]
            w = 2  # nam + nữ
            for d_i, tv in enumerate(tv_list, 1):
                total_charts += w
                chinh = chinh_by_tv[tv]
                than_cu_counts[than_pal_name] += w
                if than_i not in chinh.values():
                    than_cu_vcd_counts[than_pal_name] += w

                if ky_star in chinh:
                    bi = chinh[ky_star]
                    if ky_star == "Liêm Trinh" and BRANCHES[bi] == "Hợi":
                        if nap_am_hanh == "Thủy":
                            liem_hoi_nap_am_thuy += w
                        if CUC_TO_HANH[cuc] == "Thủy":
                            liem_hoi_cuc_thuy += w
                        if nap_am_hanh == "Thủy" and CUC_TO_HANH[cuc] == "Thủy":
                            liem_hoi_both_thuy += w
                    r_tb = _classify_hoa_ky_goc(ky_star, bi, nap_am_hanh, tables["tan_bien"])
                    r_tt = _classify_hoa_ky_goc(ky_star, bi, nap_am_hanh, tables["toan_thu_zh"])
                    r_tc = _classify_hoa_ky_goc(ky_star, bi, nap_am_hanh, tables["trung_chau"])
                    goc_by_table["tan_bien"][r_tb] += w
                    goc_by_table["toan_thu_zh"][r_tt] += w
                    goc_by_table["trung_chau"][r_tc] += w
                    if r_tb != r_tt:
                        goc_flip_tb_vs_tt += w
                        goc_flip_details_tb_vs_tt[f"{ky_star}@{BRANCHES[bi]}: TB={r_tb} vs TT={r_tt}"] += w
                    if r_tb != r_tc:
                        goc_flip_tb_vs_tc += w
                else:
                    # Văn Xương / Văn Khúc (not in CHO_SANG or Liêm Trinh)
                    for tname in tables:
                        goc_by_table[tname]["none"] += w

                # o_van_han across 10 stems (only default table)
                for st in STEMS:
                    v_ky = TU_HOA_TABLE[st]["Kỵ"]
                    van_mieu_total_slots += w
                    if v_ky in chinh:
                        vbi = chinh[v_ky]
                        for tname, tmap in tables.items():
                            if _hoa_ky_van_mieu(v_ky, vbi, tmap):
                                van_mieu_by_table[tname] += w

                # Live cross-check (day=1, menh=than=Dần -> 2 pairs × 60 Hoa Giáp = 120 samples)
                if d_i == 1 and menh_i == cung_menh_index(1, 1) and than_i == cung_than_index(1, 1):
                    if ky_star in chinh:
                        bi = chinh[ky_star]
                        live_g = o_la_goc(ky_star, BRANCHES[bi], nap_am_hanh)
                        fast_g = _classify_hoa_ky_goc(ky_star, bi, nap_am_hanh, tables["tan_bien"])
                        expected_nhe = True if fast_g.startswith("nhe") else (False if fast_g == "nang_ham" else None)
                        actual_nhe = live_g["nhe"] if live_g else None
                        if actual_nhe != expected_nhe:
                            cross_mismatches += 1
                        live_v = o_van_han(ky_star, BRANCHES[bi]) is not None
                        if live_v != _hoa_ky_van_mieu(ky_star, bi, tables["tan_bien"]):
                            cross_mismatches += 1
                        cross_chinh += 1
                    else:
                        if o_la_goc(ky_star, "Tý", nap_am_hanh) is not None or o_van_han(ky_star, "Tý") is not None:
                            cross_mismatches += 1
                        cross_phu_none += 1
                    cross_total += 1

    # Part 3: vong_doi.tin_hieu_nam_xem exact cycle (birth_year 1960..1995 = 36 years × target_year 2027..2062 = 36 years)
    # Exact joint period of (chi_sinh mod 12, chi_xem mod 12, tuoi_mu mod 9) = lcm(12, 9) = 36!
    vd_stats: dict[str, dict] = {}
    for g_label, g_code in (("nam", "M"), ("nu", "F")):
        total_pairs = 0
        any_luu_y = 0
        both_hop_and_tam_tai = 0
        by_type: Counter[str] = Counter()
        count_luu_y_hist: Counter[int] = Counter()
        for birth_y in range(1960, 1996):  # 36 năm sinh
            yb = BRANCHES[(birth_y - 4) % 12]
            for view_y in range(2027, 2063):  # 36 năm xem
                tuoi_mu = view_y - birth_y + 1
                sigs = tin_hieu_nam_xem(yb, view_y, tuoi_mu, g_code)
                total_pairs += 1
                types = {s["loai"] for s in sigs}
                for tp in types:
                    by_type[tp] += 1
                n_ly = sum(1 for s in sigs if s["sac_thai"] == "luu_y")
                count_luu_y_hist[n_ly] += 1
                if n_ly >= 1:
                    any_luu_y += 1
                if "hop_thai_tue" in types and "tam_tai" in types:
                    both_hop_and_tam_tai += 1
        vd_stats[g_label] = {
            "total_year_pairs": total_pairs,
            "any_luu_y": {"count": any_luu_y, "pct": round(100.0 * any_luu_y / total_pairs, 4)},
            "both_hop_and_tam_tai": {"count": both_hop_and_tam_tai, "pct": round(100.0 * both_hop_and_tam_tai / total_pairs, 4)},
            "luu_y_count_hist": {str(k): {"count": v, "pct": round(100.0 * v / total_pairs, 4)} for k, v in sorted(count_luu_y_hist.items())},
            "by_signal": {k: {"count": v, "pct": round(100.0 * v / total_pairs, 4)} for k, v in sorted(by_type.items())},
        }

    def pct(x: int, denom: int = total_charts) -> float:
        return round(100.0 * x / denom, 4)

    elapsed = round(time.perf_counter() - t0, 2)
    return {
        "total_charts": total_charts,
        "elapsed_sec": elapsed,
        "mvh_vs_tan_bien_diff": mvh_vs_tb_diff,
        "cross_check": {
            "charts": cross_total,
            "chinh_tinh": cross_chinh,
            "phu_tinh_none": cross_phu_none,
            "mismatches": cross_mismatches,
        },
        "cuc_eq_nap_am": {"count": cuc_eq_nap_am, "pct": pct(cuc_eq_nap_am)},
        "hoa_ky": {
            "liem_trinh_hoi_thuy_comparison": {
                "nap_am_thuy": {"count": liem_hoi_nap_am_thuy, "pct": pct(liem_hoi_nap_am_thuy)},
                "cuc_thuy": {"count": liem_hoi_cuc_thuy, "pct": pct(liem_hoi_cuc_thuy)},
                "both_thuy": {"count": liem_hoi_both_thuy, "pct": pct(liem_hoi_both_thuy)},
            },
            "o_la_goc_by_table": {
                tname: {
                    k: {"count": cnt.get(k, 0), "pct": pct(cnt.get(k, 0))}
                    for k in ("nhe_cho_sang", "nang_ham", "nhe_liem_hoi_thuy", "none")
                }
                for tname, cnt in goc_by_table.items()
            },
            "o_la_goc_flip_tan_bien_vs_toan_thu": {
                "count": goc_flip_tb_vs_tt,
                "pct": pct(goc_flip_tb_vs_tt),
                "details": dict(goc_flip_details_tb_vs_tt.most_common()),
            },
            "o_la_goc_flip_tan_bien_vs_trung_chau": {
                "count": goc_flip_tb_vs_tc,
                "pct": pct(goc_flip_tb_vs_tc),
            },
            "o_van_han_mieu_slots": {
                "total_slots": van_mieu_total_slots,
                "by_table": {
                    tname: {"count": cnt, "pct": round(100.0 * cnt / van_mieu_total_slots, 4)}
                    for tname, cnt in van_mieu_by_table.items()
                },
            },
            "ky_diff_across_5_schools": ky_diff_across_schools,
            "dinh_tan_ky_in_books": _audit_dinh_tan_ky_in_20_books(),
        },
        "than_cu": {
            "counts": {k: {"count": v, "pct": pct(v)} for k, v in sorted(than_cu_counts.items())},
            "vcd_when_than_cu": {
                k: {"count": v, "pct_of_palace": round(100.0 * v / than_cu_counts[k], 4)}
                for k, v in sorted(than_cu_vcd_counts.items())
            },
            "wiki_coverage": _audit_than_cu_wiki(wiki_db),
        },
        "vong_doi_36x36_exact": vd_stats,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--wiki-db", type=Path, default=None)
    args = ap.parse_args()
    res = run_sweep(wiki_db=args.wiki_db)
    out = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-89-hoaky-thancu-vongdoi-518k.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

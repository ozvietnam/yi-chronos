"""Kiểm chứng Đợt 153 (Chuyên khảo 65):
Đo vét cạn chính xác trên 518.400 lá số (12 tháng × 30 ngày × 12 giờ × 60 hoa giáp × 2 giới)
cho 2 mô-đun tâm lý/tình duyên:
1. engine/tu_vi/duyen.py:
   - Tỷ lệ nền của `duyen_ca_nhan()`: `diem_dao_hoa >= 1`, `co_than/qua_tu`, `ban_doi_manh`,
     `vcd`, `hoa_ky` tại Phu Thê, và `xu_huong == "muộn / kén chọn"`.
   - Kiểm chứng định lý chu kỳ 12 năm của `dao_hoa_van()` (mỗi người luôn nhận bao nhiêu "năm có duyên" / 12 năm).
   - Kiểm tra nhãn sao `dao_hoa` trong `DAO_HOA_TINH` có thực sự xuất hiện trong `build_la_so_input` không.
2. engine/tu_vi/thai_do_so_phan.py:
   - Phân phối 3 trục `dinh_bien`, `thu_tac`, `noi_ngoai` và 6 cực trội (`dominant`) trên toàn bộ 518.400 lá số.
3. Kiểm kê tĩnh `luat_van.py` & `loi_han.py` (`luat_van_han.json`, `ham_so_han.json`).

Chạy:
  PYTHONPATH=. .venv/bin/python3 scripts/tu_vi_lab/kiem_chung_dot_153.py
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi.an_sao import BRANCHES_TVI as BRANCHES  # noqa: E402
from engine.tu_vi.an_sao import STEMS_TVI as STEMS  # noqa: E402
from engine.tu_vi.an_sao import cast_la_so, cuc_so  # noqa: E402
from engine.tu_vi.duyen import CO_QUA, DAO_HOA_TINH, dao_hoa_van  # noqa: E402
from engine.tu_vi.la_so_input_builder import (  # noqa: E402
    CHI_VI_TO_CANON,
    PHU_SAT_VI_TO_CANON,
    STAR_VI_TO_CANON,
    VONG_VI_TO_CANON,
    build_la_so_input,
)
from engine.tu_vi.thai_do_so_phan import _AXES, _DEFAULT_W, PALACE_WEIGHT, STARS  # noqa: E402

OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-153-duyen-thai-do.json"
SIXTY_YEARS = [(STEMS[i % 10], BRANCHES[i % 12]) for i in range(60)]
FN_ORDER = (
    "menh", "huynh_de", "phu_the", "tu_tuc", "tai_bach", "tat_ach",
    "thien_di", "no_boc", "quan_loc", "dien_trach", "phuc_duc", "phu_mau",
)
STRONG_SET = {"tu_vi", "that_sat", "pha_quan", "tham_lang", "vu_khuc"}
MUON_SET = {"tu_vi", "that_sat", "pha_quan"}


def audit_duyen_and_thai_do() -> dict:
    # Kiểm chứng các sao trong DAO_HOA_TINH có xuất hiện trong build_la_so_input
    sample_la = cast_la_so(lunar_month=5, lunar_day=15, hour_branch="Ngọ", year_stem="Giáp", year_branch="Tý", gender="nam")
    sample_inp = build_la_so_input(sample_la, "nam")
    all_emitted = set()
    for src in ("chinh_tinh_per_palace", "phu_tinh_per_palace", "vong_sao_per_palace"):
        for stars in (sample_inp.get(src) or {}).values():
            all_emitted.update(stars)
    all_emitted.update((sample_inp.get("sao_nho") or {}).keys())

    # Precompute 14 chính tinh theo (cuc, day)
    cuc_rep: dict[int, tuple[str, str]] = {}
    for ys, yb in SIXTY_YEARS:
        cuc_rep.setdefault(cuc_so(ys, "Dần"), (ys, yb))
    chinh_by_cuc_day: dict[tuple[int, int], dict[int, list[str]]] = {}
    for c_num, (ys0, yb0) in cuc_rep.items():
        for d in range(1, 31):
            la0 = cast_la_so(lunar_month=1, lunar_day=d, hour_branch="Tý", year_stem=ys0, year_branch=yb0, gender="nam")
            by_b: dict[int, list[str]] = {i: [] for i in range(12)}
            for svi, idx in la0["chinh_tinh"].items():
                by_b[idx % 12].append(STAR_VI_TO_CANON[svi])
            chinh_by_cuc_day[(c_num, d)] = by_b

    chi_order = list(CHI_VI_TO_CANON.values())
    chi_to_idx = {c: i for i, c in enumerate(chi_order)}

    # Đếm chính xác dao_hoa/co_qua theo (year_branch, month) cho 12×12 (bao phủ cả Thiên Diêu phụ thuộc tháng)
    ym_dh_cq: dict[tuple[str, int], dict[int, tuple[set[str], set[str]]]] = {}
    for yb_idx, yb in enumerate(BRANCHES):
        ys_rep = "Giáp" if yb_idx % 2 == 0 else "Ất"
        for m in range(1, 13):
            la_ym = cast_la_so(lunar_month=m, lunar_day=1, hour_branch="Tý", year_stem=ys_rep, year_branch=yb, gender="nam")
            inp_ym = build_la_so_input(la_ym, "nam")
            pal_map: dict[int, tuple[set[str], set[str]]] = {i: (set(), set()) for i in range(12)}
            for src in ("phu_tinh_per_palace", "vong_sao_per_palace"):
                for chi_c, stars in (inp_ym.get(src) or {}).items():
                    if chi_c not in chi_to_idx:
                        continue
                    idx = chi_to_idx[chi_c]
                    for s in stars:
                        if s in DAO_HOA_TINH:
                            pal_map[idx][0].add(s)
                        if s in CO_QUA:
                            pal_map[idx][1].add(s)
            ym_dh_cq[(yb, m)] = pal_map

    # Xác nhận bất biến theo hour_branch/day/year_stem cho DAO_HOA_TINH & CO_QUA
    la_alt = cast_la_so(lunar_month=5, lunar_day=23, hour_branch="Dậu", year_stem="Nhâm", year_branch="Thân", gender="nữ")
    inp_alt = build_la_so_input(la_alt, "nữ")
    for src in ("phu_tinh_per_palace", "vong_sao_per_palace"):
        for chi_c, stars in (inp_alt.get(src) or {}).items():
            if chi_c not in chi_to_idx:
                continue
            idx = chi_to_idx[chi_c]
            expected_dh, expected_cq = ym_dh_cq[("Thân", 5)][idx]
            for s in stars:
                if s in DAO_HOA_TINH:
                    assert s in expected_dh, f"DAO_HOA thay đổi theo giờ/ngày/can: {s}"
                if s in CO_QUA:
                    assert s in expected_cq, f"CO_QUA thay đổi theo giờ/ngày/can: {s}"

    # Precompute Hóa Kỵ sao canonical theo year_stem (10 can)
    all_vi_canon = {**STAR_VI_TO_CANON, **PHU_SAT_VI_TO_CANON, **VONG_VI_TO_CANON}
    ky_star_by_stem: dict[str, tuple[str, bool]] = {}
    for ys_idx, ys in enumerate(STEMS):
        yb_rep = "Tý" if ys_idx % 2 == 0 else "Sửu"
        la_s = cast_la_so(lunar_month=1, lunar_day=1, hour_branch="Tý", year_stem=ys, year_branch=yb_rep, gender="nam")
        ky_vi = la_s["tu_hoa"]["Kỵ"]
        ky_star_by_stem[ys] = (all_vi_canon[ky_vi], ky_vi in STAR_VI_TO_CANON)

    # Precompute vị trí của 4 phụ tinh có thể mang Hóa Kỵ (Văn Xương, Văn Khúc) theo (m, h_idx)
    mh_phu_idx: dict[tuple[int, int], dict[str, int]] = {}
    for m in range(1, 13):
        for h_idx, h_br in enumerate(BRANCHES):
            la_mh = cast_la_so(lunar_month=m, lunar_day=1, hour_branch=h_br, year_stem="Giáp", year_branch="Tý", gender="nam")
            mh_phu_idx[(m, h_idx)] = {all_vi_canon[k]: v % 12 for k, v in la_mh["phu_tinh"].items() if k in all_vi_canon}

    # Precompute vector tổng cho thai_do_so_phan (theo (m, h_idx, cuc, d))
    # Lưu ý: trọng số mỗi cung = PALACE_WEIGHT.get(fn, _DEFAULT_W), riêng 'than' cũng có trọng số 2.0 (tách riêng trong build_la_so_input? Không, chinh_tinh_per_palace chỉ key theo chi, 'than' chỉ áp dụng nếu truyền fn_to_chi!)
    # Kiểm xem thai_do_so_phan nhận key fn hay key chi!
    # Theo docstring: cung_key gồm 'menh', 'than', 'quan_loc'...; tính đúng theo 12 cung chức năng (chỉ `menh`..`phu_mau`!)
    duyen_counts = Counter()
    dh_count_dist = Counter()
    td_dom_counts = Counter()
    td_pos_counts = Counter()
    td_sums = Counter()
    total = 0

    for m in range(1, 13):
        for h_idx in range(12):
            menh_i = (2 + (m - 1) - h_idx) % 12
            pt_i = (menh_i - 2) % 12
            # Mapping branch -> palace weight (fn_key)
            w_by_b = [PALACE_WEIGHT.get(FN_ORDER[(menh_i - b) % 12], _DEFAULT_W) for b in range(12)]
            # Đếm số sao DAO_HOA / CO_QUA quanh Mệnh & Phu Thê
            for ys, yb in SIXTY_YEARS:
                pal_ym = ym_dh_cq[(yb, m)]
                dh_set = pal_ym[menh_i][0] | pal_ym[pt_i][0]
                cq_flag = bool(pal_ym[menh_i][1] | pal_ym[pt_i][1])
                c_num = cuc_so(ys, BRANCHES[menh_i])
                ky_c, ky_is_chinh = ky_star_by_stem[ys]
                ky_phu_i = None if ky_is_chinh else mh_phu_idx[(m, h_idx)].get(ky_c)
                for d in range(1, 31):
                    by_b = chinh_by_cuc_day[(c_num, d)]
                    pt_stars = by_b[pt_i]
                    is_vcd = not pt_stars
                    is_strong = any(s in STRONG_SET for s in pt_stars)
                    is_muon = cq_flag or any(s in MUON_SET for s in pt_stars) or is_vcd
                    if ky_is_chinh:
                        ky_at_pt = ky_c in pt_stars
                    else:
                        ky_at_pt = ky_phu_i == pt_i

                    # thai_do_so_phan (trọng số fn 12 cung chức năng, brightness=1.0, total_w tính đúng theo từng sao)
                    acc = {ax: 0.0 for ax in _AXES}
                    tw = 0.0
                    for b in range(12):
                        pw = w_by_b[b]
                        for s in by_b[b]:
                            vec = STARS[s]
                            for ax in _AXES:
                                acc[ax] += vec[ax] * pw
                            tw += pw
                    prof = {ax: round(acc[ax] / tw, 4) for ax in _AXES}
                    ax_max = max(_AXES, key=lambda a: abs(prof[a]))
                    pol = "+" if prof[ax_max] >= 0 else "-"

                    w = 2
                    total += w
                    dh_count_dist[len(dh_set)] += w
                    if dh_set:
                        duyen_counts["dao_hoa_ge_1"] += w
                    if cq_flag:
                        duyen_counts["co_than_qua_tu"] += w
                    if is_strong:
                        duyen_counts["ban_doi_manh"] += w
                    if is_vcd:
                        duyen_counts["phu_the_vcd"] += w
                    if ky_at_pt:
                        duyen_counts["hoa_ky_phu_the"] += w
                    if is_muon:
                        duyen_counts["xu_huong_muon_ken_chon"] += w
                    else:
                        duyen_counts["xu_huong_thuan_de_co_duyen"] += w

                    td_dom_counts[f"{ax_max}:{pol}"] += w
                    for ax in _AXES:
                        td_sums[ax] += prof[ax] * w
                        if prof[ax] > 0:
                            td_pos_counts[ax] += w

    # Kiểm chứng định lý chu kỳ 12 năm dao_hoa_van trên cả 12 vị trí Mệnh
    dhv_counts = Counter()
    for m_idx in range(12):
        pt_idx = (m_idx - 2) % 12
        fake_ls = {
            "menh_palace": list(CHI_VI_TO_CANON.values())[m_idx],
            "fn_to_chi": {"phu_the": list(CHI_VI_TO_CANON.values())[pt_idx]},
        }
        dhv_counts[len(dao_hoa_van(fake_ls, 1990, 2026, n_nam=12)["nam_co_duyen"])] += 1

    # Kiểm kê tĩnh luat_van_han.json & ham_so_han.json
    lv_data = json.loads((ROOT / "data/tu_vi/luat_van_han.json").read_text(encoding="utf-8"))
    hs_data = json.loads((ROOT / "data/tu_vi/ham_so_han.json").read_text(encoding="utf-8"))
    lv_rows = lv_data.get("y", [])
    hs_rows = hs_data.get("y", [])

    return {
        "total_charts": total,
        "duyen": {
            "dao_hoa_tinh_unreachable": sorted(DAO_HOA_TINH - all_emitted),
            "dao_hoa_tinh_reachable": sorted(DAO_HOA_TINH & all_emitted),
            "rates": {
                k: {"count": v, "pct": round(100.0 * v / total, 4)}
                for k, v in sorted(duyen_counts.items())
            },
            "dao_hoa_count_dist": {str(k): dh_count_dist[k] for k in sorted(dh_count_dist)},
            "dao_hoa_van_hits_per_12y_across_12_menh": {str(k): v for k, v in sorted(dhv_counts.items())},
        },
        "thai_do_so_phan": {
            "total_weight_note": "Tổng trọng số tính theo từng sao (14 chính tinh × trọng số cung chứa sao); 12 cung chức năng không gồm khóa 'than'.",
            "axes_mean": {ax: round(td_sums[ax] / total, 4) for ax in _AXES},
            "axes_positive_pct": {ax: round(100.0 * td_pos_counts[ax] / total, 4) for ax in _AXES},
            "dominant_poles": {
                k: {"count": v, "pct": round(100.0 * v / total, 4)}
                for k, v in sorted(td_dom_counts.items())
            },
        },
        "luat_van_and_loi_han": {
            "luat_van_han_total": len(lv_rows),
            "luat_van_han_nang_dist": dict(Counter(r.get("nang", "") for r in lv_rows)),
            "ham_so_han_total": len(hs_rows),
            "ham_so_han_nang_dist": dict(Counter(r.get("nang", "") for r in hs_rows)),
        },
    }


def main() -> None:
    report = audit_duyen_and_thai_do()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"WROTE {OUT_JSON}")
    print("DUYEN unreachable:", report["duyen"]["dao_hoa_tinh_unreachable"])
    print("DUYEN rates:", report["duyen"]["rates"])
    print("DUYEN dh_dist:", report["duyen"]["dao_hoa_count_dist"])
    print("DUYEN dao_hoa_van / 12y:", report["duyen"]["dao_hoa_van_hits_per_12y_across_12_menh"])
    print("THAI_DO:", report["thai_do_so_phan"])
    print("LUAT_VAN/LOI_HAN:", report["luat_van_and_loi_han"])


if __name__ == "__main__":
    main()

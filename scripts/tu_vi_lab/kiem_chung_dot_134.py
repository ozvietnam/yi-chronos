"""Đợt 134 — Chuyên khảo 59: Định lý tách chẵn–lẻ Toàn Không (dang_son_truc.py) & số đo nền 3 mô-đun gia đình.

Kiểm chứng vét cạn (không lấy mẫu):
1. `engine/tu_vi/dang_son_truc.py`: 8 công thức đóng mod 12 trên 144 cặp (tháng, giờ) và ma trận
   phương vị TPTC trên 1.728 tổ hợp (tháng, giờ, cung đích) — tương đương toàn bộ 518.400 lá số.
2. `engine/tu_vi/phu_the_signals.py`: 17.280 lá số thật (m=1..12, d=15, 60 hoa giáp × 12 giờ × 2 giới).
3. `engine/tu_vi/tu_tuc_reader.py`: 17.280 lá số thật (đối chiếu thiên lệch 7 sao Nam Đẩu vs 6 sao Bắc Đẩu).
4. `engine/tu_vi/gia_dao.py`: chu kỳ 12 năm và cửa sổ 10 năm của `nam_sinh_con` trên 144 cặp (tháng, giờ).
"""

from __future__ import annotations

import collections
import json
from pathlib import Path

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.dang_son_truc import _chieu, build_dang_son_truc
from engine.tu_vi.gia_dao import nam_sinh_con
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.phu_the_signals import read_phu_the_signals
from engine.tu_vi.tu_tuc_reader import BAC_DAU, NAM_DAU, read_tu_tuc

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-134.json"
STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]


def _audit_dang_son_truc() -> dict:
    formulas_ok: dict[str, int] = collections.Counter()
    matrix = [[0] * 5 for _ in range(5)]
    states: dict[str, int] = collections.Counter()
    both_month = 0
    both_hour = 0
    max_sum = 0
    tro_ge3_nonzero_hoai = 0
    hoai_ge3_nonzero_tro = 0

    for m in range(1, 13):
        for h_i, hb in enumerate(BRANCHES):
            ls = cast_la_so(
                lunar_month=m, lunar_day=15, hour_branch=hb,
                year_stem="Giáp", year_branch="Tý", gender="nam",
            )
            p = ls["phu_tinh"]
            sl = ls["sao_le"]
            sq = ls["sao_q2"]
            sat = ls["sat_tinh"]
            ta, huu = p["Tả Phù"], p["Hữu Bật"]
            xu, kh = p["Văn Xương"], p["Văn Khúc"]
            hi, ri = sl["Thiên Hình"], sq["Thiên Diêu"]
            dk, dkp = sat["Địa Không"], sat["Địa Kiếp"]

            checks = {
                "ta_eq_3_plus_m": ta == (3 + m) % 12,
                "huu_eq_11_minus_m": huu == (11 - m) % 12,
                "xu_eq_10_minus_h": xu == (10 - h_i) % 12,
                "kh_eq_4_plus_h": kh == (4 + h_i) % 12,
                "hi_eq_8_plus_m": hi == (8 + m) % 12,
                "ri_eq_m": ri == (m % 12),
                "dk_eq_11_minus_h": dk == (11 - h_i) % 12,
                "dkp_eq_11_plus_h": dkp == (11 + h_i) % 12,
                "hi_minus_ri_eq_8": (hi - ri) % 12 == 8,
                "dk_minus_xu_eq_1": (dk - xu) % 12 == 1,
                "dkp_minus_kh_eq_7": (dkp - kh) % 12 == 7,
                "ta_huu_same_parity": (ta % 2) == (huu % 2) == ((m + 1) % 2),
                "hi_ri_same_parity": (hi % 2) == (ri % 2) == (m % 2),
                "xu_kh_same_parity": (xu % 2) == (kh % 2) == (h_i % 2),
                "dk_dkp_same_parity": (dk % 2) == (dkp % 2) == ((h_i + 1) % 2),
            }
            for k, ok in checks.items():
                if ok:
                    formulas_ok[k] += 1

            for t in range(12):
                m_tro = any(_chieu(s, t) != "không tới" for s in (ta, huu))
                m_hoai = any(_chieu(s, t) != "không tới" for s in (hi, ri))
                h_tro = any(_chieu(s, t) != "không tới" for s in (xu, kh))
                h_hoai = any(_chieu(s, t) != "không tới" for s in (dk, dkp))
                if m_tro and m_hoai:
                    both_month += 1
                if h_tro and h_hoai:
                    both_hour += 1

                nt = sum(1 for s in (ta, huu, xu, kh) if _chieu(s, t) != "không tới")
                nh = sum(1 for s in (hi, ri, dk, dkp) if _chieu(s, t) != "không tới")
                matrix[nt][nh] += 1
                max_sum = max(max_sum, nt + nh)
                if nt >= 3 and nh > 0:
                    tro_ge3_nonzero_hoai += 1
                if nh >= 3 and nt > 0:
                    hoai_ge3_nonzero_tro += 1

                view = build_dang_son_truc(ls, target_palace_index=t)
                states[view["can_bang"]["the"]] += 1

    tro_margin = [sum(matrix[i]) for i in range(5)]
    hoai_margin = [sum(matrix[i][j] for i in range(5)) for j in range(5)]
    return {
        "n_month_hour": 144,
        "n_month_hour_target": 1728,
        "formulas_ok_of_144": dict(sorted(formulas_ok.items())),
        "both_month_tro_and_hoai_tptc": both_month,
        "both_hour_tro_and_hoai_tptc": both_hour,
        "max_tro_plus_hoai_tptc": max_sum,
        "tro_ge3_with_nonzero_hoai": tro_ge3_nonzero_hoai,
        "hoai_ge3_with_nonzero_tro": hoai_ge3_nonzero_tro,
        "matrix_tro_rows_hoai_cols": matrix,
        "tro_counts": {str(i): tro_margin[i] for i in range(5)},
        "hoai_counts": {str(j): hoai_margin[j] for j in range(5)},
        "tro_eq_hoai": sum(matrix[i][i] for i in range(5)),
        "axis_states": dict(sorted(states.items())),
    }


def _audit_three_family_modules() -> dict:
    dh_muc: dict[str, int] = collections.Counter()
    dh_snake = 0
    dt_muc: dict[str, int] = collections.Counter()
    dx_on = 0
    dx_breakdown: dict[str, int] = collections.Counter()
    tt_gt: dict[str, int] = collections.Counter()
    tt_sc: dict[str, int] = collections.Counter()
    tt_phuc = 0
    gd12: dict[str, int] = collections.Counter()
    gd10: dict[str, int] = collections.Counter()
    n = 0

    for m in range(1, 13):
        for i in range(60):
            ys, yb = STEMS[i % 10], BRANCHES[i % 12]
            for hb in BRANCHES:
                for g in ("nam", "nữ"):
                    ls = cast_la_so(
                        lunar_month=m, lunar_day=15, hour_branch=hb,
                        year_stem=ys, year_branch=yb, gender=g,
                    )
                    lsi = build_la_so_input(ls, g, birth_year=1984 + i, now_year=2026)

                    ps = read_phu_the_signals(lsi)
                    if ps["dao_hoa_field"]:
                        dh_muc[ps["dao_hoa_field"]["muc"]] += 1
                        if any("_" in s for s in ps["dao_hoa_field"]["sao"]):
                            dh_snake += 1
                    dt_muc[ps["doc_than_risk"]["muc"]] += 1
                    if ps["duyen_xa"]:
                        dx_on += 1
                        dx_breakdown[" + ".join(ps["duyen_xa"]["dau_hieu"])] += 1

                    tt = read_tu_tuc(lsi)
                    tt_gt[tt["gioi_tinh_con"]["xu_huong"]] += 1
                    tt_sc[tt["so_con"]["xu_huong"]] += 1
                    if tt["phuc_con"]["co"]:
                        tt_phuc += 1

                    if g == "nam" and i == 0:
                        r12 = nam_sinh_con(lsi, 1984, 2024, n_nam=12)
                        r10 = nam_sinh_con(lsi, 1984, 2024, n_nam=10)
                        gd12[str(len(r12["nam"]))] += 1
                        gd10[str(len(r10["nam"]))] += 1
                    n += 1

    boy = tt_gt["hơi thiên con trai"]
    girl = tt_gt["hơi thiên con gái"]
    return {
        "n_charts": n,
        "phu_the_signals": {
            "dao_hoa_field_total": sum(dh_muc.values()),
            "dao_hoa_field_pct": round(100.0 * sum(dh_muc.values()) / n, 4),
            "dao_hoa_field_by_level": dict(sorted(dh_muc.items())),
            "dao_hoa_raw_snake_case_leaks": dh_snake,
            "doc_than_risk_by_level": dict(sorted(dt_muc.items())),
            "duyen_xa_total": dx_on,
            "duyen_xa_pct": round(100.0 * dx_on / n, 4),
            "duyen_xa_breakdown": dict(sorted(dx_breakdown.items())),
        },
        "tu_tuc_reader": {
            "nam_dau_star_count": len(NAM_DAU),
            "bac_dau_star_count": len(BAC_DAU),
            "gioi_tinh_con_counts": dict(sorted(tt_gt.items())),
            "boy_to_girl_ratio": round(boy / girl, 4),
            "so_con_counts": dict(sorted(tt_sc.items())),
            "phuc_con_count": tt_phuc,
            "phuc_con_pct": round(100.0 * tt_phuc / n, 4),
        },
        "gia_dao_nam_sinh_con": {
            "n_month_hour": 144,
            "hits_per_12_years": dict(sorted(gd12.items())),
            "hits_per_10_years": dict(sorted(gd10.items())),
        },
    }


def main() -> None:
    report = {
        "batch": "dot_134",
        "monograph": "59-DINH-LY-TACH-CHAN-LE-TOAN-KHONG-VA-SO-DO-3-MO-DUN-GIA-DINH.md",
        "dang_son_truc_theorem": _audit_dang_son_truc(),
        "family_modules_17280": _audit_three_family_modules(),
    }
    OUT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON}")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

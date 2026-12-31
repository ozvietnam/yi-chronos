"""Kiểm chứng Đợt 182 (Chuyên khảo 78):
1. `cung_sau.py`: `PHUC` (`14`), `NO` (`14`), `SAT` (`6`), `0` cụm tự hại, độ phủ `144/144`
   (`12` tháng × `12` giờ, Giáp Tý, `day=15`, `nam`).
2. `ngu_uan.py`: `UAN_KEYS` (`5` tầng Ngũ Uẩn), kiểm cờ `"Iron Rule"` trong docstring, và trạng
   thái tệp dữ liệu ngoài `tuvibonba_ngu_uan.json`.
3. Toàn bộ `8` mô-đun trong `engine/tu_vi/paradigm/`:
   - `trang_sinh.py`: `100` tổ hợp (`5` Cục × `10` can × `2` giới) đều song ánh `12/12`.
   - `bac_tuoi.py`: `60` Hoa Giáp chia đều `12:12:12:12:12` vào `5` bậc tuổi.
   - `tam_hop_loc.py`: so sánh tỷ lệ `hưởng Lộc Tồn` trên `120` cặp hình thức vs **`60` Hoa Giáp hợp lệ**.
   - `nhan_cung.py`, `bat_phap.py`, `thap_du.py` (ghi nhận `thap_du_eval` toàn `True` cùng trả `[9, 10]` và lỗi chính tả `"vàn tập"`), `to_hop_cung.py`, `ba_vong.py`.
"""
from __future__ import annotations

import ast
import json
import re
from collections import Counter
from pathlib import Path

from engine.tu_vi import an_sao, cung_sau as cs, ngu_uan as nu, paradigm as pdm
from engine.tu_vi.an_sao import BRANCHES_TVI as CHI
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.paradigm import trang_sinh as ts

ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-182-cung-sau-ngu-uan-paradigm.json"
_SELF_HARM_RE = re.compile(
    r"tự sát|tự vẫn|tự hại|tự hủy|tự huỷ|gieo mình|nhảy sông|tự tử|quyên sinh|treo cổ|trầm mình|uống thuốc độc|tự ải|trầm hà",
    re.I,
)
_DEV_RE = re.compile(r"Iron Rule|Iron #|ADR-\d+|founder_verified|t_now|t_0", re.I)

CANS = ["giap", "at", "binh", "dinh", "mau", "ky", "canh", "tan", "nham", "quy"]
CHIS = ["ty", "suu", "dan", "mao", "thin", "ti", "ngo", "mui", "than", "dau", "tuat", "hoi"]
CUCS = ["thuy_nhi_cuc", "moc_tam_cuc", "kim_tu_cuc", "tho_ngu_cuc", "hoa_luc_cuc"]
HG60 = [(CANS[i % 10], CHIS[i % 12]) for i in range(60)]


def audit_cung_sau() -> dict:
    phuc_hits = 0
    no_hits = 0
    for m in range(1, 13):
        for hb in CHI:
            ls = an_sao.cast_la_so(
                lunar_month=m, lunar_day=15, hour_branch=hb,
                year_stem="Giáp", year_branch="Tý", gender="nam",
            )
            inp = build_la_so_input(ls, "nam")
            if cs.doc_phuc_duc(inp):
                phuc_hits += 1
            if cs.doc_no_boc(inp):
                no_hits += 1
    sh_hits = sum(1 for v in (*cs.PHUC.values(), *cs.NO.values()) if _SELF_HARM_RE.search(v))
    return {
        "phuc_keys_count": len(cs.PHUC),
        "no_keys_count": len(cs.NO),
        "sat_count": len(cs.SAT),
        "self_harm_hits_count": sh_hits,
        "sample_total": 144,
        "phuc_coverage": phuc_hits,
        "no_coverage": no_hits,
    }


def audit_ngu_uan() -> dict:
    return {
        "uan_keys": list(nu.UAN_KEYS),
        "uan_keys_count": len(nu.UAN_KEYS),
        "docstring_has_iron_rule": "Iron Rule" in (nu.__doc__ or ""),
        "candidates_count": len(nu._CANDIDATES),
        "first_dir": nu._CANDIDATES[0].parts[-3],
        "fallback_dir": nu._CANDIDATES[1].parts[-3],
    }


def audit_paradigm_subpackage() -> dict:
    pdir = Path(pdm.__file__).parent
    modules = []
    total_sh = 0
    total_dev = 0
    for p in sorted(pdir.glob("*.py")):
        if p.name == "__init__.py":
            continue
        src = p.read_text(encoding="utf-8")
        tree = ast.parse(src)
        sh = len(_SELF_HARM_RE.findall(src))
        dev = len(_DEV_RE.findall(src))
        total_sh += sh
        total_dev += dev
        modules.append({
            "file": p.name,
            "lines": len(src.splitlines()),
            "public_funcs": sorted(
                n.name for n in tree.body if isinstance(n, ast.FunctionDef) and not n.name.startswith("_")
            ),
            "self_harm_hits": sh,
            "dev_token_hits": dev,
        })

    # Kiểm 100 tổ hợp vòng Tràng Sinh đều song ánh 12/12
    ts_bijective = all(
        len(ts.an_trang_sinh(cuc, can, g)) == 12 and len(set(ts.an_trang_sinh(cuc, can, g).values())) == 12
        for cuc in CUCS
        for can in CANS
        for g in ("M", "F")
    )
    bt_cnt = Counter(pdm.bac_tuoi(c, b)[0] for c, b in HG60)
    th_120 = sum(1 for c in CANS for b in CHIS if pdm.tam_hop_loc_ton(c, b)[0])
    th_60 = sum(1 for c, b in HG60 if pdm.tam_hop_loc_ton(c, b)[0])
    th_60_by_can = {
        c: sum(1 for cc, b in HG60 if cc == c and pdm.tam_hop_loc_ton(cc, b)[0])
        for c in CANS
    }
    td_all_true = pdm.thap_du_eval(True, True, True, True, True, True, True, True)
    tptc_ok = all(
        len(pdm.tam_phuong_tu_chinh(b)["tu_chinh"]) == 4 and len(pdm.giap_cung(b)) == 2
        for b in CHIS
    )
    return {
        "modules_count": len(modules),
        "modules": modules,
        "total_self_harm_hits": total_sh,
        "total_dev_token_hits": total_dev,
        "trang_sinh_100_bijective": ts_bijective,
        "bac_tuoi_60_hoa_giap": {str(k): v for k, v in sorted(bt_cnt.items())},
        "tam_hop_loc_ton": {
            "formal_120_hits": th_120,
            "formal_120_pct": round(100.0 * th_120 / 120, 4),
            "valid_60_hits": th_60,
            "valid_60_pct": round(100.0 * th_60 / 60, 4),
            "valid_60_by_can": th_60_by_can,
        },
        "nhan_cung_stars_count": len(pdm.NHAN_CUNG),
        "bat_phap_cach_count": len(pdm.BAT_PHAP_CACH),
        "thap_du_names_count": len(pdm.THAP_DU_NAMES),
        "thap_du_9_has_van_tap_typo": "vàn tập" in pdm.THAP_DU_NAMES[9],
        "thap_du_all_true_dieu_dac": td_all_true["dieu_dac"],
        "thap_du_all_true_both_flags": bool(td_all_true["dac_4"] and td_all_true["hung_4"]),
        "to_hop_cung_12_chi_ok": tptc_ok,
    }


def main() -> None:
    out = {
        "dot": 182,
        "chuyen_khao": 78,
        "cung_sau": audit_cung_sau(),
        "ngu_uan": audit_ngu_uan(),
        "paradigm_subpackage": audit_paradigm_subpackage(),
    }
    OUT_JSON.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

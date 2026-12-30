"""Regression tests for Đợt 26 Tử Vi:
1. Fix dead rule `51047` (`toan_thu_q3_sau.json` / `toan_thu_q3_sau.py`):
   Original *Toàn Thư* Q3 p.159 ("太阴、破军，灾晦多端") has NO stem filter,
   yet `"can": []` caused `("can" in d and la.can not in d["can"])` to kill it
   on all 518.400 charts (0 -> 408 / 3.600 charts).
2. Lock `100/100` `nam` rules & `60/60` `the` rules in `toan_thu_q3_sau.json`
   alive (zero dead rules).
3. Lock all `6/6` `khong_the_co` impossibility proofs in `cach_cuc_toan_thu.json`.
"""
from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi import toan_thu_q3_sau as q3s_mod
from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.la_so_input_builder import build_la_so_input

ROOT = Path(__file__).resolve().parents[1]
STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]


def test_51047_alive_and_empty_can_list_handled(monkeypatch) -> None:
    raw = json.loads((ROOT / "data/tu_vi/toan_thu_q3_sau.json").read_text(encoding="utf-8"))
    r51047 = next(r for r in raw["nam"] if r["ma"] == 51047)
    assert "can" not in r51047

    hits = 0
    for i, st in enumerate(STEMS):
        for m in range(1, 13):
            for d in range(1, 31):
                ls = cast_la_so(
                    lunar_month=m, lunar_day=d, hour_branch="Tý",
                    year_stem=st, year_branch=BRANCHES[i % 2], gender="nam",
                )
                la = q3s_mod.La(build_la_so_input(ls, "nam"))
                for _, y in q3s_mod.y_nam(la, 5):  # Tỵ
                    if abs(y["atom_id"]) == 51047:
                        hits += 1
                        assert "người sinh năm" not in y["source_quote"]
    assert hits == 408

    # Guard against future entries carrying `"can": []`
    fake_data = {"the": [], "nam": [{**r51047, "can": []}]}
    monkeypatch.setattr(q3s_mod, "_tai", lambda: fake_data)
    for m in range(1, 13):
        for d in range(1, 31):
            ls = cast_la_so(
                lunar_month=m, lunar_day=d, hour_branch="Tý",
                year_stem="Giáp", year_branch="Tý", gender="nam",
            )
            la = q3s_mod.La(build_la_so_input(ls, "nam"))
            if any(abs(y["atom_id"]) == 51047 for _, y in q3s_mod.y_nam(la, 5)):
                return
    raise AssertionError("Empty can=[] still blocked rule 51047!")


def test_q3_sau_100_nam_and_60_the_all_alive() -> None:
    raw = json.loads((ROOT / "data/tu_vi/toan_thu_q3_sau.json").read_text(encoding="utf-8"))
    assert len(raw["nam"]) == 100
    assert len(raw["the"]) == 60

    alive_nam: set[int] = set()
    for i, st in enumerate(STEMS):
        for m in range(1, 13):
            for d in range(1, 31):
                ls = cast_la_so(
                    lunar_month=m, lunar_day=d, hour_branch="Tý",
                    year_stem=st, year_branch=BRANCHES[i % 2], gender="nam",
                )
                la = q3s_mod.La(build_la_so_input(ls, "nam"))
                for bi in range(12):
                    for _, y in q3s_mod.y_nam(la, bi):
                        alive_nam.add(abs(y["atom_id"]))
    assert len(alive_nam) == 100, f"Dead nam: {sorted({r['ma'] for r in raw['nam']} - alive_nam)}"

    # Known exact witnesses for the 8 rarest `the` rules + fast sweep for the other 52
    alive_the: set[int] = set()
    witnesses = [
        ("Nhâm", "Tý", 4, 1, "Ngọ", "nam"),   # 50001
        ("Giáp", "Tý", 1, 3, "Mão", "nam"),   # 50002
        ("Ất", "Sửu", 2, 10, "Thân", "nam"),  # 50006
        ("Quý", "Sửu", 1, 18, "Dần", "nữ"),   # 50010
        ("Kỷ", "Sửu", 1, 2, "Tý", "nữ"),      # 50011
        ("Giáp", "Tý", 1, 5, "Ngọ", "nữ"),    # 50012
        ("Giáp", "Tý", 1, 2, "Mùi", "nam"),   # 50036
        ("Giáp", "Tý", 1, 1, "Sửu", "nam"),   # 50046
    ]
    for st, br, m, d, h, g in witnesses:
        ls = cast_la_so(lunar_month=m, lunar_day=d, hour_branch=h, year_stem=st, year_branch=br, gender=g)
        la = q3s_mod.La(build_la_so_input(ls, g))
        for r in raw["the"]:
            ci = la.cung.get(r["cung"])
            if ci is not None and r["sao"] in la.cho[ci] and la.dung(q3s_mod.doc_dieu_kien(r["khi"]), ci) is not None:
                alive_the.add(r["ma"])

    for i in range(10):
        st, br = STEMS[i], BRANCHES[i % 2]
        for g in ("nam", "nữ"):
            for m in range(1, 13):
                for d in range(1, 31, 2):
                    h = BRANCHES[(i + m + d) % 12]
                    ls = cast_la_so(lunar_month=m, lunar_day=d, hour_branch=h, year_stem=st, year_branch=br, gender=g)
                    la = q3s_mod.La(build_la_so_input(ls, g))
                    for r in raw["the"]:
                        if r["ma"] in alive_the:
                            continue
                        ci = la.cung.get(r["cung"])
                        if ci is not None and r["sao"] in la.cho[ci] and la.dung(q3s_mod.doc_dieu_kien(r["khi"]), ci) is not None:
                            alive_the.add(r["ma"])
    assert len(alive_the) == 60, f"Dead the: {sorted({r['ma'] for r in raw['the']} - alive_the)}"


def test_six_khong_the_co_impossibility_proofs() -> None:
    seen_tv = {}
    for m in range(1, 13):
        for d in range(1, 31):
            ls = cast_la_so(lunar_month=m, lunar_day=d, hour_branch="Tý", year_stem="Giáp", year_branch="Tý", gender="nam")
            tv = ls["chinh_tinh"]["Tử Vi"]
            if tv not in seen_tv:
                seen_tv[tv] = ls["chinh_tinh"]
    assert len(seen_tv) == 12

    for ct in seen_tv.values():
        assert abs(ct["Liêm Trinh"] - ct["Thiên Tướng"]) % 2 == 0
        assert abs(ct["Vũ Khúc"] - ct["Thiên Tướng"]) % 2 == 0
        assert (ct["Thiên Lương"] - ct["Thiên Tướng"]) % 12 == 1
        assert min((ct["Thái Dương"] - ct["Tử Vi"]) % 12, (ct["Tử Vi"] - ct["Thái Dương"]) % 12) != 1

    for i in range(60):
        ls = cast_la_so(
            lunar_month=1, lunar_day=1, hour_branch="Tý",
            year_stem=STEMS[i % 10], year_branch=BRANCHES[i % 12], gender="nam",
        )
        assert ls["sao_q2"]["Thiên Mã"] != ls["sat_tinh"]["Kình Dương"]

    than_pals = set()
    for m in range(1, 13):
        for h in BRANCHES:
            ls = cast_la_so(lunar_month=m, lunar_day=1, hour_branch=h, year_stem="Giáp", year_branch="Tý", gender="nam")
            than_pals.add(next(p["name"] for p in ls["palaces"] if p["branch_index"] == ls["than_index"]))
    assert than_pals == {"Mệnh", "Phu Thê", "Phúc Đức", "Quan Lộc", "Thiên Di", "Tài Bạch"}

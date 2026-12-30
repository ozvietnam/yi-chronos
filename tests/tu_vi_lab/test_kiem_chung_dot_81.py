"""Khóa hồi quy Đợt 81: vá `thien_quy` bị rơi khỏi `bo_phu_tinh.build_all_stars()` & số liệu `14` cặp trên `518.400` lá."""
from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi import an_sao as an
from engine.tu_vi.bo_phu_tinh import build_all_stars, luan_bo_phu_tinh
from engine.tu_vi.la_so_input_builder import build_la_so_input

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-81-bo-phu-tinh-518k.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "42-VA-LOI-THIEN-QUY-BO-PHU-TINH-VA-XAC-SUAT-14-CAP-518K.md"


def test_build_all_stars_includes_sao_nho_without_duplicates() -> None:
    ls = an.cast_la_so(lunar_month=4, lunar_day=10, hour_branch="Mão", year_stem="Bính", year_branch="Dần", gender="nam")
    inp = build_la_so_input(ls, "nam", 1986, 40)
    all_s = build_all_stars(inp)
    flat = {s for ds in all_s.values() for s in ds}
    assert "thien_quy" in flat
    assert "an_quang" in flat
    for s in (inp.get("sao_nho") or {}):
        assert s in flat
    for ds in all_s.values():
        assert len(ds) == len(set(ds))


def test_an_quy_du_cap_fires_on_real_chart() -> None:
    # Tìm một lá có Ân Quang & Thiên Quý cùng tạo thế với Mệnh (đều khớp sau vá)
    found_du = False
    found_dong = False
    for d_num in range(1, 31):
        ls = an.cast_la_so(lunar_month=4, lunar_day=d_num, hour_branch="Mão", year_stem="Bính", year_branch="Dần", gender="nam")
        inp = build_la_so_input(ls, "nam", 1986, 40)
        all_s = build_all_stars(inp)
        for bo in luan_bo_phu_tinh(inp["menh_palace"], all_s):
            if bo["slug"] == "an_quy" and bo["du_cap"]:
                found_du = True
                if bo["the"] == "dong_cung" and bo["sao_co"] == ["an_quang", "thien_quy"]:
                    found_dong = True
    assert found_du is True
    # Xác nhận có lá đồng cung cả 2 ở Mệnh trên toàn không gian nhỏ
    assert found_dong or any(
        all(s in all_s_i.get(inp_i["menh_palace"], []) for s in ("an_quang", "thien_quy"))
        for d_num in range(1, 31)
        for hi_b in ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
        for inp_i in [build_la_so_input(an.cast_la_so(lunar_month=1, lunar_day=d_num, hour_branch=hi_b, year_stem="Giáp", year_branch="Tý", gender="nam"), "nam", 1984, 42)]
        for all_s_i in [build_all_stars(inp_i)]
    )


def test_dot81_json_and_md_match() -> None:
    d = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert d["total_charts"] == 518400
    assert d["cross_check"] == {"random_charts": 300, "pair_checks": 4200, "mismatches": 0}
    assert d["changed_pairs"] == ["an_quy"]
    by_slug = {p["slug"]: p for p in d["pairs"]}
    assert by_slug["an_quy"]["du_cap_before"] == 0
    assert by_slug["an_quy"]["du_cap_after"] == 144000
    assert by_slug["an_quy"]["dong_cung_ca2_before"] == 0
    assert by_slug["an_quy"]["dong_cung_ca2_after"] == 7200
    assert by_slug["hong_hy"]["du_cap_after"] == 86400
    assert by_slug["khoi_viet"]["du_cap_after"] == 116640
    assert by_slug["loc_ma"]["du_cap_after"] == 125280

    md = MD_PATH.read_text(encoding="utf-8")
    for tok in (
        "518.400", "0 / 4.200", "144.000", "27,7778%", "7.200", "1,3889%",
        "129.600", "25,0000%", "125.280", "24,1667%", "116.640", "22,5000%",
        "86.400", "16,6667%", "4.320", "0,8333%", "thien_quy", "sao_nho",
    ):
        assert tok in md, f"Missing token {tok!r}"

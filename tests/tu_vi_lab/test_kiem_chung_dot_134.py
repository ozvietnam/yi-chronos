"""Hồi quy Đợt 134 (Chuyên khảo 59): khóa định lý tách chẵn–lẻ Toàn Không (dang_son_truc.py) & số đo nền 3 mô-đun gia đình."""

from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.dang_son_truc import _chieu
from engine.tu_vi.gia_dao import nam_sinh_con
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.tu_tuc_reader import BAC_DAU, NAM_DAU

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-134.json"
DOC_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "59-DINH-LY-TACH-CHAN-LE-TOAN-KHONG-VA-SO-DO-3-MO-DUN-GIA-DINH.md"
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]


def test_dot134_frozen_metrics_and_doc_clean() -> None:
    raw = JSON_PATH.read_text(encoding="utf-8")
    assert "founder_" not in raw
    assert "/Users/" not in raw
    data = json.loads(raw)
    assert data["batch"] == "dot_134"

    dst = data["dang_son_truc_theorem"]
    assert all(v == 144 for v in dst["formulas_ok_of_144"].values())
    assert dst["both_month_tro_and_hoai_tptc"] == 0
    assert dst["both_hour_tro_and_hoai_tptc"] == 0
    assert dst["max_tro_plus_hoai_tptc"] == 4
    assert dst["tro_ge3_with_nonzero_hoai"] == 0
    assert dst["hoai_ge3_with_nonzero_tro"] == 0
    assert dst["tro_eq_hoai"] == 392
    assert dst["axis_states"] == {
        "lưỡng cực giao": 666,
        "thiên dương": 522,
        "thiên âm": 502,
        "tĩnh": 38,
    }

    fm = data["family_modules_17280"]
    assert fm["n_charts"] == 17280
    assert fm["phu_the_signals"]["dao_hoa_field_total"] == 1882
    assert fm["phu_the_signals"]["dao_hoa_raw_snake_case_leaks"] == 1882
    assert fm["phu_the_signals"]["duyen_xa_total"] == 4080
    assert fm["phu_the_signals"]["duyen_xa_pct"] == 23.6111
    assert fm["tu_tuc_reader"]["nam_dau_star_count"] == 7
    assert fm["tu_tuc_reader"]["bac_dau_star_count"] == 6
    assert fm["tu_tuc_reader"]["boy_to_girl_ratio"] == 1.4423
    assert fm["tu_tuc_reader"]["phuc_con_count"] == 1440
    assert fm["gia_dao_nam_sinh_con"]["hits_per_12_years"] == {"4": 144}
    assert fm["gia_dao_nam_sinh_con"]["hits_per_10_years"] == {"3": 96, "4": 48}

    doc = DOC_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in doc
    assert "founder_" not in doc
    for tok in ("tro + hoai ≤ 4", "392 / 1.728", "666 / 1.728", "1.882", "1,4423×", "4.080", "23,6111%", "1.440"):
        assert tok in doc, f"Thiếu số liệu {tok} trong chuyên khảo 59"


def test_dot134_live_parity_disjointness_and_gia_dao_cycle() -> None:
    assert len(NAM_DAU) == 7 and len(BAC_DAU) == 6
    for m in range(1, 13):
        for h_i, hb in enumerate(BRANCHES):
            ls = cast_la_so(
                lunar_month=m, lunar_day=15, hour_branch=hb,
                year_stem="Giáp", year_branch="Tý", gender="nam",
            )
            p, sl, sq, sat = ls["phu_tinh"], ls["sao_le"], ls["sao_q2"], ls["sat_tinh"]
            ta, huu = p["Tả Phù"], p["Hữu Bật"]
            xu, kh = p["Văn Xương"], p["Văn Khúc"]
            hi, ri = sl["Thiên Hình"], sq["Thiên Diêu"]
            dk, dkp = sat["Địa Không"], sat["Địa Kiếp"]
            assert (ta % 2) == (huu % 2) == ((m + 1) % 2)
            assert (hi % 2) == (ri % 2) == (m % 2)
            assert (xu % 2) == (kh % 2) == (h_i % 2)
            assert (dk % 2) == (dkp % 2) == ((h_i + 1) % 2)
            assert (hi - ri) % 12 == 8
            assert (dk - xu) % 12 == 1
            assert (dkp - kh) % 12 == 7
            for t in range(12):
                nt = sum(1 for s in (ta, huu, xu, kh) if _chieu(s, t) != "không tới")
                nh = sum(1 for s in (hi, ri, dk, dkp) if _chieu(s, t) != "không tới")
                assert nt + nh <= 4
                assert not (nt >= 3 and nh > 0)
                assert not (nh >= 3 and nt > 0)
            lsi = build_la_so_input(ls, "nam", birth_year=1984, now_year=2026)
            assert len(nam_sinh_con(lsi, 1984, 2024, n_nam=12)["nam"]) == 4

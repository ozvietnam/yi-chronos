"""Hồi quy Đợt 125 (Chuyên khảo 57): khóa số liệu JSON và bất biến đại số lưu nguyệt / lưu trú / Đại Vận Phu Thê."""

from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi.an_sao import cast_la_so, hong_loan, loc_ton, thien_hi, tu_hoa_assignments
from engine.tu_vi.dai_van_luu_nien_phu_the import cung_phu_the_dai_van, luu_nien_phu_the_markers
from engine.tu_vi.luu_nguyet import month_can_chi, year_stem
from engine.tu_vi.luu_tru import (
    _BRANCHES,
    _STEMS,
    dai_van_can_chi,
    luu_van_khuc,
    luu_van_xuong,
    nien_giai,
    year_to_ganzhi,
)
from engine.tu_vi.tu_hoa_phai import PHAI

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-125.json"
DOC_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "57-DAI-SO-LUU-NGUYET-NGU-HO-DON-VA-TRUNG-DIEP-LUU-TRU.md"


def _chieu(i: int, j: int) -> bool:
    return ((j - i) % 12) in (0, 4, 6, 8)


def test_dot125_frozen_metrics_and_doc_clean() -> None:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert data["batch"] == "dot_125"

    ln = data["luu_nguyet"]
    assert ln["exact_period_5_years_1984_2043"] is True
    assert ln["aux_months_with_missing_palace"] == 30
    assert ln["aux_slots_missing"] == 36
    assert ln["missing_by_hoa"]["Khoa"]["pct"] == 40.0
    assert ln["missing_by_hoa"]["Kỵ"]["pct"] == 20.0
    assert ln["natal_universe_mentions_phu_tinh_key"] is False

    lt = data["luu_tru_algebra"]
    assert lt["stem_pairs_100"]["loc_ton_tptc"] == 38
    assert lt["stem_pairs_100"]["xuong_khuc_hoi"] == 38
    assert lt["stem_pairs_100"]["xuong_vs_khuc_or_disagreement"] == 0
    assert lt["stem_pairs_100"]["xuong_khuc_vs_loc_ton_disagreement"] == 0
    assert lt["branch_pairs_144"]["nien_giai_tptc"] == 48
    assert lt["branch_pairs_144"]["nien_giai_vs_raw_branch_disagreement"] == 0
    assert lt["parity_coupling_3600"]["total_both"] == 624
    assert lt["parity_coupling_3600"]["diff_parity"]["ng"] == 0
    assert lt["real_7200_chart_years"]["counts"]["loc_and_nien_giai"] == 1248
    assert lt["tu_hoa_phai_comparison"]["thien_luong"]["hoa_ky_same_pairs_100"] == 12
    assert lt["tu_hoa_phai_comparison"]["toan_thu_gian_the"]["hoa_ky_same_pairs_100"] == 12

    pt = data["phu_the_dai_van_and_markers"]
    assert pt["marker_hits_per_12_years_all_menh"] == [4]
    assert pt["dai_van_phu_the_invariance_checked"] is True
    full_md = pt["dai_van_phu_the_audit_full_3600_distinct_mac_dinh"]
    assert full_md["total_dv_palaces"] == 43200
    assert full_md["dv_with_any_warning"] == 5350
    assert full_md["warn_natal_hoa_ky"] == 2880
    assert full_md["warn_natal_hoa_ky_double_fired"] == 1080
    assert full_md["warn_dv_hoa_ky"] == 2868
    assert full_md["warn_both_natal_and_dv_ky"] == 398
    assert full_md["dv_hoa_ky_by_star"]["Thái Dương"]["hits"] == 372
    assert pt["dai_van_phu_the_audit_full_3600_distinct_thien_luong"]["warn_both_natal_and_dv_ky"] == 458
    assert pt["dai_van_phu_the_audit_d15_120_distinct"]["warn_natal_hoa_ky_double_fired"] == 432

    doc = DOC_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in doc
    for tok in ("30/60", "36/240", "17,3333%", "5.350", "2.868", "8,6111%", "458", "432"):
        assert tok in doc, f"Thiếu số liệu {tok} trong chuyên khảo 57"


def test_dot125_live_algebraic_identities() -> None:
    assert all(
        month_can_chi(year_stem(y), m) == month_can_chi(year_stem(y + 5), m)
        for y in range(1984, 2004)
        for m in range(1, 13)
    )
    assert all(year_stem(y) == year_to_ganzhi(y)[0] for y in range(1984, 2044))
    assert all(luu_van_xuong(s) == (loc_ton(s) + 3) % 12 for s in _STEMS)
    assert all(luu_van_khuc(s) == (11 - loc_ton(s)) % 12 for s in _STEMS)
    assert all(
        (_STEMS.index(dai_van_can_chi(ys, br)[0]) % 2) == (_BRANCHES.index(br) % 2)
        for ys in _STEMS
        for br in _BRANCHES
    )
    assert all((hong_loan(b) - thien_hi(b)) % 12 == 6 for b in _BRANCHES)

    for s1 in _STEMS:
        for s2 in _STEMS:
            c_lt = _chieu(loc_ton(s1), loc_ton(s2))
            c_x = _chieu(luu_van_xuong(s1), luu_van_xuong(s2))
            c_k = _chieu(luu_van_khuc(s1), luu_van_khuc(s2))
            assert c_x == c_k == c_lt
            for phai in sorted(PHAI.keys()):
                hl_same = tu_hoa_assignments(s1, phai)["Lộc"] == tu_hoa_assignments(s2, phai)["Lộc"]
                assert (c_lt or hl_same) == c_lt

    for i, b1 in enumerate(_BRANCHES):
        for j, b2 in enumerate(_BRANCHES):
            assert _chieu(nien_giai(b1), nien_giai(b2)) == _chieu(i, j)

    # Kiểm sống tối thiểu cho cung_phu_the_dai_van & luu_nien_phu_the_markers (dữ liệu tổng hợp)
    sample = cast_la_so(lunar_month=1, lunar_day=15, hour_branch="Tý", year_stem="Giáp", year_branch="Tý", gender="nam")
    assert len(luu_nien_phu_the_markers(sample, year_range=(2024, 2035), birth_year=1984)) == 4
    rows = cung_phu_the_dai_van(sample)
    assert len(rows) == 12
    assert any(
        any("tại cung Phu Thê đại vận — cảnh báo" in c for c in r["canh_bao"])
        and any("nhiều trở lực" in c for c in r["canh_bao"])
        for r in rows
    )

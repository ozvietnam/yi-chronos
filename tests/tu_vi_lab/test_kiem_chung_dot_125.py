"""Hồi quy Đợt 125 (Chuyên khảo 57): khóa số liệu JSON và bất biến đại số lưu nguyệt / lưu trú / Đại Vận Phu Thê."""

from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi.an_sao import hong_loan, loc_ton, thien_hi, tu_hoa_assignments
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
    assert pt["dai_van_phu_the_audit_1440_charts"]["warn_natal_hoa_ky_double_fired"] == 432
    assert pt["dai_van_phu_the_audit_30_days_1800_charts"]["warn_dv_hoa_ky"] == 1404

    doc = DOC_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in doc
    for tok in ("30/60", "36/240", "17,3333%", "432", "1.404"):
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
            for phai in [None] + list(PHAI.keys()):
                hl_same = tu_hoa_assignments(s1, phai)["Lộc"] == tu_hoa_assignments(s2, phai)["Lộc"]
                assert (c_lt or hl_same) == c_lt

    for i, b1 in enumerate(_BRANCHES):
        for j, b2 in enumerate(_BRANCHES):
            assert _chieu(nien_giai(b1), nien_giai(b2)) == _chieu(i, j)

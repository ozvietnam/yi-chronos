"""Kiểm thử tái lập Đợt 153 (Chuyên khảo 65): duyen, thai_do_so_phan & luat_van/ham_so_han."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-153-duyen-thai-do.json"
DOC_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "65-DAI-SO-DUYEN-DAO-HOA-VAN-VA-6-CUC-THAI-DO-SO-PHAN.md"


def test_dot_153_json_invariants() -> None:
    d = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    assert d["total_charts"] == 518400

    dy = d["duyen"]
    assert dy["dao_hoa_tinh_unreachable"] == ["dao_hoa"]
    assert dy["rates"]["xu_huong_muon_ken_chon"]["count"] == 307368
    assert dy["rates"]["xu_huong_thuan_de_co_duyen"]["count"] == 211032
    assert 307368 + 211032 == 518400
    assert dy["rates"]["dao_hoa_ge_1"]["count"] == 272400
    assert sum(dy["dao_hoa_count_dist"].values()) == 518400
    assert dy["dao_hoa_van_hits_per_12y_across_12_menh"] == {"4": 12}

    td = d["thai_do_so_phan"]
    assert td["axes_positive_pct"]["noi_ngoai"] == 100.0
    assert sum(v["count"] for v in td["dominant_poles"].values()) == 518400
    assert td["dominant_poles"]["noi_ngoai:+"]["count"] == 468576
    assert td["dominant_poles"]["dinh_bien:+"]["count"] == 49824
    assert len(td["dominant_poles"]) == 2  # 4/6 cực là mã chết

    lv = d["luat_van_and_loi_han"]
    assert lv["luat_van_han_total"] == 54
    assert lv["ham_so_han_total"] == 122
    assert sum(lv["luat_van_han_nang_dist"].values()) == 54
    assert sum(lv["ham_so_han_nang_dist"].values()) == 122


def test_dot_153_monograph_exists_and_clean() -> None:
    text = DOC_PATH.read_text(encoding="utf-8")
    for token in ("307.368", "59,2917%", "272.400", "468.576", "90,3889%", "49.824", "100,0%", "4 / 12"):
        assert token in text
    assert "/Users/" not in text

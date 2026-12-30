"""Khóa tái lập Đợt 48: `18` mục `khong_the_co` Quyển 1 trên `518.400` lá số."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.tu_hoa_phai import bang_tu_hoa

JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-48-18-bat-kha-thi-q1.json"
DOC_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "26-KIEM-CHUNG-518400-LA-18-BAT-KHA-THI-QUYEN-1.md"


def test_dot48_counts_and_doc_sync() -> None:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert data["total_charts_checked"] == 518_400
    assert data["trung_chau_q1_count"] == 14
    assert data["trung_chau_q1_nonzero_mac_dinh"] == 0
    assert data["trung_chau_q1_nonzero_trung_chau"] == 1

    r6 = data["trung_chau_q1_results"][5]
    assert r6["idx"] == 6 and r6["trang"] == 216
    assert r6["khi"] == "hoa:thien_phu@khoa"
    assert r6["hits_mac_dinh"] == 0
    assert r6["hits_trung_chau"] == 8_928

    for i, row in enumerate(data["trung_chau_q1_results"], 1):
        if i != 6:
            assert row["hits_mac_dinh"] == 0 and row["hits_trung_chau"] == 0

    tt = data["toan_thu_q1_results"]
    assert len(tt) == 4
    assert all(x["tu_vi_positions_hoi"] == 0 and x["total_tu_vi_positions"] == 12 for x in tt)
    assert tt[0]["distances_mod12"] == [1, 3, 5, 7, 9, 11]
    assert tt[1]["distances_mod12"] == [1, 3, 5, 7, 9, 11]
    assert tt[2]["distances_mod12"] == [2]
    assert tt[3]["distances_mod12"] == [5]

    doc = DOC_PATH.read_text(encoding="utf-8")
    for tok in ("518.400", "8.928", "1,7222%", "4.464", "216", "hoa:thien_phu@khoa", "[1, 3, 5, 7, 9, 11]", "[2]", "[5]"):
        assert tok in doc, f"Missing {tok!r} in monograph 26"


def test_dot48_sample_chart_activates_rule6_only_under_trung_chau() -> None:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    s = data["trung_chau_q1_results"][5]["sample_trung_chau"]
    ls = cast_la_so(
        lunar_month=s["month"], lunar_day=s["day"], hour_branch=s["hour"],
        year_stem=s["stem"], year_branch=s["branch"], gender=s["gender"],
    )
    assert ls["chinh_tinh"]["Thiên Phủ"] == ls["menh_index"]
    assert bang_tu_hoa("mac_dinh")[s["stem"]]["Khoa"] != "Thiên Phủ"
    assert bang_tu_hoa("trung_chau")[s["stem"]]["Khoa"] == "Thiên Phủ"

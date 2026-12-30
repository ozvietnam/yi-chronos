"""Kiểm thử Đợt 28: quét 4.117 luật hình học 14 chính tinh và khóa chặt
5 bất biến đồng dư mod 12 + 4 ngoại lệ 0/518.400 ở Toàn Thư Q2 và Q3.
"""
from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi.an_sao import cast_la_so

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-28-bat-kha-thi-q2-q3.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "19-CHUNG-MINH-4-LUAT-BAT-KHA-THI-Q2-Q3.md"


def test_dot_28_artifact_and_live_mod12_invariants() -> None:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert data["batch"] == "dot_28"
    assert data["total_rows_scanned"] == 4_117
    assert data["total_checked_ge1_cond"] == 2_146
    assert data["total_impossibles"] == 4

    by_file = {t["file"]: t for t in data["tables"]}
    assert by_file["toan_thu_q1.json"]["impossible_count"] == 0
    assert by_file["trung_chau_q1.json"]["impossible_count"] == 0
    assert by_file["nguyet_do_dieu_kien.json"]["impossible_count"] == 0
    assert by_file["tan_bien_cung.json"]["impossible_count"] == 0
    assert [x["id"] for x in by_file["toan_thu_q2.json"]["impossibles"]] == [175, 270]
    assert [x["id"] for x in by_file["toan_thu_q3.json"]["impossibles"]] == [10228, 10229]
    assert not any(x["text"].startswith("[") for t in data["tables"] for x in t["impossibles"])

    # Đối chiếu trực tiếp _scan_table với JSON đã lưu trên 2 bảng có ngoại lệ
    from scripts.tu_vi_lab.kiem_chung_dot_28_bat_kha_thi_q2_q3 import _get_12_tu_vi_states, _scan_table
    states = _get_12_tu_vi_states()
    assert _scan_table("toan_thu_q2.json", states) == by_file["toan_thu_q2.json"]
    assert _scan_table("toan_thu_q3.json", states) == by_file["toan_thu_q3.json"]

    # Kiểm thử sống 5 bất biến mod 12 trên toàn bộ 12 vị trí Tử Vi
    seen = {}
    for m in range(1, 13):
        for d in range(1, 31):
            ls = cast_la_so(
                lunar_month=m, lunar_day=d, hour_branch="Tý",
                year_stem="Giáp", year_branch="Tý", gender="nam",
            )
            tv = ls["chinh_tinh"]["Tử Vi"]
            if tv not in seen:
                seen[tv] = ls["chinh_tinh"]
    assert len(seen) == 12
    for ct in seen.values():
        assert (ct["Thiên Phủ"] - ct["Phá Quân"]) % 12 == 2
        assert (ct["Thiên Lương"] - ct["Phá Quân"]) % 12 == 7
        assert (ct["Thái Dương"] - ct["Thiên Đồng"]) % 12 == 2
    assert {ct["Thiên Cơ"] for ct in seen.values() if ct["Thiên Cơ"] == ct["Thiên Lương"]} == {4, 10}   # Thìn, Tuất
    assert {ct["Thiên Đồng"] for ct in seen.values() if ct["Thiên Đồng"] == ct["Thiên Lương"]} == {2, 8}  # Dần, Thân

    md = MD_PATH.read_text(encoding="utf-8")
    for tok in ("4.117", "#175", "#270", "#10228", "#10229", "Thìn, Tuất", "Dần, Thân", "0 / 518.400"):
        assert tok in md, f"Missing token {tok!r}"

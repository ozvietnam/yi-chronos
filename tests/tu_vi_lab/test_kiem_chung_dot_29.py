"""Kiểm thử Đợt 29: ma trận mâu thuẫn độ sáng (`sang:/toi:`) giữa 5 bảng luật
và 3 bảng độ sáng (`tan_bien`, `toan_thu`, `trung_chau`), khóa chặt 6 mâu thuẫn
nội tại giữa Toàn Thư Q2 và Q3 (10 cặp chết tổng cộng trên cả 3 bảng).
"""
from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi import mieu_vuong_ham

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-29-sang-toi-3-sach.json"
MD_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "20-MAU-THUAN-DO-SANG-TOAN-THU-Q2-VS-Q3.md"
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]


def test_dot_29_artifact_and_live_brightness_proofs() -> None:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    assert data["batch"] == "dot_29"
    assert data["total_dead_pairs"] == 10
    assert data["missing_cells_toan_thu"] == 7

    by_pair = {(x["file"], x["table"]): x for x in data["cross_matrix"]}
    assert by_pair[("tan_bien_cung.json", "tan_bien")]["dead_count"] == 0
    assert by_pair[("trung_chau_q1.json", "trung_chau")]["dead_count"] == 0
    assert [r["id"] for r in by_pair[("toan_thu_q3.json", "toan_thu")]["dead_rules"]] == [
        10018, 10341, 10453, 10700, 10793, 10921
    ]
    assert [r["id"] for r in by_pair[("toan_thu_q3.json", "trung_chau")]["dead_rules"]] == [10341]
    assert [r["id"] for r in by_pair[("trung_chau_q1.json", "toan_thu")]["dead_rules"]] == [
        70696, 70974, 71009
    ]

    # Kiểm thử sống: Vũ Khúc và Thất Sát không có ô `toi` nào trong Toàn Thư Q2
    assert sum(1 for b in BRANCHES if mieu_vuong_ham.nhom_sang("Vũ Khúc", b, "toan_thu") == "toi") == 0
    assert sum(1 for b in BRANCHES if mieu_vuong_ham.nhom_sang("Thất Sát", b, "toan_thu") == "toi") == 0
    assert mieu_vuong_ham.nhom_sang("Thiên Cơ", "Dần", "tan_bien") == "toi"
    assert mieu_vuong_ham.nhom_sang("Thiên Cơ", "Dần", "toan_thu") == "sang"
    assert mieu_vuong_ham.nhom_sang("Thiên Cơ", "Dần", "trung_chau") == "sang"

    # Đối chiếu trực tiếp _scan_brightness với JSON đã lưu
    from scripts.tu_vi_lab.kiem_chung_dot_29_sang_toi_3_sach import _get_12_states, _scan_brightness
    anomalies, cross = _scan_brightness(_get_12_states())
    assert anomalies == data["table_anomalies"]
    assert cross == data["cross_matrix"]

    md = MD_PATH.read_text(encoding="utf-8")
    for tok in ("#10018", "#10341", "#10453", "#10700", "#10793", "#10921", "#70696", "#70974", "#71009"):
        assert tok in md, f"Missing token {tok!r}"

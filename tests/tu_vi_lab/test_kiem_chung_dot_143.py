"""Hồi quy Đợt 143 (Chuyên khảo 62): khóa số liệu kiểm toán hợp nhất 4 bộ lọc an toàn ngôn từ."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-143.json"
DOC_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "62-KIEM-TOAN-HOP-NHAT-4-BO-LOC-AN-TOAN-VA-TOAN-THU-Q2-DONG.md"


def test_dot143_frozen_metrics_and_doc_clean() -> None:
    raw = JSON_PATH.read_text(encoding="utf-8")
    assert "founder_" not in raw
    assert "/Users/" not in raw
    data = json.loads(raw)
    assert data["batch"] == "dot_143"

    t = data["totals"]
    assert t["rows"] == 4029
    assert t["union_of_3"] == 177
    assert t["all_3_agree"] == 15
    assert t["bn_only"] == 1
    assert t["nang_only"] == 78
    assert t["nang_loi_only"] == 0
    assert t["tagged_benh_nang"] == 220
    assert t["tagged_caught_by_union"] == 99
    assert t["tagged_missed_by_union"] == 121

    q2 = data["toan_thu_q2_dynamic"]
    assert q2["counts"] == {"benh_nang": 36, "loi_che": 17, "none": 411}
    assert q2["nang_regex_missed_by_dynamic"] == 8

    doc = DOC_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in doc
    assert "founder_" not in doc
    for tok in ("4.029", "177", "99 / 220", "45,00%", "121 / 220", "55,00%", "53 / 464", "11,42%"):
        assert tok in doc, f"Thiếu số liệu {tok} trong chuyên khảo 62"

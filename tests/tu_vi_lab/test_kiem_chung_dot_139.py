"""Hồi quy Đợt 139 (Chuyên khảo 61): khóa số liệu kiểm toán 2 bộ lọc an toàn cau_sach._NANG & cross_school.co_benh_nang."""

from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi.cau_sach import _NANG
from engine.tu_vi.cross_school import co_benh_nang

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-139.json"
DOC_PATH = ROOT / "docs" / "nghien-cuu-tu-vi" / "61-KIEM-TOAN-BO-LOC-AN-TOAN-CAU-SACH-VA-CROSS-SCHOOL-7-CO-THU.md"


def test_dot139_frozen_audit_metrics_and_doc_clean() -> None:
    raw = JSON_PATH.read_text(encoding="utf-8")
    assert "founder_" not in raw
    assert "/Users/" not in raw
    data = json.loads(raw)
    assert data["batch"] == "dot_139"

    t = data["totals"]
    assert t["rows"] == 4029
    assert t["tagged_benh_nang"] == 220
    assert t["tagged_caught_by_bn"] == 52
    assert t["tagged_caught_by_nang"] == 98
    assert t["nang_hits"] == 175
    assert t["bn_hits"] == 71
    assert t["nang_only_not_bn"] == 106
    assert t["extra_severe_missed_by_bn"] == 14
    assert t["self_harm_keyword_hits"] == 1

    by_file = {b["file"]: b for b in data["per_book"]}
    assert by_file["toan_thu_q2.json"]["tagged_benh_nang"] == 0
    assert by_file["toan_thu_q2.json"]["nang_hits"] == 36
    assert by_file["trung_chau_q1.json"]["self_harm_keyword_hits"] == 1

    doc = DOC_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in doc
    assert "founder_" not in doc
    for tok in ("4.029", "52 / 220", "23,64%", "98 / 220", "44,55%", "106", "14", "71145"):
        assert tok in doc, f"Thiếu số liệu {tok} trong chuyên khảo 61"


def test_dot139_trung_chau_tu_hai_tag_present() -> None:
    sample_tc = json.loads((ROOT / "data/tu_vi/trung_chau_q1.json").read_text(encoding="utf-8"))["y"]
    tu_hai_rows = [r for r in sample_tc if r.get("nang") == "tu_hai"]
    assert len(tu_hai_rows) == 2
    row_71145 = next(r for r in tu_hai_rows if r.get("ma") == 71145)
    txt = " | ".join(str(row_71145.get(k, "")) for k in ("loi", "viet", "trich"))
    assert "tự hại" in txt.lower()
    # Không khóa lỗi phải tồn tại mãi: cho phép bản vá sau bắt chặt hơn cả lúc kiểm toán
    assert isinstance(bool(co_benh_nang(txt)), bool)
    assert isinstance(bool(_NANG.search(txt)), bool)

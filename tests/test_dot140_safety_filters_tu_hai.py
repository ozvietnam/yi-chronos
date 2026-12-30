"""Hồi quy Đợt 140: bịt điểm mù 'tự hại' (ma=71145) & nhóm nặng ở cau_sach._NANG, cross_school.co_benh_nang, và cung_lien_quan.py."""

from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi.cau_sach import _NANG
from engine.tu_vi.cross_school import co_benh_nang
from engine.tu_vi.phu_the.cung_lien_quan import _PHUC_X_PHU_THE

ROOT = Path(__file__).resolve().parents[1]


def test_dot140_filters_catch_tu_hai_and_all_severe_terms() -> None:
    for phrase in (
        "tự hại",
        "tự sát",
        "tự tử",
        "tự vẫn",
        "tự ải",
        "trầm hà",
    ):
        assert co_benh_nang(f"sách ghi {phrase}"), f"co_benh_nang bỏ lọt {phrase!r}"
        assert _NANG.search(f"sách ghi {phrase}"), f"_NANG bỏ lọt {phrase!r}"

    for phrase in ("ác bệnh", "tù tội", "hình ngục", "đoản mệnh", "chết yểu"):
        assert co_benh_nang(f"sách ghi {phrase}"), f"co_benh_nang bỏ lọt {phrase!r}"

    # Xác nhận trực tiếp ma=71145 (trung_chau_q1.json) nay đã được cả 2 bộ lọc chặn lại
    tc_rows = json.loads((ROOT / "data/tu_vi/trung_chau_q1.json").read_text(encoding="utf-8"))["y"]
    row = next(r for r in tc_rows if r.get("ma") == 71145)
    txt = " | ".join(str(row.get(k, "")) for k in ("loi", "viet", "trich"))
    assert co_benh_nang(txt)
    assert _NANG.search(txt)


def test_dot140_cung_lien_quan_respectful_language() -> None:
    src = (ROOT / "engine/tu_vi/phu_the/cung_lien_quan.py").read_text(encoding="utf-8")
    assert "bạo liệt" not in src
    assert "dễ tái hôn" not in src
    nu_note = _PHUC_X_PHU_THE[("Liêm Trinh", "Thất Sát")]["nữ"]
    assert "mệnh xướng kĩ" not in nu_note
    assert "bối cảnh hiện đại" in nu_note

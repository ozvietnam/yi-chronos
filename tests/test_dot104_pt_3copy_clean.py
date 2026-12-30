"""Hồi quy Đợt 104: dọn 3 chuỗi hiển thị còn sót 'paradigm' / 'CỰC KỲ BẤT LỢI' ở 3 mô-đun Phu Thê."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_dot104_three_phu_the_copy_clean() -> None:
    lc = (ROOT / "engine/tu_vi/phu_the/lien_cung.py").read_text(encoding="utf-8")
    dv = (ROOT / "engine/tu_vi/dai_van_luu_nien_phu_the.py").read_text(encoding="utf-8")
    pt = (ROOT / "engine/tu_vi/phu_the_partner_traits.py").read_text(encoding="utf-8")

    assert "mở rộng paradigm Trung Châu" not in lc
    assert "mở rộng từ sách Trung Châu Q2 tr.127:" in lc

    assert "CỰC KỲ BẤT LỢI" not in dv
    assert "sách Trung Châu lưu ý nhiều trở lực" in dv

    assert "CỰC KỲ BẤT LỢI" not in pt
    assert "sách Trung Châu lưu ý dễ tổn thương tình cảm" in pt

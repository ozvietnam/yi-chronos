"""Hồi quy Đợt 187 (từ Chuyên khảo 78 & 79):
1. `phu_the/trong_cung.py:172`: làm mềm chuỗi `"dễ ngoại tình"` đang bắn sống `11/32` ca `Tử-Tham`.
2. `phu_the/nen.py:10` & `ngu_uan.py:13`: dọn cụm `"Iron Rule"` khỏi docstring.
3. `paradigm/thap_du.py`: sửa chính tả `"vàn tập" → "vân tập"` (雲集).
"""
from __future__ import annotations

from engine.tu_vi import an_sao, ngu_uan
from engine.tu_vi.paradigm import thap_du
from engine.tu_vi.phu_the import nen, toan_canh


def test_tu_tham_repro_case_no_de_ngoai_tinh() -> None:
    ls = an_sao.cast_la_so(
        lunar_month=1, lunar_day=1, hour_branch="Mão",
        year_stem="Giáp", year_branch="Tý", gender="nam",
    )
    tb = toan_canh.quy_luat_phu_the(ls)["tu_tham_bias"]
    assert tb is not None and tb["bias"] == "duc_tinh"
    assert "THIÊN DỤC TÌNH" in tb["ket_luan"]
    assert "dễ ngoại tình" not in tb["ket_luan"].lower()
    assert "ranh giới rõ ràng" in tb["ket_luan"]


def test_docstrings_clean_and_thap_du_typo_fixed() -> None:
    assert "Iron Rule" not in (nen.__doc__ or "")
    assert "Iron Rule" not in (ngu_uan.__doc__ or "")
    assert "vân tập" in thap_du.THAP_DU_NAMES[9]
    assert "vàn tập" not in thap_du.THAP_DU_NAMES[9]

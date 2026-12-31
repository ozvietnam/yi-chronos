"""Hồi quy Đợt 179 (từ Chuyên khảo 76):
1. `cross_school._safety_forms_all()` & `cau_sach.co_nang()` chặn cả biến thể che dấu kép
   (ký tự ẩn + `_` + `*` như `'t\\u200bự_s*át'` hoặc `'t\\u200bự*s_át'`).
2. `from_birth.cast_chieu_dom_from_birth()` nhận và chuyển tiếp `early_zi` sang `solar_to_lunar`.
3. `chieu_dom_kinh_an_sao.py` ghi đúng `19 sao` và dọn cụm nội bộ `"Iron Rule"`.
"""
from __future__ import annotations

import inspect
from unittest.mock import patch

from engine.tu_vi import cau_sach as cs, chieu_dom_kinh_an_sao as cdk, cross_school, from_birth as fb


def test_safety_forms_all_blocks_mixed_obfuscation() -> None:
    for bad in (
        "tự sát",
        "t\u200bự_s*át",
        "t\u200bự*s_át",
        "tự\u200bs*át",
        "t_ự\u200bs*át",
        "tự_sát",
        "tự*sát",
        "t\u200bự sát",
    ):
        assert cs.co_nang(bad) is True, f"Bỏ lọt câu nặng: {bad!r}"
    assert cross_school.co_benh_nang("t\u200bự_s*át") is True
    # Không báo nhầm các câu an toàn / nghĩa con nuôi
    for safe in (
        "người ôn hòa hiền lành",
        "làm tự tử kế nghiệp",
        "tự tử (嗣子): con nuôi",
    ):
        assert cs.co_nang(safe) is False, f"Báo nhầm câu an toàn: {safe!r}"


def test_cast_chieu_dom_from_birth_forwards_early_zi() -> None:
    sig = inspect.signature(fb.cast_chieu_dom_from_birth)
    assert "early_zi" in sig.parameters
    captured: dict = {}

    class _FakeLunar:
        lunar_year = 1990
        lunar_month = 5
        lunar_day = 15
        is_leap_month = False

    def _fake_solar_to_lunar(solar, early_zi=None):
        captured["early_zi"] = early_zi
        return _FakeLunar()

    for val in (False, True, None):
        with patch("engine.yi_wiki.lich_conversion.solar_to_lunar", side_effect=_fake_solar_to_lunar):
            res = fb.cast_chieu_dom_from_birth(
                birth_datetime_local="1990-06-07 23:30",
                gender="nam",
                early_zi=val,
            )
        assert captured["early_zi"] is val
        assert len(res["stars"]) == 19


def test_chieu_dom_kinh_docstring_19_sao_clean() -> None:
    doc = cdk.__doc__ or ""
    assert "19 sao" in doc
    assert "18 Phi Tinh" not in doc
    assert "Iron Rule" not in doc
    assert "PARALLEL" not in doc
    res = cdk.cast_chieu_dom_kinh("Giáp", "Tý", 4, "Ngọ", "nam")
    assert len(res["stars"]) == 19

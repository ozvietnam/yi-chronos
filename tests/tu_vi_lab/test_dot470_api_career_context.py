"""Kiểm thử tiếp nhận career_context 0-LLM, lọc PII nghiêm ngặt trên BirthInput (`decisions/0062`)."""
from __future__ import annotations

import asyncio
import unicodedata

import pytest
from pydantic import ValidationError

import api.tu_vi_3layer as tv3
from engine.tinh_hoa.career_inner_world import INDUSTRIES_6, ROLES_6


def _fake_render_3_layer(captured: dict):
    def _fn(la_so_input: dict) -> dict:
        captured["la_so_input"] = dict(la_so_input)
        return {
            "lop_1_chuyen_ve_anh": "stub",
            "lop_2_vi_sao": "stub",
            "lop_3_sach_co": {},
            "warnings": [],
            "metadata": {},
        }
    return _fn


def test_birth_input_career_context_backward_compatible(monkeypatch):
    b_none = tv3.BirthInput(birth_datetime_local="1993-04-18T08:30", gender="nam")
    assert b_none.career_context is None

    b_empty = tv3.BirthInput(birth_datetime_local="1993-04-18T08:30", gender="nam", career_context={})
    assert b_empty.career_context is None

    captured: dict = {}
    monkeypatch.setattr(tv3, "render_3_layer", _fake_render_3_layer(captured))
    res = asyncio.run(tv3.render_from_birth(b_none))
    assert "career_context" not in res["la_so_input"]
    assert "career_context" not in captured["la_so_input"]


def test_birth_input_career_context_rejects_non_dict():
    for bad in ("chu_doanh_nghiep", 123, ["cong_nghe"]):
        with pytest.raises(ValidationError):
            tv3.BirthInput(birth_datetime_local="1993-04-18T08:30", gender="nam", career_context=bad)


def test_birth_input_career_context_normalizes_and_strips_extra_pii(monkeypatch):
    role_key = next(iter(ROLES_6))
    ind_key = next(iter(INDUSTRIES_6))
    role_nfd = unicodedata.normalize("NFD", ROLES_6[role_key])
    ind_nfd = unicodedata.normalize("NFD", INDUSTRIES_6[ind_key]["label"])
    b = tv3.BirthInput(
        birth_datetime_local="1993-04-18T08:30",
        gender="nam",
        career_context={
            "role": role_nfd,
            "industry": ind_nfd,
            "company": "CONG_TY_BI_MAT",
            "email": "secret@example.invalid",
            "note": "luong 100 trieu",
        },
    )
    assert b.career_context == {"role": role_key, "industry": ind_key}

    captured: dict = {}
    monkeypatch.setattr(tv3, "render_3_layer", _fake_render_3_layer(captured))
    res = asyncio.run(tv3.render_from_birth(b))
    assert res["la_so_input"]["career_context"] == {"role": role_key, "industry": ind_key}
    assert captured["la_so_input"]["career_context"] == {"role": role_key, "industry": ind_key}
    assert "CONG_TY_BI_MAT" not in str(res["la_so_input"])
    assert "secret@example.invalid" not in str(res["la_so_input"])


def test_birth_input_career_context_unknown_or_bad_types_drop_to_none():
    b_unknown = tv3.BirthInput(
        birth_datetime_local="1993-04-18T08:30",
        gender="nam",
        career_context={"role": "khong_ton_tai", "industry": "la_hoac"},
    )
    assert b_unknown.career_context is None

    b_bad_types = tv3.BirthInput(
        birth_datetime_local="1993-04-18T08:30",
        gender="nam",
        career_context={"role": 999, "industry": {"nested": "x"}},
    )
    assert b_bad_types.career_context is None

    b_too_long = tv3.BirthInput(
        birth_datetime_local="1993-04-18T08:30",
        gender="nam",
        career_context={"role": "x" * 200, "industry": "y" * 200},
    )
    assert b_too_long.career_context is None


def test_birth_input_career_context_alias_fallback_and_inheritance():
    role_key = next(iter(ROLES_6))
    ind_key = next(iter(INDUSTRIES_6))
    other_role = next(k for k in ROLES_6 if k != role_key)

    for bad_primary in ("", 123, True, "invalid", "x" * 100, None):
        b = tv3.BirthInput(
            birth_datetime_local="1993-04-18T08:30",
            gender="nam",
            career_context={"role": bad_primary, "vi_the": role_key, "industry": bad_primary, "nganh": ind_key},
        )
        assert b.career_context == {"role": role_key, "industry": ind_key}

    # Khi khóa chuẩn hợp lệ, ưu tiên khóa chuẩn hơn alias.
    b_pref = tv3.BirthInput(
        birth_datetime_local="1993-04-18T08:30",
        gender="nam",
        career_context={"role": other_role, "vi_the": role_key},
    )
    assert b_pref.career_context == {"role": other_role}

    # NarrativeBirthInput & ChuDeBirthInput kế thừa trọn bộ lọc PII + chuẩn hóa.
    b_nar = tv3.NarrativeBirthInput(
        birth_datetime_local="1993-04-18T08:30",
        gender="nam",
        career_context={"role": "", "vi_the": role_key, "company": "LEAK"},
    )
    assert b_nar.career_context == {"role": role_key}
    b_cd = tv3.ChuDeBirthInput(
        birth_datetime_local="1993-04-18T08:30",
        gender="nam",
        chu_de="su_nghiep",
        career_context={"industry": "invalid", "nganh": ind_key, "email": "x@y.invalid"},
    )
    assert b_cd.career_context == {"industry": ind_key}

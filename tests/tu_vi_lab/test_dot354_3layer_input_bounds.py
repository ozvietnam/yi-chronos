"""Đợt 354 — Khóa biên đầu vào cho các mô hình dữ liệu trong api/tu_vi_3layer.py.

Chặn chuỗi quá dài, danh sách quá lớn, atom_id kiểu bool/âm và nhãn answer lạ;
đồng thời bảo đảm cung_sau_endpoint chuyển tiếp HTTPException và chỉ log warning
cho lỗi dữ liệu đầu vào thay vì stack trace logger.exception.
"""
from __future__ import annotations

import asyncio
import logging

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from api import tu_vi_3layer as L


def test_feedback_input_valid_and_normalization():
    fb = L.FeedbackInput(
        chu_de="su_nghiep",
        atom_id=0,
        sao="Tử Vi",
        cau_hoi="Bạn có thấy hợp khi chủ động dẫn dắt?",
        answer="  DUNG ",
        free_text="Ổn",
    )
    assert fb.atom_id == 0
    assert fb.answer == "dung"
    fb_text_only = L.FeedbackInput(chu_de="gia_dao", free_text="Chia sẻ trải nghiệm.")
    assert fb_text_only.answer is None
    assert fb_text_only.atom_id is None


@pytest.mark.parametrize("bad_atom_id", [True, False, -1, 10**30])
def test_feedback_input_rejects_bool_negative_and_overflow_atom_id(bad_atom_id):
    with pytest.raises(ValidationError):
        L.FeedbackInput(atom_id=bad_atom_id)


@pytest.mark.parametrize("bad_answer", ["", "co", "maybe", 123, True])
def test_feedback_input_rejects_invalid_answer(bad_answer):
    with pytest.raises(ValidationError):
        L.FeedbackInput(answer=bad_answer)


def test_feedback_input_enforces_max_lengths():
    with pytest.raises(ValidationError):
        L.FeedbackInput(chu_de="a" * 65)
    with pytest.raises(ValidationError):
        L.FeedbackInput(sao="a" * 65)
    with pytest.raises(ValidationError):
        L.FeedbackInput(cau_hoi="a" * 501)
    with pytest.raises(ValidationError):
        L.FeedbackInput(free_text="a" * 4001)


def test_birth_and_pair_models_enforce_max_lengths():
    with pytest.raises(ValidationError):
        L.BirthInput(birth_datetime_local="1" * 65)
    with pytest.raises(ValidationError):
        L.BirthInput(birth_datetime_local="1990-05-15T10:30", timezone="a" * 65)
    with pytest.raises(ValidationError):
        L.ChuDeBirthInput(birth_datetime_local="1990-05-15T10:30", chu_de="c" * 65)
    with pytest.raises(ValidationError):
        L.HopHonInput(birth1="1990-05-15T10:30", birth2="1992-03-02T07:00", ten1="x" * 101)
    with pytest.raises(ValidationError):
        L.GiaDaoInput(birth1="1990-05-15T10:30", birth2="1992-03-02T07:00", ten2="y" * 101)
    with pytest.raises(ValidationError):
        L.ThienLuongInput(birth="b" * 65)
    with pytest.raises(ValidationError):
        L.CungSauInput(birth="1990-05-15T10:30", timezone="z" * 65)
    with pytest.raises(ValidationError):
        L.DuyenInput(birth="b" * 65)
    with pytest.raises(ValidationError):
        L.DatTenInput(birth_con="b" * 65)
    with pytest.raises(ValidationError):
        L.LuanConInput(birth_con="1990-05-15T10:30", bo_birth="b" * 65)
    with pytest.raises(ValidationError):
        L.SoSanhInput(
            me={"birth": "1990-05-15T10:30"},
            others=[{"birth": "1992-03-02T07:00"} for _ in range(21)],
        )


def test_so_sanh_accepts_20_and_preserves_legacy_gender():
    inp = L.SoSanhInput(
        me={"birth": "1990-05-15T10:30", "gender": "M", "ten": "A"},
        others=[{"birth": "1992-03-02T07:00", "gender": "F"} for _ in range(20)],
    )
    assert len(inp.others) == 20
    assert inp.me.gender == "M"


def test_cung_sau_reraises_http_exception_and_warns_on_bad_input(monkeypatch, caplog):
    async def boom_http(_birth):
        raise HTTPException(status_code=422, detail="Múi giờ sai.")

    monkeypatch.setattr(L, "render_from_birth", boom_http)
    with pytest.raises(HTTPException) as ei:
        asyncio.run(L.cung_sau_endpoint(L.CungSauInput(birth="1990-05-15T10:30")))
    assert ei.value.status_code == 422
    assert ei.value.detail == "Múi giờ sai."

    async def boom_value(_birth):
        raise ValueError("bad date 1990-05-15")

    monkeypatch.setattr(L, "render_from_birth", boom_value)
    caplog.clear()
    with caplog.at_level(logging.WARNING, logger="api.tu_vi_3layer"):
        with pytest.raises(HTTPException) as ei2:
            asyncio.run(L.cung_sau_endpoint(L.CungSauInput(birth="not-a-date")))
    assert ei2.value.status_code == 422
    assert "bad date" not in ei2.value.detail
    assert "1990-05-15" not in caplog.text
    assert any(r.levelno == logging.WARNING for r in caplog.records)
    assert not any(r.levelno >= logging.ERROR for r in caplog.records)

    async def boom_runtime(_birth):
        raise RuntimeError("server failure")

    monkeypatch.setattr(L, "render_from_birth", boom_runtime)
    with pytest.raises(RuntimeError, match="server failure"):
        asyncio.run(L.cung_sau_endpoint(L.CungSauInput(birth="1990-05-15T10:30")))


def test_cung_sau_valid_smoke_without_db(monkeypatch):
    async def fake_render(_birth):
        return {
            "la_so_input": {
                "can": "canh",
                "chi": "ngo",
                "menh_palace": "dan",
                "than_palace": "than",
                "chinh_tinh_per_palace": {"phuc_duc": ["thien_dong"], "no_boc": ["vu_khuc"]},
                "phu_tinh_per_palace": {},
                "fn_to_chi": {"phuc_duc": "thin", "no_boc": "mui"},
                "tuan_chi": [],
                "triet_chi": [],
            }
        }

    monkeypatch.setattr(L, "render_from_birth", fake_render)
    res = asyncio.run(L.cung_sau_endpoint(L.CungSauInput(birth="1990-05-15T10:30", gender="nam")))
    assert "phuc_duc" in res and "no_boc" in res

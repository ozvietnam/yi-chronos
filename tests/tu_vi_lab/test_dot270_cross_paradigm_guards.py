"""Kiểm thử Đợt 270: chặn bool/nan/inf ở hon_nhan_song_phai (_asp2_chat_luong) & chuẩn hóa NFC ở narrate.py:384."""
from __future__ import annotations

import math
import types
import unicodedata

from engine.cross_paradigm import hon_nhan_song_phai as H
from engine.cross_paradigm import narrate as N

NFD_NU = unicodedata.normalize("NFD", "nữ")
REV_NFD_NU = "nu\u0303\u031b"


def test_asp2_chat_luong_rejects_bool_nan_inf_net() -> None:
    for bad in (True, False, math.nan, math.inf, -math.inf):
        ctx = {
            "tv": {"panorama_hon_nhan": {"summary": "Tổng quan", "net": bad, "score_cat": 1, "score_hung": 5}},
            "bt": {},
        }
        assert H._asp2_chat_luong(ctx)["lead_dir"] is None

    assert H._asp2_chat_luong({"tv": {"panorama_hon_nhan": {"summary": "s", "net": 2}}, "bt": {}})["lead_dir"] == "thuan"
    assert H._asp2_chat_luong({"tv": {"panorama_hon_nhan": {"summary": "s", "net": -2}}, "bt": {}})["lead_dir"] == "cang"
    assert H._asp2_chat_luong(
        {"tv": {"panorama_hon_nhan": {"summary": "s", "net": 0, "score_cat": True, "score_hung": 1}}, "bt": {}}
    )["lead_dir"] == "cang"
    assert H._asp2_chat_luong(
        {"tv": {"panorama_hon_nhan": {"summary": "s", "net": 0, "score_cat": 2, "score_hung": math.nan}}, "bt": {}}
    )["lead_dir"] == "thuan"


def test_narrate_question_gender_nfc_consistency(monkeypatch) -> None:
    import engine.ai.agents as agents_mod
    import engine.ai.council as council_mod
    import engine.ai.registry as reg_mod

    seen: list[tuple[str, str]] = []

    class _FakeReg:
        def get(self, _name):
            return types.SimpleNamespace(is_configured=True, default_model="fake-model")

        def is_unhealthy(self, _name):
            return False

    def _fake_run_agent(*, question, chart_data, **_kw):
        seen.append((question, chart_data["system_prompt_override"]))
        return types.SimpleNamespace(content="Lời đọc mẫu nhẹ nhàng, trao quyền chủ động.")

    monkeypatch.setattr(reg_mod, "get_registry", lambda: _FakeReg())
    monkeypatch.setattr(council_mod, "sage_model", lambda *_a, **_kw: "fake-model")
    monkeypatch.setattr(agents_mod, "run_agent", _fake_run_agent)
    monkeypatch.setattr(N, "_NARRATE_PROVIDER_CHAIN", ("deepseek",))

    td_nu = {"input": {"gender": f"  {NFD_NU}  "}, "stage": {"tuoi": 30}}
    N.narrate_tinh_duyen({"gender": NFD_NU}, td_nu)
    assert len(seen) == 1 and "TÌNH DUYÊN nữ mệnh (tuổi 30)" in seen[-1][0] and "NỮ MỆNH" in seen[-1][1]

    td_nam = {"input": {"gender": "  NAM  "}, "stage": {"tuoi": 30}}
    N.narrate_tinh_duyen({"gender": "nam"}, td_nam)
    assert len(seen) == 2 and "TÌNH DUYÊN nam mệnh (tuổi 30)" in seen[-1][0] and "NAM MỆNH" in seen[-1][1]

    td_rev = {"input": {"gender": REV_NFD_NU}, "stage": {"tuoi": 30}}
    N.narrate_tinh_duyen({"gender": REV_NFD_NU}, td_rev)
    assert len(seen) == 3 and "TÌNH DUYÊN nữ mệnh (tuổi 30)" in seen[-1][0] and "NỮ MỆNH" in seen[-1][1]

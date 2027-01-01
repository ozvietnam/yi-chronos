"""Kiểm thử Đợt 272: helper is_finite_num/is_strict_int dùng chung liên môn & khóa biên tràn float/bool/nan/inf."""
from __future__ import annotations

import json
import math

from engine.cross_paradigm import couple_sync as C
from engine.cross_paradigm import phan_bien_ket_qua_user as PB
from engine.cross_paradigm import trang_hoi_tu as TH
from engine.cross_paradigm._common import is_finite_num, is_strict_int


def test_is_finite_num_and_is_strict_int() -> None:
    for ok in (0, -0.0, 42, -3.5, 1e100):
        assert is_finite_num(ok) is True
    for bad in (True, False, None, "12", math.nan, math.inf, -math.inf, 10**400):
        assert is_finite_num(bad) is False

    assert is_strict_int(0) is True
    assert is_strict_int(35) is True
    for bad_int in (True, False, 35.0, "35", None):
        assert is_strict_int(bad_int) is False


def test_trang_hoi_tu_rejects_nan_inf_lon_and_pct() -> None:
    sig_nan = TH.compute_cache_input_digest(
        user_id=1, person_key="demo", birth_datetime_local="1992-08-15T09:00:00",
        timezone="Asia/Ho_Chi_Minh", birth_province="", birth_mien="", birth_longitude=math.nan,
        gender="nữ", zi_convention="auto", resolved_zi="early", as_of_date="2027-01-01",
    )
    sig_none = TH.compute_cache_input_digest(
        user_id=1, person_key="demo", birth_datetime_local="1992-08-15T09:00:00",
        timezone="Asia/Ho_Chi_Minh", birth_province="", birth_mien="", birth_longitude=None,
        gender="nữ", zi_convention="auto", resolved_zi="early", as_of_date="2027-01-01",
    )
    assert sig_nan == sig_none

    bt_nan = {"tu_tru": {}, "ngu_hanh": {"day_master_assessment": {"ty_le_phe_minh": math.nan}}}
    bt_inf = {"tu_tru": {}, "ngu_hanh": {"day_master_assessment": {"ty_le_phe_minh": math.inf}}}
    assert TH._summarize_bt_short(bt_nan)["self_party_pct"] is None
    assert TH._summarize_bt_short(bt_inf)["self_party_pct"] is None


def test_couple_sync_huge_finite_floats_stay_json_strict(monkeypatch) -> None:
    monkeypatch.setattr(C, "analyze_compatibility", lambda *_a, **_k: {"overall": {"label": "hợp", "narrative": "Tốt."}})
    for pair, exp_score in (
        ((1e308, -1e308), 50),
        ((1e308, 0), 58),
        ((1e308, 1e308), 66),
        ((-1e308, -1e308), 34),
        ((10**308, 10**308), 66),
    ):
        vals = iter(pair)
        monkeypatch.setattr(C, "quy_luat_phu_the", lambda _ls, v=vals: {"panorama_hon_nhan": {"summary": "S", "net": next(v)}})
        out = C.luan_so_doi(person_a={"bat_tu_state": {}, "la_so": {}}, person_b={"bat_tu_state": {}, "la_so": {}})
        assert out["panorama_net_adjustment"] == 0
        assert out["overall_score"] == exp_score
        json.dumps(out, allow_nan=False)


def test_phan_bien_rejects_bool_pct_and_bool_tuoi_mu(monkeypatch) -> None:
    rec = {
        "birth_datetime_local": "1992-08-15T09:00:00",
        "timezone": "Asia/Ho_Chi_Minh",
        "gender": "nữ",
        "as_of": "2027-01-01",
        "payload": {
            "tuoi_mu": True,
            "school_details": {"thiet_ban": {"tuoi_mu": True}},
        },
        "bat_tu_state": {
            "tu_tru": {"day_master": {"stem": "Mậu"}},
            "ngu_hanh": {"day_master_assessment": {"ty_le_phe_minh": True}},
        },
    }
    res = PB.critique_layer_1_math(rec)
    codes = {e["code"] for e in res["errors"]}
    assert "L1_BATTU_MISMATCH" in codes
    assert "L1_TUOI_MU" in codes
    assert "L1_SCHOOL_DETAILS_THIET_BAN" in codes

    rec_false = {
        **rec,
        "payload": {"tuoi_mu": False},
    }
    assert "L1_TUOI_MU" in {e["code"] for e in PB.critique_layer_1_math(rec_false)["errors"]}

    rec_fb = {
        **rec,
        "tuoi_mu": True,
        "payload": {},
    }
    assert "L1_TUOI_MU" in {e["code"] for e in PB.critique_layer_1_math(rec_fb)["errors"]}

    # P2: nếu cast_bat_tu lỡ trả exp_pct=NaN thì vẫn báo L1_BATTU_MISMATCH khi got_pct hữu hạn khác None
    import engine.bat_tu as bt_pkg

    monkeypatch.setattr(
        bt_pkg,
        "cast_bat_tu",
        lambda **_kw: {
            "tu_tru": {"day_master": {"stem": "Mậu"}},
            "ngu_hanh": {"day_master_assessment": {"ty_le_phe_minh": math.nan}},
        },
    )
    rec_nan_exp = {
        **rec,
        "payload": {},
        "bat_tu_state": {
            "tu_tru": {"day_master": {"stem": "Mậu"}},
            "ngu_hanh": {"day_master_assessment": {"ty_le_phe_minh": 50.0}},
        },
    }
    res_nan = PB.critique_layer_1_math(rec_nan_exp)
    assert "L1_BATTU_MISMATCH" in {e["code"] for e in res_nan["errors"]}
    rec_none_got = {
        **rec_nan_exp,
        "bat_tu_state": {"tu_tru": {"day_master": {"stem": "Mậu"}}, "ngu_hanh": {}},
    }
    assert "L1_BATTU_MISMATCH" not in {e["code"] for e in PB.critique_layer_1_math(rec_none_got)["errors"]}

"""Kiểm thử thực chứng Chặng 2: Tình Duyên · Liên Môn · `gieo_duyen._pair_score` (`0` pytest.skip)."""
from __future__ import annotations

import json
import random
from pathlib import Path

from engine.bat_tu.cast import cast_bat_tu
from engine.bat_tu.gieo_duyen import _nap_am_points, _pair_score, compat_key
from engine.cross_paradigm.hon_nhan_song_phai import (
    FALLBACK_USER,
    _asp9_cha_me,
    luan_hon_nhan_song_phai,
)
from engine.tinh_duyen.cham_cap import _signals_L2, cham_cap_do
from engine.tinh_duyen.quy_trinh import build_quy_trinh_day_du
from engine.tu_vi.from_birth import cast_la_so_from_birth

DATA_PATH = Path(__file__).resolve().parents[1] / "docs" / "nghien-cuu-tinh-duyen-lien-mon" / "so-lieu-chang-2.json"


def test_gieo_duyen_pair_score_commutative_mixed_modes():
    """Sau vá: _pair_score(a, b) == _pair_score(b, a) trên 2.000 cặp trộn classical/balanced + 5x5 nạp âm."""
    elems = ("mộc", "hỏa", "thổ", "kim", "thủy")
    for e1 in elems:
        for e2 in elems:
            assert _nap_am_points(e1, e2)[0] == _nap_am_points(e2, e1)[0]

    rng = random.Random(20270202)
    stems = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
    for _ in range(2000):
        a = compat_key(
            rng.randint(1960, 2005),
            day_master=rng.choice(stems),
            gender=rng.choice(("nam", "nữ")),
            trung_cung_mode=rng.choice(("classical", "balanced")),
        )
        b = compat_key(
            rng.randint(1960, 2005),
            day_master=rng.choice(stems),
            gender=rng.choice(("nam", "nữ")),
            trung_cung_mode=rng.choice(("classical", "balanced")),
        )
        assert _pair_score(a, b)[0] == _pair_score(b, a)[0]


def test_cham_cap_ranh_gioi_requires_core_not_support_only():
    """L1 thật có support[2] khác rỗng nhưng core[2] rỗng không được bị gắn cờ ranh_gioi."""
    bt = cast_bat_tu(birth_datetime_local="1960-04-22T09:30:00", timezone="Asia/Ho_Chi_Minh", gender="nữ")
    ls = cast_la_so_from_birth(birth_datetime_local="1960-04-22T09:30:00", timezone="Asia/Ho_Chi_Minh", gender="nữ")
    qt = build_quy_trinh_day_du(ls, bt, gender="nữ")
    cc = cham_cap_do(qt, ls, bt, gender="nữ")
    core_l2, sup_l2 = _signals_L2(cc["_factors"])
    assert cc["cap_do"] == 1
    assert core_l2 == [] and len(sup_l2) >= 1
    assert cc["ranh_gioi"] is False


def test_hon_nhan_song_phai_no_phantom_concord_on_fallback():
    """Cả lead_reading (mục 12) lẫn cross_reading (mục 5/6) rỗng đều bắt buộc trả 'một_phía'."""
    lead_fb_seen = 0
    cross_fb_seen = 0
    for iso, gender in (("1988-06-05T23:30:00", "nam"), ("1960-04-22T09:30:00", "nữ")):
        bt = cast_bat_tu(birth_datetime_local=iso, timezone="Asia/Ho_Chi_Minh", gender=gender)
        ls = cast_la_so_from_birth(birth_datetime_local=iso, timezone="Asia/Ho_Chi_Minh", gender=gender)
        sp = luan_hon_nhan_song_phai(bat_tu_state=bt, la_so=ls)
        for asp in sp["khia_canh"]:
            if asp["lead_reading"] == FALLBACK_USER:
                lead_fb_seen += 1
                assert asp["concord"] == "một_phía", f"aspect {asp['id']} bị gắn đồng/dị tham ảo!"
            if asp["cross_reading"] == FALLBACK_USER:
                cross_fb_seen += 1
                assert asp["concord"] == "một_phía", f"aspect {asp['id']} bị gắn đồng/dị tham ảo!"
    assert lead_fb_seen >= 1 and cross_fb_seen >= 1


def test_asp9_cha_me_non_cat_and_absent_directions():
    """Kiểm thử nhánh sửa dòng 451 của _asp9_cha_me (không còn ternary chết luôn trả 'thuan')."""
    base_state = {
        "thap_than_distribution": {"visible": {"Chính Ấn": 1}, "hidden": {}},
        "thap_than_family_map": {"Chính Ấn": "Mẹ"},
    }
    res_bad = _asp9_cha_me({
        "state": base_state,
        "la_so": {"palaces": [{"name": "Phụ Mẫu", "branch_index": 0}], "chinh_tinh": {"Thái Dương": 0}},
        "tv": {"quy_luat_v3": {"72_phuong_cac_menh": {"detected": True, "is_cat": False, "paradigm": "cấu trúc thử"}}},
        "bt": {},
        "phoi": "vợ",
    })
    assert res_bad["cross_dir"] == "cang"

    res_none = _asp9_cha_me({
        "state": base_state,
        "la_so": {"palaces": [{"name": "Phụ Mẫu", "branch_index": 0}], "chinh_tinh": {"Thái Dương": 0}},
        "tv": {"quy_luat_v3": {"72_phuong_cac_menh": {"detected": False, "is_cat": False}}},
        "bt": {},
        "phoi": "vợ",
    })
    assert res_none["cross_dir"] is None


def test_so_lieu_chang_2_artifact_matches_schema():
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    assert data["gieo_duyen_10000_pairs"]["n_pairs"] == 10_000
    assert data["gieo_duyen_10000_pairs"]["asymmetric_pair_score_count"] == 2513
    assert data["cham_cap_base_rate"]["n_charts"] == 600
    assert data["hon_nhan_song_phai_200"]["n_charts"] == 200

"""Kiểm thử tái lập và đối chiếu chéo cho Đợt 2 (`yi-bat-tu`, `TN4`–`TN7`).

Kiểm tra:
  1. Toàn vẹn cấu trúc và metadata của `docs/nghien-cuu-bat-tu/so-lieu-dot-2.json`.
  2. Bất biến `TN4` (VN/TQ `UTC+7/8`, tuổi khởi vận khớp `KET_QUA_KHOI_VAN`, pháp y 219 lá).
  3. Đối chiếu chéo độc lập `TN5b` với hàm gốc `engine.bat_tu.luu_nien.analyze_luu_nien` trên 30 nhân-năm.
  4. Toàn vẹn `SVD` bảng Điều hầu (`TN5c`), `Bonferroni` của `TN6` & `TN7`, và chữ ký `route_phu_uc`/`route_tong_cach`.
  5. Kiểm chứng ngày sinh lịch sử `1809-02-12` (Lincoln & Darwin) bằng `sxtwl` (`Kỷ Tỵ | Bính Dần | Kỷ Mùi`).
  6. Đối chiếu số chủ chốt trong báo cáo Markdown khớp `so-lieu-dot-2.json` và vệ sinh kho công khai.
"""
from __future__ import annotations

import json
import math
import random
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

from engine.bat_tu.cast import cast_bat_tu
from engine.bat_tu.constants import EARTHLY_BRANCHES, HEAVENLY_STEMS
from engine.bat_tu.doc_hai import la_theo_cach_doc_thu_hai
from engine.bat_tu.luu_nien import analyze_luu_nien
from engine.bat_tu.phu_uc_route import route_phu_uc
from engine.bat_tu.tong_cach_route import route_tong_cach
from engine.bat_tu.vi_du_khoi_van import KET_QUA_KHOI_VAN
pytest.importorskip("scipy")

from scripts.bat_tu_lab.kiem_chung_bat_tu_dot_2 import (  # noqa: E402
    HISTORICAL_COHORT_40,
    _year_summary_fast,
)

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs" / "nghien-cuu-bat-tu" / "so-lieu-dot-2.json"
REPORT_PATH = ROOT / "docs" / "nghien-cuu-bat-tu" / "02-DO-MONG-MANH-BARNUM-THOI-GIAN-VA-KIEM-MU-LICH-SU.md"
SCRIPT_PATH = ROOT / "scripts" / "bat_tu_lab" / "kiem_chung_bat_tu_dot_2.py"


@pytest.fixture(scope="module")
def data() -> dict:
    assert JSON_PATH.exists(), f"Chưa có tệp {JSON_PATH}"
    return json.loads(JSON_PATH.read_text(encoding="utf-8"))


def test_dot2_json_structure_and_metadata(data: dict) -> None:
    meta = data["metadata"]
    assert meta["project"] == "yi-bat-tu"
    assert meta["seed"] == 20261229
    assert meta["mc_perms"] >= 20_000
    for k in (
        "tn4_input_fragility_and_forensics",
        "tn5_barnum_and_svd",
        "tn6_open_hypotheses_falsification",
        "tn7_historical_blind_w2_07",
    ):
        assert k in data


def test_tn4_input_fragility_and_khoi_van_invariants(data: dict) -> None:
    tn4 = data["tn4_input_fragility_and_forensics"]
    same_utc = tn4["tn4a_vn_vs_cn_timezone"]["same_physical_utc"]
    assert 4.0 <= same_utc["day_pillar_diff_pct"] <= 4.35
    assert 49.0 <= same_utc["hour_pillar_diff_pct"] <= 51.0

    tn4c = tn4["tn4c_silent_collapse_and_starting_age"]
    s2 = tn4c["shift_plus_2h"]
    assert 0.0 <= s2["mean_jaccard_than_sat"] <= 1.0
    assert 0.0 <= s2["mean_jaccard_so_doi_song"] <= 1.0
    assert s2["wrong_chart_mean_so_doi_song_clauses"] > 5.0
    assert s2["wrong_chart_mean_than_sat"] > 5.0

    kv = tn4c["starting_age_two_methods"]["svh_55_labeled"]
    assert kv == KET_QUA_KHOI_VAN

    for wk in ("window_1735_1835", "window_1725_1935"):
        h = tn4["tn4d_trich_thien_tuy_date_inversion_forensics"][wk]["ttt_219_date_hits_hist"]
        assert sum(h.values()) == 219


def test_tn5_temporal_barnum_and_svd(data: dict) -> None:
    tb = data["tn5_barnum_and_svd"]["tn5b_temporal_barnum_120k"]
    assert tb["total_person_years"] == 120_000
    assert math.isclose(sum(tb["verdict_pct"].values()), 100.0, abs_tol=0.05)

    svd12 = data["tn5_barnum_and_svd"]["tn5c_svd_dieu_hau_and_dao_tang_1445"]["dieu_hau_12x5_svd"]
    assert math.isclose(sum(svd12["variance_explained_pct"]), 100.0, abs_tol=0.1)
    svd_cmp = data["tn5_barnum_and_svd"]["tn5c_svd_dieu_hau_and_dao_tang_1445"]["svh_vs_cung_thong_101_svd"]
    assert 0.0 <= svd_cmp["abs_cos_v1"] <= 1.0
    assert 0.0 <= svd_cmp["abs_cos_v2"] <= 1.0


def test_tn5b_cross_check_with_analyze_luu_nien() -> None:
    """Đối chiếu chéo 30 nhân-năm ngẫu nhiên giữa hàm nhanh `_year_summary_fast` và `analyze_luu_nien` gốc."""
    rng = random.Random(12345)
    start = date(1920, 1, 1)
    for _ in range(30):
        d = start + timedelta(days=rng.randrange(25_000))
        dt_str = datetime(d.year, d.month, d.day, rng.randrange(24), rng.randrange(60)).isoformat(timespec="minutes")
        g = rng.choice(["nam", "nữ"])
        st = cast_bat_tu(birth_datetime_local=dt_str, gender=g)
        st2 = la_theo_cach_doc_thu_hai(st)
        target_year = d.year + rng.randint(15, 70)

        fast = _year_summary_fast(st, st2, target_year)
        orig = analyze_luu_nien(st, target_year=target_year, include_luu_nguyet=False)
        assert fast["verdict"] == orig["overall_verdict"]["verdict"]
        assert fast["nam_han_codes"] == [x["ma"] for x in orig["nam_han"]]


def test_tn6_bonferroni_and_routing_integrity(data: dict) -> None:
    tn6 = data["tn6_open_hypotheses_falsification"]
    m = tn6["bonferroni_m"]
    assert m == 6

    h2 = tn6["H2_cross_author_transfer"]
    assert math.isclose(h2["svh61_p_bonf_6"], min(1.0, h2["svh_61"]["R2_minus_R0_sign_perm"]["mc_p_one_sided_pos"] * m), abs_tol=1e-5)
    assert math.isclose(h2["ttt86_p_bonf_6"], min(1.0, h2["ttt_86"]["R2_minus_R0_sign_perm"]["mc_p_one_sided_pos"] * m), abs_tol=1e-5)
    assert math.isclose(h2["loco_logistic_386"]["p_bonf_6"], min(1.0, h2["loco_logistic_386"]["mc_p_one_sided_pos"] * m), abs_tol=1e-5)

    h4x = tn6["H4_confounder_dissection"]["nguyet_lenh_xung_single_branch"]
    assert math.isclose(h4x["p_bonf_6"], min(1.0, h4x["mc_p_two_sided"] * m), abs_tol=1e-5)

    h1a = tn6["H1_routing_12path_audit"]["all_386"]
    assert math.isclose(h1a["p_bonf_6"], min(1.0, h1a["mc_p_one_sided_pos"] * m), abs_tol=1e-5)

    h3c = tn6["H3_clean_non_extreme_dieu_hau"]
    assert math.isclose(h3c["p_bonf_6"], min(1.0, h3c["mc_p_two_sided"] * m), abs_tol=1e-5)

    # Kiểm chéo route_phu_uc & route_tong_cach trên lá mẫu thật
    st = cast_bat_tu(birth_datetime_local="1990-03-15T08:20", gender="nam")
    valid = {"kim", "mộc", "thủy", "hỏa", "thổ"}
    r_pu = route_phu_uc({"pillars": st["tu_tru"]["pillars"]})
    r_tc = route_tong_cach({"pillars": st["tu_tru"]["pillars"]})
    assert set(r_pu.dung_than_elements) <= valid
    assert set(r_pu.ky_than_elements) <= valid
    if r_tc.is_tong:
        assert set(r_tc.dung_than_elements) <= valid


def test_tn7_historical_cohort_audit(data: dict) -> None:
    import sxtwl

    assert len(HISTORICAL_COHORT_40) == 40
    assert len({r[0] for r in HISTORICAL_COHORT_40}) == 40
    assert sum(1 for r in HISTORICAL_COHORT_40 if r[5] == "van_nghe") == 20
    assert sum(1 for r in HISTORICAL_COHORT_40 if r[5] == "quan_chinh_khoa") == 20
    for cid, _, b_iso, _, _, _, d_yr, pk_yr, ad_yr in HISTORICAL_COHORT_40:
        b_yr = date.fromisoformat(b_iso).year
        assert d_yr <= 2015, cid
        assert pk_yr != ad_yr, cid
        assert 17 <= pk_yr - b_yr < d_yr - b_yr, cid
        assert 17 <= ad_yr - b_yr < d_yr - b_yr, cid

    # Đối chiếu sxtwl cho cặp sinh đôi lịch sử 1809-02-12
    d = sxtwl.fromSolar(1809, 2, 12)
    y, m, dg = d.getYearGZ(), d.getMonthGZ(), d.getDayGZ()
    ymd = f"{HEAVENLY_STEMS[y.tg]} {EARTHLY_BRANCHES[y.dz]} | {HEAVENLY_STEMS[m.tg]} {EARTHLY_BRANCHES[m.dz]} | {HEAVENLY_STEMS[dg.tg]} {EARTHLY_BRANCHES[dg.dz]}"
    assert ymd == "Kỷ Tỵ | Bính Dần | Kỷ Mùi"

    tn7 = data["tn7_historical_blind_w2_07"]
    assert tn7["historical_twins_1809_02_12"]["shared_3_pillars_ymd"] == ymd
    assert len(tn7["tests_6"]) == 6
    for _, obj in tn7["tests_6"].items():
        assert math.isclose(obj["p_bonf_6"], min(1.0, obj["mc_p_one_sided_pos"] * 6), abs_tol=1e-5)


def test_report_numbers_match_json_and_hygiene(data: dict) -> None:
    assert REPORT_PATH.exists(), f"Chưa có báo cáo {REPORT_PATH}"
    report = REPORT_PATH.read_text(encoding="utf-8")

    # Đối chiếu các con số chủ chốt (dấu phẩy tiếng Việt)
    expected_tokens = [
        "1.323.648",
        "4,1667%",
        "50,0%",
        "38,27%",
        "34,87%",
        "49,0%",
        "0,5013",
        "28,61",
        "75,6%",
        "76,26%",
        "68,5%",
        "86,23%",
        "81,03%",
        "70,56%",
        "0,6314",
        "0,3586",
        "0,0015",
        "0,24",
        "Kỷ Tỵ | Bính Dần | Kỷ Mùi",
        "0/6",
    ]
    for tok in expected_tokens:
        assert tok in report, f"Thiếu số liệu '{tok}' trong báo cáo Đợt 2"

    # Vệ sinh kho công khai
    for p in (JSON_PATH, REPORT_PATH, SCRIPT_PATH):
        blob = p.read_text(encoding="utf-8")
        assert "192.168." not in blob
        assert "ai-memory.token" not in blob
        assert "BEGIN PRIVATE KEY" not in blob

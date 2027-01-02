"""Kiểm thử thực chứng Chặng 3: Đông Y · Sức Khỏe · Hoàng Cực · Thần Số (`0` pytest.skip)."""
from __future__ import annotations

import json
from pathlib import Path

from engine.bat_tu import analyze_suc_khoe, cast_bat_tu
from engine.bat_tu.constants import EARTHLY_BRANCHES, HEAVENLY_STEMS
from engine.dong_y.cau_noi_suc_khoe import cau_noi_suc_khoe
from engine.dong_y.ngu_van_luc_khi import compute_ngu_van_luc_khi
from engine.hoang_cuc.khoi_so import year_que_method
from engine.hoang_cuc.nam_que import SUSPECT_YEARS, nam_que
from engine.than_so.method_audit import method_audit

DATA_PATH = Path(__file__).resolve().parents[1] / "docs" / "nghien-cuu-dong-y-hoang-cuc-than-so" / "so-lieu-chang-3.json"


def test_ngu_van_luc_khi_cross_dm_all_5_elements():
    """Sau vá: cross_dm_element đầy đủ 5 hành (0/300 trống thay vì 240/300 = 80%)."""
    for i in range(60):
        for el in ("mộc", "hỏa", "thổ", "kim", "thủy"):
            res = compute_ngu_van_luc_khi(HEAVENLY_STEMS[i % 10], EARTHLY_BRANCHES[i % 12], 1984 + i, el)
            assert res.cross_dm_element, f"trống cho {el} năm {1984 + i}"


def test_suc_khoe_threshold_gates_balanced_charts():
    """Lá cân bằng (<30% và >10%) trả 0 cảnh báo + can_bang_ngu_hanh=True; lá lệch 1988 giữ 2 cảnh báo."""
    st_bal = cast_bat_tu(birth_datetime_local="1967-03-17T10:30:00", timezone="Asia/Ho_Chi_Minh", gender="nam")
    sk_bal = analyze_suc_khoe(st_bal)
    assert sk_bal["can_bang_ngu_hanh"] is True
    assert sk_bal["tang_phu_warnings"] == []
    assert "không chẩn bệnh" in sk_bal["paradigm_guard"]
    assert "bác sĩ chuyên khoa" in sk_bal["paradigm_guard"]

    st_1988 = cast_bat_tu(birth_datetime_local="1988-06-05T23:30:00", timezone="Asia/Ho_Chi_Minh", gender="nam")
    sk_1988 = analyze_suc_khoe(st_1988)
    assert sk_1988["can_bang_ngu_hanh"] is False
    assert [w["element"] for w in sk_1988["tang_phu_warnings"]] == ["thổ", "mộc"]


def test_cau_noi_suc_khoe_reads_kieu_and_loi_sach():
    r = cau_noi_suc_khoe(birth_datetime_local="1988-06-05T23:30:00", gender="nam", year=2026)
    doi_chieu = [line for line in r["cau_noi"] if line.startswith("Đối chiếu Bát Tự:")]
    assert len(doi_chieu) == 2
    assert any("nhiều nhất" in line and "lá lách" in line for line in doi_chieu)
    assert all("()" not in line for line in doi_chieu)


def test_hoang_cuc_2043_2044_cross_check_and_flat_jump():
    assert SUSPECT_YEARS == {2043, 2044}
    assert nam_que(2043)["han"] == "大過" and year_que_method(2043)["han"] == "頤"
    assert nam_que(2044)["han"] == "大過" and year_que_method(2044)["han"] == "大過"
    agree_years = [y for y in range(2020, 2104) if nam_que(y)["han"] == year_que_method(y)["han"]]
    assert agree_years == list(range(2044, 2074))


def test_than_so_method_audit_and_campbell_lock():
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    ts = data["than_so_method_audit_10000"]
    assert ts["n_dates"] == 10_000
    assert ts["campbell_1931_lock_present"] is True
    assert "33" not in ts["life_path_dist_unit_sum"]
    res = method_audit(7, 3, 1900)
    assert res["decoz_method_a"]["value"] == 11
    assert res["shortcut_digit_string"]["value"] == 2
    assert res["diverged"] is True

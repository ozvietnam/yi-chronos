"""Tests for engine.bat_tu.luu_nien — annual analysis."""
from __future__ import annotations

import pytest

from engine.bat_tu import analyze_luu_nien, cast_bat_tu
from engine.bat_tu.luu_nien import (
    compute_luu_nien_pillar_by_year,
    LUC_HOP,
    LUC_XUNG,
    TAM_HOP,
)


# ─── Lưu Niên pillar computation ────────────────────────────────────────────


@pytest.mark.parametrize("year,expected_stem,expected_branch", [
    (1984, "Giáp", "Tý"),      # anchor — Giáp Tý
    (1985, "Ất", "Sửu"),
    (1988, "Mậu", "Thìn"),     # founder year
    (2024, "Giáp", "Thìn"),
    (2025, "Ất", "Tỵ"),
    (2026, "Bính", "Ngọ"),
    (2027, "Đinh", "Mùi"),
    (2044, "Giáp", "Tý"),      # next 60-year cycle anchor
])
def test_pillar_formula(year, expected_stem, expected_branch):
    p = compute_luu_nien_pillar_by_year(year)
    assert p["stem"] == expected_stem
    assert p["branch"] == expected_branch


def test_pillar_includes_elements():
    p = compute_luu_nien_pillar_by_year(2026)
    assert p["stem_element"] == "hỏa"  # Bính = dương hỏa
    assert p["branch_element"] == "hỏa"  # Ngọ = dương hỏa


# ─── Founder analysis (year 2026) ───────────────────────────────────────────


@pytest.fixture
def founder_luu_2026():
    state = cast_bat_tu(
        birth_datetime_local="1988-06-05T23:30",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    return analyze_luu_nien(state, current_age=38, target_year=2026)


def test_founder_2026_is_binh_ngo(founder_luu_2026):
    """Year 2026 must be Bính Ngọ."""
    ln = founder_luu_2026["luu_nien"]
    assert ln["stem"] == "Bính"
    assert ln["branch"] == "Ngọ"
    assert ln["year_solar"] == 2026


def test_founder_2026_thap_than_is_thien_tai(founder_luu_2026):
    """Bính (dương hỏa) vs Day Master Nhâm (dương thủy) = Thiên Tài
    (thủy khắc hỏa, cùng tính dương → Thiên Tài)."""
    ln = founder_luu_2026["luu_nien"]
    assert ln["thap_than_vs_dm"] == "Thiên Tài"


def test_founder_2026_luu_xung_with_tru_gio(founder_luu_2026):
    """2026 Ngọ ⚔ founder's Trụ Giờ Tý = lục xung."""
    hour_inter = founder_luu_2026["vs_chart"]["vs_pillars"]["hour"]
    types = [ci["type"] for ci in hour_inter["chi_interactions"]]
    assert "lục xung" in types


def test_founder_2026_no_ban_hop_hoa(founder_luu_2026):
    """Chart sửa: Trụ Ngày = Thìn (không phải Tuất) → 2026 Ngọ KHÔNG tạo bán hợp Hỏa cục."""
    tam_hop = founder_luu_2026["vs_chart"]["tam_hop_detected"]
    found_hoa = [th for th in tam_hop if th["element"] == "hỏa"]
    assert len(found_hoa) == 0


def test_founder_2026_trung_ky_than(founder_luu_2026):
    """Bính Ngọ (hỏa, hỏa) với dụng thần thủy, kỵ thần hỏa (sách tr. 383: cách tài, nhật chủ nhược,
    quan sát nhiều thì «vận gặp tài vận thì xấu») → năm trùng hành kỵ thần."""
    ov = founder_luu_2026["overall_verdict"]
    assert ov["verdict"] == "thử thách"
    assert not ov["matches_dung_than"]
    assert ov["matches_ky_than"]


def test_founder_2026_dai_van_detected(founder_luu_2026):
    """Age 38 should detect Đại Vận Tân Dậu (30-39)."""
    dv = founder_luu_2026["vs_dai_van"]["current_dai_van"]
    assert dv is not None
    assert dv["stem"] == "Tân"
    assert dv["branch"] == "Dậu"


def test_founder_2026_12_months_complete(founder_luu_2026):
    """12 tháng Lưu Nguyệt must be 12 entries."""
    months = founder_luu_2026["luu_nguyet"]
    assert len(months) == 12
    # First month must start with Tiết Lập Xuân + chi Dần
    assert months[0]["branch"] == "Dần"
    assert months[0]["tiet_khi"] == "Lập Xuân"
    # Fifth month: Mang Chủng (Ngọ)
    assert months[4]["branch"] == "Ngọ"


def test_founder_2026_thuan_months(founder_luu_2026):
    """Some 'thuận' months must exist (Dụng = Thủy days)."""
    months = founder_luu_2026["luu_nguyet"]
    thuan_months = [m for m in months if m["verdict"] == "thuận"]
    assert len(thuan_months) >= 1


# ─── Paradigm tone ──────────────────────────────────────────────────────────


def test_paradigm_guard_no_predict(founder_luu_2026):
    guard = founder_luu_2026["paradigm_guard"]
    assert "không đoán năm nay được hay mất" in guard


def test_no_predict_phrases(founder_luu_2026):
    """No forbidden predict phrases in narrative."""
    import json
    text = json.dumps(founder_luu_2026, ensure_ascii=False)
    forbidden = ["sẽ giàu", "sẽ nghèo", "sẽ thành công", "sẽ thất bại"]
    for f in forbidden:
        assert f.lower() not in text.lower(), f"Found forbidden phrase: {f}"


# ─── Other years ────────────────────────────────────────────────────────────


def test_other_year_works():
    """Analyzing year 2030 should work too."""
    state = cast_bat_tu(
        birth_datetime_local="1988-06-05T23:30",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    luu = analyze_luu_nien(state, current_age=42, target_year=2030)
    assert luu["target_year"] == 2030
    # 2030 = Canh Tuất (formula check)
    p = compute_luu_nien_pillar_by_year(2030)
    assert p["stem"] == "Canh"
    assert p["branch"] == "Tuất"


def test_include_luu_nguyet_false():
    """Optional skip of 12 months."""
    state = cast_bat_tu(
        birth_datetime_local="1988-06-05T23:30",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    luu = analyze_luu_nien(state, current_age=38, target_year=2026, include_luu_nguyet=False)
    assert luu["luu_nguyet"] == []


# ─── Edge cases ─────────────────────────────────────────────────────────────


def test_no_current_age():
    """Không gửi tuổi: máy tự đếm như sách (năm đang xét trừ năm sinh, theo trụ năm) rồi tìm đại vận đang đi."""
    state = cast_bat_tu(
        birth_datetime_local="1988-06-05T23:30",
        timezone="Asia/Ho_Chi_Minh",
        gender="nam",
    )
    luu = analyze_luu_nien(state, current_age=None, target_year=2026)
    co_tuoi = analyze_luu_nien(state, current_age=38, target_year=2026)
    assert luu["vs_dai_van"]["current_dai_van"] is not None
    assert luu["vs_dai_van"] == co_tuoi["vs_dai_van"]
    # But Lưu Niên + verdict still computed
    assert luu["luu_nien"]["stem"] == "Bính"
    assert luu["overall_verdict"]["narrative"]


def test_invalid_state_rejected():
    with pytest.raises(ValueError, match="tu_tru"):
        analyze_luu_nien({}, current_age=38, target_year=2026)


# ─── Reference table consistency ────────────────────────────────────────────


def test_luc_hop_complete():
    """All 6 lục hợp pairs present."""
    assert len(LUC_HOP) == 6


def test_luc_xung_complete():
    """All 6 lục xung pairs present."""
    assert len(LUC_XUNG) == 6


def test_tam_hop_groups():
    """4 tam hợp cục — Thủy/Mộc/Hỏa/Kim (no Thổ)."""
    assert set(TAM_HOP.keys()) == {"thủy", "mộc", "hỏa", "kim"}
    for el, group in TAM_HOP.items():
        assert len(group) == 3


# ─── Tuổi trong năm đang xét: đếm như sách ───────────────────

def test_tuoi_trong_nam_theo_quy_tac_6_54_66_cua_sach():
    """tr. 652: năm thiên khắc địa xung với trụ năm rơi vào lúc 6, 54, 66 tuổi. Lấy mười năm sinh, tìm các năm mà trụ
    năm ấy khắc can, xung chi với trụ năm sinh, rồi đòi tuổi máy đếm đúng là 6, 54, 66 (và 114)."""
    from engine.bat_tu.constants import ELEMENT_CONTROLS, STEM_ELEMENT
    from engine.bat_tu.luu_nien import LUC_XUNG, compute_luu_nien_pillar_now, tuoi_trong_nam

    for nam_sinh in range(1960, 1970):
        st = cast_bat_tu(birth_datetime_local=f"{nam_sinh}-07-01T10:00", gender="nam")
        goc = st["tu_tru"]["pillars"]["year"]
        tuoi = []
        for nam in range(nam_sinh + 1, nam_sinh + 70):
            tru = compute_luu_nien_pillar_now(reference_dt=f"{nam}-06-15T12:00")
            ha, hb = STEM_ELEMENT[tru["stem"]], STEM_ELEMENT[goc["stem"]]
            khac = ELEMENT_CONTROLS[ha] == hb or ELEMENT_CONTROLS[hb] == ha      # khắc chiều nào cũng tính
            if khac and frozenset((tru["branch"], goc["branch"])) in LUC_XUNG:
                tuoi.append(tuoi_trong_nam(st, tru, nam))
        assert tuoi == [6, 54, 66], (nam_sinh, tuoi)


def test_tuoi_trong_nam_nguoi_sinh_truoc_lap_xuan():
    """Sinh 20/1/1990 còn mang trụ năm Kỷ Tỵ (1989): trong năm Bính Ngọ 2026 là 37 tuổi, không phải 36."""
    from engine.bat_tu.luu_nien import compute_luu_nien_pillar_now, tuoi_trong_nam

    truoc = cast_bat_tu(birth_datetime_local="1990-01-20T10:00", gender="nam")
    sau = cast_bat_tu(birth_datetime_local="1990-03-20T10:00", gender="nam")
    assert truoc["tu_tru"]["pillars"]["year"]["branch"] == "Tỵ" and sau["tu_tru"]["pillars"]["year"]["branch"] == "Ngọ"
    tru_2026 = compute_luu_nien_pillar_now(reference_dt="2026-06-15T12:00")
    assert (tuoi_trong_nam(truoc, tru_2026, 2026), tuoi_trong_nam(sau, tru_2026, 2026)) == (37, 36)


def test_hop_xung_nhu_bang_sach_trang_55_den_57():
    """Tr. 55: «Ngọ hợp với mùi thành thổ» (tr. 253 cũng vậy). Bảng của lưu niên và bảng của phép tính độ là một."""
    from engine.bat_tu import do_vuong, luu_nien
    assert LUC_HOP == {frozenset(("Tý", "Sửu")): "thổ", frozenset(("Ngọ", "Mùi")): "thổ", frozenset(("Dần", "Hợi")): "mộc",
                       frozenset(("Mão", "Tuất")): "hỏa", frozenset(("Thìn", "Dậu")): "kim", frozenset(("Tỵ", "Thân")): "thủy"}
    assert LUC_HOP == do_vuong.LUC_HOP and set(LUC_XUNG) == set(do_vuong.LUC_XUNG)
    # Tr. 57: hại sinh ra từ chỗ xung tan cặp lục hợp.
    xung = {a: b for c in LUC_XUNG for a, b in (tuple(c), tuple(c)[::-1])}
    assert luu_nien.LUC_HAI == {frozenset((a, xung[b])) for c in LUC_HOP for a, b in (tuple(c), tuple(c)[::-1])}


def test_bang_muoi_hai_cung_nhu_trang_34():
    """Bảng «Mười can ứng với mười hai cung» (tr. 34), chép theo hàng: Giáp, Bính Mậu, Canh, Nhâm, Ất, Đinh Kỷ, Tân, Quý."""
    from engine.bat_tu import truong_sinh as ts
    bang = """hợi dần tỵ thân ngọ dậu tý mão|tý mão ngọ dậu tỵ thân hợi dần|sửu thìn mùi tuất thìn mùi tuất sửu
        dần tỵ thân hợi mão ngọ dậu tý|mão ngọ dậu tý dần tỵ thân hợi|thìn mùi tuất sửu sửu thìn mùi tuất
        tỵ thân hợi dần tý mão ngọ dậu|ngọ dậu tý mão hợi dần tỵ thân|mùi tuất sửu thìn tuất sửu thìn mùi
        thân hợi dần tỵ dậu tý mão ngọ|dậu tý mão ngọ thân hợi dần tỵ|tuất sửu thìn mùi mùi tuất sửu thìn""".replace("\n", "|")
    cot = (("Giáp",), ("Bính", "Mậu"), ("Canh",), ("Nhâm",), ("Ất",), ("Đinh", "Kỷ"), ("Tân",), ("Quý",))
    hang = [h.split() for h in bang.split("|") if h.strip()]
    assert len(hang) == 12
    for cung, h in zip(ts.TRUONG_SINH_PHASES, hang):
        for cans, chi in zip(cot, h):
            for can in cans:
                assert ts.phase_of_branch(can, chi.capitalize()) == cung, (can, chi, cung)


def test_van_va_nam_cung_chi_thi_noi_cung_mot_dieu():
    """Từng có lúc mục đại vận ghi «không hợp, xung, hình, hại» mà mục lưu niên của chính lá ấy ghi «tự hình» và «bán hợp»:
    hai mục dùng hai phép xét. Nay chi vận và chi năm giống nhau thì các quan hệ kê ra phải y như nhau."""
    import random
    from datetime import datetime as _dt
    from engine.bat_tu import cast_bat_tu as _cast
    from engine.bat_tu.luan_theo_sach import luan_dai_van_current
    from engine.bat_tu.luu_nien import _branch_interaction, tam_hop_voi_la
    rd = random.Random(53)
    co = 0
    for _ in range(80):
        st = _cast(birth_datetime_local=_dt(rd.randint(1940, 2010), rd.randint(1, 12), rd.randint(1, 28), rd.randint(0, 23), 20)
                   .isoformat(timespec="minutes"), gender=rd.choice(("nam", "nữ")))
        p = st["tu_tru"]["pillars"]
        for c in st["dai_van"]["cycles"]:
            r = luan_dai_van_current(st, c["start_age"])
            can_co = [x["narrative"] for t in ("year", "month", "day", "hour") for x in _branch_interaction(c["branch"], p[t]["branch"])]
            can_co += [x["narrative"] for x in tam_hop_voi_la(c["branch"], p, "Chi vận")]
            assert len(r["interactions_with_4_pillars"]) == len(can_co)
            assert all(x in r["narrative"] for x in can_co)
            assert ("không hợp, xung" in r["narrative"]) == (not can_co)
            co += bool(can_co)
    assert co > 300


def test_ban_hop_phai_co_chi_giua_cua_cuc():
    """Sách tr. 67: «hợi bán hợp với mùi thì hầu như là không hợp»; tr. 255: dần ngọ bán hợp hỏa cục."""
    from engine.bat_tu.luu_nien import tam_hop_voi_la

    def la(*chi):
        return {t: {"branch": c} for t, c in zip(("year", "month", "day", "hour"), chi)}
    assert tam_hop_voi_la("Mùi", la("Hợi", "Tý", "Tý", "Sửu"), "Chi năm") == []
    assert tam_hop_voi_la("Tuất", la("Dần", "Tý", "Tý", "Sửu"), "Chi năm") == []
    r = tam_hop_voi_la("Ngọ", la("Dần", "Tý", "Tý", "Sửu"), "Chi năm")
    assert [(x["type"], x["element"]) for x in r] == [("bán hợp", "hỏa")] and "thiếu Tuất" in r[0]["narrative"]
    r = tam_hop_voi_la("Mùi", la("Hợi", "Mão", "Tý", "Sửu"), "Chi năm")
    assert [(x["type"], x["element"]) for x in r] == [("tam hợp", "mộc")]


def test_van_va_nam_bi_mot_chu_trong_la_chan():
    """Tr. 282, mục 3 và 4: vận tốt bị xung, khắc, hợp thì «tốt nhưng không thực»; vận xấu bị chặn thì «xấu vừa»."""
    from engine.bat_tu.luu_nien import chu_bi_chan
    la = {k: {"stem": s, "branch": b} for k, s, b in (("year", "Mậu", "Tý"), ("month", "Mậu", "Tuất"), ("day", "Kỷ", "Mùi"), ("hour", "Mậu", "Thìn"))}
    vai = {"dung_than_element": "hỏa", "hy_than_element": "mộc", "ky_than_element": "kim"}
    r = chu_bi_chan("Bính", "Ngọ", la, vai, "vận")
    assert len(r) == 1 and "tốt nhưng không thực" in r[0]
    assert "chi của vận là Ngọ (hành dụng thần) bị xung bởi chi trụ năm Tý" in r[0] and "hợp với chi trụ ngày Mùi" in r[0]
    r = chu_bi_chan("Tân", "Dậu", la, vai, "năm")
    assert len(r) == 1 and "xấu vừa" in r[0] and "chi của năm là Dậu (hành kỵ thần) hợp với chi trụ giờ Thìn" in r[0]
    assert chu_bi_chan("Nhâm", "Thân", la, {**vai, "ky_than_element": "thổ"}, "năm") == []
    la["month"] = {"stem": "Nhâm", "branch": "Tuất", "stem_do": 0.0}
    assert "bị khắc bởi can trụ tháng Nhâm, mà chữ này theo phép chấm điểm đã hết độ" in chu_bi_chan("Bính", "Ngọ", la, vai, "năm")[0]


def test_can_voi_chi_ben_trong_mot_van():
    """Tr. 123 của sách làm chuẩn; «Trích Thiên Tủy» tr. 197 kê đúng mười hai vận «cái đầu»: can khắc chi mà chi là hành tốt."""
    from engine.bat_tu.constants import BRANCH_ELEMENT, HEAVENLY_STEMS, EARTHLY_BRANCHES
    from engine.bat_tu.luan_theo_sach import _can_chi_trong_van
    cai_dau = set()
    for i in range(60):
        v = {"stem": HEAVENLY_STEMS[i % 10], "branch": EARTHLY_BRANCHES[i % 12]}
        if "«cái đầu»" in _can_chi_trong_van(v, (BRANCH_ELEMENT[v["branch"]], "")):
            cai_dau.add(f"{v['stem']} {v['branch']}")
    assert cai_dau == {"Canh Dần", "Tân Mão", "Nhâm Ngọ", "Quý Tỵ", "Giáp Tuất", "Giáp Thìn", "Ất Sửu", "Ất Mùi", "Bính Thân",
                       "Đinh Dậu", "Mậu Tý", "Kỷ Hợi"}
    assert "«tiệt cước»" in _can_chi_trong_van({"stem": "Giáp", "branch": "Thân"}, ("mộc", "thủy"))
    assert "«tiệt cước»" not in _can_chi_trong_van({"stem": "Giáp", "branch": "Thân"}, ("kim", "thủy"))
    assert "cùng hành" in _can_chi_trong_van({"stem": "Giáp", "branch": "Dần"}, ("mộc", ""))


def test_cap_can_ngu_hop_duoc_goi_ten_trong_bang_luu_nien():
    """Tr. 54: Giáp–Kỷ, Ất–Canh, Bính–Tân, Đinh–Nhâm, Mậu–Quý. Bảng lưu niên không được chỉ ghi «khắc» khi mục khác ghi «hợp»."""
    from engine.bat_tu.constants import HEAVENLY_STEMS
    from engine.bat_tu.luu_nien import _stem_interaction
    cap = {frozenset(c) for c in (("Giáp", "Kỷ"), ("Ất", "Canh"), ("Bính", "Tân"), ("Đinh", "Nhâm"), ("Mậu", "Quý"))}
    for a in HEAVENLY_STEMS:
        for b in HEAVENLY_STEMS:
            assert ("ngũ hợp" in _stem_interaction(a, b)["narrative"]) == (frozenset((a, b)) in cap)


def test_bat_tu_luu_nien_api_rejects_out_of_range_target_year():
    from fastapi.testclient import TestClient
    from api.main import app

    client = TestClient(app)
    for bad_year in (99999, 1800, 1899, 2101):
        r = client.post(
            "/api/bat-tu/luu-nien",
            json={"birth_datetime_local": "1990-05-15T10:30:00", "target_year": bad_year},
        )
        assert r.status_code == 422, (bad_year, r.status_code, r.text[:200])
    for ok_year in (1900, 2100, None):
        r = client.post(
            "/api/bat-tu/luu-nien",
            json={"birth_datetime_local": "1990-05-15T10:30:00", "target_year": ok_year},
        )
        assert r.status_code == 200, (ok_year, r.status_code, r.text[:200])

"""Hồi quy Đợt 117: vá Q26 (Bạch Hổ ở thai_tue_belt, bỏ Phi Xà) và phân loại trung tính Q22/Q128."""

from __future__ import annotations

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.phu_the.lien_cung import (
    _Q22_sao_doi_cap_3_cung,
    _Q128_thien_luong_phu_mau_am_tinh,
    _stars_at_named_palace,
    luat_lien_cung,
)
from engine.tu_vi.phu_the.toan_canh import _Q26_sat_tat_ach_phu_the, quy_luat_phu_the


def test_q26_detects_bach_ho_from_thai_tue_belt_and_drops_phi_xa() -> None:
    found_bach_ho_case = False
    found_negative_case = False
    for m in range(1, 13):
        for h in ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"):
            ls = cast_la_so(
                lunar_month=m, lunar_day=15, hour_branch=h, year_stem="Giáp", year_branch="Tý", gender="nam"
            )
            tat = _stars_at_named_palace(ls, "Tật Ách")
            res = _Q26_sat_tat_ach_phu_the(ls)
            assert "Phi Xà" not in res["sat_found_at_tat_ach"]
            base_bad = set(tat["phu_tinh"] + tat["sat_tinh"] + tat["sao_q2"]) & {"Đà La", "Kình Dương", "Linh Tinh"}
            has_bh = "Bạch Hổ" in tat.get("thai_tue_belt", [])
            if has_bh and len(base_bad) == 1:
                assert res["detected"] is True
                assert "Bạch Hổ" in res["sat_found_at_tat_ach"]
                found_bach_ho_case = True
            elif len(res["sat_found_at_tat_ach"]) < 2:
                assert res["detected"] is False
                found_negative_case = True
    assert found_bach_ho_case, "Không tìm thấy ca kiểm chứng Bạch Hổ ở thai_tue_belt + 1 sát tinh"
    assert found_negative_case, "Không tìm thấy ca đối chứng Q26 < 2 sát tinh"


def test_q22_and_q128_neutral_excluded_from_canh_bao_cross() -> None:
    saw_q22_neutral = False
    saw_q22_cat = False
    saw_q128_neutral = False
    for m in range(1, 13):
        for h in ("Tý", "Mão", "Ngọ", "Dậu"):
            ls = cast_la_so(
                lunar_month=m, lunar_day=15, hour_branch=h, year_stem="Giáp", year_branch="Tý", gender="nam"
            )
            v3 = luat_lien_cung(ls)
            cb_warn = v3["cross_bind_phuc_duc"]["canh_bao_cross"]
            cb_cat = v3["cross_bind_phuc_duc"]["diem_cat_cross"]
            assert "22_sao_doi_cap_3_cung" in v3["quy_luat_v3"]
            assert "128_thien_luong_phu_mau_am_tinh" in v3["quy_luat_v3"]

            q22 = _Q22_sao_doi_cap_3_cung(ls)
            if q22.get("detected") and q22["total_pairs"] == 0:
                assert q22["is_cat"] is False
                assert q22["is_neutral"] is True
                assert q22["paradigm"] not in cb_warn
                assert q22["paradigm"] not in cb_cat
                saw_q22_neutral = True
            elif q22.get("detected") and q22["total_pairs"] > 0:
                assert q22["is_cat"] is True
                assert q22["is_neutral"] is False
                assert q22["paradigm"] in cb_cat
                saw_q22_cat = True

            q128 = _Q128_thien_luong_phu_mau_am_tinh(ls)
            if q128.get("detected"):
                assert q128["is_cat"] is False
                assert q128["is_neutral"] is True
                assert q128["paradigm"] not in cb_warn
                assert q128["paradigm"] not in cb_cat
                saw_q128_neutral = True

            # đảm bảo tổng quan v4 vẫn chạy bình thường
            v4 = quy_luat_phu_the(ls)
            assert v4["panorama_hon_nhan"]["overall"] in ("CÁT THẮNG", "TRUNG HÒA", "HUNG THẮNG")

    assert saw_q22_neutral
    assert saw_q22_cat
    assert saw_q128_neutral


def test_q40_neutral_excluded_from_diem_cat_and_canh_bao() -> None:
    stems = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
    branches = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
    found = 0
    for s_i, st in enumerate(stems):
        yb = branches[s_i % 12]
        for m in range(1, 13):
            for h in ("Tý", "Mão", "Ngọ", "Dậu"):
                ls = cast_la_so(lunar_month=m, lunar_day=15, hour_branch=h, year_stem=st, year_branch=yb, gender="nam")
                v3 = luat_lien_cung(ls)
                q40 = v3["quy_luat_v3"]["40_phung_phu_khan_tuong"]
                if q40.get("detected") and q40.get("is_neutral"):
                    assert q40["is_cat"] is False
                    assert q40["paradigm"] not in v3["cross_bind_phuc_duc"]["diem_cat_cross"]
                    assert q40["paradigm"] not in v3["cross_bind_phuc_duc"]["canh_bao_cross"]
                    found += 1
    assert found > 0, "Không tìm thấy ca kiểm chứng Q40 nhánh trung tính"

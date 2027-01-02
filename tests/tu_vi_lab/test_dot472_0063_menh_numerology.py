"""Kiểm thử giao thoa 0-LLM Chủ tinh Mệnh × Khát Tâm/Nhân Cách × Nghề 6×6 (`decisions/0063`)."""
from __future__ import annotations

import asyncio
import time

import pytest
from pydantic import ValidationError

import api.tu_vi_3layer as tv3
from engine.atomization.output_filler_v2 import _loi_mo_dau
from engine.tinh_hoa.menh_numerology_resonance import (
    CHU_TINH_MENH_15,
    VALID_NUMS,
    chuan_hoa_numerology_context,
    giao_thoa_menh_than_so,
)

FORBIDDEN = ("nô bộc", "vô phương", "định mệnh an bài", "chết chóc", "mệnh khắc")


def _sample_la_so(star: str | None, birth_year: int = 1993) -> dict:
    ct = {"ty": [star]} if star else {}
    return {
        "can": "quy",
        "chi": "dau",
        "menh_palace": "ty",
        "than_palace": "ngo",
        "gender": "M",
        "birth_year": birth_year,
        "chinh_tinh_per_palace": ct,
        "phu_tinh_per_palace": {},
        "fn_to_chi": {"menh": "ty", "tai_bach": "than", "quan_loc": "thin", "thien_di": "ngo"},
    }


def test_all_15_stars_and_144_pairs_clean_and_fast():
    t0 = time.perf_counter()
    for star_key in CHU_TINH_MENH_15:
        star_arg = None if star_key == "vo_chinh_dieu" else star_key
        ls = _sample_la_so(star_arg)
        out = giao_thoa_menh_than_so({"soul_urge": 11, "personality": 8}, ls)
        assert out is not None and out["chu_tinh_key"] == star_key
        low = (out["loi_giao_thoa_lop_1"] + " " + out["nuoc_di_can_bang"]).lower()
        for bad in FORBIDDEN:
            assert bad not in low, f"Rò từ cấm {bad!r} ở {star_key}"

    ls_dual = _sample_la_so("tu_vi")
    ls_dual["chinh_tinh_per_palace"]["ty"] = ["tu_vi", "thien_phu"]
    for su in sorted(VALID_NUMS):
        for pe in sorted(VALID_NUMS):
            out = giao_thoa_menh_than_so({"soul_urge": su, "personality": pe}, ls_dual)
            assert out is not None
            assert out["chu_tinh_label"] == "Tử Vi đồng cung Thiên Phủ"
            assert isinstance(out["do_venh"], int)
            assert out["loi_giao_thoa_lop_1"]
    elapsed_ms = (time.perf_counter() - t0) * 1000
    assert elapsed_ms < 200  # 159 lượt < 200ms (~< 1.3ms/lượt)


def test_validation_strips_pii_rejects_bool_and_supports_aliases():
    assert chuan_hoa_numerology_context(None) is None
    assert chuan_hoa_numerology_context({"soul_urge": True, "personality": 10}) is None
    assert chuan_hoa_numerology_context({"soul_urge": "7", "personality": 7.0}) is None
    assert chuan_hoa_numerology_context(
        {"soul_urge": 11, "personality": 22, "full_birth_name": "LEAK_NAME", "email": "x@y.invalid"}
    ) == {"soul_urge": 11, "personality": 22}
    assert chuan_hoa_numerology_context(
        {"soul_urge": True, "khat_tam": 9, "personality": 99, "nhan_cach": 33}
    ) == {"soul_urge": 9, "personality": 33}


def test_career_fusion_skipped_for_minor_and_present_for_adult():
    ls_adult = _sample_la_so("vu_khuc", birth_year=1993)
    out_adult = giao_thoa_menh_than_so(
        {"soul_urge": 7, "personality": 3},
        ls_adult,
        career_context={"role": "chu_dn", "industry": "thuong_mai_xnk"},
        la_tre_em=False,
    )
    assert out_adult and "Khi đặt vào vai" in out_adult["loi_giao_thoa_lop_1"]

    ls_kid = _sample_la_so("vu_khuc", birth_year=2015)
    out_kid = giao_thoa_menh_than_so(
        {"soul_urge": 7, "personality": 3},
        ls_kid,
        career_context={"role": "chu_dn", "industry": "thuong_mai_xnk"},
        la_tre_em=True,
    )
    assert out_kid and "Khi đặt vào vai" not in out_kid["loi_giao_thoa_lop_1"]


def test_birth_input_numerology_context_backward_compatible_and_zero_pii(monkeypatch):
    b_none = tv3.BirthInput(birth_datetime_local="1993-04-18T08:30", gender="nam")
    assert b_none.numerology_context is None

    for bad in ("11", 7, [1, 2]):
        with pytest.raises(ValidationError):
            tv3.BirthInput(birth_datetime_local="1993-04-18T08:30", gender="nam", numerology_context=bad)

    captured: dict = {}

    def _stub(lsi: dict) -> dict:
        captured["lsi"] = dict(lsi)
        return {"lop_1_chuyen_ve_anh": "stub", "lop_2_vi_sao": "stub", "lop_3_sach_co": {}, "warnings": [], "metadata": {}}

    monkeypatch.setattr(tv3, "render_3_layer", _stub)
    res_none = asyncio.run(tv3.render_from_birth(b_none))
    assert "numerology_context" not in res_none["la_so_input"]

    b_ok = tv3.BirthInput(
        birth_datetime_local="1993-04-18T08:30",
        gender="nam",
        numerology_context={"soul_urge": 11, "personality": 4, "full_birth_name": "SECRET_NAME"},
    )
    res_ok = asyncio.run(tv3.render_from_birth(b_ok))
    assert res_ok["la_so_input"]["numerology_context"] == {"soul_urge": 11, "personality": 4}
    assert "SECRET_NAME" not in str(captured["lsi"])


def test_output_filler_lop1_renders_0063_resonance():
    ls = _sample_la_so("thai_duong", birth_year=1993)
    ls["numerology_context"] = {"soul_urge": 7, "personality": 1}
    ls["career_context"] = {"role": "quan_ly", "industry": "cong_nghe_san_xuat"}
    text = _loi_mo_dau(ls, "Anh")
    assert "Giao thoa Chủ tinh Mệnh × Khát Tâm/Nhân Cách" in text
    assert "Khát Tâm 7" in text and "Nhân Cách 1" in text
    assert "Điểm cân bằng trong–ngoài tuần này" in text


def test_p2_fixes_grammar_one_sided_career_and_malformed_stars():
    ls = _sample_la_so("tu_vi", birth_year=1993)
    # P2-1: chi_khat_tam không còn cụm gãy "về việc muốn/khát/cần..."
    for su in sorted(VALID_NUMS):
        out_su = giao_thoa_menh_than_so({"soul_urge": su}, ls)
        assert out_su and out_su["muc_venh"] == "chi_khat_tam"
        assert "hướng mạnh về việc" not in out_su["loi_giao_thoa_lop_1"]
    out_pe = giao_thoa_menh_than_so({"personality": 6}, ls)
    assert out_pe and out_pe["muc_venh"] == "chi_nhan_cach"

    # P2-2: career_context 1 chiều sạch dấu · treo & không hiện "Chưa rõ vai trò"
    out_role = giao_thoa_menh_than_so({"soul_urge": 1, "personality": 2}, ls, career_context={"role": "chu_dn"})
    assert out_role and " · )" not in out_role["loi_giao_thoa_lop_1"] and "Chưa rõ" not in out_role["loi_giao_thoa_lop_1"]
    ls_vcd = _sample_la_so(None, birth_year=1993)
    out_ind = giao_thoa_menh_than_so({"soul_urge": 1, "personality": 2}, ls_vcd, career_context={"industry": "thuong_mai_xnk"})
    assert out_ind and "( · " not in out_ind["loi_giao_thoa_lop_1"] and "Chưa rõ" not in out_ind["loi_giao_thoa_lop_1"]

    # P2-3: không crash TypeError khi malformed list, loại vo_chinh_dieu khỏi song tinh, fallback fn_to_chi
    ls_bad = _sample_la_so("tu_vi", birth_year=1993)
    ls_bad["chinh_tinh_per_palace"]["ty"] = 123
    out_bad = giao_thoa_menh_than_so({"soul_urge": 4, "personality": 4}, ls_bad)
    assert out_bad and out_bad["chu_tinh_key"] == "vo_chinh_dieu"

    ls_mix = _sample_la_so("tu_vi", birth_year=1993)
    ls_mix["chinh_tinh_per_palace"]["ty"] = ["vo_chinh_dieu", "tu_vi"]
    out_mix = giao_thoa_menh_than_so({"soul_urge": 4, "personality": 4}, ls_mix)
    assert out_mix and out_mix["chu_tinh_label"] == "Tử Vi"

    ls_fb = _sample_la_so("thien_co", birth_year=1993)
    ls_fb.pop("menh_palace")
    out_fb = giao_thoa_menh_than_so({"soul_urge": 5, "personality": 8}, ls_fb)
    assert out_fb and out_fb["chu_tinh_key"] == "thien_co"


def test_p3_mixed_type_set_and_tom_tat_chu_tinh_menh():
    from engine.tinh_hoa.menh_numerology_resonance import tom_tat_chu_tinh_menh

    ls_mixed = _sample_la_so("tu_vi", birth_year=1993)
    ls_mixed["chinh_tinh_per_palace"]["ty"] = {"tu_vi", 123, "thien_phu"}
    summary = tom_tat_chu_tinh_menh(ls_mixed)
    assert summary["key"] == "thien_phu"
    assert summary["label"] == "Thiên Phủ đồng cung Tử Vi"
    assert set(summary.keys()) == {"key", "label", "axis", "nhip", "diem_cang"}

"""Kiểm thử Đợt 268: khép trọn chuẩn hóa Unicode NFD/hoa-thường/tab-newline cho giới tính ở 6 module cuối của engine/tu_vi/ + khóa P2-1/P3-1/P3-3 của #1318."""
from __future__ import annotations

import types
import unicodedata

from engine.tu_vi import analyzer as analyzer_mod
from engine.tu_vi._gender import norm_gender
from engine.tu_vi.an_sao import dai_van_direction, tieu_han_for_age
from engine.tu_vi.analyzer import Person, TuViAnalyzer
from engine.tu_vi.cross_school import luan_sao_cung
from engine.tu_vi.from_birth import cast_la_so_from_birth
from engine.tu_vi.hoa_linh_phai import cac_loi
from engine.tu_vi.khop_la import la_tu_input
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.nguyet_do import La as NguyetDoLa
from engine.tu_vi.phu_the.lien_cung import _Q135_nam_tu_vi_phu_the_vo_nen_co_su_nghiep
from engine.tu_vi.phu_the.toan_canh import _Q18_thien_ma_da_la_sat_phu
from engine.tu_vi.sao_q3 import bac_si_belt
from engine.tu_vi.vong_doi import giai_doan_song, tin_hieu_nam_xem

NFC_NU = unicodedata.normalize("NFC", "nữ")
NFD_NU = unicodedata.normalize("NFD", "nữ")
REV_NFD_NU = "nu\u0303\u031b"


def test_norm_gender_whitespace_tabs_newlines() -> None:
    assert norm_gender("nữ\tmệnh") == "nữ"
    assert norm_gender("nam\nmệnh") == "nam"
    assert norm_gender(f"{REV_NFD_NU}\nmệnh") == "nữ"
    assert norm_gender("nữ_mệnh", default="") == ""
    assert norm_gender("không nam", default="") == ""


def test_dot267_p2_1_and_p3_3_tightened() -> None:
    ls = cast_la_so_from_birth(birth_datetime_local="1992-08-15T09:00:00", gender="nữ")
    for female_val in ("Nữ", " nữ ", "female", "F", REV_NFD_NU):
        assert _Q18_thien_ma_da_la_sat_phu(ls, female_val).get("note") != "Chỉ áp dụng cho nữ mệnh"
    assert _Q18_thien_ma_da_la_sat_phu(ls, None) == {"detected": False, "note": "Chỉ áp dụng cho nữ mệnh"}

    assert cac_loi("Giáp", "Dần", "Mão", NFD_NU) == cac_loi("Giáp", "Dần", "Mão", NFC_NU)
    assert bac_si_belt(2, "Giáp", NFD_NU) == bac_si_belt(2, "Giáp", NFC_NU)

    pt = next(p for p in ls["palaces"] if p["name"] == "Phu Thê")
    ls_tuvi = {**ls, "chinh_tinh": {**ls["chinh_tinh"], "Tử Vi": pt["branch_index"]}}
    assert _Q135_nam_tu_vi_phu_the_vo_nen_co_su_nghiep({**ls_tuvi, "gender": "male"})["detected"] is True
    assert _Q135_nam_tu_vi_phu_the_vo_nen_co_su_nghiep({**ls_tuvi, "gender": "M"})["detected"] is True
    assert _Q135_nam_tu_vi_phu_the_vo_nen_co_su_nghiep({**ls_tuvi, "gender": "không nam"})["detected"] is False


def test_an_sao_direction_helpers_normalize_case_trim_nfd() -> None:
    assert dai_van_direction("Giáp", "  Nam  ") == dai_van_direction("Giáp", "nam") == +1
    assert dai_van_direction("Giáp", "M") == +1
    assert dai_van_direction("Giáp", NFD_NU) == dai_van_direction("Giáp", NFC_NU) == -1
    assert tieu_han_for_age("Thân", "  NAM ", 5) == tieu_han_for_age("Thân", "nam", 5)
    assert tieu_han_for_age("Thân", NFD_NU, 5) == tieu_han_for_age("Thân", NFC_NU, 5)


def test_nguyet_do_and_khop_la_nfd_gender() -> None:
    ls = cast_la_so_from_birth(birth_datetime_local="1992-08-15T09:00:00", gender="nữ")
    inp = build_la_so_input(ls, NFC_NU)
    assert NguyetDoLa({**inp, "gender": NFD_NU}).gioi == "F"
    assert NguyetDoLa({**inp, "gender": "female"}).gioi == "F"
    assert NguyetDoLa({**inp, "gender": "  Nam  "}).gioi == "M"

    assert la_tu_input({**inp, "gender": NFD_NU})["gioi"] == "F"
    assert la_tu_input({**inp, "gender": REV_NFD_NU})["gioi"] == "F"
    assert la_tu_input({**inp, "gender": "  Nam  "})["gioi"] == "M"
    assert la_tu_input({**inp, "gender": ""})["gioi"] is None


def test_vong_doi_nfd_female_keeps_kim_lau_and_pronoun() -> None:
    assert giai_doan_song(28, NFD_NU) == giai_doan_song(28, NFC_NU)
    assert giai_doan_song(28, "  Nữ  ")["xung_ho"] == "chị"
    assert giai_doan_song(28, "female")["gioi"] == "nu"

    sig_nfc = tin_hieu_nam_xem("Thân", 2028, 28, NFC_NU)
    sig_nfd = tin_hieu_nam_xem("Thân", 2028, 28, NFD_NU)
    assert sig_nfd == sig_nfc
    assert any(s["loai"] == "kim_lau" for s in sig_nfd)
    nam_tuoi = next(s for s in sig_nfd if s["loai"] == "nam_tuoi")
    assert "của chị" in nam_tuoi["nhac"]


def test_cross_school_nfd_gender_matches_nfc(monkeypatch) -> None:
    import sqlite3

    import engine.tu_vi.cross_school as cs_mod
    import engine.tu_vi.cung_sao_mapping as csm_mod

    class _DummyConn:
        def close(self) -> None:
            pass

    sample = [
        {"school": "trung-chau-tu-vi-dau-so-2", "atom_id": 1, "section_id": 1, "confidence": 1.0, "gender": "F"},
        {"school": "trung-chau-tu-vi-dau-so-2", "atom_id": 2, "section_id": 1, "confidence": 1.0, "gender": "M"},
    ]
    monkeypatch.setattr(csm_mod, "build_mapping", lambda: ({("tử_vi", "mệnh"): sample}, {}))
    monkeypatch.setattr(sqlite3, "connect", lambda *_a, **_kw: _DummyConn())
    monkeypatch.setattr(cs_mod, "_fetch_atom_details", lambda _conn, ids: [{"atom_id": i, "text": f"a{i}"} for i in ids])

    res_nfc = luan_sao_cung("Tử Vi", "Mệnh", gender=NFC_NU)
    res_nfd = luan_sao_cung("Tử Vi", "Mệnh", gender=f"  {NFD_NU}  ")
    res_nam = luan_sao_cung("Tử Vi", "Mệnh", gender="  Nam  ")
    res_nam_std = luan_sao_cung("Tử Vi", "Mệnh", gender="nam")
    assert [a["atom_id"] for a in res_nfc["schools"]["trung_chau"]] == [1]
    assert [a["atom_id"] for a in res_nam_std["schools"]["trung_chau"]] == [2]
    assert res_nfd == res_nfc
    assert res_nam == res_nam_std
    assert res_nfd != res_nam


def test_analyzer_phe_menh_sau_batch_call_pronoun(monkeypatch) -> None:
    captured: list[str] = []

    def _fake_goi_chuoi(messages, **_kwargs):
        captured.append(messages[1]["content"])
        return types.SimpleNamespace(
            content='{"k": "ok"}',
            model="fake",
            provider="fake",
            cost_usd=0.0,
            tokens=1,
        )

    monkeypatch.setattr(analyzer_mod, "goi_chuoi", _fake_goi_chuoi)
    secs = [("k", "Tiêu đề", "Gợi ý")]

    a_nam = TuViAnalyzer(
        Person(
            person_key="test-d268-m",
            name="Minh họa",
            birth_datetime_local="1992-08-15T09:00:00",
            gender="  Nam  ",
        )
    )
    a_nam._phe_menh_sau_batch_call(batch_name="b1", sections=secs, base_ctx="CTX")
    assert 'gọi là "chị"' not in captured[-1]
    assert 'Gọi người đọc là "anh".' in captured[-1]

    a_nu = TuViAnalyzer(
        Person(
            person_key="test-d268-f",
            name="Minh họa",
            birth_datetime_local="1992-08-15T09:00:00",
            gender=NFD_NU,
        )
    )
    a_nu._phe_menh_sau_batch_call(batch_name="b1", sections=secs, base_ctx="CTX")
    assert 'Người đọc là nữ: gọi là "chị"' in captured[-1]

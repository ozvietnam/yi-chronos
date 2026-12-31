"""Kiểm chuẩn hóa Unicode NFD / chữ hoa / khoảng trắng cho tham số giới tính (Đợt 210)."""
from __future__ import annotations

import unicodedata

import pytest

from engine.gio_sinh.tim_gio import _chuan_bi, tim
from engine.ha_lac.cast import cast_ha_lac
from engine.ha_lac.quai_assembly import assemble_tien_thien, que_cua_so_5
from engine.thiet_ban.bat_quai_lan import roll_bat_quai_lan
from engine.thiet_ban.lap_so import lap_thiet_ban_so, luu_nien_chain
from engine.tinh_duyen.tuvi_process import doc_tuvi_12_buoc, doc_tuvi_12_buoc_from_birth
from engine.tu_vi.from_birth import cast_la_so_from_birth


def _nfd(s: str) -> str:
    return unicodedata.normalize("NFD", s)


def test_ha_lac_cast_gender_nfd() -> None:
    base_nu = cast_ha_lac(birth_datetime_local="1995-07-15T10:00", gender="nữ")
    for raw in (_nfd("nữ"), " NỮ ", f"  {_nfd('Nữ')}  ", "Female", " F "):
        got = cast_ha_lac(birth_datetime_local="1995-07-15T10:00", gender=raw)
        assert got["tien_thien_quai"] == base_nu["tien_thien_quai"]
        assert got["hau_thien_quai"] == base_nu["hau_thien_quai"]
    base_nam = cast_ha_lac(birth_datetime_local="1995-07-15T10:00", gender="nam")
    for raw in (_nfd("nam"), " Nam ", "MALE", " M "):
        got = cast_ha_lac(birth_datetime_local="1995-07-15T10:00", gender=raw)
        assert got["tien_thien_quai"] == base_nam["tien_thien_quai"]
    for bad in (None, "", "   ", "khong_hop_le"):
        with pytest.raises(ValueError):
            cast_ha_lac(birth_datetime_local="1995-07-15T10:00", gender=bad)  # type: ignore[arg-type]


def test_ha_lac_quai_assembly_gender_nfd() -> None:
    # Trung nguyên (nguyen=1), năm Âm (Tân → year_is_yang=False): Âm nữ → Cấn & thượng=thien.
    assert que_cua_so_5(1, "nữ", False) == "Cấn"
    assert que_cua_so_5(1, _nfd("nữ"), False) == "Cấn"
    assert que_cua_so_5(1, " NỮ ", False) == "Cấn"
    assert que_cua_so_5(1, "Nam", False) == "Khôn"
    assert que_cua_so_5(0, " Nam ", True) == "Cấn"
    assert que_cua_so_5(0, _nfd("nữ"), True) == "Khôn"

    ref_nu = assemble_tien_thien(5, 3, "Tân", "nữ", nguyen=1)
    got_nu = assemble_tien_thien(5, 3, "Tân", f" {_nfd('Nữ')} ", nguyen=1)
    assert got_nu.upper_source == "thien"
    assert got_nu.upper_trigram == ref_nu.upper_trigram == "Cấn"
    assert got_nu.lower_trigram == ref_nu.lower_trigram

    ref_nam = assemble_tien_thien(5, 3, "Tân", "nam", nguyen=1)
    got_nam = assemble_tien_thien(5, 3, "Tân", " Nam ", nguyen=1)
    assert got_nam.upper_source == "dia"
    assert got_nam.lower_trigram == ref_nam.lower_trigram == "Khôn"


def test_tuvi_process_gender_nfd() -> None:
    la_so = cast_la_so_from_birth(birth_datetime_local="1995-07-15T10:00", gender="nữ")
    ref_nu = doc_tuvi_12_buoc(la_so, gender="nữ", as_of_year=2026)
    for raw in (_nfd("nữ"), " NỮ ", f"  {_nfd('Nữ')}  ", "Female", "F", "", None):
        got = doc_tuvi_12_buoc(la_so, gender=raw, as_of_year=2026)  # type: ignore[arg-type]
        assert got["gender"] == "nữ"
        assert got["buoc"] == ref_nu["buoc"]

    ref_nam = doc_tuvi_12_buoc(la_so, gender="nam", as_of_year=2026)
    for raw in (_nfd("nam"), " Nam ", "MALE"):
        got = doc_tuvi_12_buoc(la_so, gender=raw, as_of_year=2026)
        assert got["gender"] == "nam"
        assert got["buoc"] == ref_nam["buoc"]

    from_birth_nfd = doc_tuvi_12_buoc_from_birth(
        birth_datetime_local="1995-07-15T10:00", gender=_nfd("nữ"), as_of_year=2026,
    )
    assert from_birth_nfd["gender"] == "nữ"
    assert from_birth_nfd["buoc"] == ref_nu["buoc"]


def test_gio_sinh_tim_gio_gender_nfd() -> None:
    biet = {"kieu": "gan", "gio": "10:05"}
    ref = tim(ngay="1995-07-15", gioi="nữ", biet=biet, tra_loi={})
    got = tim(ngay="1995-07-15", gioi=f" {_nfd('Nữ')} ", biet=biet, tra_loi={})
    assert got == ref

    ref_prep = _chuan_bi("1995-07-15", "nam", None, biet)
    got_prep = _chuan_bi("1995-07-15", " Nam ", None, biet)
    assert got_prep[1] == ref_prep[1]
    assert got_prep[3] == ref_prep[3]

    for bad in (None, "", "   ", "khong_hop_le"):
        with pytest.raises(ValueError):
            tim(ngay="1995-07-15", gioi=bad, biet=biet)  # type: ignore[arg-type]


def test_thiet_ban_bat_quai_lan_gender_nfd() -> None:
    ref = roll_bat_quai_lan("1924-06-15T16:00", gender="nam")
    for raw in ("Nam", " nam ", _nfd("nam"), "M", "m", "男"):
        got = roll_bat_quai_lan("1924-06-15T16:00", gender=raw)
        assert got["nam_so"] == ref["nam_so"]
        assert got["tam_quai"] == ref["tam_quai"]


def test_thiet_ban_lap_so_gender_nfd() -> None:
    ref = lap_thiet_ban_so("1924-06-15T16:00", "nam")
    for raw in ("Nam", " nam ", _nfd("nam"), "M", "m", "男"):
        got = lap_thiet_ban_so("1924-06-15T16:00", raw)
        assert got["ban_menh_so"] == ref["ban_menh_so"]
        assert got["khao_khac"] == ref["khao_khac"]
        assert got["hau_thien_menh_so"] == ref["hau_thien_menh_so"]

    ln_ref = luu_nien_chain("1924-06-15T16:00", "nam", max_age=5)
    ln_got = luu_nien_chain("1924-06-15T16:00", " Nam ", max_age=5)
    assert ln_got == ln_ref

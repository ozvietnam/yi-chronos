"""Kiểm thử gắn Cặp Hình Tượng Kép đời thường 2027 vào `tue_van_paradigm.classify_van_tue` (Đợt 324)."""

from __future__ import annotations

from engine.bat_tu.tue_van_paradigm import classify_van_tue


def test_classify_van_tue_maps_all_subtypes_to_plain_dual() -> None:
    # Vận Bính khắc Tuế Canh (Hỏa khắc Kim -> chien_van_khac_tue -> chien)
    r_chien = classify_van_tue("Bính", "Dần", "Canh", "Thìn")
    assert r_chien["primary"]["type"] == "chien_van_khac_tue"
    assert r_chien["plain_dual"]["code"] == "chien"
    assert r_chien["tinh_lam_plain"] is None

    # Vận Tý xung Tuế Ngọ (xung)
    r_xung = classify_van_tue("Giáp", "Tý", "Giáp", "Ngọ")
    assert r_xung["primary"]["type"] == "xung"
    assert r_xung["plain_dual"]["code"] == "xung"

    # Vận Ất hợp Tuế Canh (ưu tiên chien_tue_khac_van > hoa, cả hai đều có mặt)
    r_hoa = classify_van_tue("Ất", "Mão", "Canh", "Tỵ")
    assert r_hoa["primary"]["type"] == "chien_tue_khac_van"
    assert r_hoa["plain_dual"]["code"] == "chien"
    assert any(rel["type"] == "hoa" for rel in r_hoa["all_relations"])

    # Tuế vận tịnh lâm (Giáp Tý == Giáp Tý -> dong + tinh_lam_plain)
    r_tl = classify_van_tue("Giáp", "Tý", "Giáp", "Tý")
    assert r_tl["plain_dual"]["code"] == "dong"
    assert r_tl["tinh_lam_plain"] is not None
    assert r_tl["tinh_lam_plain"]["code"] == "tue_van_tinh_lam"
    assert "không phải điềm dữ" in r_tl["tinh_lam_plain"]["dieu_tiet"].lower()


def test_classify_van_tue_normal_pair_has_no_false_alarm() -> None:
    r = classify_van_tue("Giáp", "Dần", "Bính", "Thìn")
    assert r["primary"]["type"] == "binh_thuong"
    assert r["plain_dual"] is None
    assert r["tinh_lam_plain"] is None


def test_classify_van_tue_empty_and_none_do_not_match_trung() -> None:
    for args in (("", "", "", ""), (None, None, None, None), ("Giáp", "", "Giáp", "")):
        r = classify_van_tue(*args)  # type: ignore[arg-type]
        assert r["tinh_lam_plain"] is None
        if not args[0]:
            assert r["primary"]["type"] == "binh_thuong"
            assert r["plain_dual"] is None
        else:
            assert all(rel["type"] != "tot_chi_trung" for rel in r["all_relations"])

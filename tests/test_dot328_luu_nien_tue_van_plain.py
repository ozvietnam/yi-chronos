"""Kiểm thử gắn Cặp Hình Tượng Kép Tuế–Vận vào `luu_nien._evaluate_vs_dai_van` (Đợt 328)."""

from __future__ import annotations

from engine.bat_tu.luu_nien import _evaluate_vs_dai_van


def test_evaluate_vs_dai_van_attaches_plain_dual_and_tinh_lam() -> None:
    # Tuế vận tịnh lâm (Giáp Tý == Giáp Tý)
    res_tl = _evaluate_vs_dai_van(
        {"stem": "Giáp", "branch": "Tý"},
        {"stem": "Giáp", "branch": "Tý", "start_age": 30, "end_age": 39},
    )
    assert res_tl["tue_van_plain"] is not None
    assert res_tl["tue_van_plain"]["code"] == "dong"
    assert res_tl["tinh_lam_plain"] is not None
    assert res_tl["tinh_lam_plain"]["code"] == "tue_van_tinh_lam"
    assert "không phải điềm dữ" in res_tl["tinh_lam_plain"]["dieu_tiet"].lower()

    # Vận Bính Dần khắc Tuế Canh Thìn (chien)
    res_ch = _evaluate_vs_dai_van(
        {"stem": "Canh", "branch": "Thìn"},
        {"stem": "Bính", "branch": "Dần", "start_age": 20, "end_age": 29},
    )
    assert res_ch["tue_van_plain"]["code"] == "chien"
    assert res_ch["tinh_lam_plain"] is None

    # Chưa có đại vận
    res_none = _evaluate_vs_dai_van({"stem": "Giáp", "branch": "Tý"}, None)
    assert res_none["tue_van_plain"] is None
    assert res_none["tinh_lam_plain"] is None

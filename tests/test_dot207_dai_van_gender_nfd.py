"""Kiểm thử Đợt 207: vá lỗi đảo chiều Đại Vận & rơi None kiểm tra vợ-chồng khi nhận 'nữ' NFD."""

from __future__ import annotations

import unicodedata

from engine.bat_tu.compatibility import _spouse_check
from engine.bat_tu.constants import HEAVENLY_STEMS, STEM_POLARITY
from engine.bat_tu.dai_van import determine_direction


def test_determine_direction_all_10_stems_nfd_and_variants() -> None:
    """Đảm bảo đủ 10 Thiên Can × 2 giới khớp giữa NFC, NFD, chữ hoa, khoảng trắng và tiếng Anh."""
    nfd_nu = unicodedata.normalize("NFD", "nữ")
    for stem in HEAVENLY_STEMS:
        yang = STEM_POLARITY[stem] == "dương"
        exp_nam = +1 if yang else -1
        exp_nu = -1 if yang else +1
        stem_nfd = unicodedata.normalize("NFD", stem)
        for g in ("nam", "NAM", " male ", "m"):
            assert determine_direction(stem_nfd, g) == exp_nam
        for g in ("nữ", nfd_nu, f"  {nfd_nu.upper()}  ", "nu", "female", "f"):
            assert determine_direction(stem_nfd, g) == exp_nu

    # Ca thực tế: Ất (Âm) nữ trước vá bị đảo thành -1 khi truyền NFD('nữ')
    assert determine_direction("Ất", nfd_nu) == +1
    assert determine_direction("Đinh", nfd_nu) == +1


def test_spouse_check_handles_nfd_female() -> None:
    """_spouse_check không trả None âm thầm khi chart mang gender='nữ' dạng NFD."""
    chart_nam = {"gender": "nam", "tu_tru": {"day_master": {"element": "Mộc"}}}
    chart_nu_nfd = {
        "gender": unicodedata.normalize("NFD", "nữ"),
        "tu_tru": {"day_master": {"element": "Thổ"}},
    }
    chart_nu_nfc = {
        "gender": "nữ",
        "tu_tru": {"day_master": {"element": "Thổ"}},
    }
    res_nfd = _spouse_check(chart_nam, chart_nu_nfd)
    res_nfc = _spouse_check(chart_nam, chart_nu_nfc)
    assert res_nfd is not None
    assert res_nfd == res_nfc
    assert _spouse_check(chart_nam, {"gender": "nam", "tu_tru": {"day_master": {"element": "Hỏa"}}}) is None

"""Hồi quy đồng bộ bộ lọc an toàn cross_school & cau_sach với ngu_uan."""
from __future__ import annotations

from engine.tu_vi import cau_sach, cross_school


def test_invisible_chars_and_nfkc_blocked() -> None:
    samples = (
        "t\u2060ự sát",
        "t\ufeffự vẫn",
        "t\u034fự hại",
        "t\u180eự\u200esát",
        "t\u200bự\u200bs*át",
        "ｔự\u00a0ｓát",
        "tự\u3000vẫn",
        "t\u200eự_s*át",
        "tự\u202e_\u2060tử",
    )
    for sample in samples:
        assert cross_school.co_benh_nang(sample) is True, sample
        assert cau_sach.co_nang(sample) is True, sample


def test_benign_trat_tu_van_con_and_tu_tu_con_nuoi_preserved() -> None:
    benign = (
        "độ sốc thường nhẹ hơn vì trật tự vẫn còn",
        "trật\u00a0tự\u200bvẫn còn",
        "Tự tử (嗣子) = con nuôi",
        "Tự tử (嗣子): con nuôi",
        "Tự tử (嗣子 = con nuôi)",
        "Tự tử (嗣子: con nuôi)",
        "làm tự tử kế nghiệp",
    )
    for sample in benign:
        assert cross_school.co_benh_nang(sample) is False, sample
        assert cau_sach.co_nang(sample) is False, sample


def test_mixed_benign_and_real_risk_still_blocked() -> None:
    assert cross_school.co_benh_nang("Tự tử (嗣子) = con nuôi nhưng có nguy cơ tự sát") is True
    assert cau_sach.co_nang("trật tự vẫn còn nhưng có cảnh báo tự vẫn") is True

"""Hồi quy đồng bộ bộ lọc an toàn cross_school & cau_sach với ngu_uan."""
from __future__ import annotations

from engine.tu_vi import cau_sach, cross_school


def test_invisible_chars_and_nfkc_blocked_in_sentences() -> None:
    samples = (
        "t\u2060ự sát",
        "t\ufeffự vẫn",
        "t\u034fự hại",
        "t\u180eự\u200esát",
        "nguy cơ t\u180eự\u200esát",
        "có nguy cơ t\u180eự\u200esát cao",
        "bị t\u200bự\u200bs*át nặng",
        "có t\u180eự\u200esát.",
        "lời dặn: t\u180eự\u200esát trong năm",
        "t\u180eự\u200etử ở hạn",
        "sách ghi t\u180eự\u200ehại",
        "có t\u00adự\u00adsát đây",
        "có gieo\u180em\u200eình",
        "có chán\u180es\u200eống",
        "có nhảy\u180es\u200eông",
        "có trầm\u180eh\u200eà",
        "có đầu\u180es\u200eông",
        "có ｔự\u00a0ｓát ở đây",
        "có tự\u3000vẫn",
        "t\u200eự_s*át",
        "tự\u202e_\u2060tử",
    )
    for sample in samples:
        assert cross_school.co_benh_nang(sample) is True, sample
        assert cau_sach.co_nang(sample) is True, sample


def test_all_16_invisible_codepoints_inside_sentence() -> None:
    cps = (
        "\u034f", "\u180e", "\u200b", "\u200c", "\u200d", "\u200e", "\u200f",
        "\u202a", "\u202b", "\u202c", "\u202d", "\u202e", "\u2060", "\ufeff", "\ufe0f", "\u00ad",
    )
    for ch in cps:
        sample = f"có t{ch}ự{ch}sát ở đây"
        assert cross_school.co_benh_nang(sample) is True, repr(sample)
        assert cau_sach.co_nang(sample) is True, repr(sample)


def test_benign_trat_tu_van_con_and_tu_tu_con_nuoi_preserved() -> None:
    benign = (
        "độ sốc thường nhẹ hơn vì trật tự vẫn còn",
        "vì trật  tự vẫn còn nguyên",
        "trật\u00a0tự\u200bvẫn còn",
        "Tự tử (嗣子) = con nuôi",
        "Tự\u200btử (嗣子) = con nuôi",
        "Tự_tử (嗣子) = con nuôi",
        "Tự*tử (嗣子) = con nuôi",
        "Tự tử (嗣子): con nuôi",
        "Tự tử (嗣子 = con nuôi)",
        "Tự tử (嗣子: con nuôi)",
        "làm tự tử kế nghiệp",
    )
    for sample in benign:
        assert cross_school.co_benh_nang(sample) is False, sample
        assert cau_sach.co_nang(sample) is False, sample


def test_mixed_benign_and_real_risk_still_blocked() -> None:
    assert cross_school.co_benh_nang("Tự tử (嗣子) = con nuôi nhưng bị t\u180eự\u200esát") is True
    assert cau_sach.co_nang("trật tự vẫn còn nhưng t\u180eự\u200evẫn") is True
    assert cross_school.co_benh_nang("trật tự vẫn còn nhưng có cảnh báo tự vẫn") is True

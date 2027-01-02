"""Kiểm chứng thấu kính Cái Tôi & Lợi ích 2027 theo 4 nhóm tuổi × 2 giới (`decisions/0060`)."""
from __future__ import annotations

import pytest

from engine.hermes_guard import paradigm_violations
from engine.tinh_hoa.lens_0060 import khop_gioi_va_tuoi_0060, nhom_tuoi_0060, xac_dinh_thau_kinh
import engine.atomization.output_filler_v2 as of


@pytest.mark.parametrize(
    "tuoi,expected_nhom,expected_phong",
    [
        (22, "khoi_lap", False),
        (25, "khoi_lap", False),
        (26, "but_pha", False),
        (33, "but_pha", False),
        (39, "but_pha", False),
        (40, "giu_co_nghiep", False),
        (47, "giu_co_nghiep", False),
        (55, "giu_co_nghiep", False),
        (56, "an_hoa", True),
        (62, "an_hoa", True),
    ],
)
def test_4_nhom_tuoi_va_tu_dong_phong_chu_56_cong(tuoi, expected_nhom, expected_phong):
    assert nhom_tuoi_0060(tuoi) == expected_nhom
    for gioi in ("M", "F"):
        tk = xac_dinh_thau_kinh({"gender": gioi, "chi": "hoi", "dai_van_hien_tai": {"age_mu": tuoi}})
        assert tk["nhom_tuoi"] == expected_nhom
        assert tk["tu_dong_phong_chu"] is expected_phong
        assert tk["co_du_lieu_tuoi"] is True
        assert len(tk["ba_diem_cham"]) == 3
        assert len(tk["tieu_de_4_the"]) == 4
        assert tk["nam_xem"] == 2027 and tk["nam_am_xem"] == "Đinh Mùi"
        for text in [*tk["ba_diem_cham"], tk["loi_ich_2027"], tk["nuoc_di_tuan_nay"], *tk["tieu_de_4_the"].values()]:
            assert "Nô Bộc" not in text
            assert "ADR-" not in text
            assert not paradigm_violations(text), f"Vi phạm ở ({tuoi}, {gioi}): {text}"


def test_khoa_cung_lech_gioi_va_lech_tuoi_tu_mau_that():
    # Mẫu rò thật đo từ wiki.sqlite3 trên 34M-CEO, 33F, 22F/47F/62F
    assert not khop_gioi_va_tuoi_0060(
        "Thái Âm ở cung Tuất, với nữ giới thường thấy khoảng đang hài hòa.", gender="M", tuoi_mu=34,
    )
    assert not khop_gioi_va_tuoi_0060("Nữ mệnh bất hạnh.", gender="M", tuoi_mu=34)
    assert not khop_gioi_va_tuoi_0060("Cùng Thiên Cơ: Vợ có nhan sắc.", gender="F", tuoi_mu=33)
    assert not khop_gioi_va_tuoi_0060(
        "Có sao Thiên Cơ: Nên lấy vợ ít tuổi; trái lại đàn bà nên lấy chồng đứng tuổi.", gender="F", tuoi_mu=22,
    )
    assert not khop_gioi_va_tuoi_0060(
        "Có sao Thiên Cơ: Nên lấy vợ ít tuổi; trái lại đàn bà nên lấy chồng đứng tuổi.", gender="M", tuoi_mu=22,
    )
    assert not khop_gioi_va_tuoi_0060("Trong khoa Tử Vi cung Nô chỉ tôi tớ trong nhà.", gender="F", tuoi_mu=62)
    assert not khop_gioi_va_tuoi_0060("Sướng khổ hậu vận tuổi xế chiều nghỉ hưu yên ổn.", gender="M", tuoi_mu=22)
    assert not khop_gioi_va_tuoi_0060("Khi còn đi học ghế nhà trường, chọn ngành đại học.", gender="F", tuoi_mu=62)

    # Câu trung tính hợp lệ vẫn đi qua đầy đủ
    assert khop_gioi_va_tuoi_0060("Vợ chồng nên lắng nghe và chia sẻ để giữ bền lâu.", gender="M", tuoi_mu=33)
    assert khop_gioi_va_tuoi_0060("Vợ chồng nên lắng nghe và chia sẻ để giữ bền lâu.", gender="F", tuoi_mu=33)
    assert khop_gioi_va_tuoi_0060("Một trai, một gái trong nhà hòa thuận.", gender="F", tuoi_mu=47)
    assert khop_gioi_va_tuoi_0060("Một trai, một gái trong nhà hòa thuận.", gender="M", tuoi_mu=47)


def test_lop_1_dua_cai_toi_va_2027_len_dau_khi_co_tuoi():
    la = {
        "can": "nham", "chi": "than", "menh_palace": "ti", "than_palace": "ti",
        "cuc": "tho_ngu_cuc", "gender": "F",
        "chinh_tinh_per_palace": {"ti": ["thien_tuong"]},
        "fn_to_chi": {"menh": "ti"},
        "dai_van_hien_tai": {"start_age": 25, "end_age": 34, "age_mu": 33, "chi": "ti", "fn": "menh"},
    }
    l1 = of._loi_mo_dau(la, "Chị")
    vi_tri_cai_toi = l1.index("**Góc đọc riêng cho chị (26–39 tuổi, Bứt phá & Dựng nghiệp):**")
    vi_tri_menh = l1.index("**Cung Mệnh**")
    assert vi_tri_cai_toi < vi_tri_menh
    assert "Đinh Mùi 2027" in l1
    assert "Một việc áp dụng ngay tuần này" in l1
    assert "tôi tớ" not in l1.lower()
    for cam in ("Bậc tuổi", "Can = Chi", "KHÔNG", "→", "vòng Thái Tuế", "định mệnh", "tam phương tứ chính", "Tứ Hóa", "hóa Kỵ"):
        assert cam not in l1, cam

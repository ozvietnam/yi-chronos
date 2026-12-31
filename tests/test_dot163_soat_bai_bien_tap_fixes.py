"""Hồi quy Đợt 163 (sửa lỗi thật từ Chuyên khảo 69):
1. soat_bai.vi_tri() mở rộng đủ 8 bảng sao (tách Quan Phủ vòng Bác Sĩ, bỏ Đại Hao trùng tên): 39/61 -> 60/61 sao.
2. soat_bai.loi_can_chi() bắt cả 'Tam hợp Thổ' (không phân biệt hoa/thường).
3. bien_tap.NANG_LOI không chặn oan 'không hề mù quáng', 'điểm mù nhận thức', 'câm lặng', 'điếc không sợ súng'
   nhưng vẫn chặn đủ 'mù lòa', 'bị câm', 'bị điếc', 'bại liệt nửa người'.
"""

from __future__ import annotations

from engine.tu_vi import bien_tap, soat_bai
from engine.tu_vi.an_sao import cast_la_so


def test_soat_bai_vi_tri_covers_60_of_61_stars_and_separates_quan_phu() -> None:
    ls = cast_la_so(
        lunar_month=5, lunar_day=15, hour_branch="Ngọ",
        year_stem="Canh", year_branch="Ngọ", gender="nam",
    )
    vt = soat_bai.vi_tri(ls)
    ten_sao_unique = {soat_bai._chuan(s) for s in soat_bai._TEN_SAO}
    missing = sorted(ten_sao_unique - set(vt))
    assert len(ten_sao_unique) == 61
    assert missing == ["Đại Hao"], f"Kỳ vọng duy nhất Đại Hao bỏ qua vì trùng tên, thực tế thiếu: {missing}"
    assert vt["Quan Phù"] == ls["thai_tue_belt"]["Quan Phù"]
    assert vt["Quan Phủ"] == ls["bac_si_belt"]["Quan Phù"]


def test_soat_bai_tam_hop_tho_case_insensitive() -> None:
    assert any("tam hợp thổ" in e for e in soat_bai.loi_can_chi("Có tam hợp thổ."))
    assert any("tam hợp thổ" in e for e in soat_bai.loi_can_chi("Có Tam hợp Thổ."))


def test_bien_tap_nang_loi_precision_on_idioms() -> None:
    for benign in (
        "không hề mù quáng",
        "điểm mù nhận thức",
        "câm lặng trước khó khăn",
        "điếc không sợ súng",
        "quyết liệt trong công việc",
    ):
        assert not bien_tap.NANG_LOI.search(benign), f"Chặn oan câu lành tính: {benign!r}"

    for severe in (
        "mù lòa cả hai mắt",
        "bị mù bẩm sinh",
        "bị câm từ nhỏ",
        "bị điếc tai trái",
        "bại liệt nửa người",
        "tê liệt chân tay",
    ):
        assert bien_tap.NANG_LOI.search(severe), f"Bỏ lọt cụm bệnh nặng: {severe!r}"

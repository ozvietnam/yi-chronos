"""Hồi quy Đợt 154: làm mềm cổ văn gay gắt ở cung_sau.py và dọn khóa chết/ghi rõ nhịp 4/12 năm ở duyen.py."""

from __future__ import annotations

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.cung_sau import NO, PHUC
from engine.tu_vi.duyen import DAO_HOA_TINH, dao_hoa_van, duyen_ca_nhan
from engine.tu_vi.la_so_input_builder import build_la_so_input


def test_cung_sau_no_and_phuc_softened_without_harsh_phrases() -> None:
    blob_no = " | ".join(NO.values())
    blob_phuc = " | ".join(PHUC.values())
    for bad in (
        "phản phúc khó chơi",
        "luôn bị phản",
        "bội chủ",
        "phản chủ",
        "hay phản",
        "gặp sát nguy hiểm",
        "kẻ hầu người hạ",
        "kẻ dưới",
        "chẳng giúp ích việc gì",
    ):
        assert bad not in blob_no, f"Còn cụm gay gắt trong NO: {bad!r}"
    assert "phận mỏng" not in blob_phuc
    # Vẫn giữ trích dẫn thành ngữ cổ tiêu biểu
    assert "hô một tiếng trăm người thưa" in NO["vu_khuc"]
    assert "nhất hô bách ứng" in NO["liem_trinh"]
    assert "nhất hô bách nặc" in NO["thien_phu"]


def test_duyen_dao_hoa_tinh_no_dead_key_and_base_rate_note() -> None:
    assert "dao_hoa" not in DAO_HOA_TINH
    assert DAO_HOA_TINH == {"hong_loan", "thien_hy", "ham_tri", "thien_rieu", "dai_hao_nien"}

    c = cast_la_so(
        lunar_month=5, lunar_day=15, hour_branch="Ngọ",
        year_stem="Canh", year_branch="Ngọ", gender="nam",
    )
    inp = build_la_so_input(c, "nam")
    dv = dao_hoa_van(inp, 1990, 2026, n_nam=12)
    assert len(dv["nam_co_duyen"]) == 4
    assert "4/12 năm" in dv["ghi_chu"]
    assert "kinh nghiệm cổ nhân" in dv["ghi_chu"]

    dc = duyen_ca_nhan(inp)
    assert dc["xu_huong"] in {"muộn / kén chọn", "thuận / dễ có duyên"}

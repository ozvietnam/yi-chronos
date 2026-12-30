"""Hồi quy Đợt 127: tu_tuc_reader phải nhận mã `ham_tri` từ la_so_input_builder và Việt hóa tên sao GIAM_CON."""

from __future__ import annotations

from engine.tu_vi.tu_tuc_reader import GIAM_CON, read_tu_tuc


def _lsi(chinh_tu_tuc, *, chi="mao", phu=None, vong=None):
    return {
        "chinh_tinh_per_palace": {"tu_tuc": chinh_tu_tuc, chi: chinh_tu_tuc},
        "phu_tinh_per_palace": {chi: phu or []},
        "vong_sao_per_palace": {chi: vong or []},
        "fn_to_chi": {"tu_tuc": chi},
        "tuan_chi": [],
        "triet_chi": [],
    }


def test_tu_tuc_reader_recognizes_ham_tri_as_dao_hong() -> None:
    without = read_tu_tuc(_lsi(["tu_vi"], chi="mao", vong=[]))
    with_ht = read_tu_tuc(_lsi(["tu_vi"], chi="mao", vong=["ham_tri"]))
    assert with_ht["gioi_tinh_con"]["diem_bac"] == without["gioi_tinh_con"]["diem_bac"] + 1.0
    assert "đào-hồng" in with_ht["gioi_tinh_con"]["ly_do"]


def test_tu_tuc_reader_formats_giam_con_in_vietnamese() -> None:
    r = read_tu_tuc(_lsi(["thien_phu"], chi="dan", phu=sorted(GIAM_CON)))
    yt = " ".join(r["so_con"]["yeu_to"])
    for key in GIAM_CON:
        assert key not in yt, f"Còn rò mã nội bộ {key} trong: {yt}"
    for label in ("Cô Thần", "Quả Tú", "Lộc Tồn", "Địa Không", "Địa Kiếp", "Kiếp Sát"):
        assert label in yt, f"Thiếu nhãn Việt {label} trong: {yt}"

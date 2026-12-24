"""Cách cục theo «Dự đoán theo Tứ trụ» (Thiệu Vĩ Hoa), tr. 356–376.

`BANG_SACH` là bảng "ngày … sinh tháng …" chép từ sách (119 ô; sách bỏ sót ô ngày Đinh tháng Thìn),
`VI_DU_DAC_BIET` là các lá sách đưa làm ví dụ cho từng cách đặc biệt. Máy bị so với hai bảng ấy.
Chín ô bản in sai chữ hoặc kê thiếu đã đọc lại theo `cach_cuc.CHO_SACH_LECH` (xem `O_DOC_LAI`).
"""
from __future__ import annotations

import random
from collections import Counter
from datetime import datetime

import pytest

from engine.bat_tu import cast_bat_tu
from engine.bat_tu.cach_cuc import (
    CACH_DETAILS,
    CHO_SACH_LECH,
    CHO_SACH_LECH_DAC_BIET,
    KIEN_LOC,
    KINH_DUONG,
    MOC_DOC_VUONG,
    THAP_THAN_TO_CACH,
    TRANG_O,
    cach_theo_o,
    classify_cach_cuc,
    nhan_cach_dac_biet,
)
from engine.bat_tu.do_vuong import danh_gia_nhat_chu

# (trang, can ngày, chi tháng, "kiến lộc"/"kình dương"/None, ((can lộ, tên cách), …))
BANG_SACH = (
    (356, "Giáp", "Tý", None, (("Quý", "chính ấn"),)),
    (356, "Giáp", "Sửu", None, (("Kỷ", "chính tài"), ("Tân", "chính quan"), ("Quý", "chính ấn"))),
    (356, "Giáp", "Dần", 'kiến lộc', ()),
    (356, "Giáp", "Mão", 'kình dương', ()),
    (356, "Giáp", "Thìn", None, (("Mậu", "thiên tài"), ("Quý", "chính ấn"))),
    (357, "Giáp", "Tỵ", None, (("Bính", "thực thần"), ("Mậu", "thiên tài"), ("Canh", "thất sát"))),
    (357, "Giáp", "Ngọ", None, (("Đinh", "thương quan"), ("Kỷ", "chính tài"))),
    (357, "Giáp", "Mùi", None, (("Kỷ", "chính tài"), ("Đinh", "thương quan"))),
    (357, "Giáp", "Thân", None, (("Canh", "thất sát"), ("Mậu", "thiên tài"), ("Nhâm", "thiên ấn"))),
    (357, "Giáp", "Dậu", None, (("Tân", "chính quan"),)),
    (357, "Giáp", "Tuất", None, (("Mậu", "thiên tài"), ("Tân", "chính quan"), ("Đinh", "thương quan"))),
    (358, "Giáp", "Hợi", None, (("Nhâm", "thiên ấn"),)),
    (358, "Ất", "Tý", None, (("Quý", "thiên ấn"),)),
    (358, "Ất", "Sửu", None, (("Kỷ", "thiên tài"), ("Quý", "thiên ấn"), ("Tân", "thất sát"))),
    (358, "Ất", "Dần", 'kình dương', ()),
    (358, "Ất", "Mão", 'kiến lộc', ()),
    (358, "Ất", "Thìn", None, (("Mậu", "chính tài"), ("Quý", "thiên ấn"))),
    (358, "Ất", "Tỵ", None, (("Bính", "thương quan"), ("Mậu", "chính tài"), ("Canh", "chính quan"))),
    (358, "Ất", "Ngọ", None, (("Đinh", "thực thần"), ("Kỷ", "thiên tài"))),
    (358, "Ất", "Mùi", None, (("Kỷ", "thiên tài"), ("Đinh", "thực thần"))),
    (358, "Ất", "Thân", None, (("Canh", "chính quan"), ("Mậu", "chính tài"), ("Nhâm", "chính ấn"))),
    (358, "Ất", "Dậu", None, (("Tân", "thất sát"),)),
    (358, "Ất", "Tuất", None, (("Mậu", "chính tài"), ("Tân", "thất sát"), ("Đinh", "thực thần"))),
    (359, "Ất", "Hợi", None, (("Nhâm", "chính ấn"),)),
    (359, "Bính", "Tý", None, (("Quý", "chính quan"),)),
    (359, "Bính", "Sửu", None, (("Kỷ", "thương quan"), ("Quý", "chính quan"), ("Tân", "chính tài"))),
    (359, "Bính", "Dần", None, (("Giáp", "thiên ấn"), ("Mậu", "thực thần"))),
    (359, "Bính", "Mão", None, (("Ất", "chính ấn"),)),
    (359, "Bính", "Thìn", None, (("Ất", "chính ấn"), ("Mậu", "thực thần"), ("Quý", "chính quan"))),
    (359, "Bính", "Tỵ", 'kiến lộc', ()),
    (359, "Bính", "Ngọ", 'kình dương', ()),
    (359, "Bính", "Mùi", None, (("Kỷ", "thương quan"), ("Ất", "chính ấn"))),
    (359, "Bính", "Thân", None, (("Canh", "thiên tài"), ("Mậu", "thực thần"), ("Nhâm", "thất sát"))),
    (360, "Bính", "Dậu", None, (("Tân", "chính tài"),)),
    (360, "Bính", "Tuất", None, (("Mậu", "thực thần"), ("Tân", "chính tài"))),
    (360, "Bính", "Hợi", None, (("Nhâm", "thất sát"), ("Giáp", "thiên ấn"))),
    (360, "Đinh", "Tý", None, (("Quý", "thất sát"),)),
    (360, "Đinh", "Sửu", None, (("Kỷ", "thực thần"), ("Quý", "thất sát"), ("Tân", "thiên tài"))),
    (360, "Đinh", "Dần", None, (("Giáp", "chính ấn"), ("Mậu", "thương quan"))),
    (360, "Đinh", "Mão", None, (("Ất", "thiên ấn"),)),
    (360, "Đinh", "Tỵ", 'kình dương', ()),
    (360, "Đinh", "Ngọ", 'kiến lộc', ()),
    (360, "Đinh", "Mùi", None, (("Kỷ", "thực thần"), ("Ất", "thiên ấn"))),
    (360, "Đinh", "Thân", None, (("Canh", "chính tài"), ("Nhâm", "chính quan"), ("Mậu", "thương quan"))),
    (360, "Đinh", "Dậu", None, (("Tân", "thiên tài"),)),
    (360, "Đinh", "Tuất", None, (("Mậu", "thương quan"), ("Tân", "thiên tài"))),
    (361, "Đinh", "Hợi", None, (("Nhâm", "chính quan"), ("Giáp", "chính ấn"))),
    (361, "Mậu", "Tý", None, (("Quý", "chính tài"),)),
    (361, "Mậu", "Sửu", None, (("Quý", "chính tài"), ("Tân", "thương quan"))),
    (361, "Mậu", "Dần", None, (("Giáp", "thất sát"), ("Bính", "thiên ấn"))),
    (361, "Mậu", "Mão", None, (("Ất", "chính quan"),)),
    (361, "Mậu", "Thìn", None, (("Ất", "chính quan"), ("Quý", "chính tài"))),
    (361, "Mậu", "Tỵ", 'kiến lộc', ()),
    (361, "Mậu", "Ngọ", 'kình dương', ()),
    (361, "Mậu", "Mùi", None, (("Đinh", "chính ấn"), ("Ất", "chính quan"))),
    (361, "Mậu", "Thân", None, (("Canh", "thực thần"), ("Nhâm", "thiên tài"))),
    (361, "Mậu", "Dậu", None, (("Tân", "thương quan"),)),
    (362, "Mậu", "Tuất", None, (("Tân", "thương quan"), ("Đinh", "chính ấn"))),
    (362, "Mậu", "Hợi", None, (("Nhâm", "thiên tài"), ("Giáp", "thất sát"))),
    (362, "Kỷ", "Tý", None, (("Quý", "thiên tài"),)),
    (362, "Kỷ", "Sửu", None, (("Tân", "thực thần"), ("Quý", "thiên tài"))),
    (362, "Kỷ", "Dần", None, (("Giáp", "chính quan"), ("Bính", "chính ấn"))),
    (362, "Kỷ", "Mão", None, (("Ất", "thất sát"),)),
    (362, "Kỷ", "Thìn", None, (("Ất", "thất sát"), ("Quý", "thiên tài"))),
    (362, "Kỷ", "Tỵ", 'kình dương', ()),
    (362, "Kỷ", "Ngọ", 'kiến lộc', ()),
    (362, "Kỷ", "Mùi", None, (("Ất", "thất sát"), ("Đinh", "thiên ấn"))),
    (362, "Kỷ", "Thân", None, (("Canh", "thương quan"), ("Nhâm", "chính tài"))),
    (362, "Kỷ", "Dậu", None, (("Tân", "thực thần"),)),
    (362, "Kỷ", "Tuất", None, (("Tân", "thực thần"), ("Đinh", "thiên ấn"))),
    (362, "Kỷ", "Hợi", None, (("Giáp", "chính quan"), ("Nhâm", "chính tài"))),
    (363, "Canh", "Tý", None, (("Quý", "thương quan"),)),
    (363, "Canh", "Sửu", None, (("Kỷ", "chính ấn"), ("Quý", "thương quan"))),
    (363, "Canh", "Dần", None, (("Giáp", "thiên tài"), ("Bính", "thất sát"), ("Mậu", "thiên ấn"))),
    (363, "Canh", "Mão", None, (("Ất", "chính tài"),)),
    (363, "Canh", "Thìn", None, (("Ất", "chính tài"), ("Mậu", "thiên ấn"), ("Quý", "thương quan"))),
    (363, "Canh", "Tỵ", None, (("Bính", "thất sát"), ("Mậu", "thiên ấn"))),
    (363, "Canh", "Ngọ", None, (("Đinh", "chính quan"), ("Kỷ", "chính ấn"))),
    (363, "Canh", "Mùi", None, (("Kỷ", "chính ấn"), ("Ất", "chính tài"), ("Đinh", "chính quan"))),
    (363, "Canh", "Thân", 'kiến lộc', ()),
    (364, "Canh", "Dậu", 'kình dương', ()),
    (364, "Canh", "Tuất", None, (("Mậu", "thiên ấn"), ("Đinh", "chính quan"))),
    (364, "Canh", "Hợi", None, (("Giáp", "thiên tài"), ("Nhâm", "thực thần"))),
    (364, "Tân", "Tý", None, (("Quý", "thực thần"),)),
    (364, "Tân", "Sửu", None, (("Kỷ", "thiên ấn"), ("Quý", "thực thần"))),
    (364, "Tân", "Dần", None, (("Giáp", "chính tài"), ("Bính", "chính quan"), ("Mậu", "chính ấn"))),
    (364, "Tân", "Mão", None, (("Ất", "thiên tài"),)),
    (364, "Tân", "Thìn", None, (("Ất", "thiên tài"), ("Mậu", "chính ấn"), ("Quý", "thực thần"))),
    (364, "Tân", "Tỵ", None, (("Bính", "chính quan"), ("Mậu", "chính ấn"))),
    (364, "Tân", "Ngọ", None, (("Đinh", "thất sát"), ("Kỷ", "thiên ấn"))),
    (364, "Tân", "Mùi", None, (("Kỷ", "thiên ấn"), ("Đinh", "thất sát"), ("Ất", "thiên tài"))),
    (364, "Tân", "Thân", 'kình dương', ()),
    (364, "Tân", "Dậu", 'kiến lộc', ()),
    (364, "Tân", "Tuất", None, (("Mậu", "chính ấn"), ("Đinh", "thất sát"))),
    (365, "Tân", "Hợi", None, (("Giáp", "chính tài"), ("Nhâm", "thương quan"))),
    (365, "Nhâm", "Tý", 'kình dương', ()),
    (365, "Nhâm", "Sửu", None, (("Kỷ", "chính quan"), ("Tân", "chính ấn"))),
    (365, "Nhâm", "Dần", None, (("Giáp", "thực thần"), ("Bính", "thiên tài"), ("Mậu", "thất sát"))),
    (365, "Nhâm", "Mão", None, (("Ất", "thương quan"),)),
    (365, "Nhâm", "Thìn", None, (("Ất", "thương quan"), ("Mậu", "thất sát"))),
    (365, "Nhâm", "Tỵ", None, (("Mậu", "thất sát"), ("Bính", "thiên tài"), ("Canh", "thiên ấn"))),
    (365, "Nhâm", "Ngọ", None, (("Đinh", "chính tài"), ("Kỷ", "chính quan"))),
    (365, "Nhâm", "Mùi", None, (("Kỷ", "chính quan"), ("Đinh", "chính tài"), ("Ất", "thương quan"))),
    (365, "Nhâm", "Thân", None, (("Canh", "thiên ấn"), ("Mậu", "thất sát"))),
    (366, "Nhâm", "Dậu", None, (("Tân", "chính ấn"),)),
    (366, "Nhâm", "Tuất", None, (("Mậu", "thất sát"), ("Đinh", "chính tài"), ("Tân", "chính ấn"))),
    (366, "Nhâm", "Hợi", 'kiến lộc', ()),
    (366, "Quý", "Tý", 'kiến lộc', ()),
    (366, "Quý", "Sửu", None, (("Kỷ", "thất sát"), ("Tân", "thiên ấn"))),
    (366, "Quý", "Dần", None, (("Giáp", "thương quan"), ("Mậu", "chính quan"), ("Bính", "chính tài"))),
    (366, "Quý", "Mão", None, (("Ất", "thực thần"),)),
    (366, "Quý", "Thìn", None, (("Ất", "thực thần"), ("Mậu", "chính quan"))),
    (366, "Quý", "Tỵ", None, (("Bính", "chính tài"), ("Mậu", "chính quan"), ("Canh", "chính ấn"))),
    (366, "Quý", "Ngọ", None, (("Đinh", "thiên tài"), ("Kỷ", "thất sát"))),
    (366, "Quý", "Mùi", None, (("Kỷ", "thất sát"), ("Ất", "thực thần"), ("Đinh", "thiên tài"))),
    (366, "Quý", "Thân", None, (("Canh", "chính ấn"), ("Mậu", "chính quan"))),
    (367, "Quý", "Dậu", None, (("Tân", "thiên ấn"),)),
    (367, "Quý", "Tuất", None, (("Mậu", "chính quan"), ("Đinh", "thiên tài"), ("Tân", "thiên ấn"))),
    (367, "Quý", "Hợi", 'kình dương', ()),
)

# Ô bản in ghi khác với chính các ô bên cạnh của sách: (can ngày, chi tháng, chữ in). Mỗi ô phải có dòng sổ.
O_DOC_LAI = (
    ("Giáp", "Thân", "lộ nhâm thuỷ là cách chính ấn"), ("Bính", "Tuất", "thấu tân kim là cách chính ấn"),
    ("Đinh", "Hợi", "thấu giáp mộc là cách thiên ấn"), ("Canh", "Hợi", "thấu giáp mộc là cách chính tài"),
    ("Tân", "Mùi", "tạp khí của tài"), ("Mậu", "Sửu", "thấu tí thủy"), ("Mậu", "Thân", "thấu quý thuỷ"),
    ("Canh", "Mùi", "thấu kinh hoả"), ("Nhâm", "Tỵ", "cách tiền tài"),
)

VI_DU_DAC_BIET = {
    "khúc trực": ["Quý Mão|Giáp Dần|Giáp Dần|Giáp Tý", "Quý Hợi|Giáp Dần|Ất Mão|Quý Mùi", "Ất Mùi|Kỷ Mão|Giáp Dần|Ất Hợi",
                  "Đinh Hợi|Nhâm Dần|Giáp Tý|Mậu Thìn", "Nhâm Dần|Quý Mão|Giáp Tý|Mậu Thìn"],
    "viêm thượng": ["Đinh Tỵ|Bính Ngọ|Bính Ngọ|Ất Mùi", "Bính Tuất|Giáp Ngọ|Đinh Tỵ|Nhâm Dần", "Giáp Tuất|Bính Dần|Bính Ngọ|Canh Dần",
                    "Giáp Ngọ|Bính Dần|Đinh Mão|Bính Ngọ", "Ất Mùi|Tân Tỵ|Bính Ngọ|Giáp Ngọ"],
    "gia tường": ["Mậu Thìn|Kỷ Mùi|Mậu Thìn|Quý Sửu", "Mậu Thìn|Kỷ Mùi|Kỷ Tỵ|Mậu Thìn", "Kỷ Tỵ|Mậu Thìn|Mậu Tuất|Kỷ Mùi",
                  "Bính Thìn|Mậu Tuất|Kỷ Sửu|Kỷ Tỵ", "Đinh Sửu|Đinh Mùi|Kỷ Sửu|Mậu Thìn"],
    "tòng cách": ["Mậu Thân|Tân Dậu|Canh Tuất|Ất Dậu", "Canh Thân|Tân Dậu|Tân Tỵ|Kỷ Sửu", "Canh Thân|Ất Dậu|Canh Tuất|Ất Dậu",
                  "Mậu Thân|Canh Thân|Tân Dậu|Mậu Tuất", "Mậu Thân|Canh Thân|Canh Thân|Giáp Thân"],
    "nhuận hạ": ["Nhâm Thân|Nhâm Tý|Nhâm Thìn|Canh Tý", "Nhâm Thân|Tân Hợi|Nhâm Tý|Canh Tý", "Nhâm Tý|Quý Sửu|Tân Hợi|Bính Thân",
                 "Nhâm Dần|Nhâm Tý|Đinh Hợi|Quý Sửu", "Tân Hợi|Canh Tý|Quý Sửu|Nhâm Tý"],
    "tòng tài": ["Mậu Tuất|Bính Thìn|Ất Mùi|Bính Tuất"],
    "tòng sát": ["Nhâm Tý|Quý Sửu|Bính Tý|Canh Tý", "Bính Dần|Giáp Ngọ|Canh Ngọ|Bính Tuất"],
    "tòng nhi": ["Ất Tỵ|Bính Tuất|Ất Mùi|Bính Tuất", "Mậu Tý|Tân Dậu|Kỷ Dậu|Nhâm Thân"],
    "hoá mộc": ["Bính Dần|Canh Dần|Đinh Mão|Nhâm Dần", "Giáp Thìn|Đinh Mão|Nhâm Dần|Giáp Thìn"],
    "hoá hỏa": ["Bính Dần|Quý Tỵ|Mậu Thìn|Mậu Ngọ"],
    "hoá thổ": ["Đinh Mùi|Giáp Thìn|Kỷ Dậu|Mậu Thìn", "Mậu Thìn|Bính Thìn|Giáp Tý|Kỷ Sửu"],
    "hoá kim": ["Giáp Thân|Nhâm Thân|Ất Sửu|Canh Thìn", "Mậu Tuất|Tân Dậu|Ất Dậu|Canh Thìn"],
    "hoá thủy": ["Nhâm Tý|Quý Sửu|Tân Hợi|Bính Thân", "Giáp Thìn|Bính Tý|Tân Hợi|Nhâm Thìn"],
}
# Dụng thần sách ghi cho từng cách đặc biệt (tr. 381–382); tòng tài, tòng sát, tòng nhi ghi theo thập thần.
DUNG_THAN_SACH = {"khúc trực": "mộc", "viêm thượng": "hỏa", "gia tường": "thổ", "tòng cách": "kim", "nhuận hạ": "thủy",
                  "hoá mộc": "mộc", "hoá hỏa": "hỏa", "hoá thổ": "thổ", "hoá kim": "kim", "hoá thủy": "thủy"}


def la(chuoi: str) -> dict:
    return {k: {"stem": v.split()[0], "branch": v.split()[1]}
            for k, v in zip(("year", "month", "day", "hour"), chuoi.split("|"))}


def _ten_ngan(ten_cach: str) -> str:
    return ten_cach.split(" cách")[0].lower()


# ─── Cách phổ thông ──────────────────────────────────────────────────────────

def test_bang_sach_du_119_o_va_o_bo_sot_co_ghi_so():
    assert len(BANG_SACH) == 119
    assert len({(c, ch) for _, c, ch, _, _ in BANG_SACH}) == 119
    assert ("Đinh", "Thìn") not in {(c, ch) for _, c, ch, _, _ in BANG_SACH}
    assert TRANG_O["Đinh"][4] == 0
    assert any("đinh sinh tháng thìn" in x["sach"] for x in CHO_SACH_LECH)
    for tr, can, chi, _, _ in BANG_SACH:
        assert TRANG_O[can][("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi").index(chi)] == tr


@pytest.mark.parametrize("trang,can,chi,dac,theo_lo", BANG_SACH)
def test_tung_o_cua_sach(trang, can, chi, dac, theo_lo):
    o = cach_theo_o(can, chi)
    if dac:
        assert o["dac_cach"] == {"kiến lộc": KIEN_LOC, "kình dương": KINH_DUONG}[dac], (trang, can, chi)
        assert not o["theo_can_lo"]
    else:
        assert o["dac_cach"] is None, (trang, can, chi)
        assert {c: _ten_ngan(t) for c, t in o["theo_can_lo"].items()} == dict(theo_lo), (trang, can, chi)


def test_o_ban_in_sai_deu_co_dong_so():
    for can, chi, chu_in in O_DOC_LAI:
        assert any(chu_in in x["sach"] and f"{can.lower()} sinh tháng {chi.lower().replace('ỵ', 'ị')}" in x["sach"].lower()
                   for x in CHO_SACH_LECH), (can, chi)


def test_o_sach_bo_sot_lay_theo_phep_chung():
    o = cach_theo_o("Đinh", "Thìn")
    assert {c: _ten_ngan(t) for c, t in o["theo_can_lo"].items()} == {
        "Mậu": "thương quan", "Ất": "thiên ấn", "Quý": "thất sát"}


def test_can_lo_thi_lay_can_lo():
    """Tr. 357: «Ngày giáp sinh tháng tị, can lộ bính hoả là cách thực thần, lộ mậu thổ là cách thiên tài,
    lộ canh kim là cách thất sát»."""
    co_so = {"year": {"stem": "Quý", "branch": "Dậu"}, "month": {"stem": "Đinh", "branch": "Tỵ"},
             "day": {"stem": "Giáp", "branch": "Tý"}, "hour": {"stem": "Ất", "branch": "Sửu"}}
    for lo, ten in (("Bính", "Thực Thần"), ("Mậu", "Thiên Tài"), ("Canh", "Thất Sát")):
        p = {**co_so, "hour": {"stem": lo, "branch": "Dần"}}
        r = classify_cach_cuc(p, "Giáp")
        assert ten in r["cach_name"] and r["thau"] and r["can_lay_cach"] == lo and r["trang"] == 357
        assert r["confidence"] == "high"


def test_khong_can_nao_lo_thi_noi_ro_sach_de_ngo():
    p = {"year": {"stem": "Quý", "branch": "Dậu"}, "month": {"stem": "Đinh", "branch": "Tỵ"},
         "day": {"stem": "Giáp", "branch": "Tý"}, "hour": {"stem": "Ất", "branch": "Sửu"}}
    r = classify_cach_cuc(p, "Giáp")
    assert not r["thau"] and r["confidence"] == "medium"
    assert r["can_lay_cach"] == "Bính" and "Thực Thần" in r["cach_name"]     # Bính: 18 độ, nhiều nhất trong Tỵ
    assert "tùy đó mà chọn" in r["essence"]


def test_hai_can_cung_lo_thi_ke_ca_hai():
    p = {"year": {"stem": "Canh", "branch": "Dậu"}, "month": {"stem": "Tân", "branch": "Tỵ"},
         "day": {"stem": "Giáp", "branch": "Tý"}, "hour": {"stem": "Bính", "branch": "Dần"}}
    r = classify_cach_cuc(p, "Giáp")
    assert r["can_lay_cach"] == "Bính"
    assert [x["can"] for x in r["cung_lo"]] == ["Canh"]


def test_kien_loc_kinh_duong_theo_loc_cua_can():
    """Đọc cả bảng: chi tháng là lộc của can ngày → kiến lộc; là lộc của can kiếp tài → kình dương."""
    loc = {"Giáp": "Dần", "Ất": "Mão", "Bính": "Tỵ", "Đinh": "Ngọ", "Mậu": "Tỵ", "Kỷ": "Ngọ",
           "Canh": "Thân", "Tân": "Dậu", "Nhâm": "Hợi", "Quý": "Tý"}
    cap = {"Giáp": "Ất", "Ất": "Giáp", "Bính": "Đinh", "Đinh": "Bính", "Mậu": "Kỷ", "Kỷ": "Mậu",
           "Canh": "Tân", "Tân": "Canh", "Nhâm": "Quý", "Quý": "Nhâm"}
    sach = {(c, ch): d for _, c, ch, d, _ in BANG_SACH if d}
    assert len(sach) == 20
    for (can, chi), dac in sach.items():
        assert chi == (loc[can] if dac == "kiến lộc" else loc[cap[can]]), (can, chi, dac)


def test_loi_danh_gia_cua_sach_co_trang():
    assert len(THAP_THAN_TO_CACH) == 10
    for ten in set(THAP_THAN_TO_CACH.values()):
        ct = CACH_DETAILS[ten]
        assert ct["tot"] and ct["xau"] and 367 <= ct["trang_danh_gia"] <= 369


# ─── Cách đặc biệt ───────────────────────────────────────────────────────────

@pytest.mark.parametrize("ten,chuoi", [(t, s) for t, ds in VI_DU_DAC_BIET.items() for s in ds])
def test_vi_du_cach_dac_biet_cua_sach(ten, chuoi):
    p = la(chuoi)
    r = nhan_cach_dac_biet(p, danh_gia_nhat_chu(p))
    assert r is not None, (ten, chuoi)
    cac_ten = [r["name"].lower()] + [x.lower() for x in r["ten_khac"]]
    assert any(ten in t for t in cac_ten), (ten, chuoi, cac_ten)
    assert all(x["dat"] for x in r["dieu_kien"]) and r["trang"] and "tr." in r["nguon"]
    if ten in DUNG_THAN_SACH:
        assert r["dung_than_element"] == DUNG_THAN_SACH[ten]
    assert len({r["dung_than_element"], r["hy_than_element"], r["ky_than_element"]}) == 3
    assert r["ky_than_element"] in r["van_xau"] and r["hy_than_element"] in r["van_tot"]


def test_dung_than_tong_theo_thap_than():
    """Tr. 381: tòng tài lấy thực thương sinh tài; tòng quan sát lấy tài; tòng nhi lấy thực thương."""
    def r(chuoi):
        p = la(chuoi)
        return nhan_cach_dac_biet(p, danh_gia_nhat_chu(p))
    tai = r("Mậu Tuất|Bính Thìn|Ất Mùi|Bính Tuất")      # Ất: thực thương hỏa, tài thổ
    assert (tai["dung_than_element"], tai["hy_than_element"]) == ("hỏa", "thổ")
    sat = r("Nhâm Tý|Quý Sửu|Bính Tý|Canh Tý")          # Bính: tài kim, quan sát thủy
    assert (sat["dung_than_element"], sat["hy_than_element"]) == ("kim", "thủy")
    nhi = r("Mậu Tý|Tân Dậu|Kỷ Dậu|Nhâm Thân")          # Kỷ: thực thương kim, tài thủy, ấn hỏa
    assert (nhi["dung_than_element"], nhi["hy_than_element"], nhi["ky_than_element"]) == ("kim", "thủy", "hỏa")


def test_la_thuong_khong_bi_goi_la_cach_dac_biet():
    """Ba lá sách dùng làm ví dụ tính điểm vượng suy thường (tr. 349–351) không phải cách đặc biệt."""
    for chuoi in ("Ất Dậu|Canh Thìn|Quý Dậu|Mậu Ngọ", "Giáp Ngọ|Đinh Mão|Bính Tuất|Mậu Tuất",
                  "Nhâm Thân|Đinh Mùi|Bính Thân|Tân Mão"):
        p = la(chuoi)
        assert nhan_cach_dac_biet(p, danh_gia_nhat_chu(p)) is None, chuoi


def test_moc_may_dat_duoc_ghi_ro():
    assert MOC_DOC_VUONG == 85.0
    assert len(CHO_SACH_LECH_DAC_BIET) >= 5
    for x in CHO_SACH_LECH + CHO_SACH_LECH_DAC_BIET:
        assert x["sach"] and x["may_doc"] and x["trang"]


def test_nhieu_la_cach_dac_biet_la_phan_nho():
    """Tr. 356: «cách cục phổ thông chiếm phần lớn, cách cục đặc biệt chỉ chiếm một phần nhỏ»."""
    rd = random.Random(20261223)
    dem, pho_thong, lo = Counter(), Counter(), Counter()
    for _ in range(600):
        dt = datetime(rd.randint(1935, 2020), rd.randint(1, 12), rd.randint(1, 28), rd.randint(0, 23), rd.randint(0, 59))
        r = cast_bat_tu(birth_datetime_local=dt.isoformat(timespec="minutes"), gender=rd.choice(["nam", "nữ"]))
        x = r["extreme_pattern"]
        dem[x["pattern_type"] if x else "thường"] += 1
        if x:
            assert all(d["dat"] for d in x["dieu_kien"]) and x["nguon"]
        cc = r["cach_cuc"]
        assert cc["cach_name"] in CACH_DETAILS and cc["nguon"] and cc["essence"]
        pho_thong[cc["cach_name"]] += 1
        lo[cc["thau"]] += 1
    assert dem["thường"] / 600 > 0.85
    assert len(pho_thong) == 10 and max(pho_thong.values()) / 600 < 0.25
    assert lo[True] > 100 and lo[False] > 100

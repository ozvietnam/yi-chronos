"""Kiểm thử Đợt 57: `muc_trung_chau_q2.json` đủ `168/168` cặp `(cung, sao)` & `y_mo_cua.json` mở khóa 3 ý mới + sửa `1045654`."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

CH_14 = [
    "tu_vi", "thien_co", "thai_duong", "vu_khuc", "thien_dong", "liem_trinh",
    "thien_phu", "thai_am", "tham_lang", "cu_mon", "thien_tuong", "thien_luong",
    "that_sat", "pha_quan",
]
PAL_12 = [
    "menh", "huynh_de", "phu_the", "tu_tuc", "tai_bach", "tat_ach",
    "thien_di", "no_boc", "quan_loc", "dien_trach", "phuc_duc", "phu_mau",
]


def test_muc_trung_chau_q2_full_228_entries_and_168_ch5_pairs() -> None:
    d = json.loads((ROOT / "data/tu_vi/muc_trung_chau_q2.json").read_text(encoding="utf-8"))
    muc = d["muc"]
    assert len(muc) == 228
    pages = [m["trang"] for m in muc]
    assert all(b >= a for a, b in zip(pages, pages[1:]))
    ch5 = [m for m in muc if m["muc"].startswith("5.")]
    assert len(ch5) == 168
    covered = {(m["cung"], s) for m in ch5 for s in m["sao"]}
    assert covered == {(p, s) for p in PAL_12 for s in CH_14}
    by_muc = {m["muc"]: m for m in ch5}
    for code, pg, sao, cung in (
        ("5.2.8", 562, "thai_am", "huynh_de"),
        ("5.4.9", 635, "tham_lang", "tu_tuc"),
        ("5.6.11", 712, "thien_tuong", "tat_ach"),
        ("5.11.12", 864, "thien_luong", "phuc_duc"),
        ("5.11.13", 865, "that_sat", "phuc_duc"),
    ):
        assert by_muc[code] == {"muc": code, "trang": pg, "sao": [sao], "cung": cung}


def test_y_mo_cua_unlocked_3_and_fixed_1045654() -> None:
    y = json.loads((ROOT / "data/tu_vi/y_mo_cua.json").read_text(encoding="utf-8"))["y"]
    assert len(y) == 414
    assert y["1044294"]["muc"] == "5.2.8" and y["1044294"]["sao"] == ["thai_am"]
    assert y["1047651"]["muc"] == "5.11.12" and y["1047651"]["sao"] == ["thien_luong"]
    assert y["1047675"]["muc"] == "5.11.13" and y["1047675"]["sao"] == ["that_sat"]
    assert y["1045654"]["cap"] == [["thai_am", "thien_dong"]]

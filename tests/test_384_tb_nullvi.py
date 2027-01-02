# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy [384-TB-NULLVI-01]: 5 ô `vi: null` trên 4 API Thiết Bản (số để trống `sach-de-trong`).

Nguyên nhân gốc (đã kiểm chứng trên `wiki.sqlite3` & `goi_sua_dieu_van.json`, ADR-0013):
- Bốn số `3641`, `9791`, `11191`, `12474` đều để trống (`zh=""`, `vi=None`, `seq_confidence="sach-de-trong"`)
  trong `thiet-ban-than-so` và không có dòng nào trong `thiet-ban-than-so-tujie`.
- Giữ nguyên `None` ở tầng engine (`tra_dieu_van`, `trang_hoi_tu.py`) và điền nhãn tiếng Việt rõ nghĩa
  ở biên HTTP cho 4 endpoint bị ảnh hưởng, không bịa điều văn cổ.
"""
from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app
from api.thiet_ban import (
    _MISSING_VERSE_VI,
    _MISSING_VI_WITH_ZH,
    _fill_missing_vi_dieu_van,
)

_CLIENT = TestClient(app, raise_server_exceptions=False)


def test_fill_missing_vi_dieu_van_cases() -> None:
    sample = {
        "blank": {"so": 12474, "dieu_van": None, "vi": None, "ban_in": None},
        "whitespace_vi": {"so": 3641, "dieu_van": "", "vi": "   "},
        "zh_only": {"so": 9466, "dieu_van": "兄妹四人，我居次。", "vi": None},
        "translated": {"so": 1002, "dieu_van": "寄人廊庙何如自立门户", "vi": "Ở nhờ cửa quan không bằng tự lập."},
        "non_verse": {"so": 1, "vi": None},
        "tuple_items": ({"so": 9791, "dieu_van": None, "vi": None},),
    }
    got = _fill_missing_vi_dieu_van(sample)
    assert got["blank"] == {"so": 12474, "dieu_van": None, "vi": _MISSING_VERSE_VI, "ban_in": None}
    assert got["whitespace_vi"]["vi"] == _MISSING_VERSE_VI
    assert got["zh_only"] == {
        "so": 9466,
        "dieu_van": "兄妹四人，我居次。",
        "vi": _MISSING_VI_WITH_ZH,
    }
    assert got["translated"]["vi"] == "Ở nhờ cửa quan không bằng tự lập."
    assert got["non_verse"] == {"so": 1, "vi": None}
    assert isinstance(got["tuple_items"], tuple)
    assert got["tuple_items"][0]["vi"] == _MISSING_VERSE_VI


def test_four_endpoints_no_null_vi_for_five_wave49_cases(monkeypatch) -> None:
    from engine.thiet_ban import bat_quai_gia_tac, nguyen_hoi_van_the, van_nien

    monkeypatch.setattr(
        van_nien,
        "dai_van_thu_so",
        lambda *a, **kw: {
            "basic_so": 4343,
            "dai_van": [
                {
                    "van": "Giáp Tý",
                    "tuoi": 10,
                    "dieu_van": [
                        {"so": 12474, "dieu_van": None, "vi": None, "ban_in": None},
                        {"so": 1002, "dieu_van": "寄人廊庙何如自立门户", "vi": "Tự lập môn hộ.", "ban_in": "bản chính"},
                    ],
                }
            ],
        },
    )
    monkeypatch.setattr(
        van_nien,
        "luu_nien_thu_so",
        lambda *a, **kw: {
            "basic_so": 4343,
            "birth_year_lap_xuan": 1990,
            "luu_nien": [
                {
                    "tuoi": 1,
                    "nam": 1990,
                    "can_chi": "Canh Ngọ",
                    "dieu_van": [
                        {"so": 12474, "dieu_van": None, "vi": None, "ban_in": None},
                        {"so": 1002, "dieu_van": "寄人廊庙何如自立门户", "vi": "Tự lập môn hộ.", "ban_in": "bản chính"},
                    ],
                }
            ],
        },
    )
    monkeypatch.setattr(
        nguyen_hoi_van_the,
        "nguyen_hoi_van_the",
        lambda *a, **kw: {
            "bat_tu": "Canh Ngọ Tân Tỵ Nhâm Ngọ Ất Tỵ",
            "nguyen_so": 10,
            "hoi_so": 10,
            "van_so": 10,
            "the_so": 10,
            "nguyen_hoi_co_ban": 1010,
            "van_the_co_ban": 1010,
            "co_ban_mot": 9010,
            "co_ban_hai": 9010,
            "dieu_van_nguyen_hoi": [
                {"so": 9791, "dieu_van": None, "vi": None, "nguon": None},
                {"so": 1002, "dieu_van": "寄人廊庙何如自立门户", "vi": "Tự lập môn hộ.", "nguon": "DB-邵乙"},
            ],
            "dieu_van_van_the": [
                {"so": 11191, "dieu_van": None, "vi": None, "nguon": None},
            ],
        },
    )
    monkeypatch.setattr(
        bat_quai_gia_tac,
        "nhat_chu_hoa_que",
        lambda *a, **kw: {
            "que": "Đồng Nhân",
            "base": 3545,
            "dieu_van": [
                {"so": 3641, "dieu_van": None, "vi": None},
                {"so": 1002, "dieu_van": "寄人廊庙何如自立门户", "vi": "Tự lập môn hộ."},
            ],
        },
    )

    body = {"birth_datetime_local": "1990-05-15T10:30:00", "gender": "nam"}

    dv = _CLIENT.post("/api/thiet-ban/dai-van-so", json=body)
    assert dv.status_code == 200
    dv_items = dv.json()["dai_van"][0]["dieu_van"]
    assert dv_items[0]["so"] == 12474
    assert dv_items[0]["dieu_van"] is None
    assert dv_items[0]["ban_in"] is None
    assert dv_items[0]["vi"] == _MISSING_VERSE_VI
    assert dv_items[1]["vi"] == "Tự lập môn hộ."

    ln = _CLIENT.post("/api/thiet-ban/luu-nien-so", json={"birth_datetime_local": "1990-05-15T10:30:00", "from_age": 1, "to_age": 1})
    assert ln.status_code == 200
    ln_items = ln.json()["luu_nien"][0]["dieu_van"]
    assert ln_items[0]["so"] == 12474
    assert ln_items[0]["dieu_van"] is None
    assert ln_items[0]["ban_in"] is None
    assert ln_items[0]["vi"] == _MISSING_VERSE_VI
    assert ln_items[1]["vi"] == "Tự lập môn hộ."

    nh = _CLIENT.post("/api/thiet-ban/nguyen-hoi-van-the", json=body)
    assert nh.status_code == 200
    nh_data = nh.json()
    item_9791 = nh_data["dieu_van_nguyen_hoi"][0]
    item_11191 = nh_data["dieu_van_van_the"][0]
    assert item_9791["so"] == 9791 and item_9791["dieu_van"] is None and item_9791["nguon"] is None
    assert item_9791["vi"] == _MISSING_VERSE_VI
    assert item_11191["so"] == 11191 and item_11191["dieu_van"] is None and item_11191["nguon"] is None
    assert item_11191["vi"] == _MISSING_VERSE_VI
    assert nh_data["dieu_van_nguyen_hoi"][1]["vi"] == "Tự lập môn hộ."

    nc = _CLIENT.post("/api/thiet-ban/nhat-chu-hoa-que", json=body)
    assert nc.status_code == 200
    nc_items = nc.json()["dieu_van"]
    assert nc_items[0]["so"] == 3641 and nc_items[0]["dieu_van"] is None
    assert nc_items[0]["vi"] == _MISSING_VERSE_VI
    assert nc_items[1]["vi"] == "Tự lập môn hộ."


def test_lap_so_still_strips_empty_dieu_van(monkeypatch) -> None:
    from engine.thiet_ban import lap_so

    monkeypatch.setattr(
        lap_so,
        "lap_thiet_ban_so",
        lambda *a, **kw: {
            "ban_menh_dieu_van": {
                "base": 1,
                "seq_so": 2,
                "muc": [
                    {"muc": "Tài vận", "so": 12474, "dieu_van": None, "vi": None},
                    {"muc": "Tính cách", "so": 1002, "dieu_van": "寄人廊庙何如自立门户", "vi": "Tự lập môn hộ."},
                ],
            }
        },
    )
    monkeypatch.setattr(lap_so, "luu_nien_chain", lambda *a, **kw: {"luu_nien": []})

    resp = _CLIENT.post("/api/thiet-ban/lap-so", json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": "nam"})
    assert resp.status_code == 200
    muc = resp.json()["ban_menh"]["ban_menh_dieu_van"]["muc"]
    assert [m["so"] for m in muc] == [1002]

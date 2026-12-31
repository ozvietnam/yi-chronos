# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Ca 304d (P2) — làm sạch 'TAM GUONG PARADIGM' & khóa paradigm_* trên Hà Lạc."""
from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app
from engine.ha_lac.luan_giai_sau import luan_giai_thoi_que_sau
from engine.ha_lac.thoi_que import THOI_QUE_TABLE


def test_ha_lac_thoi_que_no_internal_paradigm_keys_all_64() -> None:
    assert len(THOI_QUE_TABLE) >= 42
    for name, info in THOI_QUE_TABLE.items():
        for k in info.keys():
            assert k != "paradigm_keyword", (name, k)
            assert not k.startswith("key_paradigm"), (name, k)
            assert k != "key_rule_TAM_GUONG_PARADIGM", (name, k)
        rendered = luan_giai_thoi_que_sau(name, nguyen_duong_line=1, role="tien_thien")
        for field_val in rendered.values():
            if isinstance(field_val, str):
                assert "TAM GUONG PARADIGM" not in field_val, (name, field_val[:200])
                assert "PARADIGM" not in field_val, (name, field_val[:200])


def test_ha_lac_luan_giai_sau_endpoint_ca304d_clean() -> None:
    client = TestClient(app)
    resp = client.post(
        "/api/ha-lac/luan-giai-sau",
        json={"birth_datetime_local": "1988-06-05T23:30", "gender": "nam", "timezone": "Asia/Ho_Chi_Minh"},
    )
    assert resp.status_code == 200, (resp.status_code, resp.text[:300])
    body = resp.text
    for bad in (
        "TAM GUONG PARADIGM",
        "key_paradigm_DICH_HANG_TUONG_DOI",
        "key_paradigm_LO_TRUOC_VUI_SAU",
        "key_rule_TAM_GUONG_PARADIGM",
        "paradigm_keyword",
    ):
        assert bad not in body, bad
    assert "Nguyên tắc: Tấm Gương Soi Chiếu" in body

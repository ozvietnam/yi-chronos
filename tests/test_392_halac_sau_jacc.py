# -*- coding: utf-8 -*-
"""Hồi quy [392-JACCARD035-01]: hạ Jaccard 4-gram trên POST /api/ha-lac/luan-giai-sau < 0.35.

Xác nhận việc giảm câu khung lặp bằng dữ liệu thật của quẻ Tiên Thiên / Hậu Thiên,
hào nguyên đường, quẻ hỗ, Hóa Công / Nguyên Khí và tần suất 72 quẻ năm (không xoay
từ đồng nghĩa giả), đồng thời giữ sạch nguồn phạm vi công cộng.
"""
from __future__ import annotations

import json
import re
from itertools import combinations

from fastapi.testclient import TestClient

from api.main import app

_PROFILES = {
    "P1": {"birth_datetime_local": "1984-11-15T06:30:00", "gender": "nam"},
    "P2": {"birth_datetime_local": "1990-07-08T12:10:00", "gender": "nam"},
    "P3": {"birth_datetime_local": "1979-07-12T14:20:00", "gender": "nữ"},
    "P4": {"birth_datetime_local": "1968-03-21T00:05:00", "gender": "nam"},
}

_BANNED_TERMS = (
    "ngô tất tố",
    "kinh dịch trọn bộ",
    "cross_link_ngo_tat_to",
    "p.132_",
    "xuân cang",
    "nguyễn hiến lê",
)


def _j4_split(a: str, b: str) -> float:
    ta, tb = a.lower().split(), b.lower().split()
    ga = {tuple(ta[i : i + 4]) for i in range(max(0, len(ta) - 3))}
    gb = {tuple(tb[i : i + 4]) for i in range(max(0, len(tb) - 3))}
    return len(ga & gb) / len(ga | gb) if (ga or gb) else 0.0


def _j4_regex(a: str, b: str) -> float:
    ta, tb = re.findall(r"\w+", a.lower()), re.findall(r"\w+", b.lower())
    ga = {tuple(ta[i : i + 4]) for i in range(max(0, len(ta) - 3))}
    gb = {tuple(tb[i : i + 4]) for i in range(max(0, len(tb) - 3))}
    return len(ga & gb) / len(ga | gb) if (ga or gb) else 0.0


def test_luan_giai_sau_jaccard4_under_030_and_uses_real_hexagram_data() -> None:
    client = TestClient(app)
    payloads: dict[str, dict] = {}
    for name, prof in _PROFILES.items():
        resp = client.post("/api/ha-lac/luan-giai-sau", json=prof)
        assert resp.status_code == 200, (name, resp.status_code, resp.text[:200])
        data = resp.json()
        payloads[name] = data

        blob = json.dumps(data, ensure_ascii=False).lower()
        for term in _BANNED_TERMS:
            assert term not in blob, f"{name} rò {term!r}"

        ls = data["luan_giai_sau"]
        tt = data["ha_lac_state"]["tien_thien_quai"]
        ht = data["ha_lac_state"]["hau_thien_quai"]
        assert tt["name_vi"] in ls["tien_thien"]["lop_nen"]
        assert ht["name_vi"] in ls["hau_thien"]["lop_nen"]
        assert f"hào {tt['nguyen_duong_line']}" in ls["tien_thien"]["hao_nguyen_duong"].lower()
        assert f"hào {ht['nguyen_duong_line']}" in ls["hau_thien"]["hao_nguyen_duong"].lower()
        assert "Trên " in ls["phuong_phap_7_buoc"] and "quẻ năm" in ls["phuong_phap_7_buoc"]
        assert "Tản Đà" not in ls["phuong_phap_7_buoc"]

        # Đảm bảo không còn câu khung lặp ") (" trong tổng hợp Thể–Dụng
        assert ") (" not in ls["tong_synthesis"], ls["tong_synthesis"]

    for a, b in combinations(payloads.keys(), 2):
        full_a = json.dumps(payloads[a], ensure_ascii=False)
        full_b = json.dumps(payloads[b], ensure_ascii=False)
        lgs_a = json.dumps(payloads[a]["luan_giai_sau"], ensure_ascii=False)
        lgs_b = json.dumps(payloads[b]["luan_giai_sau"], ensure_ascii=False)

        assert _j4_split(full_a, full_b) < 0.30, (a, b, _j4_split(full_a, full_b))
        assert _j4_regex(full_a, full_b) < 0.30, (a, b, _j4_regex(full_a, full_b))
        assert _j4_split(lgs_a, lgs_b) < 0.30, (a, b, _j4_split(lgs_a, lgs_b))
        assert _j4_regex(lgs_a, lgs_b) < 0.30, (a, b, _j4_regex(lgs_a, lgs_b))


def test_luan_giai_sau_kien_alias_and_missing_thoi_use_chu_dich_text() -> None:
    client = TestClient(app)
    # P3 có Hậu Thiên = Kiền (hào 3); P2 có Hậu Thiên = Phong (hào 4)
    p3 = client.post("/api/ha-lac/luan-giai-sau", json=_PROFILES["P3"]).json()
    p2 = client.post("/api/ha-lac/luan-giai-sau", json=_PROFILES["P2"]).json()

    assert "TỰ CƯỜNG" in p3["luan_giai_sau"]["hau_thien"]["lop_nen"]
    assert "Kiền" in p3["luan_giai_sau"]["hau_thien"]["hao_nguyen_duong"]
    assert "chưa có phần chú giải chuyên sâu riêng" not in p2["luan_giai_sau"]["hau_thien"]["lop_nen"]
    assert "Phong hanh" in p2["luan_giai_sau"]["hau_thien"]["lop_nen"]
    assert "Phong kỳ bộ" in p2["luan_giai_sau"]["hau_thien"]["hao_nguyen_duong"]


def test_luan_giai_sau_direct_call_without_cast_meta() -> None:
    from engine.ha_lac.luan_giai_sau import _synthesize_tien_hau, luan_giai_thoi_que_sau

    out = luan_giai_thoi_que_sau("Phong", 4, role="hau_thien")
    assert "Phong hanh" in out["lop_nen"]
    assert "Phong kỳ bộ" in out["hao_nguyen_duong"]
    assert "Mạch Tượng quẻ Phong" in out["iron_rule_links"]
    assert "hào **4**" in out["ung_dung"]
    assert "Phong" in _synthesize_tien_hau("Tấn", "Phong")

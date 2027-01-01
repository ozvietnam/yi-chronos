# -*- coding: utf-8 -*-
"""Hồi quy Ca 387 trên `POST /api/cross-paradigm/tong-van-2027`:
1. `[387-TV27-PD-01]`: `ha_lac.active_stage.loi_hao_source` không dính `Ngô Tất Tố`,
   `Kinh Dịch trọn bộ` hay số trang `tr. `, chỉ giữ nguồn phạm vi công cộng.
2. `[387-TV27-BARNUM-01]`: 4 hồ sơ đối nghịch P1..P4 đạt `Jaccard 4-gram < 0.35` trên cả 6/6 cặp,
   `bat_tu.thanh_troc_label_vi` không còn hậu tố `(Hỗn)`/`(Thanh)`/`(Trọc)`,
   và `bat_tu.thap_than_plain_vi` cung cấp nhãn đời thường không phá key cũ `thap_than_vs_dm`.
"""
from __future__ import annotations

import itertools
import re
import unicodedata

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.cross_paradigm import router

_app = FastAPI()
_app.include_router(router)
_client = TestClient(_app)

_PROFILES = {
    "P1": {"birth_datetime_local": "1990-05-15T10:30", "gender": "nam"},
    "P2": {"birth_datetime_local": "1985-11-22T21:15", "gender": "nu"},
    "P3": {"birth_datetime_local": "1978-02-04T03:45", "gender": "nam"},
    "P4": {"birth_datetime_local": "1995-08-19T14:20", "gender": "nu"},
}

_FORBIDDEN_SOURCES = ("ngô tất tố", "kinh dịch trọn bộ", "tr. ")
_FORBIDDEN_THANH_TROC = ("(hỗn)", "(thanh)", "(trọc)")
_HAN_RE = re.compile(r"[\u4e00-\u9fff]+")
_FEAR_RE = re.compile(r"\b(tai họa|đại hung|chết chóc|phá sản)\b", re.IGNORECASE)


def _word_4grams(text: str) -> set[tuple[str, ...]]:
    norm = unicodedata.normalize("NFC", text.lower())
    norm = re.sub(r"[^\w\s]", " ", norm, flags=re.UNICODE)
    words = [w for w in norm.split() if w]
    return {tuple(words[i : i + 4]) for i in range(max(0, len(words) - 3))}


def _jaccard_4gram(a: str, b: str) -> float:
    sa, sb = _word_4grams(a), _word_4grams(b)
    if not sa and not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def test_387_tv27_pd_source_and_plain_labels() -> None:
    summaries: dict[str, str] = {}
    for key, payload in _PROFILES.items():
        res = _client.post("/api/cross-paradigm/tong-van-2027", json=payload)
        assert res.status_code == 200, (key, res.status_code, res.text)
        body = res.json()

        # [387-TV27-PD-01]
        src = (body["ha_lac"].get("active_stage") or {}).get("loi_hao_source") or ""
        src_low = src.lower()
        assert src == "Chu Dịch (nguyên bản chữ Hán cổ, phạm vi công cộng)", (key, src)
        for bad in _FORBIDDEN_SOURCES:
            assert bad not in src_low, (key, bad, src)

        # [387-TV27-BARNUM-01] nhãn đời thường
        bt = body["bat_tu"]
        tt_lbl = bt.get("thanh_troc_label_vi") or ""
        assert tt_lbl in (
            "Rõ ràng, thuận nhịp",
            "Đan xen, cần điều tiết",
            "Nhiều lực kéo ngược, cần sắp xếp",
        ), (key, tt_lbl)
        for bad in _FORBIDDEN_THANH_TROC:
            assert bad not in tt_lbl.lower(), (key, bad, tt_lbl)

        # Giữ nguyên hợp đồng thap_than_vs_dm + bổ sung thap_than_plain_vi
        assert bt.get("thap_than_vs_dm")
        assert bt.get("thap_than_plain_vi")
        assert bt["thap_than_plain_vi"] != bt["thap_than_vs_dm"]

        summary = body["synthesis"]["plain_summary_vi"]
        assert summary.strip()
        assert not _HAN_RE.search(summary), (key, summary)
        assert not _FEAR_RE.search(summary), (key, summary)
        # Không lộ ngày/năm sinh
        date_part = payload["birth_datetime_local"].split("T")[0]
        assert date_part not in summary and date_part[:4] not in summary, (key, summary)
        summaries[key] = summary

    # 6/6 cặp đối nghịch phải dưới 0.35 (0/6 >= 0.45)
    for a, b in itertools.combinations(_PROFILES.keys(), 2):
        score = _jaccard_4gram(summaries[a], summaries[b])
        assert score < 0.35, f"{a}-{b}: Jaccard 4-gram = {score:.4f} >= 0.35"


def test_387_tv27_thanh_troc_fallback_strips_all_suffixes() -> None:
    from engine.cross_paradigm.tong_van_2027 import _clean_thanh_troc_label

    assert _clean_thanh_troc_label("thanh", "Mạch rõ, cân đối (Thanh)") == "Rõ ràng, thuận nhịp"
    assert _clean_thanh_troc_label("hon", "Đan xen, cần điều tiết (Hỗn)") == "Đan xen, cần điều tiết"
    assert _clean_thanh_troc_label("troc", "Nhiều lực đối chọi, cần thông khí (Trọc)") == "Nhiều lực kéo ngược, cần sắp xếp"
    assert _clean_thanh_troc_label("", "Nhịp vừa phải (Hỗn)") == "Nhịp vừa phải"
    assert _clean_thanh_troc_label(None, None) is None

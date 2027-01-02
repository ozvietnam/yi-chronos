# -*- coding: utf-8 -*-
"""Hồi quy Ca 387 trên `POST /api/cross-paradigm/tong-van-2027`:
1. `[387-TV27-PD-01]`: `ha_lac.active_stage.loi_hao_source` không dính `Ngô Tất Tố`,
   `Kinh Dịch trọn bộ` hay số trang `tr. `, chỉ giữ nguồn phạm vi công cộng.
2. `[387-TV27-BARNUM-01]`:
   - 4 hồ sơ đối nghịch P1..P4 đạt `Jaccard 4-gram < 0.35` trên cả 6/6 cặp;
   - `N1` nam vs `N4` nữ cùng ngày giờ sinh đạt `Jaccard 4-gram < 0.45` (ưu tiên `< 0.40`)
     với cùng một khung diễn đạt trung thực;
   - `bat_tu.thanh_troc_label_vi` không còn hậu tố `(Hỗn)`/`(Thanh)`/`(Trọc)`;
   - `bat_tu.thap_than_plain_vi` bổ sung nhãn đời thường không phá key cũ `thap_than_vs_dm`;
   - 60 ngày mẫu (gồm `Thất Sát`: `1967-08-25`, `1989-05-21`, `2000-04-03`, `2011-02-15`)
     không có lỗi ngữ pháp ghép câu;
   - Kiểm `active_stage=None` (`1910-01-15`) và ReDoS `< 50 ms` trên 40.000 khoảng trắng.
"""
from __future__ import annotations

import itertools
import re
import time
import unicodedata
from datetime import date, timedelta

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.cross_paradigm import router
from engine.cross_paradigm.tong_van_2027 import (
    _clean_thanh_troc_label,
    _moving_line_plain_vi,
    _phe_minh_tier_vi,
    _plain_the_dung_summary_vi,
    build_tong_van_dinh_mui_2027,
)

_app = FastAPI()
_app.include_router(router)
_client = TestClient(_app)

_PROFILES = {
    "P1": {"birth_datetime_local": "1990-05-15T10:30", "gender": "nam"},
    "P2": {"birth_datetime_local": "1985-11-22T21:15", "gender": "nu"},
    "P3": {"birth_datetime_local": "1978-02-04T03:45", "gender": "nam"},
    "P4": {"birth_datetime_local": "1995-08-19T14:20", "gender": "nu"},
}

_PROFILES_CA388B = {
    "Ca388B-1": {"birth_datetime_local": "1984-11-15T06:30:00", "gender": "nam"},
    "Ca388B-2": {"birth_datetime_local": "1990-07-08T12:10:00", "gender": "nu"},
    "Ca388B-3": {"birth_datetime_local": "1979-07-12T14:20:00", "gender": "nu"},
    "Ca388B-4": {"birth_datetime_local": "1968-03-21T00:05:00", "gender": "nam"},
}

_PROFILES_WAVE48 = {
    "P1": {"birth_datetime_local": "1984-11-15T06:30:00", "gender": "nam"},
    "P2": {"birth_datetime_local": "1990-07-08T12:10:00", "gender": "nu"},
    "P3": {"birth_datetime_local": "1979-07-12T14:20:00", "gender": "nam"},
    "P4": {"birth_datetime_local": "1968-03-21T00:05:00", "gender": "nu"},
}
_PROFILE_REF = {"birth_datetime_local": "1990-05-15T10:30:00", "gender": "nam"}

_WAVE48_FORBIDDEN_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("hỉ thần", re.compile(r"hỉ\s*thần", re.IGNORECASE)),
    ("hỷ thần", re.compile(r"hỷ\s*thần", re.IGNORECASE)),
    ("kỵ thần", re.compile(r"kỵ\s*thần", re.IGNORECASE)),
    ("dụng thần", re.compile(r"dụng\s*thần", re.IGNORECASE)),
    ("Nhật chủ", re.compile(r"nhật\s*chủ", re.IGNORECASE)),
    ("nội lực <số>", re.compile(r"nội\s*lực\s*\d", re.IGNORECASE)),
    ("%", re.compile(r"%")),
    ("đại vận", re.compile(r"đại\s*vận", re.IGNORECASE)),
    ("hào <số> động", re.compile(r"hào\s*\d+\s*động", re.IGNORECASE)),
    ("Thể và Dụng", re.compile(r"thể\s+và\s+dụng", re.IGNORECASE)),
    ("Ngô Tất Tố", re.compile(r"ngô\s+tất\s+tố", re.IGNORECASE)),
    ("Kinh Dịch trọn bộ", re.compile(r"kinh\s+dịch\s+trọn\s+bộ", re.IGNORECASE)),
    ("tr. ", re.compile(r"tr\.\s", re.IGNORECASE)),
    ("(Thanh)", re.compile(r"\(thanh\)", re.IGNORECASE)),
    ("(Hỗn)", re.compile(r"\(hỗn\)", re.IGNORECASE)),
    ("(Trọc)", re.compile(r"\(trọc\)", re.IGNORECASE)),
)

_FORBIDDEN_SOURCES = ("ngô tất tố", "kinh dịch trọn bộ", "tr. ")
_FORBIDDEN_THANH_TROC = ("(hỗn)", "(thanh)", "(trọc)")
_FORBIDDEN_THAN_RE = re.compile(r"h[ỉỷ]\s*thần|k[ỵị]\s*thần|dụng\s*thần", re.IGNORECASE)
_BAD_GRAMMAR = (
    "ưu tiên cần",
    "trọng tâm là cần",
    "nên cần",
    "hợp cần",
    "nổi rõ ở vững vàng",
    "lực nâng",
    "đang mở",
)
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
        assert "Đinh Mùi 2027" in summary, (key, summary)
        assert "Nền Tết 2027 Quải → Đại Tráng" in summary, (key, summary)
        assert not _HAN_RE.search(summary), (key, summary)
        assert not _FEAR_RE.search(summary), (key, summary)
        # [387-TV27-HV-01] không còn thuật ngữ Hán-Việt hỉ/hỷ/kỵ/dụng thần ở Tầng 1
        assert not _FORBIDDEN_THAN_RE.search(
            unicodedata.normalize("NFC", bt.get("verdict_label_vi") or "")
        ), (key, bt.get("verdict_label_vi"))
        assert not _FORBIDDEN_THAN_RE.search(
            unicodedata.normalize("NFC", summary)
        ), (key, summary)
        date_part = payload["birth_datetime_local"].split("T")[0]
        assert date_part not in summary and date_part[:4] not in summary, (key, summary)
        summaries[key] = summary

    # 6/6 cặp đối nghịch phải dưới 0.35 (0/6 >= 0.45)
    for a, b in itertools.combinations(_PROFILES.keys(), 2):
        score = _jaccard_4gram(summaries[a], summaries[b])
        assert score < 0.35, f"{a}-{b}: Jaccard 4-gram = {score:.4f} >= 0.35"


def test_387_tv27_hv01_no_classical_than_terms_and_ca388b_jaccard() -> None:
    summaries: dict[str, str] = {}
    for key, payload in {**_PROFILES_CA388B, **_PROFILES}.items():
        res = _client.post("/api/cross-paradigm/tong-van-2027", json=payload)
        assert res.status_code == 200, (key, res.status_code, res.text)
        body = res.json()
        verdict_label = unicodedata.normalize("NFC", body["bat_tu"].get("verdict_label_vi") or "")
        summary = unicodedata.normalize("NFC", body["synthesis"]["plain_summary_vi"])
        assert verdict_label.strip(), key
        assert not _FORBIDDEN_THAN_RE.search(verdict_label), (key, verdict_label)
        assert not _FORBIDDEN_THAN_RE.search(summary), (key, summary)
        summaries[key] = summary

    for a, b in itertools.combinations(_PROFILES_CA388B.keys(), 2):
        score = _jaccard_4gram(summaries[a], summaries[b])
        assert score < 0.35, f"{a}-{b}: Jaccard 4-gram = {score:.4f} >= 0.35"


def test_387_tv27_same_birth_diff_gender_honest_separation() -> None:
    n1 = _client.post(
        "/api/cross-paradigm/tong-van-2027",
        json={"birth_datetime_local": "1990-05-15T10:30", "gender": "nam"},
    ).json()["synthesis"]["plain_summary_vi"]
    n4 = _client.post(
        "/api/cross-paradigm/tong-van-2027",
        json={"birth_datetime_local": "1990-05-15T10:30", "gender": "nu"},
    ).json()["synthesis"]["plain_summary_vi"]
    score = _jaccard_4gram(n1, n4)
    assert score < 0.40, f"N1-N4: Jaccard 4-gram = {score:.4f} >= 0.40"


def test_387_tv27_60_dates_no_grammar_glitches_and_edge_age() -> None:
    must_dates = [
        "1967-08-25T09:00",
        "1989-05-21T10:30",
        "2000-04-03T14:00",
        "2011-02-15T08:15",
    ]
    start = date(1970, 1, 1)
    sample_dates = must_dates + [
        f"{(start + timedelta(days=i * 197)).isoformat()}T{(i % 24):02d}:{(i * 7 % 60):02d}"
        for i in range(60 - len(must_dates))
    ]
    assert len(sample_dates) == 60
    saw_that_sat = False
    for idx, dt in enumerate(sample_dates):
        gender = "nam" if idx % 2 == 0 else "nữ"
        out = build_tong_van_dinh_mui_2027(
            birth_datetime_local=dt,
            gender=gender,
            timezone="Asia/Ho_Chi_Minh",
        )
        if out["bat_tu"].get("thap_than_vs_dm") == "Thất Sát":
            saw_that_sat = True
        summary = out["synthesis"]["plain_summary_vi"]
        low = summary.lower()
        for bad in _BAD_GRAMMAR:
            assert bad not in low, (dt, bad, summary)
        tt_lbl = (out["bat_tu"].get("thanh_troc_label_vi") or "").lower()
        for bad in _FORBIDDEN_THANH_TROC:
            assert bad not in tt_lbl, (dt, bad, tt_lbl)
        assert not _HAN_RE.search(summary), (dt, summary)
        assert not _FEAR_RE.search(summary), (dt, summary)
        assert not _FORBIDDEN_THAN_RE.search(
            unicodedata.normalize("NFC", out["bat_tu"].get("verdict_label_vi") or "")
        ), (dt, out["bat_tu"].get("verdict_label_vi"))
        assert not _FORBIDDEN_THAN_RE.search(
            unicodedata.normalize("NFC", summary)
        ), (dt, summary)
        for label, pat in _WAVE48_FORBIDDEN_PATTERNS:
            for val in (
                summary,
                out["bat_tu"].get("verdict_label_vi") or "",
                out["bat_tu"].get("thanh_troc_label_vi") or "",
                out["bat_tu"].get("combo_summary_vi") or "",
                (out["ha_lac"].get("active_stage") or {}).get("loi_hao_source") or "",
                out["mai_hoa_tet"].get("the_dung_summary_vi") or "",
                out["synthesis"].get("framing_note_vi") or "",
            ):
                assert not pat.search(unicodedata.normalize("NFC", val)), (dt, label, val)
    assert saw_that_sat, "Danh sách 60 ngày mẫu phải có ít nhất 1 hồ sơ Thất Sát"

    # Biên tuổi ngoài dải chặng mẫu
    edge = build_tong_van_dinh_mui_2027(
        birth_datetime_local="1910-01-15T07:00",
        gender="nam",
        timezone="Asia/Ho_Chi_Minh",
    )
    assert edge["ha_lac"]["active_stage"] is None
    assert "ngoài dải chặng mẫu" in edge["synthesis"]["plain_summary_vi"]


def test_387_tv27_thanh_troc_fallback_and_redos_guard() -> None:
    assert _clean_thanh_troc_label("thanh", "Mạch rõ, cân đối (Thanh)") == "Rõ ràng, thuận nhịp"
    assert _clean_thanh_troc_label("hon", "Đan xen, cần điều tiết (Hỗn)") == "Đan xen, cần điều tiết"
    assert _clean_thanh_troc_label("troc", "Nhiều lực đối chọi, cần thông khí (Trọc)") == "Nhiều lực kéo ngược, cần sắp xếp"
    assert _clean_thanh_troc_label("", "Nhịp vừa phải (Hỗn)") == "Nhịp vừa phải"
    assert _clean_thanh_troc_label(None, None) is None

    evil = "abc" + (" " * 40000) + "x"
    t0 = time.perf_counter()
    assert _clean_thanh_troc_label("", evil) == evil
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    assert elapsed_ms < 50.0, f"ReDoS chậm: {elapsed_ms:.2f} ms"


def test_387_tv27_wave48_tier1_plain_vietnamese_and_jaccard() -> None:
    all_profiles = {**_PROFILES_WAVE48, "ref": _PROFILE_REF}
    summaries: dict[str, str] = {}
    for key, payload in all_profiles.items():
        res = _client.post("/api/cross-paradigm/tong-van-2027", json=payload)
        assert res.status_code == 200, (key, res.status_code, res.text)
        body = res.json()
        summary = body["synthesis"]["plain_summary_vi"]
        summaries[key] = summary

        # Vẫn giữ trường số kỹ thuật phe_minh_pct cho Tầng 2/3
        assert isinstance(body["bat_tu"].get("phe_minh_pct"), (int, float))
        assert not isinstance(body["bat_tu"].get("phe_minh_pct"), bool)

        # Kiểm định dạng đã Việt hóa rõ ràng trên câu tóm tắt
        assert "Bản chất gốc " in summary, (key, summary)
        assert "chu kỳ 10 năm " in summary, (key, summary)
        assert "điểm chuyển ở bước thứ năm" in summary, (key, summary)
        assert body["mai_hoa_tet"]["the_dung_code"] == "bi_hoa"
        assert (
            "phần gốc và hoàn cảnh bên ngoài thuận nhau, cùng nhịp"
            in body["mai_hoa_tet"]["the_dung_summary_vi"].lower()
        )

        fields = {
            "plain_summary_vi": summary,
            "verdict_label_vi": body["bat_tu"].get("verdict_label_vi") or "",
            "thanh_troc_label_vi": body["bat_tu"].get("thanh_troc_label_vi") or "",
            "combo_summary_vi": body["bat_tu"].get("combo_summary_vi") or "",
            "loi_hao_source": (body["ha_lac"].get("active_stage") or {}).get("loi_hao_source") or "",
            "the_dung_summary_vi": body["mai_hoa_tet"].get("the_dung_summary_vi") or "",
            "framing_note_vi": body["synthesis"].get("framing_note_vi") or "",
        }
        for fname, val in fields.items():
            nval = unicodedata.normalize("NFC", val)
            for label, pat in _WAVE48_FORBIDDEN_PATTERNS:
                assert not pat.search(nval), (key, fname, label, val)

    for a, b in itertools.combinations(_PROFILES_WAVE48.keys(), 2):
        score = _jaccard_4gram(summaries[a], summaries[b])
        assert score < 0.35, f"Wave48 {a}-{b}: Jaccard 4-gram = {score:.4f} >= 0.35"

    for a, b in itertools.combinations(all_profiles.keys(), 2):
        score = _jaccard_4gram(summaries[a], summaries[b])
        assert score < 0.35, f"Wave48+ref {a}-{b}: Jaccard 4-gram = {score:.4f} >= 0.35"


def test_387_tv27_wave48_helpers_all_variants() -> None:
    assert _phe_minh_tier_vi(0.0) == "nền mềm, hợp dưỡng sức"
    assert _phe_minh_tier_vi(19.9) == "nền mềm, hợp dưỡng sức"
    assert _phe_minh_tier_vi(20.0) == "nền vừa nhẹ"
    assert _phe_minh_tier_vi(44.9) == "nền vừa nhẹ"
    assert _phe_minh_tier_vi(45.0) == "nền vững vừa"
    assert _phe_minh_tier_vi(69.9) == "nền vững vừa"
    assert _phe_minh_tier_vi(70.0) == "nền rất vững"
    assert _phe_minh_tier_vi(100.0) == "nền rất vững"
    for bad in (None, True, False, "50", float("nan"), float("inf")):
        assert _phe_minh_tier_vi(bad) is None

    expected_lines = {
        1: "điểm chuyển ở bước thứ nhất",
        2: "điểm chuyển ở bước thứ hai",
        3: "điểm chuyển ở bước thứ ba",
        4: "điểm chuyển ở bước thứ tư",
        5: "điểm chuyển ở bước thứ năm",
        6: "điểm chuyển ở bước thứ sáu",
    }
    for line, label in expected_lines.items():
        assert _moving_line_plain_vi(line) == label
    for bad in (0, 7, -1, None, True, "5"):
        assert _moving_line_plain_vi(bad) == ""

    for code in ("bi_hoa", "dung_sinh_the", "the_sinh_dung", "the_khac_dung", "dung_khac_the"):
        txt = _plain_the_dung_summary_vi(code, "")
        assert txt and "phần gốc" in txt.lower() and "hoàn cảnh bên ngoài" in txt.lower()
        assert not re.search(r"\b(thể|dụng|sinh|khắc)\b", txt, re.IGNORECASE), (code, txt)

    # Nhánh dự phòng khi mã quan hệ mới/lạ
    fb = _plain_the_dung_summary_vi("unknown_code", "Thể và Dụng đồng hành — nhịp tương đồng.")
    assert fb and "thể và dụng" not in fb.lower()
    assert "phần gốc và hoàn cảnh bên ngoài thuận nhau, cùng nhịp" in fb.lower()
    assert _plain_the_dung_summary_vi("unknown_code", "   ") is None
    assert _plain_the_dung_summary_vi(None, None) is None

# -*- coding: utf-8 -*-
"""Kiểm thử Bee 28 (decisions/0059) — Khử lặp khuôn văn maxJaccard4 < 0.30 cho Đại Lục Nhâm."""
from __future__ import annotations

from itertools import combinations
from pathlib import Path
import re
from typing import Any, Callable

from engine.tam_thuc.dai_luc_nham import (
    BRANCHES,
    DAI_LUC_NHAM_3LAYER_SCHEMA,
    STEMS,
    THIEN_TUONG_12,
    _THIEN_TUONG_DOI_THUONG,
    audit_8640_toan_khong_gian,
    build_dai_luc_nham_3layer_reading,
    cast_dai_luc_nham,
    cast_dai_luc_nham_from_datetime,
)

ROOT = Path(__file__).resolve().parents[1]
DLN_SOURCE_PATH = ROOT / "engine" / "tam_thuc" / "dai_luc_nham.py"

DATES_8_2027 = (
    "2027-01-15T06:30",
    "2027-02-06T09:30",
    "2027-03-21T12:15",
    "2027-05-10T14:45",
    "2027-06-22T17:20",
    "2027-08-18T19:40",
    "2027-10-09T21:10",
    "2027-12-22T02:30",
)

DATES_24_DIVERSE = (
    "2026-12-28T07:15", "2027-01-22T19:45",
    "2027-02-03T10:00", "2027-02-06T09:30",
    "2027-03-08T06:20", "2027-03-22T18:10",
    "2027-04-08T11:30", "2027-04-22T22:00",
    "2027-05-08T08:30", "2027-05-22T15:40",
    "2027-06-08T05:50", "2027-06-22T20:15",
    "2027-07-08T13:10", "2027-07-22T23:30",
    "2027-08-08T09:05", "2027-08-22T17:45",
    "2027-09-08T03:45", "2027-09-22T16:20",
    "2027-10-08T10:50", "2027-10-22T21:15",
    "2027-11-08T01:30", "2027-11-22T14:25",
    "2027-12-08T12:40", "2028-02-05T15:30",
)

DATES_24_ADVERSARIAL = (
    "2026-12-28T07:15", "2027-01-22T19:45",
    "2027-02-03T10:00", "2027-02-06T09:30",
    "2027-03-08T08:30", "2027-03-22T19:45",
    "2027-04-08T08:30", "2027-04-22T19:45",
    "2027-05-08T08:30", "2027-05-22T19:45",
    "2027-06-08T08:30", "2027-06-22T19:45",
    "2027-07-08T08:30", "2027-07-22T19:45",
    "2027-08-08T08:30", "2027-08-22T19:45",
    "2027-09-08T08:30", "2027-09-22T19:45",
    "2027-10-08T08:30", "2027-10-22T19:45",
    "2027-11-08T08:30", "2027-11-22T19:45",
    "2027-12-08T08:30", "2028-02-05T15:30",
)

_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_INTERNAL_TOKEN_RE = re.compile(r"(PUBLIC_DOMAIN|\bSP_[A-Z0-9_]+|urn:yi:|Câu Trận|exc_info\s*=\s*True)")
_DUP_WORD_RE = re.compile(r"\b(\w+)\s+\1\b", re.IGNORECASE | re.UNICODE)


def _toks_alnum(text: str) -> list[str]:
    return re.findall(r"[^\W_]+", text.lower(), flags=re.UNICODE)


def _toks_ws(text: str) -> list[str]:
    return re.findall(r"\S+", text.lower())


def _ngrams_4(tokens: list[str]) -> set[tuple[str, ...]]:
    if len(tokens) < 4:
        return set()
    return {tuple(tokens[i : i + 4]) for i in range(len(tokens) - 3)}


def _flatten_str(obj: Any, *, skip_keys: tuple[str, ...] = ()) -> list[str]:
    out: list[str] = []
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in skip_keys:
                continue
            out.extend(_flatten_str(v, skip_keys=skip_keys))
    elif isinstance(obj, (list, tuple)):
        for item in obj:
            out.extend(_flatten_str(item, skip_keys=skip_keys))
    return out


def _max_and_avg_jaccard4(
    dates: tuple[str, ...],
    tok_fn: Callable[[str], list[str]],
    *,
    exclude_ranh_gioi: bool = False,
) -> tuple[float, float, tuple[str, str]]:
    skip = ("ranh_gioi_vi",) if exclude_ranh_gioi else ()
    grams_list = []
    for dt in dates:
        l1 = cast_dai_luc_nham_from_datetime(dt, "Asia/Ho_Chi_Minh")["reading_3_layers"]["layer_1_doi_thuong"]
        text = " ".join(_flatten_str(l1, skip_keys=skip))
        grams_list.append(_ngrams_4(tok_fn(text)))

    max_score = -1.0
    worst_pair = ("", "")
    total = 0.0
    n_pairs = 0
    for i, j in combinations(range(len(grams_list)), 2):
        union = len(grams_list[i] | grams_list[j])
        score = len(grams_list[i] & grams_list[j]) / union if union else 0.0
        total += score
        n_pairs += 1
        if score > max_score:
            max_score = score
            worst_pair = (dates[i], dates[j])
    return max_score, total / n_pairs, worst_pair


def test_max_jaccard4_under_030_on_8_and_24_dates() -> None:
    for label, dates in (
        ("8_dates", DATES_8_2027),
        ("24_diverse", DATES_24_DIVERSE),
        ("24_adversarial", DATES_24_ADVERSARIAL),
    ):
        for tok_name, tok_fn in (("alnum", _toks_alnum), ("ws", _toks_ws)):
            for excl_rg in (False, True):
                max_j, avg_j, pair = _max_and_avg_jaccard4(dates, tok_fn, exclude_ranh_gioi=excl_rg)
                assert max_j < 0.30, (
                    f"{label} ({tok_name}, excl_rg={excl_rg}): "
                    f"maxJaccard4={max_j:.4f} avg={avg_j:.4f} worst={pair}"
                )
                assert avg_j < 0.12, f"{label} ({tok_name}, excl_rg={excl_rg}): avg={avg_j:.4f}"


def test_determinism_3layer_schema_and_lap_xuan_no_clock_bomb() -> None:
    boundaries = (
        "2026-02-03T10:00",
        "2026-02-05T10:00",
        "2027-02-03T10:00",
        "2027-02-04T10:00",
        "2027-02-05T10:00",
        "2028-02-03T10:00",
        "2028-02-05T10:00",
    )
    for dt in boundaries:
        r1 = cast_dai_luc_nham_from_datetime(dt, "Asia/Ho_Chi_Minh")
        r2 = cast_dai_luc_nham_from_datetime(dt, "Asia/Ho_Chi_Minh")
        assert r1 == r2, f"Không tất định tại {dt}"

        r3 = r1["reading_3_layers"]
        assert r3["schema_version"] == DAI_LUC_NHAM_3LAYER_SCHEMA
        assert set(r3.keys()) == {"schema_version", "layer_1_doi_thuong", "layer_2_cau_truc", "layer_3_co_truyen"}
        legacy_only = {k: v for k, v in r1.items() if k != "reading_3_layers"}
        assert build_dai_luc_nham_3layer_reading(legacy_only) == r3

        # Không có năm cứng "2027" rò vào văn bản diễn giải
        for text in _flatten_str(r3, skip_keys=("schema_version",)):
            assert "2027" not in text, f"Phát hiện năm cứng 2027 tại {dt}: {text!r}"

    # Bảng 8.640 toàn không gian giữ nguyên 100% bất biến đại số
    a = audit_8640_toan_khong_gian()
    assert a["total_charts"] == 8640
    assert a["unique_4khoa_3truyen_patterns"] == 623
    assert a["tong_mon_distinct"] == 10
    assert a["quy_nhan_direction_counts"] == {"nghịch": 4320, "thuận": 4320}


def test_cau_tran_spelling_and_layer1_hygiene_across_8640_charts() -> None:
    assert "Câu Trần" in THIEN_TUONG_12
    assert "Câu Trận" not in THIEN_TUONG_12
    assert "Câu Trần" in _THIEN_TUONG_DOI_THUONG
    assert "Câu Trận" not in _THIEN_TUONG_DOI_THUONG

    src = DLN_SOURCE_PATH.read_text(encoding="utf-8")
    assert "Câu Trận" not in src
    assert "exc_info=True" not in src
    assert "PUBLIC_DOMAIN" not in src
    assert "urn:yi:" not in src
    assert not re.search(r"\bSP_[A-Z0-9_]+", src)

    for jz in range(60):
        ds, db = STEMS[jz % 10], BRANCHES[jz % 12]
        for nt in BRANCHES:
            for hb in BRANCHES:
                r = cast_dai_luc_nham(ds, db, hb, nt)
                l1 = r["reading_3_layers"]["layer_1_doi_thuong"]
                for text in _flatten_str(l1):
                    assert not _CJK_RE.search(text), f"CJK rò vào layer_1: {text!r}"
                    assert not _INTERNAL_TOKEN_RE.search(text), f"Mã nội bộ rò vào layer_1: {text!r}"
                    assert "PUBLIC-DOMAIN" not in text, f"Giấy phép thô rò vào layer_1: {text!r}"
                    assert "_" not in text, f"snake_case rò vào layer_1: {text!r}"
                    assert "  " not in text, f"Khoảng trắng kép tại layer_1: {text!r}"
                    for dup in _DUP_WORD_RE.finditer(text):
                        assert dup.group(0).lower() == "song song", f"Lặp từ tại {ds} {db} {hb}/{nt}: {text!r}"

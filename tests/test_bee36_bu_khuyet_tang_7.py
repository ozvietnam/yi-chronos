"""Kiểm thử Bee 36 (`decisions/0063`) — Bù khuyết Ngũ hành & Thần Số Tầng 7 (0-LLM, Zero-PII, < 20ms)."""
from __future__ import annotations

import json
import re
import statistics
import time
from pathlib import Path

import pytest

from core import doi_gio
from engine.cross_paradigm.bu_khuyet_tang_7 import (
    _PERSON_SUMMARY_CACHE,
    _cache_size,
    _clear_caches,
    _load_verified_pd_sources,
    analyze_partner_complement,
    build_tang_7_companions_summary,
    compute_personal_year_luu_nien_cross,
)

_ROOT = Path(__file__).resolve().parents[1]
_MOD_PATH = _ROOT / "engine" / "cross_paradigm" / "bu_khuyet_tang_7.py"
_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_DUP_WORD_RE = re.compile(r"\b([^\W\d_]+)\s+\1\b", re.IGNORECASE | re.UNICODE)

_FEAR_WORDS = (
    "đại hung",
    "chết chóc",
    "tai họa",
    "phá sản",
    "ly hôn",
    "họa lớn",
    "sát phạt",
    "tai ương",
    "tử vong",
    "xui xẻo",
    "đổ vỡ",
    "khốn cùng",
    "chắc chắn mất",
    "tai nạn",
    "tuyệt mạng",
    "khắc chết",
)

_GENDER_STEREOTYPES = (
    "đàn ông phải",
    "phụ nữ nên",
    "vợ đảm",
    "chồng trụ cột",
    "phái yếu",
    "nam giới thường",
    "nữ giới thường",
    "phận gái",
    "trai tráng phải",
)

SIX_PAIRS: list[tuple[dict, dict]] = [
    (
        {"birth_datetime_local": "1988-03-12T06:15:00", "gender": "nam", "full_birth_name": "Trần Văn Khoa", "current_name": "Khoa Trần"},
        {"birth_datetime_local": "1992-07-24T14:30:00", "gender": "nữ", "full_birth_name": "Nguyễn Thị Lan Anh", "current_name": "Lan Anh"},
    ),
    (
        {"birth_datetime_local": "1985-11-03T21:45:00", "gender": "nữ", "full_birth_name": "Lê Minh Châu", "current_name": "Minh Châu"},
        {"birth_datetime_local": "1996-01-19T09:10:00", "gender": "nam", "full_birth_name": "Phạm Đức Huy", "current_name": "Huy Phạm"},
    ),
    (
        {"birth_datetime_local": "1979-08-30T16:20:00", "gender": "nam", "full_birth_name": "Đặng Quốc Bảo", "current_name": "Bảo"},
        {"birth_datetime_local": "2000-05-05T03:50:00", "gender": "nữ", "full_birth_name": "Hoàng Gia Hân", "current_name": "Gia Hân"},
    ),
    (
        {"birth_datetime_local": "1990-12-28T11:05:00", "gender": "nữ", "full_birth_name": "Võ Thảo Vy", "current_name": "Vy Võ"},
        {"birth_datetime_local": "1984-02-15T07:30:00", "gender": "nam", "full_birth_name": "Bùi Minh Tuấn", "current_name": "Tuấn Bùi"},
    ),
    (
        {"birth_datetime_local": "1977-06-08T10:20:00", "gender": "nữ", "full_birth_name": "Phan Thu Trang", "current_name": "Thu Trang"},
        {"birth_datetime_local": "1994-10-02T22:15:00", "gender": "nam", "full_birth_name": "Vũ Hoàng Nam", "current_name": "Nam Vũ"},
    ),
    (
        {"birth_datetime_local": "1989-04-21T05:00:00", "gender": "nữ", "full_birth_name": "Trịnh Ngọc Mai", "current_name": None},
        {"birth_datetime_local": "1998-09-09T13:10:00", "gender": "nam", "full_birth_name": "Lý Quang Vinh", "current_name": "Vinh"},
    ),
]


def _jaccard4(a: str, b: str) -> float:
    ta = re.findall(r"\w+", a.lower())
    tb = re.findall(r"\w+", b.lower())
    sa = {" ".join(ta[i : i + 4]) for i in range(max(0, len(ta) - 3))}
    sb = {" ".join(tb[i : i + 4]) for i in range(max(0, len(tb) - 3))}
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def _check_clean_text(blob: str, ctx: str) -> None:
    low = blob.lower()
    assert not _CJK_RE.search(blob), f"CJK leak in {ctx}"
    for raw_tok in ("PUBLIC_DOMAIN", "SP_", "urn:yi:", "exc_info=True"):
        assert raw_tok not in blob, f"Raw token {raw_tok!r} in {ctx}"
    for bad in _FEAR_WORDS:
        assert bad not in low, f"Fear word {bad!r} in {ctx}"
    for st in _GENDER_STEREOTYPES:
        assert st not in low, f"Gender stereotype {st!r} in {ctx}"


def _check_no_dup_words(texts: list[str], ctx: str) -> None:
    for t in texts:
        m = _DUP_WORD_RE.search(t)
        assert not m, f"Duplicate adjacent word {m.group(0)!r} in {ctx}: {t}"


def test_source_static_guards_no_time_bomb_no_random() -> None:
    src = _MOD_PATH.read_text(encoding="utf-8")
    assert "2027" not in src
    assert "Đinh Mùi" not in src
    assert "exc_info=True" not in src
    assert "import random" not in src
    assert "from random" not in src
    assert "traceback" not in src


def test_personal_year_luu_nien_cross_contract_and_dynamic_years() -> None:
    profile = SIX_PAIRS[0][0]
    cases = [
        (2026, "Bính Ngọ", "2026-06-15T10:00:00"),
        (2027, "Đinh Mùi", "2027-02-01T10:00:00"),  # trước Lập Xuân 04/02/2027
        (2027, "Đinh Mùi", "2027-02-10T10:00:00"),  # sau Lập Xuân 04/02/2027
        (2028, "Mậu Thân", "2028-06-15T10:00:00"),
        (2030, "Canh Tuất", "2030-06-15T10:00:00"),
    ]
    for year, expected_cc, as_of in cases:
        res = compute_personal_year_luu_nien_cross(
            profile, reference_year=year, as_of_iso=as_of
        )
        assert res["zero_llm"] is True
        assert res["reference_year"] == year
        assert res["reference_year_can_chi"] == expected_cc
        assert str(year) in res["solar_term_boundary_note"]
        assert "01/01/" + str(year) in res["solar_term_boundary_note"]
        assert res["dung_than_element"] in ("kim", "mộc", "thủy", "hỏa", "thổ")
        assert 1 <= res["personal_year"] <= 9
        assert res["personal_year_element"] in ("kim", "mộc", "thủy", "hỏa", "thổ")
        assert res["than_so_summary"]["chaldean_available"] is True
        assert res["summary_10s"]
        assert res["priority_action"]
        assert isinstance(res["elapsed_ms"], float)
        blob = json.dumps(res, ensure_ascii=False)
        _check_clean_text(blob, f"self_cross_{year}")
        _check_no_dup_words([res["summary_10s"], res["priority_action"], res["solar_term_boundary_note"]], f"self_cross_{year}")
        if year != 2027:
            assert "2027" not in blob
            assert "Đinh Mùi" not in blob
        if as_of.startswith("2027-02-01"):
            assert res["before_lap_xuan"] is True
            assert "04/02/2027" in res["solar_term_boundary_note"]
            assert "Bính Ngọ" in res["solar_term_boundary_note"]
        if as_of.startswith("2027-02-10"):
            assert res["before_lap_xuan"] is False


def test_adr0040_1945_idempotent_no_double_shift() -> None:
    # Kiểm chứng 1945-05-15 (giờ Nhật +2h) không bị lùi đúp qua norm_iso_z + gio_chuan.
    naive_1945 = "1945-05-15T10:30:00"
    shifted_once = doi_gio.gio_chuan(doi_gio.norm_iso_z(naive_1945), "Asia/Ho_Chi_Minh")
    assert shifted_once == "1945-05-15T08:30:00+07:00"
    shifted_twice = doi_gio.gio_chuan(doi_gio.norm_iso_z(shifted_once), "Asia/Ho_Chi_Minh")
    assert shifted_twice == shifted_once

    utc_1945 = "1945-05-15T03:30:00Z"
    utc_once = doi_gio.gio_chuan(doi_gio.norm_iso_z(utc_1945), "Asia/Ho_Chi_Minh")
    assert utc_once == "1945-05-15T10:30:00+07:00"

    p_naive = {"birth_datetime_local": naive_1945, "gender": "nam", "full_birth_name": "Ngô Minh Tâm"}
    p_shifted = {"birth_datetime_local": shifted_once, "gender": "nam", "full_birth_name": "Ngô Minh Tâm"}
    p_partner = SIX_PAIRS[0][1]

    r1 = analyze_partner_complement(p_naive, p_partner, relation="spouse", reference_year=2027, as_of_iso="2027-02-10T09:00:00")
    r2 = analyze_partner_complement(p_shifted, p_partner, relation="spouse", reference_year=2027, as_of_iso="2027-02-10T09:00:00")
    assert r1["ngu_hanh_complement"] == r2["ngu_hanh_complement"]
    assert r1["harmony_score"] == r2["harmony_score"]
    assert r1["ba_dong_bu_tru"] == r2["ba_dong_bu_tru"]
    assert r1["year_cross"]["self_dung_than"] == r2["year_cross"]["self_dung_than"]
    assert "1945" not in json.dumps(r1, ensure_ascii=False)

    # Đối chiếu UTC Z vs +07:00 tương ứng
    r_z = compute_personal_year_luu_nien_cross(
        {"birth_datetime_local": utc_1945, "gender": "nam", "full_birth_name": "Ngô Minh Tâm"},
        reference_year=2027,
        as_of_iso="2027-02-10T09:00:00",
    )
    r_plus7 = compute_personal_year_luu_nien_cross(
        {"birth_datetime_local": utc_once, "gender": "nam", "full_birth_name": "Ngô Minh Tâm"},
        reference_year=2027,
        as_of_iso="2027-02-10T09:00:00",
    )
    assert r_z["dung_than_element"] == r_plus7["dung_than_element"]
    assert r_z["day_master_element"] == r_plus7["day_master_element"]
    assert r_z["luu_nien_verdict"] == r_plus7["luu_nien_verdict"]


def test_partner_complement_all_3_roles_and_verified_pd_sources() -> None:
    self_p, other_p = SIX_PAIRS[0]
    for rel in ("spouse", "child", "partner"):
        res = analyze_partner_complement(
            self_p, other_p, relation=rel, reference_year=2027, as_of_iso="2027-02-10T09:00:00"
        )
        assert res["zero_llm"] is True
        assert res["relation"] == rel
        assert len(res["ba_dong_bu_tru"]) == 3
        assert all(isinstance(line, str) and line.strip() for line in res["ba_dong_bu_tru"])
        assert 0 <= res["harmony_score"]["harmony_pct"] <= 100
        assert res["harmony_score"]["bat_tu_score"] is not None
        assert res["harmony_score"]["than_so_pct"] is not None
        assert res["ngu_hanh_complement"]["available"] is True
        assert res["than_so_complement"]["available"] is True
        assert res["than_so_complement"]["chaldean_available"] is True
        assert res["year_cross"]["self_personal_year"] is not None
        assert res["year_cross"]["partner_personal_year"] is not None
        assert res["sources"]
        for src in res["sources"]:
            bid = src["book_id"]
            manifest = _ROOT / "data" / "restored_books" / bid / "manifest.json"
            assert manifest.is_file(), f"Missing manifest for {bid}"
            assert json.loads(manifest.read_text(encoding="utf-8")).get("public_domain") is True
        _check_clean_text(json.dumps(res, ensure_ascii=False), f"rel_{rel}")
        _check_no_dup_words(
            [*res["ba_dong_bu_tru"], res["year_cross"]["pair_year_note"], res["year_cross"]["priority_action"]],
            f"rel_{rel}",
        )
    assert _load_verified_pd_sources()

    with pytest.raises(ValueError, match="relation"):
        analyze_partner_complement(self_p, other_p, relation="nguoi_la")


def test_zero_pii_output_and_cache() -> None:
    _clear_caches()
    self_p = {
        "birth_datetime_local": "1988-03-12T06:15:00",
        "gender": "nam",
        "full_birth_name": "Trần Văn Khoa",
        "current_name": "Khoa Trần",
        "label": "Bí Danh Riêng Tư",
    }
    partner_p = {
        "birth_datetime_local": "1992-07-24T14:30:00",
        "gender": "nữ",
        "full_birth_name": "Nguyễn Thị Lan Anh",
        "current_name": "Lan Anh",
        "label": "Vợ Yêu Của Khoa",
    }
    res = build_tang_7_companions_summary(
        self_p,
        [{**partner_p, "relation": "spouse"}],
        reference_year=2027,
        as_of_iso="2027-02-10T09:00:00",
    )
    forbidden = [
        "Trần Văn Khoa",
        "tran van khoa",
        "Khoa Trần",
        "khoa tran",
        "Bí Danh Riêng Tư",
        "Nguyễn Thị Lan Anh",
        "nguyen thi lan anh",
        "Lan Anh",
        "lan anh",
        "Vợ Yêu Của Khoa",
        "1988-03-12",
        "12/03/1988",
        "1988",
        "06:15",
        "1992-07-24",
        "24/07/1992",
        "1992",
        "14:30",
    ]
    out_blob = json.dumps(res, ensure_ascii=False).lower()
    for tok in forbidden:
        assert tok.lower() not in out_blob, f"PII leak {tok!r} in output"

    cache_blob = json.dumps(
        {k: v for k, v in _PERSON_SUMMARY_CACHE.items()},
        ensure_ascii=False,
    ).lower()
    for tok in forbidden:
        assert tok.lower() not in cache_blob, f"PII leak {tok!r} in cache"


def test_companions_summary_graceful_edge_cases() -> None:
    self_p = SIX_PAIRS[0][0]
    # 0 người thương
    empty_res = build_tang_7_companions_summary(self_p, [], reference_year=2027, as_of_iso="2027-02-10T09:00:00")
    assert empty_res["companion_count"] == 0
    assert empty_res["items"] == []
    assert empty_res["zero_llm"] is True
    assert empty_res["self_year_cross"]["reference_year"] == 2027

    # Trộn: chỉ có YYYY-MM-DD (thiếu giờ), thiếu họ tên, hồ sơ rỗng, phần tử sai kiểu
    mixed_companions = [
        {"relation": "spouse", "birth_datetime_local": "1991-04-05", "gender": "nữ"},  # thiếu tên + giờ
        {"relation": "child", "birth_date": "2018-11-20", "full_birth_name": "Trần Bảo An"},  # thiếu giờ
        {"relation": "partner"},  # rỗng
        "bad-entry",  # type: ignore[list-item]
    ]
    res = build_tang_7_companions_summary(
        self_p, mixed_companions, reference_year=2028, as_of_iso="2028-06-01T09:00:00"
    )
    assert res["reference_year_can_chi"] == "Mậu Thân"
    assert res["companion_count"] == 3
    assert res["skipped_count"] == 1
    assert res["by_relation"] == {"spouse": 1, "child": 1, "partner": 1}
    assert res["items"][0]["data_completeness"]["partner_has_birth_time"] is False
    assert res["items"][0]["data_completeness"]["partner_has_full_name"] is False
    assert res["items"][0]["than_so_complement"]["personal_year_pair"] is not None
    assert res["items"][1]["slot_label"] == "Con #1"
    assert res["items"][2]["data_completeness"]["partner_has_birth_date"] is False
    blob = json.dumps(res, ensure_ascii=False)
    assert "2027" not in blob
    assert "Đinh Mùi" not in blob
    assert "Trần Bảo An" not in blob
    assert "2018" not in blob
    assert "1991" not in blob
    _check_clean_text(blob, "mixed_companions")

    # Self rỗng hoàn toàn
    blank = compute_personal_year_luu_nien_cross({}, reference_year=2028, as_of_iso="2028-06-01T09:00:00")
    assert blank["has_birth_date"] is False
    assert blank["reference_year_can_chi"] == "Mậu Thân"
    assert blank["zero_llm"] is True

    # Định dạng ngày lỗi
    bad_date = compute_personal_year_luu_nien_cross({"birth_datetime_local": "2020-02-31"}, reference_year=2028)
    assert bad_date["has_birth_date"] is False
    assert bad_date["notes"]


def test_max_jaccard4_diversity_across_6_pairs_and_3_roles() -> None:
    role_max: dict[str, float] = {}
    for rel in ("spouse", "child", "partner"):
        outs = [
            analyze_partner_complement(
                a, b, relation=rel, reference_year=2027, as_of_iso="2027-02-10T09:00:00"
            )
            for a, b in SIX_PAIRS
        ]
        texts_3 = [" ".join(o["ba_dong_bu_tru"]) for o in outs]
        texts_full = [
            " ".join(o["ba_dong_bu_tru"]) + " " + o["year_cross"]["pair_year_note"] + " " + o["year_cross"]["priority_action"]
            for o in outs
        ]
        max_3 = max(_jaccard4(texts_3[i], texts_3[j]) for i in range(6) for j in range(i + 1, 6))
        max_full = max(_jaccard4(texts_full[i], texts_full[j]) for i in range(6) for j in range(i + 1, 6))
        role_max[rel] = max(max_3, max_full)
        assert max_3 < 0.30, f"{rel} 3-line maxJaccard4={max_3:.4f} >= 0.30"
        assert max_full < 0.30, f"{rel} full maxJaccard4={max_full:.4f} >= 0.30"
        for i, o in enumerate(outs):
            _check_no_dup_words(
                [*o["ba_dong_bu_tru"], o["year_cross"]["pair_year_note"], o["year_cross"]["priority_action"]],
                f"{rel}_pair{i}",
            )

    # Khác biệt giữa 3 vai trò trên cùng 1 cặp
    same_pair_outs = [
        analyze_partner_complement(
            SIX_PAIRS[0][0], SIX_PAIRS[0][1], relation=rel, reference_year=2027, as_of_iso="2027-02-10T09:00:00"
        )
        for rel in ("spouse", "child", "partner")
    ]
    role_texts = [" ".join(o["ba_dong_bu_tru"]) for o in same_pair_outs]
    cross_role_max = max(_jaccard4(role_texts[i], role_texts[j]) for i in range(3) for j in range(i + 1, 3))
    assert cross_role_max < 0.30, f"cross-role maxJaccard4={cross_role_max:.4f} >= 0.30"

    # Khác biệt giữa 6 hồ sơ trên hàm giao thoa năm cá nhân × Lưu Niên
    self_outs = [
        compute_personal_year_luu_nien_cross(a, reference_year=2027, as_of_iso="2027-02-10T09:00:00")
        for a, _b in SIX_PAIRS
    ]
    self_texts = [f"{o['summary_10s']} {o['priority_action']}" for o in self_outs]
    self_max = max(_jaccard4(self_texts[i], self_texts[j]) for i in range(6) for j in range(i + 1, 6))
    assert self_max < 0.30, f"self-cross maxJaccard4={self_max:.4f} >= 0.30"

    print(f"JACCARD4_REPORT: spouse/child/partner={role_max} cross_role={cross_role_max:.4f} self_cross={self_max:.4f}")


def test_latency_cold_and_warm_under_20ms() -> None:
    _clear_caches()
    t0 = time.perf_counter()
    analyze_partner_complement(
        SIX_PAIRS[0][0], SIX_PAIRS[0][1], relation="spouse", reference_year=2027, as_of_iso="2027-02-10T09:00:00"
    )
    cold_ms = (time.perf_counter() - t0) * 1000.0
    assert cold_ms < 2000.0

    # Làm ấm đủ 6 cặp rồi đo 30 lần đường ấm
    for a, b in SIX_PAIRS:
        analyze_partner_complement(a, b, relation="spouse", reference_year=2027, as_of_iso="2027-02-10T09:00:00")

    samples: list[float] = []
    roles = ("spouse", "child", "partner")
    for i in range(30):
        a, b = SIX_PAIRS[i % len(SIX_PAIRS)]
        ts = time.perf_counter()
        analyze_partner_complement(a, b, relation=roles[i % 3], reference_year=2027, as_of_iso="2027-02-10T09:00:00")
        samples.append((time.perf_counter() - ts) * 1000.0)
    samples.sort()
    p50 = statistics.median(samples)
    p95 = samples[int(0.95 * (len(samples) - 1))]
    print(f"LATENCY_REPORT: cold_ms={cold_ms:.2f} warm_p50_ms={p50:.3f} warm_p95_ms={p95:.3f} cache_entries={_cache_size()}")
    assert p50 < 20.0, f"warm_p50_ms={p50:.3f} >= 20ms"
    assert p95 < 20.0, f"warm_p95_ms={p95:.3f} >= 20ms"

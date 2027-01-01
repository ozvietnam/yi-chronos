"""Kiểm thử Đợt 432: bản vá chống Barnum & cân bằng mật độ sao `holistic_verifier` V2."""
from __future__ import annotations

import re
from collections import Counter

from engine.tu_vi.an_sao import cast_la_so
from engine.tu_vi.holistic_verifier import verify_holistic_tu_vi

_WORD_RE = re.compile(r"\w+", flags=re.UNICODE)
_STAR_NAMES = (
    "Tử Vi", "Thiên Tướng", "Thiên Phủ", "Thiên Cơ", "Cự Môn", "Thái Âm",
    "Thất Sát", "Phá Quân", "Tham Lang", "Vũ Khúc", "Liêm Trinh",
    "Thái Dương", "Thiên Đồng", "Thiên Lương",
)
_BANNED_TIER1 = (
    "Tam phương", "Tứ chính", "Tuần/Triệt", "Vô Chính Diệu",
    "Hóa Kỵ", "Hóa Lộc", "chắc chắn",
)
_SE_WORD_RE = re.compile(r"\bsẽ\b", flags=re.IGNORECASE | re.UNICODE)


def _sample_charts() -> list[dict]:
    charts = []
    stems = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
    branches = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
    for i in range(60):
        charts.append(
            cast_la_so(
                lunar_month=1 + (i % 12),
                lunar_day=1 + ((i * 5) % 28),
                hour_branch=branches[(i * 7) % 12],
                year_stem=stems[i % 10],
                year_branch=branches[i % 12],
                gender="nam" if i % 2 == 0 else "nữ",
            )
        )
    return charts


def test_holistic_v2_balanced_density_and_anti_barnum_jaccard() -> None:
    charts = _sample_charts()
    prim = Counter()
    word_sets: list[set[str]] = []
    for ls in charts:
        out = verify_holistic_tu_vi(ls)
        assert out["verifier_revision"] == 2
        assert out["pho_khi_chat"]["total_pct"] == 100
        prim[out["pho_khi_chat"]["primary_style_vi"]] += 1
        blob = " ".join(out["tier1_plain_vi"]["lines"])
        blob_no_prefix = blob.replace("Bức tranh toàn cục Tử Vi:", "")
        for banned in (*_BANNED_TIER1, *_STAR_NAMES):
            assert banned not in blob_no_prefix, f"Leak {banned!r} in Tầng 1: {blob}"
        assert not _SE_WORD_RE.search(blob_no_prefix), f"Prophecy word 'sẽ' in Tầng 1: {blob}"
        word_sets.append(set(_WORD_RE.findall(blob.lower())))

    # Star-density fix: "Thực tế & kỷ luật" must no longer collapse to ~2.7%
    assert prim["Thực tế & kỷ luật"] >= 5, prim

    # Anti-Barnum: mean pairwise word-set Jaccard stays < 0.48 on 60 diverse charts (1,770 pairs)
    j_vals = []
    for i in range(len(word_sets)):
        for j in range(i + 1, len(word_sets)):
            u = len(word_sets[i] | word_sets[j])
            j_vals.append(len(word_sets[i] & word_sets[j]) / u if u else 0.0)
    mean_j = sum(j_vals) / len(j_vals)
    assert mean_j < 0.48, f"mean Jaccard too high: {mean_j:.4f}"


def test_holistic_v2_same_area_merges_sentence() -> None:
    la_so = {
        "menh_index": 0,
        "than_index": 2,
        "chinh_tinh": {"Vũ Khúc": 0, "Thiên Phủ": 0, "Liêm Trinh": 4, "Thất Sát": 8},
        "phu_tinh": {"Thiên Khôi": 0, "Tả Phù": 0},
        "sat_tinh": {"Kình Dương": 0, "Đà La": 0},
        "tu_hoa": {"Lộc": "Vũ Khúc", "Kỵ": "Liêm Trinh"},
        "do_sang": {"Vũ Khúc": {"level": "miếu"}},
        "tuan": [],
        "triet": [],
    }
    out = verify_holistic_tu_vi(la_so)
    blob = " ".join(out["tier1_plain_vi"]["lines"])
    assert "cùng dồn về nhịp sống cá nhân" in blob
    assert "Mảng nổi trội về trợ lực:" not in blob


def test_holistic_v2_even_area_branches() -> None:
    base = {
        "menh_index": 0,
        "than_index": 2,
        "chinh_tinh": {"Thiên Cơ": 0},
        "phu_tinh": {},
        "sat_tinh": {},
        "tu_hoa": {},
        "do_sang": {},
        "tuan": [],
        "triet": [],
    }
    both_even = verify_holistic_tu_vi(base)
    assert "Các mảng trợ lực và áp lực phân bố khá đều." in both_even["tier1_plain_vi"]["lines"]

    sup_even = verify_holistic_tu_vi({**base, "sat_tinh": {"Kình Dương": 4}})
    assert (
        "Trợ lực phân bố khá đều giữa các mảng. Mảng cần giữ nhịp cẩn trọng: công việc và tiến độ nghề nghiệp."
        in sup_even["tier1_plain_vi"]["lines"]
    )

    fric_even = verify_holistic_tu_vi({**base, "phu_tinh": {"Thiên Khôi": 8}})
    assert (
        "Mảng nổi trội về trợ lực: thu chi và quỹ dự phòng. Áp lực phân bố khá đều giữa các mảng."
        in fric_even["tier1_plain_vi"]["lines"]
    )

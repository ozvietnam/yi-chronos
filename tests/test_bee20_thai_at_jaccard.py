# -*- coding: utf-8 -*-
"""Kiểm thử Bee 20 (ADR-0059): hạ maxJaccard4 của Thái Ất tầng 1 xuống < 0.30 tất định, 0-LLM, 0-PII."""
from __future__ import annotations

import json
import random
import re
from datetime import datetime, timedelta

from engine.tam_thuc.thai_at import (
    tinh_thai_at_nien_gia,
    tinh_thai_at_thoi_gia_from_datetime,
)

_BENCH_8_2027 = (
    "2027-02-06T09:00:00",
    "2027-03-15T13:30:00",
    "2027-05-02T17:15:00",
    "2027-06-25T07:45:00",
    "2027-08-12T11:20:00",
    "2027-09-28T19:10:00",
    "2027-11-14T22:05:00",
    "2027-12-29T05:30:00",
)

_LAYER1_KEYS = (
    "nhan_dien_nhanh",
    "nhip_hanh_dong",
    "viec_nen_lam",
    "dieu_nen_giam",
    "moc_thoi_gian_vi",
    "goi_y_2027",
    "tong_ket",
)
_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_SCARE_RE = re.compile(
    r"(?<!\w)(?:"
    r"hung|cát|đại\s+hung|đại\s+cát|tai\s+họa|tai\s+ương|xui\s+xẻo|xui|"
    r"vận\s+hạn|đoán\s+vận|đại\s+kỵ|tử\s+địa|tuyệt\s+địa|kiếp\s+nạn|"
    r"đen\s+đủi|đại\s+nạn|đổ\s+vỡ|phá\s+sản|chết|họa|tai|xấu|thất\s+bại\s+nặng"
    r")(?!\w)",
    re.IGNORECASE,
)
_JARGON_RE = re.compile(
    r"(?<!\w)(?:"
    r"thái\s+ất|văn\s+xương|thủy\s+kích|kế\s+thần|dương\s+độn|âm\s+độn|"
    r"đơn\s+toán|đoản\s+toán|trường\s+toán|tích\s+niên|thượng\s+nguyên|"
    r"vô\s+thiên|vô\s+địa|vô\s+nhân|ngũ\s+hành|bát\s+quái|cửu\s+cung|"
    r"cung\s+(?:càn|ly|cấn|chấn|đoài|khôn|khảm|tốn)|"
    r"can\s+chi|niên\s+gia|thời\s+gia|"
    r"cục|toán\s+số|chu_toan|khach_toan|dinh_toan|cuc_72|"
    r"mod|modulo|epoch|algorithm|api|json|schema|llm|hash|index|base\s+rate"
    r")(?!\w)",
    re.IGNORECASE,
)
_PALACE_NAME_RE = re.compile(r"(?<!\w)(?:Càn|Ly|Cấn|Chấn|Đoài|Khôn|Khảm|Tốn)(?!\w)")
_SNAKE_CASE_RE = re.compile(r"\b[a-z]+_[a-z0-9_]+\b")
_EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
_PHONE_RE = re.compile(r"(?<!\d)0\d{8,10}(?!\d)")


def _ngrams4(text: str) -> set[tuple[str, ...]]:
    toks = re.findall(r"[^\s.,;:!?()\[\]{}\"'–—\-·/]+", text.lower())
    if len(toks) < 4:
        return {tuple(toks)}
    return {tuple(toks[i : i + 4]) for i in range(len(toks) - 3)}


def _jaccard(a: set[tuple[str, ...]], b: set[tuple[str, ...]]) -> float:
    return len(a & b) / len(a | b) if (a or b) else 1.0


def _measure_jaccard4(charts: list[dict], exclude_moc: bool = False) -> tuple[float, float, float, int]:
    gram_sets = []
    for c in charts:
        l1 = c["reading_3_layers"]["layer_1_doi_thuong"]
        text = " ".join(v for k, v in l1.items() if not (exclude_moc and k == "moc_thoi_gian_vi"))
        gram_sets.append(_ngrams4(text))
    all_scores: list[float] = []
    same_palace_scores: list[float] = []
    for i in range(len(charts)):
        for j in range(i + 1, len(charts)):
            s = _jaccard(gram_sets[i], gram_sets[j])
            all_scores.append(s)
            if charts[i]["thai_at"]["cung"] == charts[j]["thai_at"]["cung"]:
                same_palace_scores.append(s)
    return (
        max(all_scores),
        sum(all_scores) / len(all_scores),
        max(same_palace_scores) if same_palace_scores else 0.0,
        len(same_palace_scores),
    )


def _assert_clean_layer1(l1: dict, ctx: str) -> None:
    assert tuple(l1.keys()) == _LAYER1_KEYS, f"{ctx}: thay đổi khóa tầng 1: {tuple(l1.keys())}"
    for key, val in l1.items():
        assert isinstance(val, str) and val.strip(), f"{ctx}.{key}: rỗng"
        assert not _CJK_RE.search(val), f"{ctx}.{key}: lộ CJK -> {val!r}"
        assert not _SCARE_RE.search(val), f"{ctx}.{key}: lộ từ hù dọa -> {val!r}"
        assert not _JARGON_RE.search(val), f"{ctx}.{key}: lộ thuật ngữ cổ/kỹ thuật -> {val!r}"
        assert not _PALACE_NAME_RE.search(val), f"{ctx}.{key}: lộ tên cung -> {val!r}"
        assert not _SNAKE_CASE_RE.search(val), f"{ctx}.{key}: lộ snake_case -> {val!r}"
        assert not _EMAIL_RE.search(val), f"{ctx}.{key}: lộ email -> {val!r}"
        assert not _PHONE_RE.search(val), f"{ctx}.{key}: lộ số điện thoại -> {val!r}"


def test_bench_8_2027_jaccard4_below_030() -> None:
    charts = [tinh_thai_at_thoi_gia_from_datetime(ts, "Asia/Ho_Chi_Minh") for ts in _BENCH_8_2027]
    for ts, c in zip(_BENCH_8_2027, charts):
        _assert_clean_layer1(c["reading_3_layers"]["layer_1_doi_thuong"], ts)

    max_all, avg_all, max_same, n_same = _measure_jaccard4(charts, exclude_moc=False)
    max_no_moc, _, _, _ = _measure_jaccard4(charts, exclude_moc=True)
    assert n_same >= 3, "Mẫu 8 mốc chuẩn phải có các cặp cùng cung Thái Ất"
    assert max_all < 0.30, f"maxJaccard4={max_all:.4f} >= 0.30"
    assert max_no_moc < 0.30, f"maxJaccard4 (bỏ moc_thoi_gian_vi)={max_no_moc:.4f} >= 0.30"
    assert max_same < 0.30, f"same-palace maxJaccard4={max_same:.4f} >= 0.30"
    assert avg_all < 0.10, f"avgJaccard4={avg_all:.4f} >= 0.10"


def test_random_24_2027_distinct_cuc_jaccard4_below_030() -> None:
    rng = random.Random(20270059)
    base = datetime(2027, 1, 1, 0, 0)
    charts: list[dict] = []
    seen: set[tuple[str, int]] = set()
    while len(charts) < 24:
        dt = base + timedelta(
            days=rng.randint(0, 364),
            hours=rng.randint(0, 23),
            minutes=rng.choice([0, 15, 30, 45]),
        )
        chart = tinh_thai_at_thoi_gia_from_datetime(dt.isoformat(), "Asia/Ho_Chi_Minh")
        key = (chart["don_mode"], chart["cuc_72"])
        if key not in seen:
            seen.add(key)
            charts.append(chart)
            _assert_clean_layer1(chart["reading_3_layers"]["layer_1_doi_thuong"], dt.isoformat())

    max_all, avg_all, max_same, n_same = _measure_jaccard4(charts, exclude_moc=False)
    max_no_moc, _, _, _ = _measure_jaccard4(charts, exclude_moc=True)
    assert n_same >= 10, "Mẫu 24 mốc 2027 phải phủ đủ nhiều cặp cùng cung Thái Ất"
    assert max_all < 0.30, f"24-sample maxJaccard4={max_all:.4f} >= 0.30"
    assert max_no_moc < 0.30, f"24-sample maxJaccard4 (bỏ moc_thoi_gian_vi)={max_no_moc:.4f} >= 0.30"
    assert max_same < 0.30, f"24-sample same-palace maxJaccard4={max_same:.4f} >= 0.30"
    assert avg_all < 0.10, f"24-sample avgJaccard4={avg_all:.4f} >= 0.10"


def test_all_216_charts_clean_deterministic_and_coords_preserved() -> None:
    nien_72 = [tinh_thai_at_nien_gia(y) for y in range(2024, 2096)]
    duong_72 = [
        tinh_thai_at_thoi_gia_from_datetime(
            (datetime(2027, 2, 6, 0, 30) + timedelta(hours=2 * i)).isoformat(),
            "Asia/Ho_Chi_Minh",
        )
        for i in range(72)
    ]
    am_72 = [
        tinh_thai_at_thoi_gia_from_datetime(
            (datetime(2027, 7, 15, 0, 30) + timedelta(hours=2 * i)).isoformat(),
            "Asia/Ho_Chi_Minh",
        )
        for i in range(72)
    ]
    assert len(nien_72) + len(duong_72) + len(am_72) == 216
    for group_name, charts in (("nien_72", nien_72), ("duong_72", duong_72), ("am_72", am_72)):
        for idx, c in enumerate(charts):
            _assert_clean_layer1(c["reading_3_layers"]["layer_1_doi_thuong"], f"{group_name}[{idx}]")

    # Bảo toàn tuyệt đối phép tính tọa độ/cục/toán số & tính tất định
    sample_a = tinh_thai_at_thoi_gia_from_datetime("2027-02-06T09:00:00", "Asia/Ho_Chi_Minh")
    sample_b = tinh_thai_at_thoi_gia_from_datetime("2027-02-06T09:00:00", "Asia/Ho_Chi_Minh")
    assert json.dumps(sample_a, ensure_ascii=False, sort_keys=True) == json.dumps(
        sample_b, ensure_ascii=False, sort_keys=True
    )
    assert sample_a["cuc_72"] == 54
    assert sample_a["don_mode"] == "duong"
    assert sample_a["thai_at"]["cung"] == 2
    assert sample_a["thai_at"]["nam_trong_cung"] == 3
    assert sample_a["van_xuong"] == {"than": "Khôn", "cung": 7}
    assert sample_a["ke_than"] == {"than": "Dậu", "cung": 6}
    assert sample_a["thuy_kich"] == {"than": "Sửu", "cung": 3}
    assert sample_a["toan_so"]["chu_toan"] == 4
    assert sample_a["toan_so"]["khach_toan"] == 11
    assert sample_a["toan_so"]["dinh_toan"] == 15

    y2027 = tinh_thai_at_nien_gia(2027)
    assert y2027["cuc_72"] == 56
    assert y2027["toan_so"]["dinh_toan"] == 22


def test_nien_gia_2024_2025_and_adjacent_years_jaccard4() -> None:
    def _l1_grams(chart: dict, exclude_moc: bool = False) -> set[tuple[str, ...]]:
        l1 = chart["reading_3_layers"]["layer_1_doi_thuong"]
        text = " ".join(v for k, v in l1.items() if not (exclude_moc and k == "moc_thoi_gian_vi"))
        return _ngrams4(text)

    y2024 = tinh_thai_at_nien_gia(2024)
    y2025 = tinh_thai_at_nien_gia(2025)
    assert y2024["cuc_72"] == 53
    assert y2024["can_chi_nam"] == "Giáp Thìn"
    assert y2025["cuc_72"] == 54
    assert y2025["can_chi_nam"] == "Ất Tỵ"
    assert json.dumps(y2024, ensure_ascii=False, sort_keys=True) == json.dumps(
        tinh_thai_at_nien_gia(2024), ensure_ascii=False, sort_keys=True
    )

    j_24_25 = _jaccard(_l1_grams(y2024), _l1_grams(y2025))
    j_24_25_nm = _jaccard(_l1_grams(y2024, exclude_moc=True), _l1_grams(y2025, exclude_moc=True))
    assert j_24_25 < 0.25, f"Niên Gia 2024-2025 Jaccard4={j_24_25:.4f} >= 0.25"
    assert j_24_25_nm < 0.25, f"Niên Gia 2024-2025 Jaccard4 (bỏ moc)={j_24_25_nm:.4f} >= 0.25"

    window = {y: tinh_thai_at_nien_gia(y) for y in range(2020, 2031)}
    for y, chart in window.items():
        _assert_clean_layer1(chart["reading_3_layers"]["layer_1_doi_thuong"], f"nien_gia:{y}")
    for y in range(2020, 2030):
        j_pair = _jaccard(_l1_grams(window[y]), _l1_grams(window[y + 1]))
        j_pair_nm = _jaccard(_l1_grams(window[y], exclude_moc=True), _l1_grams(window[y + 1], exclude_moc=True))
        assert j_pair < 0.28, f"Niên Gia {y}-{y + 1} Jaccard4={j_pair:.4f} >= 0.28"
        assert j_pair_nm < 0.28, f"Niên Gia {y}-{y + 1} Jaccard4 (bỏ moc)={j_pair_nm:.4f} >= 0.28"

    cycle_72 = [tinh_thai_at_nien_gia(y) for y in range(2024, 2097)]
    for idx in range(72):
        y1 = 2024 + idx
        j_c = _jaccard(_l1_grams(cycle_72[idx]), _l1_grams(cycle_72[idx + 1]))
        j_c_nm = _jaccard(
            _l1_grams(cycle_72[idx], exclude_moc=True),
            _l1_grams(cycle_72[idx + 1], exclude_moc=True),
        )
        assert j_c < 0.28, f"Niên Gia {y1}-{y1 + 1} Jaccard4={j_c:.4f} >= 0.28"
        assert j_c_nm < 0.28, f"Niên Gia {y1}-{y1 + 1} Jaccard4 (bỏ moc)={j_c_nm:.4f} >= 0.28"

    # Kiểm soát văn phong tự nhiên & không rò số kỹ thuật trên toàn bộ 360 năm (1864..2223)
    tich_nien_re = re.compile(r"\b10\d{6}\b")
    raw_cycle_re = re.compile(r"(?:bậc\s+\d+/72|vòng\s+\d+/360|chặng\s+\d+/360|nấc\s+\d+/24|\b\d+/\d+\b|\(\d+\s+(?:đối|dưới|trên|so)\s+\d+\))", re.IGNORECASE)
    dup_word_re = re.compile(r"(?<!\w)(\w+)\s+\1(?!\w)", re.IGNORECASE)
    bad_vi_re = re.compile(r"(?:bằng\s+.*\bbằng\b|tại phía|phía hướng|độ rộng rộng|vướng ôm|duy trì cắt|coi chừng giữ mãi)", re.IGNORECASE)
    allowed_dups = {"song song"}
    for y in range(1864, 2224):
        chart = tinh_thai_at_nien_gia(y)
        l1 = chart["reading_3_layers"]["layer_1_doi_thuong"]
        _assert_clean_layer1(l1, f"nien_gia:{y}")
        if chart["thai_at"]["nam_trong_cung"] == 2:
            assert "cách giữ nhịp tốt" not in l1["goi_y_2027"].lower(), f"{y}: còn câu cũ ở step 2 -> {l1['goi_y_2027']!r}"
            assert "một thói quen tốt cho " in l1["goi_y_2027"].lower(), f"{y}: thiếu câu step 2 mới -> {l1['goi_y_2027']!r}"
            giu_nhip_hits = re.findall(r"giữ nhịp", " ".join(l1.values()), re.IGNORECASE)
            assert len(giu_nhip_hits) <= 1, f"{y}: lặp 'giữ nhịp' {len(giu_nhip_hits)} lần ở step 2"
        for key, val in l1.items():
            assert not tich_nien_re.search(val), f"{y}.{key}: rò tich_nien -> {val!r}"
            assert not raw_cycle_re.search(val), f"{y}.{key}: rò chỉ số kỹ thuật -> {val!r}"
            for m in dup_word_re.finditer(val):
                assert m.group(0).lower() in allowed_dups, f"{y}.{key}: lặp từ {m.group(0)!r} -> {val!r}"
            assert not bad_vi_re.search(val), f"{y}.{key}: lỗi văn phong -> {val!r}"

    # Định dạng năm âm lịch sử dùng 'trước Công nguyên' nhất quán
    y_bc = tinh_thai_at_nien_gia(-500)["reading_3_layers"]["layer_1_doi_thuong"]
    assert "trước Công nguyên" in y_bc["moc_thoi_gian_vi"]
    assert "năm 500 trước Công nguyên" in y_bc["nhip_hanh_dong"]
    assert "Năm 500 trước Công nguyên" in y_bc["tong_ket"]

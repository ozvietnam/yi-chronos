# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Bee 29 (`decisions/0059`): khử lặp khuôn văn `engine/bat_tu/luan_giai.py`.

Khóa chặt:
1. 8 lá tổng hợp đa dạng (đủ 5 hành Nhật chủ, âm/dương, nam/nữ, 1972–2001, 28 cặp) và
   16 lá tổng hợp (1970–2002, 120 cặp): `maxJaccard4 < 0.30` (cả `alnum` lẫn `ws`,
   cả đầu ra gốc `raw_all`/`raw_narr` lẫn sau `sanitize_bat_tu_public`).
2. Tính tất định 100% (chạy lặp hai lần giống hệt từng khóa JSON, 0 LLM, 0 random, 0 PII).
3. Sạch rò rỉ: 0 CJK, 0 `"máy xét"`, 0 `"PUBLIC_DOMAIN"`, 0 `"SP_"`, 0 `"urn:yi:"`,
   0 `"exc_info=True"`, 0 `"Thiệu Vĩ Hoa"` ngoài `source_ref` (và 0 hoàn toàn sau sanitize),
   không đóng cứng `"2027"`, giữ lũy đẳng `clean_bat_tu_public_text`.
4. Bảo toàn 17 khóa nội dung + `method_id` + `source_ref` và toàn vẹn JSON `batTuMau.json`.
"""
from __future__ import annotations

import json
import pathlib
import re
from itertools import combinations

from engine.bat_tu import cast_bat_tu, compose_luan_giai
from engine.bat_tu.public_sanitize import clean_bat_tu_public_text, sanitize_bat_tu_public

_SYNTH_8: tuple[tuple[str, str, int], ...] = (
    ("1972-03-10T07:30", "nam", 54),
    ("1976-06-18T11:15", "nữ", 50),
    ("1981-09-22T15:45", "nam", 45),
    ("1985-12-05T19:20", "nữ", 41),
    ("1989-02-20T05:10", "nam", 37),
    ("1993-05-14T13:35", "nữ", 33),
    ("1997-08-29T21:50", "nam", 29),
    ("2001-11-09T03:05", "nữ", 25),
)

_SYNTH_16: tuple[tuple[str, str, int], ...] = _SYNTH_8 + (
    ("1970-01-25T09:15", "nữ", 56),
    ("1974-04-12T17:40", "nam", 52),
    ("1979-07-07T02:20", "nữ", 47),
    ("1983-10-30T14:10", "nam", 43),
    ("1987-01-11T06:50", "nữ", 39),
    ("1991-04-28T20:25", "nam", 35),
    ("1995-07-19T08:05", "nữ", 31),
    ("2002-10-15T23:10", "nam", 24),
)

_EXPECTED_KEYS = frozenset({
    "method_id",
    "source_ref",
    "paradigm_guard",
    "overview",
    "cuong_do_nhat_chu",
    "ngu_hanh_balance",
    "cach_cuc_luan",
    "extreme_pattern_luan",
    "dung_than_luan",
    "thap_than_pattern",
    "favorable_combinations",
    "warnings",
    "truong_sinh_luan",
    "than_sat_highlights",
    "dai_van_current",
    "bo_huong",
    "tinh_cach",
    "muoi_than_tru",
    "luan_sau_0069",
    "closing",
})

_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
_FORBIDDEN_ALWAYS = ("máy xét", "PUBLIC_DOMAIN", "SP_", "urn:yi:", "exc_info=True", "2027")


def _flatten(obj: object) -> list[str]:
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        return [s for v in obj.values() for s in _flatten(v)]
    if isinstance(obj, list):
        return [s for v in obj for s in _flatten(v)]
    return []


def _flatten_narratives(doc: dict) -> list[str]:
    parts = [doc["overview"], doc["paradigm_guard"], doc["closing"]]
    for key in (
        "cuong_do_nhat_chu",
        "ngu_hanh_balance",
        "cach_cuc_luan",
        "dung_than_luan",
        "truong_sinh_luan",
        "than_sat_highlights",
        "dai_van_current",
        "bo_huong",
    ):
        parts.append(doc[key].get("narrative", ""))
    if doc.get("extreme_pattern_luan"):
        parts.append(doc["extreme_pattern_luan"].get("narrative", ""))
    for prof in doc["thap_than_pattern"].get("profiles", []):
        parts.append(prof.get("narrative", ""))
    for item in doc["favorable_combinations"] + doc["warnings"]:
        parts.append(item.get("narrative", ""))
    for key in ("tinh_cach", "muoi_than_tru"):
        sec = doc[key]
        parts.append(sec.get("chua_chep", ""))
        parts.append(sec.get("cach_xet", ""))
        for item in sec.get("loi_sach", []):
            parts.append(item.get("narrative", ""))
    return parts


def _ngrams4(text: str, *, alnum: bool) -> set[tuple[str, ...]]:
    toks = re.findall(r"\w+", text.lower()) if alnum else text.lower().split()
    return {tuple(toks[i : i + 4]) for i in range(max(0, len(toks) - 3))}


def _max_avg_jaccard4(texts: list[str], *, alnum: bool) -> tuple[float, float]:
    sets = [_ngrams4(t, alnum=alnum) for t in texts]
    vals = [
        len(sets[i] & sets[j]) / len(sets[i] | sets[j]) if (sets[i] | sets[j]) else 0.0
        for i, j in combinations(range(len(sets)), 2)
    ]
    return max(vals), sum(vals) / len(vals)


def _walk_strings(obj: object, path: str = ""):
    if isinstance(obj, str):
        yield path, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from _walk_strings(v, f"{path}.{k}" if path else str(k))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _walk_strings(v, f"{path}[{i}]")


def test_synth_8_and_16_diversity_and_jaccard4_below_030() -> None:
    states = [cast_bat_tu(birth_datetime_local=dt, gender=g) for dt, g, _ in _SYNTH_16]
    elements = {s["tu_tru"]["day_master"]["element"] for s in states[:8]}
    polarities = {s["tu_tru"]["day_master"]["polarity"] for s in states[:8]}
    genders = {g for _, g, _ in _SYNTH_8}
    assert elements == {"mộc", "hỏa", "thổ", "kim", "thủy"}
    assert polarities == {"dương", "âm"}
    assert genders == {"nam", "nữ"}

    raws = [compose_luan_giai(st, current_age=age) for st, (_, _, age) in zip(states, _SYNTH_16)]
    pubs = [sanitize_bat_tu_public(r) for r in raws]

    for label, sub_raw, sub_pub in (("synth8", raws[:8], pubs[:8]), ("synth16", raws, pubs)):
        for mode, fn, src in (
            ("raw_all", _flatten, sub_raw),
            ("raw_narr", _flatten_narratives, sub_raw),
            ("pub_all", _flatten, sub_pub),
            ("pub_narr", _flatten_narratives, sub_pub),
        ):
            texts = [" ".join(fn(r)) for r in src]
            for alnum in (True, False):
                mx, avg = _max_avg_jaccard4(texts, alnum=alnum)
                assert mx < 0.30, f"{label} {mode} alnum={alnum}: max={mx:.4f} >= 0.30 (avg={avg:.4f})"


def test_deterministic_clean_and_no_leak_or_clock_bomb() -> None:
    for dt, g, age in _SYNTH_16:
        st = cast_bat_tu(birth_datetime_local=dt, gender=g)
        r1 = compose_luan_giai(st, current_age=age)
        r2 = compose_luan_giai(st, current_age=age)
        assert json.dumps(r1, ensure_ascii=False, sort_keys=True) == json.dumps(
            r2, ensure_ascii=False, sort_keys=True
        )
        assert set(r1) == _EXPECTED_KEYS
        assert "Thiệu Vĩ Hoa" in r1["source_ref"] and "tr." in r1["source_ref"]

        for path, val in _walk_strings(r1):
            assert not _CJK_RE.search(val), f"RAW CJK {dt} {path}: {val!r}"
            for bad in _FORBIDDEN_ALWAYS:
                assert bad not in val, f"RAW leaked {bad!r} at {dt} {path}"
            if path != "source_ref" and not path.endswith(".nguon"):
                assert "Thiệu Vĩ Hoa" not in val, f"RAW author outside source_ref/nguon {dt} {path}: {val!r}"

        pub = sanitize_bat_tu_public(r1)
        assert set(pub) == _EXPECTED_KEYS
        for path, val in _walk_strings(pub):
            assert not _CJK_RE.search(val), f"PUB CJK {dt} {path}: {val!r}"
            assert "Thiệu Vĩ Hoa" not in val, f"PUB author {dt} {path}: {val!r}"
            for bad in _FORBIDDEN_ALWAYS:
                assert bad not in val, f"PUB leaked {bad!r} at {dt} {path}"
            assert clean_bat_tu_public_text(val) == val, f"non-idempotent {dt} {path}"


def test_source_file_clean_and_fixture_present() -> None:
    src = (pathlib.Path(__file__).resolve().parents[1] / "engine" / "bat_tu" / "luan_giai.py").read_text(
        encoding="utf-8"
    )
    for bad in ("exc_info=True", "PUBLIC_DOMAIN", "SP_", "urn:yi:", "random"):
        assert bad not in src, f"luan_giai.py chứa token cấm: {bad!r}"
    # Miễn trừ duy nhất tên mô-đun/bảng/khóa hợp đồng và mặc định `reference_year=2027` (`decisions/0069`);
    # cấm ghi cứng "2027" ở mọi nơi khác và khóa bằng kiểm chứng động đổi sang năm 2028.
    stripped = re.sub(
        r"modern_metaphors_2027|_HANH_DONG_2027_0069|diem_roi_2027|"
        r"reference_year(?::\s*int)?\s*=\s*2027|\(default 2027\)",
        "",
        src,
    )
    assert "2027" not in stripped, "luan_giai.py ghi cứng '2027' ngoài khóa/tham số mặc định 0069"
    sample_st = cast_bat_tu(birth_datetime_local=_SYNTH_8[0][0], gender=_SYNTH_8[0][1])
    dr_2028 = compose_luan_giai(sample_st, current_age=_SYNTH_8[0][2], reference_year=2028)["luan_sau_0069"]["diem_roi_2027"]
    assert dr_2028["reference_year"] == 2028 and dr_2028["can_chi_nam"] == "Mậu Thân"
    for _p, val in _walk_strings(dr_2028):
        assert "2027" not in val and "Đinh Mùi" not in val, f"sót 2027/Đinh Mùi khi đổi sang 2028: {val!r}"
    assert "Mậu Thân" in dr_2028["tuong_tac"] and "Mậu Thân" in dr_2028["huong_chuyen_hoa"]
    fixture = (
        pathlib.Path(__file__).resolve().parents[1]
        / "client"
        / "webapp"
        / "src"
        / "components"
        / "__fixtures__"
        / "batTuMau.json"
    )
    data = json.loads(fixture.read_text(encoding="utf-8"))
    assert set(data["luan_giai"]) == _EXPECTED_KEYS

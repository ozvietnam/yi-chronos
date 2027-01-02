# -*- coding: utf-8 -*-
"""Hồi quy Bee 21 (`decisions/0059`): hạ Jaccard 4-gram của `ky_mon_hourly_L1` xuống `< 0.30`.

Khóa chặt:
1. Trên 8 mốc chuẩn năm 2027 (`method="chabu"`): `maxJaccard4 < 0.30` (cả `split`, `regex`, `NFC` và `json_re`).
2. Trên lưới 24 mốc trải đủ 12 tháng 2027 (đủ cả Dương Cục & Âm Cục): `maxJaccard4 < 0.30` (`regex` / `NFC`).
3. Giữ nguyên 100% tên khóa tầng 1 (`quan_he_cua_cung`, `huong_tham_khao`, `co_khoang_dem`, `luu_y_su_dung`),
   không đóng cứng `"2027"` trong `luu_y_su_dung`, giữ `co_khoang_dem is True` tại Trung cung khi Khôn Tuần Không.
4. Sạch tuyệt đối: `0` chữ Hán (`CJK`) ở `layer_1_doi_thuong` & `layer_2.*_vn` (kể cả `Bạch Hổ` / `Huyền Vũ` & `gpan`),
   `0` từ hù dọa / Hung / Cát, `0` `"None"`, `0` `"()"`, và không rò tên cách cục lạ chứa CJK/nhãn cấm.
"""
from __future__ import annotations

import json
import re
import unicodedata
from itertools import combinations

from engine.ky_mon import cast
from engine.ky_mon.personal_reading import build_ky_mon_hourly_3layer_reading

_BENCH_8 = (
    (2027, 2, 6, 9, 0),
    (2027, 3, 15, 13, 30),
    (2027, 5, 2, 17, 15),
    (2027, 6, 25, 7, 45),
    (2027, 8, 12, 11, 20),
    (2027, 9, 28, 19, 10),
    (2027, 11, 14, 22, 5),
    (2027, 12, 29, 5, 30),
)

_GRID_24_2027 = (
    (2027, 1, 5, 1, 10), (2027, 1, 20, 13, 40),
    (2027, 2, 6, 9, 0), (2027, 2, 19, 21, 30),
    (2027, 3, 6, 3, 15), (2027, 3, 21, 15, 45),
    (2027, 4, 5, 7, 20), (2027, 4, 20, 19, 50),
    (2027, 5, 6, 11, 10), (2027, 5, 21, 23, 25),
    (2027, 6, 6, 5, 40), (2027, 6, 22, 17, 15),
    (2027, 7, 7, 10, 5), (2027, 7, 23, 22, 35),
    (2027, 8, 8, 4, 20), (2027, 8, 23, 16, 50),
    (2027, 9, 8, 8, 15), (2027, 9, 23, 20, 40),
    (2027, 10, 8, 12, 10), (2027, 10, 23, 0, 30),
    (2027, 11, 7, 6, 45), (2027, 11, 22, 18, 20),
    (2027, 12, 7, 14, 15), (2027, 12, 22, 2, 50),
)

_GRID_24_ALT_2027 = tuple(
    [(2027, m, 5, (m * 2 - 1) % 24, 15) for m in range(1, 13)]
    + [(2027, m, 20, (m * 2 + 10) % 24, 45) for m in range(1, 13)]
)

_CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]")
_SCARY_RE = re.compile(
    r"(\bhung\b|\bcát\b|đại\s+cát|đại\s+hung|cực\s+hung|đại\s+kỵ|cấm\s+kỵ|"
    r"\btử\s+môn\b|\bthương\s+môn\b|\bkinh\s+môn\b|\bchết\b|\btang\s+tóc\b|"
    r"tai\s+nạn|tai\s+họa|kiện\s+tụng|tù\s+đày|bệnh\s+tật|phá\s+sản|ma\s+chay|"
    r"\bxui\b|thị\s+phi|thủy\s+tặc|tội\s+phạm|nguy\s+hiểm|cực\s+xấu|\bxấu\b|"
    r"tiên\s+tri|chắc\s+chắn\s+sẽ|đoán\s+vận|tr\.\s*\d+|trang\s+\d+|đàm\s+liên|"
    r"iron\s+rule|paradigm|predict|modern:|founder:)",
    re.IGNORECASE,
)


def _flatten(obj: object) -> list[str]:
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, list):
        out: list[str] = []
        for item in obj:
            out.extend(_flatten(item))
        return out
    if isinstance(obj, dict):
        out = []
        for val in obj.values():
            if isinstance(val, bool):
                continue
            out.extend(_flatten(val))
        return out
    return []


def _j4_regex(a: str, b: str) -> float:
    ta, tb = re.findall(r"\w+", a.lower()), re.findall(r"\w+", b.lower())
    ga = {tuple(ta[i : i + 4]) for i in range(max(0, len(ta) - 3))}
    gb = {tuple(tb[i : i + 4]) for i in range(max(0, len(tb) - 3))}
    return len(ga & gb) / len(ga | gb) if (ga or gb) else 0.0


def _j4_nfc(a: str, b: str) -> float:
    def toks(s: str) -> list[str]:
        norm = unicodedata.normalize("NFC", s.lower())
        norm = re.sub(r"[^\w\s]", " ", norm, flags=re.UNICODE)
        return [w for w in norm.split() if w]

    ta, tb = toks(a), toks(b)
    ga = {tuple(ta[i : i + 4]) for i in range(max(0, len(ta) - 3))}
    gb = {tuple(tb[i : i + 4]) for i in range(max(0, len(tb) - 3))}
    return len(ga & gb) / len(ga | gb) if (ga or gb) else 0.0


def _j4_split(a: str, b: str) -> float:
    ta, tb = a.lower().split(), b.lower().split()
    ga = {tuple(ta[i : i + 4]) for i in range(max(0, len(ta) - 3))}
    gb = {tuple(tb[i : i + 4]) for i in range(max(0, len(tb) - 3))}
    return len(ga & gb) / len(ga | gb) if (ga or gb) else 0.0


def _assert_clean_reading(out: dict, label: str) -> None:
    l1 = out["layer_1_doi_thuong"]
    l2 = out["layer_2_cau_truc"]
    blob = json.dumps(l1, ensure_ascii=False)
    assert not _CJK_RE.search(blob), f"{label} rò CJK ở L1: {blob}"
    assert not _SCARY_RE.search(blob), f"{label} rò từ cấm ở L1: {_SCARY_RE.search(blob).group(0)!r}"
    assert "2027" not in l1["luu_y_su_dung"], f"{label} đóng cứng 2027 ở luu_y_su_dung"
    assert "None" not in blob, f"{label} rò 'None' ở L1"
    assert "()" not in blob, f"{label} rò '()' ở L1"
    for cell in l2["cuu_cung"]:
        assert not _CJK_RE.search(cell["tinh_vn"]), (label, cell)
        assert not _CJK_RE.search(cell["than_vn"]), (label, cell)
    assert not _CJK_RE.search(l2["truc_dieu_hanh"]["tri_su_than_cung_vn"]), label


def test_bee21_bench8_jaccard4_under_030_and_grounded() -> None:
    outs = {}
    texts = {}
    jtexts = {}
    for ts in _BENCH_8:
        st = cast(*ts, method="chabu")
        r1 = build_ky_mon_hourly_3layer_reading(st)
        r2 = build_ky_mon_hourly_3layer_reading(st)
        assert r1 == r2
        _assert_clean_reading(r1, str(ts))
        outs[ts] = r1
        texts[ts] = " ".join(_flatten(r1["layer_1_doi_thuong"]))
        jtexts[ts] = json.dumps(r1["layer_1_doi_thuong"], ensure_ascii=False)

        l1 = r1["layer_1_doi_thuong"]
        l2 = r1["layer_2_cau_truc"]
        assert l2["thoi_diem"]["tiet_khi_vn"] in l1["tieu_de"]
        assert l2["tu_tru"]["day"]["can_chi_vn"] in l1["tom_tat_gio"]
        assert l2["tu_tru"]["hour"]["can_chi_vn"] in l1["cau_goi_y_mot_cau"]
        assert l2["truc_dieu_hanh"]["tri_phu_tinh_vn"] in l1["phong_cach_nhin_nhan"]
        assert "Tam Kỳ:" in " ".join(l1["viec_nen_uu_tien"])
        assert "đồng điệu đồng điệu" not in l1["quan_he_cua_cung"]
        for item in l1["huong_tham_khao"]:
            assert set(item.keys()) == {"huong", "vai_tro", "co_khoang_dem"}

    for fn_name, fn, src in (
        ("regex", _j4_regex, texts),
        ("nfc", _j4_nfc, texts),
        ("split", _j4_split, texts),
        ("json_re", _j4_regex, jtexts),
    ):
        max_j, a, b = max((fn(src[x], src[y]), x, y) for x, y in combinations(_BENCH_8, 2))
        assert max_j < 0.30, f"{fn_name} bench8 max={max_j:.4f} >= 0.30 ({a} vs {b})"

    # Cặp trùng cửa/tinh/thần chính trước đây là 0.7060 → phải giảm sâu < 0.25
    j_prev_worst = _j4_regex(texts[(2027, 6, 25, 7, 45)], texts[(2027, 9, 28, 19, 10)])
    assert j_prev_worst < 0.25, f"Cặp 06-25 vs 09-28 vẫn cao: {j_prev_worst:.4f}"


def test_bee21_grid24_all_12_months_jaccard4_under_030() -> None:
    for grid_name, grid in (("solstice_terms", _GRID_24_2027), ("alt_months", _GRID_24_ALT_2027)):
        polarities = set()
        texts = {}
        seen_than = set()
        for ts in grid:
            out = build_ky_mon_hourly_3layer_reading(cast(*ts, method="chabu"))
            _assert_clean_reading(out, f"{grid_name}:{ts}")
            polarities.add(out["layer_2_cau_truc"]["bai_cuc"]["duong_am"])
            for cell in out["layer_2_cau_truc"]["cuu_cung"]:
                seen_than.add(cell["than_vn"])
            texts[ts] = " ".join(_flatten(out["layer_1_doi_thuong"]))

        assert polarities == {"Dương Cục", "Âm Cục"}
        assert "Bạch Hổ" in seen_than or "Huyền Vũ" in seen_than
        for fn_name, fn in (("regex", _j4_regex), ("nfc", _j4_nfc)):
            max_j, a, b = max((fn(texts[x], texts[y]), x, y) for x, y in combinations(grid, 2))
            assert max_j < 0.30, f"{grid_name} {fn_name} max={max_j:.4f} >= 0.30 ({a} vs {b})"


def test_bee21_guards_trung_cung_gpan_and_unknown_cach_cuc() -> None:
    # Trung cung khi Khôn Tuần Không giữ nguyên co_khoang_dem is True
    st_trung = cast(2027, 1, 1, 1, 15, method="chabu")
    out_trung = build_ky_mon_hourly_3layer_reading(st_trung)
    _assert_clean_reading(out_trung, "trung_khon_void")
    assert out_trung["layer_2_cau_truc"]["truc_dieu_hanh"]["tri_su_cung_vn"] == "Trung"
    focus_dir = next(
        item
        for item in out_trung["layer_1_doi_thuong"]["huong_tham_khao"]
        if item["vai_tro"] == "trọng tâm hành động của khung giờ"
    )
    assert focus_dir["co_khoang_dem"] is True

    # gpan sạch CJK & từ cấm
    out_gpan = build_ky_mon_hourly_3layer_reading(cast(2027, 2, 10, 9, 30, method="gpan"))
    _assert_clean_reading(out_gpan, "gpan")

    # Tên cách cục lạ chứa CJK/từ cấm không được rò vào layer_1
    patched = json.loads(json.dumps(cast(2027, 6, 25, 7, 45, method="chabu"), ensure_ascii=False))
    patched["cach_cuc_detected"].append({"name": "凶格 hung xấu", "cung_phat_hien": "離"})
    out_patched = build_ky_mon_hourly_3layer_reading(patched)
    _assert_clean_reading(out_patched, "unknown_cach_cuc")

    # Năm sinh khác 2027 không bị đóng cứng năm 2027 ở luu_y_su_dung
    out_1995 = build_ky_mon_hourly_3layer_reading(cast(1995, 4, 12, 9, 0, method="chabu"))
    _assert_clean_reading(out_1995, "1995")

    # Đầu vào None / dict rỗng sạch sẽ
    for bad in (None, {}, {"bai_cuc": None, "mon": [None]}):
        res = build_ky_mon_hourly_3layer_reading(bad)
        _assert_clean_reading(res, "empty")

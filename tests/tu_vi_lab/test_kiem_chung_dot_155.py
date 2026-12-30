"""Kiểm thử khóa hồi quy Đợt 155 (Chuyên khảo 66):
- Song ánh Lộc Tồn <-> Lưu Văn Xương <-> Lưu Văn Khúc trên 10 Can và 100 cặp Can.
- Tỷ lệ nền chính xác 60x60 = 3.600 cặp (ĐV, LN) trên 5 trường phái Tứ Hóa.
- Khóa số liệu JSON khớp không gian không rò dữ liệu riêng tư hay đường dẫn máy.
"""

from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi import luu_tru, tu_hoa_phai
from engine.tu_vi.an_sao import BRANCHES_TVI, loc_ton

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-155-luu-tru-doc-tien-trinh.json"
STEMS = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")


def _chieu(b1: int, b2: int) -> bool:
    return ((b2 - b1) % 12) in (0, 4, 6, 8)


def test_luu_tru_loc_xuong_khuc_exact_bijection() -> None:
    for st in STEMS:
        lt = loc_ton(st)
        vx = luu_tru.luu_van_xuong(st)
        vk = luu_tru.luu_van_khuc(st)
        assert vx == (lt + 3) % 12
        assert vk == (2 - vx) % 12

    for s1 in STEMS:
        for s2 in STEMS:
            c_lt = _chieu(loc_ton(s1), loc_ton(s2))
            c_vx = _chieu(luu_tru.luu_van_xuong(s1), luu_tru.luu_van_xuong(s2))
            c_vk = _chieu(luu_tru.luu_van_khuc(s1), luu_tru.luu_van_khuc(s2))
            assert c_lt == c_vx == c_vk


def test_dot155_json_snapshot_invariants() -> None:
    raw = JSON_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in raw
    d = json.loads(raw)

    sb = d["luu_tru"]["stem_bijection"]
    assert sb["xuong_eq_loc_ton_plus_3"] == 10
    assert sb["khuc_eq_2_minus_xuong"] == 10
    assert sb["equiv_pairs_lt_vx_out_of_100"] == 100
    assert sb["equiv_pairs_lt_vk_out_of_100"] == 100
    assert d["luu_tru"]["missing_tu_hoa_targets_in_luu_tru_star_pos"] == {}

    ps = d["luu_tru"]["per_school_60x60"]
    assert set(ps.keys()) == set(tu_hoa_phai.PHAI.keys())
    for phai, info in ps.items():
        assert info["counts"]["song_loc_lt"] == 1368
        assert info["counts"]["song_loc_any"] == 1368
        assert info["counts"]["xuong_khuc_hoi"] == 1368
        assert info["counts"]["song_loc_hoa_without_lt"] == 0
        assert info["counts"]["nien_giai_dong_chieu"] == 1200
        if phai in ("toan_thu_gian_the", "thien_luong"):
            assert info["counts"]["song_ky"] == 432
            assert info["counts"]["any_hit"] == 2016
        else:
            assert info["counts"]["song_ky"] == 360
            assert info["counts"]["any_hit"] == 1944

    assert d["luu_tru"]["ky_collision_stems"] == {
        "toan_thu_gian_the": {"Thái Âm": ["Ất", "Canh"]},
        "thien_luong": {"Thái Âm": ["Ất", "Canh"]},
    }
    pcr = d["per_cung_reading"]
    assert pcr["concept_dict_hits"] == 14
    assert pcr["omitted_total"] == 76
    assert pcr["truncated_gt_170_count"] == 0

    dtt = d["doc_tien_trinh"]
    assert dtt["db_available"] is True
    assert dtt["sao_noi_dung_fv_counts"] == {
        "cung:fv=-1": 51,
        "cung:fv=0": 102,
        "cung:fv=1": 916,
        "def:fv=-1": 33,
        "def:fv=0": 166,
        "def:fv=1": 478,
        "ket_hop:fv=-1": 81,
        "ket_hop:fv=0": 140,
        "ket_hop:fv=1": 644,
    }
    assert len(dtt["ma_dong_dropped_pairs"]) == 4
    assert dtt["coverage_12_palaces"]["def_hit_pct"] == 97.09
    assert dtt["coverage_12_palaces"]["cung_hit"] == 4918
    assert dtt["coverage_12_palaces"]["cung_hit_pct"] == 39.79
    assert dtt["coverage_12_palaces"]["avg_gaps_per_chart"] == 65.02
    assert dtt["coverage_4_tien_trinh_palaces"]["cung_hit"] == 1604
    assert dtt["coverage_4_tien_trinh_palaces"]["cung_hit_pct"] == 39.94
    assert dtt["coverage_4_tien_trinh_palaces"]["avg_gaps_per_chart"] == 21.1
    assert dtt["chinh_tinh_168_cung_coverage_fv1"] == 165
    assert BRANCHES_TVI[0] == "Tý"

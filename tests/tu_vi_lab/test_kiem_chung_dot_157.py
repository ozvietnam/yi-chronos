"""Kiểm thử khóa hồi quy Đợt 157 (Chuyên khảo 67):
- Định lý Đẩu Quân == (luu_nien + 2 - Mệnh) mod 12 trên 1.728 bộ ba.
- Tần suất chính xác vong_doi.tin_hieu_nam_xem trên chu kỳ 432 trạng thái/giới.
- Tỷ lệ nền gia_dao (nam_sinh_con 4/12 năm, cương/nhu/cân trên 518.400 lá) và than_cu (6/6 cung).
"""

from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi import dau_quan
from engine.tu_vi.an_sao import BRANCHES_TVI, cung_menh_index

ROOT = Path(__file__).resolve().parents[2]
JSON_PATH = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-157-dau-quan-vong-doi-gia-dao.json"


def test_dau_quan_closed_form_1728() -> None:
    for ln_i, ln_br in enumerate(BRANCHES_TVI):
        for m in range(1, 13):
            for h_i, h_br in enumerate(BRANCHES_TVI):
                dq_i = dau_quan.compute_dau_quan(ln_br, m, h_br)["dau_quan_branch_index"]
                menh_i = cung_menh_index(m, h_i + 1)
                assert dq_i == (ln_i + 2 - menh_i) % 12


def test_dot157_json_snapshot_invariants() -> None:
    raw = JSON_PATH.read_text(encoding="utf-8")
    assert "/Users/" not in raw
    d = json.loads(raw)

    dq = d["dau_quan"]
    assert dq["triples_tested"] == 1728
    assert dq["match_ln_plus_2_minus_menh"] == 1728
    assert dq["match_an_sao_dau_quan_using_birth_year_branch"] == 1728

    vd = d["vong_doi"]
    assert vd["by_gender"]["nam"]["total_states"] == 432
    assert vd["by_gender"]["nam"]["tone_counts"]["has_luu_y"] == 156
    assert vd["by_gender"]["nam"]["tone_counts"]["luu_y_without_tich_cuc"] == 132
    assert vd["by_gender"]["nu"]["signal_counts"]["kim_lau"] == 192
    assert vd["by_gender"]["nu"]["tone_counts"]["has_luu_y"] == 284
    assert vd["by_gender"]["nu"]["tone_counts"]["luu_y_without_tich_cuc"] == 236
    assert vd["buoc_ngoat_dai_van_hits_out_of_10"] == 3
    assert vd["giai_doan_song_tuoi_201"] == {}

    gd = d["gia_dao"]
    assert gd["nam_sinh_con_hits_12y_across_12_menh"] == {"4": 12}
    assert gd["nam_sinh_con_hits_10y_across_12_menh"] == {"3": 8, "4": 4}
    assert gd["gia_quy_total_charts"] == 518400
    assert sum(gd["cuong_nhu_counts"].values()) == 518400
    assert gd["cuong_nhu_counts"] == {"cân": 157248, "cương": 202176, "nhu": 158976}

    tc = d["than_cu"]
    assert tc["db_available"] is True
    assert tc["palaces_with_source"] == 6
    assert tc["menh_than_axis_present"] is True

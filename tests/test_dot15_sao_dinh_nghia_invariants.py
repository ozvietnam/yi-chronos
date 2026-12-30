# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 15: khóa bất biến 5 phái Tứ Hóa (200 ô) & hiệu đính 2 tuyên bố quá mức trong sao_dinh_nghia_co_nguon.json."""
from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi.an_sao import TU_HOA_TABLE
from engine.tu_vi.tu_hoa_phai import PHAI, THU_TU_HOA, bang_tu_hoa


def test_dot15_tu_hoa_5_schools_200_cells_and_sao_dinh_nghia_honest():
    phu_hits = []
    tuong_sat_hits = []
    tv_tl_ky_hits = []
    disagree_stems = set()

    for can in TU_HOA_TABLE:
        sigs = set()
        for ma in PHAI:
            row = bang_tu_hoa(ma)[can]
            sigs.add(tuple(row[h] for h in THU_TU_HOA))
            for h in THU_TU_HOA:
                star = row[h]
                if star == "Thiên Phủ":
                    phu_hits.append((ma, can, h))
                if star in ("Thiên Tướng", "Thất Sát"):
                    tuong_sat_hits.append((ma, can, h))
                if star in ("Tử Vi", "Thiên Lương") and h == "Kỵ":
                    tv_tl_ky_hits.append((ma, can, h))
        if len(sigs) > 1:
            disagree_stems.add(can)

    assert len(PHAI) == 5
    assert disagree_stems == {"Mậu", "Canh", "Nhâm"}
    assert tuong_sat_hits == []
    assert tv_tl_ky_hits == []
    assert set(phu_hits) == {
        ("toan_thu_gian_the", "Nhâm", "Khoa"),
        ("toan_thu_ban_dich", "Nhâm", "Khoa"),
        ("trung_chau", "Canh", "Khoa"),
        ("trung_chau", "Nhâm", "Khoa"),
    }

    sd_path = Path(__file__).resolve().parents[1] / "data/tu_vi/sao_dinh_nghia_co_nguon.json"
    cp = json.loads(sd_path.read_text(encoding="utf-8"))["chan_ly_pho_quat"]
    assert "KHÔNG phải luật phổ quát 100%" in cp["tam_hop_ngu_hanh_sinh"]
    assert "0,064336" in cp["tam_hop_ngu_hanh_sinh"]
    assert "SAI ở 3/5 phái" in cp["tu_hoa_walk"]
    assert "Phủ-Tướng-Sát KHÔNG bao giờ hóa" not in cp["tu_hoa_walk"]
    assert "verify 100%" not in cp["tam_hop_ngu_hanh_sinh"]

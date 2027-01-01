"""Kiểm thử phủ đủ 64 quẻ × 6 hào = 384 lời hào cho chặng đại vận Hà Lạc (Đợt 418, v3-roadmap #5)."""

from __future__ import annotations

from core.hexagram import list_hexagrams
from engine.ha_lac.cast import cast_ha_lac
from engine.ha_lac.loi_hao import (
    coverage,
    get_loi_hao,
    loi_hao_for_stage,
    stage_coverage,
)


def test_stage_covers_all_64_hexagrams_384_lines_public_domain() -> None:
    sc = stage_coverage()
    assert sc == {"n_hao": 384, "n_quai": 64, "target": 384}

    for h in list_hexagrams():
        for line in range(1, 7):
            rec = loi_hao_for_stage(h.name_vi, line)
            assert rec is not None, f"Thiếu {h.name_vi} hào {line}"
            assert rec["quai"] == h.name_vi
            assert rec["hao"] == line
            assert rec["loi_kinh"]
            assert rec["source"]
            assert set(rec["van_nam"].keys()) == {"quan", "si", "thuong", "nu"}
            # Toàn bộ 384/384 hào chặng đại vận dùng nguồn Chu Dịch cổ + Ngô Tất Tố (Public Domain),
            # không lộ Xuân Cang / Nguyễn Hiến Lê kể cả 6 hào Khôn & 6 hào Càn (Đợt 437).
            src_low = rec["source"].lower()
            assert "xuân cang" not in src_low, (h.name_vi, line, rec["source"])
            assert "nguyễn hiến lê" not in src_low, (h.name_vi, line, rec["source"])
            assert "ngô tất tố" in src_low, (h.name_vi, line, rec["source"])
            assert rec["nhl_giang"] is None, (h.name_vi, line)
            assert rec["loi_kinh_han"], (h.name_vi, line)


def test_alias_and_invalid_inputs_and_seed_contract_preserved() -> None:
    # Giữ nguyên hợp đồng seed cũ cho get_loi_hao & coverage()
    assert get_loi_hao("Tiệm", 1) is None
    assert get_loi_hao("Càn", 1) is not None
    assert coverage()["n_hao"] == 12

    # Aliases Càn/Kiền & Đoài/Đoái đều trả lời hào hợp lệ
    assert loi_hao_for_stage("Càn", 1) is not None
    assert loi_hao_for_stage("Kiền", 1) is not None
    assert loi_hao_for_stage("Đoài", 1) is not None

    # Biên lỗi an toàn
    assert loi_hao_for_stage("Tiệm", 0) is None
    assert loi_hao_for_stage("Tiệm", 7) is None
    assert loi_hao_for_stage("Tiệm", True) is None  # type: ignore[arg-type]
    assert loi_hao_for_stage("KhôngTồnTại", 1) is None


def test_cast_ha_lac_all_trajectory_stages_have_loi_hao() -> None:
    res = cast_ha_lac(birth_datetime_local="1990-05-15T08:00", gender="nam")
    stages = res["decade_trajectory"]
    assert len(stages) >= 6
    for stage in stages:
        lh = stage["loi_hao"]
        assert lh is not None, f"Chặng thiếu loi_hao: {stage}"
        assert lh["loi_kinh"]
        assert lh["source"]
        assert "van_nam" in lh

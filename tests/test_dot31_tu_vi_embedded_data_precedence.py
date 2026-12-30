"""Khóa thứ tự ưu tiên `embedded_data/tu_vi/` trước `data/tu_vi/` cho 3 bộ nạp
(`case_matcher`, `toan_thu_q3_sau`, `mieu_vuong_ham.palace_weights`) để bản sửa
trong ảnh triển khai không bị ổ gắn ngoài VPS (`/opt/yi-chronos/data/`) che mất.
(Hai bộ `cach_cuc_named` và `star_aliases` được xử lý riêng ở nhánh đồng nghiệp.)
"""
from __future__ import annotations

import json
from pathlib import Path

from engine.tu_vi import case_matcher, mieu_vuong_ham, toan_thu_q3_sau
from engine.tu_vi.an_sao import cast_la_so


def test_three_tu_vi_loaders_check_embedded_data_first() -> None:
    for seq in (
        case_matcher._CASE_CANDIDATES,
        toan_thu_q3_sau._TEP_CANDIDATES,
    ):
        assert "embedded_data" in seq[0].parts
        assert "data" in seq[1].parts and "embedded_data" not in seq[1].parts


def test_palace_weights_prefers_embedded_data_at_runtime(tmp_path: Path, monkeypatch) -> None:
    emb_dir = tmp_path / "embedded_data" / "tu_vi"
    mnt_dir = tmp_path / "data" / "tu_vi"
    emb_dir.mkdir(parents=True)
    mnt_dir.mkdir(parents=True)
    (emb_dir / "palace_weights.json").write_text(
        json.dumps({"tiers": {"cao_cường": {"weight": 2.0, "palaces": ["Mệnh"]}}}),
        encoding="utf-8",
    )
    (mnt_dir / "palace_weights.json").write_text(
        json.dumps({"tiers": {"cao_cường": {"weight": 0.5, "palaces": ["Mệnh"]}}}),
        encoding="utf-8",
    )
    monkeypatch.setattr(mieu_vuong_ham, "ROOT", tmp_path)
    # Lá mẫu có chính tinh Liêm Trinh tọa Mệnh tại Thân (không Vô Chính Diệu).
    ls = cast_la_so(
        lunar_month=9, lunar_day=9, hour_branch="Dần",
        year_stem="Quý", year_branch="Sửu", gender="nam",
    )
    cs = mieu_vuong_ham.chart_strength(ls)
    menh_stars = [s for s in cs["stars"] if s["palace"] == "Mệnh"]
    assert menh_stars, "Expected at least 1 chính tinh at Mệnh"
    assert all(s["palace_weight"] == 2.0 for s in menh_stars)

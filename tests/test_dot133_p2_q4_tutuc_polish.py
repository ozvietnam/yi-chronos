"""Hồi quy Đợt 133: dọn P2 còn sót ở 10_buoc_luan, thien_quan_36_archetypes, chieu_dom_kinh và Việt hóa chi ở tu_tuc_reader."""

from __future__ import annotations

import json
import re
from pathlib import Path

from engine.tu_vi.tu_tuc_reader import _CHI_VI, read_tu_tuc

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_10_BUOC = re.compile(
    r"wrap 'mỗ'|DÙNG 'mỗ' pattern|SOUL\.md|Phase C Done|Phase D11|Tử Vi Sage|embed 10|update structure|show progress",
    re.I,
)


def _walk_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _walk_strings(v)
    elif isinstance(obj, list):
        for item in obj:
            yield from _walk_strings(item)


def test_dot133_three_q4_jsons_cleaned() -> None:
    d10 = json.loads((ROOT / "data/tu_vi/10_buoc_luan.json").read_text(encoding="utf-8"))
    hits = [s for s in _walk_strings(d10) if FORBIDDEN_10_BUOC.search(s)]
    assert not hits, f"10_buoc_luan.json còn chuỗi nội bộ/tiếng Anh cũ: {hits}"

    tq = json.loads((ROOT / "data/tu_vi/thien_quan_36_archetypes.json").read_text(encoding="utf-8"))
    tq_hits = [s for s in _walk_strings(tq) if "header at p0269" in s.lower() or "unnamed —" in s.lower()]
    assert not tq_hits, f"thien_quan_36_archetypes.json còn ghi chú cũ: {tq_hits}"

    cdk = json.loads((ROOT / "data/tu_vi/chieu_dom_kinh_12cung_x_18sao.json").read_text(encoding="utf-8"))
    cdk_hits = [s for s in _walk_strings(cdk) if "Số thứ tự trang? Không dịch." in s]
    assert not cdk_hits, f"chieu_dom_kinh_12cung_x_18sao.json còn ghi chú cũ: {cdk_hits}"


def test_dot133_tu_tuc_reader_vietnamese_chi_in_reason() -> None:
    assert len(_CHI_VI) == 12
    for ascii_chi, vi_chi in _CHI_VI.items():
        lsi = {
            "chinh_tinh_per_palace": {"tu_tuc": ["thien_co"], ascii_chi: ["thien_co"]},
            "phu_tinh_per_palace": {ascii_chi: []},
            "vong_sao_per_palace": {ascii_chi: []},
            "fn_to_chi": {"tu_tuc": ascii_chi},
            "tuan_chi": [],
            "triet_chi": [],
        }
        res = read_tu_tuc(lsi)
        assert res["cung_chi"] == ascii_chi
        assert f"; cung {vi_chi} " in res["gioi_tinh_con"]["ly_do"]
        assert f"; cung {ascii_chi} " not in res["gioi_tinh_con"]["ly_do"]

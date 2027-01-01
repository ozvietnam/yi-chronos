# -*- coding: utf-8 -*-
"""Hồi quy [378-BARNUM-01]: phân hóa Tầng 1 Trang Hội Tụ giữa 2 lá số cùng nhịp tiết giảm (4-gram Jaccard < 0.45)."""

import json

from engine.cross_paradigm.plain_tiers import attach_plain_tiers
from engine.cross_paradigm.trang_hoi_tu import build_trang_hoi_tu


def _jaccard_4gram(a: str, b: str) -> float:
    ta, tb = a.lower().split(), b.lower().split()
    ga = {tuple(ta[i : i + 4]) for i in range(max(0, len(ta) - 3))}
    gb = {tuple(tb[i : i + 4]) for i in range(max(0, len(tb) - 3))}
    return len(ga & gb) / len(ga | gb) if (ga or gb) else 0.0


def test_trang_hoi_tu_tier1_non_barnum_same_tempo_pair() -> None:
    p3 = attach_plain_tiers(
        build_trang_hoi_tu(birth_datetime_local="1979-07-12T14:20:00", gender="nữ", timezone="Asia/Ho_Chi_Minh")
    )
    p4 = attach_plain_tiers(
        build_trang_hoi_tu(birth_datetime_local="1968-03-21T00:05:00", gender="nam", timezone="Asia/Ho_Chi_Minh")
    )
    o3, o4 = p3["plain_overview"], p4["plain_overview"]
    assert _jaccard_4gram(json.dumps(o3, ensure_ascii=False), json.dumps(o4, ensure_ascii=False)) < 0.45
    assert _jaccard_4gram(o3["headline_vi"], o4["headline_vi"]) < 0.45
    for dom_key in ("su_nghiep", "tai_chinh", "tinh_cam_gia_dao", "suc_khoe", "thoi_diem_phuong_vi"):
        j = _jaccard_4gram(p3["domains"][dom_key]["plain_summary_vi"], p4["domains"][dom_key]["plain_summary_vi"])
        assert j < 0.45, f"{dom_key} Jaccard quá cao: {j:.4f}"

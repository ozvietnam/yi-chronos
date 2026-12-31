"""Kiểm định định lượng tỷ lệ nền của `couple_sync` & `trang_hoi_tu` (Đợt 258)."""
from __future__ import annotations

from scripts.tu_vi_lab.kiem_dinh_hoi_tu_lien_mon import (
    audit_couple_sync,
    audit_trang_hoi_tu,
)


def test_couple_sync_baseline_400_pairs() -> None:
    res = audit_couple_sync(20)
    assert res["total_pairs"] == 400
    assert res["errors"] == 0

    # Bát Tự nghiêng mạnh về thuận do hòa trung tính bị ép thành thuận
    assert res["bt_dir"] == {"cang": 62, "thuan": 338}
    assert res["bt_neutral_tie_coerced_thuan"] == 107

    # Tử Vi tách riêng sum(nets) == 0 sẽ nghiêng căng thay vì 168 thuận
    assert res["tv_dir_live"] == {"cang": 232, "thuan": 168}
    assert res["tv_dir_strict_3class"] == {"cang": 232, "thuan": 108, "trung": 60}
    assert res["tv_zero_sum_coerced_thuan"] == 60

    # 60/182 cặp đồng_tham trên live thực chất chứa ít nhất 1 bên hòa 0
    assert res["concord_live"] == {"dị_tham": 218, "đồng_tham": 182}
    assert res["concord_if_strict"] == {"dong_tham": 122, "khac_hoac_trung": 278}
    assert res["false_dong_tham_breakdown"] == {
        "total": 60,
        "bt_neutral_tie_only": 27,
        "tv_zero_sum_only": 33,
        "both_neutral": 0,
    }
    assert res["score_live"]["min"] == 6
    assert res["score_live"]["max"] == 95
    assert res["double_count_delta"] == {"min": -24, "mean": -3.23, "max": 15}


def test_trang_hoi_tu_baseline_96_runs() -> None:
    res = audit_trang_hoi_tu(24)

    m2 = res["mode_2_schools_no_facing"]
    assert m2["total_profiles"] == 48
    assert m2["errors"] == 0
    assert m2["denominators"] == {2: 48}
    assert m2["concordance_pct_hist"] == {"50.0": 36, "100.0": 12}
    assert m2["ties"] == 36
    assert m2["ties_picked_first_school"] == 36
    assert m2["by_school_direction"]["bat_tu"]["can_tiet_giam"] == 19
    assert "can_tiet_giam" not in m2["by_school_direction"]["tu_vi"]

    m3 = res["mode_3_schools_facing_180"]
    assert m3["total_profiles"] == 48
    assert m3["errors"] == 0
    assert m3["denominators"] == {3: 48}
    assert m3["concordance_pct_hist"] == {"33.3": 12, "66.7": 32, "100.0": 4}
    assert m3["ties"] == 12
    assert m3["ties_picked_first_school"] == 12

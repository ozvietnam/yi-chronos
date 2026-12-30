# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 25: Thần Số Học — xử lý đúng Cầu nối (bridge) = 0 trong `deep_reading`.
Không trả về `"Chưa có dữ liệu."` hay `"mang khí số cầu 0"` khi hai chỉ số đồng nhịp.
"""
from __future__ import annotations

from engine.than_so.cast import cast_than_so
from engine.than_so.deep_reading import compose_deep_reading


def test_dot25_bridge_zero_has_meaningful_copy_without_missing_data_placeholder() -> None:
    # Tìm một bộ đầu vào tất định có ít nhất 1 bridge == 0
    found = None
    for day in range(1, 29):
        iso = f"1990-01-{day:02d}"
        res = cast_than_so("AN THANH LE", iso, system="pythagorean", target_year=2027, as_of="2027-02-06")
        bridges = (res.get("extended") or {}).get("bridges") or {}
        zero_keys = [k for k, v in bridges.items() if v.get("value") == 0]
        if zero_keys:
            found = (iso, res, zero_keys)
            break
    assert found is not None, "Phải tìm được ca bridge == 0 trong 28 ngày 1990-01"
    _iso, res, zero_keys = found
    dr = compose_deep_reading(
        res["core"],
        extended=res.get("extended"),
        cycles=res.get("cycles"),
        birth_day=int(_iso.split("-")[2]),
    )
    deep_ext = dr.get("extended") or {}
    for zk in zero_keys:
        node = deep_ext[f"bridge_{zk}"]
        assert node["value"] == 0
        assert "Chưa có dữ liệu" not in (node.get("note") or "")
        assert "cầu 0" not in (node.get("improve") or "")
        assert node.get("plain_vi") and node.get("practice_vi")
        assert "đồng nhịp" in (node.get("read") or "").lower()
    nonzero_keys = [k for k, v in (res.get("extended") or {}).get("bridges", {}).items() if v.get("value", 0) > 0]
    for nk in nonzero_keys:
        node = deep_ext[f"bridge_{nk}"]
        assert node["value"] > 0 and "khoảng cách cần bắc cầu" in (node.get("read") or "").lower()

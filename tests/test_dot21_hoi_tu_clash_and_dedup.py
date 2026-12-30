# -*- coding: utf-8 -*-
"""Kiểm thử hồi quy Đợt 21 cho Trang Hội Tụ:
1. Trạch Nhật `auspicious_windows` không xếp ngày lục xung / khắc xung tuổi lên top 3 khi còn ngày bình hòa.
2. Không lặp lại cùng `card_id` giữa 5 tab `domains`.
3. Đông Y `dong_y_van_khi` nạp đúng cờ mùa & vận khí (không rơi về `{}` cố định).
4. Phong Thủy `summary_vi` hiển thị rõ `Đông Tứ Mệnh` / `Tây Tứ Mệnh` thay vì mã thô `dong`/`tay`.
"""
from __future__ import annotations

from engine.cross_paradigm.trang_hoi_tu import build_trang_hoi_tu


_PROFILES = (
    ("1985-03-14T09:30", "nam"),
    ("1990-11-22T21:15", "nữ"),
    ("1995-08-20T14:30", "nữ"),
    ("1978-01-05T06:45", "nam"),  # âm lịch Đinh Tỵ 1977: từng bị xếp ngày Hợi lục xung 2027-01-08 vào top 2
    ("2000-06-12T17:00", "nam"),  # Canh Thìn: từng bị xếp ngày 2027-01-07 khắc xung vào top 1
    ("1988-09-30T11:20", "nữ"),   # Mậu Thìn: từng bị xếp ngày Tuất lục xung 2027-01-07 vào top 1
)


def test_dot21_no_owner_clash_in_top3_when_clean_days_exist() -> None:
    for dt, gender in _PROFILES:
        res = build_trang_hoi_tu(
            birth_datetime_local=dt,
            gender=gender,
            as_of_datetime_local="2027-01-01T09:00:00",
        )
        for win in res["auspicious_windows"]:
            note = (win.get("owner_note") or "").lower()
            is_clash = ("lục xung" in note) or ("khắc xung" in note)
            assert not is_clash, (dt, gender, win)
            assert "TIER_C" not in (win.get("base_rate_note") or ""), win


def test_dot21_no_duplicate_citations_across_domains_and_clean_menh_group() -> None:
    for dt, gender in _PROFILES:
        res = build_trang_hoi_tu(
            birth_datetime_local=dt,
            gender=gender,
            as_of_datetime_local="2027-01-01T09:00:00",
        )
        seen: dict[str, str] = {}
        for dom_key, dom in res["domains"].items():
            for cit in dom["citations"]:
                cid = cit.get("card_id")
                assert cid not in seen, (dt, cid, seen.get(cid), dom_key)
                if cid:
                    seen[cid] = dom_key

        pt_summary = res["school_details"]["phong_thuy"]["summary_vi"]
        assert "(dong:" not in pt_summary and "(tay:" not in pt_summary, pt_summary
        assert ("Đông Tứ Mệnh:" in pt_summary) or ("Tây Tứ Mệnh:" in pt_summary), pt_summary


def test_dot21_dong_y_seasonal_cards_wired() -> None:
    res = build_trang_hoi_tu(
        birth_datetime_local="1985-03-14T09:30",
        gender="nam",
        as_of_datetime_local="2027-01-01T09:00:00",
    )
    dy_ids = [c["card_id"] for c in res["domains"]["suc_khoe"]["citations"] if c.get("school") == "dong_y_van_khi"]
    assert dy_ids, "Thiếu thẻ Đông Y trong tab sức khỏe"
    assert any(cid.startswith("card-w05-dy-rule-") for cid in dy_ids), dy_ids

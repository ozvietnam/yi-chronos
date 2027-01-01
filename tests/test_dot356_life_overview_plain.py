"""Kiểm thử gắn Cặp Hình Tượng Kép & liên thông 3 môn vào `life_overview.py` (Đợt 356)."""

from __future__ import annotations

from engine.yi_wiki.life_overview import generate_life_overview


def test_life_overview_attaches_plain_duals_and_seasonal_bridge() -> None:
    rep = generate_life_overview("1990-03-15T08:00:00", gender="nam", name="Kiểm Thử")
    na_pd = rep["section_1_tu_tru"]["nap_am"]["plain_dual"]
    assert na_pd["plain_label"]
    assert na_pd["tuong_doi_song_hien_dai"]

    dm = rep["section_2_day_master"]
    assert dm["plain_dual"]["canonical_name"] == dm["nhat_chu"]
    assert dm["plain_dual"]["tuong_doi_song_hien_dai"]
    br = dm["seasonal_bridge"]
    assert br["bat_tu_imagery"]["title_vi"]
    assert br["chu_dich"]["full_name_vi"]
    assert "không thay thế tư vấn, chẩn đoán hay điều trị y khoa" in br["dong_y_nhip_song"]["medical_guard_vi"].lower()

    dt_pd = rep["section_3_dung_than"]["plain_dual"]
    assert dt_pd["code"] == "dung"
    assert dt_pd["plain_label"] == "Hành giữ nhịp cân bằng chính"

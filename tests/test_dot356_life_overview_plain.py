"""Kiểm thử gắn Cặp Hình Tượng Kép & liên thông 3 môn vào `life_overview.py` (Đợt 356)."""

from __future__ import annotations

from engine.yi_wiki.life_overview import _dai_van, generate_life_overview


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

    vans = rep["section_4_dai_van"]["vans"]
    assert len(vans) == 8
    for v in vans:
        assert v["stem_plain"]["plain_label"]
        assert v["stem_plain"]["tuong_doi_song_hien_dai"]
        assert v["nap_am_plain"]["plain_label"]
        assert v["nap_am_plain"]["tuong_doi_song_hien_dai"]


def test_dai_van_omits_missing_or_invalid_plain_keys() -> None:
    bt = {
        "dung_than": {"all_roles": {"mộc": "self"}},
        "dai_van": {
            "cycles": [
                {
                    "stem": "Giáp",
                    "branch": "Tý",
                    "start_age": 10,
                    "end_age": 19,
                    "stem_plain": "invalid",
                }
            ]
        },
    }
    vans = _dai_van(bt, 12)
    assert len(vans) == 1
    assert "stem_plain" not in vans[0]
    assert "nap_am_plain" not in vans[0]


def test_life_overview_marriage_and_health_guard_plain_duals() -> None:
    rep = generate_life_overview(
        "1988-05-02T08:00:00",
        gender="nam",
        name="A",
        spouse_birth_iso="1990-06-15T14:00:00",
        spouse_name="B",
    )
    m = rep["section_7_marriage"]["marriage"]
    assert m["person_b"]["nap_am_plain"]["plain_label"]
    assert m["person_b"]["day_plain"]["tuong_doi_song_hien_dai"]
    assert "nap_am_relation_plain" in m
    assert "nhat_chu_relation_plain" in m
    assert "không thay thế tư vấn, chẩn đoán hay điều trị y khoa" in rep["section_8_health"]["medical_guard_vi"].lower()


def test_life_overview_attaches_holistic_v6_summary() -> None:
    rep = generate_life_overview("1990-03-15T08:00:00", gender="nam", name="Kiểm Thử")
    hs = rep["holistic_summary"]
    assert isinstance(hs, dict)
    assert hs["verifier_revision"] == 6
    assert hs["headline"]
    assert hs["summary_vi"]
    assert isinstance(hs["thien_khac_dia_xung"], list)
    assert isinstance(hs["tham_hop_vong_xung"], list)
    # Kiểm chứng dữ liệu giả lập có cả Thiên Khắc Địa Xung lẫn Tham Hợp Vong Xung.
    rep_both = generate_life_overview("1980-10-15T08:00:00", gender="nam", name="Mẫu")
    hb = rep_both["holistic_summary"]
    assert hb["verifier_revision"] == 6
    assert hb["thien_khac_dia_xung"] == [{"positions": "tháng–giờ", "label": "Bính Tuất–Nhâm Thìn"}]
    assert hb["tham_hop_vong_xung"] == [{"position": "giờ", "branch": "Thìn"}]


def test_life_overview_stem_profile_career_and_vai_clean_2027() -> None:
    from engine.yi_wiki.life_overview import CAREER_BY_HANH, STEM_PROFILE, VAI

    banned = ("Khuyết:", "dễ bị lợi dụng", "dễ tự ti", "kiêu ngạo", "cứng đầu", "dáng cao", "Vũ khí", "người dưới")
    blob = " ".join(
        [
            *[v["personality"] for v in STEM_PROFILE.values()],
            *[item for items in CAREER_BY_HANH.values() for item in items],
            *VAI.values(),
        ]
    )
    for bad in banned:
        assert bad not in blob, bad
    assert all("Cần cân bằng:" in v["personality"] for v in STEM_PROFILE.values())

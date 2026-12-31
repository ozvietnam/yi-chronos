# -*- coding: utf-8 -*-
"""Đo kiểm thực tế ADR-0040 (1943–1975) trên /api/vu-tru/luc (bầu trời lúc sinh & quẻ Mai Hoa)."""
from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app


def test_vutru_luc_flips_hour_and_lunar_year_on_adr0040_dates() -> None:
    client = TestClient(app)

    # 1. Mốc giờ Sửu -> Tý (1970-06-15T01:30)
    r_hcm = client.post("/api/vu-tru/luc", json={"at": "1970-06-15T01:30", "timezone": "Asia/Ho_Chi_Minh"})
    r_gmt8 = client.post("/api/vu-tru/luc", json={"at": "1970-06-15T01:30", "timezone": "Etc/GMT-8"})
    assert r_hcm.status_code == 200 and r_gmt8.status_code == 200
    j_hcm, j_gmt8 = r_hcm.json(), r_gmt8.json()
    assert j_hcm["luc"]["trai_dat"]["gio_chi"] == "Sửu"
    assert j_gmt8["luc"]["trai_dat"]["gio_chi"] == "Tý"
    assert j_hcm["luc"]["mai_hoa"]["phep_tinh"]["lower_trigram"] == "Khảm"
    assert j_gmt8["luc"]["mai_hoa"]["phep_tinh"]["lower_trigram"] == "Tốn"
    assert j_hcm["luc"]["mai_hoa"]["phep_tinh"]["moving_line"] == 6
    assert j_gmt8["luc"]["mai_hoa"]["phep_tinh"]["moving_line"] == 5

    # 2. Mốc giao thừa Tết 1970 (1970-02-05T23:30): lật cả năm, tháng, ngày âm & quẻ Mai Hoa
    tr_hcm = client.post("/api/vu-tru/luc", json={"at": "1970-02-05T23:30", "timezone": "Asia/Ho_Chi_Minh"})
    tr_gmt8 = client.post("/api/vu-tru/luc", json={"at": "1970-02-05T23:30", "timezone": "Etc/GMT-8"})
    assert tr_hcm.status_code == 200 and tr_gmt8.status_code == 200
    t_hcm, t_gmt8 = tr_hcm.json(), tr_gmt8.json()
    mh_hcm = t_hcm["luc"]["mai_hoa"]["phep_tinh"]
    mh_gmt8 = t_gmt8["luc"]["mai_hoa"]["phep_tinh"]
    assert (mh_hcm["lunar_day"], mh_hcm["lunar_month"], mh_hcm["year_branch_idx"]) == (1, 1, 11)
    assert (mh_gmt8["lunar_day"], mh_gmt8["lunar_month"], mh_gmt8["year_branch_idx"]) == (29, 12, 10)
    assert (mh_hcm["upper_trigram"], mh_hcm["lower_trigram"], mh_hcm["moving_line"]) == ("Tốn", "Khảm", 2)
    assert (mh_gmt8["upper_trigram"], mh_gmt8["lower_trigram"], mh_gmt8["moving_line"]) == ("Ly", "Cấn", 3)

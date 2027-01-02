# -*- coding: utf-8 -*-
"""Hồi quy Ca 397 — Sửa chính tả Câu Trần, thống nhất Hoàng/Hắc Đạo 04–05/02/2027 & cảnh báo Hình/Hại Xông Đất."""
from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from api.main import app as main_app
from api.phong_thuy_routes import router as pt_router
from engine.phong_thuy.trach_nhat import HOANG_HAC_12, analyze_trach_nhat_day
from engine.tam_thuc.dai_luc_nham import THIEN_TUONG_12, _THIEN_TUONG_DOI_THUONG
from engine.yi_wiki.auspicious_day import analyze_full

ROOT = Path(__file__).resolve().parents[1]


def test_cau_tran_spelling_fixed_in_trach_nhat_dai_luc_nham_and_pack() -> None:
    tn_names = [name for name, _ in HOANG_HAC_12]
    assert "Câu Trần" in tn_names
    assert "Câu Trận" not in tn_names

    assert "Câu Trần" in THIEN_TUONG_12
    assert "Câu Trận" not in THIEN_TUONG_12
    assert "Câu Trần" in _THIEN_TUONG_DOI_THUONG
    assert "Câu Trận" not in _THIEN_TUONG_DOI_THUONG

    pack_path = ROOT / "engine/yi_wiki/packs/pack_tam_thuc_thiet_ban_than_so.json"
    pack_text = pack_path.read_text(encoding="utf-8")
    assert "Câu Trận" not in pack_text
    pack_data = json.loads(pack_text)
    dln_monographs = [m for m in pack_data.get("monographs", []) if "Câu Trần" in json.dumps(m, ensure_ascii=False)]
    assert dln_monographs


def test_hoang_hac_2027_02_02_to_07_unified_between_trach_nhat_and_auspicious_day() -> None:
    pt_app = FastAPI()
    pt_app.include_router(pt_router)
    pt_client = TestClient(pt_app)
    main_client = TestClient(main_app)

    r_tn = pt_client.get("/api/phong-thuy/trach-nhat", params={"start_date": "2027-02-02", "days": 6})
    assert r_tn.status_code == 200
    tn_by_date = {row["date"]: row for row in r_tn.json()["items"]}

    r_ad = main_client.post(
        "/api/yi-wiki/auspicious-day",
        json={"birth_iso": "1990-03-15T08:20:00", "target_year": 2027, "target_month": 2},
    )
    assert r_ad.status_code == 200
    ad_by_date = {row["date"]: row for row in r_ad.json()["cac_ngay"]}

    for day in range(2, 8):
        iso = f"2027-02-{day:02d}"
        tn = tn_by_date[iso]
        ad = ad_by_date[iso]
        assert tn["hoang_hac"]["ten"].lower() == ad["than"]["ten"].lower(), iso
        assert tn["hoang_hac"]["is_hoang_dao"] == (ad["than"]["loai"] == "hoàng đạo"), iso

    # Ngày giao tiết Lập Xuân 04/02/2027 và 05/02/2027 (vẫn còn 28-29/12 âm lịch)
    assert tn_by_date["2027-02-04"]["hoang_hac"] == {"ten": "Thiên Hình", "is_hoang_dao": False, "loai": "Hắc Đạo"}
    assert tn_by_date["2027-02-05"]["hoang_hac"] == {"ten": "Chu Tước", "is_hoang_dao": False, "loai": "Hắc Đạo"}
    assert ad_by_date["2027-02-04"]["than"]["ten"] == "Thiên hình"
    assert ad_by_date["2027-02-05"]["than"]["ten"] == "Chu tước"
    # Vẫn giữ trường đối chiếu theo tháng âm lịch cho ngày lệch Tiết Khí vs Âm lịch
    assert ad_by_date["2027-02-04"]["than_theo_am_lich"]["ten"] == "Kim quỹ"
    assert ad_by_date["2027-02-05"]["than_theo_am_lich"]["ten"] == "Thiên đức"
    # Mùng 1 Tết Đinh Mùi 06/02/2027 khớp cả 2 lối, không còn trường lệch
    assert tn_by_date["2027-02-06"]["hoang_hac"]["ten"] == "Kim Quỹ"
    assert ad_by_date["2027-02-06"]["than"]["ten"] == "Kim quỹ"
    assert "than_theo_am_lich" not in ad_by_date["2027-02-06"]

    # Kiểm trực tiếp tầng engine (không qua HTTP) cho toàn tháng 02/2027
    ad_engine = {row["date"]: row for row in analyze_full("1990-03-15T08:20:00", 2027, 2)["cac_ngay"]}
    for day in range(1, 29):
        iso = f"2027-02-{day:02d}"
        tn_e = analyze_trach_nhat_day(iso)
        assert tn_e["hoang_hac"]["ten"].lower() == ad_engine[iso]["than"]["ten"].lower(), iso
        assert tn_e["hoang_hac"]["is_hoang_dao"] == (ad_engine[iso]["than"]["loai"] == "hoàng đạo"), iso


def test_xong_dat_2027_flags_tuat_tam_hinh_and_other_hinh_hai() -> None:
    pt_app = FastAPI()
    pt_app.include_router(pt_router)
    pt_client = TestClient(pt_app)

    # Chủ nhà 1985 Ất Sửu, năm 2027 Đinh Mùi → khách Tuất đủ bộ Tam Hình Sửu–Mùi–Tuất
    r_1985 = pt_client.get(
        "/api/phong-thuy/xong-dat",
        params={"host_year": 1985, "target_year": 2027, "top_k": 15},
    )
    assert r_1985.status_code == 200
    b_1985 = r_1985.json()
    assert "luu_y_pham_vi_loc" in b_1985
    tuat_1985 = [g for g in b_1985["top_guests"] if g["guest"]["branch"] == "Tuất"]
    assert tuat_1985, "Kỳ vọng giữ bất biến 216k (có Tuất trong top 15 của 1985)"
    for g in tuat_1985:
        assert "Đủ bộ Tam Hình (Sửu–Mùi–Tuất)" in g["luu_y_hinh_hai"]

    # Chủ nhà 1990 Canh Ngọ, năm 2027 Đinh Mùi → khách Tuất dính Tương Hình năm Tuất–Mùi
    r_1990 = pt_client.get(
        "/api/phong-thuy/xong-dat",
        params={"host_year": 1990, "target_year": 2027, "top_k": 15},
    )
    assert r_1990.status_code == 200
    guests_1990 = r_1990.json()["top_guests"]
    tuat_1990 = [g for g in guests_1990 if g["guest"]["branch"] == "Tuất"]
    assert tuat_1990
    for g in tuat_1990:
        assert "Tương Hình năm (Tuất–Mùi)" in g["luu_y_hinh_hai"]
    mui_1990 = [g for g in guests_1990 if g["guest"]["branch"] == "Mùi"]
    for g in mui_1990:
        assert "Trực Thái Tuế năm (Mùi)" in g["luu_y_hinh_hai"]

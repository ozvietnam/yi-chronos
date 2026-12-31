# -*- coding: utf-8 -*-
"""Hồi quy YICHRONOS-331:
1. `POST /api/lien-hoa/cast`: số <= 0 trả `HTTP 422` (không sập `HTTP 500`).
2. `POST /api/than-so/{cast,compatibility,report-pdf}`: chặn `target_year` (`1900..2100`),
   `target_month` (`1..12`), `target_day` (theo số ngày của tháng) bằng `HTTP 422`.
3. `/api/tu-vi/q4/{chieu-dom-kinh-phi-tinh,nhap-cot-tien-kinh,chieu-dom-kinh-cach-cuc,cdk/eval-cach-cuc}`:
   sạch nhật ký nhập liệu, tên đợt đọc, mã đối soát (`engine_notes`, `star_name_reconciliation_2026_06_23`,
   `Phase A Batch`, `Mismatch`, `Khong_is_19th`, `file này ĐÚNG`, `psych safety alert`).
4. P3: `/api/yi-wiki/intents` bỏ khóa `trang`; `/api/yi-wiki/cau-chu` bỏ `trang 200`/`trang 38`.
"""
from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app

_Q4_FORBIDDEN = (
    "Phase A",
    "Batch 4",
    "Batch 6",
    "p0271",
    "p0273",
    "p0275",
    "p0298",
    "p0299",
    "r015",
    "r020",
    "2026-05-20",
    "2026_06_23",
    "Mismatch",
    "engine_notes",
    "star_name_reconciliation",
    "Khong_is_19th",
    "file này ĐÚNG",
    "psych safety alert",
    "convention ÂM-DƯƠNG ĐẢO",
)


def test_lien_hoa_rejects_non_positive_numbers_422() -> None:
    c = TestClient(app)
    for r_num, l_num in ((0, 0), (-5, 3), (9, 0), (0, 9), (-1, 1), (10000, 1)):
        r = c.post(
            "/api/lien-hoa/cast",
            json={"question_text": "Hỏi thử", "number_right_hand": r_num, "number_left_hand": l_num},
        )
        assert r.status_code == 422, (r_num, l_num, r.status_code, r.text)


def test_than_so_target_date_bounds_422() -> None:
    c = TestClient(app)
    for bad in (
        {"name": "Nguyen Van A", "birth_date": "1990-05-15", "target_year": -1, "target_month": 13, "target_day": 32},
        {"name": "Nguyen Van A", "birth_date": "1990-05-15", "target_year": 2026, "target_month": 2, "target_day": 29},
        {"name": "Nguyen Van A", "birth_date": "1990-05-15", "target_year": 2026, "target_month": 4, "target_day": 31},
        {"name": "Nguyen Van A", "birth_date": "1990-05-15", "target_year": 99999},
    ):
        r = c.post("/api/than-so/cast", json=bad)
        assert r.status_code == 422, (bad, r.status_code, r.text)

    for yr in (-1, 99999):
        r = c.post(
            "/api/than-so/compatibility",
            json={
                "name_a": "A",
                "birth_date_a": "1990-05-15",
                "name_b": "B",
                "birth_date_b": "1992-03-10",
                "target_year": yr,
            },
        )
        assert r.status_code == 422, (yr, r.status_code, r.text)

    r_ok = c.post(
        "/api/than-so/cast",
        json={"name": "Nguyen Van A", "birth_date": "1990-05-15", "target_year": 2027, "target_month": 2, "target_day": 6},
    )
    assert r_ok.status_code == 200


def test_tu_vi_q4_public_endpoints_clean() -> None:
    c = TestClient(app)
    for path in (
        "/api/tu-vi/q4/chieu-dom-kinh-phi-tinh",
        "/api/tu-vi/q4/nhap-cot-tien-kinh",
        "/api/tu-vi/q4/chieu-dom-kinh-cach-cuc",
    ):
        r = c.get(path)
        assert r.status_code == 200
        for tok in _Q4_FORBIDDEN:
            assert tok not in r.text, f"{path} còn rò {tok!r}"

    r_eval = c.post(
        "/api/tu-vi/q4/cdk/eval-cach-cuc",
        json={"birth_datetime_local": "1990-05-15T10:30", "gender": "nam"},
    )
    assert r_eval.status_code == 200
    for tok in _Q4_FORBIDDEN:
        assert tok not in r_eval.text, f"eval-cach-cuc còn rò {tok!r}"

    # Giữ nguyên warning_convention tiếng Việt cho ChieuDomKinhPanel.vue
    d_pt = c.get("/api/tu-vi/q4/chieu-dom-kinh-phi-tinh").json()
    assert "âm – dương đảo" in d_pt["warning_convention"]


def test_wiki_intents_and_cau_chu_drop_page_numbers() -> None:
    c = TestClient(app)
    r_i = c.get("/api/yi-wiki/intents")
    assert r_i.status_code == 200
    for item in r_i.json()["intents"]:
        assert "trang" not in item

    r_cc = c.get("/api/yi-wiki/cau-chu")
    assert r_cc.status_code == 200
    assert "trang 200" not in r_cc.text and "trang 38" not in r_cc.text

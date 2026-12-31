# -*- coding: utf-8 -*-
"""Hồi quy YICHRONOS-330:
1. Chặn `limit` âm/vượt biên ở `/api/yi-wiki/concepts` và `/api/yi-wiki/search` (`HTTP 422`),
   kèm chốt chặn `limit <= 0` ngay trong `store.search_concepts` / `store.search_passages`.
2. `/api/yi-wiki/search` lấy dư trước khi lọc `filter_public_concepts()` để `limit=2`/`limit=5`
   không bị rớt sạch kết quả hợp lệ.
3. `/api/phong-thuy/trach-nhat` nhận bí danh `start` và trả `HTTP 422` tiếng Việt với ngày sai (`2026-02-29`).
4. Việt hóa 3 thông báo lỗi tiếng Anh thô (`q=a`, `dai-luc-nham/lap`, `tet-xuat-hanh`).
"""
from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app


def test_concepts_and_search_limit_bounds_422() -> None:
    c = TestClient(app)
    for bad in (-5, 0, 5001, 999999):
        r = c.get("/api/yi-wiki/concepts", params={"limit": bad})
        assert r.status_code == 422, (bad, r.status_code)

    for bad in (-5, 0, 101, 999999):
        r = c.get("/api/yi-wiki/search", params={"q": "tu", "limit": bad})
        assert r.status_code == 422, (bad, r.status_code)


def test_search_overfetches_before_public_filter_and_vietnamizes_short_query(monkeypatch) -> None:
    import engine.yi_wiki.store as store_mod

    class _FakeStore:
        def search_concepts(self, q: str, limit: int = 20):
            # 12 mục đầu bị lọc bỏ (non-public / dev), sau đó mới tới 5 mục hợp lệ
            rows = [
                {
                    "canonical_vi": f"Mục nội bộ {i}",
                    "short_note": "Iron Rule nội bộ.",
                    "school": "ha-lac-xuan-cang",
                    "first_seen_corpus": "catalog-internal",
                }
                for i in range(12)
            ]
            rows.extend(
                {
                    "canonical_vi": f"Khái niệm hợp lệ {i}",
                    "short_note": "Giải nghĩa cổ học sạch.",
                    "school": "tu_vi",
                    "first_seen_corpus": "tu-vi-pd",
                }
                for i in range(5)
            )
            return rows[:limit]

        def search_passages_hybrid(self, q: str, limit: int = 6):
            return []

    monkeypatch.setattr(store_mod, "get_store", lambda: _FakeStore())
    c = TestClient(app)

    r_short = c.get("/api/yi-wiki/search", params={"q": "a"})
    assert r_short.status_code == 200
    assert r_short.json()["message"] == "Từ khóa quá ngắn (tối thiểu 2 ký tự)."

    r2 = c.get("/api/yi-wiki/search", params={"q": "tu", "limit": 2})
    assert r2.status_code == 200
    d2 = r2.json()
    assert d2["count"] == 2 and len(d2["results"]) == 2
    assert d2["results"][0]["canonical_vi"] == "Khái niệm hợp lệ 0"

    r5 = c.get("/api/yi-wiki/search", params={"q": "duc", "limit": 5})
    assert r5.status_code == 200
    assert r5.json()["count"] == 5


def test_store_search_rejects_non_positive_limit(tmp_path) -> None:
    from engine.yi_wiki.store import WikiStore

    st = WikiStore(tmp_path / "wiki.sqlite3")
    assert st.search_concepts("thien", limit=-5) == []
    assert st.search_concepts("thien", limit=0) == []
    assert st.search_passages("thien", limit=-5) == []
    assert st.search_passages("thien", limit=0) == []


def test_invalid_leap_day_errors_in_vietnamese() -> None:
    c = TestClient(app)

    r_tn_alias = c.get("/api/phong-thuy/trach-nhat", params={"start": "2026-02-29", "days": 3})
    assert r_tn_alias.status_code == 422
    assert "must be in range" not in r_tn_alias.text
    assert "Ngày không hợp lệ" in r_tn_alias.json()["detail"]

    r_tn_both = c.get(
        "/api/phong-thuy/trach-nhat",
        params={"start_date": "2027-02-06", "start": "2027-02-07", "days": 3},
    )
    assert r_tn_both.status_code == 422

    r_tn_ok = c.get("/api/phong-thuy/trach-nhat", params={"start": "2027-02-06", "days": 3})
    assert r_tn_ok.status_code == 200 and r_tn_ok.json()["start_date"] == "2027-02-06"

    r_tet = c.get("/api/phong-thuy/tet-xuat-hanh", params={"target_date": "2026-02-29"})
    assert r_tet.status_code == 422
    assert "must be in range" not in r_tet.text
    assert "Ngày không hợp lệ" in r_tet.json()["detail"]

    r_dln = c.post(
        "/api/tam-thuc-thiet-ban/dai-luc-nham/lap",
        json={"datetime_local": "2026-02-29T10:30"},
    )
    assert r_dln.status_code == 400
    assert "must be in range" not in r_dln.text
    assert "Ngày giờ không hợp lệ" in r_dln.json()["detail"]

    for bad_dt in ("2027-02-06T25:00", "2027-02-06T10:60", "9999-12-31T23:59"):
        r_bad = c.post("/api/tam-thuc-thiet-ban/dai-luc-nham/lap", json={"datetime_local": bad_dt})
        assert r_bad.status_code == 400, (bad_dt, r_bad.status_code, r_bad.text)
        assert "must be in" not in r_bad.text and "out of range" not in r_bad.text
        assert "Ngày giờ không hợp lệ" in r_bad.json()["detail"]

    for bad_fmt in ("20270206", "2027-W05-1", "   "):
        r_fmt = c.get("/api/phong-thuy/trach-nhat", params={"start": bad_fmt, "days": 3})
        assert r_fmt.status_code == 422, (bad_fmt, r_fmt.status_code, r_fmt.text)
        assert "Ngày không hợp lệ" in r_fmt.json()["detail"]

    from api.phong_thuy_routes import _format_param_error_vi
    from api.thiet_ban_tam_thuc_routes import _format_dln_error_vi

    assert "birth_year must be >= 1900" in _format_param_error_vi(ValueError("birth_year must be >= 1900"))
    assert "birth_year must be >= 1900" in _format_dln_error_vi(ValueError("birth_year must be >= 1900"))
    assert _format_dln_error_vi(ValueError("No time zone found with key Invalid/Zone")) == "Múi giờ không hợp lệ."

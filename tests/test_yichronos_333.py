"""Kiểm thử hồi quy YICHRONOS-333:
1. 5 tuyến Tử Vi (dau-quan, chart-strength, case-studies/match, safety-check, cung-phu-the/bac-phai)
   chuẩn hóa gender='nu' -> 'nữ' trả HTTP 200 (không sập 500) và từ chối giá trị lạ bằng HTTP 422 tiếng Việt.
2. POST /api/tu-vi/analyze/*:
   - bad_kind trả HTTP 400 tiếng Việt;
   - analyze/all không trả status='ok' khi toàn bộ/một phần chặng lỗi, ẩn chi phí/person cho khách,
     không lộ nguyên văn ngoại lệ Python tiếng Anh;
   - analyze/dai_van lỗi máy chủ trả HTTP 500 (không nuốt HTTP 200 status='error').
3. POST /api/tu-vi/chu-de/doi-tam chuẩn hóa gender='nu' trả HTTP 200, chủ đề/giới tính/ngày giờ sai trả HTTP 422.
4. POST /api/tu-vi/chart-strength không lộ nhãn nội bộ 'Phase A' / 'Batch' / 'p0276'.
"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app, raise_server_exceptions=False)

P1_ROUTES = [
    "/api/tu-vi/dau-quan",
    "/api/tu-vi/chart-strength",
    "/api/tu-vi/case-studies/match",
    "/api/tu-vi/safety-check",
    "/api/tu-vi/cung-phu-the/bac-phai",
]


@pytest.mark.parametrize("url", P1_ROUTES)
def test_tu_vi_5_routes_accept_nu_and_reject_invalid_gender(url: str) -> None:
    r_ok = client.post(url, json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": "nu"})
    assert r_ok.status_code == 200, f"{url} -> {r_ok.status_code}: {r_ok.text}"
    assert r_ok.json().get("status") == "ok"

    r_bad = client.post(url, json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": "khac"})
    assert r_bad.status_code == 422, f"{url} invalid gender -> {r_bad.status_code}: {r_bad.text}"
    assert "Giới tính" in str(r_bad.json().get("detail", ""))


def test_chart_strength_hides_internal_phase_a_label() -> None:
    for gender in ("nam", "nu"):
        r = client.post(
            "/api/tu-vi/chart-strength",
            json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": gender},
        )
        assert r.status_code == 200
        body = r.text
        assert "Phase A" not in body
        assert "Batch" not in body
        assert "p0276" not in body
        assert "Toàn Thư" in r.json().get("palace_weights_source", "")


def test_analyze_bad_kind_and_error_envelopes(monkeypatch: pytest.MonkeyPatch) -> None:
    import engine.tu_vi.analyzer as A

    r_bad_kind = client.post(
        "/api/tu-vi/analyze/bad_kind",
        json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": "nam"},
    )
    assert r_bad_kind.status_code == 400
    assert "Loại phân tích không hợp lệ" in str(r_bad_kind.json().get("detail", ""))

    r_bad_gender = client.post(
        "/api/tu-vi/analyze/dai_van",
        json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": "khac"},
    )
    assert r_bad_gender.status_code == 422
    assert "Giới tính" in str(r_bad_gender.json().get("detail", ""))

    def _boom_dai_van(self):
        raise RuntimeError("secret internal traceback")

    monkeypatch.setattr(A.TuViAnalyzer, "dai_van_annotate", _boom_dai_van)
    r_err = client.post(
        "/api/tu-vi/analyze/dai_van",
        json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": "nu"},
    )
    assert r_err.status_code == 500
    assert "secret internal traceback" not in r_err.text
    assert "Chưa phân tích được" in str(r_err.json().get("detail", ""))


def test_analyze_all_sanitizes_guest_cost_and_status(monkeypatch: pytest.MonkeyPatch) -> None:
    import engine.tu_vi.analyzer as A

    monkeypatch.setattr(
        A.TuViAnalyzer,
        "run_all",
        lambda self, **kw: {
            "person": self.person.person_key,
            "started_at": 1,
            "finished_at": 2,
            "total_cost_usd": 0.123,
            "stages": {
                "cach_cuc": {"ok": True, "elapsed_seconds": 0.1, "cost_usd": 0.05},
                "dai_van": {"ok": False, "error": "gender must be 'nam' or 'nữ', got 'nu'"},
            },
        },
    )
    r_partial = client.post(
        "/api/tu-vi/analyze/all",
        json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": "nu"},
    )
    assert r_partial.status_code == 200
    body = r_partial.json()
    assert body["status"] == "partial"
    assert "total_cost_usd" not in body
    assert "person" not in body
    assert "cost_usd" not in body["stages"]["cach_cuc"]
    assert "gender must be" not in body["stages"]["dai_van"]["error"]
    assert body["stages"]["dai_van"]["error"] == "Chưa hoàn tất chặng phân tích này."

    monkeypatch.setattr(
        A.TuViAnalyzer,
        "run_all",
        lambda self, **kw: {
            "person": self.person.person_key,
            "stages": {"cach_cuc": {"ok": False, "error": "boom"}},
            "total_cost_usd": 0.0,
        },
    )
    r_all_fail = client.post(
        "/api/tu-vi/analyze/all",
        json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": "nu"},
    )
    assert r_all_fail.status_code == 500
    assert "boom" not in r_all_fail.text

    monkeypatch.setattr(
        A.TuViAnalyzer,
        "run_all",
        lambda self, **kw: {"person": self.person.person_key, "stages": {}},
    )
    r_empty = client.post(
        "/api/tu-vi/analyze/all",
        json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": "nu"},
    )
    assert r_empty.status_code == 500


@pytest.mark.parametrize("bad_gender", ["", "   ", None])
def test_empty_or_missing_gender_with_birth_returns_422_vietnamese(bad_gender) -> None:
    payload = {"birth_datetime_local": "1990-05-15T10:30:00"}
    if bad_gender is not None:
        payload["gender"] = bad_gender
    for url in (*P1_ROUTES, "/api/tu-vi/chu-de/doi-tam"):
        r = client.post(url, json=payload)
        assert r.status_code == 422, f"{url} gender={bad_gender!r} -> {r.status_code}: {r.text}"
        assert "Giới tính" in str(r.json().get("detail", ""))


def test_get_analyze_cache_key_matches_post_for_user_with_nu(users_db, monkeypatch: pytest.MonkeyPatch) -> None:
    import sqlite3
    import time
    from api import auth
    from engine.tu_vi import analyzer as A

    db = sqlite3.connect(users_db)
    uid = db.execute(
        "INSERT INTO users (email, display_name, password_hash, password_salt, role, created_at)"
        " VALUES ('nu333@example.com', 'Nu', 'x', 'x', 'user', ?)",
        (int(time.time()),),
    ).lastrowid
    cols = {r[1]: r for r in db.execute("PRAGMA table_info(user_persons)")}
    row_data = {
        "user_id": uid,
        "person_key": "self",
        "name": "Nu",
        "gender": "nu",
        "birth_datetime_local": "1990-05-15T10:30:00",
        "timezone": "Asia/Ho_Chi_Minh",
    }
    for col, info in cols.items():
        if info[3] and info[4] is None and not info[5] and col not in row_data:
            row_data[col] = 0 if "INT" in (info[2] or "").upper() else ""
    db.execute(
        f"INSERT INTO user_persons ({', '.join(row_data)}) VALUES ({', '.join('?' * len(row_data))})",
        tuple(row_data.values()),
    )
    db.commit()
    db.close()

    headers = {"X-Session-Token": auth._create_session(uid)}
    tmp_cache = users_db.parent / "bai333"
    tmp_cache.mkdir(exist_ok=True)
    monkeypatch.setattr(A, "CACHE_ROOT", tmp_cache)

    r_post = client.post("/api/tu-vi/analyze/cach_cuc", json={"person_key": "self"}, headers=headers)
    assert r_post.status_code == 200 and r_post.json()["status"] == "ok"
    r_get = client.get("/api/tu-vi/analyze/self/cach_cuc", headers=headers)
    assert r_get.status_code == 200 and r_get.json()["status"] == "ok" and r_get.json()["cached"] is True


def test_chu_de_doi_tam_normalizes_nu_and_returns_422() -> None:
    r_ok = client.post(
        "/api/tu-vi/chu-de/doi-tam",
        json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": "nu", "chu_de": "su_nghiep"},
    )
    assert r_ok.status_code == 200, r_ok.text
    assert r_ok.json().get("status") == "ok"

    r_bad_gender = client.post(
        "/api/tu-vi/chu-de/doi-tam",
        json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": "khac", "chu_de": "su_nghiep"},
    )
    assert r_bad_gender.status_code == 422
    assert "Giới tính" in str(r_bad_gender.json().get("detail", ""))

    r_bad_chude = client.post(
        "/api/tu-vi/chu-de/doi-tam",
        json={"birth_datetime_local": "1990-05-15T10:30:00", "gender": "nam", "chu_de": "khong_ton_tai"},
    )
    assert r_bad_chude.status_code == 422
    assert "Chủ đề không hỗ trợ" in str(r_bad_chude.json().get("detail", ""))

    r_bad_dt = client.post(
        "/api/tu-vi/chu-de/doi-tam",
        json={"birth_datetime_local": "bad", "gender": "nam", "chu_de": "su_nghiep"},
    )
    assert r_bad_dt.status_code == 422

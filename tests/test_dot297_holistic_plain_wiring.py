"""Kiểm thử nối 3 mô-đun đời thường (Trường Sinh 12, Thần Sát 39, Cách đặc biệt 13) vào `/api/bat-tu/holistic` (Đợt 297)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from api.main import app
from api.service_auth import require_caller


def _override_caller() -> dict[str, str]:
    return {"sub": "test-dot297", "role": "user"}


def test_holistic_endpoint_attaches_truong_sinh_than_sat_and_special_plain() -> None:
    app.dependency_overrides[require_caller] = _override_caller
    try:
        client = TestClient(app)
        resp = client.post(
            "/api/bat-tu/holistic",
            json={
                "birth_datetime_local": "1990-03-15T08:00",
                "gender": "nam",
                "timezone": "Asia/Ho_Chi_Minh",
            },
        )
        assert resp.status_code == 200, resp.text
        holistic = resp.json()["holistic"]

        # 1) Đủ 4 trụ Vòng Trường Sinh có giải nghĩa đời thường & Cặp Hình Tượng Kép
        ts_plain = holistic["truong_sinh_plain"]
        assert set(ts_plain.keys()) == {"year", "month", "day", "hour"}
        for pos, item in ts_plain.items():
            assert item["plain_label"], pos
            assert item["tuong_thien_nhien"], pos
            assert item["tuong_doi_song_hien_dai"], pos
            assert item["dieu_tiet"], pos

        # 2) Thần Sát có mapping dict hợp lệ (mọi mục có đủ 4 cột)
        th_plain = holistic["than_sat_plain"]
        assert isinstance(th_plain, dict)
        for ma, item in th_plain.items():
            assert item["ma"] == ma
            assert item["plain_label"]
            assert item["tuong_thien_nhien"]
            assert item["tuong_doi_song_hien_dai"]
            assert item["dieu_tiet"]

        # 3) Khóa special_pattern_plain luôn tồn tại (None nếu cách phổ thông, dict đủ 4 cột nếu cách đặc biệt)
        assert "special_pattern_plain" in holistic
        sp = holistic["special_pattern_plain"]
        if sp is not None:
            assert sp["plain_label"]
            assert sp["tuong_thien_nhien"]
            assert sp["tuong_doi_song_hien_dai"]
            assert sp["dieu_tiet"]
    finally:
        app.dependency_overrides.pop(require_caller, None)


def test_holistic_endpoint_populates_special_pattern_plain_deterministically(monkeypatch) -> None:
    import engine.bat_tu as bt_pkg
    from engine.bat_tu import cast_bat_tu as real_cast

    def _fake_cast(*args, **kwargs):
        chart = real_cast(*args, **kwargs)
        out = dict(chart)
        out["extreme_pattern"] = {"pattern_type": "special", "name": "Cách khúc trực (mộc độc vượng)"}
        return out

    monkeypatch.setattr(bt_pkg, "cast_bat_tu", _fake_cast)
    app.dependency_overrides[require_caller] = _override_caller
    try:
        client = TestClient(app)
        resp = client.post(
            "/api/bat-tu/holistic",
            json={"birth_datetime_local": "1990-03-15T08:00", "gender": "nam", "timezone": "Asia/Ho_Chi_Minh"},
        )
        assert resp.status_code == 200, resp.text
        sp = resp.json()["holistic"]["special_pattern_plain"]
        assert sp is not None
        assert sp["canonical_name"] == "Cách khúc trực (mộc độc vượng)"
        assert sp["plain_label"] == "Thế vươn lên liền mạch"
        assert sp["tuong_thien_nhien"]
        assert sp["tuong_doi_song_hien_dai"]
        assert sp["dieu_tiet"]
    finally:
        app.dependency_overrides.pop(require_caller, None)

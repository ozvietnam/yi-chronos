"""Kiểm thử Backend decisions/0061: user_persons.layers_json & PATCH /api/auth/my/persons/{person_id}/layer."""
from __future__ import annotations

import json
import sqlite3
import unicodedata

import pytest
from fastapi.testclient import TestClient

import api.auth as auth
from api.main import app

ALL_9_LAYERS = (
    "identity_birth",
    "full_name",
    "location",
    "career",
    "dilemma",
    "calibration",
    "circle",
    "body_mirror",
    "journal",
)


def _signup_user(client: TestClient, email: str, ip: str) -> dict:
    resp = client.post(
        "/api/auth/signup",
        json={"email": email, "display_name": "Nguoi Dung", "password": "password123"},
        headers={"X-Forwarded-For": ip},
    )
    assert resp.status_code == 200, resp.text
    token = resp.json()["session_token"]
    client.cookies.clear()  # tránh cookie của lần signup sau đè lên X-Session-Token của user trước
    return {"user_id": resp.json()["user"]["user_id"], "headers": {"X-Session-Token": token}}


def _create_person(client: TestClient, headers: dict, person_key: str = "self", name: str = "Minh") -> int:
    resp = client.post(
        "/api/auth/my/persons",
        json={
            "person_key": person_key,
            "name": name,
            "relationship": "self" if person_key == "self" else "other",
            "gender": "nam",
            "birth_datetime_local": "1994-06-20T09:00:00",
        },
        headers=headers,
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["id"]


def test_migrate_old_db_without_layers_json_is_idempotent_and_preserves_rows(tmp_path):
    db_path = tmp_path / "legacy.sqlite3"
    conn = sqlite3.connect(db_path)
    try:
        conn.executescript("""
            CREATE TABLE users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                display_name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                password_salt TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                default_person_id TEXT,
                created_at INTEGER NOT NULL,
                last_login_at INTEGER,
                must_change_password INTEGER DEFAULT 0
            );
            CREATE TABLE user_persons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                person_key TEXT NOT NULL,
                name TEXT NOT NULL,
                relationship TEXT,
                gender TEXT,
                birth_datetime_local TEXT,
                birth_year INTEGER,
                timezone TEXT DEFAULT 'Asia/Ho_Chi_Minh',
                birth_place TEXT,
                notes TEXT,
                created_at INTEGER NOT NULL,
                updated_at INTEGER,
                UNIQUE(user_id, person_key),
                FOREIGN KEY(user_id) REFERENCES users(user_id) ON DELETE CASCADE
            );
            INSERT INTO users (email, display_name, password_hash, password_salt, created_at)
            VALUES ('legacy@example.com', 'Cu', 'h', 's', 1700000000);
            INSERT INTO user_persons (user_id, person_key, name, relationship, notes, created_at)
            VALUES (1, 'self', 'Ho so cu', 'self', 'Ghi chu cu', 1700000000);
        """)
        conn.commit()

        before_cols = {r[1] for r in conn.execute("PRAGMA table_info(user_persons)").fetchall()}
        assert "layers_json" not in before_cols

        # Chạy lặp nhiều lần + chạy kèm _init_schema vẫn an toàn, không mất dữ liệu cũ
        auth._migrate_user_persons_layers_column(conn)
        auth._migrate_user_persons_layers_column(conn)
        auth._init_schema(conn)

        after_cols = {r[1] for r in conn.execute("PRAGMA table_info(user_persons)").fetchall()}
        assert "layers_json" in after_cols
        row = conn.execute(
            "SELECT name, notes, layers_json FROM user_persons WHERE id=1"
        ).fetchone()
        assert row == ("Ho so cu", "Ghi chu cu", "{}")
    finally:
        conn.close()


def test_guest_patch_layer_returns_401(users_db):
    client = TestClient(app)
    r1 = client.patch(
        "/api/auth/my/persons/1/layer",
        json={"layer": "career", "data": {"role": "quan_ly"}},
    )
    assert r1.status_code == 401
    r2 = client.patch(
        "/api/auth/my/persons/not_an_int/layer",
        json={"layer": "career", "data": {"role": "quan_ly"}},
    )
    assert r2.status_code == 401


def test_idor_user_a_cannot_patch_user_b_person(users_db):
    client = TestClient(app)
    user_a = _signup_user(client, "user-a@example.com", "203.0.113.41")
    user_b = _signup_user(client, "user-b@example.com", "203.0.113.42")
    person_b_id = _create_person(client, user_b["headers"], person_key="self", name="Ho so B")

    r_seed = client.patch(
        f"/api/auth/my/persons/{person_b_id}/layer",
        json={"layer": "full_name", "data": {"full_birth_name": "Nguyen Van B"}},
        headers=user_b["headers"],
    )
    assert r_seed.status_code == 200, r_seed.text

    r_idor = client.patch(
        f"/api/auth/my/persons/{person_b_id}/layer",
        json={"layer": "full_name", "data": {"full_birth_name": "Bi ghi de"}},
        headers=user_a["headers"],
    )
    assert r_idor.status_code == 404
    assert r_idor.headers["cache-control"] == "private, no-store"

    r_missing = client.patch(
        "/api/auth/my/persons/999999/layer",
        json={"layer": "career", "data": {"role": "quan_ly"}},
        headers=user_a["headers"],
    )
    assert r_missing.status_code == 404

    r_bad_id = client.patch(
        "/api/auth/my/persons/abc/layer",
        json={"layer": "career", "data": {"role": "quan_ly"}},
        headers=user_a["headers"],
    )
    assert r_bad_id.status_code == 422

    r_list_b = client.get("/api/auth/my/persons", headers=user_b["headers"])
    assert r_list_b.status_code == 200
    assert r_list_b.json()["persons"][0]["layers"]["full_name"] == {
        "full_birth_name": "Nguyen Van B"
    }


def test_sequential_layer_merge_nfc_no_store_and_existing_routes_preserve_layers(users_db):
    client = TestClient(app)
    user = _signup_user(client, "merge@example.com", "203.0.113.43")
    person_id = _create_person(client, user["headers"], person_key="self", name="An")

    nfd_name = "Nguye\u0302\u0303n Minh An"
    r1 = client.patch(
        f"/api/auth/my/persons/{person_id}/layer",
        json={"layer": "full_name", "data": {"full_birth_name": nfd_name}},
        headers=user["headers"],
    )
    assert r1.status_code == 200, r1.text
    assert r1.headers["cache-control"] == "private, no-store"
    assert r1.headers["pragma"] == "no-cache"
    expected_nfc = unicodedata.normalize("NFC", nfd_name)
    assert r1.json()["layers"]["full_name"]["full_birth_name"] == expected_nfc

    r2 = client.patch(
        f"/api/auth/my/persons/{person_id}/layer",
        json={"layer": "career", "data": {"role": "chu_dn", "industry": "thuong_mai_xnk"}},
        headers=user["headers"],
    )
    assert r2.status_code == 200, r2.text
    assert r2.json()["id"] == person_id
    assert r2.json()["layer"] == "career"
    assert r2.json()["layers"] == {
        "full_name": {"full_birth_name": expected_nfc},
        "career": {"role": "chu_dn", "industry": "thuong_mai_xnk"},
    }

    r3 = client.patch(
        f"/api/auth/my/persons/{person_id}/layer",
        json={"layer": "location", "data": {"cities": ["Hà Nội", "Đà Nẵng"]}},
        headers=user["headers"],
    )
    assert r3.status_code == 200, r3.text

    # Update trường khác không làm mất layers_json
    r_upd = client.patch(
        f"/api/auth/my/persons/{person_id}",
        json={"notes": "Da cap nhat ghi chu"},
        headers=user["headers"],
    )
    assert r_upd.status_code == 200

    # setup-profile upsert self cũng giữ nguyên layers_json
    r_setup = client.post(
        "/api/auth/setup-profile",
        json={"gender": "nam", "birth_datetime_local": "1994-06-20T09:30:00", "birth_place": "Ha Noi"},
        headers=user["headers"],
    )
    assert r_setup.status_code == 200, r_setup.text

    r_list = client.get("/api/auth/my/persons", headers=user["headers"])
    assert r_list.status_code == 200
    assert r_list.headers["cache-control"] == "private, no-store"
    item = r_list.json()["persons"][0]
    assert "layers_json" not in item
    assert item["notes"] == "Da cap nhat ghi chu"
    assert item["layers"]["full_name"] == {"full_birth_name": expected_nfc}
    assert item["layers"]["career"] == {"role": "chu_dn", "industry": "thuong_mai_xnk"}
    assert item["layers"]["location"] == {"cities": ["Hà Nội", "Đà Nẵng"]}

    r_me = client.get("/api/auth/me", headers=user["headers"])
    assert r_me.status_code == 200
    assert r_me.headers["cache-control"] == "private, no-store"
    assert r_me.json()["person"]["layers"]["career"] == {
        "role": "chu_dn",
        "industry": "thuong_mai_xnk",
    }

    # DELETE vẫn chạy bình thường
    r_del = client.delete(f"/api/auth/my/persons/{person_id}", headers=user["headers"])
    assert r_del.status_code == 200
    assert r_del.json()["deleted"] == 1


def test_all_9_layers_and_string_truncation(users_db):
    client = TestClient(app)
    user = _signup_user(client, "nine@example.com", "203.0.113.44")
    person_id = _create_person(client, user["headers"])

    payloads = {
        "identity_birth": {"gender": "nam", "birth_date": "1994-06-20"},
        "full_name": {"full_birth_name": "Tran Minh"},
        "location": {"birth_place": "Ha Noi", "living_city": "TP.HCM"},
        "career": {"role": "quan_ly", "industry": "cong_nghe_sx"},
        "dilemma": {"active_dilemma": "doi_viec"},
        "calibration": {"outcome": "dung", "note": "Khớp mốc chuyển việc"},
        "circle": {"label": "Cong su", "relation": "cong_su", "count": 2},
        "body_mirror": {
            "schema": "nt-layer8-v1",
            "sleep_band": "gte7",
            "energy_level": "high",
            "mirror_present": False,
            "battery_status": "nap_day",
            "battery_pct": 89,
            "updated_at": "2027-01-02T03:45:00.000Z",
        },
        "journal": {"note": "x" * 600, "living_space_note": "y" * 300},
    }
    assert set(payloads) == set(ALL_9_LAYERS)

    for layer in ALL_9_LAYERS:
        resp = client.patch(
            f"/api/auth/my/persons/{person_id}/layer",
            json={"layer": layer, "data": payloads[layer]},
            headers=user["headers"],
        )
        assert resp.status_code == 200, (layer, resp.text)

    stored = client.get("/api/auth/my/persons", headers=user["headers"]).json()["persons"][0]["layers"]
    assert set(stored.keys()) == set(ALL_9_LAYERS)
    assert len(stored["journal"]["note"]) == 500
    assert len(stored["journal"]["living_space_note"]) == 240


@pytest.mark.parametrize(
    ("layer", "data", "expected_status"),
    [
        ("unknown_ring", {"a": 1}, 400),
        ("career", json.loads('{"__proto__": {"polluted": true}, "role": "chu_dn"}'), 400),
        ("career", {"constructor": "bad"}, 400),
        ("career", {"prototype": "bad"}, 400),
        ("career", {"nested": {"__proto__": 1}}, 400),
        ("career", {"a": {"b": {"c": 1}}}, 400),
        ("location", {"a": [{"b": 1}]}, 400),
        ("location", {"a": [["nested"]]}, 400),
        ("career", {" role": "chu_dn"}, 400),
        ("career", {"role ": "chu_dn"}, 400),
        ("journal", {"note": "co ky tu\x00an"}, 400),
        ("journal", {"note": "a" * 4500}, 413),
        ("journal", {"note": "á" * 2200}, 413),  # UTF-8 > 4096 bytes dù < 4096 chars
    ],
)
def test_rejects_invalid_layer_dangerous_keys_depth_and_size(users_db, layer, data, expected_status):
    client = TestClient(app)
    user = _signup_user(client, "bad@example.com", "203.0.113.45")
    person_id = _create_person(client, user["headers"])

    resp = client.patch(
        f"/api/auth/my/persons/{person_id}/layer",
        json={"layer": layer, "data": data},
        headers=user["headers"],
    )
    assert resp.status_code == expected_status, resp.text
    assert resp.headers["cache-control"] == "private, no-store"
    assert resp.headers["pragma"] == "no-cache"


def test_layer8_body_mirror_contract_and_blocks_media(users_db):
    client = TestClient(app)
    user = _signup_user(client, "layer8@example.com", "203.0.113.46")
    person_id = _create_person(client, user["headers"])

    valid_payload = {
        "schema": "nt-layer8-v1",
        "sleep_band": "lt6",
        "energy_level": "low",
        "mirror_present": False,
        "battery_status": "hao_pin_lech_nhip",
        "battery_pct": 21.4,
        "updated_at": "2027-01-02T03:45:00.000Z",
    }
    r_ok = client.patch(
        f"/api/auth/my/persons/{person_id}/layer",
        json={"layer": "body_mirror", "data": valid_payload},
        headers=user["headers"],
    )
    assert r_ok.status_code == 200, r_ok.text
    saved = r_ok.json()["layers"]["body_mirror"]
    assert saved == {
        "schema": "nt-layer8-v1",
        "sleep_band": "lt6",
        "energy_level": "low",
        "mirror_present": False,
        "battery_status": "hao_pin_lech_nhip",
        "battery_pct": 21,
        "updated_at": "2027-01-02T03:45:00.000Z",
    }

    r_partial = client.patch(
        f"/api/auth/my/persons/{person_id}/layer",
        json={"layer": "body_mirror", "data": {"sleep_band": "gte7", "energy_level": "high"}},
        headers=user["headers"],
    )
    assert r_partial.status_code == 200, r_partial.text
    assert r_partial.json()["layers"]["body_mirror"]["schema"] == "nt-layer8-v1"

    bad_payloads = [
        {**valid_payload, "photo_base64": "abc"},
        {**valid_payload, "photo": "data:image/png;base64,iVBORw0KGgo="},
        {**valid_payload, "updated_at": "data:image/png;base64,iVBORw0KGgo="},
        {**valid_payload, "sleep_band": f"{'a' * 230}data:audio/wav;base64,AAAA"},
        {**valid_payload, "embedding": [0.1, 0.2]},
        {**valid_payload, "schema": "nt-layer8-v9"},
        {**valid_payload, "sleep_band": "10h"},
        {**valid_payload, "energy_level": "max"},
        {**valid_payload, "battery_status": "unknown"},
        {**valid_payload, "battery_pct": 101},
        {**valid_payload, "battery_pct": True},
        {**valid_payload, "mirror_present": "yes"},
        {**valid_payload, "updated_at": "not-a-timestamp"},
        {**valid_payload, "updated_at": "9999-99-99T99:99:99Z"},
        {**valid_payload, "updated_at": "2027-02-30T10:00:00Z"},
        {**valid_payload, " sleep_band": "lt6"},
        {**valid_payload, "sleep_band": "lt6\x00"},
        {},
        {"schema": "nt-layer8-v1"},
        {"schema": "nt-layer8-v1", "sleep_band": ""},
    ]
    for bad in bad_payloads:
        resp = client.patch(
            f"/api/auth/my/persons/{person_id}/layer",
            json={"layer": "body_mirror", "data": bad},
            headers=user["headers"],
        )
        assert resp.status_code == 400, (bad, resp.text)
        assert resp.headers["cache-control"] == "private, no-store"


def test_parse_layers_json_resilience_and_corrupt_db_row(users_db):
    assert auth._parse_layers_json(None) == {}
    assert auth._parse_layers_json("") == {}
    assert auth._parse_layers_json("{not-json") == {}
    assert auth._parse_layers_json("[]") == {}
    assert auth._parse_layers_json("123") == {}
    assert auth._parse_layers_json('"text"') == {}
    assert auth._parse_layers_json('{"__proto__":{"x":1},"career":{"role":"chu_dn"}}') == {
        "career": {"role": "chu_dn"}
    }

    client = TestClient(app)
    user = _signup_user(client, "corrupt@example.com", "203.0.113.47")
    person_id = _create_person(client, user["headers"])

    db = sqlite3.connect(users_db)
    try:
        db.execute("UPDATE user_persons SET layers_json='{corrupt' WHERE id=?", (person_id,))
        db.commit()
    finally:
        db.close()

    r_list = client.get("/api/auth/my/persons", headers=user["headers"])
    assert r_list.status_code == 200
    assert r_list.json()["persons"][0]["layers"] == {}


def test_cas_retry_preserves_concurrent_layer_write_and_returns_409_on_exhaustion(users_db, monkeypatch):
    client = TestClient(app)
    user = _signup_user(client, "cas@example.com", "203.0.113.48")
    person_id = _create_person(client, user["headers"])

    # Seed tầng career
    r_seed = client.patch(
        f"/api/auth/my/persons/{person_id}/layer",
        json={"layer": "career", "data": {"role": "quan_ly"}},
        headers=user["headers"],
    )
    assert r_seed.status_code == 200

    # Mô phỏng writer song song chèn thêm tầng full_name ngay giữa SELECT và UPDATE lần đầu
    real_connect = auth._connect
    injected = {"done": False}

    class _InterleavingConn:
        def __init__(self, inner):
            self._inner = inner

        def execute(self, sql, params=()):
            if (
                not injected["done"]
                and "UPDATE user_persons" in sql
                and "COALESCE(layers_json" in sql
            ):
                injected["done"] = True
                other = real_connect()
                try:
                    other.execute(
                        "UPDATE user_persons SET layers_json=? WHERE id=? AND user_id=?",
                        (
                            json.dumps({"career": {"role": "quan_ly"}, "full_name": {"full_birth_name": "Lan"}}),
                            person_id,
                            user["user_id"],
                        ),
                    )
                    other.commit()
                finally:
                    other.close()
            return self._inner.execute(sql, params)

        def commit(self):
            return self._inner.commit()

        def close(self):
            return self._inner.close()

    monkeypatch.setattr(auth, "_connect", lambda: _InterleavingConn(real_connect()))
    r_loc = client.patch(
        f"/api/auth/my/persons/{person_id}/layer",
        json={"layer": "location", "data": {"living_city": "Đà Nẵng"}},
        headers=user["headers"],
    )
    assert r_loc.status_code == 200, r_loc.text
    assert injected["done"] is True
    assert r_loc.json()["layers"] == {
        "career": {"role": "quan_ly"},
        "full_name": {"full_birth_name": "Lan"},
        "location": {"living_city": "Đà Nẵng"},
    }

    # Xung đột liên tục vượt quá 5 lần retry → trả 409 kèm private, no-store
    class _AlwaysStaleConn:
        def __init__(self, inner):
            self._inner = inner

        def execute(self, sql, params=()):
            if "UPDATE user_persons" in sql and "COALESCE(layers_json" in sql:
                class _ZeroResult:
                    rowcount = 0
                return _ZeroResult()
            return self._inner.execute(sql, params)

        def commit(self):
            return self._inner.commit()

        def close(self):
            return self._inner.close()

    monkeypatch.setattr(auth, "_connect", lambda: _AlwaysStaleConn(real_connect()))
    r_conflict = client.patch(
        f"/api/auth/my/persons/{person_id}/layer",
        json={"layer": "dilemma", "data": {"active_dilemma": "doi_viec"}},
        headers=user["headers"],
    )
    assert r_conflict.status_code == 409, r_conflict.text
    assert r_conflict.headers["cache-control"] == "private, no-store"
    assert r_conflict.headers["pragma"] == "no-cache"


def test_postgres_schema_sql_includes_layers_json_and_idempotent_alter():
    from pathlib import Path

    schema_path = Path(__file__).resolve().parents[1] / "db" / "postgres" / "schema.sql"
    content = schema_path.read_text(encoding="utf-8")
    assert "layers_json          TEXT DEFAULT '{}'" in content
    assert "ALTER TABLE user_persons ADD COLUMN IF NOT EXISTS layers_json TEXT DEFAULT '{}';" in content


def _make_history_entry(day: int = 1, **overrides) -> dict:
    entry = {
        "date": f"2027-01-{day:02d}",
        "solar_term": "Tiểu Hàn",
        "an_duong_bright_pct": 74.6,
        "gaze_calm_pct": 68,
        "muscle_relax_pct": 72,
        "smile_warmth_pct": 65,
        "battery_pct": 70,
        "eye_shen_dinh_quang_pct": 71,
        "eye_shen_thanh_minh_pct": 73,
        "avatar_element": "thuy",
        "input_mode": "multi_frame_dynamic",
    }
    entry.update(overrides)
    return entry


def test_layer8_body_mirror_history_accepts_1_to_12_and_preserves_legacy(users_db):
    client = TestClient(app)
    user = _signup_user(client, "layer8-hist@example.com", "203.0.113.51")
    person_id = _create_person(client, user["headers"])

    # Tương thích ngược: payload 7 trường cũ không có history vẫn 200
    legacy_7 = {
        "schema": "nt-layer8-v1",
        "sleep_band": "gte7",
        "energy_level": "high",
        "mirror_present": True,
        "battery_status": "nap_day",
        "battery_pct": 88,
        "updated_at": "2027-01-02T03:45:00.000Z",
    }
    r_legacy = client.patch(
        f"/api/auth/my/persons/{person_id}/layer",
        json={"layer": "body_mirror", "data": legacy_7},
        headers=user["headers"],
    )
    assert r_legacy.status_code == 200, r_legacy.text
    assert "history" not in r_legacy.json()["layers"]["body_mirror"]

    # 1 mốc history hợp lệ (kèm chuẩn hóa NFC và lowercase enum)
    r_one = client.patch(
        f"/api/auth/my/persons/{person_id}/layer",
        json={
            "layer": "body_mirror",
            "data": {
                "history": [
                    _make_history_entry(
                        2,
                        solar_term="Tie\u0302\u0309u Ha\u0300n",
                        avatar_element="MOC",
                        input_mode="Single_Image_Static",
                    )
                ]
            },
        },
        headers=user["headers"],
    )
    assert r_one.status_code == 200, r_one.text
    one = r_one.json()["layers"]["body_mirror"]["history"][0]
    assert one["solar_term"] == unicodedata.normalize("NFC", "Tie\u0302\u0309u Ha\u0300n")
    assert one["an_duong_bright_pct"] == 75
    assert one["avatar_element"] == "moc"
    assert one["input_mode"] == "single_image_static"

    # Đủ 12 mốc đầy đủ 11 trường vẫn nằm gọn trong trần 4096 byte → 200
    twelve = [_make_history_entry(i + 1) for i in range(12)]
    r_twelve = client.patch(
        f"/api/auth/my/persons/{person_id}/layer",
        json={"layer": "body_mirror", "data": {**legacy_7, "history": twelve}},
        headers=user["headers"],
    )
    assert r_twelve.status_code == 200, r_twelve.text
    assert len(r_twelve.json()["layers"]["body_mirror"]["history"]) == 12


def test_layer8_body_mirror_history_rejects_invalid_and_oversized(users_db):
    client = TestClient(app)
    user = _signup_user(client, "layer8-hist-bad@example.com", "203.0.113.52")
    person_id = _create_person(client, user["headers"])

    bad_histories = [
        [_make_history_entry(i + 1) for i in range(13)],  # 13 mốc > 12
        "not-a-list",
        {"date": "2027-01-01"},
        None,
        [],
        ["not-a-dict"],
        [{}],
        [_make_history_entry(1, date="2027-02-30")],
        [_make_history_entry(1, date="2027-01-01T10:00:00Z")],
        [_make_history_entry(1, date="2027-1-1")],
        [_make_history_entry(1, date="2027-01-01\n")],
        [_make_history_entry(1, date=" 2027-01-01")],
        [_make_history_entry(1, date="\t2027-01-01\r\n")],
        [_make_history_entry(1, date="\u00a02027-01-01")],
        [_make_history_entry(1, date="data:image/png;base64,abc")],
        [_make_history_entry(1, solar_term="a" * 41)],
        [_make_history_entry(1, solar_term="data:image/png;base64,abc")],
        [_make_history_entry(1, solar_term="base64 payload")],
        [_make_history_entry(1, solar_term="co landmark")],
        [_make_history_entry(1, solar_term="co embedding")],
        [_make_history_entry(1, solar_term="x\x00y")],
        [_make_history_entry(1, extra_key="nope")],
        [_make_history_entry(1, data="nope")],
        [_make_history_entry(1, image="nope")],
        [_make_history_entry(1, landmark=[1, 2])],
        [_make_history_entry(1, embedding=[0.1])],
        [_make_history_entry(1, faceprint="xyz")],
        [json.loads('{"date":"2027-01-01","__proto__":{"polluted":true}}')],
        [_make_history_entry(1, constructor="bad")],
        [_make_history_entry(1, prototype="bad")],
        [_make_history_entry(1, avatar_element="wood")],
        [_make_history_entry(1, input_mode="video_stream")],
        [_make_history_entry(1, battery_pct=True)],
        [_make_history_entry(1, an_duong_bright_pct=False)],
        [_make_history_entry(1, gaze_calm_pct=101)],
        [_make_history_entry(1, muscle_relax_pct=-1)],
        [_make_history_entry(1, smile_warmth_pct="80")],
        [_make_history_entry(1, eye_shen_dinh_quang_pct=100.1)],
        [_make_history_entry(1, eye_shen_thanh_minh_pct=-0.01)],
    ]
    for bad_h in bad_histories:
        resp = client.patch(
            f"/api/auth/my/persons/{person_id}/layer",
            json={"layer": "body_mirror", "data": {"history": bad_h}},
            headers=user["headers"],
        )
        assert resp.status_code == 400, (bad_h, resp.text)
        assert resp.headers["cache-control"] == "private, no-store"

    # Kiểm int cực lớn (9*400) không gây OverflowError / HTTP 500 ở cả history lẫn battery_pct cấp ngoài
    huge_int = int("9" * 400)
    r_huge_hist = client.patch(
        f"/api/auth/my/persons/{person_id}/layer",
        json={"layer": "body_mirror", "data": {"history": [_make_history_entry(1, battery_pct=huge_int)]}},
        headers=user["headers"],
    )
    assert r_huge_hist.status_code == 400, r_huge_hist.text
    r_huge_top = client.patch(
        f"/api/auth/my/persons/{person_id}/layer",
        json={"layer": "body_mirror", "data": {"battery_pct": huge_int}},
        headers=user["headers"],
    )
    assert r_huge_top.status_code == 400, r_huge_top.text

    # Kiểm trực tiếp NaN / inf từ hàm Python
    for bad_num in (float("nan"), float("inf"), float("-inf")):
        with pytest.raises(auth.HTTPException) as exc_info:
            auth._validate_layer8_body_mirror({"history": [_make_history_entry(1, battery_pct=bad_num)]})
        assert exc_info.value.status_code == 400

    # Gửi JSON thô chứa NaN qua HTTP cũng trả 400
    raw_nan = '{"layer":"body_mirror","data":{"history":[{"date":"2027-01-01","battery_pct":NaN}]}}'
    r_nan = client.patch(
        f"/api/auth/my/persons/{person_id}/layer",
        content=raw_nan,
        headers={**user["headers"], "Content-Type": "application/json"},
    )
    assert r_nan.status_code == 400, r_nan.text

    # Vượt trần 4096 byte tổng cả body_mirror → 413
    oversized_real = {
        "schema": "nt-layer8-v1",
        "history": [_make_history_entry(i + 1, solar_term="Đ" * 160) for i in range(12)],
    }
    assert len(json.dumps(oversized_real, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) > 4096
    r_413 = client.patch(
        f"/api/auth/my/persons/{person_id}/layer",
        json={"layer": "body_mirror", "data": oversized_real},
        headers=user["headers"],
    )
    assert r_413.status_code == 413, r_413.text
    assert r_413.headers["cache-control"] == "private, no-store"


"""Hồi quy Đợt 335: khóa chủ sở hữu fail-closed cho `/api/hermes/{council,deep-reading}/job/{job_id}`."""
from __future__ import annotations

from types import SimpleNamespace

from fastapi.testclient import TestClient


class _FakeRedis:
    def __init__(
        self,
        store: dict[str, bytes | str] | None = None,
        fail_get: bool = False,
        fail_setex: bool = False,
    ) -> None:
        self.store = dict(store or {})
        self.fail_get = fail_get
        self.fail_setex = fail_setex

    def setex(self, key: str, _ttl: int, val: str) -> None:
        if self.fail_setex:
            raise RuntimeError("redis write down")
        self.store[key] = val

    def get(self, key: str):
        if self.fail_get:
            raise RuntimeError("redis down")
        return self.store.get(key)


def _fake_result(state: str = "SUCCESS", result: dict | None = None, kwargs: dict | None = None):
    return SimpleNamespace(
        state=state,
        result=result or {"synthesis": "BÀI_MẪU"},
        kwargs=kwargs,
        successful=lambda: state == "SUCCESS",
        failed=lambda: state == "FAILURE",
    )


def test_job_routes_enforce_owner_fail_closed(monkeypatch) -> None:
    import api.auth as auth_mod
    from api.main import app
    from engine.tasks import celery_app as celery_mod

    fake_redis = _FakeRedis({"yi:job_owner:job-a": b"10"})
    fake_celery = SimpleNamespace(
        backend=SimpleNamespace(client=fake_redis),
        AsyncResult=lambda jid: _fake_result(
            result={"ok": True, "jid": jid},
            kwargs={"user_id": 10} if jid == "job-a" else None,
        ),
    )
    monkeypatch.setattr(celery_mod, "celery_app", fake_celery)

    client = TestClient(app)
    for route in ("/api/hermes/council/job/job-a", "/api/hermes/deep-reading/job/job-a"):
        # Chủ job (user 10) xem được
        monkeypatch.setattr(auth_mod, "require_user", lambda _req: {"user_id": 10, "role": "user"})
        r_ok = client.get(route)
        assert r_ok.status_code == 200
        assert r_ok.json()["result"]["jid"] == "job-a"

        # Người dùng khác (user 99) bị chặn 404
        monkeypatch.setattr(auth_mod, "require_user", lambda _req: {"user_id": 99, "role": "user"})
        r_deny = client.get(route)
        assert r_deny.status_code == 404

        # Job không có owner record / không có kwargs.user_id -> fail-closed 404
        monkeypatch.setattr(auth_mod, "require_user", lambda _req: {"user_id": 10, "role": "user"})
        r_missing = client.get(route.replace("job-a", "job-unknown"))
        assert r_missing.status_code == 404

        # Mã job chứa ký tự lạ -> 404
        r_bad = client.get(route.replace("job-a", "job%20bad"))
        assert r_bad.status_code == 404

    # Redis sập -> fail-closed 503 (không rò)
    fake_redis.fail_get = True
    monkeypatch.setattr(auth_mod, "require_user", lambda _req: {"user_id": 10, "role": "user"})
    assert client.get("/api/hermes/council/job/job-a").status_code == 503
    assert client.get("/api/hermes/deep-reading/job/job-a").status_code == 503


def test_job_route_blocks_kwargs_mismatch_even_without_redis_key(monkeypatch) -> None:
    import api.auth as auth_mod
    from api.main import app
    from engine.tasks import celery_app as celery_mod

    fake_redis = _FakeRedis({})
    fake_celery = SimpleNamespace(
        backend=SimpleNamespace(client=fake_redis),
        AsyncResult=lambda _jid: _fake_result(kwargs={"user_id": 10}),
    )
    monkeypatch.setattr(celery_mod, "celery_app", fake_celery)
    client = TestClient(app)

    monkeypatch.setattr(auth_mod, "require_user", lambda _req: {"user_id": 99, "role": "user"})
    assert client.get("/api/hermes/council/job/job-kw").status_code == 404

    monkeypatch.setattr(auth_mod, "require_user", lambda _req: {"user_id": 10, "role": "user"})
    assert client.get("/api/hermes/council/job/job-kw").status_code == 200


def test_enqueue_records_job_owner_before_dispatch(monkeypatch) -> None:
    import api.auth as auth_mod
    from api.main import app
    from engine import deep_reading, hermes_guard
    from engine.tasks import celery_app as celery_mod
    from engine.tasks import jobs as jobs_mod

    fake_redis = _FakeRedis()
    events: list[tuple[str, str, int | None]] = []
    monkeypatch.setattr(celery_mod, "celery_app", SimpleNamespace(backend=SimpleNamespace(client=fake_redis)))
    monkeypatch.setattr(auth_mod, "get_current_user", lambda _req: {"user_id": 42, "role": "user"})
    monkeypatch.setattr(auth_mod, "require_user", lambda _req: {"user_id": 42, "role": "user"})
    monkeypatch.setattr(hermes_guard, "classify_scope", lambda _q: SimpleNamespace(verdict="in_scope", reply=""))

    def _fake_council_apply_async(*, kwargs, task_id):
        assert fake_redis.store.get(f"yi:job_owner:{task_id}") == "42"
        events.append(("council", task_id, kwargs.get("user_id")))
        return SimpleNamespace(id=task_id)

    def _fake_deepread_apply_async(*, kwargs, task_id):
        assert fake_redis.store.get(f"yi:job_owner:{task_id}") == "42"
        events.append(("deepread", task_id, kwargs.get("user_id")))
        return SimpleNamespace(id=task_id)

    monkeypatch.setattr(jobs_mod.hermes_council_run, "apply_async", _fake_council_apply_async)
    monkeypatch.setattr(jobs_mod.deepread_run, "apply_async", _fake_deepread_apply_async)
    monkeypatch.setattr(deep_reading, "precheck", lambda **_kw: {"ok": True})

    client = TestClient(app)
    r1 = client.post("/api/hermes/council/enqueue", json={"question": "Công việc năm nay thế nào?", "person_key": "self"})
    assert r1.status_code == 200
    j1 = r1.json()["job_id"]
    assert fake_redis.store[f"yi:job_owner:{j1}"] == "42"

    r2 = client.post("/api/hermes/deep-reading/enqueue", json={"person_key": "self", "force": False})
    assert r2.status_code == 200
    j2 = r2.json()["job_id"]
    assert fake_redis.store[f"yi:job_owner:{j2}"] == "42"
    assert events == [("council", j1, 42), ("deepread", j2, 42)]

    # Nếu Redis ghi owner thất bại -> fail-closed 503 TRƯỚC khi đẩy job vào worker
    fake_redis.fail_setex = True
    r3 = client.post("/api/hermes/council/enqueue", json={"question": "Công việc năm nay thế nào?", "person_key": "self"})
    r4 = client.post("/api/hermes/deep-reading/enqueue", json={"person_key": "self", "force": False})
    assert r3.status_code == 503 and r4.status_code == 503
    assert len(events) == 2

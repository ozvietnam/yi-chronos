"""H6.0 slice 2 — orchestration Hội Đồng (scope guard + gate + ngân sách + post-filter)."""
from __future__ import annotations

import os

import pytest
from sqlalchemy import text

import engine.db as db
import engine.hermes_service as hs
import engine.llm_spend as llm_spend
import engine.ratelimit as rl
import engine.subscriptions as subs

PG_DSN = os.environ.get("YI_TEST_PG_DSN", "").strip()
BACKENDS = ["sqlite"] + (["pg"] if PG_DSN else [])
Q = "Lá số Tử Vi của em nói gì về hướng sự nghiệp?"   # in_scope


def _consult_ok(q, person, uid):
    return {"synthesis": "Cấu trúc lá số vận hành tốt khi anh chủ động — anh thấy sao?",
            "agents": ["tu_vi", "bat_tu"], "provider": "mock", "cost_usd": 0.0}


def _consult_predictive(q, person, uid):
    return {"synthesis": "Năm 2027 anh chắc chắn sẽ giàu to.", "agents": ["tu_vi"],
            "provider": "mock", "cost_usd": 0.0}


def _consult_must_not_call(q, person, uid):
    raise AssertionError("consult KHÔNG được gọi (cổng phải chặn trước)")


def _seed(uid="uid_h6", *, birth=True, sub=True, remaining=1):
    with db.session_scope(service=True) as conn:
        user_id = conn.execute(
            text("INSERT INTO users(email,display_name,password_hash,password_salt,"
                 "role,firebase_uid,created_at) VALUES (:e,'U','h','s','user',:u,1) "
                 "RETURNING user_id"), {"e": f"{uid}@x", "u": uid}).scalar()
        if birth:
            conn.execute(text("INSERT INTO user_persons(user_id,person_key,name,gender,"
                              "birth_datetime_local,timezone,created_at) VALUES "
                              "(:u,'self','U','nam','1990-02-03T08:00:00','Asia/Ho_Chi_Minh',1)"),
                         {"u": user_id})
    if sub:
        subs.grant_subscription(user_id, hs.FEATURE, tier="vip1", remaining_uses=remaining)
    return user_id


@pytest.fixture(params=BACKENDS)
def backend(request, tmp_path, monkeypatch):
    monkeypatch.setenv("LLM_DAILY_BUDGET_USD", "50")
    if request.param == "sqlite":
        path = tmp_path / "users.sqlite3"
        monkeypatch.setenv("DATABASE_URL", f"sqlite:///{path}")
        db.get_engine.cache_clear()
        import api.sync as sync
        sync._ensure_schema()
    else:
        monkeypatch.setenv("DATABASE_URL", PG_DSN)
        db.get_engine.cache_clear()
        with db.get_engine().begin() as c:
            db.apply_schema(c)
        with db.session_scope(service=True) as c:
            c.execute(text("TRUNCATE users, user_persons, user_castings, "
                           "user_subscriptions, llm_spend RESTART IDENTITY CASCADE"))
    db.get_engine.cache_clear()
    rl.reset()                       # free-tier counter sạch giữa các test
    yield request.param
    db.get_engine.cache_clear()


# ── cổng rẻ (chưa cần DB/sub) ────────────────────────────────────────────────

def test_out_of_scope_blocks_before_everything():
    r = hs.run_council("anyone", "Viết hộ em đoạn code Python", consult=_consult_must_not_call)
    assert r["status"] == "out_of_scope" and r["reply"]


def test_needs_focus_when_vague():
    r = hs.run_council("anyone", "alo", consult=_consult_must_not_call)
    assert r["status"] == "needs_focus"


# ── orchestration ────────────────────────────────────────────────────────────

def test_happy_path(backend):
    _seed(remaining=1)
    r = hs.run_council("uid_h6", Q, consult=_consult_ok)
    assert r["status"] == "done" and r["casting_id"] >= 1
    assert r["paradigm_ok"] is True and r["remaining_uses"] is None      # gói VIP đã bỏ, thu bằng xu
    assert llm_spend.day_total() > 0
    with db.session_scope(service=True) as c:
        row = c.execute(text("SELECT method, tags FROM user_castings WHERE id=:i"),
                        {"i": r["casting_id"]}).fetchone()
    assert row[0] == "hermes_council" and "council" in row[1]


def test_hoi_cho_nguoi_khac_khong_nhan_bai_cua_nguoi_truoc(backend):
    """Cùng một câu hỏi trong ngày: hồ sơ khác, hoặc chọn thêm môn, thì phải đọc lại (ADR-0044)."""
    uid = _seed(remaining=1)
    with db.session_scope(service=True) as conn:
        conn.execute(text("INSERT INTO user_persons(user_id,person_key,name,gender,birth_datetime_local,timezone,created_at) "
                          "VALUES (:u,'con','C','nam','2015-05-06T08:00:00','Asia/Ho_Chi_Minh',1)"), {"u": uid})
    lan = []

    def doc(q, person, u):
        lan.append(person["birth_datetime_local"][:4])
        return {"synthesis": f"Bài cho người sinh {lan[-1]}", "agents": ["tu_vi", "bat_tu"], "provider": "mock", "cost_usd": 0.0}
    a = hs.run_council("uid_h6", Q, consult=doc)
    b = hs.run_council("uid_h6", Q, "con", consult=doc)
    assert "1990" in a["synthesis"] and "2015" in b["synthesis"] and not b.get("cached")
    assert hs.run_council("uid_h6", Q, consult=doc)["cached"] and lan == ["1990", "2015"]
    assert hs._cached(uid, "hermes_council", Q, "self", ["mai_hoa"]) == (None, None)       # bài cũ không có môn vừa chọn
    assert hs._cached(uid, "hermes_council", Q, "self", ["bat_tu"])[0] == a["casting_id"]


def test_post_filter_flags_predictive(backend):
    _seed(remaining=1)
    r = hs.run_council("uid_h6", Q, consult=_consult_predictive)
    assert r["status"] == "done" and r["paradigm_ok"] is False
    with db.session_scope(service=True) as c:
        vd = c.execute(text("SELECT verdict FROM user_castings WHERE id=:i"),
                       {"i": r["casting_id"]}).scalar()
    assert vd == "paradigm_flag"


def test_free_tier_3_per_day_then_denied(backend):
    _seed(sub=False)                 # không gói → free tier 3 lượt/ngày
    for i in range(hs.FREE_DAILY_COUNCIL):    # câu KHÁC nhau → không cache, tiêu quota thật
        r = hs.run_council("uid_h6", f"{Q} (câu {i})", consult=_consult_ok)
        assert r["status"] == "done" and r["tier"] == "free"
    # hết lượt free + không đủ xu → từ chối (mời nạp), KHÔNG gọi council
    r = hs.run_council("uid_h6", f"{Q} (câu cuối)", consult=_consult_must_not_call)
    assert r["status"] == "denied" and r["reason"] == "insufficient_xu"


def test_goi_vip_cu_khong_con_bi_tru(backend):
    """Từ 2026-07-27 mọi thứ tính bằng xu: người còn gói cũ vẫn đi theo lượt miễn phí, gói đứng yên."""
    uid = _seed(remaining=1)
    r = hs.run_council("uid_h6", Q, consult=_consult_ok)
    assert r["status"] == "done" and r["tier"] == "free" and r["remaining_uses"] is None
    assert subs.check_access(uid, hs.FEATURE)["subscription"]["remaining_uses"] == 1


def test_het_luot_mien_phi_thi_tru_xu_bai_hong_thi_hoan(backend):
    from engine import xu_wallet
    uid = _seed(sub=False)
    for _ in range(hs.FREE_DAILY_COUNCIL):
        rl.allow(f"council_free:{uid}", hs.FREE_DAILY_COUNCIL, hs._DAY)
    gia = xu_wallet.XU_COST["council"]
    xu_wallet.grant(uid, gia, "test")
    co = xu_wallet.get_balance(uid)
    assert hs.run_council("uid_h6", Q, consult=lambda q, p, u: {"synthesis": ""})["status"] == "error"
    assert xu_wallet.get_balance(uid) == co
    r = hs.run_council("uid_h6", Q, consult=_consult_ok)
    assert r["status"] == "done" and r["tier"] == "xu" and xu_wallet.get_balance(uid) == co - gia


def test_cache_one_question_once(backend):
    """Iron #4: hỏi lại cùng câu → cache hit, KHÔNG gọi council/tính tiền/trừ lượt."""
    _seed(remaining=2)
    r1 = hs.run_council("uid_h6", Q, consult=_consult_ok)
    assert r1["status"] == "done" and not r1.get("cached")
    spent = llm_spend.day_total()
    r2 = hs.run_council("uid_h6", Q, consult=_consult_must_not_call)  # council KHÔNG chạy
    assert r2["status"] == "done" and r2["cached"] is True and r2["casting_id"] == r1["casting_id"]
    assert llm_spend.day_total() == spent                            # không tính tiền lần 2

def test_budget_blocks_before_council(backend, monkeypatch):
    _seed(remaining=5)
    monkeypatch.setenv("LLM_DAILY_BUDGET_USD", "0")
    r = hs.run_council("uid_h6", Q, consult=_consult_must_not_call)
    assert r["status"] == "budget_exceeded"


def test_council_failed_no_charge(backend):
    uid = _seed(remaining=1)
    r = hs.run_council("uid_h6", Q, consult=lambda q, p, u: {"synthesis": ""})
    assert r["status"] == "error" and r["reason"] == "council_failed"
    assert subs.check_access(uid, hs.FEATURE)["subscription"]["remaining_uses"] == 1
    assert llm_spend.day_total() == 0


def test_not_synced(backend):
    r = hs.run_council("ghost", Q, consult=_consult_must_not_call)
    assert r["status"] == "error" and r["reason"] == "not_synced"


# ── E2E: chuỗi thật run_council → _real_consult → council (mock provider) ────────

def test_e2e_real_council_path_with_mock_provider(backend, monkeypatch):
    """Không inject consult → đi qua _real_consult thật (cast chart + consult_council).
    Ép provider mock cho deterministic + free. Verify nguyên chuỗi sinh synthesis + lưu."""
    _seed(remaining=1)
    from engine.ai import council
    from engine.ai.registry import get_registry
    mock = get_registry().get("mock")
    monkeypatch.setattr(council, "_get_agent_provider",
                        lambda aid, prefer_reasoning=False: (mock, "mock"))
    monkeypatch.setattr(council, "_get_orchestrator_provider", lambda: (mock, "mock"))

    r = hs.run_council("uid_h6", Q)          # REAL path, không stub
    assert r["status"] == "done" and r["tier"] == "free"
    assert r["synthesis"] and r["casting_id"] >= 1 and r["agents"] == ["tu_vi", "bat_tu"]
    with db.session_scope(service=True) as c:
        n = c.execute(text("SELECT count(*) FROM user_castings WHERE user_id=:u "
                           "AND method='hermes_council'"), {"u": _uid_of("uid_h6")}).scalar()
    assert n == 1


def _uid_of(fb_uid: str) -> int:
    with db.session_scope(service=True) as c:
        return c.execute(text("SELECT user_id FROM users WHERE firebase_uid=:u"),
                         {"u": fb_uid}).scalar()


def test_user_context_pseudonymized(backend):
    """'Hermes biết người hỏi' nhưng pseudonymize: có giờ sinh, KHÔNG lộ firebase_uid."""
    person = {"birth_datetime_local": "1990-01-01T01:00:00", "gender": "nam"}
    a = _seed("uid_A")
    ctx = hs.build_user_context(a, person, query_hint="sự nghiệp")
    assert "1990-01-01" in ctx and "uid_A" not in ctx


# ── slice 4: council dùng SOUL sâu (bơm profiles/*/SOUL.md vào prompt_overrides) ─

def test_sync_souls_from_profiles_makes_council_use_deep_soul(tmp_path, monkeypatch):
    from engine.ai import prompt_store
    monkeypatch.setattr(prompt_store, "_DB_PATH", tmp_path / "ai_prompts.sqlite3")
    synced = hs.sync_souls_from_profiles()
    # các sage có profile track → được sync, SOUL sâu (>500 ký tự, không mỏng)
    assert synced.get("tu_vi", 0) > 500 and synced.get("bat_tu", 0) > 300
    assert "than_so" in synced                      # Thần số học vào roster council (Phase-1)
    # council (qua get_prompt) giờ trả SOUL sâu thay persona mặc định
    assert len(prompt_store.get_prompt("tu_vi")) == synced["tu_vi"]


# ── endpoint gating (mirror H5) ──────────────────────────────────────────────

HDR = {"X-API-Key": "test-secret"}


@pytest.fixture
def client(backend, monkeypatch):
    monkeypatch.setenv("YI_SYNC_API_KEY", "test-secret")
    from api.main import app
    from fastapi.testclient import TestClient
    return TestClient(app)


def test_endpoint_requires_service_key(client):
    r = client.post("/api/sync/hermes-council", json={"firebase_uid": "x", "question": Q})
    assert r.status_code == 401


def test_endpoint_out_of_scope_returns_reply_no_enqueue(client):
    r = client.post("/api/sync/hermes-council",
                    json={"firebase_uid": "x", "question": "Viết hộ em code Python"}, headers=HDR)
    assert r.status_code == 200 and r.json()["status"] == "out_of_scope" and r.json()["reply"]


def test_endpoint_404_not_synced(client):
    r = client.post("/api/sync/hermes-council",
                    json={"firebase_uid": "ghost", "question": Q}, headers=HDR)
    assert r.status_code == 404


def test_endpoint_402_khi_het_luot_ma_thieu_xu(client):
    uid = _seed(sub=False)
    for _ in range(hs.FREE_DAILY_COUNCIL):       # tiêu hết lượt free
        rl.allow(f"council_free:{uid}", hs.FREE_DAILY_COUNCIL, hs._DAY)
    r = client.post("/api/sync/hermes-council",
                    json={"firebase_uid": "uid_h6", "question": Q}, headers=HDR)
    assert r.status_code == 402


def test_endpoint_xep_hang_tra_ma_viec(client, monkeypatch):
    """Cổng chỉ xếp việc vào hàng rồi trả mã, không tự chạy hội đồng (không cần máy redis để thử)."""
    _seed(remaining=1)
    from types import SimpleNamespace

    from engine.tasks import jobs
    xep = []
    monkeypatch.setattr(jobs.hermes_council_run, "delay", lambda *a, **k: xep.append((a, k)) or SimpleNamespace(id="viec-1"))
    r = client.post("/api/sync/hermes-council", json={"firebase_uid": "uid_h6", "question": Q}, headers=HDR)
    assert r.status_code == 200 and r.json()["status"] == "processing" and r.json()["job_id"] == "viec-1" and len(xep) == 1
